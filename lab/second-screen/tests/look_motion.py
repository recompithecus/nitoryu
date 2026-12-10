"""A12 of UI-DIRECTION.md §13: the motion rows of §8, measured frame by frame on the take.

check(mp4, timeline, newday) -> (ok, detail). timeline: [(feed seconds, plan)], the plan after
each step of the session; newday: the plan of the new day's state. The layout follows the content
(UI-CRITIQUE.md round 2, defect 1), so each frame is measured with the plan of its moment.

The take is 30 fps, so one cell is one frame (33 ms). The script reads every frame once (ffmpeg,
rgb24) and measures, per frame and per distinct plan: the ruler ticks lit white, the now marker's
x, the item wells whose frame is lit, and the pixels that changed outside the parts that may move
at rest (the clock, the ruler and marker, the caption times, the tiredness gauge). The new day
(the one run of lit ticks) ties the take's clock to the feed's; then each frame takes the
measures of its plan. The take is h264, so colours are matched with a tolerance."""
import json
import subprocess as sp

import numpy as np

FPS = 30
NEWDAY_AT = 28.0   # the session's new day (mock/session.json)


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


def plan_at(timeline, t):
    """The plan of the last step at or before feed second t (the first one before the session)."""
    best = timeline[0][1]
    for at, p in timeline:
        if at <= t:
            best = p
    return best


class Probe:
    """The measures of one plan on a frame."""

    def __init__(self, p, w, h):
        S, self.p = p['S'], p
        self.r = scr(p, p['day']['ruler'])
        wl = p['wells']
        self.well_rows = [(p['oy'] + (wl['y'] + (i // 6) * wl['pitch']) * S + S // 2,
                           p['ox'] + (wl['x'] + (i % 6) * wl['pitch']) * S) for i in range(12)]
        allowed = np.zeros((h, w), bool)
        caps = {'x': p['window']['x'] + p['window']['w'] // 2, 'y': wl['y'] + 2 * wl['pitch'],
                'w': p['window']['w'] // 2, 'h': p['window']['h'] - (wl['y'] - p['window']['y']) - 2 * wl['pitch']}
        for b, pad in ((p['day']['clock'], 2), (p['day']['ruler'], 5), (p['day']['gauge'], 1), (p['day']['tired'], 1), (caps, 0)):
            x0, y0, x1, y1 = scr(p, b, pad)
            if b is p['day']['clock']:
                x0 -= p['m'] * S     # the clock's lead columns sit left of its box
            allowed[max(0, y0):y1, max(0, x0):x1] = True
        self.allowed = allowed

    def measure(self, f, prev):
        S = self.p['S']
        rx0, ry0, rx1, ry1 = self.r
        well = f[ry0 + 2 * S:ry1 - 2 * S, rx0 + 2 * S:rx1 - 2 * S].astype(int)
        lit = int((well.min(axis=2) > 200).sum())
        band = f[ry0 - S:ry1 + S, rx0 - 5 * S:rx1 + 5 * S].astype(int)
        xs = np.nonzero(np.abs(band - (0xe8, 0xd0, 0x38)).sum(axis=2) < 60)[1]
        marker = None if len(xs) < S * S else round(((xs.mean() + rx0 - 5 * S) - self.p['ox']) / S - self.p['day']['ruler']['x'])
        wells = sum(1 for y, x in self.well_rows if f[y, x + S:x + 17 * S].min() > 200)
        other = 0 if prev is None else int(((np.abs(f.astype(int) - prev).max(axis=2) > 64) & ~self.allowed).sum())
        # Is this plan's layout on screen? The ruler's outer frame row (gold.1) along its length.
        frame = f[ry0 + S // 2, rx0 + 4 * S:rx1 - 4 * S].astype(int)
        hit = float((np.abs(frame - (0x40, 0x30, 0x08)).sum(axis=1) < 48).mean())
        return lit, marker, wells, other, hit


def check(mp4, timeline, newday, w=1240, h=1080, rings=()):
    if not mp4.exists():
        return False, f'no take at {mp4}'
    plans = {}
    key = lambda p: json.dumps([p['day'], p['window'], p['quiet']], sort_keys=True)
    for _, p in timeline + [(NEWDAY_AT, newday)]:
        plans.setdefault(key(p), Probe(p, w, h))
    keys = list(plans)
    series = {k: [] for k in keys}
    prev = None
    for f in frames(mp4, w, h):
        for k in keys:
            series[k].append(plans[k].measure(f, prev))
        prev = f.astype(int)
    # The new day: the ticks lit (in the new day's layout); it ties the take to the feed.
    nd = series[key(newday)]
    flashes = runs(m[0] > 200 for m in nd)
    if len(flashes) != 1:
        return False, f'expected one tick flash, found {len(flashes)} {flashes}'
    at, cells = flashes[0]
    off = NEWDAY_AT - at / FPS

    def pick(i):
        # The plan of the frame's feed moment. Round a layout change the render can land a frame
        # either side of the feed's step, and x11grab can catch a frame half drawn, so the ruler
        # measures come from the plan whose ruler is on screen, and a well flash counts in
        # either layout.
        near = [series[k][i] for k in {key(plan_at(timeline, i / FPS + off + d)) for d in (-0.1, 0, 0.1)}]
        best = max(near, key=lambda m: m[4])
        return best[0], best[1], max(m[2] for m in near), best[3], best[4]
    lit, marker, wells, other, _ = (list(x) for x in zip(*(pick(i) for i in range(len(nd)))))
    detail, ok = [], True
    ok &= abs(cells - 2) <= 1   # within one cell: the capture's 30 fps grid against 60 Hz frames (motion-mockup §4)
    detail.append(f'new day at {at / FPS:.2f} s: ticks lit {cells} cells')
    seq = [m[1] for m in nd[at:at + 45]]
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
    # The clock steps: the marker moves only in 15-minute jumps (3 native px at pitch 12) at rest.
    p0 = plan_at(timeline, 0)
    jump = 15 * p0['pitch'] / 60
    moves = [(i, marker[i] - marker[i - 1]) for i in range(1, len(marker))
             if marker[i] is not None and marker[i - 1] is not None and marker[i] != marker[i - 1]
             and not (at <= i < at + 45)]
    odd = [(round(i / FPS, 2), d) for i, d in moves if d > 0 and min(abs(d - jump * n) for n in range(1, 5)) > 1]
    ok &= not odd
    detail.append(f'{len(moves)} marker steps at rest, {len(odd)} not a whole 15-minute jump' + (f' {odd[:4]}' if odd else ''))
    # At rest: changes outside the clock, ruler, gauge and caption times come in single cells
    # (cuts at feed events), never as a run (no tween, no idle loop).
    bursts = runs(n > 20 for n in other)
    ring_at = [round((t - off) * FPS) for t in rings]   # a change ring lasts 2 cells (A23 measures it)
    long = [(s, n) for s, n in bursts if n > 1 and not any(abs(s - ws) <= 3 for ws, _ in wf)
            and not any(abs(s - ra) <= 3 for ra in ring_at)]
    ok &= not long
    detail.append(f'{len(bursts)} cut changes outside the moving parts, {len(long)} longer than one cell'
                  + (f' {[(round(s / FPS, 2), n) for s, n in long]}' if long else ''))
    return ok, '; '.join(detail)
