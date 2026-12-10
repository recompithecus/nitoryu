# Handoff: polish round 4 (round-4 P3 items) and the 3x clock

Agent: polish4 (child). Started 2026-12-10 from `4d8fc5a` on `lab/second-screen`.
Spec: `docs/UI-CRITIQUE.md`, "Round 4 (direction review)", findings 1-4 (P3). Then two owner
decisions (Simon, 2026-12-09), relayed by the parent: clock-cap variants, then the 3x clock.
Tools and rules: `docs/HANDOFF-fix3.md`, README "Run".

## State: done; A15 and A20 wait for the direction; A17 fails (see below)

- [x] P3 1-4 (commit `557dd22`), renders (`9dae5c5`)
- [x] Clock-cap variants: `CLOCK_MAX_M`, `capture.py variant`, `check-look.py --variant` (`789ed61`)
- [x] The 3x clock as the default, the even vertical split, A5/A6/A16 changed, every render (`c298900`)
- [x] test-plan and check-look once on `c298900` (results below)

## Round-4 P3 items (native px)

| Item | Where | Result |
|---|---|---|
| 1 Apostrophe advance 4, both faces | `make-font.py` `ADVANCES` (font.json `advances`); `logic.js` `OWN_ADV`, `run()`, `runW()` | `Ol' Bread`: `'` last ink to `B` first ink is 11 empty columns, the same as `Sour` to `Milk`. Sheets unchanged; only font.json gains keys. test-plan checks logic against font.json; glyph cells use the apostrophe's own advance |
| 2 `Day:` touches `99` | `drawHud`, `K.DAY_GAP = 6`, `TIGHT` | When the gap between the label's outline and the value's outline is under 6, the value's word space advances 4. `full-*`: gap 4 → 6 at all three sizes; the value's inner gap 5 → 3; its right end stays. test-plan asserts gap ≥ 6 in every state |
| 3 `--` ends 1 px short | `RIGHT_N` (font.json `narrow_right`), `runW` | The narrow face now uses each glyph's own last outline column. `--` last ink x 263 on the Thor (R.x + 80), as the value's. A18 has a new line: the Day row's last ink column is R.x + 80 in every still (30 stills pass; reported for `full-*` and `noclock-*`) |
| 4 Handoff text | `HANDOFF-fix3.md` A21 row | "the rest black after the feed stops (45.50 s on)". The check's own report string had the same error; `a21()` now counts black frames before and after the panel |

## The 3x clock (Simon, 2026-12-09)

Simon: "the clock is way too big". Step 1 built a cap and comparison renders (4x, 3x, 2x) in
`~/.cache/musashi-mock/clock-variants/` (sheets and single stills). Simon chose 3x.

| Change | Where | Reason |
|---|---|---|
| `CLOCK_MAX_M = 3` | `view/logic.js`; `ladder()` skips larger multiples | Simon's choice. Every size takes the largest multiple up to 3 (all target sizes are now 3x; the Thor was 6x, the 480 column 5x, the strip 4x) |
| Vertical rule: the spare height is split evenly, in whole rows, over the flexible gaps (under the HUD; between the ruler and the lower block) and the bottom margin; the remainder goes to the bottom; every gap stays ≥ G; gaps inside the lower block stay G | `spread()` in `logic.js`; the row, stack, pages and strip forms; `K.MARGIN` removed | Replaces critique r2 defect 1 (margin 11, spare into the gaps). The parent ruled the even split over Simon's first wording ("the spare goes to the bottom margin"), because a 60-row black band at the bottom is the same dead space |
| A5: clock cap over text cap ≥ 3x at the three target sizes | `check-look.py a5` | Was 5x (Thor), 4x (480, strip). A 3x clock has cap 18 over the text's 6 |
| A6: the clock's blobs together ≥ 1x each HUD dial blob, and ≥ 2x the largest blob below the HUD band | `check-look.py a6` | Was: the largest blob is the clock's, ≥ 2x the largest outside it. At 3x the HUD dials (39 px, the game's own HUD) are larger single blobs |
| A16: the 33 % share clause stays; "no run longer than the clock's height" and "at most 12 rows under the last row" become "no gap and not the margin longer than the even share plus 1 row" (plan `share`) | `check-look.py a16` | The parent's ruling: the old clauses fight the even split |
| test-plan: the frame's margin ≥ 1 and ≤ share + 1, every frame gap ≥ G and ≤ share + 1; the frame table has the new rows | `tests/test-plan.js` | Encodes the new vertical rule |

Frame rows (native px, from plan and from the pixels by A21):

| Size | Clock | Ruler | Window | Quiet tier | Gaps / margin | kMax |
|---|---|---|---|---|---|---|
| Thor 1240×1080 (S 4) | 84×20 at y 67 | y 91 | y 134 | y 138 | 25, 25 / 26 | 3 |
| 480×1080 (S 3) | 84×20 at y 92 | y 128 | y 154 | y 253 | 8, 8 / 1 (tight: share under G) | 2 (was 1) |
| Strip 1320×260 (S 2) | 84×20 at y 2 | y 26 | y 2 | y 55 | 11 / 11 | 3 |

## Departures, with the reason

| # | Asked | Built | Reason |
|---|---|---|---|
| 1 | P3 2: "set the day value in the narrow face" | the crowded value's word space advances 4 | The value is already in the narrow face (`NARROW`, `font-gold-n.png`), so the literal fix changes no pixel. The parent chose this option. The review's factual slip: the crowding is at all three sizes (the HUD has one native layout), not only on the 480 column |
| 2 | P3 3: the `Day:` row joins A18 "for `noclock-*`" | the Day-row line is checked on all 30 framed stills | A superset; every state's value ends on the same column |
| 3 | P3 4: correct the handoff text | also the check's report string | The wrong text came from `a21()` |
| 4 | Variant labels "today (6×)" | "today (6×)" Thor, "today (5×)" 480, "today (4×)" strip | Today's multiple differs per size; the 4× strip variant equals today |
| 5 | Simon: "the spare goes to the bottom margin", "leave no black band between the ruler and ITEMS" | the even split (parent's ruling) | On the Thor a 25-row (100 screen px) band stays between the hour labels and ITEMS, one third of the spare. This is the parent's rule, not Simon's first wording; Simon should see `ideal-thor` |
| 6 | Re-render only what changes | every render after the 3x change | The 3x clock moves every tier |
| 7 | Tests only on aka | one test-plan sanity run on zao during the 3x work | My mistake; every recorded result below is from aka |

## Checks on the final committed tree

Run once on `c298900` (renders from the same view). test-plan: exit 0, 276 sizes, 89 switches at
±1 px, 11 states, floor unchanged. check-look: exit 1 (A17).

| Check | Result | Measured |
|---|---|---|
| A1 | pass | 40 stills, 0 off-grid px |
| A2 | pass | `ideal-thor` 56 colours, 0 undeclared |
| A3 | pass | blue: Thor 11.8 %, 480 18.7 %, strip 11.5 % |
| A4 | pass | 28 windows, longest empty run ≤ 6 |
| A5 | pass (new limit) | 3.0x at every size (≥ 3 at the target sizes) |
| A6 | pass (new rule) | clock 2 blobs, 13216 px; 10.07x the largest blob below the HUD; 1.04x the portrait blob (12736 px), the closest margin in the table |
| A7 | pass | advances 6 and 8; HUD offsets within 1 px of g1 |
| A8 | pass | HP 125/150: yellow 39, red 8 |
| A9 | pass | 99 views |
| A10 | pass | test-plan as above |
| A11 | pass | 28 words at rest |
| A12 | pass | new day at 27.07 s: ticks 2 cells; marker 0 → 84 px over 13 cells; well flashes 2, 3, 2 cells; 57 clock steps; 18 cuts, none longer than a cell |
| A13 | pass | 40 sheets and sprites |
| A14 | pass | art equals script output |
| A15 | pending direction review | |
| A16 | pass (new clauses) | Thor 30.0 % empty, run 25, 25 under (≤ 27); 480 21.1 %, 8, 0 (≤ 9); strip 12.3 %, 10, 10 (≤ 12) |
| A17 | **FAIL** | the clock line, between `19:45` and `Tired`: Thor 122 (≤ 48), 480 60 (≤ 24); strip 74 (≤ 102) passes. Not loosened (parent's ruling): the direction decides this layout |
| A18 | pass | 30 stills, column lines as before; Day row last ink 263 / 109 / 613 |
| A19 | pass | 725 marks, 0 unexplained |
| A20 | pending direction review | |
| A21 | pass | 30 stills equal `full`; take: 1380 of 1470 frames measured (1 black before the feed, 89 after it stops, 46.03 s on), every position equal to `full-thor` |

## Clock-cap variants (before the 3x change; old vertical rule)

`out/variants/m<m>/` on aka, all 34 stills at the target sizes; check-look `--variant`.
"Today" is the 6x/5x/4x build on `9dae5c5`.

| Cap | Clock (native) | A16 `full` Thor / 480 / strip: empty share, longest run (limit = clock h) | Fails |
|---|---|---|---|
| today | 162×38 / 136×32 / 110×26 | 23.3 % 24 / 21.7 % 8 / 10.8 % 7 | none |
| 4x | 110×26 everywhere | 27.8 % 30 (> 26) / 23.3 % 8 / 10.8 % 7 | A5 Thor 4.0 < 5; A6 0.91x < 2, not the largest blob; A16 Thor run; A17 Thor 96 > 48, 480 34 > 24 |
| 3x | 84×20 | 30.0 % 33 (> 20) / 21.1 % 8 / 12.3 % 10 | A5 3.0 at all three; A6 0.89x; A16 Thor run; A17 Thor 122, 480 60 |
| 2x | 58×14 | 32.2 % 36 (> 14) / 22.8 % 8 / 12.3 % 10 | A5 2.0; A6 0.37x; A16 Thor run; A17 Thor 148, 480 86; A21 strip ruler ends (empty 142 vs 138, one 371 vs 377: the ends under the now marker; inferred a measure artefact) |

A3 read "missing" for the variants' non-target ideal stills (not rendered); A10 ran on the default
view; A12 and A21's take part read today's take. None of these is a variant result.

## Not settled (raise with the direction)

1. A17 fails on the clock line at 3x (above).
2. A6 passes the dials by 4 %. The portrait is the largest single blob on `ideal-thor`
   (opinion: the eye may land on the portrait before `19:45`).
3. The Thor keeps three equal black bands of 25 rows (departure 5).
