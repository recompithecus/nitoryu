"""A21 of UI-CRITIQUE.md round 3 (decision 1): the frame. Every position comes from the window
size, so in every state and in every frame of the take the blocks stand where `full` puts them.

measure(nat, fp, clock_off, video) reads, on the native pixels (no plan values are read back as
results; the frame plan fp only bounds the search regions):
  clock y, clock x    the clock's top row and first column (outline included); clock_off is the
                      top row of the drawn string's ink in the clock sheet (0 for digits; the
                      `--:--` of a missing clock starts lower), subtracted so the box top is compared
  ruler y, x, end     the topmost row whose gold.1 frame spans >= 90 % of the ruler, its first and
                      last columns (an end under the now marker is not measured)
  window y, window x  the topmost row with a run of >= 100 rim pixels, and the run's start
  quiet y, quiet x    the quiet tier's first ink row and column (absent when it holds nothing)
  dial x, portrait r  the HUD clusters' outer columns
video: the take is h264, so colours are matched with a tolerance and lone samples are dropped."""
import numpy as np
from PIL import Image


def _runs_longest(flags):
    best = cur = start = 0
    run_at = None
    for i, f in enumerate(flags):
        if f:
            if cur == 0:
                start = i
            cur += 1
            if cur > best:
                best, run_at = cur, start
        else:
            cur = 0
    return best, run_at


def clock_offset(art, text, m):
    """The top row of the string's ink (outline included) in the clock sheet at multiple m."""
    sheet = np.asarray(Image.open(art / f'clock-pale-{m}.png').convert('RGBA'))[..., 3] > 0
    order, cell = '0123456789:-', 6 * m + 2
    tops = []
    for ch in set(text):
        rows = np.nonzero(sheet[:, order.index(ch) * cell:(order.index(ch) + 1) * cell].any(axis=1))[0]
        tops.append(int(rows[0]))
    return min(tops)


def measure(nat, fp, clock_off=0, video=False):
    H, W = nat.shape[:2]
    a = nat.astype(int)
    ink = inkH = inkV = a.max(axis=2) > (18 if video else 0)   # ringing reaches 14; gold.0 (24) is ink
    if video:   # h264 rings: a lone sample above the ground is noise; outlines come in runs, so a
        # top row is read on horizontal pairs and an edge column on vertical pairs
        h, v = np.zeros_like(ink), np.zeros_like(ink)
        h[:, 1:] |= ink[:, :-1]
        h[:, :-1] |= ink[:, 1:]
        v[1:] |= ink[:-1]
        v[:-1] |= ink[1:]
        inkH, inkV = ink & h, ink & v
    out = {}
    d, col, form = fp['day'], fp['col'], fp['form']
    r, c = d['ruler'], d['clock']
    g1 = np.abs(a - (0x40, 0x30, 0x08)).sum(axis=2) <= (48 if video else 0)
    g1[:, :max(0, col['x'] - 6)] = False   # the day column only: the HUD dials hold gold.1 too
    g1[:, col['right'] + 6:] = False
    rows = np.nonzero(g1.sum(axis=1) >= 0.9 * r['w'])[0]
    if len(rows):
        xs = np.nonzero(g1[rows[0]])[0]
        out['ruler y'] = int(rows[0])
        # The now marker (gold.6) covers one end of the ruler near 00:00 and 23:45: that end is
        # not measured there; the other one is.
        mk = np.nonzero((np.abs(a[rows[0] - 1:rows[0] + 8] - (0xe8, 0xd0, 0x38)).sum(axis=2) <= (60 if video else 0)).any(axis=0))[0]
        near = lambda x: len(mk) and abs(float(mk.mean()) - x) <= 8
        if not near(xs[0]):
            out['ruler x'] = int(xs[0])
        if not near(xs[-1]):
            out['ruler end'] = int(xs[-1])
    rim = a.min(axis=2) >= (200 if video else 0xf8)
    for y in np.nonzero(rim.sum(axis=1) >= 100)[0]:
        n, x0 = _runs_longest(rim[y])
        if n >= 100:
            out['window y'], out['window x'] = int(y), int(x0)
            break
    hud = fp.get('hudL')
    # Under the HUD: its last text row's cell (9 rows, a descender's outline included) ends 41 below its top.
    top = 0 if not hud or form == 'strip' else (hud['y'] if form == 'row' else fp['hudR']['y']) + 41
    cx0, region = max(0, c['x'] - 6), (slice(top, r['y'] - 1), slice(max(0, c['x'] - 6), c['x'] + c['w'] + 6))
    ys, xs = np.nonzero(inkH[region])[0], np.nonzero(inkV[region])[1]
    if len(ys) and len(xs):
        out['clock y'], out['clock x'] = int(ys.min()) + top - clock_off, int(xs.min()) + cx0
    if fp.get('inline'):   # the stacked tiredness unit (critique r5, item 1): its first column and row
        g = d['gauge']
        region = (slice(c['y'], c['y'] + c['h']), slice(c['x'] + c['w'] + 1, g['x'] + g['w'] + 5))
        ys, xs = np.nonzero(inkH[region])[0], np.nonzero(inkV[region])[1]
        if len(ys) and len(xs):
            out['tired y'], out['tired x'] = int(ys.min()) + c['y'], int(xs.min()) + c['x'] + c['w'] + 1
    if fp.get('names') == 'tier':   # the Fusion tier's first row (critique r5, item 3)
        fz = fp['fusion']
        ys = np.nonzero(inkH[fz['y'] - 4:, max(0, col['x'] - 1):col['right'] + 1].any(axis=1))[0]
        if len(ys):
            out['fusion y'] = int(ys.min()) + fz['y'] - 4
    win, q = fp['window'], fp['quiet']
    if form == 'row':
        y0, x0, x1 = win['y'], q['x'] - 1, W
    elif form == 'strip':
        y0, x0, x1 = d['labels']['y'] + 9, col['x'] - 1, col['right'] + 1
    else:
        y0, x0, x1 = win['y'] + win['h'] + 1, col['x'] - 1, col['right'] + 1
    y1 = fp['fusion']['y'] - 4 if fp.get('names') == 'tier' else H   # not the Fusion tier under it (r5)
    ys, xs = np.nonzero(inkH[y0:y1, x0:x1])[0], np.nonzero(inkV[y0:y1, x0:x1])[1]
    if len(ys) and len(xs):
        out['quiet y'], out['quiet x'] = int(ys.min()) + y0, int(xs.min()) + x0
    if hud:
        L, R = fp['hudL'], fp['hudR']
        xs = np.nonzero(inkV[L['y']:L['y'] + 40, :L['x'] + L['w']].any(axis=0))[0]
        if len(xs):
            out['dial x'] = int(xs[0])
        xs = np.nonzero(inkV[R['y']:R['y'] + 40, R['x']:].any(axis=0))[0]
        if len(xs):
            out['portrait r'] = int(xs[-1]) + R['x']
    return out


def compare(got, ref):
    """The keys measured in both that differ: [(key, got, ref)]; and the keys absent in got."""
    diff = [(k, got[k], ref[k]) for k in ref if k in got and got[k] != ref[k]]
    return diff, [k for k in ref if k not in got]
