# Handoff: fix round 2 (the direction's round-2 review)

Agent: fix2 (child). Started 2026-12-09 from `c45fbab` on `lab/second-screen`.
Spec: `docs/UI-CRITIQUE.md`, section "Round 2 (direction review)". Where it disagrees with
`docs/UI-DIRECTION.md`, the critique wins. `UI-DIRECTION.md` itself is not edited: it is the
direction's document.

## State: done; A15 and A20 wait for the direction

- [x] 1. Font: capitals at the game's widths (8 px face); a narrow sheet (6 px advance); bold `1` centred; clock sheets m 2–6
- [x] 2. Art: scroll glyph-icons 8×8; the 16×16 scroll art goes
- [x] 3. Layout: hero first (m 6–2), last tier 11 from the bottom edge, one content column, window `63 + 14k`
- [x] 4. Drawing: `Lumina:` row and named scrolls, no spoil bars, caption rows, BP empty in `well`, untitled window on the pages rung
- [x] 5. Feed: game time in 15-minute steps (the session's beats unchanged)
- [x] 6. Capture: no pointer (Xvfb `-nocursor`, and x11grab `-draw_mouse 0`: ffmpeg draws the cursor itself otherwise)
- [x] 7. Checks: A5, A6, A11 tightened; A16–A19 new; A15, A20 report "pending direction review"
- [x] 8. 40 stills, take, reduced clip, 7 filmstrips; `docs/mockup/`; `DIRECTION.md` measured cells
- [x] 9. test-plan and check-look on the final committed tree (`1182a64`): test-plan passes (342 sizes);
  check-look: A1–A14 and A16–A19 pass, A15 and A20 pending direction review (`out/look/report.md` on aka)

Re-run everything: see README "Run".

## What changed, by review item

| Review item | Where | Result on the Thor ideal (native px) |
|---|---|---|
| 1 P0 slack to content | `logic.js` `rowForm`, `stackForm`, `stripForm`, `plan` | HUD y 2–41, gap 33, clock y 75–112, ruler 117, labels 127, gap 33, bottom tier 168–258, 11 rows under it: the review's table exactly |
| 2 P0 hero 6× | `dayBlock`, `K.MULT`; `make-font.py` clock sheets m 2–6 | clock 162×38 from x 11; `Tired` and the gauge end at x 298; gap 44 |
| 3 P1 scrolls named | `drawQuiet`; `make-placeholders.py` `scroll()` | `Lumina:` … `[i] Earth`, then `[i] Water`, `[i] Fire` in `ink.quiet` |
| 4 P1 spoil bars | `drawWindow`, `model().perish` | no bars; caption rows `Ol' Bread 4h00`, `Milk 9h00`; window 134×91 |
| 5 P1 type | `make-font.py` `CAPS`, `font-*-n.png` | capitals 5–7 px wide in the 8 px face; `Tired`, `Lumina:`, scroll names, find words on the 6 px advance |
| 6 P1 one column | `place`, `dayParts`, bold `1` | every tier on x 11 and x 298; the quiet tier on x 161 |
| 7 P2 strip | `K.PITCH` gains 10; `stripForm` | ruler 240 (x 138–377); gaps 8, 8, 9; quiet tier inside the ruler, 11 rows from the bottom |
| 8 P2 BP empty | `drawLive` | BP's empty part `#404040` |
| 9 P2 pointer | `tests/capture.py` | none in the take (checked on a frame at 3 s) |
| 10 P2 pages title | `drawWindow`, `place` | the window drops its title bar on the pages rung; the tab names it |
| §14 item 8, the clock's 15-minute jumps | `mock/fake-feed.py` | the clock and food times move in whole 15-minute steps; the marker steps 3 px |

## Measured on the game captures (zao, `/tmp/musashi-evidence/`, native px; widths only)

Capital ink widths, 8 px advance face:

| Source | Glyph widths |
|---|---|
| `menu-config` `CONFIG` | C 5, O 6, N 6, F 6, I 5, G 6 |
| `menu-config` `VE`, `BGM`, `SE`, `Sound` | V 7, E 6, B 5, G 6, M 7, S 6, E 6, S 6 |
| `g1` `HP·`, `BP·`, `Fusion` | H 7, P 6, B 5, P 6, F 6 |
| `g1` placement | a 7-wide capital starts in the cell's first ink column; a 5- or 6-wide one starts one column later (H at 47, P at 56; B at 48) |

The other capitals are ours, drawn to the same family of widths (5 to 7), with serifs as the
measured ones have. Only widths were taken; every bitmap is drawn in `tools/make-font.py`.

## Departures from the review, with the reason

| # | Review | Built | Reason |
|---|---|---|---|
| 1 | Window with no perishable food: 69 | 67 | A4: 6 rows of padding under the wells, as above them. 69 leaves 8 empty body rows |
| 2 | 480×1080: `m = 4` (110×26) | `m = 5` (136×32), tiredness on its own row | The review's own rule: the largest m for which the fullest content (with 1 caption row) still fits with every gap ≥ 8. m = 5 fits (margin 3 at the fullest). A17 also needs it: at m = 4 the clock line leaves 34 empty columns (limit 24) |
| 3 | Tiredness gauge 49 wide everywhere | 49 inline; on its own row (480 column) it runs to the ruler's end (111, fill 109); the notch stays at 70 % | A17: a 49 gauge on its own row leaves 62 empty columns (limit 24). The gauge is ours (rebuild departure 7), not the game's |
| 4 | Bold `1`: `.####.` foot | `######` foot (the review's words: "a full-width foot") | With `.####.` the `1` keeps an empty lead column. Then either the clock's first ink is 6 px right of x 11 from 10:00 to 19:59 (A18), or the whole clock shifts 6 px at 10:00 and 20:00 (a jitter at the hour) and the clock-to-`Tired` gap grows to 50 (A17, limit 48) |
| 5 | `Lumina:`, then the icon and name | `Lumina:` at the left; the icon and name right-aligned to the column's edge, like a count | A17 at 480: a short name (`Fire`) left 26 empty columns (limit 24). It also gives the row the finds' label-left, value-right form. The order is kept |
| 6 | Pairs "as many as fit … 2 on the Thor and the 480 column, 4 on the strip" | 2 scroll columns per finds column: 2, 2 and 4 | The Thor tier (138) holds 3 pairs of 42 by "as many as fit"; the review's counts and an aligned grid win |
| 7 | "The clock takes the largest m … every tier gap ≥ 8" | m from the size alone, against the fullest content with 1 caption row; caption rows then grow to 3 as the room allows | The clock never changes size with the state (a find or a food must not resize the hero). It reproduces every m and k the review expects, including `full-beside` at k = 1 |
| 8 | Strip finds columns 112 + 6 + 112 = 230 | 117 + 6 + 117 = 240 | A18: the second column's counts end on the ruler's end (x 377) |
| 9 | Stress §11: `23:59` | `23:45` | The feed now sends whole 15-minute steps; food times in `stress.json` are multiples of 15 |

### How the new checks read the review

| Check | Reading | Why |
|---|---|---|
| A6 | Every blob centred inside the clock's box is the clock's. Pass: the largest blob is a clock blob, and the largest single clock blob is ≥ 2× the largest blob outside the clock | At 6× the digits are wider than the 12 px blur, so the clock stays 5 blobs (4 digits and the colon). The single "9" alone is 2.39× the left dial |
| A16 (3) | ≤ 12 empty rows under the last content row | "within 12 of the bottom edge" |
| A17 | A "text row" is a line of blocks side by side: the clock line, the tiredness row (own row), the ruler with its hour labels (one band: the labels belong to the scale), and the bottom tier (window, exempt gap, quiet tier) | Per glyph row, every finds row (word left, count right at x 298, as the review asks) leaves 80+ empty columns by design, and the hour labels sit 72 apart. The review's own evidence ("the bottom tier ends at x 272") measures the tier as one band |
| A17, A18 | Run on `ideal` and `full` at the three target sizes | as A16 |
| A18 | 480: the column is x 8–151 (the clusters sit on it, as §5.2); the window takes the column's width there (144, wells centred). Strip: the day column (clock, ruler, quiet tier) on x 138 and x 377; the window and the clusters are their own columns | "every tier's outer box", per form |
| A19 | A mark is explained by a text run in the same block whose box meets the 14 px band round the mark's centre. Marks: icons, glyph-icons, the money glyph, the tiredness gauge, the ruler (named by its hour labels), the HUD bars and dials, the now marker. The exempt list is the review's closed list | "share its row (the same 14 px band)" |

## Not settled (raise with the direction)

1. **The tiers move when the content changes** (P1, my opinion). The last tier is pinned 11 from
   the bottom and the window is sized to its caption rows, so when a perishable food comes or goes
   (k changes) or the quiet tier outgrows the window, the day tier moves by half the change (7 px)
   and the lower tier by all of it, as a cut, in the same frame as the well flash. The take shows
   three such moves. Options: accept it (it answers a game event), or reserve the caption rows'
   height. The second costs empty blue when fewer foods are held.
2. Empty states are sparse: `empty-beside` has 66-row gaps (A16 covers `ideal` and `full` only).
3. The strip's `Lumina:` row is 240 wide, so the value sits far from its label.
4. The floor rose: 412×192, 480×192, 590×140 and 203×260 are now below it (were 412×174 and the
   like). The fullest quiet tier is 8 rows. No target size is near it.
5. A3 at 480×1080 is 18.7 % (budget 20 %): the window takes the column's width there.
6. Nothing was checked on the Thor.
