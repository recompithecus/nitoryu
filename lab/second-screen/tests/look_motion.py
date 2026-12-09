"""A12 of UI-DIRECTION.md §13: the motion rows of §8, measured frame by frame on the take.

check(mp4, plan) -> (ok, detail). The take is 30 fps, so one cell is one frame (33 ms). It reads
every frame once (ffmpeg, rgb24) and measures, per frame: the ruler ticks lit white, the now
marker's x, the item wells whose frame is lit, and the pixels that changed outside the parts
that may move at rest (the clock, the ruler and marker, the caption's time, the tiredness gauge).
The take is h264, so colours are matched with a tolerance."""
import subprocess as sp

import numpy as np

FPS = 30


def frames(mp4, w, h):
    proc = sp.Popen(['ffmpeg', '-loglevel', 'quiet', '-i', str(mp4), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                    stdout=sp.PIPE)
    size = w * h * 3
    try:
        while True:
            buf = proc.stdout.read(size)
            if len(buf) < size:
                break
            yield np.frombuffer(buf, np.uint8).reshape(h, w, 3)
    finally:   # a caller that stops early: end ffmpeg quietly
        proc.kill()
        proc.wait()


def scr(p, b, pad=0):
    """A native box to screen px (x0, y0, x1, y1), padded by native px."""
    S = p['S']
    return (p['ox'] + (b['x'] - pad) * S, p['oy'] + (b['y'] - pad) * S,
            p['ox'] + (b['x'] + b['w'] + pad) * S, p['oy'] + (b['y'] + b['h'] + pad) * S)


def runs(flags):
    """Runs of True as (start, length)."""
    out, start = [], None
    for i, f in enumerate(list(flags) + [False]):
        if f and start is None:
            start = i
        elif not f and start is not None:
            out.append((start, i - start))
            start = None
    return out


def check(mp4, p, w=1240, h=1080):
    if not mp4.exists():
        return False, f'no take at {mp4}'
    S = p['S']
    r = p['day']['ruler']
    rx0, ry0, rx1, ry1 = scr(p, r)
    well_rows = [(p['oy'] + (p['window']['y'] + 21 + (i // 6) * 24) * S + S // 2,
                  p['ox'] + (p['window']['x'] + 8 + (i % 6) * 20) * S) for i in range(12)]
    allowed = np.zeros((h, w), bool)
    for b, pad in ((p['day']['clock'], 1), (r, 5), (p['day']['gauge'], 1), (p['day']['tired'], 1),
                   ({'x': p['window']['x'] + 70, 'y': p['window']['y'] + 68, 'w': 60, 'h': 10}, 0)):
        x0, y0, x1, y1 = scr(p, b, pad)
        allowed[max(0, y0):y1, max(0, x0):x1] = True
    lit, marker, wells, other = [], [], [], []
    prev = None
    for f in frames(mp4, w, h):
        well = f[ry0 + 2 * S:ry1 - 2 * S, rx0 + 2 * S:rx1 - 2 * S].astype(int)
        lit.append(int((well.min(axis=2) > 200).sum()))
        band = f[ry0 - S:ry1 + S, rx0 - 5 * S:rx1 + 5 * S].astype(int)
        gold6 = (np.abs(band - (0xe8, 0xd0, 0x38)).sum(axis=2) < 60)
        xs = np.nonzero(gold6)[1]
        marker.append(None if len(xs) < S * S else round(((xs.mean() + rx0 - 5 * S) - p['ox']) / S - r['x']))
        wells.append(sum(1 for y, x in well_rows if f[y, x + S:x + 17 * S].min() > 200))
        if prev is not None:
            ch = (np.abs(f.astype(int) - prev).max(axis=2) > 64) & ~allowed
            other.append(int(ch.sum()))
        else:
            other.append(0)
        prev = f.astype(int)
    detail, ok = [], True
    # The new day: the ticks lit for 2 cells (within one), then the marker walks from 0 h to now in 12 +- 1.
    flashes = runs(n > 200 for n in lit)
    if len(flashes) != 1:
        return False, f'expected one tick flash, found {len(flashes)} {flashes}'
    at, cells = flashes[0]
    ok &= abs(cells - 2) <= 1   # within one cell: the capture's 30 fps grid against 60 Hz frames (motion-mockup §4)
    detail.append(f'new day at {at / FPS:.2f} s: ticks lit {cells} cells')
    seq = marker[at:at + 45]
    steps = [i for i in range(1, len(seq)) if seq[i] is not None and seq[i - 1] is not None and seq[i] != seq[i - 1]]
    walk = 0
    if steps:   # the first run of frames in which the marker moves, frame after frame
        walk = 1
        while walk < len(steps) and steps[walk] == steps[walk - 1] + 1:
            walk += 1
    start_px, end_px = seq[0], seq[steps[walk - 1]] if steps else seq[0]
    ok &= abs(walk - 12) <= 1 and start_px is not None and start_px <= 1 and (not steps or steps[0] >= cells - 1)
    detail.append(f'marker {start_px} -> {end_px} px over {walk} cells, from cell {steps[0] if steps else None}')
    # Item wells: each flash lasts 2 cells (within one).
    wf = runs(n > 0 for n in wells)
    ok &= bool(wf) and all(abs(n - 2) <= 1 for _, n in wf)
    detail.append('well flashes ' + ', '.join(f'{s / FPS:.2f} s x{n}' for s, n in wf))
    # At rest: changes outside the clock, ruler, gauge and caption time come in single cells
    # (cuts at feed events), never as a run (no tween, no idle loop).
    bursts = runs(n > 20 for n in other)
    long = [(s, n) for s, n in bursts if n > 1 and not any(abs(s - ws) <= 3 for ws, _ in wf)]
    ok &= not long
    detail.append(f'{len(bursts)} cut changes outside the moving parts, {len(long)} longer than one cell'
                  + (f' {[(round(s / FPS, 2), n) for s, n in long]}' if long else ''))
    return ok, '; '.join(detail)
