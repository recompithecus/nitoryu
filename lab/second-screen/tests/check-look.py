#!/usr/bin/env nix-shell
#! nix-shell -i python3 -p python3 python3Packages.pillow python3Packages.numpy nodejs ffmpeg
"""The acceptance bar A1-A15 of UI-DIRECTION.md §13, run on aka against the renders.

Usage (from zao): tools/aka.sh tests/check-look.py [A1 A2 ...]
Reads out/stills/*.png (tests/capture.py stills) and out/take/take-1240x1080.mp4 (capture.py
take). Writes out/look/report.md and out/look/art-sheet.png (A13). A7 reads the g1 capture from
$G1 (default ~/musashi-evidence/g1-first-control.png, outside the lab) and writes its overlay
next to it: game pixels never enter the lab or out/. Exit 1 when a check fails."""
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
G1 = Path(os.environ.get('G1', '~/musashi-evidence/g1-first-control.png')).expanduser()
ART = LAB / 'view/art'


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


capture = load('capture', LAB / 'tests/capture.py')
motion = load('look_motion', LAB / 'tests/look_motion.py')
STATES = json.loads(sp.run([sys.executable, str(LAB / 'tests/states.py')], capture_output=True, text=True, check=True).stdout)
SIZES = sorted({(c[0], c[1]) for c in capture.CASES.values()})
INFO = json.loads(sp.run(['node', str(LAB / 'tests/look-info.js')], input=json.dumps({'sizes': SIZES, 'states': STATES}),
                         capture_output=True, text=True, check=True).stdout)
FONT = json.loads((ART / 'font.json').read_text())
SECTION5 = {'thor': (1240, 1080), 'beside': (480, 1080), 'strip': (1320, 260), 'half': (620, 540),
            'portrait': (1080, 1240), 'phone': (412, 915), 'small': (400, 300)}

hexc = lambda c: '#%02x%02x%02x' % tuple(int(v) for v in c[:3])
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
results = []


def result(cid, ok, detail):
    results.append((cid, 'pass' if ok else 'FAIL', detail))
    print(f'{cid} {"pass" if ok else "FAIL"}: {detail}', flush=True)


def plan_of(w, h):
    return INFO['plans'][f'{w}x{h}']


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
    ok = len(cols) <= 64 and not stray and not others
    result('A2', ok, f'ideal-thor {len(cols)} colours, {len(stray)} undeclared'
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
def window_rows(nat, win):
    """The longest run of window body rows that hold no content (native rows)."""
    x0, y0 = win['x'], win['y']
    hgt = 0
    while y0 + hgt < nat.shape[0] and tuple(nat[y0 + hgt, x0]) == rgb('#f8f8f8'):
        hgt += 1
    body = nat[y0 + 15:y0 + hgt - 2, x0 + 2:x0 + win['w'] - 2]
    empty = [bool(np.all(row == row[0])) for row in body]
    longest = cur = 0
    for e in empty:
        cur = cur + 1 if e else 0
        longest = max(longest, cur)
    return hgt, longest


def a4():
    out, ok, n = [], True, 0
    for name, w, h, arr in renders():
        if not any(name.startswith(k) for k in ('ideal', 'empty', 'one', 'full', 'tired70', 'noclock', 'nobag', 'newday')):
            continue
        p = plan_of(w, h)
        _, nat = native(arr, p)
        hgt, longest = window_rows(nat, p['window'])
        n += 1
        if hgt < 60 or longest > 6:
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
    out, ok = [], True
    for k, (w, h) in SECTION5.items():
        arr = still(f'ideal-{k}')
        if arr is None:
            continue
        p = plan_of(w, h)
        _, nat = native(arr, p)
        clock = cap_height(nat, p['day']['clock'], ['pale'])
        hp = cap_height(nat, {'x': p['hudL']['x'] + 42, 'y': p['hudL']['y'] + 12, 'w': 16, 'h': 7}, ['pale'])
        ratio = clock / hp if hp else 0
        need = 2.5 if k == 'thor' else 2.0
        ok &= ratio >= need
        out.append(f'{k} {clock}/{hp} = {ratio:.1f}x')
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
    p = plan_of(1240, 1080)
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
    ok = first and all(d < size for _, d in dials)
    w_px, h_px = (bb[2] - bb[0] + 1) * 4, (bb[3] - bb[1] + 1) * 4
    result('A6', ok, f'largest blob {w_px}x{h_px} px ({size * 16} px area) is {"the clock" if first else "not the clock"}; '
           + ', '.join(f'{n} blob {s * 16} px' for n, s in dials))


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
    bad = []
    for key, v in INFO['views'].items():
        name = key.split('@')[0]
        st, m = STATES[name], v['model']
        fixed = {m['skill'][:7] + '...'}
        if m.get('soon'):
            fixed |= {s for s in v['strings'] if s.endswith('...') and m['soon']['name'].startswith(s[:-3])}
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
        if cuts or lost:
            bad.append(f'{key}: {cuts} {lost}')
    result('A9', not bad, f'{len(INFO["views"])} state x size views: 0 cut or omitted while a row is free'
           + ('' if not bad else '; ' + '; '.join(bad[:6])))


# ---- A10 plan tests --------------------------------------------------------------------------
def a10():
    with tempfile.NamedTemporaryFile('w', suffix='.json') as f:
        json.dump(STATES, f)
        f.flush()
        r = sp.run(['node', str(LAB / 'tests/test-plan.js')], env={**os.environ, 'STATES': f.name},
                   capture_output=True, text=True, timeout=120)
    last = [l for l in r.stdout.splitlines() if 'sizes' in l or 'pass' in l or 'failure' in l]
    result('A10', r.returncode == 0, '; '.join(last[-2:]))


# ---- A11 text budget -------------------------------------------------------------------------
def a11():
    words = ' '.join(INFO['views']['ideal@1240x1080']['strings']).split()
    result('A11', len(words) <= 23, f'{len(words)} words at rest: {" ".join(words)}')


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


# ---- A15 taste pass --------------------------------------------------------------------------
def a15():
    text = (LAB / 'docs/UI-CRITIQUE.md').read_text()
    m = re.search(r'^## Round 2.*?$(.*?)(?=^## |\Z)', text, re.M | re.S)
    ok = bool(m and re.search(r'\*\*Verdict', m.group(1)))
    result('A15', ok, 'round 2 verdict written in docs/UI-CRITIQUE.md' if ok else 'no round 2 verdict in docs/UI-CRITIQUE.md')


def main():
    want = {a for a in sys.argv[1:] if a} or {f'A{i}' for i in range(1, 16)}   # aka.sh passes '' with no args
    checks = {'A1': a1, 'A2': a2, 'A3': a3, 'A4': a4, 'A5': a5, 'A6': a6, 'A7': a7, 'A8': a8, 'A9': a9,
              'A10': a10, 'A11': a11, 'A12': lambda: result('A12', *motion.check(OUT / 'take/take-1240x1080.mp4', plan_of(1240, 1080))),
              'A13': a13, 'A14': a14, 'A15': a15}
    for k, f in checks.items():
        if k in want:
            try:
                f()
            except Exception as e:   # a check that cannot run fails, with its reason
                result(k, False, f'error: {e!r}')
    LOOK.mkdir(parents=True, exist_ok=True)
    rows = ['| Check | Result | Detail |', '|---|---|---|'] + [f'| {c} | {r} | {d} |' for c, r, d in results]
    (LOOK / 'report.md').write_text('\n'.join(rows) + '\n')
    sys.exit(0 if results and all(r == 'pass' for _, r, _ in results) else 1)


if __name__ == '__main__':
    main()
