#!/usr/bin/env nix-shell
#! nix-shell -i python3 -p python3 python3Packages.pillow
"""Draw the mock-up's placeholder art into view/art/ (small pixel images; the view scales them
with pixelated sampling). Everything here is drawn by this script in the palette sampled from
the reference captures (docs/DIRECTION.md). Nothing is taken from the game's files: the real
art comes later, decoded on unzen, and never enters git.
Usage: tools/make-placeholders.py"""
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / 'view' / 'art'
OUT.mkdir(parents=True, exist_ok=True)

GOLD = ['#181000', '#403008', '#503810', '#705010', '#988020', '#c09828', '#e8d038', '#f8f048']
INK = '#181838'


def save(im, name):
    im.save(OUT / f'{name}.png')


def ring(d, n, cx, cy):
    """The game's gold dial: dark rim, bright bevel at the top left, dark at the bottom right."""
    for r, c in [(n, GOLD[0]), (n - 1, GOLD[2]), (n - 2, GOLD[4]), (n - 4, GOLD[6]), (n - 5, GOLD[3]), (n - 7, GOLD[1])]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
    for a in range(0, 360, 45):  # rivets
        import math
        x, y = cx + (n - 3) * math.cos(math.radians(a)), cy + (n - 3) * math.sin(math.radians(a))
        d.rectangle([x - 1, y - 1, x, y], fill=GOLD[7])


def dial(name, face):
    im = Image.new('RGBA', (48, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ring(d, 23, 24, 24)
    face(d)
    save(im, name)


def orb(d):  # the left dial's banded orb, as in the HUD
    d.ellipse([10, 10, 38, 38], fill=GOLD[5])
    d.ellipse([12, 11, 32, 30], fill=GOLD[6])
    d.ellipse([15, 13, 24, 20], fill=GOLD[7])
    for y in (21, 25):
        d.rectangle([11, y, 37, y + 1], fill=GOLD[2])


def portrait(mood):
    """A placeholder face, not Musashi: a round head with hair spikes; the eyes carry tiredness."""
    def face(d):
        d.ellipse([10, 10, 38, 38], fill='#58b868')          # the game's green portrait field
        d.ellipse([15, 15, 33, 37], fill='#f8c8a0')
        d.polygon([(12, 22), (18, 8), (24, 16), (30, 6), (36, 20), (30, 16), (24, 20), (18, 15)], fill='#5848c0')
        if mood == 'awake':
            d.rectangle([19, 24, 21, 27], fill=INK); d.rectangle([27, 24, 29, 27], fill=INK)
        elif mood == 'drowsy':
            d.rectangle([19, 26, 21, 27], fill=INK); d.rectangle([27, 26, 29, 27], fill=INK)
        else:  # asleep
            d.line([19, 26, 22, 26], fill=INK); d.line([26, 26, 29, 26], fill=INK)
        d.line([22, 32, 26, 32], fill='#a05040')
    dial(f'portrait-{mood}', face)


def icon(name, draw, size=16):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw(ImageDraw.Draw(im))
    save(im, name)


def sun(d):
    d.ellipse([4, 4, 11, 11], fill='#f8d800'); d.ellipse([5, 5, 8, 8], fill='#f8f878')
    for x, y in [(7, 1), (7, 13), (1, 7), (13, 7), (2, 2), (12, 2), (2, 12), (12, 12)]:
        d.rectangle([x, y, x + 1, y + 1], fill='#f8a800')


def moon(d):
    d.ellipse([3, 2, 13, 12], fill='#d8e0f8'); d.ellipse([6, 1, 15, 10], fill=(0, 0, 0, 0))


def scroll(colour):
    def f(d):
        d.rectangle([3, 4, 12, 11], fill='#f0e0b0'); d.rectangle([1, 3, 3, 12], fill=colour)
        d.rectangle([12, 3, 14, 12], fill=colour); d.line([5, 6, 10, 6], fill='#988020'); d.line([5, 9, 9, 9], fill='#988020')
    return f


def figure(d):  # a small standing figure on a base
    d.rectangle([4, 13, 11, 14], fill=GOLD[3]); d.rectangle([6, 7, 9, 12], fill='#c03030')
    d.ellipse([5, 2, 10, 7], fill='#f8c8a0'); d.rectangle([5, 1, 10, 2], fill='#303030')


def minku(d):  # a small round creature (placeholder, not the game's Minku)
    d.ellipse([3, 5, 12, 14], fill='#f8a8c8'); d.ellipse([5, 2, 10, 7], fill='#f8a8c8')
    d.rectangle([6, 4, 6, 4], fill=INK); d.rectangle([9, 4, 9, 4], fill=INK)


def bincho(d):  # a crystal shard
    d.polygon([(8, 1), (13, 6), (8, 15), (3, 6)], fill='#60c0f8'); d.polygon([(8, 1), (13, 6), (8, 8)], fill='#d8f8f8')


def bread(stage):
    tones = ['#e0a050', '#b07830', '#708030']  # fresh, stale, spoiled (placeholder stages)
    def f(d):
        d.rounded_rectangle([2, 5, 13, 12], 3, fill=tones[stage]); d.line([5, 7, 6, 10], fill='#583818'); d.line([9, 7, 10, 10], fill='#583818')
        if stage == 2:
            d.rectangle([4, 6, 5, 7], fill='#40a040'); d.rectangle([10, 9, 11, 10], fill='#40a040')
    return f


def milk(stage):
    tones = ['#f8f8f8', '#e8e0b8', '#c8c080']  # placeholder stages
    def f(d):
        d.rectangle([5, 2, 10, 4], fill='#3070f8'); d.rectangle([4, 5, 11, 14], fill=tones[stage])
        d.rectangle([4, 8, 11, 10], fill='#3070f8')
    return f


def drans(d):  # an orange coin glyph, standing in for the game's money sign
    d.rectangle([3, 2, 12, 3], fill='#f8e800'); d.rectangle([7, 2, 8, 14], fill='#f8b000')
    d.rectangle([3, 7, 12, 8], fill='#f88800'); d.rectangle([4, 12, 11, 13], fill='#f88800')
    d.rectangle([3, 4, 4, 7], fill='#f8b000'); d.rectangle([11, 8, 12, 12], fill='#f8b000')


def hand(d):  # the menu cursor: a red pointing hand, as in the CONFIG menu
    d.rectangle([1, 6, 8, 12], fill='#c02010'); d.rectangle([2, 7, 7, 11], fill='#f04020')
    d.rectangle([8, 7, 15, 8], fill='#f8a070'); d.rectangle([8, 9, 12, 10], fill='#f08050')
    d.rectangle([4, 3, 5, 6], fill='#f04020')


def skill(glyph):
    """A Fusion skill tile: the game's blue box, a white pixel glyph (placeholder shapes)."""
    def f(d):
        d.rectangle([0, 0, 15, 15], fill='#f8f8f8'); d.rectangle([1, 1, 14, 14], fill='#0004a0')
        d.rectangle([2, 2, 13, 3], fill='#0008c0')
        for x, y in glyph:
            d.rectangle([x, y, x, y], fill='#f8f8f8')
    return f


def pts(rows):
    return [(x + 3, y + 4) for y, row in enumerate(rows) for x, c in enumerate(row) if c == '#']


SKILLS = {
    'skill-a': pts(['..##..', '.####.', '######', '.####.', '..##..', '..##..', '..##..']),
    'skill-b': pts(['#....#', '.#..#.', '..##..', '..##..', '.#..#.', '#....#', '......']),
    'skill-c': pts(['..#...', '..##..', '.####.', '######', '.####.', '..##..', '..#...']),
    'skill-d': pts(['######', '#....#', '#.##.#', '#.##.#', '#....#', '######', '......']),
    'skill-e': pts(['#.#.#.', '.#.#.#', '#.#.#.', '.#.#.#', '#.#.#.', '.#.#.#', '......']),
}

dial('dial-orb', orb)
for m in ('awake', 'drowsy', 'asleep'):
    portrait(m)
icon('sun', sun); icon('moon', moon); icon('figure', figure); icon('bincho', bincho)
for name, colour in [('earth', '#988020'), ('water', '#3070f8'), ('fire', '#f05020'), ('wind', '#40c060'), ('sky', '#c0c0f8')]:
    icon(f'scroll-{name}', scroll(colour))
for i in range(3):
    icon(f'bread-{i}', bread(i)); icon(f'milk-{i}', milk(i))
icon('drans', drans); icon('hand', hand); icon('minku', minku)
for k, g in SKILLS.items():
    icon(k, skill(g))
print('\n'.join(sorted(p.name for p in OUT.iterdir())))
