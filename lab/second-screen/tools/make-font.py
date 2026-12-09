#!/usr/bin/env nix-shell
#! nix-shell -i python3 -p python3 python3Packages.pillow
"""Draw the HUD face into glyph sheets, one per ink (UI-DIRECTION.md §4.3, §7).

The face is drawn here by hand, cell by cell, to the HUD's metrics (8 px advance, cap 6,
x-height 4, descender 1, 1 px stems, a 1 px outline ring on the 8-neighbourhood). It is
our own drawing, not the game's font: no game file is read.

Output (view/art/):
  font-<ink>.png  16 columns x 7 rows of 8x9 cells: ASCII 32..127, the extra glyphs, the clock's
  font.json       the metrics and the index of every glyph
Each sheet bakes its ink: three gradient bands of 2 rows (rows 1-2, 3-4, 5-6; the
descender row takes the last band) and its outline colour. Slint never tints or strokes.
Usage: tools/make-font.py"""
import json
import os
from pathlib import Path
from PIL import Image

OUT = Path(os.environ.get('ART_OUT') or Path(__file__).resolve().parent.parent / 'view' / 'art')
CELL_W, CELL_H, COLS = 8, 9, 16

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
# leading dots, so the narrow glyphs (i l 1 : . ') sit in the middle of the cell.
G = {
    ' ': [],
    '!': ['..#', '..#', '..#', '..#', '...', '..#'],
    '"': ['.#.#', '.#.#'],
    '#': ['.#.#.', '#####', '.#.#.', '.#.#.', '#####', '.#.#.'],
    '$': ['..#..', '.####', '#.#..', '.###.', '..#.#', '####.', '..#..'],
    '%': ['##..#', '##.#.', '..#..', '..#..', '.#.##', '#..##'],
    '&': ['.##..', '#..#.', '.##..', '#..#.', '#...#', '.###.'],
    "'": ['..#', '..#'],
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
# The clock (§6.2): the face's digits with 2 px stems. The ink is pixel-tripled (or doubled)
# on the native grid; the outline stays 1 native px, the panel's one stroke weight, and the
# digits share one outline column between them, so the clock reads as one mass (A6).
# Written to clock-<ink>-<m>.png: one row of cells (6m + 2 square), in BOLD's order.
BOLD = {
    '0': ['.####.', '##..##', '##..##', '##..##', '##..##', '.####.'],
    '1': ['...##.', '..###.', '...##.', '...##.', '...##.', '.#####'],   # right of centre: it joins the next digit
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


def bitmap(ch):
    rows = (G | EXTRA).get(ch)
    if rows is None:  # DEL and anything undrawn: blank
        return set()
    return {(1 + x, 1 + y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == '#'}


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def draw_cell(sheet, idx, ink, ch):
    bands, outline = MONEY if ch == '¤' else ink
    ox, oy = (idx % COLS) * CELL_W, (idx // COLS) * CELL_H
    pts = bitmap(ch)
    ring = {(x + dx, y + dy) for x, y in pts for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - pts
    for x, y in ring:
        if 0 <= x < CELL_W and 0 <= y < CELL_H:
            sheet.putpixel((ox + x, oy + y), hexrgb(outline))
    for x, y in pts:
        band = min(2, (y - 1) // 2)
        sheet.putpixel((ox + x, oy + y), hexrgb(bands[band]))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = (len(ORDER) + COLS - 1) // COLS
    for name, ink in INKS.items():
        sheet = Image.new('RGBA', (COLS * CELL_W, rows * CELL_H), (0, 0, 0, 0))
        for i, ch in enumerate(ORDER):
            draw_cell(sheet, i, ink, ch)
        sheet.save(OUT / f'font-{name}.png')
    # Glyph ink never reaches column 0 or 6..7, so a 7-wide clip at a 6 px advance (the
    # narrow Day line, measured on g1 at about 5.9 px a glyph) overlaps only outline.
    for ch in ORDER:
        xs = [x for x, _ in bitmap(ch)]
        assert not xs or (min(xs) >= 1 and max(xs) <= 5), ch
    meta = {
        'cell': [CELL_W, CELL_H], 'cols': COLS, 'advance': 8, 'narrow_advance': 6, 'narrow_clip': 7,
        'cap': 6, 'inks': sorted(INKS), 'glyphs': ''.join(ORDER), 'clock': ''.join(BOLD), 'clock_cell': '6m + 2',
        'colours': {k: v[0] + [v[1]] for k, v in INKS.items()} | {'money': MONEY[0] + [MONEY[1]]},
    }
    for name in ('pale', 'quiet'):
        bands, outline = INKS[name]
        for m in (2, 3):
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
