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

# Round 5 (the direction's spec, built by polish4)

Spec: `docs/UI-CRITIQUE.md`, "Round 5 (spec)" (`cf48aeb`). One override from the parent: **no red
hand**. The held skill is marked by the brighter ink only (on a touch panel the menu cursor looks
tappable, and the HUD already names the held skill). A15 and A20 stay pending the direction.

## What changed (native px, the frame at the three target sizes)

| Item | Where | Result |
|---|---|---|
| Split first | `view/layout.js` (new) | The layout left `view/logic.js` in its own commit, no change in behaviour (1378 plans, drawings and ticks equal; two renders byte-equal). logic.js loads it with `require` (node) or `host.readJson` and an indirect eval (the companion's QuickJS loads one file) |
| 1 Stacked `Tired` | `dayBlock`, `dayParts` | `Tired` over its 49×4 gauge, 11 empty columns after the clock, the unit's bottom row on the clock's: Thor `Tired` x 106 y 58, gauge y 67; 480 x 103; strip x 233. The 480 column's own tiredness row is gone (the day tier is 42 rows at every size) |
| 2 Night | `drawDay`, `drawLive`, `T.night` | `#181838` in the well, Thor x 13–82 and 228–296 (480: 10–43, 117–149; strip: 140–197, 319–375); ticks inside `#404040`. `Night?` ends on the ruler's end (298, 151, 377); the 480 column's `18` gives way (also at 412×915 and 180×320, not target sizes) |
| 3 Fusion names | `SKILLS`, `paragraph`, `drawFusion`, `drawQuiet` | Thor: the tier at y 221 (4 rows kept, 38), `Fusion:` and the held name pale, the others quiet. 480 and strip: `Fusion > n` as the last finds entry (480 the ninth row, strip column 2 row 3); its tap target 16 native rows at S 3, 24 at S 2 (48 screen px); the page: 480 from y 144 to the margin, 27 names in 9 rows; strip the quiet tier's box, 5 rows. It closes on a tap, after 10 s, or at once when a well or the quiet tier changes |
| 4 Standby | `tick`, `drawDay` | After 1 s of standby the clock is `clock-quiet-3` and `Standby` shows (Thor x 166, strip x 293, on the clock's last text row); nothing else changes (A22: 0 px). Exit on the first field line |
| 5 Change ring | `events`, `motion`, `drawLive`, `o.units` | 1 px `#f8f8f8` one pixel outside the unit for 2 frames: a finds row (icon to count), a found scroll's pair, the Lumina pair, a learned name (Thor) or the `Fusion >` row. Moved rows, the held skill, the first line and the first line after a feed gap do not ring; no ring with `MOTION = false` |
| Frame | `spread` with a third flexible gap (row form) | Thor: gaps 9, 9, 9, margin 11; 480: kMax 1, margin 11; strip margin 11. All equal the spec's frame table (test-plan `FRAME`) |
| Feed, mock | `FEED.md`, `mock/*`, `fake-feed.py --scene` | `fusion.learned` is ids, drawn in id order. Session: a count on its own (13 s), a skill in the middle (20 s), an equipped change (23 s), a held change (30.5 s), a standby under 1 s (35.5 s). Stress: `skills12` (12 names with B.O., 3-Way, D-kick, Rip-off held, 05:45), `sbnoclock`; `one` Shrink held, `full` all 27 (Antidote held), `nobag` Shrink unheld at 06:00, `tired70` at 18:00 |
| Scope question 10 | `SCOPE-QUESTIONS.md` | answered: names (Simon, 2026-12-09) |

## Checks added or changed

A2 also on `standby-thor`. A9 counts the names where they stand in a tier and declares the
exemption off it (the `Fusion >` count must show). A10 runs `tests/test-r5.js` too (the 27-name
room and 3000 seeded subsets, the stacked rule, `Standby`'s slot, `Night?` and the labels, the tap
target, the page, and tick tests for standby, rings and the page). A11 ≤ 35, `full-thor` reported.
A12 adds the standby hold and exit; a ring's 2-cell burst is not an at-rest change. A17 reads runs
between two ink runs only; the Fusion tier is a band. A18 adds the Fusion tier's left edge and
the stacked unit on clock end + 12. A19 needs `Night?` for the night span and `Tired` for the
gauge. A21 adds the unit's first column and row, the Fusion tier's first row, and the open page's
first row on the page's top; ring frames are not read as tier edges. New: A22 (standby), A23
(rings on the take), A24 (the night well, pixel for pixel).

## Departures from the spec, with the reason

| # | Spec | Built | Reason |
|---|---|---|---|
| 1 | The red hand marks the held skill | no hand; the held name in `ink.pale` only | The parent's override. So no hand sprite (A13 unchanged), nothing to blank in A18, no hand mark in A19; the 480 page's text column is x 8–151, not 18–151, and 27 names take 9 rows, not 10 |
| 2 | (round 3 decision 3: the floor may not rise) | 200 high: 255 → 591; 260 high: 204 → 255; 160 high without the HUD: 244 → 342 | The `Fusion >` row needs 14 rows; the parent ruled to accept the rise (option A). FLOOR table and README updated; the no-HUD remedy still holds 200 high at 138 |
| 3 | Thor: the names tier on the row form | where the tier does not fit (below the target sizes), the row form puts the names behind the `Fusion >` row | No capability leaves at any size; without it 240 high would also rise (255 → 300) |
| 4 | The margin no longer than `share` + 1 | test-plan allows `share` + (flexible gaps − 1) off the target sizes | With three flexible gaps the remainder (to the bottom, by the parent's rule) can be 3 rows. At the three target sizes the margin is within `share` + 1 and A16 keeps that limit |
| 5 | Stress: "Antidote on the first or last place of a line" at every size | 480 and strip: `full` (Antidote ends line 2 of the 480 page and line 1 of the strip page). Thor: unreachable | In id order Antidote is the 4th name: with every name before it, line 1 ends at x 230 of 288, and every name fits in the 58 left, so it can never start or end a Thor line |
| 6 | Stress: "standby under 1 s", "page closes on an item event", rings at 480 and strip | no still; `tests/test-r5.js` tick tests; the take's `standby-short` filmstrip and A12 for the short standby | A still freezes one state, so it cannot show a moment under 1 s or a change; the take is 1240×1080 only |
| 7 | Times 05:45, 06:00, 18:00 as cases | folded into `skills12`, `nobag`, `tired70` | Each still shows several cases (as before); no extra states |
| 8 | A21: "the `Fusion >` row's place" | not measured on pixels | Its row follows the number of finds by design; test-plan checks its count on the finds column's end and the tap target |
| 9 | `SCOPE-QUESTIONS` date 2026-12-10 (spec) | 2026-12-09 | The parent's brief gives Simon's answer that date |
| 10 | — | `capture.py`: a case with feed arguments and no settle time read its settle as `[]` | A bug that the `standbylive` cases hit; fixed |

## Round 5: checks on the final committed tree

Run once on `4b6daa5` (renders from the same `view/` and `mock/`). test-plan and test-r5: exit 0,
264 sizes, 85 switches at ±1 px, 13 states, the floor as in the README, "round 5: all pass".
check-look: exit 0; `out/look/report.md` on aka.

| Check | Result | Measured |
|---|---|---|
| A1 | pass | 53 stills, 0 off-grid px |
| A2 | pass | `ideal-thor` 56 colours, `standby-thor` 56, 0 undeclared |
| A3 | pass | blue: Thor 11.8 %, 480 15.9 %, strip 11.5 % |
| A4 | pass | 31 windows, longest empty run ≤ 6 |
| A5 | pass | 3.0x at every size |
| A6 | pass | clock 13216 px: 10.07x the largest blob below the HUD; 1.04x the portrait blob (the closest margin in the table; nothing new became that blob) |
| A7 | pass | advances 6 and 8; HUD offsets within 1 px of g1 |
| A8 | pass | HP 125/150: yellow 39, red 8 |
| A9 | pass | 117 views; the names drawn in 52, one tap away (declared exemption) in 45 |
| A10 | pass | test-plan and test-r5 as above; `18` gives way at 480×1080 (and 412×915, 180×320) |
| A11 | pass | `ideal-thor` 35 words (≤ 35); `full-thor` 65 |
| A12 | pass | new day at 27.27 s: ticks 2 cells; marker 0 → 84 px over 13 cells; well flashes 2, 2, 2; 57 clock steps; 32 cuts, none longer than a cell; standby 25.0 s: pale 29 cells then quiet, pale again 0 cells after the field line; 35.5 s (0.5 s): no change; 44.0 s: pale 30 cells |
| A13 | pass | 40 sheets and sprites (no hand: departure 1) |
| A14 | pass | art equals script output |
| A15 | pending direction review | |
| A16 | pass | Thor 16.3 % empty, run 10, 10 under (≤ 11); 480 24.7 %, 11, 11 (≤ 11); strip 12.3 %, 10, 10 (≤ 12) |
| A17 | pass (new reading) | clock line 11 on every size; worst: Thor 18 (bottom tier), 480 20 (quiet tier), strip 38 (quiet tier) |
| A18 | pass | 39 stills; the Fusion tier on x 11; the stacked unit on clock end + 12; Day row 263 / 109 / 613 |
| A19 | pass | 1116 marks, 0 unexplained; night span named by `Night?`, the gauge by `Tired` |
| A20 | pending direction review | |
| A21 | pass | 43 stills (with the 4 page stills: first row on the page's top, 144 and 55) and the take: 1380 of 1470 frames, every position equal to `full-thor` |
| A22 | pass | `standby-*`: 0 px differ outside the clock and the word; the clock all `ink.quiet`; `Standby` at x 166 (Thor), 293 (strip), none at 480; `sbnoclock-*` the same with `--:--` |
| A23 | pass | 16 arrivals, each ringed 2 or 3 cells; 4 moved units, 0 cells lit |
| A24 | pass | 39 stills: 0 well px off the spec; `Night?` ends on 298, 151, 377 |

## Not settled (round 5)

1. The held name in `ink.pale` against `ink.quiet` is a small step (the pale ink's top band is
   the only brighter row); with no hand it is the only mark. The direction should look at
   `ideal-thor` and `page27-beside` (opinion: it may be too quiet).
2. The `Fusion >` row's only hint of a tap is `>` (the spec names this cost).
3. Nothing was seen on the Thor (still open).

# Round 5 review fixes (UI-CRITIQUE.md "Round 5 (direction review)", fixes 1-3)

| Fix | Where | Result |
|---|---|---|
| 1 The strip page | `capture.py stills`: a still with a tap gets its own session (the size is in the group key) | `page27-strip` and `page12-strip` now show the page: `Fusion:` at x 138, y 55; `Antidote` (pale) ends line 1 of `page27-strip`. A21 adds, on the pixels: each `page*` still differs from its closed twin inside the page box, and the box's first ink row and column are the page's top and left with `Fusion:` in `ink.pale` (`#f0f0f8` px) on them; and departure 8 (rejected): in every still with the `Fusion >` row, the word's first column and row and the count's and `>`'s last column stand where the drawing list puts them |
| 2 The chevron | `drawQuiet`; the row's runs and a `chevron` mark in their own block `fusionrow` | `Fusion`, the count, then `>` in `ink.pale`, right-aligned on the finds column's end: 480 `>` x 146–151, count ends x 139; strip `>` x 372–377, count ends x 365. The tap target is unchanged. The one exemption from the counts' column: test-plan checks the row's count 6 empty columns before `>` instead. A19: the chevron needs `Fusion` on its row |
| 3 Standby row | `DIRECTION.md` (both standby rows); `strips.py` | "frozen for 1 s, then the clock quiet and `Standby` in one cut"; `strip-standby` now 43.8–45.4 s (48 cells), past the hold |
| 4 | — | no change (the direction's ruling) |

Re-rendered: the 36 stills not at 1240×1080 (the Thor stills, the take and the reduced clip do
not draw the row; the Thor take was re-cut for the filmstrips, and only `strip-standby` changed).
19 files in `docs/mockup/` changed.

## Round 5 review fixes: checks on the final committed tree

Run once on `98989ac`. test-plan and test-r5: exit 0 (264 sizes, 85 switches, "round 5: all
pass"). check-look: exit 0. Every check passes; A15 and A20 show "pending direction review".
Changed readings: A21 on 40 stills and the take. The page stills differ from their closed twins
in the page box by 13076 (`page12-beside`), 3788 (`page12-strip`), 15209 (`page27-beside`) and
7245 px (`page27-strip`); each page's first ink row and column are its top-left corner (8,144
and 138,55) with `Fusion:` pale there. The `Fusion >` row on the pixels: 480 `Fusion` 19–55,
count ends 139, `>` 146–151; strip `Fusion` 285–321, count ends 365, `>` 372–377. A19: 1161
marks (the chevron, named by `Fusion`), 0 unexplained. A17: worst 480 row 21 (≤ 24). The other
readings are as on `4b6daa5`.
