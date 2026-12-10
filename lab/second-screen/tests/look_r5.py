"""Round 5 checks of UI-CRITIQUE.md ("Round 5 (spec)"), called by tests/check-look.py:

  a22(ck)  standby: on `standby-*` every clock pixel is an ink.quiet colour, `Standby` stands in
           its slot (Thor, strip), and every pixel outside the clock and the word equals the live
           twin `standbylive-*` (the same state drawn as field): 0 differing px. `sbnoclock-*`:
           `--:--` quiet and the word.
  a23(ck)  the change ring on the take: every finds, scroll and skill change of the session gives
           one ring of 2 cells (+-1) round its unit; a unit that only moved gives none.
  a24(ck)  the night span on every still that shows a state at the target sizes: the ruler's well
           (rows r+2..r+5) equals the spec pixel for pixel (#181838 in the two ranges, the ticks
           inside #404040, the 6 h and 18 h ticks gold.0), the now marker's columns blanked;
           `Night?` ends on the ruler's end.
  standby_timing(ck, mp4, off)  for A12: after the first standby line the clock stays pale for
           30 cells (+-1) and turns quiet in one cell; it is pale again within one cell of the
           first field line; a standby under 1 s changes nothing.
ck is the check-look module (its helpers: still, native, plan_of, INFO, SESSION, MAIN, result, motion)."""
import numpy as np

FPS = 30
QUIET = {(0x78, 0x78, 0xb8), (0x18, 0x18, 0x38)}


def _rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def a22(ck):
    out, ok = [], True
    for k, (w, h) in ck.MAIN.items():
        sb, live = ck.still(f'standby-{k}'), ck.still(f'standbylive-{k}')
        if sb is None or live is None:
            ok = False
            out.append(f'{k}: missing standby or standbylive still')
            continue
        p = ck.plan_of(w, h)
        _, ns = ck.native(sb, p)
        _, nl = ck.native(live, p)
        c, slot, m = p['day']['clock'], p['day']['standby'], p['m']
        allow = np.zeros(ns.shape[:2], bool)
        allow[c['y'] - 1:c['y'] + c['h'] + 1, c['x'] - m - 1:c['x'] + c['w'] + 1] = True
        if slot:
            allow[slot['y'] - 1:slot['y'] + slot['h'] + 1, slot['x'] - 1:slot['x'] + slot['w'] + 1] = True
        diff = np.any(ns != nl, axis=2)
        outside = int((diff & ~allow).sum())
        clock = ns[c['y']:c['y'] + c['h'], c['x'] - m:c['x'] + c['w']].reshape(-1, 3)
        lit = [tuple(int(v) for v in px) for px in clock if px.any()]
        not_quiet = sum(1 for px in lit if px not in QUIET)
        word = 0
        if slot:
            box = ns[slot['y']:slot['y'] + slot['h'], slot['x']:slot['x'] + slot['w']].reshape(-1, 3)
            word = sum(1 for px in box if tuple(int(v) for v in px) == (0x78, 0x78, 0xb8))
        good = outside == 0 and lit and not_quiet == 0 and (word > 0) == bool(slot)
        ok &= good
        out.append(f'standby-{k}: {outside} px differ outside the clock and the word, clock {len(lit)} px '
                   f'({not_quiet} not ink.quiet), Standby {"at x " + str(slot["x"]) + f" ({word} ink px)" if slot else "none (no free run)"}'
                   + ('' if good else ' !'))
        nc = ck.still(f'sbnoclock-{k}')
        if nc is not None:
            _, nn = ck.native(nc, p)
            clock = nn[c['y'] - 2:c['y'] + c['h'], c['x'] - m:c['x'] + c['w']].reshape(-1, 3)
            bad = sum(1 for px in clock if px.any() and tuple(int(v) for v in px) not in QUIET)
            word = 0
            if slot:
                box = nn[slot['y']:slot['y'] + slot['h'], slot['x']:slot['x'] + slot['w']].reshape(-1, 3)
                word = sum(1 for px in box if tuple(int(v) for v in px) == (0x78, 0x78, 0xb8))
            good = bad == 0 and (word > 0) == bool(slot)
            ok &= good
            out.append(f'sbnoclock-{k}: `--:--` {bad} px not ink.quiet, Standby {word} px' + ('' if good else ' !'))
    ck.result('A22', ok, '; '.join(out))


def _expected_well(p):
    """The ruler's well rows r+2..r+5 as the spec draws them: (rows, cols) of RGB."""
    r, P = p['day']['ruler'], p['pitch']
    x0 = r['x'] + 2
    wl = np.zeros((4, r['w'] - 4, 3), int)
    wl[:] = _rgb('#404040')
    for a, b in ((r['x'] + 2, r['x'] + 6 * P - 1), (r['x'] + 18 * P + 1, r['x'] + r['w'] - 3)):
        wl[:, a - x0:b - x0 + 1] = _rgb('#181838')
    for hr in range(1, 24):
        x = r['x'] + hr * P - x0
        long = hr % 6 == 0
        night = hr < 6 or hr > 18
        rows = slice(0, 4) if long else slice(2, 4)
        wl[rows, x] = _rgb('#404040') if night else _rgb('#181000')
    return wl


def a24(ck):
    out, ok, n = [], True, 0
    for name, k, w, h, arr in ck.framed_stills():
        p = ck.vplan(name, w, h)
        _, nat = ck.native(arr, p)
        r = p['day']['ruler']
        got = nat[r['y'] + 2:r['y'] + 6, r['x'] + 2:r['x'] + r['w'] - 2].astype(int)
        want = _expected_well(p)
        mask = np.ones(want.shape[:2], bool)
        mk = ck.INFO['views'][f'{ck.state_of(name)}@{w}x{h}']['marker']
        if mk:
            a, b = max(0, mk['x'] - r['x'] - 2), mk['x'] + mk['w'] - r['x'] - 2
            mask[:, a:max(a, b)] = False
        bad = int((np.any(got != want, axis=2) & mask).sum())
        lab = nat[p['day']['labels']['y']:p['day']['labels']['y'] + 9, r['x']:r['x'] + r['w'] + 4]
        xs = np.nonzero(np.any(np.any(lab != 0, axis=2), axis=0))[0]
        end = int(xs.max()) + r['x'] if len(xs) else None
        good = bad == 0 and end == r['x'] + r['w'] - 1
        ok &= good
        n += 1
        if not good or name.startswith('ideal'):
            out.append(f'{name}: {bad} well px off the spec; Night? ends on {end} (ruler end {r["x"] + r["w"] - 1})'
                       + ('' if good else ' !'))
    ck.result('A24', ok and n > 0, f'{n} stills; ' + '; '.join(out))


def _model(st):
    f = st.get('fusion') or {}
    sc = st.get('scrolls') or {}
    return {'finds': {k: min(99, st.get(k, 0)) for k in ('bincho', 'minku', 'figures', 'armor', 'techniques') if st.get(k, 0) >= 1},
            'found': list(sc.get('found') or []), 'equipped': sc.get('equipped'),
            'skills': [x if isinstance(x, str) else x.get('id') for x in (f.get('learned') or [])]}


def expected_rings(ck):
    """[(feed seconds, key, step index)]: the arrivals the session makes (field lines only; none on
    the first line): a finds count, a found scroll, the equipped scroll, a learned skill."""
    out, prev = [], None
    for i, (at, st) in enumerate(ck.SESSION):
        if st.get('scene') != 'field':
            continue
        m = _model(st)
        if prev is not None:
            for kk, n in m['finds'].items():
                if prev['finds'].get(kk) != n:
                    out.append((at, f'find:{kk}', i))
            for s in m['found']:
                if s not in prev['found'] and s != m['equipped']:
                    out.append((at, f'scroll:{s}', i))
            if m['equipped'] and m['equipped'] != prev['equipped']:
                out.append((at, 'lumina', i))
            for s in m['skills']:
                if s not in prev['skills']:
                    out.append((at, f'skill:{s}', i))
        prev = m
    return out


def _ring_frames(frames, p, u, f0, f1):
    """Per frame in [f0, f1): is a ring drawn round the unit u? frames are native (point-sampled)."""
    xs = list(range(max(0, u['x'] - 1), u['x'] + u['w'] + 1))
    rows = [u['y'] - 1, u['y'] + u['h']]
    on = []
    for i in range(max(0, f0), min(f1, len(frames))):
        f = frames[i]
        lit = [(f[y, xs].min(axis=1) > 180).mean() for y in rows]
        on.append(min(lit) >= 0.7)
    return on


def take_frames(ck):
    """The take's frames, point-sampled to the Thor's native canvas (the frame plan's S, ox, oy),
    and the feed offset (feed seconds minus take seconds) from the one run of lit ruler ticks."""
    mp4 = ck.OUT / 'take/take-1240x1080.mp4'
    if not mp4.exists():
        return None, None
    fp = ck.plan_of(1240, 1080)
    S, ox, oy = fp['S'], fp['ox'], fp['oy']
    probe = ck.motion.Probe(ck.INFO['views']['newday@1240x1080']['plan'], 1240, 1080)
    natives, lit = [], []
    for f in ck.motion.frames(mp4, 1240, 1080):
        natives.append(f[oy + S // 2:oy + fp['H'] * S:S, ox + S // 2:ox + fp['W'] * S:S].copy())
        lit.append(probe.measure(f, None)[0] > 200)
    runs = ck.motion.runs(lit)
    return natives, (None if len(runs) != 1 else ck.motion.NEWDAY_AT - runs[0][0] / FPS)


def a23(ck, frames, off):
    if frames is None or off is None:
        return ck.result('A23', False, 'no take, or no single new-day flash to align it')
    units = ck.INFO['session_units']
    timeline = ck.INFO['session']
    out, ok = [], True
    exp = expected_rings(ck)
    for at, key, i in exp:
        u = units[i][2].get(key)
        p = timeline[i][1]
        if u is None:
            ok = False
            out.append(f'{at:.1f} s {key}: no unit drawn')
            continue
        f0 = round((at - off) * FPS)
        on = _ring_frames(frames, p, u, f0 - 2, f0 + 10)
        runs = ck.motion.runs(on)
        good = len(runs) == 1 and abs(runs[0][1] - 2) <= 1
        ok &= good
        out.append(f'{at:.1f} s {key} x{runs[0][1] if runs else 0}' + ('' if good else f' ! {runs}'))
    # Units that only moved (an arrival above them): no ring at their new place.
    moved = []
    keys = {(at, key) for at, key, _ in exp}
    for i in range(1, len(units)):
        at, scene, now = units[i]
        before = units[i - 1][2]
        for key, u in now.items():
            if key in before and before[key] != u and (at, key) not in keys:
                f0 = round((at - off) * FPS)
                lit = sum(_ring_frames(frames, timeline[i][1], u, f0 - 2, f0 + 10))
                moved.append(f'{at:.1f} s {key} {lit}')
                ok &= lit == 0
    ck.result('A23', ok and bool(exp), f'{len(exp)} arrivals ringed: ' + ', '.join(out)
              + f'; moved only (cells lit): {", ".join(moved) or "none"}')


def standby_timing(ck, frames, off):
    """(ok, detail) for A12: the standby hold and its exit, per standby span of the session."""
    if frames is None or off is None:
        return False, 'standby: no take'
    spans, start = [], None
    for at, st in ck.SESSION:
        sc = st.get('scene')
        if sc == 'standby' and start is None:
            start = at
        elif sc == 'field' and start is not None:
            spans.append((start, at))
            start = None
    if start is not None:
        spans.append((start, None))
    detail, ok = [], True
    for s0, s1 in spans:
        c = ck.motion.plan_at(ck.INFO['session'], s0)['day']['clock']
        pale = [int((f[c['y']:c['y'] + c['h'], c['x']:c['x'] + c['w']].min(axis=2) > 200).sum()) > 8 for f in frames]
        a = round((s0 - off) * FPS)
        b = round((s1 - off) * FPS) if s1 is not None else len(frames)
        quiet_at = next((i for i in range(a, min(b, len(pale))) if not pale[i]), None)
        if s1 is not None and s1 - s0 < 1:
            good = quiet_at is None
            detail.append(f'standby {s0:.1f}-{s1:.1f} s (under 1 s): {"no change" if good else "quiet at " + str(quiet_at - a)}')
        else:
            cells = None if quiet_at is None else quiet_at - a
            good = cells is not None and abs(cells - 30) <= 1
            back = None
            if s1 is not None:
                back = next((i - b for i in range(b - 2, min(b + 10, len(pale))) if pale[i]), None)
                good &= back is not None and back <= 1
            detail.append(f'standby {s0:.1f} s: pale {cells} cells, then quiet' + (f'; pale again {back} cells after the field line' if s1 is not None else ''))
        ok &= good
    return ok, '; '.join(detail)


TWIN = {'page27': 'full', 'page12': 'skills12'}
PALE = [(0xf0, 0xf0, 0xf8), (0xb8, 0xb8, 0xe0), (0x78, 0x78, 0xb8)]


def _ink(nat):
    return np.any(nat != 0, axis=2)


def pages_and_rows(ck):
    """For A21 (r5 review, finding 1 and departure 8), on the pixels:
    - every `page*` still differs from its closed twin inside the page box, and the box holds
      `Fusion:` in ink.pale on its first row: the first ink row on the page's top, the first ink
      column on the page's left edge, and the pale band's top colour (#f0f0f8) in that word;
    - in every still with the `Fusion >` row, the word's first ink column and row and the count's
      and the `>`'s last ink column stand where the drawing list puts them."""
    out, ok = [], True
    for name, w, h, arr in ck.renders():
        if not ck.is_page(name):
            continue
        kind, size = name.rsplit('-', 1)
        closed = ck.still(f'{TWIN[kind]}-{size}')
        fp = ck.plan_of(w, h)
        pg = fp['page']
        _, nat = ck.native(arr, fp)
        box = (slice(pg['y'], pg['y'] + pg['h']), slice(pg['x'], pg['x'] + pg['w']))
        differ = None
        if closed is not None:
            _, nc = ck.native(closed, fp)
            differ = int(np.any(nat[box] != nc[box], axis=2).sum())
        ink = _ink(nat[pg['y'] - 4:pg['y'] + pg['h'], pg['x'] - 1:pg['x'] + pg['w'] + 1])
        ys, xs = np.nonzero(ink.any(axis=1))[0], np.nonzero(ink[:13].any(axis=0))[0]
        top = int(ys.min()) + pg['y'] - 4 if len(ys) else None
        left = int(xs.min()) + pg['x'] - 1 if len(xs) else None
        word = nat[pg['y']:pg['y'] + 9, pg['x']:pg['x'] + 41].reshape(-1, 3)
        pale = sum(1 for px in word if tuple(int(v) for v in px) == PALE[0])
        good = bool(differ) and top == pg['y'] and left == pg['x'] and pale > 0
        ok &= good
        out.append(f'{name}: {differ} px differ from {TWIN[kind]}-{size} in the page box; first row {top}, '
                   f'first column {left} (page {pg["x"]},{pg["y"]}); `Fusion:` {pale} #f0f0f8 px' + ('' if good else ' !'))
    rows = 0
    for name, k, w, h, arr in ck.framed_stills():
        v = ck.INFO['views'][f'{ck.state_of(name)}@{w}x{h}']
        fr = {r['s']: r for r in v['runs'] if r['block'] == 'fusionrow'}
        if not fr:
            continue
        rows += 1
        _, nat = ck.native(arr, ck.vplan(name, w, h))
        bad = []
        for s, r in fr.items():
            band = _ink(nat[r['y'] - 1:r['y'] + 10, r['x'] - 1:r['x'] + r['w'] + 1])
            ys, xs = np.nonzero(band.any(axis=1))[0], np.nonzero(band.any(axis=0))[0]
            got = (int(xs.min()) + r['x'] - 1, int(xs.max()) + r['x'] - 1, int(ys.min()) + r['y'] - 1) if len(xs) else None
            want = (r['x'], r['x'] + r['w'] - 1, r['y'])
            first_only = s == 'Fusion'   # the word: its first column and row; the count and `>`: their last column
            off = got is None or ((got[0] != want[0] or got[2] != want[2]) if first_only else got[1] != want[1])
            if off:
                bad.append(f'{s} {got} (want {want})')
        ok &= not bad
        if bad or name.startswith(('ideal', 'full')):
            out.append(f'{name} Fusion row: ' + (', '.join(f'{s} {r["x"]}..{r["x"] + r["w"] - 1}' for s, r in fr.items()) if not bad else '! ' + '; '.join(bad)))
    out.append(f'the Fusion > row measured on {rows} stills')
    return ok, out
