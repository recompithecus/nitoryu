// Brave Fencer Musashi second screen: MOCK-UP view logic (docs/BRIEF.md, docs/DIRECTION.md).
// tick(state, env) gets the newest feed line (docs/FEED.md) and the window; it returns the
// properties of Main in main.slint. main.slint only draws. Layout is plan(w, h), a pure
// function of the window size; every threshold below is a named guess until measured.

const K = {
    STEPS: [8, 16, 24, 32],  // Press Start 2P is drawn on an 8 px grid: whole multiples only
    DIAL: 5,                 // dial diameter in F (HUD capture: 170 px dial beside 35 px text)
    LEFT_TEXT: 11,           // "HP·150/150" plus one, in F (monospace: one advance = F)
    RIGHT_TEXT: 10,          // "Day: 1 Mon", in F
    HUD_SHARE: 0.42,         // the HUD block may use this share of the height (row form)
    STRIP: 2.6,              // w > STRIP * h: a wide strip, the HUD becomes a left column
    PANEL_COLS: 14,          // a panel's narrowest inner width, in panel characters
    PANEL_LINES: { time: 3, fusion: 3, bag: 2, found: 4 },  // the fewest content lines each shows
    HIT: 48,                 // minimum hit area, px
    TAB_HOLD_S: 20,          // a tapped tab holds this long before the newest change takes over
    NIGHT: [18 * 60, 6 * 60],// PLACEHOLDER night span in game minutes; the real one is unknown
};
const ORDER = ['time', 'fusion', 'bag', 'found'];
const TITLES = { time: 'TIME', fusion: 'FUSION', bag: 'BAG', found: 'FOUND' };
const MOTION = true;  // false: every move shows its end state at once (reduced motion)

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
const box = (x, y, w, h) => ({ x: Math.round(x), y: Math.round(y), w: Math.round(w), h: Math.round(h) });
const NO_BOX = { x: 0, y: 0, w: 0, h: 0 };

// ---- Layout ------------------------------------------------------------------------------
// The HUD block in one of three forms, at HUD font F (dial D = DIAL * F):
//   row:    [dial] HP/BP ..... money/fusion/day [dial]   one band across the top
//   stack:  the left cluster above the right one          (too narrow for a row)
//   column: stack, at the left of a wide strip            (w > STRIP * h)
function hudSize(form, F, G) {
    const D = K.DIAL * F, lw = D + G + K.LEFT_TEXT * F, rw = K.RIGHT_TEXT * F + G + D;
    if (form === 'row') return { w: lw + rw + 3 * G, h: D };
    return { w: Math.max(lw, rw), h: 2 * D + G };
}

// Every HUD form that fits, best first: the largest F; at the same F the row (the game's own
// shape) before the stack.
function hudCandidates(w, h, G) {
    const strip = w > K.STRIP * h;
    const found = [];
    for (const F of [...K.STEPS].reverse()) {
        for (const form of strip ? ['column'] : ['row', 'stack']) {
            const s = hudSize(form, F, G);
            const fitsW = s.w + 2 * G <= (form === 'column' ? w * 0.4 : w);
            const fitsH = s.h + 2 * G <= (form === 'column' ? h : h * K.HUD_SHARE);
            if (fitsW && fitsH) found.push({ F, form, ...s });
        }
    }
    if (!found.length) {
        const F = K.STEPS[0], form = strip ? 'column' : 'stack';
        found.push({ F, form, ...hudSize(form, F, G) });
    }
    return found;
}

function panelNeed(kind, P) {
    return 2.5 * P + K.PANEL_LINES[kind] * 2 * P;  // title bar 2 P, padding, one line = 2 P
}

// plan(w, h): the whole window. The structure uses only each panel's minimum lines, so the
// layout never jumps when a list grows; a longer list is cut at the panel's edge (mock-up).
// The best HUD form wins unless the panels then need tabs and a HUD one font step smaller
// (no more) lets them all show: tap depth costs more than a smaller HUD.
function plan(w, h) {
    const G = clamp(Math.round(Math.min(w, h) / 70), 4, 16);
    const cands = hudCandidates(w, h, G);
    const best = layout(w, h, G, cands[0]);
    if (!best.tabbed) return best;
    for (const c of cands.slice(1)) {
        if (c.F < cands[0].F / 1.5 - 0.01) continue;
        const p = layout(w, h, G, c);
        if (!p.tabbed) return p;
    }
    return best;
}

function layout(w, h, G, hud) {
    const F = hud.F;
    const P = F >= 32 ? 24 : F >= 16 ? 16 : 8;
    const D = K.DIAL * F;
    const lw = D + G + K.LEFT_TEXT * F, rw = K.RIGHT_TEXT * F + G + D;
    let left, right, area;
    if (hud.form === 'row') {
        left = box(G, G, lw, D);
        right = box(w - G - rw, G, rw, D);
        area = box(G, D + 3 * G, w - 2 * G, h - D - 4 * G);
    } else if (hud.form === 'stack') {
        left = box(G, G, lw, D);
        right = box(Math.max(G, w - G - rw), D + 2 * G, rw, D);
        area = box(G, 2 * D + 4 * G, w - 2 * G, h - 2 * D - 5 * G);
    } else {
        const x0 = G + Math.max(0, (hud.w - lw) / 2);
        left = box(x0, (h - hud.h) / 2, lw, D);
        right = box(x0, (h - hud.h) / 2 + D + G, rw, D);
        area = box(hud.w + 3 * G, G, w - hud.w - 4 * G, h - 2 * G);
    }
    const minW = K.PANEL_COLS * P + 2 * P;
    let cols = clamp(Math.floor((area.w + G) / (minW + G)), 1, 4);
    if (cols === 3) cols = 2;
    const rows = Math.ceil(ORDER.length / cols);
    const need = r => Math.max(...ORDER.slice(r * cols, r * cols + cols).map(k => panelNeed(k, P)));
    const needH = Array.from({ length: rows }, (_, r) => need(r));
    const total = needH.reduce((a, b) => a + b, 0) + (rows - 1) * G;
    const out = { w, h, G, F, P, D, form: hud.form, left, right, area, cols, tabbed: total > area.h, panels: {}, tabs: [] };
    if (!out.tabbed) {
        const extra = (area.h - total) / rows;
        const pw = (area.w - (cols - 1) * G) / cols;
        let y = area.y;
        for (let r = 0; r < rows; r++) {
            const rh = needH[r] + extra;
            ORDER.slice(r * cols, r * cols + cols).forEach((k, c) => { out.panels[k] = box(area.x + c * (pw + G), y, pw, rh); });
            y += rh + G;
        }
        return out;
    }
    // Overflow: a tab bar and one panel; every panel stays one tap away.
    // One row of four tabs while the longest label ("FUSION") fits, else two rows of two.
    const th = Math.max(K.HIT, 2.5 * P);
    const per = (area.w - 3 * G) / 4 >= 7 * P ? 4 : 2;
    const tw = (area.w - (per - 1) * G) / per;
    ORDER.forEach((k, i) => out.tabs.push({
        kind: k, ...box(area.x + (i % per) * (tw + G), area.y + Math.floor(i / per) * (th + G), tw, th) }));
    const bar = (ORDER.length / per) * (th + G);
    const body = box(area.x, area.y + bar, area.w, area.h - bar);
    for (const k of ORDER) out.panels[k] = body;
    return out;
}

// ---- Model -------------------------------------------------------------------------------
const pad = (n, k) => String(n).padStart(k, ' ');
const two = n => String(n).padStart(2, '0');
const isNight = m => m >= K.NIGHT[0] || m < K.NIGHT[1];
const moodOf = s => (s < 0.45 ? 'awake' : s < 0.8 ? 'drowsy' : 'asleep');
const SCROLLS = { earth: 'Earth', water: 'Water', fire: 'Fire', wind: 'Wind', sky: 'Sky' };

// Game time until the next stage: '4h05' (short) or '4h05 left'.
function leftText(min) {
    if (min == null) return '';
    const h = Math.floor(min / 60), m = Math.round(min % 60);
    return h > 0 ? `${h}h${two(m)}` : `${m}m`;
}

function model(s) {
    const c = s.clock ?? { day: 1, dow: 'Mon', min: 0 };
    const minute = Math.floor(c.min);
    const night = isNight(minute);
    const f = s.fusion ?? { active: null, learned: [] };
    const active = (f.learned ?? []).find(x => x.id === f.active) ?? null;
    return {
        hp: s.hp ?? [0, 0], bp: s.bp ?? [0, 0],
        money: pad(s.drans ?? 0, 6),
        fusionLabel: active ? active.name : 'Fusion',
        dayNum: `${pad(c.day, 2)} ${c.dow}`,
        portrait: `img:art/portrait-${moodOf(s.sleep ?? 0)}.png`,
        clock: `${two(Math.floor(minute / 60))}:${two(minute % 60)}`,
        dayLine: `Day ${c.day} ${c.dow}`,
        night, nowFrac: minute / 1440,
        sky: night ? 'img:art/moon.png' : 'img:art/sun.png',
        sleep: clamp(s.sleep ?? 0, 0, 1),
        active: active ? { name: active.name, icon: `img:art/${active.icon}.png` } : { name: 'None yet', icon: '' },
        learned: (f.learned ?? []).map(x => ({ name: x.name, icon: `img:art/${x.icon}.png`, sel: x.id === f.active })),
        bag: (s.bag ?? []).map(b => ({
            // The game shows a stage only by renaming the item (Milk, Sour Milk, Yogurt), so the
            // feed's name is the stage; the time to the next one is the companion's own addition.
            name: b.name, icon: `img:art/${b.id}-${b.stage}.png`,
            short: leftText(b.next_min), left: b.next_min == null ? '' : `${leftText(b.next_min)} left`,
        })),
        bincho: s.bincho ?? 0, minku: s.minku ?? 0, figures: s.figures ?? 0,
        scrolls: (s.scrolls ?? []).map(k => ({ name: SCROLLS[k] ?? k, icon: `img:art/scroll-${k}.png` })),
    };
}

// What each panel shows, as one key: a changed key fires its glint and the tab follow.
function panelKeys(m) {
    return {
        time: `${m.night}|${m.dayLine}|${m.sleep >= 0.8}`,
        fusion: JSON.stringify([m.active.name, m.learned.length]),
        bag: JSON.stringify(m.bag.map(b => b.name)),
        found: `${m.bincho}|${m.minku}|${m.figures}|${m.scrolls.length}`,
    };
}

// ---- Motion (DIRECTION.md table); all of it is a function of env.t ------------------------
const easeOut = x => 1 - Math.pow(1 - clamp(x, 0, 1), 3);
const TRAIL = { HOLD: 0.35, MOVE: 0.4 };  // damage trail: hold, then ease to the new value
const GLINT_S = 0.9;                       // a panel's border flash after its content changes
const DIM = { S: 0.3, TO: 0.4 };           // standby dim: duration and resting opacity

let mem = null;
function reset() {
    mem = { size: null, sizeAt: 0, settled: false, keys: null, glint: {}, trail: {},
            dim: { from: 1, to: 1, at: 0 }, tab: 'time', tabAt: -Infinity, now: 0 };
}
reset();

function trailAt(tr, t) {
    if (!MOTION) return tr.to;
    const k = easeOut((t - tr.at - TRAIL.HOLD) / TRAIL.MOVE);
    return tr.from + (tr.to - tr.from) * k;
}
// The red damage segment: on a drop the bar shows the old value in red, holds, then eases down.
// A rise shows at once.
function trail(name, frac, t) {
    const tr = mem.trail[name] ?? (mem.trail[name] = { from: frac, to: frac, at: t });
    if (frac !== tr.to) {
        const cur = trailAt(tr, t);
        Object.assign(tr, { from: frac < cur ? cur : frac, to: frac, at: t });
    }
    return Math.max(trailAt(tr, t), frac);
}

function dimAt(t) {
    const d = mem.dim, k = MOTION ? easeOut((t - d.at) / DIM.S) : 1;
    return d.from + (d.to - d.from) * k;
}

function on(name, args) {
    if (name === 'tab' && ORDER.includes(args[0])) {
        mem.tab = args[0];
        mem.tabAt = mem.now;
    }
    return null;
}

// ---- Tick --------------------------------------------------------------------------------
function tick(state, env) {
    const t = env.t;
    mem.now = t;
    const size = `${env.w}x${env.h}`;
    if (size !== mem.size) { mem.size = size; mem.sizeAt = t; mem.settled = false; }
    // Compositors resize a new window: draw nothing until the size holds 0.15 s.
    if (!mem.settled && t - mem.sizeAt < 0.15) return { ready: false, busy: true };
    mem.settled = true;
    if (!state || state.valid !== true) {
        mem.keys = null;
        return { ready: false, busy: false };
    }
    const m = model(state);
    const keys = panelKeys(m);
    for (const k of ORDER) {
        if (mem.keys && mem.keys[k] !== keys[k]) {
            mem.glint[k] = t;
            if (t - mem.tabAt > K.TAB_HOLD_S) mem.tab = k;  // the overflow tab follows the news
        }
    }
    mem.keys = keys;
    const want = state.scene !== 'field' ? DIM.TO : 1;
    if (want !== mem.dim.to) mem.dim = { from: dimAt(t), to: want, at: t };

    const p = plan(env.w, env.h);
    const hpF = m.hp[1] ? m.hp[0] / m.hp[1] : 0, bpF = m.bp[1] ? m.bp[0] / m.bp[1] : 0;
    const glint = k => (MOTION && mem.glint[k] != null ? clamp(1 - (t - mem.glint[k]) / GLINT_S, 0, 1) : 0);
    const panels = ORDER.map(k => ({
        kind: k, title: TITLES[k], glint: glint(k),
        show: !p.tabbed || mem.tab === k, ...(p.panels[k] ?? NO_BOX),
    }));
    const tabs = p.tabs.map(tb => ({ ...tb, label: TITLES[tb.kind], sel: tb.kind === mem.tab, glint: glint(tb.kind) }));
    const out = {
        ready: true,
        dim: dimAt(t),
        f: p.F, pf: p.P, g: p.G, dial: p.D, form: p.form,
        'hud-l': p.left, 'hud-r': p.right, panels, tabs, tabbed: p.tabbed,
        'hp-text': `HP·${pad(m.hp[0], 3)}/${pad(m.hp[1], 3)}`,
        'bp-text': `BP·${pad(m.bp[0], 3)}/${pad(m.bp[1], 3)}`,
        'hp-frac': hpF, 'hp-trail': trail('hp', hpF, t),
        'bp-frac': bpF, 'bp-trail': trail('bp', bpF, t),
        money: m.money, 'fusion-label': m.fusionLabel, 'day-num': m.dayNum,
        portrait: m.portrait, orb: 'img:art/dial-orb.png', 'drans-icon': 'img:art/drans.png',
        clock: m.clock, night: m.night, 'now-frac': m.nowFrac, sky: m.sky,
        'night-from': K.NIGHT[0] / 1440, 'night-to': K.NIGHT[1] / 1440,
        sleep: m.sleep,
        learned: m.learned,
        hand: 'img:art/hand.png',
        bag: m.bag, bincho: `×${m.bincho}`, minku: `×${m.minku}`, figures: `×${m.figures}`, scrolls: m.scrolls,
        'minku-icon': 'img:art/minku.png',
        'bincho-icon': 'img:art/bincho.png', 'figure-icon': 'img:art/figure.png',
    };
    out.busy = ORDER.some(k => glint(k) > 0) || out['hp-trail'] - hpF > 1e-4
        || out['bp-trail'] - bpF > 1e-4 || Math.abs(out.dim - mem.dim.to) > 1e-4;
    return out;
}

// For tests/test-plan.js under node; QuickJS has no module object.
if (typeof module !== 'undefined') module.exports = { plan, model, tick, on, reset, K, ORDER };
