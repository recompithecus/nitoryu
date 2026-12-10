#!/usr/bin/env nix-shell
#! nix-shell -i python3 -p python3 python3Packages.numpy nodejs ffmpeg
"""Filmstrips of each motion row of UI-DIRECTION.md §8, cut from the take (run on aka).

Usage: tools/aka.sh tests/strips.py
The take starts a little after the feed, so the script finds the new day in the take (the one
frame run with the ruler ticks lit) and places every other row by the session's feed times from
there. The layout follows the content, so each row is cropped with the plan of its moment.
Writes out/take/strip-<row>.png (30 fps: one cell = one frame; the marker row at 10 fps) and the
reduced clip's new day, and prints the frame numbers it used. Round 5 adds ring, skill,
standby-enter and standby-short."""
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

    def box(p, bs, pad=2):
        """An ffmpeg crop round the union of native boxes (the same block in the layouts before
        and after the row's event: the tiers move when the content changes)."""
        S = p['S']
        x0, y0 = min(b['x'] for b in bs) - pad, min(b['y'] for b in bs) - pad
        x1, y1 = max(b['x'] + b['w'] for b in bs) + pad, max(b['y'] + b['h'] for b in bs) + pad
        return f'{(x1 - x0) * S}:{(y1 - y0) * S}:{x0 * S + p["ox"]}:{y0 * S + p["oy"]}'
    rows = [('newday', 28.0 - .1, .8, lambda p: p['day']['box'], 4, 30),
            ('well', 34.0 - .1, .4, lambda p: p['window'], 2, 30),
            ('hp', 37.0 - .1, .4, lambda p: p['hudL'], 2, 30),
            ('tired70', 24.0 - .1, .4, lambda p: p['day']['gauge'], 12, 30),
            ('marker', 29.0, 3.0, lambda p: p['day']['ruler'], 4, 10),
            ('standby', 44.0 - .2, 1.6, None, 0, 30),   # past the 1 s hold (r5 review, finding 3)
            # round 5: the change ring (a count on its own; a skill in the middle of the list) and the
            # standby hold (1 s, then the quiet clock and `Standby`; a standby under 1 s changes nothing)
            ('ring', 13.0 - .1, .4, lambda p: p['quiet'], 3, 30),
            ('skill', 20.0 - .1, .4, lambda p: p['fusion'], 3, 30),
            ('standby-enter', 25.0 - .1, 1.4, lambda p: p['day']['box'], 4, 30),
            ('standby-short', 35.5 - .1, .8, lambda p: p['day']['box'], 4, 30)]
    for name, feed_s, secs, part, pad, fps in rows:
        ps = [lm.plan_at(timeline, feed_s), lm.plan_at(timeline, feed_s + secs)]
        crop = box(ps[0], [part(p) for p in ps], pad) if part else None
        cap.filmstrip(TAKE, feed_s - off, secs, name, crop, fps)
    r = newday_frame(REDUCED, need_lit=False)
    if r is not None:
        cap.filmstrip(REDUCED, r / lm.FPS - .1, .8, 'reduced-newday', box(newday, [newday['day']['box']], 4), 30)
    print(f'take: new day at frame {round(at * lm.FPS)} ({at:.2f} s), feed offset {off:.2f} s; reduced new day at frame {r}')


if __name__ == '__main__':
    main()
