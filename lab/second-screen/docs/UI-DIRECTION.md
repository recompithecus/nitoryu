# Musashi second screen: UI direction

Owner: direction. Date: 2026-12-09. Status: ready to build as a mock-up. It replaces the look
in `BRIEF.md`. The data rules, the feed and the scope questions stay. The critique that led
here is in [UI-CRITIQUE.md](UI-CRITIQUE.md).

Mode: **product**. The game is the design system. Every colour, shape and state below names the
capture it comes from. Captures (on zao, `/tmp/musashi-evidence/`, reference only):

- `g1-first-control.png`: the field HUD.
- `menu-config.png`: the CONFIG window.
- `loaded-forest-stream.png` (HP 125/150) and `play-after-walk.png` (HP 140/150): the HP bar.
- `t1-title.png` and `t2-title-menu.png`: the title screen.

The game draws at 320×240 native px. The captures show it at ×4.5, so 1 native px is 4.5 capture px.

Confidence labels: **verified** means I measured it on a capture. *Inferred* means it is consistent
with the evidence and not proven. *Guess* means a value that must be measured before polish.

## 1. The problem

The first mock-up has the right parts in the wrong form. It has four equal quadrants of
saturated menu blue (68 % of the panel), and most of that blue is empty. It mixes five pixel
scales and draws a vector stroke around a TTF. Nothing leads the eye. The game never looks like
that: its one menu window is about 17 % of its screen, sized to its rows, on a dark scene. Every
pixel sits on one grid.

## 2. The direction in one paragraph

**A second PS1 screen.** Draw the Thor panel as if it were a second 310×270 framebuffer. The
game draws its own 320×240 screen at ×4, and we draw ours the same way, with one native grid and
one integer scale. The game's HUD runs across the top at native size, next to the game screen's
bottom edge. Under it is Musashi's day, the one bold element: the 24 h clock in the HUD's own
lettering at three times its size, over a gold-framed 24-hour ruler. A small gold dial (the
title menu's cursor) marks the current time on the ruler. Below the day there is one game
window, ITEMS, with the 12 item wells. It is sized to its content and is the only blue on the
panel. Scrolls and finds sit beside it as quiet lines on black. Black is the ground, as the
letterbox is in the game. Nothing else is decoration.

Why the day leads: the clock and tiredness are the system that only Musashi has. They change
every few seconds, so this is the live part of the panel, as the map is in the Dread lab. They
are also the part that the game's HUD shows smallest. HP and BP are already loud by their own
colour, so they need no extra size.

## 3. Two credible directions; I recommend A

| | A. Second PS1 screen (recommended) | B. The pause menu, laid open |
|---|---|---|
| Idea | HUD band, the day as hero, one content-sized ITEMS window, quiet lines on black | One tall CONFIG-style window lists the pause sub-menu entries (Sword, Items, Musashi's Level, Rescue List, Play Time) with their values beside a column with the HUD |
| Faithful to | the HUD (seen) and the CONFIG window construction (seen) | the pause sub-menu, which **no capture shows yet** |
| Blue share at 1240×1080 | about 14 % (window 134×89 of 310×270 native) | about 45 % |
| Hierarchy | one hero (the day) | a list of labels with equal weight; a menu with no cursor |
| Risk | the ruler is our construction (the vertical gauge's frame, turned on its side) | it copies screens we have not seen; Simon's blue complaint returns |
| Cost | a new `plan()` and art; the feed adds two fields (§12) | less layout work; a capture session before any of it can be checked |

B fails on the two things Simon named: the blue mass, and no clear place for the eye. Choose B
only if Simon wants the companion to be the pause menu and nothing more. That is product intent,
so ask it as a scope question if it comes up.

## 4. Tokens

### 4.1 Grid and scale

| Token | Value | Source |
|---|---|---|
| Native px | 1 unit of layout; every rect, glyph and icon edge is a whole native px | the game's 320×240 framebuffer |
| `S` | the integer scale; screen px = native px × S. S = 4 on the Thor | the game shows ×4.5 on 1080 (capture) |
| Cell | 8×8: glyph advance 8, cap height 6, a 1 px outline above and below | **verified** on `g1`: "HP·150/150" is 10 cells over 355 capture px (7.9 native per cell); at x 475 the outline is 906–909, the fill 910–935, the outline 936–939 |
| Text row pitch | HUD 11, window rows 14 | the right HUD cluster's rows are about 10.4 apart; the CONFIG rows are 14 apart (63 capture px) |
| Clock glyphs | the same face, pixel-doubled (×2) or tripled (×3); the edges stay on the native grid | ours |

### 4.2 Colour (every value has a source; the hex values come from `BRIEF.md` unless marked)

| Token | Value | Role | Source |
|---|---|---|---|
| `ground` | `#000000` | the panel | the game's letterbox. True black: a tinted near-black is a generated-UI tell |
| `ink.pale` | bands `#f0f0f8` / `#b8b8e0` / `#7878b8`, outline `#181838` | HP numbers, money, clock, labels | `g1`, re-sampled 2026-12-09 (rows 910–935) |
| `ink.green` | `#f8f830` / `#98f830` / `#30e030` | BP numbers | `g1` |
| `ink.blue` | `#f8f8f8` / `#b8d8f8` / `#6098f8`, outline `#001898` | the Fusion label; text in the window | `g1` "Fusion", `menu-config` rows |
| `ink.gold` | `#f8f878` → `#f8e030`, outline `#202030` | "Day: 1 Mon"; our derived numbers (counts, spoil times) | `g1` (outline re-sampled at x 1215) |
| `ink.quiet` | `#7878b8`, flat, outline `#181838` | ruler hour labels | the darkest band of `ink.pale` |
| `money` | `#f8b000` → `#f88800`, outline `#181838` | the money glyph | **verified** on `g1` (x 1230–1240) |
| `hp` | `#f8d800` | HP now | `g1` |
| `hp.missing` | `#f80000` | HP missing; tiredness at 70 % or more | **verified** on `loaded-forest-stream`. `BRIEF.md` lists `#f82000` from `menu-config`; take one value from a lossless capture |
| `bp` | `#00f850` | BP now | `g1` |
| `bar.frame` | `#000000`, 1 px | the frame round every bar | **verified** on `g1` (rows 946–949) |
| `gold.0–7` | `#181000 #403008 #503810 #705010 #988020 #c09828 #e8d038 #f8f048` | dials, the ruler frame, the now marker | `g1` dials |
| `rivet` | `#e8e8c0` | dial rivets, the ruler's end studs | **verified** on `g1` (345,862) |
| `well` | `#404040` | the ruler's well | **verified**: the vertical gauge's interior (`g1` x 280–305) |
| `win.rim` / `win.rim-in` | `#f8f8f8` / `#b3badd`, 1 px each | the window frame | `menu-config` |
| `win.fill` | `#00045c` → `#0004cd`, top to bottom | the window body | `menu-config`. *Guess*: it was sampled over the scene, and the game's box may be translucent. Sample it over black on the build host |
| `win.title` | `#0008c0` → `#0000b0` | the window's title bar | `menu-config` |
| `slot.well` | `#00045c` | an item well inside the window | the top stop of `win.fill` |
| `tired.fill` | `#b8b8e0` | the tiredness gauge below 70 % | the middle band of `ink.pale` |

Not used: the title screen's red rules `#d00020` and white field `#f8f8f8` (§9, held back).
There is no new hue in this list. That is the point.

### 4.3 Type

- **One face:** a bitmap face drawn by hand to the HUD's metrics (§7.1). It is used at 1× for
  all text, and at 3× (Thor) or 2× (column, strip) for the clock only.
- **No TTF on screen.** Press Start 2P goes. Text is drawn as glyph runs from an atlas, as the
  Dread build does (`UI-DIRECTION.md` §9 there): one `Image` per glyph with `source-clip-*`,
  `image-rendering: pixelated`, at S × the multiple.
- **Inks come baked into the atlas.** There is one atlas strip per ink (pale, green, blue, gold,
  quiet, white). The gradient bands are 2 native px each, and the outline is its own ring. Slint
  never strokes or tints text.
- **Case follows the game:** `HP·`, `BP·`, `Day:`, `Fusion`; the window title in capitals
  (`ITEMS`, as `CONFIG`); item names as the game writes them (`Ol' Bread`).
- **Numbers are right-aligned in fixed cell fields**, as the HUD does (`1000` in a 7-cell field).

## 5. Layout: the plan, run on the real sizes

`plan(w, h, hud)` stays one pure function. `hud` is the answer to scope question 2: does the
game's HUD hide while the companion runs? It is a setting, not a size. Default `true`.

**Algorithm.** Measure every block in native px from its real content. Then:

1. For S from 6 down to 1, find the forms that fit in `(floor(w/S), floor(h/S))`.
2. Take the largest S that fits any form. At that S, prefer **row**. Take **strip** when
   `w ≥ 2.6 h`, and **stack** otherwise.
3. Pick the clock multiple: 3× if the vertical slack still allows it, else 2×.
4. Share the remaining slack equally across the gaps between tiers and the far margin. Do not
   give it to a box. The HUD always touches the top edge, next to the game.
5. Centre the native canvas in the window. The leftover is less than S px per axis.

Thresholds are guesses until measured on the Thor (`ROW_MIN = 304×206`, `STACK_MIN = 138×337`,
`STRIP_MIN = 610×105`, `STRIP_ASPECT = 2.6`). The minimums are computed from the blocks, not
typed in.

| Window | S | Native canvas | Form | Clock |
|---|---|---|---|---|
| 1240×1080 (Thor bottom panel) | 4 | 310×270 | row | 3× |
| 480×1080 (beside) | 3 | 160×360 | stack | 2× |
| 1320×260 (strip) | 2 | 660×130 | strip | 2× |
| 620×540 (half) | 2 | 310×270 | row (the Thor layout at ×2) | 3× |
| 1080×1240 | 3 | 360×413 | row | 3× |
| 412×915 (phone) | 2 | 206×457 | stack | 2× |
| 400×300 (tiny) | 1 | 400×300 | row at 1×: a thumbnail, not a product size | 2× |

Below `ROW_MIN` at S = 1, the last rung is two pages (`ITEMS` and `FOUND`), behind a one-row tab
bar under the day. That keeps every value one tap away. No target size reaches this rung.

### 5.1 1240×1080, S = 4, native 310×270 (numbers are native px; ×4 for screen px)

```
x 0  11                                                                 299  310
y 0  ┌─────────────────────────────────────────────────────────────────────────┐
  8  │ ╭───╮ HP· 98/150                                ¤     1150    ╭───╮      │ HUD band [40]
     │ │ ◍ │ ▐████████████████████▌▐██red██▌            Shrink        │ ☺ │      │ 1 px black frames
     │ │   │ ▐██████████████████████████████▌          Day:   1 Mon   │   │      │
 47  │ ╰───╯ BP·110/150                                                ╰───╯      │
     │                                         (gap, a third of the slack)       │
 75  │ ██ ██  ██ ██                                                               │ clock "19:48", 3× [24]
     │ 19:48                                              Tired ▐█████████▌|▐▌    │ gauge 49, notch at 70 %
103  │ ╞═══╪═══╪═══╪═══╪═══╪═══╪═══╪═══╪═══╪═══╪═══╪═══╪══◉╪═══╪═══╪═══╪═══╡     │ ruler 288×8 = 24 h × 12 px
113  │             6                 12                18                        │ hour labels, ink.quiet
     │                                         (gap)                             │
148  │ ┌═══════════ITEMS══════════════┐   ▣ Earth  ▫ ▫                           │ window 134×89
     │ │ [▣][▣][ ][ ][ ][ ]           │                                           │ wells 18, pitch 20×24
     │ │  ▬   ▬                       │   ◆ Bincho                 2              │ time bar under each food
     │ │ [ ][ ][ ][ ][ ][ ]           │   ✿ Minku                  1              │
     │ │ Ol' Bread              4h00  │   ♟ Figures                1              │ caption: the soonest rename
243  │ └══════════════════════════════┘                                           │
270  └─────────────────────────────────────────────────────────────────────────────┘
```

On screen, the clock is 96 px tall, the ruler is 1152 px wide, and an item well is 72 px.

### 5.2 480×1080, S = 3, native 160×360

```
┌──────────────────────┐
│╭──╮ HP· 98/150       │ left cluster, left edge x 8
││◍ │ ▐███████▌▐█▌     │
│╰──╯ BP·110/150       │
│      ¤   1150  ╭──╮  │ right cluster, right edge x 152 (the game's alignment)
│      Shrink    │☺ │  │
│      Day: 1 Mon╰──╯  │
│ 19:48                │ clock 2×
│ Tired ▐██████▌|▐▌    │ own row: it does not fit on the clock line at 144 wide
│ ╞╪╪╪╪╪╪╪╪╪╪◉╪╪╪╪╪╡   │ ruler 24 × 6 px = 144
│     6   12   18      │
│┌══════ITEMS═══════┐  │ window 134 wide
││[▣][▣][ ][ ][ ][ ]│  │
││[ ][ ][ ][ ][ ][ ]│  │
││Ol' Bread    4h00 │  │
│└══════════════════┘  │
│ ▣ Earth ▫ ▫          │
│ ◆ Bincho       2     │
│ ✿ Minku        1     │
│ ♟ Figures      1     │
└──────────────────────┘
```

The fixed height is 337 of 360 native at the maximum count of finds, so the slack is small here.

### 5.3 1320×260, S = 2, native 660×130

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│╭──╮ HP· 98/150   19:48         Tired ▐████▌|▐▌  ┌═══ITEMS════════┐  ¤   1150   ╭──╮    │
││◍ │ ▐█████▌▐█▌   ╞╪╪╪╪╪╪╪╪╪╪╪◉╪╪╪╪╪╪╪╪╪╪╪╪╡    │[▣][▣][ ][ ][ ][ ]│  Shrink      │☺ │    │
│╰──╯ BP·110/150     6     12     18              │[ ][ ][ ][ ][ ][ ]│  Day: 1 Mon  ╰──╯    │
│                  ▣ Earth ▫ ▫                    │Ol' Bread   4h00 │                      │
│                  ◆ Bincho 2   ♟ Figures 1      └═════════════════┘                      │
│                  ✿ Minku  1                                                              │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

The HUD clusters keep the game's places: left end and right end. The horizontal slack is shared
across the three gaps. The finds flow in two columns of up to three rows. Nothing is cut and
nothing is paged.

### 5.4 Ladder rules (intrinsic-design)

1. **Yield order:** gaps shrink to 8 native first. Then the clock drops from 3× to 2×. Then the
   tiredness moves to its own row. Then the ruler pitch drops from 12 to 8, 6 and then 5 px per
   hour. Then S drops by one. Then the pages rung applies. Readouts are never cut while space
   remains.
2. **Groups move whole:** the HUD's left cluster (dial, HP, bars, BP) and right cluster (money,
   Fusion, Day, portrait) never split. The clock and the ruler stay together.
3. **Fixed-size window:** ITEMS is always 12 wells plus one caption row. It does not grow with
   the count, so it is never cut.
4. **`hud = false`:** the band is not drawn, and the day moves to the top edge. Every other rule
   is the same.

## 6. Each element: what it looks like, what it encodes, why

### 6.1 HUD band

- A copy of the game's HUD at 1×, on the native grid. Measure each offset from `g1` and match it
  within 1 native px.
  - **Left dial:** 39×39, `gold.*`, with 4 `rivet` studs.
  - **HP block:** starts 3 px right of the dial.
    - HP text: one 8 px row.
    - Two bars, each 49×4 outer: a 1 px `bar.frame`, a 2 px fill and a 1 px frame. The fill is
      47 px long (**verified**: 212 capture px). The gap between the bars is 2 px.
    - BP text: one 8 px row.
    - The block is centred on the dial.
  - **Right cluster:**
    - The money glyph (8×8) and the money digits, right-aligned in a 7-cell field.
    - `Fusion` or the held skill's name, in `ink.blue`.
    - `Day:` and the day number with the weekday, in `ink.gold`. The `Day:` line looks like a
      second, narrower face (*inferred* from `g1`; measure it).
    - The portrait dial: 39×39, ending at the right edge.
- **HP bar encoding (fixed against the first mock-up):**
  - The `hp` fill is HP now. The `hp.missing` red is the rest, and it stays red.
  - There is no grey track. **Verified:** at 125/150 the yellow is 0.829 of the bar.
  - BP's empty colour is unseen: draw it black until a capture shows it.
- **Left dial:** draw it, because it is the HUD's anchor shape. Its meaning is unknown, so it
  never changes state.
- **Vertical gauge above the left dial:** do not draw it (§9).

### 6.2 The day (the hero)

- **Clock:** `HH:MM`, 24 h, two digits each, in `ink.pale` at 3×.
  - Size: 120×24 native, 480×96 px on the Thor.
  - It is the largest thing on the panel. It is a copy of the HUD's own clock lettering, scaled
    up as the game's own pixels.
  - It steps once per game minute (every 0.5 real s). The colon does not blink.
- **Tiredness:** sits right-aligned on the clock line.
  - The word `Tired` in `ink.pale`, then a 49×4 gauge in the HP bar's construction.
  - The fill is `tired.fill`, and a 1 px gap in the frame marks 70 %.
  - At 70 % or more, the whole fill turns `hp.missing` red. **Verified rule:** over 70 % Musashi
    slows down. Red is the HUD's own colour for loss.
  - One signal only. The portrait shows what the game's portrait shows, and nothing invented.
  - When the game's own tiredness reading has been captured, use its form (a number or a gauge)
    and its word. It replaces this one.
- **Ruler:** 288×8 native (24 hours × 12 px), in the gauge's construction turned on its side.
  - A 1 px `gold.1` outer frame, a 1 px bevel (`gold.5` on top, `gold.3` below) and a `well`
    interior. `rivet` studs (2×2) sit at the two ends.
  - Hour ticks are 1 px `gold.0`, 2 px tall at every hour and 4 px at 6, 12 and 18.
  - **Encodes:** the time of day as a place.
- **Now marker:** a 9×9 gold mini-dial. It is the twin-dial cursor of the title menu
  (`t2-title-menu.png`), redrawn small.
  - It is centred on the ruler at `x = minutes / 5`.
  - It steps 1 native px every 5 game minutes (2.5 real s). There is no tween.
- **Hour labels:** `6`, `12` and `18` in `ink.quiet`, centred under their long ticks.
- **Weekday:** not repeated here. It is in the HUD (`Day: 1 Mon`).

### 6.3 ITEMS window

- **Construction:** the CONFIG window.
  - Frame: a 1 px `win.rim` and a 1 px `win.rim-in`.
  - Body: the `win.fill` gradient.
  - Title bar: 13 px, `win.title`. The title `ITEMS` is centred in the menu ink.
- **Wells:** 12 wells, 6×2, each 18×18 `slot.well`, pitched 20 across and 24 down.
  - The 12 is the game's slot count (**verified** research), so empty wells reveal nothing.
  - A held item draws its 16×16 icon, centred.
- **Spoil bar:** a food that will still be renamed gets an 18×4 time bar under its well, in the
  HP bar's construction with an `ink.gold` fill.
  - **Encodes:** the share of its current stage still to run.
  - It needs `stage_min` from the feed (§12).
  - The last stages (Yogurt, Rot Bread) and Cheese get no bar.
  - The bar is not drawn at all if scope question 5 answers "stage only".
- **Caption row (14 px):** the soonest food to be renamed.
  - It shows the game's current name (`Ol' Bread`) in the menu ink, then the game time to the
    rename (`4h00`) right-aligned in `ink.gold`.
  - With no perishable food, the row goes and the window is 14 px shorter.
  - If the game turns out to use one icon for every stage, each food needs its name. Then the
    caption becomes up to three rows (ordered soonest first), and a fourth or later food is
    named only in its own well's long-press (later), not cut silently. Decide when the art is
    decoded.
- **Size:** 134×89 native, 536×356 px on the Thor. This is the only blue on the panel.

### 6.4 Scrolls and finds (quiet tier, no window)

- **Scrolls:** the equipped scroll's 16×16 icon, then its name (`Earth`) in `ink.pale`, then the
  other found scrolls as 16×16 icons with a 2 px gap.
  - Only found scrolls are drawn: no empty sockets, no "of 5".
  - The HUD's Lumina status shows the equipped scroll (verified research).
  - We put it first, and we do not duplicate it in the band.
- **Finds:** one 14 px row each, only when the count is ≥ 1. The order is Bincho, Minku,
  Figures, Armor, Techniques.
  - Each row: an 8×8 glyph-icon (like the HUD's money glyph), the game's word in `ink.pale`, and
    the count right-aligned in `ink.gold`.
  - No totals, no `×` sign.

## 7. Art plan (no game data; all drawn for the mock-up)

All mock-up art lives in `view/art/`. It is drawn by a script or by hand, never traced from a
capture. Real art is decoded later on the build host only, and it replaces these files one to
one at the same sizes.

**Bar for every sprite:**

- whole native px, drawn at 1× and shown only at the integer S;
- no anti-aliasing, no alpha other than 0 or 1;
- light from the top left;
- a 1 px outline in `#181838` (the HUD's outline), or `gold.0` on gold objects;
- at most 3 tones per material, plus the outline;
- each sprite uses at most 16 colours, and only colours already in §4.2 or its own material
  ramp;
- no gradients, apart from the text bands and the window fill.

Check each sprite on a contact sheet at 1× and at ×4 beside the `g1` HUD crop.

| Asset | Size (native) | Spec |
|---|---|---|
| Glyph atlas | 8×8 cells, printable ASCII plus `·` (2×2 dot, centred) and the money glyph | Cap 6, x-height 4, descender 1 (it sits in the outline row). Stems 1 px; the narrow glyphs (`i l 1 : · '`) are 2–4 px of ink, centred in the cell. That is why "F u s i o n" looks spaced in the game. The outline is a separate 1 px ring on the 8-neighbourhood. The 3 gradient bands are 2 rows each. Draw the strings `HP·150/150`, `BP·150/150`, `1000`, `Fusion` and `Day: 1 Mon` first, and overlay them on the `g1` crop at 1×: the advances must match exactly. `tools/make-font.py` writes the atlas and its metric JSON from bitmaps written in the script. |
| Dial (left) | 39×39 | 8-tone `gold` ramp; a 3 px rim with a bevel, a sphere with two horizontal grooves (as `g1`), 4 `rivet` studs at about 1, 4, 7 and 10 o'clock |
| Portrait dial | 39×39, a 29 px inner disc | The same rim. The inside is a placeholder face that reads as a boy with spiky purple-blue hair and a grin: 3-tone skin, 1 px outline, no flat discs. One state per *verified* game portrait state only; until those are seen, one state. |
| Now marker | 9×9 | the dial in miniature: 1 px `gold.0` ring, `gold.6` face, one `rivet` pixel at the top left |
| Item icons | 16×16 | Bread ×3 stages, Milk ×3, Cheese, and two non-food items. Each stage must read apart at 1× by its silhouette (Rot Bread gets a green mould patch, Yogurt a cup), not by tint alone. |
| Scroll icons | 16×16 | a rolled scroll with an element mark. The element colours are a *guess* until the game's scrolls are decoded. |
| Find glyphs | 8×8 | Bincho (a charcoal stick), Minku (a small round creature), Figure (a figure on a base), Armor, Technique. Each is drawn in the glyph-atlas style. |
| Ruler | built by `main.slint` from `gold.*` and `well` rects | no image |

**Removed:** `hand.png` (there is no cursor), `sun.png` and `moon.png` (invented), and
`skill-a…e.png` (there is no skill list). `drans.png` is replaced by the money glyph in the atlas.

## 8. Motion

There is one orchestrated moment. Everything else is a cut or a 2-frame flash, as the game does.
There is no idle loop: the Thor's fan matters, and a redraw costs.

| Element | Kind | Trigger | Property | From → to | Start | Duration | Easing |
|---|---|---|---|---|---|---|---|
| **The new day** (orchestrated) | answers a game event | `scene` goes from standby to field and `clock.day` has grown (Musashi woke up) | 1. `Day:` line and clock | old → new | 0 | cut | — |
| | | | 2. ruler ticks | `gold.0` → `#f8f8f8` → `gold.0` | 0 | 2 frames | step |
| | | | 3. now marker x | 0 h → now | 67 ms | 400 ms | linear, stepped on native px |
| | | | 4. tiredness fill | old → new | 67 ms | 400 ms | linear, stepped |
| Item well | answers a game event | an item enters, leaves or is renamed | well frame | `slot.well` → `win.rim` → `slot.well` | 0 | 2 frames (67 ms at 30 fps) | step |
| HP/BP bars | answers a game event | the value changes | fill width | old → new | 0 | cut, until the game's own drop has been measured on `play.mp4` | — |
| Tiredness at 70 % | state | the value crosses 70 % | fill colour | `tired.fill` ↔ `hp.missing` | 0 | cut | — |
| Now marker | clock | every 5 game minutes | x | +1 native px | 0 | cut | — |
| Standby | scene | `scene` is not field | nothing; the values freeze | — | — | — | — |

Reduced motion: `MOTION = false` turns every row into its end state at 0 ms.

## 9. Eye flow, encodings, held back, text budget

**Eye flow:**

| Screen | First | Then | Then | Quiet | Primary action |
|---|---|---|---|---|---|
| Thor, play | the clock `19:48` (the largest glyphs) and the gold now marker | the HP/BP bars (the saturated yellow, red and green) | the ITEMS window (the only blue) | scrolls, finds, hour labels, the left dial | none: the panel informs |
| Thor, HP low | the red that fills most of the HP bar | the clock | — | as above | none |
| Thor, tired ≥ 70 % | the red tiredness gauge beside the clock | the clock | — | as above | none |
| Standby | as play, frozen | | | | none |
| No game | black | | | | none |

**Encodings:**

| Visual | Encodes | Word kept |
|---|---|---|
| Clock glyphs at 3× | the game time | none; `19:48` is its own word |
| Ruler and now marker | the time as a place in the 24 h day | the hour labels `6 12 18` |
| Tiredness gauge and its 70 % notch | tiredness, and the verified slow-down point | `Tired` |
| HP bar yellow and red | HP now and HP missing, as the game shows | `HP·98/150` |
| Item well and icon | an item held in one of the 12 slots | the caption names the soonest food |
| Spoil bar under a well | the share of the current stage still to run | `4h00` in the caption |
| Gold counts | found counts | the category word |
| Well flash | this slot just changed | the slot itself |

**Held back:**

| Considered | Why it stays out |
|---|---|
| The title screen's red rules round the clock, and its white field | In the HUD, red means loss (the HP bar). A red rule would dilute that one meaning. A white field glares beside a dark game. It is the strongest flourish on offer, and it does not earn its place. |
| Night shading on the ruler; sun and moon icons | The night hours are unknown. Shading would state a guess as a fact. |
| A list of learned Fusion skills | The HUD shows only the held skill, and no game list is known. Revisit if a capture shows one. |
| Spoil times as marks on the ruler | That would be a second encoding of the same fact, and food that spoils after midnight would fall off the ruler. |
| The vertical gold gauge | Its meaning is unknown. A gauge implies a value, so a wrong reading is worse than none. The static left dial stays as shape only. |
| Musashi's Level, Rescue List, Play Time, boss gauge, R1 charge | Not in the feed. The boss gauge and the R1 charge are twitch feedback that belongs on the game screen. |
| Totals, empty scroll sockets | They reveal what is still missing. |
| The red hand | It is the player's menu cursor in the game. This panel has no cursor. |
| Panel rim glint, standby dim, scanlines or a CRT filter | No information. The dim muddied the blue (`standby-thor`). |
| Tabs at target sizes | Every value fits inline at 1240×1080, 480×1080 and 1320×260. Tabs remain only as the last rung. |

**Reference:** Simon has approved no companion screen. Judge against the `g1` HUD crop, the
`menu-config` window crop and this eye-flow table.

**Text budget at rest (Thor ideal):**

| Area | Words | Count |
|---|---|---|
| HUD | `HP·98/150`, `BP·110/150`, `1150`, `Shrink`, `Day: 1 Mon` | 7 |
| The day | `19:48`, `Tired`, `6`, `12`, `18` | 5 |
| ITEMS | `ITEMS`, `Ol' Bread`, `4h00` | 4 |
| Quiet tier | `Earth`, `Bincho 2`, `Minku 1`, `Figures 1` | 7 |
| Total | | 23 (the first mock-up had 29, and 4 of those were invented titles) |

## 10. Copy (every visible string)

- **HUD:** `HP·` + HP now/max, `BP·` + BP now/max, the money digits, `Fusion` or the held
  skill's name, `Day:` + the day number + the weekday.
  - The weekdays are `Mon Tue Wed Thu Skyday Sat Sun`. Check the game's short form of Skyday on
    a capture. Until then, print `Skyday` in full; it fits the 10-cell field.
- **The day:** the clock `HH:MM`, `Tired`, and the hour labels `6 12 18`.
- **Window:** `ITEMS`, the item names as the game writes them, and times as `4h00` or `45m`
  (game time). There is no "left": the caption's place says what the time means.
- **Quiet tier:** the scroll names `Earth Water Fire Wind Sky`, then `Bincho`, `Minku`,
  `Figures`, `Armor` and `Techniques`, each with digits.
  - *Unverified:* these are the research's words, not the game's. Take the game's own English
    words from the build host before polish (for example "Bincho Field", "Action Figure").
- **Pages rung only:** `ITEMS`, `FOUND`.
- **No game:** nothing (black).
- **Waiting for the feed:** nothing (black). The same rule as Dread: anything drawn would compete
  with the game.

Elision uses `...` from the atlas, never `…`, unless the game's font has it.

## 11. Stress set (render each at 1240×1080, 480×1080 and 1320×260)

| Case | What the UI does |
|---|---|
| Blank (no game, `valid: false`) | black |
| Standby | as ideal; the values frozen |
| Partial: no `clock` | the clock shows `--:--` in `ink.quiet`; the now marker and the tiredness gauge are not drawn; the ruler stays |
| Partial: no `bag` | 12 empty wells, no caption row |
| Error (the feed stops mid-session) | the last values stay. *Gap*: the project has no stale rule. Proposal: after 5 s with no line, the clock turns `ink.quiet`. Ask Simon only if he notices it. |
| Items 0 / 1 / 12 (12 perishable foods) | 0: empty wells. 1: one icon, one bar, the caption. 12: twelve icons and bars; the caption names the soonest. The window never grows. |
| Finds 0 / all five categories at 99 | 0: the rows are absent. 99: five rows (Thor, 480) or two columns of three (strip) |
| Scrolls 0 / 5 | 0: the row is absent. 5: one named and four icons; the row fits 138 of 144 native px |
| Longest values | HP `999/999`, money `9999999` (7 cells), `Day: 99 Skyday`, a held-skill name of 12 characters (cut with `...` to the 10-cell field), a food name of 16 characters with no break (cut with `...` before the time, which never cuts) |
| HP 0, BP 0 | both bars all red (HP) or all black (BP); the numbers show `0` |
| Tiredness 0, 69, 70, 100 | empty; fill just left of the notch; fill turns red; full red |
| Time 00:00, 23:59 | the marker at the left stud and at the right stud, never outside the ruler |

## 12. Feed changes for the build (FEED.md)

| Field | Change | Why |
|---|---|---|
| `bag[].stage_min` | new: game minutes in the current stage, in total | the spoil bar's denominator |
| `scrolls` | add `equipped` (an id or null) | the HUD's Lumina status; we draw it first |
| `minku`, `figures`, `armor`, `techniques` | counts as already drafted, plus `armor` and `techniques` | finds |
| `fusion.learned` | no longer drawn | held back (§9) |

## 13. Acceptance bar: the build must pass every check before Simon sees it

Each check is a script or a measured number, run on aka. A failure blocks the hand-over.

| # | Check | Pass |
|---|---|---|
| A1 | **Grid:** render `ideal` at each size, downscale by S with point sampling, upscale by S, and compare | 0 differing pixels outside the centring margin |
| A2 | **Palette:** count the distinct colours in `ideal-thor` | ≤ 64, and every colour is in §4.2 or in a sprite's declared ramp |
| A3 | **Blue budget:** pixels that are `win.*` or `slot.well` over all pixels | ≤ 20 % at every size in §5; about 14 % on the Thor |
| A4 | **No empty boxes:** inside the window, rows that hold no content pixel | ≤ the declared padding (6 px a side) |
| A5 | **Hero:** the cap height of the clock over that of any other text | ≥ 2.5× on the Thor, ≥ 2× elsewhere |
| A6 | **Eye-first:** blur `ideal-thor` with a 12 px Gaussian, then threshold at half the luminance contrast to the ground | the largest connected blob is the clock (about 480×96 px); each gold dial blob (about 156 px across) is smaller |
| A7 | **HUD fidelity:** overlay our HUD band at 1× on the `g1` HUD crop at 1× (on aka; the crop stays there) | the glyph advance is 8 on every string; the bar is 47×2 fill with a 1 px frame; each offset is within 1 native px |
| A8 | **HP encoding:** HP 125/150 | the red is 8 of 47 fill px (±1) |
| A9 | **No hidden content with room left:** for every stress case, no `...` or omitted item while a free row exists in the same block | 0 cases |
| A10 | **Plan tests:** `tests/test-plan.js` at 1 px either side of each S switch and each form switch, plus all sizes in §5 | in bounds, no overlap, pure, nothing unreachable |
| A11 | **Text budget:** words at rest in `ideal-thor` | ≤ 23 |
| A12 | **Motion:** a filmstrip of the take at 30 fps | the new day: 2 cells of tick flash, then the marker in 12 ± 1 cells. Item flash: 2 cells. No other cell-to-cell change at rest, apart from the clock and the marker steps |
| A13 | **Art:** a contact sheet of every sprite at 1× and ×4 | each meets §7's bar (outline, ≤ 16 colours, no alpha other than 0 or 1, stages apart by silhouette) |
| A14 | **No game data:** `git status` and `git diff` in the lab | no capture crop, extract or font from the game; the A7 overlay stays on aka |
| A15 | **Taste pass:** I review the renders against this table and the eye flow before Simon does | written verdict in `UI-CRITIQUE.md`, round 2 |

## 14. Evidence still to capture (on the build host; it stays there)

In this order, because each one can change a spec above:

1. The game's tiredness reading and the 24 h clock on the HUD: their place, form and word (§6.2).
2. The pause sub-menu: Items, Sword and Musashi's Level, for the window, slot and icon layout and
   the game's own words (§6.3, §10).
3. The portrait's states: sleepy, asleep, poisoned (§6.1, §7).
4. The HP drop and any flash, from `play.mp4` at its full frame rate (§8).
5. The window fill over black, which tells whether it is translucent (§4.2).
6. BP below its maximum (the colour of the empty part).

## 15. The one thing that must not be lost

**One native grid at one integer scale, written in a bitmap face drawn to the HUD's metrics.**
Without it, any layout reads as a web page wearing a pixel font. With it, even a plain layout
reads as a second screen that the game drew.
