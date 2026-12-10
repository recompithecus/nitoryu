#!/usr/bin/env nix-shell
#! nix-shell -i python3 -p python3 python3Packages.pillow
"""Draw the HUD face into glyph sheets, one per ink (UI-DIRECTION.md §4.3, §7; UI-CRITIQUE.md
round 2, defect 5).

The face is drawn here by hand, cell by cell, to the HUD's metrics (8 px advance, 4 for the
apostrophe in both faces, cap 6,
x-height 4, descender 1, 1 px stems, a 1 px outline ring on the 8-neighbourhood). It is
our own drawing, not the game's font: no game file is read. Only the capitals' widths were
measured on the captures (docs/HANDOFF-fix2.md): the menu and HUD capitals are 5 to 7 px wide,
so the 8 px face has its own wide capitals (CAPS); the narrow face (the 6 px advance of the
`Day:` line and the quiet tier) keeps the 5 px capitals, which would collide at 6 px.

Output (view/art/):
  font-<ink>.png    the 8 px face: 16 columns x 7 rows of 9x9 cells (ink in columns 1..7, the
                    outline may reach column 8, which the next glyph's column 0 shares)
  font-<ink>-n.png  the narrow face (pale, gold, quiet): 8x9 cells, ink in columns 1..5
  clock-<ink>-<m>.png  the clock's bold digits at m = 2..6
  font.json         the metrics and the index of every glyph
Each sheet bakes its ink: three gradient bands of 2 rows (rows 1-2, 3-4, 5-6; the
descender row takes the last band) and its outline colour. Slint never tints or strokes.
Usage: tools/make-font.py"""
import json
import os
from pathlib import Path
from PIL import Image

OUT = Path(os.environ.get('ART_OUT') or Path(__file__).resolve().parent.parent / 'view' / 'art')
CELL_W, CELL_H, COLS = 8, 9, 16
WIDE_W = 9           # the 8 px face's sheet cell: a 7 px capital's outline reaches column 8
NARROW_INKS = ('pale', 'gold', 'quiet')

# Inks (UI-DIRECTION.md §4.2): three bands top to bottom, then the outline.
INKS = {
    'pale': (['#f0f0f8', '#b8b8e0', '#7878b8'], '#181838'),
    'green': (['#f8f830', '#98f830', '#30e030'], '#202020'),   # outline sampled on g1 (BP row)
    'blue': (['#f8f8f8', '#b8d8f8', '#6098f8'], '#001898'),
    'gold': (['#d8f8f8', '#f8f878', '#f8e030'], '#202030'),   # three bands sampled on g1 ("Day:")
    'quiet': (['#7878b8', '#7878b8', '#7878b8'], '#181838'),
}
MONEY = (['#f8e800', '#f8b000', '#f88800'], '#181838')       # the money glyph's own ink (g1)

# Glyph bitmaps: up to 5 columns (cell columns 1..5) and 7 rows (cell rows 1..7).
# Row 7 is the descender row. '#' is ink. A glyph narrower than 5 is centred by its own
# leading dots, so the narrow glyphs (i l 1 : .) sit in the middle of the cell; the apostrophe
# leans on the glyph before it.
G = {
    ' ': [],
    '!': ['..#', '..#', '..#', '..#', '...', '..#'],
    '"': ['.#.#', '.#.#'],
    '#': ['.#.#.', '#####', '.#.#.', '.#.#.', '#####', '.#.#.'],
    '$': ['..#..', '.####', '#.#..', '.###.', '..#.#', '####.', '..#..'],
    '%': ['##..#', '##.#.', '..#..', '..#..', '.#.##', '#..##'],
    '&': ['.##..', '#..#.', '.##..', '#..#.', '#...#', '.###.'],
    "'": ['.#', '#.'],   # ink in cell columns 1-2: it closes on the glyph before it (critique r3, fix 5)
    '(': ['...#', '..#.', '..#.', '..#.', '..#.', '...#'],
    ')': ['.#', '..#', '..#', '..#', '..#', '.#'],
    '*': ['', '#.#.#', '.###.', '#####', '.###.', '#.#.#'],
    '+': ['', '..#..', '..#..', '#####', '..#..', '..#..'],
    ',': ['', '', '', '', '', '..#', '.#'],
    '-': ['', '', '', '.###.'],
    '.': ['', '', '', '', '', '..#'],
    '/': ['....#', '...#.', '..#..', '..#..', '.#...', '#....'],
    '0': ['.###.', '#...#', '#..##', '##..#', '#...#', '.###.'],
    '1': ['..#', '.##', '..#', '..#', '..#', '.###'],
    '2': ['.###.', '#...#', '...#.', '..#..', '.#...', '#####'],
    '3': ['####.', '....#', '.###.', '....#', '....#', '####.'],
    '4': ['...#.', '..##.', '.#.#.', '#..#.', '#####', '...#.'],
    '5': ['#####', '#....', '####.', '....#', '....#', '####.'],
    '6': ['.###.', '#....', '####.', '#...#', '#...#', '.###.'],
    '7': ['#####', '....#', '...#.', '..#..', '..#..', '..#..'],
    '8': ['.###.', '#...#', '.###.', '#...#', '#...#', '.###.'],
    '9': ['.###.', '#...#', '#...#', '.####', '....#', '.###.'],
    ':': ['', '..#', '', '', '..#'],
    ';': ['', '..#', '', '', '..#', '.#'],
    '<': ['...#', '..#', '.#', '.#', '..#', '...#'],
    '=': ['', '', '#####', '', '#####'],
    '>': ['.#', '..#', '...#', '...#', '..#', '.#'],
    '?': ['.###.', '#...#', '...#.', '..#..', '.....', '..#..'],
    '@': ['.###.', '#...#', '#.###', '#.#.#', '#.###', '.###.'],
    'A': ['.###.', '#...#', '#...#', '#####', '#...#', '#...#'],
    'B': ['####.', '#...#', '####.', '#...#', '#...#', '####.'],
    'C': ['.###.', '#...#', '#....', '#....', '#...#', '.###.'],
    'D': ['####.', '#...#', '#...#', '#...#', '#...#', '####.'],
    'E': ['#####', '#....', '####.', '#....', '#....', '#####'],
    'F': ['#####', '#....', '####.', '#....', '#....', '#....'],
    'G': ['.###.', '#....', '#.###', '#...#', '#...#', '.###.'],
    'H': ['#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
    'I': ['.###', '..#', '..#', '..#', '..#', '.###'],
    'J': ['..###', '...#.', '...#.', '...#.', '#..#.', '.##..'],
    'K': ['#...#', '#..#.', '###..', '#..#.', '#...#', '#...#'],
    'L': ['#....', '#....', '#....', '#....', '#....', '#####'],
    'M': ['#...#', '##.##', '#.#.#', '#.#.#', '#...#', '#...#'],
    'N': ['#...#', '##..#', '#.#.#', '#..##', '#...#', '#...#'],
    'O': ['.###.', '#...#', '#...#', '#...#', '#...#', '.###.'],
    'P': ['####.', '#...#', '#...#', '####.', '#....', '#....'],
    'Q': ['.###.', '#...#', '#...#', '#.#.#', '#..#.', '.##.#'],
    'R': ['####.', '#...#', '#...#', '####.', '#..#.', '#...#'],
    'S': ['.####', '#....', '.###.', '....#', '....#', '####.'],
    'T': ['#####', '..#..', '..#..', '..#..', '..#..', '..#..'],
    'U': ['#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
    'V': ['#...#', '#...#', '#...#', '.#.#.', '.#.#.', '..#..'],
    'W': ['#...#', '#...#', '#.#.#', '#.#.#', '##.##', '#...#'],
    'X': ['#...#', '.#.#.', '..#..', '..#..', '.#.#.', '#...#'],
    'Y': ['#...#', '.#.#.', '..#..', '..#..', '..#..', '..#..'],
    'Z': ['#####', '...#.', '..#..', '.#...', '#....', '#####'],
    '[': ['.###', '.#', '.#', '.#', '.#', '.###'],
    '\\': ['#....', '.#...', '..#..', '..#..', '...#.', '....#'],
    ']': ['.###', '...#', '...#', '...#', '...#', '.###'],
    '^': ['..#..', '.#.#.', '#...#'],
    '_': ['', '', '', '', '', '', '#####'],
    '`': ['.#', '..#'],
    'a': ['', '', '.###.', '#...#', '#..##', '.##.#'],
    'b': ['#....', '#....', '####.', '#...#', '#...#', '####.'],
    'c': ['', '', '.###.', '#....', '#....', '.###.'],
    'd': ['....#', '....#', '.####', '#...#', '#...#', '.####'],
    'e': ['', '', '.###.', '#####', '#....', '.###.'],
    'f': ['..##', '.#', '###', '.#', '.#', '.#'],
    'g': ['', '', '.####', '#...#', '.####', '....#', '.###.'],
    'h': ['#....', '#....', '####.', '#...#', '#...#', '#...#'],
    'i': ['..#', '', '.##', '..#', '..#', '.###'],
    'j': ['...#', '', '..##', '...#', '...#', '...#', '.##'],
    'k': ['#....', '#....', '#..#.', '###..', '#..#.', '#...#'],
    'l': ['.##', '..#', '..#', '..#', '..#', '.###'],
    'm': ['', '', '##.#.', '#.#.#', '#.#.#', '#.#.#'],
    'n': ['', '', '####.', '#...#', '#...#', '#...#'],
    'o': ['', '', '.###.', '#...#', '#...#', '.###.'],
    'p': ['', '', '####.', '#...#', '####.', '#....', '#....'],
    'q': ['', '', '.####', '#...#', '.####', '....#', '....#'],
    'r': ['', '', '#.##.', '##..#', '#....', '#....'],
    's': ['', '', '.####', '##...', '...##', '####.'],
    't': ['.#', '.#', '####', '.#', '.#', '..##'],
    'u': ['', '', '#...#', '#...#', '#...#', '.####'],
    'v': ['', '', '#...#', '#...#', '.#.#.', '..#..'],
    'w': ['', '', '#...#', '#.#.#', '#.#.#', '.#.#.'],
    'x': ['', '', '#...#', '.#.#.', '.#.#.', '#...#'],
    'y': ['', '', '#...#', '#...#', '.####', '....#', '.###.'],
    'z': ['', '', '#####', '...#.', '.#...', '#####'],
    '{': ['...#', '..#', '.#', '.#', '..#', '...#'],
    '|': ['..#', '..#', '..#', '..#', '..#', '..#'],
    '}': ['.#', '..#', '...#', '...#', '..#', '.#'],
    '~': ['', '', '.#..#', '#.##.'],
}
# Extra glyphs after ASCII: the HUD's middle dot (2x2, centred) and the money glyph.
EXTRA = {
    '·': ['', '', '..##', '..##'],
    '¤': ['#####', '..#..', '#####', '.#.#.', '.#.#.', '#####'],   # our money mark, not the game's
}
# The 8 px face's capitals at the game's widths (5 to 7 px; measured: B 5, C 5, E 6, F 6, G 6,
# H 7, I 5, M 7, N 6, O 6, P 6, S 6, V 7; the rest are ours in the same family). A 7-wide
# capital fills ink columns 1..7; a narrower one starts at column 2, as g1 places P and B.
CAPS = {
    'A': ['...#...', '..#.#..', '..#.#..', '.#####.', '.#...#.', '###.###'],
    'B': ['####.', '.#..#', '.###.', '.#..#', '.#..#', '####.'],
    'C': ['.###.', '#...#', '#....', '#....', '#...#', '.###.'],
    'D': ['#####.', '.#...#', '.#...#', '.#...#', '.#...#', '#####.'],
    'E': ['######', '.#...#', '.###..', '.#....', '.#...#', '######'],
    'F': ['######', '.#...#', '.###..', '.#....', '.#....', '###...'],
    'G': ['.####.', '#....#', '#.....', '#..###', '#....#', '.####.'],
    'H': ['###.###', '.#...#.', '.#####.', '.#...#.', '.#...#.', '###.###'],
    'I': ['#####', '..#..', '..#..', '..#..', '..#..', '#####'],
    'J': ['..###', '...#.', '...#.', '...#.', '#..#.', '.##..'],
    'K': ['###.##.', '.#..#..', '.###...', '.#..#..', '.#...#.', '###..##'],
    'L': ['###...', '.#....', '.#....', '.#....', '.#...#', '######'],
    'M': ['##...##', '.##.##.', '.#.#.#.', '.#.#.#.', '.#...#.', '###.###'],
    'N': ['##..##', '.##..#', '.#.#.#', '.#..##', '.#...#', '###..#'],
    'O': ['.####.', '#....#', '#....#', '#....#', '#....#', '.####.'],
    'P': ['#####.', '.#...#', '.#...#', '.####.', '.#....', '###...'],
    'Q': ['.####.', '#....#', '#....#', '#..#.#', '#...#.', '.###.#'],
    'R': ['#####..', '.#...#.', '.#...#.', '.####..', '.#..#..', '###..##'],
    'S': ['.####.', '#....#', '.##...', '...##.', '#....#', '.####.'],
    'T': ['#######', '#..#..#', '...#...', '...#...', '...#...', '..###..'],
    'U': ['###.###', '.#...#.', '.#...#.', '.#...#.', '.#...#.', '..###..'],
    'V': ['###.###', '.#...#.', '.#...#.', '..#.#..', '..#.#..', '...#...'],
    'W': ['###.###', '.#...#.', '.#.#.#.', '.#.#.#.', '.##.##.', '.#...#.'],
    'X': ['###.###', '.#...#.', '..#.#..', '...#...', '..#.#..', '###.###'],
    'Y': ['###.###', '.#...#.', '..#.#..', '...#...', '...#...', '..###..'],
    'Z': ['######', '#...#.', '...#..', '..#...', '.#...#', '######'],
}
# The clock (§6.2): the face's digits with 2 px stems. The ink is pixel-tripled (or doubled)
# on the native grid; the outline stays 1 native px, the panel's one stroke weight, and the
# digits share one outline column between them, so the clock reads as one mass (A6).
# Written to clock-<ink>-<m>.png: one row of cells (6m + 2 square), in BOLD's order.
BOLD = {
    '0': ['.####.', '##..##', '##..##', '##..##', '##..##', '.####.'],
    '1': ['..##..', '.###..', '..##..', '..##..', '..##..', '######'],   # centred, a full-width foot (critique r2 defect 6):
    # no empty lead column, so the clock's first ink sits on the column's edge at every hour, with no shift
    '2': ['.####.', '##..##', '...##.', '..##..', '.##...', '######'],
    '3': ['#####.', '....##', '..###.', '....##', '....##', '#####.'],
    '4': ['...##.', '..###.', '.####.', '##.##.', '######', '...##.'],
    '5': ['######', '##....', '#####.', '....##', '....##', '#####.'],
    '6': ['.####.', '##....', '#####.', '##..##', '##..##', '.####.'],
    '7': ['######', '....##', '...##.', '..##..', '..##..', '..##..'],
    '8': ['.####.', '##..##', '.####.', '##..##', '##..##', '.####.'],
    '9': ['.####.', '##..##', '##..##', '.#####', '....##', '.####.'],
    ':': ['', '..##', '..##', '', '..##', '..##'],
    '-': ['', '', '.####.', '.####.'],
}
ORDER = [chr(c) for c in range(32, 128)] + list(EXTRA)
# Glyphs with their own advance, the same in both faces (critique r4, finding 1): the apostrophe
# advances 4, so the word gap after `Ol'` equals every other word gap. Its ink stays in columns 1-2
# and its outline in 0-3, so the next glyph's column 0 (outline only) never meets it.
ADVANCES = {"'": 4}


def bitmap(ch, wide=False):
    """The glyph's ink pixels in its cell. wide: the 8 px face, with the CAPS capitals."""
    if wide and ch in CAPS:
        rows = CAPS[ch]
        w = max(len(r) for r in rows)
        x0 = 1 if w == 7 else 2
        return {(x0 + x, 1 + y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == '#'}
    rows = (G | EXTRA).get(ch)
    if rows is None:  # DEL and anything undrawn: blank
        return set()
    return {(1 + x, 1 + y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == '#'}


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def draw_cell(sheet, idx, ink, ch, cell_w, wide):
    bands, outline = MONEY if ch == '¤' else ink
    ox, oy = (idx % COLS) * cell_w, (idx // COLS) * CELL_H
    pts = bitmap(ch, wide)
    ring = {(x + dx, y + dy) for x, y in pts for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - pts
    for x, y in ring:
        if 0 <= x < cell_w and 0 <= y < CELL_H:
            sheet.putpixel((ox + x, oy + y), hexrgb(outline))
    for x, y in pts:
        band = min(2, (y - 1) // 2)
        sheet.putpixel((ox + x, oy + y), hexrgb(bands[band]))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = (len(ORDER) + COLS - 1) // COLS
    for name, ink in INKS.items():
        for wide, suffix, cw in ((True, '', WIDE_W), (False, '-n', CELL_W)):
            if not wide and name not in NARROW_INKS:
                continue
            sheet = Image.new('RGBA', (COLS * cw, rows * CELL_H), (0, 0, 0, 0))
            for i, ch in enumerate(ORDER):
                draw_cell(sheet, i, ink, ch, cw, wide)
            sheet.save(OUT / f'font-{name}{suffix}.png')
    # Narrow face: glyph ink never reaches column 0 or 6..7, so a 7-wide clip at a 6 px advance
    # (the Day line, measured on g1 at about 5.9 px a glyph) overlaps only outline. The 8 px
    # face: ink within columns 1..7, so a 9-wide clip at an 8 px advance overlaps only outline.
    for ch in ORDER:
        xs = [x for x, _ in bitmap(ch)]
        assert not xs or (min(xs) >= 1 and max(xs) <= 5), ch
        xs = [x for x, _ in bitmap(ch, True)]
        assert not xs or (min(xs) >= 1 and max(xs) <= 7), ch
    right = {ch: max(x for x, _ in bitmap(ch, True)) + 1 for ch in CAPS}   # last outline column
    right_all = {ch: max(x for x, _ in bitmap(ch, True)) + 1 for ch in ORDER if bitmap(ch, True)}
    # The narrow face's last outline column: the same glyphs, but its capitals are the 5 px ones.
    right_n = {ch: max(x for x, _ in bitmap(ch)) + 1 for ch in ORDER if bitmap(ch)}
    for ch, a in ADVANCES.items():   # an own advance holds the glyph's outline
        assert right_all[ch] < a and right_n[ch] < a, ch
    lead = {ch: min(i for r in rows for i, c in enumerate(r) if c == '#') for ch, rows in BOLD.items() if rows}
    meta = {
        'cell': [WIDE_W, CELL_H], 'narrow_cell': [CELL_W, CELL_H], 'cols': COLS, 'advance': 8, 'clip': WIDE_W,
        'narrow_advance': 6, 'narrow_clip': 7, 'narrow_inks': list(NARROW_INKS), 'caps_right': right,
        'right': right_all, 'narrow_right': right_n, 'advances': ADVANCES,
        'cap': 6, 'inks': sorted(INKS), 'glyphs': ''.join(ORDER), 'clock': ''.join(BOLD), 'clock_cell': '6m + 2',
        'clock_lead': lead,
        'colours': {k: v[0] + [v[1]] for k, v in INKS.items()} | {'money': MONEY[0] + [MONEY[1]]},
    }
    for name in ('pale', 'quiet'):
        bands, outline = INKS[name]
        for m in (2, 3, 4, 5, 6):
            cell = 6 * m + 2
            sheet = Image.new('RGBA', (cell * len(BOLD), cell), (0, 0, 0, 0))
            for i, rows in enumerate(BOLD.values()):
                ink = {(1 + x * m + dx, 1 + y * m + dy): y // 2
                       for y, r in enumerate(rows) for x, c in enumerate(r) if c == '#'
                       for dx in range(m) for dy in range(m)}
                ring = {(x + dx, y + dy) for x, y in ink for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - set(ink)
                for x, y in ring:
                    sheet.putpixel((i * cell + x, y), hexrgb(outline))
                for (x, y), band in ink.items():
                    sheet.putpixel((i * cell + x, y), hexrgb(bands[band]))
            sheet.save(OUT / f'clock-{name}-{m}.png')
    (OUT / 'font.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1) + '\n')
    print('font sheets:', ', '.join(f'font-{n}.png' for n in INKS), f'({len(ORDER)} glyphs)')


if __name__ == '__main__':
    main()
