#!/usr/bin/env nix-shell
#! nix-shell -i python3 -p python3 python3Packages.numpy nodejs ffmpeg
"""Filmstrips of each motion row of UI-DIRECTION.md §8, cut from the take (run on aka).

Usage: tools/aka.sh tests/strips.py
The take starts a little after the feed, so the script finds the new day in the take (the one
frame run with the ruler ticks lit) and places every other row by the session's feed times from
there. The layout follows the content, so each row is cropped with the plan of its moment.
Writes out/take/strip-<row>.png (30 fps: one cell = one frame; the marker row at 10 fps) and the
reduced clip's new day, and prints the frame numbers it used."""
import importlib.util
import json
import subprocess as sp
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
TAKE, REDUCED = LAB / 'out/take/take-1240x1080.mp4', LAB / 'out/take/reduced-1240x1080.mp4'


def load(name):
    spec = importlib.util.spec_from_file_location(name, LAB / f'tests/{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


lm, cap = load('look_motion'), load('capture')
session = sp.run([sys.executable, str(LAB / 'tests/states.py'), '--session'], capture_output=True, text=True, check=True).stdout
timeline = json.loads(sp.run(['node', str(LAB / 'tests/look-info.js')], input=json.dumps({'sizes': [], 'states': {}, 'session': json.loads(session)}),
                             capture_output=True, text=True, check=True).stdout)['session']
newday = lm.plan_at(timeline, lm.NEWDAY_AT)


def newday_frame(mp4, need_lit=True):
    S, r = newday['S'], newday['day']['ruler']
    x0, y0, x1, y1 = lm.scr(newday, r)
    prev = None
    for i, f in enumerate(lm.frames(mp4, 1240, 1080)):
        well = f[y0 + 2 * S:y1 - 2 * S, x0 + 2 * S:x1 - 2 * S].astype(int)
        if need_lit and (well.min(axis=2) > 200).sum() > 200:
            return i
        band = f[y0 - S:y1 + S, x0 - 5 * S:x1 + 5 * S].astype(int)
        gold6 = ((abs(band - (0xe8, 0xd0, 0x38))).sum(axis=2) < 60).nonzero()[1]
        x = gold6.mean() if len(gold6) else None
        if not need_lit and prev is not None and x is not None and prev - x > 40 * S:   # the marker jumps back to the morning
            return i
        prev = x
    return None


def main():
    at = newday_frame(TAKE) / lm.FPS
    off = lm.NEWDAY_AT - at                    # feed seconds minus take seconds

    def box(p, b, pad=2):
        S = p['S']
        return f'{(b["w"] + 2 * pad) * S}:{(b["h"] + 2 * pad) * S}:{(b["x"] - pad) * S + p["ox"]}:{(b["y"] - pad) * S + p["oy"]}'
    rows = [('newday', 28.0 - .1, .8, lambda p: box(p, p['day']['box'], 4), 30),
            ('well', 34.0 - .1, .4, lambda p: box(p, p['window']), 30),
            ('hp', 37.0 - .1, .4, lambda p: box(p, p['hudL']), 30),
            ('tired70', 24.0 - .1, .4, lambda p: box(p, p['day']['gauge'], 12), 30),
            ('marker', 29.0, 3.0, lambda p: box(p, p['day']['ruler'], 4), 10),
            ('standby', 44.0 - .2, .8, lambda p: None, 30)]
    for name, feed_s, secs, crop, fps in rows:
        p = lm.plan_at(timeline, feed_s + secs / 2)   # the layout after the row's event
        cap.filmstrip(TAKE, feed_s - off, secs, name, crop(p), fps)
    r = newday_frame(REDUCED, need_lit=False)
    if r is not None:
        cap.filmstrip(REDUCED, r / lm.FPS - .1, .8, 'reduced-newday', box(newday, newday['day']['box'], 4), 30)
    print(f'take: new day at frame {round(at * lm.FPS)} ({at:.2f} s), feed offset {off:.2f} s; reduced new day at frame {r}')


if __name__ == '__main__':
    main()
