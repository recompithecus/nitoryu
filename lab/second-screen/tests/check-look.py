#!/usr/bin/env nix-shell
#! nix-shell -i python3 -p python3 python3Packages.pillow python3Packages.numpy nodejs ffmpeg
"""The acceptance bar of UI-DIRECTION.md §13, as changed by UI-CRITIQUE.md rounds 2-5: A1-A14,
A16-A19 and A21-A24 run on aka against the renders (A22-A24: tests/look_r5.py); A15 and A20 are
the direction's own review and show as "pending direction review", never "pass".

Usage (from zao): tools/aka.sh tests/check-look.py [A1 A2 ...]
Reads out/stills/*.png (tests/capture.py stills) and out/take/take-1240x1080.mp4 (capture.py
take). Writes out/look/report.md and out/look/art-sheet.png (A13). A7 reads the g1 capture from
$G1 (default ~/musashi-evidence/g1-first-control.png, outside the lab) and writes its overlay
next to it: game pixels never enter the lab or out/. Exit 1 when a check fails.
       tests/check-look.py --variant out/variants/m<m> [A1 ...]: the same checks on a variant's
       stills and view copy (tests/capture.py variant); the report goes beside them."""
import importlib.util
import json
import os
import re
import subprocess as sp
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

LAB = Path(__file__).resolve().parent.parent
OUT, STILLS, LOOK = LAB / 'out', LAB / 'out/stills', LAB / 'out/look'
# A variant (tests/capture.py variant): --variant out/variants/m<m> reads its stills and its view
# copy, and writes its own report there. The take is today's view, so A12 and A21's take part do
# not apply to a variant.
VARIANT = None
if '--variant' in sys.argv:
    i = sys.argv.index('--variant')
    VARIANT = (LAB / sys.argv[i + 1]).resolve()
    del sys.argv[i:i + 2]
    STILLS = LOOK = VARIANT
    os.environ['VARIANT'] = str(VARIANT)   # tests/look-info.js loads the variant's view
G1 = Path(os.environ.get('G1', '~/musashi-evidence/g1-first-control.png')).expanduser()
ART = LAB / 'view/art'


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


capture = load('capture', LAB / 'tests/capture.py')
motion = load('look_motion', LAB / 'tests/look_motion.py')
frame = load('look_frame', LAB / 'tests/look_frame.py')
r5 = load('look_r5', LAB / 'tests/look_r5.py')
STATES = json.loads(sp.run([sys.executable, str(LAB / 'tests/states.py')], capture_output=True, text=True, check=True).stdout)
SESSION = json.loads(sp.run([sys.executable, str(LAB / 'tests/states.py'), '--session'], capture_output=True, text=True, check=True).stdout)
SIZES = sorted({(c[0], c[1]) for c in capture.CASES.values()})
INFO = json.loads(sp.run(['node', str(LAB / 'tests/look-info.js')], input=json.dumps({'sizes': SIZES, 'states': STATES, 'session': SESSION}),
                         capture_output=True, text=True, check=True).stdout)
MAIN = {'thor': (1240, 1080), 'beside': (480, 1080), 'strip': (1320, 260)}
FONT = json.loads((ART / 'font.json').read_text())
SECTION5 = {'thor': (1240, 1080), 'beside': (480, 1080), 'strip': (1320, 260), 'half': (620, 540),
            'portrait': (1080, 1240), 'phone': (412, 915), 'small': (400, 300)}

hexc = lambda c: '#%02x%02x%02x' % tuple(int(v) for v in c[:3])
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
results = []


def result(cid, ok, detail):
    status = ok if isinstance(ok, str) else 'pass' if ok else 'FAIL'
    results.append((cid, status, detail))
    print(f'{cid} {status}: {detail}', flush=True)


def plan_of(w, h):
    """The frame at a size: the layout of the fullest content (critique r3, decision 1). S, the
    canvas, the HUD and every position are the same in every state."""
    return INFO['plans'][f'{w}x{h}']


def state_of(still_name):
    """The feed state a still shows (tests/capture.py CASES), or None (black)."""
    kind = still_name.rsplit('-', 1)[0]
    # standbylive: standby's live twin (A22); page27/page12: the Fusion page open on full/skills12
    return {'error': 'ideal', 'waiting': None, 'blank': None, 'standbylive': 'standby',
            'page27': 'full', 'page12': 'skills12'}.get(kind, kind)


def is_page(still_name):
    """A still with the Fusion page open (critique r5, item 3): not the state's resting drawing."""
    return still_name.startswith('page')


def vplan(still_name, w, h):
    """The plan of the still's own state: the frame, with its window and quiet tier heights."""
    st = state_of(still_name)
    return INFO['views'][f'{st}@{w}x{h}']['plan'] if st else plan_of(w, h)


def still(name):
    p = STILLS / f'{name}.png'
    return np.asarray(Image.open(p).convert('RGB')) if p.exists() else None


def native(arr, p):
    """The canvas at 1x by point sampling (the centre of each S x S cell)."""
    S = p['S']
    c = arr[p['oy']:p['oy'] + p['H'] * S, p['ox']:p['ox'] + p['W'] * S]
    return c, c[S // 2::S, S // 2::S]


def renders():
    for path in sorted(STILLS.glob('*.png')):
        name = path.stem
        if name not in capture.CASES:
            continue
        w, h = capture.CASES[name][:2]
        yield name, w, h, np.asarray(Image.open(path).convert('RGB'))


def mask_of(arr, colours):
    m = np.zeros(arr.shape[:2], bool)
    for c in colours:
        m |= np.all(arr == rgb(c), axis=2)
    return m


def bbox(m):
    ys, xs = np.nonzero(m)
    return None if len(xs) == 0 else (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))


# ---- A1 grid ---------------------------------------------------------------------------------
def a1():
    bad, n = [], 0
    for name, w, h, arr in renders():
        p = plan_of(w, h)
        c, nat = native(arr, p)
        S = p['S']
        up = np.repeat(np.repeat(nat, S, 0), S, 1)
        diff = int(np.any(up != c, axis=2).sum())
        n += 1
        if diff:
            bad.append(f'{name} {diff}')
    result('A1', not bad and n > 0, f'{n} stills, 0 off-grid px' if not bad else 'off grid: ' + ', '.join(bad))


# ---- A2 palette ------------------------------------------------------------------------------
def allowed():
    pal = set(json.loads((ART / 'palette.json').read_text())['sprites']) | set(INFO['palette']) | {'#000000'}
    for cols in FONT['colours'].values():
        pal |= set(cols)
    return {c.lower() for c in pal}


def a2():
    ok_set = allowed()
    arr = still('ideal-thor')
    if arr is None:
        return result('A2', False, 'no ideal-thor still')
    cols = {hexc(c) for c in np.unique(arr.reshape(-1, 3), axis=0)}
    stray = sorted(cols - ok_set)
    others = {}
    for name, w, h, a in renders():
        s = {hexc(c) for c in np.unique(a.reshape(-1, 3), axis=0)} - ok_set
        if s:
            others[name] = len(s)
    sb = still('standby-thor')
    sb_cols = {hexc(c) for c in np.unique(sb.reshape(-1, 3), axis=0)} if sb is not None else set()
    ok = len(cols) <= 64 and not stray and not others and sb is not None and len(sb_cols) <= 64 and not (sb_cols - ok_set)
    result('A2', ok, f'ideal-thor {len(cols)} colours, {len(stray)} undeclared; standby-thor {len(sb_cols)} colours, '
           f'{len(sb_cols - ok_set)} undeclared'
           + (f'; undeclared in {others}' if others else '; every still within the declared palette'))


# ---- A3 blue budget --------------------------------------------------------------------------
def blue():
    return INFO['palette'][:18] + ['#00045c']   # the window fill and title bands, the wells


def a3():
    out, ok = [], True
    for k, (w, h) in SECTION5.items():
        arr = still(f'ideal-{k}')
        if arr is None:
            ok = False
            out.append(f'{k} missing')
            continue
        share = mask_of(arr, blue()).mean()
        ok &= share <= 0.20
        out.append(f'{k} {share:.1%}')
    result('A3', ok, ', '.join(out))


# ---- A4 no empty boxes -----------------------------------------------------------------------
def window_rows(nat, win, titled=True):
    """The longest run of window body rows that hold no content (native rows)."""
    x0, y0 = win['x'], win['y']
    hgt = 0
    while y0 + hgt < nat.shape[0] and tuple(nat[y0 + hgt, x0]) == rgb('#f8f8f8'):
        hgt += 1
    body = nat[y0 + (15 if titled else 2):y0 + hgt - 2, x0 + 2:x0 + win['w'] - 2]
    empty = [bool(np.all(row == row[0])) for row in body]
    longest = cur = 0
    for e in empty:
        cur = cur + 1 if e else 0
        longest = max(longest, cur)
    return hgt, longest


def a4():
    out, ok, n = [], True, 0
    for name, w, h, arr in renders():
        if is_page(name) or not any(name.startswith(k) for k in ('ideal', 'empty', 'one', 'full', 'tired70', 'noclock', 'nobag', 'newday', 'skills12')):
            continue
        p = vplan(name, w, h)
        _, nat = native(arr, p)
        hgt, longest = window_rows(nat, p['window'], p['form'] != 'pages')
        n += 1
        if hgt != p['window']['h'] or longest > 6:
            ok = False
            out.append(f'{name} h {hgt} empty run {longest}')
    result('A4', ok and n > 0, f'{n} windows, longest empty run <= 6 native rows' if ok else '; '.join(out))


# ---- A5 hero ---------------------------------------------------------------------------------
INK_BANDS = {k: v[:3] for k, v in FONT['colours'].items()}


def cap_height(nat, b, inks):
    sub = nat[b['y']:b['y'] + b['h'] + 1, b['x']:b['x'] + b['w']]
    m = mask_of(sub, [c for k in inks for c in INK_BANDS[k]])
    bb = bbox(m)
    return 0 if bb is None else bb[3] - bb[1] + 1


def a5():
    """Clock cap height over the other text's: >= 3x at the three target sizes (Simon, 2026-12-09:
    the 3x clock; critique r2 had >= 5x on the Thor and >= 4x at 480 and on the strip); the other
    sizes keep the old >= 2x."""
    out, ok = [], True
    for k, (w, h) in SECTION5.items():
        arr = still(f'ideal-{k}')
        if arr is None:
            ok &= k not in MAIN
            continue
        p = vplan(f'ideal-{k}', w, h)
        _, nat = native(arr, p)
        clock = cap_height(nat, p['day']['clock'], ['pale'])
        hp = cap_height(nat, {'x': p['hudL']['x'] + 42, 'y': p['hudL']['y'] + 12, 'w': 16, 'h': 7}, ['pale'])
        ratio = clock / hp if hp else 0
        need = {'thor': 3.0, 'beside': 3.0, 'strip': 3.0}.get(k, 2.0)
        ok &= ratio >= need
        out.append(f'{k} {clock}/{hp} = {ratio:.1f}x (>= {need:g})')
    result('A5', ok, ', '.join(out))


# ---- A6 eye-first ----------------------------------------------------------------------------
def components(m):
    """Connected components (4-neighbour) of a boolean array: [(size, bbox)]."""
    seen = np.zeros_like(m)
    comps = []
    H, W = m.shape
    for y0, x0 in zip(*np.nonzero(m)):
        if seen[y0, x0]:
            continue
        stack, size, bb = [(y0, x0)], 0, [x0, y0, x0, y0]
        seen[y0, x0] = True
        while stack:
            y, x = stack.pop()
            size += 1
            bb = [min(bb[0], x), min(bb[1], y), max(bb[2], x), max(bb[3], y)]
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < H and 0 <= xx < W and m[yy, xx] and not seen[yy, xx]:
                    seen[yy, xx] = True
                    stack.append((yy, xx))
        comps.append((size, bb))
    return sorted(comps, reverse=True)


def a6():
    path = STILLS / 'ideal-thor.png'
    if not path.exists():
        return result('A6', False, 'no ideal-thor still')
    lum = Image.open(path).convert('L').filter(ImageFilter.GaussianBlur(12))
    small = np.asarray(lum.resize((lum.width // 4, lum.height // 4), Image.BOX)).astype(float)
    m = small >= small.max() / 2
    comps = components(m)
    p = vplan('ideal-thor', 1240, 1080)
    S = p['S']
    c = p['day']['clock']
    cx, cy = (p['ox'] + (c['x'] + c['w'] / 2) * S) / 4, (p['oy'] + (c['y'] + c['h'] / 2) * S) / 4
    size, bb = comps[0]
    first = bb[0] <= cx <= bb[2] and bb[1] <= cy <= bb[3]
    dials = []
    for name, b, dx in (('dial', p['hudL'], 0), ('portrait', p['hudR'], 84)):
        dcx, dcy = (p['ox'] + (b['x'] + dx + 19.5) * S) / 4, (p['oy'] + (b['y'] + 19.5) * S) / 4
        hit = [s for s, q in comps if q[0] <= dcx <= q[2] and q[1] <= dcy <= q[3]]
        dials.append((name, hit[0] if hit else 0))
    # Every blob centred inside the clock's box is the clock's (at 3x the blur joins its digits into
    # 2 or 3 blobs). Critique r2 asked: the largest blob is the clock's, >= 2x the largest outside
    # it. With the 3x clock (Simon, 2026-12-09) the HUD dials (39 native px, the game's own HUD)
    # are the larger single marks, so A6 now asks: the clock's blobs together are >= 1x each HUD
    # dial blob, and >= 2x the largest blob below the HUD band (the panel's own content).
    x0, y0 = (p['ox'] + c['x'] * S) / 4, (p['oy'] + c['y'] * S) / 4
    x1, y1 = x0 + c['w'] * S / 4, y0 + c['h'] * S / 4
    inside = lambda q: x0 <= (q[0] + q[2]) / 2 <= x1 and y0 <= (q[1] + q[3]) / 2 <= y1
    hud_y = (p['oy'] + (p['hudL']['y'] + p['hudL']['h']) * S) / 4
    mine = [s for s, q in comps if inside(q)]
    below = max((s for s, q in comps if not inside(q) and (q[1] + q[3]) / 2 > hud_y), default=0)
    total = sum(mine)
    ratio = total / below if below else float('inf')
    vs_dials = min((total / d for _, d in dials if d), default=float('inf'))
    ok = bool(mine) and ratio >= 2.0 and vs_dials >= 1.0
    result('A6', ok, f'clock: {len(mine)} blobs, {total * 16} px in all; largest blob below the HUD band {below * 16} px: '
           f'{ratio:.2f}x (>= 2); against the HUD dials {vs_dials:.2f}x (>= 1); '
           + ', '.join(f'{n} blob {s * 16} px' for n, s in dials) + f'; largest blob overall {size * 16} px'
           + (' (the clock)' if first else ''))


# ---- A7 HUD fidelity (the g1 capture stays outside the lab) ------------------------------------
def g1_native():
    im = Image.open(G1).convert('RGB')
    xs = [int(240 + (x + .5) * 4.5) for x in range(320)]
    ys = [int((y + .5) * 4.5) for y in range(240)]
    a = np.asarray(im)
    return a[np.ix_(ys, xs)]


GOLD = ['#181000', '#403008', '#503810', '#705010', '#988020', '#c09828', '#e8d038', '#f8f048']


def hud_features(nat, y0, y1, split, right_edge):
    """Feature boxes of the HUD band, native px: (x0, y0, x1, y1) per feature."""
    band = nat[y0:y1]
    f = {}
    left = band[:, :split]

    def put(k, m, dx=0):
        bb = bbox(m)
        if bb:
            f[k] = (bb[0] + dx, bb[1] + y0, bb[2] + dx, bb[3] + y0)
    put('dial', mask_of(left[:, :60], GOLD))
    put('hp-text', mask_of(left, ['#f0f0f8']))
    put('hp-bar', mask_of(left, ['#f8d800', '#f80000']))
    put('bp-bar', mask_of(left, ['#00f850']))
    put('bp-text', mask_of(left, ['#f8f830']))
    text = band[:, split:right_edge - 42]            # the right cluster's text, clear of the portrait
    put('money', mask_of(text, ['#f8e800']), split)
    put('money-digits', mask_of(text, ['#f0f0f8']), split)
    put('fusion', mask_of(text, ['#b8d8f8']), split)
    put('day', mask_of(text, ['#f8f878']), split)
    put('portrait', mask_of(band[:, right_edge - 45:right_edge], GOLD), right_edge - 45)
    return f


def a7():
    p = plan_of(1240, 1080)
    arr = still('ideal-thor')
    detail = []
    # The glyph advance on every HUD string, from the drawn runs (8; the narrow Day line 6).
    glyphs = INFO['views']['ideal@1240x1080']['glyphs']
    band = [g for g in glyphs if g['y'] < p['hudL']['y'] + 40]
    rows = {}
    for g in band:
        rows.setdefault((g['y'], g['x'] < p['hudR']['x']), []).append(g)
    advances = set()
    for gs in rows.values():
        xs = sorted(g['x'] for g in gs)
        advances |= {b - a for a, b in zip(xs, xs[1:]) if b - a <= 8}
    adv_ok = advances <= {6, 8}
    detail.append(f'advances {sorted(advances)} (8; 6 on the narrow Day line)')
    if not G1.exists() or arr is None:
        return result('A7', False, f'needs {G1} on aka and the ideal-thor still')
    _, ours = native(arr, p)
    game = g1_native()
    fo = hud_features(ours, p['hudL']['y'], p['hudL']['y'] + 41, 150, p['hudR']['x'] + p['hudR']['w'])
    fg = hud_features(game, 187, 231, 150, 316)
    # Offsets: left features from the dial's bottom-left; right features from the portrait's
    # bottom-right; the right cluster's left-anchored fields are compared by their top only
    # (the fields are 10 cells, wider than the game's: UI-DIRECTION.md §6.1, §11).
    def rel(f, k, anchor, edge):
        a = f[anchor]
        x = (f[k][0] - a[0]) if edge == 'left' else (f[k][2] - a[2])
        return x, f[k][1] - a[3]
    checks = [('hp-text', 'dial', 'left', True), ('hp-bar', 'dial', 'left', True), ('bp-bar', 'dial', 'left', True),
              ('bp-text', 'dial', 'left', True), ('money-digits', 'portrait', 'right', True),
              ('money', 'portrait', 'right', False), ('fusion', 'portrait', 'right', False), ('day', 'portrait', 'right', True)]
    ok = adv_ok
    for k, anchor, edge, use_x in checks:
        if k not in fo or k not in fg or anchor not in fo or anchor not in fg:
            ok = False
            detail.append(f'{k}: not found ({"ours" if k not in fo else "g1"})')
            continue
        xo, yo = rel(fo, k, anchor, edge)
        xg, yg = rel(fg, k, anchor, edge)
        dx, dy = xo - xg, yo - yg
        good = abs(dy) <= 1 and (abs(dx) <= 1 or not use_x)
        ok &= good
        detail.append(f'{k} d({dx:+d},{dy:+d}){"" if use_x else " (y only)"}{"" if good else " !"}')
    hb = fo.get('hp-bar')
    fill = (hb[2] - hb[0] + 1, hb[3] - hb[1] + 1) if hb else None
    gb = fg.get('hp-bar')
    gfill = (gb[2] - gb[0] + 1, gb[3] - gb[1] + 1) if gb else None
    ok &= fill == (47, 2) and gfill == (47, 2)
    detail.append(f'HP fill {fill} vs g1 {gfill}')
    # The overlay for a person: ours over g1's band at 1x, x4 (written beside g1, never in the lab).
    ov = np.concatenate([game[187:231, :], np.zeros((2, 320, 3), np.uint8),
                         np.pad(ours[p['hudL']['y'] - 2:p['hudL']['y'] + 42, :], ((0, 0), (0, 10), (0, 0)))], 0)
    Image.fromarray(ov).resize((ov.shape[1] * 4, ov.shape[0] * 4), Image.NEAREST).save(G1.parent / 'a7-overlay.png')
    result('A7', ok, '; '.join(detail))


# ---- A8 HP encoding --------------------------------------------------------------------------
def a8():
    arr = still('hp125-thor')
    if arr is None:
        return result('A8', False, 'no hp125-thor still')
    p = plan_of(1240, 1080)
    _, nat = native(arr, p)
    row = nat[p['hudL']['y'] + 22, p['hudL']['x'] + 44:p['hudL']['x'] + 91]
    yellow = int(np.all(row == rgb('#f8d800'), axis=1).sum())
    red = int(np.all(row == rgb('#f80000'), axis=1).sum())
    result('A8', abs(red - 8) <= 1 and yellow + red == 47, f'HP 125/150: yellow {yellow}, red {red} of 47')


# ---- A9 nothing hidden while room is left ----------------------------------------------------
def a9():
    bad, tier, tapped = [], 0, 0
    for key, v in INFO['views'].items():
        name = key.split('@')[0]
        st, m = STATES[name], v['model']
        fixed = {m['skill'][:7] + '...'}
        fixed |= {s for s in v['strings'] if s.endswith('...') and any(f['name'].startswith(s[:-3]) for f in m['perish'])}
        cuts = [s for s in v['strings'] if '...' in s and s not in fixed]
        bag = st.get('bag') or []
        found = (st.get('scrolls') or {}).get('found', [])
        finds = sum(1 for k in ('bincho', 'minku', 'figures', 'armor', 'techniques') if st.get(k, 0) >= 1)
        lost = []
        if v['items'] != min(12, len(bag)):
            lost.append(f'items {v["items"]}/{len(bag)}')
        if v['scrolls'] != len(found):
            lost.append(f'scrolls {v["scrolls"]}/{len(found)}')
        if v['finds'] != finds:
            lost.append(f'finds {v["finds"]}/{finds}')
        # The learned names (critique r5, item 3): all drawn where the names stand in a tier; off
        # it, the declared exemption: the names are one tap away, behind the `Fusion >` row (its
        # count must show).
        skills = len(m['skills'])
        names = sum(1 for r in v['runs'] if r['block'] == 'fusion') - (1 if skills else 0)
        if v['plan'].get('names') == 'tier':
            if names != skills:
                lost.append(f'names {names}/{skills}')
            tier += 1
        elif skills:
            if not any(r['s'] == 'Fusion' for r in v['runs']) or str(skills) not in v['strings']:
                lost.append(f'Fusion > {skills} row missing')
            tapped += 1
        if cuts or lost:
            bad.append(f'{key}: {cuts} {lost}')
    result('A9', not bad, f'{len(INFO["views"])} state x size views: 0 cut or omitted while a row is free; the names drawn '
           f'in {tier} views, one tap away (declared exemption) in {tapped}' + ('' if not bad else '; ' + '; '.join(bad[:6])))


# ---- A10 plan tests --------------------------------------------------------------------------
def a10():
    with tempfile.NamedTemporaryFile('w', suffix='.json') as f:
        json.dump(STATES, f)
        f.flush()
        r = sp.run(['node', str(LAB / 'tests/test-plan.js')], env={**os.environ, 'STATES': f.name},
                   capture_output=True, text=True, timeout=120)
        r2 = sp.run(['node', str(LAB / 'tests/test-r5.js')], env={**os.environ, 'STATES': f.name},
                    capture_output=True, text=True, timeout=120)
    last = [l for l in r.stdout.splitlines() if 'sizes' in l or 'pass' in l or 'failure' in l]
    last2 = [l for l in r2.stdout.splitlines() if 'FAIL' in l or 'round 5' in l or 'give way' in l]
    result('A10', r.returncode == 0 and r2.returncode == 0, '; '.join(last[-2:] + last2[-6:]))


# ---- A11 text budget -------------------------------------------------------------------------
def a11():
    """Words at rest in ideal-thor: <= 35 (critique r5: round 2's 28, plus `Night?`, `Fusion:` and the
    5 learned names). The count on full-thor is reported with no limit."""
    words = ' '.join(INFO['views']['ideal@1240x1080']['strings']).split()
    full = ' '.join(INFO['views']['full@1240x1080']['strings']).split()
    listed = ', '.join(f'{i + 1} `{w}`' for i, w in enumerate(words))
    result('A11', len(words) <= 35, f'{len(words)} words at rest (<= 35): {listed}; full-thor {len(full)} words (no limit)')


# ---- A13 art ---------------------------------------------------------------------------------
def a13():
    sprites = sorted(p for p in ART.glob('*.png'))
    bad = []
    outline_ok = {rgb('#181838'), rgb('#181000'), rgb('#202020'), rgb('#001898'), rgb('#202030')}
    for path in sprites:
        im = np.asarray(Image.open(path).convert('RGBA'))
        a = im[..., 3]
        if not set(np.unique(a)) <= {0, 255}:
            bad.append(f'{path.name}: alpha')
        opaque = a == 255
        cols = {tuple(c) for c in im[opaque][:, :3]}
        if not path.name.startswith('font-') and len(cols) > 16:
            bad.append(f'{path.name}: {len(cols)} colours')
        pad = np.pad(opaque, 1)
        edge = opaque & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
        wrong = {tuple(c) for c in im[edge][:, :3]} - outline_ok
        if wrong:
            bad.append(f'{path.name}: edge not outline {sorted(hexc(c) for c in wrong)[:3]}')
    for group in (['item-bread-0', 'item-bread-1', 'item-bread-2'], ['item-milk-0', 'item-milk-1', 'item-milk-2']):
        ms = [np.asarray(Image.open(ART / f'{g}.png'))[..., 3] == 255 for g in group]
        for i in range(3):
            for j in range(i + 1, 3):
                apart = (ms[i] ^ ms[j]).sum() / (ms[i] | ms[j]).sum()
                if apart < 0.15:
                    bad.append(f'{group[i]}/{group[j]} silhouettes {apart:.0%} apart')
    # The contact sheet: every sprite at 1x and x4 on a dark ground.
    tiles = [Image.open(p).convert('RGBA') for p in sprites if not p.name.startswith('font-')]
    wsum = sum(t.width + 4 for t in tiles)
    sheet = Image.new('RGBA', (wsum * 5 + 8, 48 * 5), (32, 32, 40, 255))
    x = 4
    for t in tiles:
        sheet.alpha_composite(t, (x, 4))
        sheet.alpha_composite(t.resize((t.width * 4, t.height * 4), Image.NEAREST), (wsum + x * 4, 40))
        x += t.width + 4
    LOOK.mkdir(parents=True, exist_ok=True)
    sheet.save(LOOK / 'art-sheet.png')
    result('A13', not bad, f'{len(sprites)} sheets and sprites: alpha 0/1, <= 16 colours, outlined edges, stages apart; '
           f'contact sheet out/look/art-sheet.png' if not bad else '; '.join(bad[:8]))


# ---- A14 no game data ------------------------------------------------------------------------
def a14():
    bad = []
    with tempfile.TemporaryDirectory() as d:
        env = {**os.environ, 'ART_OUT': d}
        for tool in ('tools/make-font.py', 'tools/make-placeholders.py'):
            sp.run([sys.executable, str(LAB / tool)], env=env, check=True, capture_output=True)
        made = {p.name for p in Path(d).iterdir()}
        have = {p.name for p in ART.iterdir()}
        if made != have:
            bad.append(f'art not from the scripts: {sorted(have ^ made)}')
        for n in made & have:
            if n.endswith('.png'):
                if not np.array_equal(np.asarray(Image.open(Path(d) / n)), np.asarray(Image.open(ART / n))):
                    bad.append(f'{n} differs from its script')
            elif (Path(d) / n).read_text() != (ART / n).read_text():
                bad.append(f'{n} differs from its script')
    for p in LAB.rglob('*'):
        rel = p.relative_to(LAB).as_posix()
        if rel.startswith(('out/', 'companion/result', 'companion/target')) or not p.is_file():
            continue
        if re.search(r'\.(ttf|otf|bin|iso|cue|img|mcr|mcd|srm|sav|exe|psx|str|xa|tim)$', rel, re.I):
            bad.append(f'forbidden file {rel}')
        if re.search(r'\.(png|jpe?g|gif|mp4|webm)$', rel, re.I) and not rel.startswith(('view/art/', 'docs/mockup/')):
            bad.append(f'image outside view/art and docs/mockup: {rel}')
    for p in (LAB / 'docs/mockup').glob('*.png'):
        if Image.open(p).size == (1920, 1080):
            bad.append(f'{p.name} has the size of a game capture')
    result('A14', not bad, 'every art file equals its script output; no font, extract, save or capture in the lab'
           if not bad else '; '.join(bad[:6]))


# ---- A16 density (critique r2) ----------------------------------------------------------------
def content_rows(nat):
    """Rows holding any pixel other than the ground (true black)."""
    return np.any(np.any(nat != 0, axis=2), axis=1)


def a16():
    """full (the frame; critique r3, decision 2) at the three target sizes: empty rows <= 33 % of
    the canvas height; no empty run (a gap) and not the rows under the last content row (the
    margin) longer than the even share of the vertical split plus 1 row (plan `share`; 2026-12-09:
    the 3x clock splits the spare evenly over the gaps and the bottom margin; it replaces "no run
    longer than the clock's height" and "at most 12 rows under the last row")."""
    out, ok = [], True
    for k, (w, h) in MAIN.items():
        for st in ('full',):
            name = f'{st}-{k}'
            arr = still(name)
            if arr is None:
                ok = False
                out.append(f'{name} missing')
                continue
            p = vplan(name, w, h)
            _, nat = native(arr, p)
            filled = content_rows(nat)
            empty = ~filled
            longest = max((n for _, n in motion.runs(empty)), default=0)
            below = len(filled) - 1 - int(np.nonzero(filled)[0].max())
            share, most = empty.mean(), p['share'] + 1
            good = share <= 0.33 and longest <= most and below <= most
            ok &= good
            out.append(f'{name} {int(empty.sum())}/{p["H"]} empty ({share:.1%}), longest run {longest}, '
                       f'{below} under the last row (each <= {most}){"" if good else " !"}')
    result('A16', ok, '; '.join(out))


# ---- A17 empty columns inside a tier (critique r2) --------------------------------------------
def bands(p):
    """The text rows of the day tier and the lower tiers, as (name, y0, y1, x0, x1, exempt cols).
    A row is a line of blocks side by side: the clock line (with an inline tiredness), the ruler
    with its hour labels, and the bottom tier (the window and the quiet tier; the gap between them
    is exempt). Critique r3: a label-and-value row (word left, value right) is one unit, exempt
    inside itself: the finds rows, and the tiredness row on its own row (`Tired` and its gauge,
    right-aligned), which is therefore not a band. The quiet tier is one band, so a grid column
    is not a gap."""
    d, x0, x1 = p['day'], p['col']['x'], p['col']['right'] - 1
    c, r, lb = d['clock'], d['ruler'], d['labels']
    out = [('clock line', c['y'], c['y'] + c['h'] - 1, x0, x1, None)]
    out.append(('ruler and labels', r['y'], lb['y'] + 7, x0, x1, None))
    win, q = p['window'], p['quiet']
    if p['form'] == 'row':
        y1 = max(win['y'] + win['h'], q['y'] + q['h']) - 1
        out.append(('bottom tier', win['y'], y1, x0, x1, (win['x'] + win['w'], q['x'] - 1)))
    elif p['form'] == 'stack':
        out.append(('window', win['y'], win['y'] + win['h'] - 1, x0, x1, None))
        if p['quietL']['rows']:
            out.append(('quiet tier', q['y'], q['y'] + q['h'] - 1, x0, x1, None))
    elif p['form'] == 'strip' and p['quietL']['rows']:
        out.append(('quiet tier', q['y'], q['y'] + q['h'] - 1, x0, x1, None))
    if p.get('names') == 'tier' and p['fusion']['h']:
        fz = p['fusion']
        out.append(('fusion tier', fz['y'], fz['y'] + fz['h'] - 1, x0, x1, None))
    return out


def a17():
    """Inside the content column, along each text row of the day tier and the bottom tier: the
    longest run of empty columns between two ink runs <= 48 native on the Thor, scaled by the
    canvas width elsewhere. Critique r5: the run after a row's last ink (the left-aligned clock
    line's ragged end, the `Standby` slot) is not between two ink runs."""
    out, ok = [], True
    for k, (w, h) in MAIN.items():
        for st in ('ideal', 'full'):
            name = f'{st}-{k}'
            arr = still(name)
            if arr is None:
                ok = False
                out.append(f'{name} missing')
                continue
            p = vplan(name, w, h)
            _, nat = native(arr, p)
            limit = 48 * p['W'] // 310
            worst = (0, '')
            for label, y0, y1, x0, x1, ex in bands(p):
                cols = np.any(np.any(nat[y0:y1 + 1, x0:x1 + 1] != 0, axis=2), axis=0)
                if ex:
                    cols[ex[0] - x0:ex[1] - x0 + 1] = True
                inked = np.nonzero(cols)[0]
                inner = cols[inked[0]:inked[-1] + 1] if len(inked) else cols[:0]
                longest = max((n for _, n in motion.runs(~inner)), default=0)
                worst = max(worst, (longest, label))
            good = worst[0] <= limit
            ok &= good
            out.append(f'{name} {worst[0]} ({worst[1]}; <= {limit}){"" if good else " !"}')
    result('A17', ok, '; '.join(out))


# ---- A18 shared column (critique r2; every state since r3) ------------------------------------
def framed_stills():
    """Every still at a target size that shows a state (blank and waiting are black)."""
    sizes = {v: k for k, v in MAIN.items()}
    for name, w, h, arr in renders():
        if (w, h) in sizes and state_of(name) and not is_page(name):
            yield name, sizes[(w, h)], w, h, arr


def a18():
    """The left and right edges of every tier's outer box, measured on the pixels (the clock at its
    first ink column, its outline included): left edges only {the dial, the column, the quiet
    tier}; right edges only {the column's end, the portrait dial's end}. 0 px tolerance. Every
    state at the three target sizes (critique r3, decision 2). Two readings: the now marker is
    left out (it travels along the ruler and overhangs it by its half width, 4 px, at 00:00 and
    23:45: a pointer, not a tier's edge); in the row form with no quiet tier the bottom tier is the
    window alone, measured on the window's own box. One more column line (critique r4, finding 3):
    the `Day:` row's value, or `--` with no clock, has its last ink column on the portrait's x - 4
    (x 263 on the Thor), in every state."""
    day_inks = [c for k in FONT['narrow_inks'] for c in INK_BANDS[k]]
    out, ok, n = [], True, 0
    for name, k, w, h, arr in framed_stills():
        n += 1
        p = vplan(name, w, h)
        _, nat = native(arr, p)
        nat = nat.copy()
        mk, r = INFO['views'][f'{state_of(name)}@{w}x{h}']['marker'], p['day']['ruler']
        if mk:   # blank only the marker's overhang, the columns outside the ruler
            rows = slice(mk['y'], mk['y'] + mk['h'])
            nat[rows, max(0, mk['x']):r['x']] = 0
            nat[rows, r['x'] + r['w']:mk['x'] + mk['w']] = 0
        d, x0, x1 = p['day'], p['col']['x'], p['col']['right'] - 1
        dial_l, port_r = p['hudL']['x'], p['hudR']['x'] + p['hudR']['w'] - 1
        left_ok, right_ok = {dial_l, x0, p['quiet']['x']}, {x1, port_r}
        tiers = []   # (name, y0, y1, cx0, cx1, check left, check right, extra right edges)
        day_y1 = d['labels']['y'] + 7
        win, q = p['window'], p['quiet']
        if p['form'] == 'strip':
            # side by side: the day column holds the clock, ruler and quiet tier; the window
            # and the HUD clusters are their own columns (their edges are their own boxes).
            left_ok |= {win['x']}
            right_ok |= {win['x'] + win['w'] - 1}
            tiers += [('HUD left', 0, p['H'] - 1, 0, p['hudL']['x'] + p['hudL']['w'] - 1, True, False, ()),
                      ('day column', 0, p['H'] - 1, x0 - 4, x1 + 4, True, True, ()),
                      ('window', 0, p['H'] - 1, win['x'], win['x'] + win['w'] - 1, True, True, ()),
                      ('HUD right', 0, p['H'] - 1, p['hudR']['x'], p['W'] - 1, False, True, ())]
        else:
            if p['form'] == 'row':
                tiers.append(('HUD band', p['hudL']['y'], p['hudL']['y'] + p['hudL']['h'] - 1, 0, p['W'] - 1, True, True, ()))
            else:
                tiers += [('HUD left', p['hudL']['y'], p['hudL']['y'] + 39, 0, p['W'] - 1, True, False, ()),
                          ('HUD right', p['hudR']['y'], p['hudR']['y'] + 39, 0, p['W'] - 1, False, True, ())]
            tiers.append(('day tier', d['box']['y'], day_y1, 0, p['W'] - 1, True, True, ()))
            rows = p['quietL']['rows']
            if p['form'] == 'row':
                bottom = max(win['y'] + win['h'], q['y'] + q['h'] if rows else 0) - 1
                tiers.append(('bottom tier', win['y'], bottom, 0, p['W'] - 1, True, True,
                              () if rows else (win['x'] + win['w'] - 1,)))
            else:
                tiers.append(('window', win['y'], win['y'] + win['h'] - 1, 0, p['W'] - 1, True, True, ()))
                if rows:
                    tiers.append(('quiet tier', q['y'], q['y'] + q['h'] - 1, 0, p['W'] - 1, True, True, ()))
            if p.get('names') == 'tier' and p['fusion']['h']:   # a ragged paragraph: its left edge only
                fz = p['fusion']
                tiers.append(('fusion tier', fz['y'], fz['y'] + fz['h'] - 1, 0, p['W'] - 1, True, False, ()))
        bad = []
        for label, y0, y1, cx0, cx1, cl, cr, more in tiers:
            region = nat[y0:y1 + 1, max(0, cx0):cx1 + 1]
            xs = np.nonzero(np.any(np.any(region != 0, axis=2), axis=0))[0]
            if not len(xs):
                continue
            lx, rx = int(xs.min()) + max(0, cx0), int(xs.max()) + max(0, cx0)
            if (cl and lx not in left_ok) or (cr and rx not in right_ok | set(more)):
                bad.append(f'{label} {lx}..{rx}')
        if p['inline'] and INFO['views'][f'{state_of(name)}@{w}x{h}']['model']['tired'] is not None:
            c = d['clock']   # the stacked unit starts on the clock's end + 12 (critique r5, item 1)
            band = nat[d['tired']['y']:c['y'] + c['h'], c['x'] + c['w']:x1 + 1]
            xs = np.nonzero(np.any(np.any(band != 0, axis=2), axis=0))[0]
            unit_x = int(xs.min()) + c['x'] + c['w'] if len(xs) else None
            if unit_x != c['x'] + c['w'] - 1 + 12:
                bad.append(f'stacked unit at {unit_x} (clock end + 12 = {c["x"] + c["w"] - 1 + 12})')
        day_end = None
        if 'hudR' in p:   # the Day row: its ink between the cluster's left edge and the portrait
            R = p['hudR']
            ink = mask_of(nat[R['y'] + 32:R['y'] + 41, R['x']:R['x'] + 84], day_inks)
            xs = np.nonzero(ink.any(axis=0))[0]
            got = int(xs.max()) + R['x'] if len(xs) else None
            day_end = R['x'] + 80
            if got != day_end:
                bad.append(f'Day row last ink {got} (not {day_end})')
        ok &= not bad
        if bad or name.startswith(('full', 'noclock')):
            out.append(f'{name} left {sorted(left_ok)}, right {sorted(right_ok)}, Day row {day_end}: '
                       + (f'{len(tiers)} tiers on them' if not bad else 'off: ' + ', '.join(bad)))
    result('A18', ok and n > 0, f'{n} stills (every state at the 3 target sizes){"" if ok else ", some off"}; ' + '; '.join(out))


# ---- A21 the frame (critique r3) ---------------------------------------------------------------
def a21():
    """In every state at the three target sizes and in every frame of the take: the top y of the
    clock, the ruler, the window and the quiet tier's first row, and the left x of every column
    (and the HUD clusters' outer edges), measured on the pixels, equal `full`'s at the same size;
    0 px (tests/look_frame.py)."""
    out, ok, n = [], True, 0
    ref = {}
    for k, (w, h) in MAIN.items():
        arr = still(f'full-{k}')
        if arr is None:
            return result('A21', False, f'no full-{k} still')
        fp = plan_of(w, h)
        _, nat = native(arr, fp)
        ref[k] = frame.measure(nat, fp)
        out.append(f'full-{k}: ' + ', '.join(f'{key} {v}' for key, v in ref[k].items()))
    for name, k, w, h, arr in framed_stills():
        fp, view = plan_of(w, h), INFO['views'][f'{state_of(name)}@{w}x{h}']
        _, nat = native(arr, fp)
        off = 0 if view['model']['min'] is not None else frame.clock_offset(ART, '--:--', fp['m'])
        got = frame.measure(nat, fp, off)
        diff, absent = frame.compare(got, ref[k])
        n += 1
        if diff:
            ok = False
            out.append(f'{name} off: ' + ', '.join(f'{key} {g} (full {r})' for key, g, r in diff))
        elif absent:
            out.append(f'{name}: {", ".join(absent)} not measured (nothing drawn there, or under the now marker)')
    for name, w, h, arr in renders():   # the Fusion page: its first row on the page's top (r5)
        if not is_page(name):
            continue
        fp = plan_of(w, h)
        _, nat = native(arr, fp)
        pg = fp['page']
        ys = np.nonzero(np.any(np.any(nat[pg['y'] - 4:pg['y'] + pg['h'], pg['x'] - 1:pg['x'] + pg['w'] + 1] != 0, axis=2), axis=1))[0]
        top = int(ys.min()) + pg['y'] - 4 if len(ys) else None
        n += 1
        ok &= top == pg['y']
        out.append(f'{name}: page first row {top} (page top {pg["y"]})')
    mp4 = OUT / 'take/take-1240x1080.mp4'
    if not mp4.exists():
        return result('A21', False, f'no take at {mp4}')
    fp = plan_of(1240, 1080)
    S = fp['S']
    frames = measured = 0
    first = last = None
    keys, offs, seen = {}, [], {}
    # A change ring (critique r5, item 5) is a 2-frame mark 1 px outside its unit, not a tier's
    # edge: round each ring's frames the quiet tier's and the Fusion tier's first row are not read.
    _, off = take()
    ringed = set()
    if off is not None:
        for at, _, _ in r5.expected_rings(sys.modules[__name__]):
            f0 = round((at - off) * 30)
            ringed |= set(range(f0 - 2, f0 + 6))
    for i, f in enumerate(motion.frames(mp4, 1240, 1080)):
        frames += 1
        nat = f[fp['oy'] + S // 2:fp['oy'] + fp['H'] * S:S, fp['ox'] + S // 2:fp['ox'] + fp['W'] * S:S]
        got = frame.measure(nat, fp, video=True)
        if i in ringed:
            for key in ('quiet y', 'quiet x', 'fusion y'):
                got.pop(key, None)
        if 'ruler y' not in got:
            continue   # black: the waiting state before the feed, or after the feed stops
        measured += 1
        first = i if first is None else first
        last = i
        for key in got:
            seen[key] = seen.get(key, 0) + 1
        diff, _ = frame.compare(got, ref['thor'])
        for key, g, r in diff:
            keys[key] = keys.get(key, 0) + 1
            if keys[key] <= 2:
                offs.append(f'{i / 30:.2f} s {key} {g} (full {r})')
    ok &= measured > 0 and not keys
    black = (f'{first} black before the feed, {frames - 1 - last} after it stops ({(last + 1) / 30:.2f} s on)'
             if measured else 'all black')
    out.append(f'take: {measured} of {frames} frames measured (the rest: {black}), '
               + ('every position equal to full-thor' if not keys else f'off: {keys} {offs}')
               + ' (frames measured per position: ' + ', '.join(f'{k} {n}' for k, n in seen.items()) + ')')
    result('A21', ok and n > 0, f'{n} stills and the take; ' + '; '.join(out))


# ---- A19 a mark explains itself (critique r2) -------------------------------------------------
def a19():
    """Walk the draw list: every icon, bar, gauge and glyph-icon shares its row (the 14 px band
    round its centre) and its block with a text run that names it or gives its value. The exempt
    list is closed: the HUD dials, the HUD bars, the now marker and item icons in wells."""
    closed = {'the HUD dial', 'the HUD bar', 'named by the clock', 'an item in its well'}
    bad, n, ex, views = [], 0, 0, 0
    for key, v in INFO['views'].items():
        views += 1
        for mk in v['marks']:
            if mk['exempt']:
                ex += 1
                if mk['exempt'] not in closed:
                    bad.append(f'{key}: {mk["kind"]} exempt as "{mk["exempt"]}"')
                continue
            n += 1
            cy = mk['y'] + mk['h'] / 2
            named = [r['s'] for r in v['runs'] if r['block'] == mk['block'] and r['page'] == mk['page']
                     and r['y'] < cy + 7 and r['y'] + r['h'] > cy - 7]
            need = {'night span': 'Night?', 'tiredness gauge': 'Tired'}.get(mk['kind'])   # critique r5
            if not named or (need and need not in named):
                bad.append(f'{key}: {mk["kind"]} at {mk["x"]},{mk["y"]}')
    ideal = INFO['views']['ideal@1240x1080']
    pairs = []
    for mk in ideal['marks']:
        if mk['exempt']:
            continue
        cy = mk['y'] + mk['h'] / 2
        words = [r['s'] for r in ideal['runs'] if r['block'] == mk['block'] and r['y'] < cy + 7 and r['y'] + r['h'] > cy - 7]
        pairs.append(f'{mk["kind"]}: {" ".join(words)}')
    result('A19', not bad, f'{n} marks in {views} state x size views, {len(bad)} unexplained, {ex} on the closed exempt list; '
           f'ideal-thor: {"; ".join(pairs)}' + ('' if not bad else ' | ' + '; '.join(bad[:6])))


# ---- A15, A20: the direction's review --------------------------------------------------------
PENDING = 'pending direction review'


def a15():
    result('A15', PENDING, 'the taste pass is the direction\'s to write (critique r2); a builder\'s self-review is a note, not a pass')


def a20():
    result('A20', PENDING, 'the direction\'s A15 review shows one crop per stress case at each target size; '
           'the renders are in out/stills/ (the stress set of §11 at 1240x1080, 480x1080 and 1320x260)')


_TAKE = {}


def take():
    """The take point-sampled to the Thor's native canvas, and its feed offset (read once)."""
    if 'v' not in _TAKE:
        _TAKE['v'] = r5.take_frames(sys.modules[__name__])
    return _TAKE['v']


def a12():
    """The motion rows (tests/look_motion.py); the ring's 2 cells are A23's, and a ring's burst is
    not an at-rest change. Critique r5: the standby hold and exit (tests/look_r5.py)."""
    mod = sys.modules[__name__]
    timeline = [(at, p) for at, p in INFO['session']]
    rings = sorted({at for at, _, _ in r5.expected_rings(mod)})
    ok, detail = motion.check(OUT / 'take/take-1240x1080.mp4', timeline, INFO['views']['newday@1240x1080']['plan'], rings=rings)
    frames, off = take()
    ok2, d2 = r5.standby_timing(mod, frames, off)
    result('A12', ok and ok2, detail + '; ' + d2)


def a23():
    frames, off = take()
    r5.a23(sys.modules[__name__], frames, off)


def main():
    want = {a for a in sys.argv[1:] if a} or {f'A{i}' for i in range(1, 25)}   # aka.sh passes '' with no args
    checks = {'A1': a1, 'A2': a2, 'A3': a3, 'A4': a4, 'A5': a5, 'A6': a6, 'A7': a7, 'A8': a8, 'A9': a9,
              'A10': a10, 'A11': a11, 'A12': a12, 'A13': a13, 'A14': a14, 'A15': a15,
              'A16': a16, 'A17': a17, 'A18': a18, 'A19': a19, 'A20': a20, 'A21': a21,
              'A22': lambda: r5.a22(sys.modules[__name__]), 'A23': a23, 'A24': lambda: r5.a24(sys.modules[__name__])}
    for k, f in checks.items():
        if k in want:
            try:
                f()
            except Exception as e:   # a check that cannot run fails, with its reason
                result(k, False, f'error: {e!r}')
    LOOK.mkdir(parents=True, exist_ok=True)
    rows = ['| Check | Result | Detail |', '|---|---|---|'] + [f'| {c} | {r} | {d} |' for c, r, d in results]
    (LOOK / 'report.md').write_text('\n'.join(rows) + '\n')
    sys.exit(0 if results and all(r in ('pass', PENDING) for _, r, _ in results) else 1)


if __name__ == '__main__':
    main()
