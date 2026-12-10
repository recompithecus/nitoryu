#!/usr/bin/env nix-shell
#! nix-shell -i python3 -p python3 python3Packages.pillow xvfb xdotool nodejs imagemagick ffmpeg-full mesa libglvnd libx11 libxcb libxcursor libxi libxrandr libxkbcommon fontconfig
"""Render the mock-up with the real companion and the fake feed; run on aka (tools/aka.sh).

Usage: tests/capture.py stills [case ...]   -> out/stills/<case>.png
       tests/capture.py strip <mp4> <start> <seconds> <name> [crop] [fps]  -> a filmstrip
       tests/capture.py take                -> out/take/take-1240x1080.{mp4,gif}, filmstrip
       tests/capture.py reduced             -> out/take/reduced-1240x1080.mp4 (MOTION = false)
       tests/capture.py variant <m> [case ...] -> out/variants/m<m>/<case>.png: the view with
                                            CLOCK_MAX_M = m (default cases: ideal at the 3 target sizes)
A still freezes the feed at one second of a session, so every render is the same each run.
No pointer: Xvfb runs with -nocursor and the take's x11grab with -draw_mouse 0 (ffmpeg draws
the server's cursor image itself otherwise).
The mock-up holds no game data: the feed is invented and the art is script-drawn."""
import json
import os
import re
import shutil
import subprocess as sp
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
BIN = LAB / 'companion/result/bin/botw-companion'
OUT = LAB / 'out'
SESSION, STRESS = LAB / 'mock/session.json', LAB / 'mock/stress.json'

# name: (w, h, session, second[, extra feed args, settle seconds])
SIZES = {'thor': (1240, 1080), 'beside': (480, 1080), 'strip': (1320, 260), 'phone': (412, 915),
         'portrait': (1080, 1240), 'half': (620, 540), 'small': (400, 300), 'tiny': (180, 320), 'thin': (1320, 140)}
MAIN = {'thor': (1240, 1080), 'beside': (480, 1080), 'strip': (1320, 260)}
# The stress set (UI-DIRECTION.md section 11): mock/stress.json holds one state per second.
STRESS_AT = {'empty': 1, 'one': 2, 'full': 3, 'tired70': 4, 'noclock': 5, 'nobag': 6, 'blank': 7,
             'skills12': 8, 'sbnoclock': 9}
CASES = {f'ideal-{n}': (w, h, SESSION, 23.5) for n, (w, h) in SIZES.items()}
for n, (w, h) in MAIN.items():
    CASES[f'standby-{n}'] = (w, h, SESSION, 26.5)
    CASES[f'error-{n}'] = (w, h, SESSION, 23.5, ['--stop-at', '3'], 7.0)   # the feed stops; 5 s later the clock is quiet
    CASES[f'standbylive-{n}'] = (w, h, SESSION, 26.5, ['--scene', 'field'])  # standby's live twin (check A22)
    for k, at in STRESS_AT.items():
        CASES[f'{k}-{n}'] = (w, h, STRESS, at)
# The Fusion page open (critique r5, item 3): a tap on the `Fusion >` row after the settle.
for n in ('beside', 'strip'):
    w, h = MAIN[n]
    CASES[f'page27-{n}'] = (w, h, STRESS, STRESS_AT['full'])
    CASES[f'page12-{n}'] = (w, h, STRESS, STRESS_AT['skills12'])
CLICK = {f'page{k}-{n}': 'fusion' for k in (27, 12) for n in ('beside', 'strip')}
CASES.update({
    'morning-thor': (1240, 1080, SESSION, 13.0),
    'newday-thor': (1240, 1080, SESSION, 29.0),
    'hp125-thor': (1240, 1080, SESSION, 5.0),   # A8: HP 125/150
    'waiting-thor': (1240, 1080, SESSION, 0.2),
})


@contextmanager
def process(*args, **kw):
    with sp.Popen(args, **kw) as proc:
        try:
            yield proc
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(5)
                except sp.TimeoutExpired:
                    proc.kill()


def wait_for(fn, tries=150):
    for _ in range(tries):
        r = fn()
        if r:
            return r
        time.sleep(.1)
    raise RuntimeError(f'timed out: {fn}')


def gl_env():
    env = os.environ.copy()
    for k in ('WAYLAND_DISPLAY', 'WAYLAND_SOCKET'):
        env.pop(k, None)
    libs = [f[2:] for f in env.get('NIX_LDFLAGS', '').split() if f.startswith('-L')]
    env.update(XDG_SESSION_TYPE='x11', WINIT_UNIX_BACKEND='x11', LIBGL_ALWAYS_SOFTWARE='1',
               SLINT_BACKEND='winit-femtovg', WINIT_X11_SCALE_FACTOR='1',
               LD_LIBRARY_PATH=':'.join(dict.fromkeys(libs)))
    return env


@contextmanager
def stage(view, feed_args, tmp):
    """Xvfb, the fake feed and the companion; yields (run, window, env)."""
    env = gl_env()
    sock = tmp / 'feed.sock'
    with tempfile.TemporaryFile() as display, \
         process('Xvfb', '-displayfd', str(display.fileno()), '-screen', '0', '1600x1440x24', '-nolisten', 'tcp', '-nocursor',
                 pass_fds=(display.fileno(),)) as xvfb, \
         process(sys.executable, str(LAB / 'mock/fake-feed.py'), *feed_args[:1], str(sock), *feed_args[1:],
                 stdout=sp.DEVNULL) as _feed:
        wait_for(lambda: os.fstat(display.fileno()).st_size or xvfb.poll() is not None)
        display.seek(0)
        env['DISPLAY'] = ':' + display.read().decode().strip()
        wait_for(sock.exists)
        log = (tmp / 'companion.log').open('w')
        with process(str(BIN), '--view', str(view), '--assets', str(view), '--sock', str(sock),
                     env=env, stdout=log, stderr=sp.STDOUT) as app:
            def run(*a):
                return sp.run(a, env=env, capture_output=True, text=True, check=True).stdout.strip()

            def window():
                if app.poll() is not None:
                    raise RuntimeError('companion exited:\n' + (tmp / 'companion.log').read_text())
                try:
                    return run('xdotool', 'search', '--onlyvisible', '--name', '^musashi-companion$').splitlines()[0]
                except sp.CalledProcessError:
                    return None
            try:
                win = wait_for(window)
            except RuntimeError:
                log.flush()
                raise RuntimeError('no window; companion log:\n' + (tmp / 'companion.log').read_text()[-4000:])
            run('xdotool', 'windowmove', '--sync', win, '0', '0')
            yield run, win, env
        log.close()
    text = (tmp / 'companion.log').read_text()
    bad = [l for l in text.splitlines() if re.search(r'error|failed|missing image|\[companion\] property|\[view\]', l, re.I)]
    if bad:
        raise RuntimeError('companion log:\n' + '\n'.join(bad))


def hit_point(view, sess, s, w, h, hit_id):
    """The screen point (window px) at the centre of a tap target, from view/logic.js."""
    feed = load_feed()
    state = feed.state_at(json.loads(Path(sess).read_text()), s)
    js = (f"const L = require({json.dumps(str(view / 'logic.js'))}); const st = {json.dumps(state)};"
          f"const r = L.inspect(st, {w}, {h}); const t = r.static.hits.find(x => x.id === {json.dumps(hit_id)});"
          "const p = r.plan; console.log(JSON.stringify([p.ox + (t.x + t.w / 2) * p.S, p.oy + (t.y + t.h / 2) * p.S]));")
    x, y = json.loads(sp.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout)
    return round(x), round(y)


def load_feed():
    import importlib.util
    spec = importlib.util.spec_from_file_location('feed', LAB / 'mock/fake-feed.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def stills(names, view=LAB / 'view', out=OUT / 'stills'):
    out.mkdir(parents=True, exist_ok=True)
    groups = {}
    for n in names or CASES:
        w, h, sess, s, *more = CASES[n]
        extra, settle = (more[0] if more else []), (more[1] if len(more) > 1 else 0.0)
        # A still that needs a tap gets its own session (r5 review, finding 1): a page opened at one
        # size must not stay open, or take the next tap as `close`, at the next size.
        click = CLICK.get(n)
        groups.setdefault((sess, s, tuple(extra), settle, click, (w, h) if click else None), []).append((n, w, h))
    for (sess, s, extra, settle, click, _), items in groups.items():
        with tempfile.TemporaryDirectory(prefix='musashi-cap-') as d, \
             stage(view, [str(sess), '--freeze', str(s), *extra], Path(d)) as (run, win, _):
            time.sleep(1.5)
            for i, (n, w, h) in enumerate(items):
                run('xdotool', 'windowsize', '--sync', win, str(w), str(h))
                time.sleep(1.0 + (settle if i == 0 else 0))   # settle (0.15 s) plus the longest move (0.47 s)
                if click:   # a tap on the target's centre, from the logic's own hit list
                    x, y = hit_point(view, sess, s, w, h, click)
                    run('xdotool', 'mousemove', '--window', win, str(x), str(y), 'click', '1')
                    time.sleep(0.6)
                path = out / f'{n}.png'
                run('import', '-window', win, str(path))
                print(f'{path.name} {w}x{h}', flush=True)


def record(name, view, feed_args, seconds, w=1240, h=1080):
    out = OUT / 'take'
    out.mkdir(parents=True, exist_ok=True)
    mp4 = out / f'{name}-{w}x{h}.mp4'
    with tempfile.TemporaryDirectory(prefix='musashi-take-') as d, \
         stage(view, feed_args, Path(d)) as (run, win, env):
        run('xdotool', 'windowsize', '--sync', win, str(w), str(h))
        time.sleep(.5)
        sp.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'x11grab', '-draw_mouse', '0', '-framerate', '30',
                '-video_size', f'{w}x{h}', '-i', env['DISPLAY'] + '+0,0', '-t', str(seconds),
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', str(mp4)], env=env, check=True)
    gif = mp4.with_suffix('.gif')
    sp.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(mp4), '-vf',
            'fps=10,scale=620:-1:flags=neighbor,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=none',
            str(gif)], check=True)
    strip = mp4.with_name(mp4.stem + '-overview.png')   # 2 frames a second, six per row
    sp.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(mp4), '-vf',
            'fps=2,scale=310:-1:flags=neighbor,tile=6x17', '-frames:v', '1', str(strip)], check=True)
    print(mp4, gif, strip, sep='\n')


def filmstrip(mp4, start, seconds, name, crop=None, fps=30):
    """Every frame at fps (30: one cell = one frame of the take, 33 ms), six per row, for one
    move. crop: an ffmpeg crop 'w:h:x:y' to show only the part that moves."""
    rows = max(1, round(seconds * fps / 6 + .49))
    out = Path(mp4).with_name(f'strip-{name}.png')
    pre = f'crop={crop},' if crop else ''
    sp.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(start), '-i', str(mp4), '-t', str(seconds), '-vf',
            f'{pre}fps={fps},scale=413:-1:flags=neighbor,tile=6x{rows}', '-frames:v', '1', str(out)], check=True)
    print(out)


def main():
    cmd, rest = sys.argv[1], sys.argv[2:]
    if cmd == 'stills':
        stills(rest)
    elif cmd == 'take':
        # The feed starts at 0.0; the companion connects within a second, so the take shows
        # the waiting state, then the whole session once.
        record('take', LAB / 'view', [str(SESSION), '--once'], 49)
    elif cmd == 'strip':
        filmstrip(rest[0], float(rest[1]), float(rest[2]), rest[3], rest[4] if len(rest) > 4 else None,
                  int(rest[5]) if len(rest) > 5 else 30)
    elif cmd == 'variant':
        # A comparison render, the default untouched: a copy of the view with the clock multiple
        # capped (view/logic.js CLOCK_MAX_M), kept beside its stills so the checks can read it.
        cap = int(rest[0])
        out = OUT / 'variants' / f'm{cap}'
        view = out / 'view'
        shutil.rmtree(view, ignore_errors=True)
        shutil.copytree(LAB / 'view', view)
        js = view / 'logic.js'
        src, k = re.subn(r'const CLOCK_MAX_M = [^;]+;', f'const CLOCK_MAX_M = {cap};', js.read_text())
        assert k == 1
        js.write_text(src)
        stills(rest[1:] or [f'ideal-{n}' for n in MAIN], view, out)
    elif cmd == 'reduced':
        with tempfile.TemporaryDirectory(prefix='musashi-rm-') as d:
            view = Path(d) / 'view'
            shutil.copytree(LAB / 'view', view)
            js = view / 'logic.js'
            js.write_text(js.read_text().replace('const MOTION = true;', 'const MOTION = false;'))
            record('reduced', view, [str(SESSION), '--once', '--from', '20'], 16)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
