//! Savage Wind lab (fork-only): a live-reload second-screen companion.
//!
//! botw-companion --view DIR --assets DIR --sock PATH
//!
//! DIR holds `main.slint` (export component Main inherits Window) and `logic.js`. Both reload when
//! saved, with no restart. The game's lab script (runtime/lab.c) publishes JSON lines on PATH; the
//! newest one goes to `tick(state, env)` in logic.js about 30 times a second. tick returns an object;
//! each key sets the matching property of Main. Values convert from JSON: numbers, strings, bools,
//! arrays (models) and objects (structs). Strings "img:<path>" become images from the assets folder,
//! and "color:#rrggbb[aa]" become brushes. Callbacks declared on Main call `on(name, args)` in
//! logic.js; a returned object goes back to the game as one JSON line on the socket.
//! logic.js also gets `host.log(s)` and `host.readJson(relativePath)` (assets folder only).

use rquickjs::{Context, Function, Runtime};
use slint_interpreter::{ComponentDefinition, ComponentHandle, ComponentInstance, Value};
use std::{
    cell::RefCell,
    collections::HashMap,
    io::{BufRead, BufReader, Write},
    os::unix::net::UnixStream,
    path::{Path, PathBuf},
    rc::Rc,
    sync::{
        atomic::{AtomicU64, Ordering},
        Arc, Mutex,
    },
    time::{Duration, Instant, SystemTime},
};

const JS_BUDGET: Duration = Duration::from_millis(12);
/// The first tick after logic.js or main.slint (re)loads fills caches and sends every
/// property, so it gets a larger budget.
const JS_FIRST_BUDGET: Duration = Duration::from_millis(50);
/// A tick that runs past its budget is skipped, not fatal. Only this many in a row turn the
/// logic off (a script that can never finish in time); a script error still does at once.
const MAX_SLOW_TICKS: u32 = 30;
/// Active tick rate: COMPANION_ACTIVE_HZ=30 or 60 (default 60, the panel rate). 30 halves the
/// redraw work while Samus moves; the view's time-based smoothing still interpolates.
fn tick_period() -> Duration {
    match std::env::var("COMPANION_ACTIVE_HZ").as_deref() {
        Err(_) | Ok("60") => Duration::from_millis(16),
        Ok("30") => Duration::from_millis(33),
        Ok(other) => {
            eprintln!("[companion] COMPANION_ACTIVE_HZ={other} is not 30 or 60; using 60");
            Duration::from_millis(16)
        }
    }
}
/// Round 10c: the logic runs once per rendered frame, from Slint's rendering notifier
/// (BeforeRendering), not from a free-running timer. While active, each frame asks for the next
/// (request_redraw: winit waits for the compositor's frame callback), so ticks follow the
/// display's refresh. A light watch timer (tick_period) reloads changed files and notices new
/// state lines; it only asks for a frame. Idle asks for nothing. env.present_t = the frame's
/// start + REFRESH: when the frame is expected on screen.
const REFRESH: f64 = 1.0 / 60.0;
/// COMPANION_ACTIVE_HZ=30: the logic skips frames closer than this to its last run.
const HALF_RATE_MIN: Duration = Duration::from_millis(28);
/// The logic runs at most once within this time (half a 60 Hz refresh); see tick().
const HALF_FRAME: Duration = Duration::from_micros(8_333);
/// COMPANION_DEBUG=1: env.debug = true (the view logs tile re-centres) and one "[tick]" line per
/// logic tick with its env.t and wall-clock time (CLOCK_REALTIME, the clock WAYLAND_DEBUG uses),
/// for frame probes.
fn debug_enabled() -> bool {
    std::env::var("COMPANION_DEBUG").as_deref() == Ok("1")
}
/// A logged property value: as it is when short, else its length and an FNV-1a hash (a list
/// that changes shows as a new hash).
fn debug_value(v: &serde_json::Value) -> serde_json::Value {
    let text = v.to_string();
    if text.len() <= 256 {
        return v.clone();
    }
    let hash = text.bytes().fold(0xcbf29ce484222325u64, |h, b| (h ^ b as u64).wrapping_mul(0x100000001b3));
    serde_json::json!({ "len": text.len(), "h": format!("{hash:016x}") })
}
/// How long the logic keeps running after the last change: the view eases its camera with time
/// constants up to 0.12 s (Round 7).
const ACTIVE_WINDOW: Duration = Duration::from_millis(1000);
/// Touch reports the view batches per tick (Round 10b): calls to these callbacks do not run
/// logic.__on. Each is kept as [name, t, ...args] (t in seconds on the env.t clock, taken when
/// Slint delivers it; the callbacks carry no event timestamp) and the next tick passes them all,
/// in order, as env.events. Every other callback still goes to logic.__on at once.
const BATCHED: [&str; 5] = ["touch-drag", "touch-pinch", "touch-release", "touch-tap", "touch-wheel"];
/// A safety cap on events held for one tick (a stalled tick must not grow the list without end).
const MAX_EVENTS: usize = 512;
/// Slow ticks are logged at most this often.
const SLOW_LOG_EVERY: Duration = Duration::from_secs(60);

/// Why a call into logic.js failed.
enum CallError {
    /// The interrupt handler stopped it at its deadline.
    OverBudget(String),
    /// The script threw or could not be called.
    Script(String),
}

impl std::fmt::Display for CallError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            CallError::OverBudget(e) | CallError::Script(e) => f.write_str(e),
        }
    }
}

struct Args {
    view: PathBuf,
    assets: PathBuf,
    sock: PathBuf,
}

fn args() -> Args {
    let mut view = PathBuf::from(".");
    let mut assets = PathBuf::from("companion-assets");
    let mut sock = PathBuf::from("lab/lab.sock");
    let mut it = std::env::args().skip(1);
    while let Some(a) = it.next() {
        let v = it.next().unwrap_or_default();
        match a.as_str() {
            "--view" => view = v.into(),
            "--assets" => assets = v.into(),
            "--sock" => sock = v.into(),
            _ => eprintln!("[companion] unknown argument {a}"),
        }
    }
    Args { view, assets, sock }
}

fn mtime(p: &Path) -> Option<SystemTime> {
    std::fs::metadata(p).and_then(|m| m.modified()).ok()
}

/// The newest state line from the game, and a writer back to it.
#[derive(Default)]
struct Link {
    latest: Option<String>,
    writer: Option<UnixStream>,
    connected: bool,
}

/// Fallback for a runtime whose socket path is too long to bind: follow lab.log and take the JSON
/// that `lab.log(JSON.stringify(...))` wrote ("[frame] {...}" lines). Read-only: no actions back.
fn start_log_follow(log: PathBuf, link: Arc<Mutex<Link>>) {
    std::thread::spawn(move || {
        use std::io::{Read, Seek, SeekFrom};
        let mut pos = std::fs::metadata(&log).map(|m| m.len()).unwrap_or(0);
        let mut carry = String::new();
        loop {
            std::thread::sleep(Duration::from_millis(30));
            let Ok(mut f) = std::fs::File::open(&log) else { continue };
            let len = f.metadata().map(|m| m.len()).unwrap_or(0);
            if len < pos {
                pos = 0;
            }
            if len == pos || f.seek(SeekFrom::Start(pos)).is_err() {
                continue;
            }
            let mut buf = String::new();
            if f.read_to_string(&mut buf).is_err() {
                continue;
            }
            pos = len;
            carry.push_str(&buf);
            let mut newest = None;
            while let Some(i) = carry.find('\n') {
                let line: String = carry.drain(..=i).collect();
                if let Some(j) = line.find("] {") {
                    newest = Some(line[j + 2..].trim_end().to_string());
                }
            }
            if let Some(n) = newest {
                let mut l = link.lock().unwrap();
                l.latest = Some(n);
                l.connected = true;
            }
        }
    });
}

fn start_link(sock: PathBuf, link: Arc<Mutex<Link>>) {
    if sock.extension().is_some_and(|e| e == "log") {
        return start_log_follow(sock, link);
    }
    // Unix socket paths are limited to 108 bytes: connect by file name from its folder.
    if let Some(dir) = sock.parent().filter(|d| !d.as_os_str().is_empty()) {
        let _ = std::env::set_current_dir(dir);
    }
    let sock = sock.file_name().map(PathBuf::from).unwrap_or(sock);
    std::thread::spawn(move || loop {
        match UnixStream::connect(&sock) {
            Ok(stream) => {
                eprintln!("[companion] connected to {}", sock.display());
                {
                    let mut l = link.lock().unwrap();
                    l.writer = stream.try_clone().ok();
                    l.connected = true;
                }
                for line in BufReader::new(stream).lines() {
                    match line {
                        Ok(line) => link.lock().unwrap().latest = Some(line),
                        Err(_) => break,
                    }
                }
                let mut l = link.lock().unwrap();
                l.writer = None;
                l.connected = false;
                eprintln!("[companion] disconnected");
            }
            Err(_) => std::thread::sleep(Duration::from_millis(500)),
        }
    });
}

struct Logic {
    _rt: Runtime,
    ctx: Context,
    deadline: Arc<AtomicU64>,
}

fn now_ns() -> u64 {
    static START: std::sync::OnceLock<Instant> = std::sync::OnceLock::new();
    START.get_or_init(Instant::now).elapsed().as_nanos() as u64
}

const BOOT: &str = r#"
globalThis.__tick = (s, e) => typeof tick === 'function' ? JSON.stringify(tick(JSON.parse(s), JSON.parse(e)) ?? null) : 'null';
globalThis.__on = (n, a) => typeof on === 'function' ? JSON.stringify(on(n, JSON.parse(a)) ?? null) : 'null';
"#;

fn load_logic(path: &Path, assets: &Path) -> Result<Logic, String> {
    let src = std::fs::read_to_string(path).map_err(|e| format!("read {}: {e}", path.display()))?;
    let rt = Runtime::new().map_err(|e| e.to_string())?;
    rt.set_memory_limit(256 << 20);
    let deadline = Arc::new(AtomicU64::new(u64::MAX));
    let d = deadline.clone();
    rt.set_interrupt_handler(Some(Box::new(move || now_ns() > d.load(Ordering::Relaxed))));
    let ctx = Context::full(&rt).map_err(|e| e.to_string())?;
    let assets = assets.to_path_buf();
    deadline.store(now_ns() + 2_000_000_000, Ordering::Relaxed);
    let r = ctx.with(|ctx| -> rquickjs::Result<()> {
        let host = rquickjs::Object::new(ctx.clone())?;
        host.set("log", Function::new(ctx.clone(), |s: String| eprintln!("[logic] {s}"))?)?;
        let a = assets.clone();
        host.set(
            "readJson",
            Function::new(ctx.clone(), move |rel: String| -> Option<String> {
                if rel.contains("..") {
                    return None;
                }
                std::fs::read_to_string(a.join(rel)).ok()
            })?,
        )?;
        ctx.globals().set("host", host)?;
        ctx.eval::<(), _>(src.as_str())?;
        ctx.eval::<(), _>(BOOT)?;
        Ok(())
    });
    deadline.store(u64::MAX, Ordering::Relaxed);
    r.map_err(|e| ctx.with(|ctx| js_error(&ctx, e)))?;
    Ok(Logic { _rt: rt, ctx, deadline })
}

fn js_error(ctx: &rquickjs::Ctx, e: rquickjs::Error) -> String {
    if let rquickjs::Error::Exception = e {
        let ex = ctx.catch();
        if let Some(obj) = ex.as_object() {
            let msg: String = obj.get("message").unwrap_or_default();
            let stack: String = obj.get("stack").unwrap_or_default();
            return format!("{msg}\n{stack}");
        }
        return format!("{ex:?}");
    }
    e.to_string()
}

impl Logic {
    fn call(&self, name: &str, a: &str, b: &str) -> Result<String, CallError> {
        self.call_within(name, a, b, JS_BUDGET)
    }

    fn call_within(&self, name: &str, a: &str, b: &str, budget: Duration) -> Result<String, CallError> {
        let deadline = now_ns() + budget.as_nanos() as u64;
        self.deadline.store(deadline, Ordering::Relaxed);
        let r = self.ctx.with(|ctx| {
            let f: Function = ctx.globals().get(name).map_err(|e| e.to_string())?;
            f.call::<_, String>((a, b)).map_err(|e| js_error(&ctx, e))
        });
        self.deadline.store(u64::MAX, Ordering::Relaxed);
        // The interrupt handler fires only past the deadline, so an error after it is the budget.
        r.map_err(|e| if now_ns() > deadline { CallError::OverBudget(e) } else { CallError::Script(e) })
    }
}

struct Images {
    root: PathBuf,
    cache: HashMap<String, slint::Image>,
}

impl Images {
    fn get(&mut self, rel: &str) -> slint::Image {
        if let Some(i) = self.cache.get(rel) {
            return i.clone();
        }
        let img = if rel.contains("..") {
            slint::Image::default()
        } else {
            slint::Image::load_from_path(&self.root.join(rel)).unwrap_or_else(|_| {
                eprintln!("[companion] missing image {rel}");
                slint::Image::default()
            })
        };
        if self.cache.len() > 600 {
            self.cache.clear();
        }
        self.cache.insert(rel.to_string(), img.clone());
        img
    }
}

fn color(s: &str) -> Option<slint::Color> {
    let h = s.trim_start_matches('#');
    let v = u32::from_str_radix(h, 16).ok()?;
    Some(match h.len() {
        6 => slint::Color::from_argb_u8(255, (v >> 16) as u8, (v >> 8) as u8, v as u8),
        8 => slint::Color::from_argb_u8(v as u8, (v >> 24) as u8, (v >> 16) as u8, (v >> 8) as u8),
        _ => return None,
    })
}

fn to_value(j: &serde_json::Value, images: &mut Images) -> Value {
    use serde_json::Value as J;
    match j {
        J::Null => Value::Void,
        J::Bool(b) => Value::Bool(*b),
        J::Number(n) => Value::Number(n.as_f64().unwrap_or(0.0)),
        J::String(s) => {
            if let Some(p) = s.strip_prefix("img:") {
                Value::Image(images.get(p))
            } else if let Some(c) = s.strip_prefix("color:").and_then(color) {
                Value::Brush(slint::Brush::SolidColor(c))
            } else {
                Value::String(s.as_str().into())
            }
        }
        J::Array(a) => {
            let v: Vec<Value> = a.iter().map(|x| to_value(x, images)).collect();
            Value::Model(slint::ModelRc::new(slint::VecModel::from(v)))
        }
        J::Object(o) => Value::Struct(o.iter().map(|(k, v)| (k.clone(), to_value(v, images))).collect()),
    }
}

fn from_value(v: &Value) -> serde_json::Value {
    use serde_json::Value as J;
    match v {
        Value::Number(n) => serde_json::json!(n),
        Value::String(s) => J::String(s.to_string()),
        Value::Bool(b) => J::Bool(*b),
        Value::Struct(s) => J::Object(s.iter().map(|(k, v)| (k.to_string(), from_value(v))).collect()),
        Value::Model(m) => J::Array(slint::Model::iter(m).map(|v| from_value(&v)).collect()),
        _ => J::Null,
    }
}

struct App {
    args: Args,
    link: Arc<Mutex<Link>>,
    logic: Option<Logic>,
    logic_mtime: Option<SystemTime>,
    view_mtime: Option<SystemTime>,
    instance: Option<ComponentInstance>,
    images: Images,
    started: Instant,
    last_props: HashMap<String, String>,
    /// The next tick is the first after a load or reload (JS_FIRST_BUDGET).
    first_tick: bool,
    /// Over-budget ticks in a row, and how many since the last log line.
    slow_ticks: u32,
    slow_unlogged: u32,
    slow_logged: Option<Instant>,
    /// The state line and window the logic last ran with, and until when it keeps running.
    last_state: String,
    last_env: (bool, u32, u32, u32),
    active_until: Option<Instant>,
    /// A Slint callback ran since the last tick (touch input): keep the logic running.
    poked: std::cell::Cell<bool>,
    /// BATCHED callbacks since the last tick, for env.events.
    events: RefCell<Vec<serde_json::Value>>,
    /// COMPANION_DEBUG=1 (see debug_enabled).
    debug: bool,
    /// COMPANION_DEBUG_PROPS: output properties logged per tick (content-step probes).
    debug_props: Vec<String>,
    /// When the last logic frame ran, and the present time it was given (env.t clock).
    last_frame: Option<Instant>,
    last_present: Option<f64>,
    /// A frame was skipped (closer than HALF_FRAME) and the next one is already asked for.
    retry_pending: bool,
    /// COMPANION_ACTIVE_HZ=30: frames do not ask for the next one; the watch timer (33 ms) does.
    half_rate: bool,
}

/// Where tick() was called from.
#[derive(Clone, Copy, PartialEq)]
enum Pass {
    /// The watch timer: reload changed files, notice changes, ask for a frame while active.
    Watch,
    /// Slint's BeforeRendering: run the logic for this frame.
    Frame,
}

/// Hand one Slint callback to logic.__on; a non-null result goes to the reader.
fn deliver(app: &App, cb: &str, args: &str) {
    if let Some(logic) = &app.logic {
        match logic.call("__on", cb, args) {
            Ok(out) if out != "null" => {
                if let Some(w) = app.link.lock().unwrap().writer.as_mut() {
                    let _ = w.write_all(format!("{out}\n").as_bytes());
                }
            }
            Ok(_) => {}
            Err(e) => eprintln!("[logic] on({cb}): {e}"),
        }
    }
}

fn compile(path: &Path) -> Result<ComponentDefinition, String> {
    let compiler = slint_interpreter::Compiler::default();
    let result = pollster::block_on(compiler.build_from_path(path));
    for d in result.diagnostics() {
        eprintln!("[view] {d}");
    }
    if result.has_errors() {
        return Err("main.slint has errors; keeping the previous view".into());
    }
    result
        .component("Main")
        .ok_or_else(|| "main.slint must export component Main".to_string())
}

fn reload_view(app: &Rc<RefCell<App>>) {
    let path = app.borrow().args.view.join("main.slint");
    let def = match compile(&path) {
        Ok(d) => d,
        Err(e) => {
            eprintln!("[companion] {e}");
            return;
        }
    };
    let instance = match def.create() {
        Ok(i) => i,
        Err(e) => {
            eprintln!("[companion] create: {e}");
            return;
        }
    };
    for name in def.callbacks() {
        let weak = Rc::downgrade(app);
        let cb = name.clone();
        let _ = instance.set_callback(&name, move |argv| {
            if let Some(app) = weak.upgrade() {
                let app = app.borrow();
                app.poked.set(true);
                // Idle: ask for a frame now, so the logic runs with this input. Active: frames are
                // already coming one per refresh; an extra request here made Slint draw a second
                // frame inside the same refresh (Round 10f: 60.5 logic runs/s, p5 12 ms apart).
                let idle = app.active_until.map_or(true, |until| Instant::now() > until);
                if let (true, Some(i)) = (idle, &app.instance) {
                    i.window().request_redraw();
                }
                if BATCHED.contains(&cb.as_str()) {
                    let mut event = vec![
                        serde_json::Value::from(cb.as_str()),
                        serde_json::Value::from(app.started.elapsed().as_secs_f64()),
                    ];
                    event.extend(argv.iter().map(from_value));
                    let mut events = app.events.borrow_mut();
                    if events.len() >= MAX_EVENTS {
                        events.remove(0);
                    }
                    events.push(serde_json::Value::Array(event));
                } else {
                    let a = serde_json::Value::Array(argv.iter().map(from_value).collect()).to_string();
                    deliver(&app, &cb, &a);
                }
            }
            Value::Void
        });
    }
    {
        let weak = Rc::downgrade(app);
        let notified = instance.window().set_rendering_notifier(move |state, _| {
            if let (slint::RenderingState::BeforeRendering, Some(app)) = (state, weak.upgrade()) {
                tick(&app, Pass::Frame);
            }
        });
        if let Err(e) = notified {
            eprintln!("[companion] rendering notifier: {e:?}");
        }
    }
    if let Err(e) = instance.show() {
        eprintln!("[companion] show: {e}");
        return;
    }
    let mut a = app.borrow_mut();
    if let Some(old) = a.instance.take() {
        let _ = old.hide();
    }
    a.instance = Some(instance);
    a.last_props.clear();
    a.first_tick = true;
    eprintln!("[companion] view loaded");
}

fn tick(app: &Rc<RefCell<App>>, pass: Pass) {
    // A frame rendered while the watch pass holds the app (cannot happen: both run on the event
    // loop, one at a time), or a reload in progress: skip, the next pass catches up.
    if app.try_borrow_mut().is_err() {
        return;
    }
    let (view_changed, logic_changed) = if pass == Pass::Frame {
        (false, false)
    } else {
        let a = app.borrow();
        (
            mtime(&a.args.view.join("main.slint")) != a.view_mtime,
            mtime(&a.args.view.join("logic.js")) != a.logic_mtime,
        )
    };
    if view_changed {
        let m = mtime(&app.borrow().args.view.join("main.slint"));
        app.borrow_mut().view_mtime = m;
        reload_view(app);
    }
    if logic_changed {
        let mut a = app.borrow_mut();
        let p = a.args.view.join("logic.js");
        a.logic_mtime = mtime(&p);
        match load_logic(&p, &a.args.assets) {
            Ok(l) => {
                a.logic = Some(l);
                eprintln!("[companion] logic loaded");
            }
            Err(e) => {
                a.logic = None;
                eprintln!("[logic] load failed, logic off until logic.js changes: {e}");
            }
        }
        a.last_props.clear();
        a.first_tick = true;
        a.slow_ticks = 0;
    }
    let mut a = app.borrow_mut();
    let (state, connected) = {
        let l = a.link.lock().unwrap();
        (l.latest.clone().unwrap_or_else(|| "null".into()), l.connected)
    };
    let Some(instance) = a.instance.as_ref().map(|i| i.clone_strong()) else { return };
    let window = instance.window();
    let size = window.size();
    let scale = window.scale_factor();
    let now = Instant::now();
    let env_key = (connected, size.width, size.height, scale.to_bits());
    let poked = a.poked.replace(false);
    if view_changed || logic_changed || a.first_tick || poked || state != a.last_state || env_key != a.last_env {
        a.active_until = Some(now + ACTIVE_WINDOW);
    }
    let active = a.active_until.map_or(false, |until| now <= until);
    if pass == Pass::Watch {
        // Ask for a frame; the frame runs the logic (BeforeRendering). Idle asks for nothing.
        if active {
            window.request_redraw();
        }
        return;
    }
    if !active {
        return; // a frame Slint drew for itself (an animation, a hover): no logic
    }
    // Ask for the next frame (Wayland: after the compositor's frame callback, so at the panel's
    // rate).
    let since = a.last_frame.map(|f| now.duration_since(f));
    if a.half_rate && since.map_or(false, |d| d < HALF_RATE_MIN) {
        return; // 30 Hz: a frame Slint drew for a property change; the logic waits for the next
    }
    // At most one logic run per refresh. A frame Slint draws within half a refresh of the last
    // logic frame (an input event or a property change asked for it) keeps that frame's content;
    // the next frame is asked for once the half refresh is over, so the logic stays on the
    // refresh grid. (On X11, with no frame throttling, this also keeps it from spinning.)
    if let Some(d) = since.filter(|d| *d < HALF_FRAME) {
        if !a.half_rate && !a.retry_pending {
            a.retry_pending = true;
            let weak = instance.as_weak();
            slint::Timer::single_shot(HALF_FRAME - d, move || {
                if let Some(i) = weak.upgrade() {
                    i.window().request_redraw();
                }
            });
        }
        return;
    }
    a.last_frame = Some(now);
    a.retry_pending = false;
    if !a.half_rate {
        window.request_redraw();
    }
    let t = a.started.elapsed().as_secs_f64();
    // present_t on the refresh grid: whole frames after the last one, so the view's frame lock
    // steps by exact frames. Frame starts jitter by a few ms (when the frame callback is handled);
    // t + REFRESH alone carried that jitter into every step. A gap over 0.25 s restarts the grid.
    let present_t = match a.last_present {
        Some(p) if t + REFRESH - p < 0.25 => p + REFRESH * ((t + REFRESH - p) / REFRESH).round().max(1.0),
        _ => t + REFRESH,
    };
    // Frames faster than the refresh (a burst at start-up) would push the grid ahead of time:
    // more than a frame ahead, it restarts at t + REFRESH.
    let present_t = if present_t - (t + REFRESH) > REFRESH { t + REFRESH } else { present_t };
    a.last_present = Some(present_t);
    let mut env = serde_json::json!({
        "t": t,
        "present_t": present_t,
        "w": size.width as f32 / scale,
        "h": size.height as f32 / scale,
        "connected": connected,
    });
    // The first tick after a view or logic load (until one succeeds): the view resends every
    // property at once (Round 10d), with no periodic resend needed.
    if a.first_tick {
        env["first"] = serde_json::Value::Bool(true);
    }
    if a.debug {
        env["debug"] = serde_json::Value::Bool(true);
        let wall = SystemTime::now().duration_since(SystemTime::UNIX_EPOCH).map_or(0.0, |d| d.as_secs_f64());
        eprintln!("[tick] t {t:.4} wall {wall:.6}");
    }
    // Touch reports since the last tick (absent when none). A tick skipped over its budget puts
    // them back, so the next tick still gets them, in order.
    let events = a.events.take();
    if !events.is_empty() {
        env["events"] = serde_json::Value::Array(events.clone());
    }
    let env = env.to_string();
    // Active (something changed within ACTIVE_WINDOW, or the view reports busy): the logic runs
    // once per frame and each frame asks for the next. Otherwise no logic and no frames.
    let budget = if a.first_tick { JS_FIRST_BUDGET } else { JS_BUDGET };
    let result = match &a.logic {
        Some(logic) => logic.call_within("__tick", &state, &env, budget),
        None => return,
    };
    let out = match result {
        Ok(o) => {
            a.first_tick = false;
            a.slow_ticks = 0;
            a.last_state = state;
            a.last_env = env_key;
            o
        }
        Err(CallError::OverBudget(e)) => {
            // Skip this tick: the view keeps its last properties and the next tick tries again.
            let mut back = events;
            back.extend(a.events.take());
            let over = back.len().saturating_sub(MAX_EVENTS);
            back.drain(..over);
            *a.events.borrow_mut() = back;
            a.slow_ticks += 1;
            a.slow_unlogged += 1;
            if a.slow_ticks >= MAX_SLOW_TICKS {
                eprintln!(
                    "[logic] {} ticks in a row over the {} ms budget, logic off until logic.js changes: {e}",
                    a.slow_ticks,
                    budget.as_millis()
                );
                a.logic = None;
            } else if a.slow_logged.map_or(true, |t| t.elapsed() >= SLOW_LOG_EVERY) {
                eprintln!(
                    "[logic] {} tick(s) skipped over the {} ms budget since the last report ({} in a row)",
                    a.slow_unlogged,
                    budget.as_millis(),
                    a.slow_ticks
                );
                a.slow_logged = Some(Instant::now());
                a.slow_unlogged = 0;
            }
            return;
        }
        Err(CallError::Script(e)) => {
            eprintln!("[logic] tick failed, logic off until logic.js changes: {e}");
            a.logic = None;
            return;
        }
    };
    let Ok(serde_json::Value::Object(props)) = serde_json::from_str::<serde_json::Value>(&out) else {
        return;
    };
    // COMPANION_DEBUG_PROPS=a,b: log those output properties for this tick (absent = unchanged).
    if !a.debug_props.is_empty() {
        let picked: serde_json::Map<String, serde_json::Value> = a
            .debug_props
            .iter()
            .filter_map(|k| props.get(k).map(|v| (k.clone(), debug_value(v))))
            .collect();
        eprintln!("[props] t {t:.4} present_t {present_t:.4} {}", serde_json::Value::Object(picked));
    }
    // The view is still animating with no new input (an eased follow settling, a touch glide or
    // an eased return): keep ticking for another ACTIVE_WINDOW.
    if props.get("busy") == Some(&serde_json::Value::Bool(true)) {
        a.active_until = Some(now + ACTIVE_WINDOW);
    }
    let instance = a.instance.as_ref().unwrap().clone_strong();
    for (k, v) in props {
        let text = v.to_string();
        if a.last_props.get(&k) == Some(&text) {
            continue; // unchanged: keep Slint's bindings and animations quiet
        }
        let value = to_value(&v, &mut a.images);
        if let Err(e) = instance.set_property(&k, value) {
            eprintln!("[companion] property {k}: {e}");
        }
        a.last_props.insert(k, text);
    }
}

fn main() {
    let args = args();
    let link = Arc::new(Mutex::new(Link::default()));
    start_link(args.sock.clone(), link.clone());
    let app = Rc::new(RefCell::new(App {
        images: Images { root: args.assets.clone(), cache: HashMap::new() },
        args,
        link,
        logic: None,
        logic_mtime: None,
        view_mtime: None,
        instance: None,
        started: Instant::now(),
        last_props: HashMap::new(),
        first_tick: true,
        slow_ticks: 0,
        slow_unlogged: 0,
        slow_logged: None,
        last_state: String::new(),
        last_env: (false, 0, 0, 0),
        active_until: None,
        poked: std::cell::Cell::new(false),
        events: RefCell::new(Vec::new()),
        debug: debug_enabled(),
        debug_props: std::env::var("COMPANION_DEBUG_PROPS")
            .map(|v| v.split(',').map(|s| s.trim().to_string()).filter(|s| !s.is_empty()).collect())
            .unwrap_or_default(),
        last_frame: None,
        last_present: None,
        retry_pending: false,
        half_rate: std::env::var("COMPANION_ACTIVE_HZ").as_deref() == Ok("30"),
    }));
    tick(&app, Pass::Watch);
    let timer = slint::Timer::default();
    let a = app.clone();
    let period = tick_period();
    eprintln!(
        "[companion] frame-driven logic, watch {} ms{}{}",
        period.as_millis(),
        if app.borrow().half_rate { ", every other frame (30 Hz)" } else { "" },
        if app.borrow().debug { ", debug" } else { "" }
    );
    timer.start(slint::TimerMode::Repeated, period, move || tick(&a, Pass::Watch));
    slint::run_event_loop_until_quit().expect("event loop");
}
