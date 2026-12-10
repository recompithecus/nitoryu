# Handoff: fix round 3 (the direction's round-3 review)

Agent: fix3 (child). Started 2026-12-10 from `2903a61` on `lab/second-screen`.
Spec: `docs/UI-CRITIQUE.md`, section "Round 3 (direction review)". Where it disagrees with
round 2 or with `docs/UI-DIRECTION.md`, round 3 wins. Tools, checks and earlier readings:
`docs/HANDOFF-fix2.md`. `UI-DIRECTION.md` is the direction's document and is not edited.

## State: done; A15 and A20 wait for the direction

- [x] 1. P1 the frame: every position from the window size only, equal to `full` at that size
- [x] 2. P2 fixes 2–6: scroll column 2, strip 104 + 32 + 104, 480 tiredness unit, apostrophe, `Day: --`
- [x] 3. Checks: A16 on `full`; A17 units and one quiet band; A18 and new A21 on every state;
  test-plan asserts the frame, the grid and the floor; README names the floor and `HUD = false`
- [x] 4. Renders: 40 stills (ladder and stress set), take, reduced clip, 7 filmstrips;
  `docs/mockup/`; `DIRECTION.md` measured cells
- [x] 5. test-plan and check-look once on the final committed tree (results below)

Re-run everything: see README "Run".

## What changed, by review item (native px)

| Review item | Where | Result |
|---|---|---|
| 1 P1 the frame | `logic.js`: `frame()` lays out `FULL` (5 finds, 5 scrolls, up to 3 caption rows) at the size; `plan(w, h, hud, c)` returns the frame with only the window's height (`k ≤ kMax` caption rows) and the quiet tier's height from `c` | Thor: clock y 65, ruler y 107, window y 149, quiet tier y 153, `kMax` 3. 480: 92, 140, 166, 251, `kMax` 1. Strip: 2, 32, 2, 58, `kMax` 3. The same in every state and in all 1367 take frames that show the panel (A21) |
| 2 P2 scroll grid | `quietGrid()`, `drawQuiet` | `Lumina:` on scroll column 1; the equipped scroll's glyph-icon on column 2: Thor x 233, 480 x 83, strip x 190 |
| 3 P2 strip finds | `K.FIND_GUTTER`, `quietGrid()` | finds columns x 138–241 and x 274–377; scroll columns x 138, 190, 274, 326; counts end on x 241 and x 377 |
| 4 P2 480 tiredness | `dayParts` | `Tired` x 70, gauge x 103–151 (49 wide), notch at 70 %; the same unit inline on the Thor (x 217–298) and the strip |
| 5 P2 apostrophe | `make-font.py` `G["'"]` | ink in cell columns 1–2 (`.#` / `#.`), both faces; the advance is unchanged |
| 6 P2 `Day: --` | `drawHud` | the `Day:` row stays without a clock; `--` in `ink.quiet` (narrow face), right-aligned where the day value ends |
| Decision 3 | `test-plan.js` `FLOOR`; README "The frame and the floor"; `logic.js` `const HUD` | the least width for 9 heights, with and without the HUD, may not rise |

## Departures from the review, with the reason

| # | Review | Built | Reason |
|---|---|---|---|
| 1 | Frame table: ruler y 139 (480 column) and y 31 (strip) | y 140 and y 32 | Decision 1 says the frame is the layout of `full`. On the round-2 `full-beside` and `full-strip` renders (aka, measured before they were replaced) the ruler's gold.1 frame row is y 140 and y 32. The review's 139 and 31 are one row higher: the now marker's top row (it stands 1 px above the ruler). On the Thor the review's 107 is the ruler's own row |
| 2 | Right-aligned counts end on the column's edge | `RIGHT()` in `logic.js` now gives every glyph's own last outline column (font.json `right`), not 6 for all non-capitals | A18 on every state found `morning-thor` and `one-*` 1 px short: a count of `1` ends one column before a `2` or `9`. A money value or a time that ends in `1` also moves 1 px right now. test-plan checks `RIGHT()` against the font script for every glyph |
| 3 | `hud = false` frees the HUD band's 42 rows | `const HUD = true` at the top of `view/logic.js`, beside `MOTION` | `tick` passed `true` to `plan` with no way to change it, so the remedy did not exist for a user. `false` drops the HUD band; the README names it |
| 4 | Strip finds columns 104 + 32 + 104 | the same at a 240-wide quiet tier; the gutter yields down to 6 when the strip's tier is narrower (each column stays ≥ 92) | A gap yields before content (intrinsic-design rule 6): on a narrower strip a fixed 32 would squeeze the columns under the widest finds row (`Techniques 99`). The target strip is unchanged |
| 5 | Apostrophe "in columns 1–2" | a 1 px slanted stroke, `.#` over `#.` | The review fixes the columns, not the shape. The stroke matches the comma's slant and keeps one stroke weight |
| 6 | Re-render and refresh `docs/mockup/` | `docs/mockup/` also holds the 7 filmstrips | The round-3 review read `strip-well` from aka; it is now in the repository too |
| 7 | "One more `--` string in §10" | `UI-DIRECTION.md` not edited | It is the direction's document (as in round 2). The string is in `drawHud` and in this handoff |

Scroll column 2 needs two offsets to land on the review's coordinates: on one finds column it is
the middle of two halves 6 apart (Thor 161 + 72 = 233, 480 8 + 75 = 83); on the strip's 104-wide
columns it is half the column (138 + 52 = 190, 274 + 52 = 326). This reproduces the review exactly;
it is a note, not a departure.

## How the checks read the review

| Check | Reading | Why |
|---|---|---|
| A16 | `full` only, at the three target sizes | decision 2 |
| A17 | the tiredness row on its own row (480) is a label-and-value unit and is not a band; the quiet tier is one band | rule (a) and (b) of the review's A17 ruling |
| A18 | every still that shows a state at the three target sizes (30 stills). The now marker's overhang (the columns outside the ruler) is blanked before measuring. In the row form with no quiet tier (`empty`, `hp125`), the bottom tier is the window alone, measured against the window's own box | The marker is a pointer that overhangs the ruler by its half width (4 px) at 00:00 and 23:45, by design (`K.OVERHANG`); it is not a tier's edge. With no quiet tier the bottom tier's right edge can only be the window's |
| A21 | measured on the pixels, never read from the plan: the clock's top and first column, the ruler's top row and both ends, the window's top row and left edge, the quiet tier's first row and first column, the HUD clusters' outer edges. Compared to the same measures on `full` at the same size, 0 px | The review's list, plus the ruler's right end and the HUD edges (both are column lines of A18) |
| A21, the clock | `--:--` has no ink in its top rows, so the drawn string's top-ink offset in the clock sheet (`m` for the colon) is subtracted before the compare | Otherwise a missing clock would read as a moved clock |
| A21, the ruler | the end that the now marker covers (near 00:00 and 23:45) is not measured; the other end is | The marker hides the ruler's first or last columns |
| A21, the take | h264: colours matched with a tolerance; a sample counts as ink above 18 (ringing reaches 14 in this take; the dial's darkest outline, gold.0, is 24); a top row is read on horizontal pairs, an edge column on vertical pairs | Two ringing samples above the clock (16.03 s and 17.17 s) read as y 64 at threshold 12 |

## Checks on the final committed tree

Run once on `12b64ba` (renders made from `361e429`; `view/`, `tools/` and `mock/` are the same in
both). test-plan: exit 0, 342 sizes, 111 switches at ±1 px, 11 states, the floor table as in the
README. check-look: exit 0; `out/look/report.md` on aka.

| Check | Result | Measured |
|---|---|---|
| A1 | pass | 40 stills, 0 off-grid px |
| A2 | pass | `ideal-thor` 56 colours, 0 undeclared |
| A3 | pass | blue: Thor 11.8 %, 480 15.9 %, strip 11.5 % (≤ 20 %) |
| A4 | pass | 28 windows, longest empty run ≤ 6 rows |
| A5 | pass | clock cap over text cap: Thor 6.0×, 480 5.0×, strip 4.0× |
| A6 | pass | the clock is the largest blob; its largest blob 2.39× the largest outside it |
| A7 | pass | HUD offsets within 1 px of g1; HP fill 47×2 |
| A8 | pass | HP 125/150: yellow 39, red 8 |
| A9 | pass | 99 views, nothing cut or omitted while a row is free |
| A10 | pass | test-plan as above |
| A11 | pass | 28 words at rest (≤ 28) |
| A12 | pass | ticks lit 2 cells; marker 0 → 84 px over 13 cells; well flashes 3, 3, 2 cells; 57 clock steps, all 15 minutes; 17 cuts, none longer than a cell |
| A13 | pass | 40 sheets and sprites |
| A14 | pass | every art file equals its script output |
| A15 | pending direction review | |
| A16 | pass | `full` only: Thor 23.3 % empty, run 24, 10 under; 480 21.7 %, 8, 2; strip 10.8 %, 7, 7 |
| A17 | pass | longest empty run: Thor 44 (≤ 48), 480 21 (≤ 24), strip 48 (≤ 102) |
| A18 | pass | 30 stills: Thor edges {4, 11, 161} / {298, 305}; 480 {8} / {151}; strip {4, 138, 390} / {377, 523, 655} |
| A19 | pass | 725 marks, 0 unexplained |
| A20 | pending direction review | |
| A21 | pass | 30 stills equal `full` at their size, 0 px; take: 1367 of 1472 frames measured (the rest black after the feed stops (45.50 s on)), every position equal to `full-thor` |

## Not settled (raise with the direction)

1. The well flash measures 3, 3, 2 cells in this take (round 2: 2, 2, 3). A12 passes within one
   cell. The 3-cell flashes are the two events that also change the window's height.
2. Nothing was checked on the Thor (open since round 2).
3. `ideal-portrait` and `ideal-phone` still put the slack into wide gaps (the review saw it; not a
   target size).
