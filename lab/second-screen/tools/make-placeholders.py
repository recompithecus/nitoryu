#!/usr/bin/env nix-shell
#! nix-shell -i python3 -p python3 python3Packages.pillow
"""Draw the mock-up's placeholder sprites into view/art/ (UI-DIRECTION.md §7).

Every sprite is drawn here at its native size, at 1x: whole pixels, alpha 0 or 1, light from
the top left, a 1 px outline (#181838, or gold.0 on gold objects), at most 3 tones per
material and 16 colours per sprite, all from §4.2 or a ramp declared in RAMPS below. The
view shows them only at the integer scale S. Nothing here is read from the game: the real
art is decoded later on the build host and replaces these files one to one at the same sizes.

Writes: dial.png, portrait.png (39x39), marker.png (9x9), item-*.png and scroll-*.png
(16x16), find-*.png (8x8), and palette.json (every declared colour, for check-look A2).
Usage: tools/make-placeholders.py"""
import json
import os
import math
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(os.environ.get('ART_OUT') or Path(__file__).resolve().parent.parent / 'view' / 'art')
GOLD = ['#181000', '#403008', '#503810', '#705010', '#988020', '#c09828', '#e8d038', '#f8f048']
INK = '#181838'
RIVET = '#e8e8c0'

# Material ramps: light, mid, dark. Most reuse §4.2 colours; the rest are declared here.
RAMPS = {
    'gold': GOLD,
    'skin': ['#f8d8b0', '#f0a870', '#b06838'],        # declared: the portrait and Minku
    'hair': ['#6098f8', '#5048c0', INK],              # declared mid (light = ink.blue's low band, dark = the outline)
    'field': ['#30e030', '#189018'],                  # the portrait's ground: ink.green's low band, declared shade
    'bread': ['#f8b000', '#f88800', '#705010'],       # the money ink and gold.3
    'glass': ['#f0f0f8', '#b8b8e0', '#7878b8'],       # ink.pale
    'label': ['#b8d8f8', '#6098f8', '#001898'],       # ink.blue
    'cheese': ['#f8f878', '#f8e030', '#c09828'],      # ink.gold and gold.5
    'mould': ['#98f830', '#30e030', '#202020'],       # ink.green and its outline
    'charcoal': ['#7878b8', '#404040', '#202020'],
    'red': ['#f80000', '#a00000'],                    # hp.missing and its shade (declared)
    'white': ['#f8f8f8'],
}
FIRE = ['#f8e800', '#f88800', '#f80000']               # money and hp.missing
WATER = ['#b8d8f8', '#6098f8', '#001898']
WIND = ['#98f830', '#30e030', '#202020']
SKY = ['#f8f8f8', '#b8d8f8', '#6098f8']
EARTH = ['#c09828', '#705010', '#403008']


def rgba(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


class Sprite:
    """A sprite as {(x, y): '#rrggbb'}; masks are sets of (x, y)."""

    def __init__(self, w, h):
        self.w, self.h, self.px = w, h, {}

    def inside(self, p):
        return 0 <= p[0] < self.w and 0 <= p[1] < self.h

    def shade(self, mask, ramp, light=None):
        """Three tones with light from the top left: a pixel whose top or left neighbour is
        outside the mask is light, one whose bottom or right neighbour is outside is dark."""
        light = mask if light is None else light
        for x, y in mask:
            if (x - 1, y) not in light or (x, y - 1) not in light:
                c = ramp[0]
            elif (x + 1, y) not in light or (x, y + 1) not in light or (x + 1, y + 1) not in light:
                c = ramp[-1]
            else:
                c = ramp[1] if len(ramp) > 2 else ramp[0]
            self.px[(x, y)] = c

    def paint(self, mask, colour):
        for p in mask:
            if self.inside(p):
                self.px[p] = colour

    def outline(self, colour=INK, eight=True):
        ring = set()
        for x, y in self.px:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if not eight and dx and dy:
                        continue
                    q = (x + dx, y + dy)
                    if q not in self.px and self.inside(q):
                        ring.add(q)
        self.paint(ring, colour)

    def save(self, name):
        im = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0))
        for p, c in self.px.items():
            im.putpixel(p, rgba(c))
        im.save(OUT / f'{name}.png')


def mask(w, h, draw):
    """A mask from PIL drawing calls (no anti-aliasing)."""
    im = Image.new('1', (w, h), 0)
    draw(ImageDraw.Draw(im))
    return {(x, y) for y in range(h) for x in range(w) if im.getpixel((x, y))}


def grid(rows, x0=0, y0=0):
    """A mask per letter from ASCII rows."""
    out = {}
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.':
                out.setdefault(c, set()).add((x0 + x, y0 + y))
    return out


# ---- Dials (39x39) --------------------------------------------------------------------------
D = 39
C = D / 2


def polar(x, y):
    dx, dy = x + .5 - C, y + .5 - C
    return math.hypot(dx, dy), dx, dy


def rim(s):
    """The gold rim: a gold.0 outline, a 3 px bevelled band, a dark inner groove. Light comes
    from the top left; four rivet studs sit at about 1, 4, 7 and 10 o'clock."""
    for y in range(D):
        for x in range(D):
            r, dx, dy = polar(x, y)
            if r > 19.5:
                continue
            lit = -(dx + dy) / (r * math.sqrt(2)) if r else 0
            if r > 18.5:
                c = GOLD[0]
            elif r > 15.5:
                c = GOLD[6] if lit > .6 else GOLD[5] if lit > 0 else GOLD[4] if lit > -.6 else GOLD[3]
            elif r > 14.5:
                c = GOLD[1]
            else:
                continue
            s.px[(x, y)] = c
    for clock in (1, 4, 7, 10):
        a = math.radians(clock * 30)
        x, y = int(C + 16.5 * math.sin(a) - 1), int(C - 16.5 * math.cos(a) - 1)
        s.paint({(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)}, RIVET)
        s.paint({(x + 1, y + 1)}, GOLD[4])


def disc():
    return {(x, y) for y in range(D) for x in range(D) if polar(x, y)[0] <= 14.5}


def dial():
    """The left dial: a gold sphere with two horizontal grooves inside the rim."""
    s = Sprite(D, D)
    rim(s)
    for x, y in disc():
        r, dx, dy = polar(x, y)
        # sphere normal against a light from the top left and the front
        nz = math.sqrt(max(0.0, 1 - (r / 14.5) ** 2))
        lit = (-dx - dy) / 14.5 * .6 + nz * .8
        c = (GOLD[7] if lit > 1.3 else GOLD[6] if lit > 1.1 else GOLD[5] if lit > .85 else GOLD[4] if lit > .55
             else GOLD[3] if lit > .25 else GOLD[2] if lit > -.05 else GOLD[1])
        s.px[(x, y)] = c
    for gy in (17, 21):
        for x, y in disc():
            if y == gy:
                s.px[(x, y)] = GOLD[1]
            if y == gy + 1 and s.px.get((x, y)) not in (None,):
                s.px[(x, y)] = GOLD[5] if x < C else GOLD[4]
    s.save('dial')


def portrait():
    """A placeholder boy: spiky purple-blue hair, a grin, 3-tone skin, a 1 px outline."""
    s = Sprite(D, D)
    rim(s)
    inner = disc()
    for x, y in inner:
        s.px[(x, y)] = RAMPS['field'][0] if x + y < 34 else RAMPS['field'][1]
    hair = mask(D, D, lambda d: d.polygon(
        [(8, 25), (6, 12), (11, 15), (11, 5), (17, 11), (21, 4), (24, 11), (31, 6), (29, 13),
         (34, 13), (30, 19), (31, 25), (27, 18), (12, 18)], fill=1)) & inner
    face = mask(D, D, lambda d: (d.ellipse([12, 13, 30, 35], fill=1), d.rectangle([9, 21, 12, 27], fill=1))) & inner
    fringe = mask(D, D, lambda d: d.polygon(
        [(12, 14), (30, 13), (30, 19), (27, 16), (24, 20), (21, 15), (18, 20), (15, 16), (12, 21)], fill=1)) & inner
    head = hair | face | fringe
    s.shade(face - fringe, RAMPS['skin'], light=face)
    s.shade(hair | fringe, RAMPS['hair'], light=hair | fringe)
    s.paint({(10, 23), (10, 24), (11, 25)}, RAMPS['skin'][2])                         # the ear
    for ex in (16, 24):                                                              # eyes
        s.paint({(ex, 23), (ex + 1, 23), (ex + 2, 23)}, INK)                         # lid
        s.paint({(ex, 24), (ex + 2, 24)}, RAMPS['white'][0])
        s.paint({(ex + 1, 24), (ex + 1, 25)}, INK)
        s.paint({(ex - 1, 21), (ex, 21), (ex + 1, 20), (ex + 2, 20)}, RAMPS['hair'][2])  # brows
    s.paint({(x, 29) for x in range(17, 27)}, INK)                                  # the grin
    s.paint({(x, 30) for x in range(17, 27)}, RAMPS['white'][0])
    s.paint({(x, 31) for x in range(18, 26)}, INK)
    s.paint({(16, 28), (27, 28)}, INK)
    s.paint({(21, 27)}, RAMPS['skin'][2])                                           # nose
    ring = {(x + dx, y + dy) for x, y in head for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - head
    s.paint(ring & inner, INK)
    s.save('portrait')


def marker():
    """The now marker: the dial in miniature (9x9)."""
    s = Sprite(9, 9)
    for y in range(9):
        for x in range(9):
            r = math.hypot(x - 4, y - 4)
            if r <= 4.4:
                s.px[(x, y)] = GOLD[0] if r > 3.3 else GOLD[6]
    s.paint({(4, 4), (5, 5), (5, 4), (4, 5)}, GOLD[5])
    s.paint({(6, 6), (5, 6), (6, 5)}, GOLD[4])
    s.paint({(2, 2)}, RIVET)
    s.save('marker')


# ---- Items (16x16) --------------------------------------------------------------------------
def item(name, parts):
    """parts: [(mask, ramp)], drawn in order; then the outline."""
    s = Sprite(16, 16)
    for m, ramp in parts:
        s.shade(m, ramp)
    return s


def bread(stage):
    if stage == 0:   # Bread: a plump loaf with three scores
        loaf = mask(16, 16, lambda d: d.ellipse([1, 4, 14, 13], fill=1)) - {(x, 13) for x in range(16)}
        s = item('bread', [(loaf, RAMPS['bread'])])
        s.paint({(4, 7), (5, 6), (7, 7), (8, 6), (10, 7), (11, 6)}, RAMPS['bread'][2])
    else:            # Ol' Bread: gone flat and split; Rot Bread: the same with mould
        loaf = mask(16, 16, lambda d: d.ellipse([2, 7, 13, 13], fill=1))
        loaf -= {(7, 7), (8, 7), (7, 8), (8, 8), (8, 9)}
        loaf -= {(x, 13) for x in range(16)}
        s = item('bread', [(loaf, RAMPS['bread'])])
        s.paint({(7, 9), (7, 10)}, RAMPS['bread'][2])
        if stage == 2:
            mould = mask(16, 16, lambda d: (d.ellipse([3, 3, 7, 8], fill=1), d.ellipse([9, 4, 12, 8], fill=1),
                                            d.rectangle([5, 9, 6, 10], fill=1)))
            s.shade(mould, RAMPS['mould'])
    s.outline()
    s.save(f'item-bread-{stage}')


def milk(stage):
    if stage == 2:   # Yogurt: a squat cup with a lid
        cup = mask(16, 16, lambda d: d.polygon([(3, 7), (12, 7), (11, 13), (4, 13)], fill=1))
        lid = mask(16, 16, lambda d: d.rectangle([2, 5, 13, 6], fill=1))
        s = item('cup', [(cup, RAMPS['glass']), (lid, RAMPS['label'])])
        s.paint({(6, 9), (7, 9), (8, 9), (9, 9), (7, 10), (8, 10)}, RAMPS['label'][1])
    else:            # Milk: a capped bottle; Sour Milk: the cap is off, it bulges and bubbles
        if stage == 0:
            body = mask(16, 16, lambda d: (d.rectangle([5, 4, 10, 6], fill=1), d.rectangle([4, 7, 11, 14], fill=1)))
            cap = mask(16, 16, lambda d: d.rectangle([5, 1, 10, 3], fill=1))
            parts = [(body, RAMPS['glass']), (cap, RAMPS['label'])]
        else:
            body = mask(16, 16, lambda d: (d.rectangle([6, 4, 9, 6], fill=1), d.ellipse([2, 6, 13, 14], fill=1)))
            bubbles = mask(16, 16, lambda d: (d.ellipse([5, 1, 7, 3], fill=1), d.ellipse([9, 2, 11, 4], fill=1)))
            parts = [(body, RAMPS['glass']), (bubbles, RAMPS['glass'])]
        s = item('milk', parts)
        s.paint({(x, y) for x in range(5, 11) for y in (9, 10)}, RAMPS['label'][1])
    s.outline()
    s.save(f'item-milk-{stage}')


def cheese():
    wedge = mask(16, 16, lambda d: d.polygon([(1, 13), (14, 13), (14, 5)], fill=1)) | {(x, 13) for x in range(1, 15)}
    s = item('cheese', [(wedge, RAMPS['cheese'])])
    s.paint({(10, 9), (12, 11), (8, 12), (12, 8)}, RAMPS['cheese'][2])
    s.outline()
    s.save('item-cheese')


def herb():
    leaf = mask(16, 16, lambda d: (d.ellipse([2, 2, 8, 9], fill=1), d.ellipse([7, 1, 13, 8], fill=1),
                                   d.ellipse([5, 6, 10, 11], fill=1)))
    stem = {(7, y) for y in range(11, 15)} | {(8, 11)}
    s = item('herb', [(leaf, WIND), (stem, RAMPS['bread'][1:])])
    s.paint({(5, 5), (6, 6), (10, 4), (9, 5)}, WIND[2])
    s.outline()
    s.save('item-herb')


def key():
    bow = mask(16, 16, lambda d: d.ellipse([1, 1, 7, 7], fill=1)) - mask(16, 16, lambda d: d.ellipse([3, 3, 5, 5], fill=1))
    shaft = {(x, x) for x in range(6, 14)} | {(x + 1, x) for x in range(6, 13)}
    teeth = {(10, 12), (10, 13), (11, 13), (12, 10), (13, 10), (13, 11)}
    s = item('key', [(bow | shaft | teeth, GOLD[7:4:-1])])
    s.outline(GOLD[0])
    s.save('item-key')


# ---- Scrolls (16x16): a rolled scroll with an element mark -----------------------------------
MARKS = {
    'earth': (['..#..', '.###.', '#####'], EARTH),
    'water': (['.#...', '#.#.#', '...#.'], WATER),
    'fire': (['..#..', '.##..', '.###.', '#####'][1:], FIRE),
    'wind': (['###..', '...#.', '.##..'], WIND),
    'sky': (['.#.#.', '..#..', '.#.#.'], SKY),
}


def scroll(name):
    paper = mask(16, 16, lambda d: d.rectangle([4, 3, 11, 12], fill=1))
    rods = mask(16, 16, lambda d: (d.rectangle([1, 2, 3, 13], fill=1), d.rectangle([12, 2, 14, 13], fill=1)))
    s = item('scroll', [(paper, RAMPS['glass']), (rods, GOLD[6:3:-1])])
    rows, ramp = MARKS[name]
    m = grid(rows, 8 - len(rows[0]) // 2 - 1 + 1, 8 - len(rows) // 2)['#']
    s.paint(m, ramp[1])
    s.paint({p for p in m if (p[0] + 1, p[1] + 1) not in m and (p[0], p[1] + 1) not in m}, ramp[2])
    s.outline()
    s.save(f'scroll-{name}')


# ---- Find glyphs (8x8, in the glyph atlas's style: a 6x6 ink area and a 1 px outline) --------
FINDS = {
    'bincho': (['....11', '...122', '..122.', '.122..', '122...', '33....'], RAMPS['charcoal']),
    'minku': (['.1..1.', '111111', '1o11o2', '122222', '.2222.', '.3..3.'], RAMPS['skin']),
    'figure': (['..11..', '..11..', '.2222.', '..22..', '.2..2.', '333333'], None),
    'armor': (['1....1', '111122', '112222', '.1222.', '.1223.', '..33..'], RAMPS['label']),
    'technique': (['.....1', '....12', '...12.', '3.12..', '.33...', '3.3...'], None),
}


def find(name):
    rows, ramp = FINDS[name]
    s = Sprite(8, 8)
    tones = {'figure': {'1': RAMPS['skin'][0], '2': RAMPS['red'][0], '3': GOLD[4]},
             'technique': {'1': RAMPS['glass'][0], '2': RAMPS['glass'][1], '3': GOLD[5]}}.get(name)
    for ch, m in grid(rows, 1, 1).items():
        colour = INK if ch == 'o' else (tones[ch] if tones else ramp[int(ch) - 1])
        s.paint(m, colour)
    s.outline()
    s.save(f'find-{name}')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in ('bincho', 'drans', 'figure', 'hand', 'minku', 'moon', 'sun', 'dial-orb', 'bread-0',
                'bread-1', 'bread-2', 'milk-0', 'milk-1', 'milk-2', 'portrait-asleep', 'portrait-awake',
                'portrait-drowsy', 'skill-a', 'skill-b', 'skill-c', 'skill-d', 'skill-e',
                'scroll-earth', 'scroll-fire', 'scroll-sky', 'scroll-water', 'scroll-wind'):
        (OUT / f'{old}.png').unlink(missing_ok=True)
    dial(); portrait(); marker()
    for i in range(3):
        bread(i); milk(i)
    cheese(); herb(); key()
    for n in MARKS:
        scroll(n)
    for n in FINDS:
        find(n)
    declared = sorted({c for r in list(RAMPS.values()) + [FIRE, WATER, WIND, SKY, EARTH] for c in r} | {INK, RIVET})
    (OUT / 'palette.json').write_text(json.dumps({'sprites': declared}, indent=1) + '\n')
    print('\n'.join(sorted(p.name for p in OUT.iterdir())))


if __name__ == '__main__':
    main()
