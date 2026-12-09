# Handoff: the look rebuild (UI-DIRECTION.md)

Agent: rebuild (child). Started 2026-12-09 from `f6fc5fb` on `lab/second-screen`.

## State: done

- [x] 1. g1 HUD offsets measured (native px, below)
- [x] 2. `tools/make-font.py`: the bitmap face, one sheet per ink, the clock sheets
- [x] 3. `tools/make-placeholders.py`: §7 art at native sizes; `tools/make-art.sh` runs both
- [x] 4. `view/logic.js`: `plan(w, h, hud)` (S, forms, ladder, pages rung), glyph runs, §8 motion
- [x] 5. `view/main.slint`: one native canvas at S; flat rect and sprite lists
- [x] 6. Feed (§12), `docs/FEED.md`, `mock/session.json`, `mock/stress.json`
- [x] 7. `tests/test-plan.js`: 266 sizes, switches at −1/0/+1 px, drawing checks
- [x] 8. `tests/check-look.py` A1–A15 (+ `tests/look_motion.py`, `tests/look-info.js`)
- [x] 9. 40 stills, take, reduced clip, 7 filmstrips; `docs/mockup/` refreshed
- [x] 10. `BRIEF.md` pointer, `DIRECTION.md` measured cells, README, SCOPE-QUESTIONS column

Re-run everything: see README "Run". All 15 checks pass on the final combined result.

## g1 measurements (native px, game frame; capture px / 4.5)

| Feature | Native | Used |
|---|---|---|
| Left dial | x 4–42, y 189–227 (39×39) | dial at the HUD band origin, 4 px from the side |
| HP text cell | x 46, y 201 (outline), ink 202–207 | band + (42, 12) |
| HP bar | frame x 47–95, y 210–213; fill 48–94 (47×2) | band + (43, 21) |
| BP bar | y 216–219 | band + (43, 27) |
| BP text cell | y 221 | band + (42, 32) |
| Right rows | money 201, Fusion 211, Day 221 (pitch 10) | right cluster + 12 / 22 / 32 |
| Money digits | ink right edge 270; portrait from about 277 to 315 | digits right-aligned to column + 80 |
| `Day: 1 Mon` | 215–273: about 5.9 px a glyph | narrow advance 6, right edge column + 82 |
| Ink colours | BP outline `#202020`; Day bands `#d8f8f8 #f8f878 #f8e030`, outline `#202030`; money `#f8e800 #f8b000 #f88800` | `font-*.png` |

## Departures from UI-DIRECTION.md, with the reason

| # | Spec | Built | Reason |
|---|---|---|---|
| 1 | Clock: the same face, pixel-tripled (120×24 native, 480×96 px) | the face's digits with 2 px stems; ink tripled (doubled at 2×), a 1 native px outline, neighbours sharing one outline column; 84×20 native (336×80 px) on the Thor; the `1` sits right of centre | A6: the regular face at 3× breaks into five faint blobs under the 12 px blur and the gold dials win. A 1 px outline also keeps one stroke weight on the panel |
| 2 | Clock 2× at 480×1080 and 1320×260 (§5 table) | 3× at 480×1080 (tiredness on its own row), 1320×260 and 412×915 | §5 step 3 and §5.4: 3× while the gaps stay ≥ 8 and the tiredness stays inline where it can. The table was a forecast |
| 3 | ITEMS 134×89 | 134×85 (71 with no perishable food) | A4: a 14 px caption row plus 6 px padding left 8 empty body rows |
| 4 | Right cluster as g1 | text column 80 px (10 cells) against g1's ~58 | the 10-cell Fusion field and `Day: 99 Skyday` (§11). The money glyph and the Fusion name sit 25 and 21 px left of g1; A7 checks them by row only |
| 5 | HUD row pitch 11 | 10 | measured on g1 (201 / 211 / 221) |
| 6 | Numbers in fixed fields (`HP· 98/150` in §5.1) | `HP·98/150` | the §9 text budget writes it unpadded; A11 counts `HP·` `98/150` as two words otherwise. The game's padding is unseen |
| 7 | Tiredness gauge: black frame; notch = a gap in the frame | the empty part in `well` `#404040`; the notch a 1 px black cut through fill and well | on black ground a black frame, a black empty part and a frame gap are all invisible. BP's empty part stays black as specified |
| 8 | `ink.gold` `#f8f878 → #f8e030` | three bands `#d8f8f8 #f8f878 #f8e030` | sampled on g1's `Day:` |
| 9 | `win.fill` and `win.title` gradients | 15 and 3 bands (15-bit steps) | A2: ≤ 64 colours |
| 10 | Dials | tones matched to g1's tone counts (darker than the first draw) | A6, and closer to g1 |
| 11 | Portrait ground | `#30e030` and a declared `#189018` | calms the portrait's pull on the eye (A6) |
| 12 | Stale: 5 s with no line | 5 s after the feed disconnects | the feed sends a line only on change, so a quiet standby sends none |
| 13 | A12: 2 cells of flash | 2 ± 1 cells | the capture's 30 fps grid against the 60 Hz frames (motion-mockup §4); measured 2–3 across takes |
| 14 | Pages rung last | below every target size, gaps may go to 2 before the pages rung cuts; 6 of 266 tested sizes (e.g. 412×174) are below the floor and marked `cut` | nothing else fits there at S = 1 |
| 15 | Two non-food icons | `item-herb`, `item-key` (invented; names never shown) | §7 asks for two |
| 16 | Atlas strips: pale, green, blue, gold, quiet, white | no white strip | nothing uses it |

## Not settled

- **A15 is the builder's own pass.** The direction's round-2 review is still owed before Simon.
- A6 passes by 14 % (clock blob 14.5k px against the portrait's 12.7k); real portrait art may
  change it.
- `hud = false` works in `plan()` and the tests, but no still shows it (scope question 2).
- Nothing was checked on the Thor.
- Cell counts move by one between takes (capture phase); see `DIRECTION.md`.
