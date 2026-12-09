#!/usr/bin/env nix-shell
#! nix-shell -i python3 -p python3 python3Packages.pillow xvfb xdotool imagemagick ffmpeg-full mesa libglvnd libx11 libxcb libxcursor libxi libxrandr libxkbcommon fontconfig
"""Render the mock-up with the real companion and the fake feed; run on aka (tools/aka.sh).

Usage: tests/capture.py stills [case ...]   -> out/stills/<case>.png
       tests/capture.py take                -> out/take/take-1240x1080.{mp4,gif}, filmstrip
       tests/capture.py reduced             -> out/take/reduced-1240x1080.mp4 (MOTION = false)
A still freezes the feed at one second of a session, so every render is the same each run.
The mock-up holds no game data: the feed is invented and the art is script-drawn."""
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

# name: (w, h, session, second)
SIZES = {'thor': (1240, 1080), 'beside': (480, 1080), 'strip': (1320, 260), 'phone': (412, 915),
         'portrait': (1080, 1240), 'half': (620, 540), 'small': (400, 300), 'tiny': (180, 320), 'thin': (1320, 140)}
CASES = {f'ideal-{n}': (w, h, SESSION, 23.5) for n, (w, h) in SIZES.items()}
CASES.update({
    'morning-thor': (1240, 1080, SESSION, 13.0),
    'standby-thor': (1240, 1080, SESSION, 26.5),
    'waiting-thor': (1240, 1080, SESSION, 0.2),
    'empty-thor': (1240, 1080, STRESS, 1.0), 'empty-beside': (480, 1080, STRESS, 1.0), 'empty-strip': (1320, 260, STRESS, 1.0),
    'many-thor': (1240, 1080, STRESS, 2.5), 'many-beside': (480, 1080, STRESS, 2.5), 'many-strip': (1320, 260, STRESS, 2.5),
    'many-phone': (412, 915, STRESS, 2.5), 'extreme-thor': (1240, 1080, STRESS, 3.5),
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
         process('Xvfb', '-displayfd', str(display.fileno()), '-screen', '0', '1600x1440x24', '-nolisten', 'tcp',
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


def stills(names):
    out = OUT / 'stills'
    out.mkdir(parents=True, exist_ok=True)
    groups = {}
    for n in names or CASES:
        w, h, sess, s = CASES[n]
        groups.setdefault((sess, s), []).append((n, w, h))
    for (sess, s), items in groups.items():
        with tempfile.TemporaryDirectory(prefix='musashi-cap-') as d, \
             stage(LAB / 'view', [str(sess), '--freeze', str(s)], Path(d)) as (run, win, _):
            time.sleep(1.5)
            for n, w, h in items:
                run('xdotool', 'windowsize', '--sync', win, str(w), str(h))
                time.sleep(1.6)   # settle (0.15 s) plus the slowest motion (glint 0.9 s)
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
        sp.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'x11grab', '-framerate', '30',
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


def filmstrip(mp4, start, seconds, name, crop=None):
    """Every frame at 10 fps (one cell = 100 ms), six per row, for one move.
    crop: an ffmpeg crop 'w:h:x:y' to show only the part that moves."""
    rows = max(1, round(seconds * 10 / 6 + .49))
    out = Path(mp4).with_name(f'strip-{name}.png')
    pre = f'crop={crop},' if crop else ''
    sp.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(mp4), '-ss', str(start), '-t', str(seconds), '-vf',
            f'{pre}fps=10,scale=413:-1:flags=neighbor,tile=6x{rows}', '-frames:v', '1', str(out)], check=True)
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
        filmstrip(rest[0], float(rest[1]), float(rest[2]), rest[3], rest[4] if len(rest) > 4 else None)
    elif cmd == 'reduced':
        with tempfile.TemporaryDirectory(prefix='musashi-rm-') as d:
            view = Path(d) / 'view'
            shutil.copytree(LAB / 'view', view)
            js = view / 'logic.js'
            js.write_text(js.read_text().replace('const MOTION = true;', 'const MOTION = false;'))
            record('reduced', view, [str(SESSION), '--once', '--from', '2'], 12)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
