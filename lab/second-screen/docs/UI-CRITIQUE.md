# Critique: the first Musashi second-screen mock-up

Reviewer: direction. Date: 2026-12-09. Mode: product (the game is the design system).

What I looked at:

- Every render in `docs/mockup/`: `ideal-thor`, `ideal-beside`, `ideal-strip`, `ideal-phone`,
  `many-thor`, `many-beside`, `many-strip`, `empty-thor` and `standby-thor`. I read each one.
- `take-1240x1080.mp4`, as a 4×4 contact sheet with one frame every 3 s.
- 2× and 3× point-sampled crops of our HUD, FUSION, TIME and BAG.
- The same crops of the game: `g1-first-control.png` (HUD left and right), `menu-config.png`
  (the CONFIG box), `loaded-forest-stream.png` (HP 125/150), `play-after-walk.png`
  (HP 140/150), plus `t1-title.png`, `t2-title-menu.png` and `proof-sheet.jpg`.
- Pixel samples and colour counts, taken with ImageMagick on zao (light work only, no build).
- The committed `view/main.slint` and `view/logic.js` (HEAD `7edc1d2`). The lab has
  uncommitted edits to both. The renders are older than those edits.

Nothing was seen on the Thor.

## Verdict: rebuild the composition. Do not polish this one.

Simon is right. The screen reads as a web dashboard wearing a pixel font. It does not read as
a second screen that Squaresoft drew. Three causes carry most of the damage:

1. **Four equal boxes of saturated menu blue fill 68 % of the panel.** Most of the blue is empty.
   The blue is the game's own. The game uses it for one small box, sized to its content.
2. **Five pixel scales and a vector stroke on one screen.** Nothing sits on one pixel grid. That
   is the strongest "amateur" tell in pixel work.
3. **No hierarchy.** The eye lands on the white box rims and the gold dials. Neither carries
   information that we know of.

The HUD band and the tokens table are the parts worth keeping. Fix the facts in findings 7 and
13 before anything is redrawn.

## Findings, ranked by impact

P0 means it makes the screen read as amateur by itself. P1 means a clear defect that a viewer
notices. P2 means a craft or copy defect.

| # | Rank | Element | Screenshot | What is wrong, with evidence | Change |
|---|---|---|---|---|---|
| 1 | P0 | The 2×2 panel grid | `ideal-thor`, `empty-thor` | Saturated blue (`b > 0.25, r < 0.1, g < 0.12`) covers **68.1 %** of `ideal-thor`, 68.9 % of `empty-thor`, 61.1 % of `ideal-beside` and 65.4 % of `ideal-strip`. In the game, the CONFIG box is about 138×92 of 320×240 native px, which is **about 17 %** of the screen. It sits over a dark scene, and its five rows fill it. We copied the box's colour and dropped its proportion. Four big boxes of that blue are what reads as corporate. | Draw blue only as the game's window. Use one window, sized to its content, on black. Budget: blue ≤ 20 % of the panel (UI-DIRECTION §9). |
| 2 | P0 | Empty box bodies | `ideal-thor` | Read off the render: TIME content ends near y 400 in a body that runs from y 258 to 625. FUSION ends near y 355. BAG ends near y 790 in a body from 696 to 1063. FOUND ends near y 840. About **60–75 % of each body is empty fill**. The whole panel holds 9 content lines in about 1.0 MP of blue. Empty black reads as ground. Empty blue reads as unfinished. | Size every window to its content (the game's rule, `menu-config.png`). Give the vertical slack to the gaps between blocks, never to a box. |
| 3 | P0 | Equal-box grid, no hierarchy | `ideal-thor`, `ideal-strip` | TIME changes every 2.5 real seconds (one game hour is 30 s). FUSION, BAG and FOUND change a few times an hour. All four get the same area, the same title bar and the same rim. A squint test lands on the four white rims (the highest-contrast edges on the screen), then on the two 160 px gold dials. The left dial's meaning is **not known**, so the largest gold object on the panel encodes nothing that we can name. No element is dominant: the largest text is "HP· 98/150" at 32 px, and the panel text is 24 px. | Choose one hero and give it the size: the clock and the day ruler (UI-DIRECTION §2). Draw the HUD at the game's own size, not as a header that competes with it. |
| 4 | P0 | Pixel grid and scale | all renders; `view/main.slint` | Five scales on one screen: HUD text is Press Start 2P 8 px at 32 px (×4). Panel text is at 24 px (×3). "Day:" is at 24 px (×3) beside ×4 digits on the same line. The 16 px icons draw at `1.5 * pf` = 36 px (**×2.25**). The 48 px dial and portrait draw at 160 px (**×3.33**), so their pixels have uneven widths (visible in the 2× crop). The bars are `0.4 * F` = 12.8 px tall. The render holds **782 distinct colours**. A pixel screen on one grid with this palette needs fewer than 64. | Lay out one native canvas (310×270 on the Thor) and draw it at one integer scale S. Every edge sits on the S grid. Acceptance check A1 tests this. |
| 5 | P0 | Type | `ideal-thor` crops of FUSION and BAG | `GText` strokes Press Start 2P with `stroke-width: size / 8 * 1.5` (4.5 px at 24 px), `outside`. The stroke fills the counters and the gaps between letters, so every word sits on a dark slab ("Scan", "Bread", "Scrolls"). That reads like a highlight box. The game's outline is 1 native px around each glyph (`g1`: rows 906–909 dark `#181838`, then the fill). Press Start 2P is also the wrong face: full-width glyphs with 2 px stems. The game's HUD face has an 8 px advance with narrow glyphs centred in the cell, which is why "F u s i o n" looks spaced. | Use a bitmap face drawn by hand to the HUD's metrics (8 px cell, 6 px cap, a 1 px outline as its own layer, a 3-band gradient of 2 px each). Draw it as glyph runs from an atlas, as the Dread build does. No TTF text on screen. |
| 6 | P1 | Invented section titles | `ideal-thor` | TIME, FUSION, BAG and FOUND are our category words. The game uses none of them for these jobs: its pause menu says Items, Sword, Musashi's Level, Rescue List and Play Time. "BAG" sits where the game would say Items. Four title bars also add 4 of the 29 words at rest. | Use one title, the game's own word: `ITEMS`, on the one window. Other blocks need no title: their content names itself. |
| 7 | P1 | HP bar encoding (a factual error) | `ideal-thor` vs `loaded-forest-stream`, `play-after-walk` | **Verified:** in the game, the empty part of the HP bar is red, and it stays red. At 125/150 the last sixth is red (yellow 350 of 422 px = 0.829, against 125/150 = 0.833). At 140/150 a short red end shows. The bar has a 1 native px black frame, a 2 native px fill, and **no grey track**. We draw a grey `#404040` track, and red only as a 750 ms damage trail. So at 30/150 HP our bar is mostly grey and says nothing alarming. The game's bar would be mostly red. | Copy the game: yellow is HP now, red is HP missing, inside a 1 px black frame. BP: the empty colour is not seen yet (BP was full in every capture). Draw it black until a capture shows it. Measure any drop animation from `play.mp4` before you animate it. |
| 8 | P1 | Lists cut while room is left | `many-thor`, `many-beside`, `many-strip` | `many-thor`: FUSION shows 6 skills, then "+5 more", with no room below. But BAG shows "Rice bal…" cut, with half the box empty to its right and below. `many-beside`: "+4 more" and "+3 more" sit over 2–3 empty lines in the same boxes. The five hidden items cannot be reached at any size. That breaks the intrinsic-design invariant. | The plan sizes each block from its real content. A cut is allowed only when the block has no free line, and then the tail must be one tap away. |
| 9 | P1 | FUSION shows a list the game does not show | `ideal-thor`, `many-thor` | The HUD shows the held skill only: "Fusion" when none is held, else its name. The panel lists every "learned" skill with icons. I found no evidence that the game has such a list (*inferred*: the research names no such menu). It also repeats the held skill ("Shrink" in the HUD and in the panel). | Show the held skill once, in the HUD, as the game does. Hold the list back until a capture of the game shows one. |
| 10 | P1 | Tiredness drawn twice | `ideal-thor` | The portrait's eyes and the "Sleep" bar encode the same value. The day strip and the Sleep bar are two bars of the same shape, stacked, with different meanings. The day strip's night span (18:00–06:00) is a **placeholder** shown as fact, while the brief held back a night countdown for that same reason. | One signal for tiredness: a short gauge with a notch at 70 % (the verified slow-down point). The portrait copies only what the game's portrait does. No night shading until the night hours are known. |
| 11 | P1 | Standby look | `standby-thor`, take frames at 25 s and 44 s | A 40 % dim turns the blue into mud and the text to grey. It reads as a broken display, not as a pause. | No dim. In standby the values freeze and the clock stops. That is enough. |
| 12 | P1 | Motion | `take-1240x1080.mp4` | Over 48 s the composition never changes. Only digits change. The 2 px gold rim glint is invisible at the take's scale. Day 1 Mon becomes Day 2 Tue after the sleep with no moment. HP 30/150 at 37 s looks almost the same as HP 98/150 at 19 s. | One orchestrated moment (the new day after sleep). Everything else is a cut or a 2-frame flash in the game's manner (UI-DIRECTION §8). |
| 13 | P1 | Food copy (a factual error) | `many-thor`, `many-strip`, take at 34 s | The game shows spoilage only by renaming: Milk → Sour Milk → Yogurt, Bread → Ol' Bread → Rot Bread. The renders print "Bread … Spoiled" and "Milk … Spoiled" in orange, and the 480 column prints "Fresh"/"Stale". None of those words are the game's. "Spoiled" also gives cheese-like food a state that it does not have. | Show the game's current name ("Ol' Bread"). The time to the next rename is our derived value, so it gets the quiet gold digits only. No stage words, no orange. |
| 14 | P2 | HUD band composition | `ideal-thor`, `ideal-beside` | Thor: a 200 px black gap between the clusters (x 520–720) holds nothing, while the clock sits in a box below. 480 column: the left cluster's text starts at x 135, the right cluster's money at x 250, the Fusion name at x 105 and the portrait at x 360. There is no shared edge, so the column looks ragged. | Thor: keep the game's two clusters at native size. The clock leads directly under them. 480: stack the clusters as the game aligns them (left cluster left, right cluster right) on one 8 px column grid. |
| 15 | P2 | Strip | `ideal-strip`, `many-strip` | The HUD is squeezed into a 270 px column at 16 px text. The four boxes take 80 % of the width and each is about half empty. "Bre…" is cut while two empty lines sit below it. | The strip is one row at S = 2: HUD left cluster, the day, the ITEMS window, the HUD right cluster. Nothing is cut (UI-DIRECTION §5). |
| 16 | P2 | Placeholder art below the bar | all renders | The portrait is a flat generic face on a flat green disc. The skill icons are white marks in boxes (a keyhole, an ×). The scroll icons are 3-colour rectangles. The figure is a stick figure. The money glyph is a "$" and not the game's orange glyph. The icons have no shared light direction and no outline rule. The red hand marks the active skill, but in the game the hand is the player's menu cursor, and this screen has no cursor. | Placeholder art must meet the spec in UI-DIRECTION §7 (size, palette, outline, light). Use the hand nowhere until there is a cursor. |
| 17 | P2 | Empty and zero states | `empty-thor` | "None yet", "No food", "×0", "×0" and "Scrolls  none" (with a double space and a lower-case "none"). Four empty boxes each say "nothing", one at a time. | Draw empty as the game would: 12 empty item wells. Leave out a category with a count of 0. No "none" strings. |
| 18 | P2 | Copy details | `ideal-thor`, `many-thor` | "4h00 left" twice (the word "left" repeats on every row). "HP·  98/150" pads with a space. The game's padding is not seen yet, so this is a guess. "Supercali…" is cut by "…", a glyph the game font may not have. "Bincho" and "Figures" are short forms; the game's words are probably "Bincho Field" and "Action Figure" (*unverified*). "Day:" draws at 0.75 F, at another scale from the digits beside it. | See the copy list in UI-DIRECTION §10. Elide with the game's own characters only. |
| 19 | P2 | Process | `docs/BRIEF.md` "Still open in the look" | The first brief saw the empty boxes and called the problem a scope question ("whether to fill them … depends on scope"). It is a composition defect. No content answer would have saved four equal quadrants. The brief also had no acceptance check that a render could fail. | UI-DIRECTION §11 sets measurable checks. A build that fails one does not go to Simon. |

## What is right (keep it)

- **The tokens table in `BRIEF.md`.** The colours are sampled, and each names its source. I
  re-sampled the HUD gradient (`#f0f0f8`, `#b8b8e0`, `#7878b8`, outline `#181838`), the HP and
  BP fills (`#f8d800`, `#00f850`) and the Fusion outline (`#001898`). All match.
- **The HUD's shape.** The left dial with HP/BP, then the money, Fusion, Day and portrait
  cluster on the right. This is the game's silhouette, and the Thor puts it next to the game
  screen's bottom edge, where the game's HUD is.
- **The data rules.** No totals, no undiscovered items, counts only. Keep them.
- **`plan(w, h)` as one pure function with tests.** The structure is right. Its inputs (font
  steps and panel minimums) change in the new direction.

## Not checked

- Anything on the Thor panel itself: the size (1240×1080 is unconfirmed), the brightness, the
  viewing distance.
- The game's pause sub-menu screens (Items, Sword, Musashi's Level). No capture exists. The
  ITEMS window in the new direction is built from the CONFIG box until one does.
- Mobbin references: the Mobbin tools are not available in this runtime. The references are the
  game's own screens and the Dread lab's direction and critique.

## Round 2: the rebuild against UI-DIRECTION.md (A15)

Reviewer: the builder (agent "rebuild"), 2026-12-09. This is the builder's own taste pass, done
before hand-over as A15 asks. **The direction has not reviewed it yet**; its own round-2 pass
should replace or confirm this one before Simon sees the renders.

What I looked at: every still in `out/stills/` (40: the ladder of 9 sizes, the stress set of
§11 at 1240×1080, 480×1080 and 1320×260, standby, error, the new day, HP 125/150), the take,
the reduced clip, the six filmstrips, and the A1–A14 report (`out/look/report.md`).

**Verdict: ready to show Simon as a mock-up**, with the open items below. Every finding of
round 1 that the direction ranked P0 is closed by a measured check.

| Round-1 finding | Now | Evidence |
|---|---|---|
| 1, 2: blue mass 68 %, empty boxes | one ITEMS window sized to its rows; blue 11.2 % on the Thor, 16.3 % at 480×1080; no body row run over 6 native px empty | A3, A4 |
| 3: no hierarchy | the bold `19:48` is the largest blob after a 12 px blur; then the HP/BP bars; the window is the only blue | A6, A5 (3.0×) |
| 4: five scales, 782 colours | one native canvas at one integer S at every size; 0 off-grid px in 40 stills; 56 colours, all declared | A1, A2 |
| 5: TTF with a vector stroke | a bitmap face drawn by script, glyph runs from per-ink sheets, 1 native px outline | A7 (advance 8; the Day line 6, as measured on g1) |
| 7: HP bar grey track | yellow is HP now, red is HP missing, no track | A8 (8 of 47 red at 125/150) |
| 8: cut lists with room left | nothing cut or omitted while a row is free, in 72 state × size views | A9 |
| 6, 9, 13, 16, 17, 18 | `ITEMS` only; no skill list; the game's food names; redrawn art; empty = 12 empty wells; `...` only in fixed fields | A9, A11 (23 words), A13 |
| 11, 12: standby dim, no motion | standby freezes, no dim; one orchestrated new day, 2-frame flashes, no idle loop | A12, `DIRECTION.md` |

Eye flow on `ideal-thor` (squint and blur): the clock first, then the yellow-red HP bar and the
two gold dials at nearly the clock's weight, then the ITEMS window. That matches the table in
§9 except that the dials sit closer to the clock than I would like: the clock's blob is 14.5k
px against the portrait's 12.7k (A6 passes by 14 %).

Open items, ranked:

1. **The dials still pull hard** (P1). They are the game's shape and stay, but the portrait's
   bright face and the left dial's gold sphere compete with the clock. A darker placeholder
   portrait, or the real portrait art once decoded, should widen the A6 margin.
2. **Long black bands between tiers** on the Thor (30 native px each, 120 screen px). This is
   §5 rule 4 (slack goes to the gaps, never to a box), and black is the ground, but the panel
   reads sparse in its lower third. If Simon wants it denser, the cheap move is a larger clock,
   not a bigger box.
3. **The tiredness gauge sits far from the clock** (P2): right-aligned on the clock line, it is
   a long jump for the eye at 1240 wide.
4. **Letter spacing reads airy** (P2) in words like `Bincho`: the face's letters are 5 px in an
   8 px advance. The game's digits are 5 px too, but its capitals are wider (the `H` is 7 px on
   g1). Widening the capitals is a font-script change, cheap to try.
5. **Scroll icons are loud for the quiet tier** (P2): their gold rods form blobs under the blur.
   The real scroll art will settle it.

Not checked: anything on the Thor itself (size, brightness, distance); the game's own
tiredness reading, pause sub-menu and portrait states (§14); the clock and dial colours on a
real panel.

## Round 2 (direction review)

Reviewer: direction (the real A15). Date: 2026-12-09. Commits reviewed: `c9688ec..8059070`.
This section replaces the builder's round-2 verdict above. That verdict ("ready to show Simon")
is withdrawn.

What I looked at, as copies under `~/.cache/r2/` (the read tool can return stale images):

- `ideal-thor`, `ideal-beside`, `ideal-strip`, `ideal-tiny`, and all 24 stress renders
  (`empty`, `error`, `full`, `nobag`, `noclock`, `one`, `standby`, `tired70` at each size).
- `take-1240x1080.mp4` as a 4×4 contact sheet (one frame every 4 s), and one full frame at 1 s.
- `g1-first-control.png` and `menu-config.png` (zao, `/tmp/musashi-evidence/`), for the HUD and
  the menu face.
- `view/logic.js` (`K`, `dayBlock`, `ladder`, `place`) and `tools/make-font.py` (`BOLD`).

Every measurement is in native px: the render point-sampled at its S (Thor S = 4, 480 column
S = 3, strip S = 2). "Empty" means no pixel other than `ground` black in that row or column.
Nothing was seen on the Thor.

### Verdict: not ready for Simon

The rebuild fixed the round-1 faults: one grid, one window, a bitmap face, the correct HP bar.
The checks prove that. But the main target still reads as a sparse draft:

- 40 % of its native rows are empty.
- The bottom 37 rows are empty.
- The hero clock covers 28 % of the width of its own tier, and empty black fills the next 39 %.
- Two kinds of mark (the scroll icons and the spoil bars) need a key that the panel does not give.

A screen with that much unexplained black and those marks is not at Simon's bar.

Part of the cause is my direction, not the build:

- §5 step 4 gave the slack to the gaps *and the far margin* in equal shares, with no upper limit.
- The ladder offered the clock only 3× or 2×.
- I asked for the scroll row and the spoil bar in the form that now fails.

The fixes below change those rules. Where a fix replaces text in `UI-DIRECTION.md`, it names
the section. **This section is the newer instruction. Where it disagrees with `UI-DIRECTION.md`,
follow this section.**

### The parent's six weak points

| # | Weak point | Result | Measurement |
|---|---|---|---|
| 1 | Top-heavy, dead space | **Confirmed** | `ideal-thor`: 107 of 270 rows are empty (39.6 %). The empty runs are y 43–73 (31 rows, 124 px) under the HUD, y 116–147 (32 rows, 128 px) between the hour labels and ITEMS, and y 233–269 (37 rows, 148 px) at the bottom. The top margin is 2 rows. On the clock line, x 95–206 is empty (112 columns, 448 px, 39 % of the 288 px ruler). The clock covers x 14–94. The bottom tier ends at x 272, so x 273–298 is also empty below the ruler's right end. |
| 2 | Only "Earth" is named | **Confirmed** | There are three 16×16 scroll icons and one word. Only the order says which scroll is equipped. Nothing says what the second and third icons are. `full-thor` shows one word and four icons. |
| 3 | Spoil bars have no word | **Confirmed** | The bars are 18×4 at y 188–191, under the bread and milk wells, with 5 and 6 of 16 px filled. The caption `Ol' Bread 4h00` gives the bread's time only. The milk's bar has no word or number anywhere on the panel. |
| 4 | Labels spaced too wide | **Partly confirmed** | The 8 px monospace advance is the game's. `menu-config` writes `Vibr`, `Sound` and `Stereo` just as loosely. In g1's `Fusion` the glyphs are F 6, u 5, s 4, i 1, o 4 and n 5 px wide. In our `Shrink` they are S 5, h 5, r 5, i 2, n 5 and k 4. So the lower case matches the game. Two things are wrong. (a) Our capitals are thinner than the game's: g1's `H` is 7 px and its `P` is 6 px, but ours are 5 and 5. Our words lose the game's weight at the start. (b) The quiet tier on black uses the menu's loose advance. The HUD's own label on black (`Day:`) uses the 6 px advance. |
| 5 | No night span, no sun or moon | **Refuted as a defect. The hold-back stays.** | §9 "Held back" left out night shading, the sun and the moon on purpose: "The night hours are unknown. Shading would state a guess as a fact." That is still true. Research 1a confirms only that the game has day and night. The decomp's memory map has a verified hour byte (`0x80078EB1`) and no lighting table. The way to unblock it is evidence, not art. I added a capture item (below). Cost: until then, the viewer reads day or night from `19:48` and the marker's place on the ruler, not from a colour field. |
| 6 | Strip: the right cluster is far from the left | **Partly confirmed** | It is not scattered by distance. The two clusters keep the game's places at the two ends (§5.3, on purpose). The gaps between the blocks are nearly equal: 18, 14 and 13 native. It reads as separate parts for three other reasons. (a) The day block's right edge is ragged. The ruler ends at x 334, but the second finds column ends at x 371. That leaves a 51 px void between the ruler and ITEMS. (b) All blocks hang from the top: rows 101–129 (29 rows, 22 %) are empty. (c) The 40-row HUD clusters share no edge with the 86-row window. |

### Defects, ranked

P0: the defect alone makes the screen read as unfinished. P1: a viewer notices it. P2: a craft
defect.

**1. P0. The vertical slack goes to black, not to content.** `ideal-thor`, `ideal-beside`.

- Evidence: weak point 1. `ideal-beside` has the same fault: rows 316–359 (44 rows, 132 px) are
  empty at the bottom.
- Cause: `place()` runs `g = (H − TOP − HUD − day − lower) / 3`. The far margin takes a
  third of the slack. Nothing grows.
- Fix. This replaces §5 step 4 and §5.4 rule 1.
  1. Slack goes to the hero first. The clock takes the largest multiple `m` from 6 down to 2
     for which three things are true:
     - `clockW(m) + 24 + TIRED_W ≤ ruler width` when the tiredness is inline (Thor, strip),
       or `clockW(m) ≤ ruler width` when it has its own row (480 column).
     - Every tier gap is still ≥ 8.
     - Every other rung of the ladder (pitch, inline tiredness) holds at that `m`.

     `clockW(m) = 26m + 6` and `clockH(m) = 6m + 2`, as in `logic.js`. The ladder changes from
     `m ∈ {3, 2}` to `m ∈ {6, 5, 4, 3, 2}`.
  2. The last tier is anchored to the far edge. Its bottom sits 11 native from the bottom
     edge. That is the same inset as the content column's x 11.
  3. The rest of the slack is shared equally between the tier gaps only.
  4. Expected Thor ideal (310×270):

     | Block | Native position | Size |
     |---|---|---|
     | HUD | y 2–41 | — |
     | Gap | 33 rows | — |
     | Clock | y 75–112 | 162×38 (648×152 px) |
     | Ruler | y 117–124 | — |
     | Hour labels | y 127–134 | — |
     | Gap | 33 rows | — |
     | Bottom tier | y 168–258 | — |
     | Bottom margin | 11 rows | — |

     Empty rows drop from 107 to about 85 (31 %). The longest empty run (33) is shorter than
     the hero (38).
  5. 480×1080 at S = 3 expects `m = 4` (110×26), with the tiredness on its own row. The gaps
     are about 9.
  6. 1320×260 at S = 2 expects `m = 4` with the tiredness inline (see defect 7).
- Cost: the gaps on the Thor stay near 33 rows. With the hero at 38 rows and both ends
  anchored, the black then frames the tiers and no longer trails off. If Simon still finds it
  sparse, the next lever is `m = 7` (188×44). It fills the ruler width exactly, but the
  tiredness then touches the clock. I do not recommend it.

**2. P0. The hero is too small for its tier, and empty black follows it.** `ideal-thor`.

- Evidence:
  - The clock is 84×20 native (336×80 px), against the spec's 120×24.
  - It is 7 % of the panel height.
  - A6 passes by 14 % only: the clock's blob is 14.5k px, the portrait's 12.7k.
  - x 95–206 on the clock line is empty.
- Fix: defect 1's `m = 6` (162×38 on the Thor), clock ink from x 11. `Tired` and the gauge stay
  right-aligned to x 298 on the clock's last text row. With `Tired` at the 6 px advance
  (defect 5), the clock-to-`Tired` gap is 44 native.

**3. P1. Scroll icons without names; the equipped scroll is not marked.** `ideal-thor`,
`full-thor`, every strip.

- Evidence: weak point 2.
- Fix. This replaces the scroll lines of §6.4.
  - Row 1: the word `Lumina:`, then the equipped scroll's glyph-icon and its name. All are in
    `ink.pale`, at the 6 px advance.
    - "Lumina Status" is the manual's name for the equipped-scroll readout (research row 7).
      So the word is the game's own.
  - Row 2 and on: each other found scroll as glyph-icon + name, in `ink.quiet`, 6 px advance.
    - Each pair is at most 8 + 3 + 30 = 41 native wide.
    - Put as many pairs on a row as fit the tier width, with 6 px between them: 2 on the Thor
      and the 480 column, 4 on the strip.
  - The scroll icons become 8×8 glyph-icons, the same as the find glyphs: a rolled scroll with
    one element-colour band, 1 px `#181838` outline.
  - Every row in the quiet tier then has the same 14 px pitch.
  - With no scroll found, both rows are absent. With only the equipped scroll, row 2 is absent.
- Cost: 3 more words at rest in the ideal state (`Lumina:`, `Water`, `Fire`). The 16×16 scroll
  art goes.

**4. P1. Spoil bars with no word.** `ideal-thor`, `full-*`, `one-*`.

- Evidence: weak point 3.
- Fix. This replaces the spoil bar and caption rules of §6.3.
  - Remove the spoil bar. One food would otherwise have two signals for one meaning. The
    other foods would have a mark without a word.
  - The wells pitch 20 across and 20 down (18 + 2). The bar row goes.
  - The caption becomes one 14 px row per perishable food, soonest first. Each row shows the
    game's name in the menu ink, left, and the time to the rename in `ink.gold`, right-aligned.
  - Number of rows: `k = min(perishable foods, 3, rows that fit at gap 8)`. `k` is never below
    1 while a perishable food is held.
  - Window height: `63 + 14k`, or 69 with no perishable food. On the Thor ideal that is 91
    (`k = 2`). On `full-thor` it is 105 (blue 16.8 %, inside the 20 % budget).
  - A food after the third is later than the three shown. Its time is reachable only on the
    pages rung (later). That is a declared exemption from A9, not a silent cut.
- Cost: there is no longer an at-a-glance progress mark for foods that are not in the caption.
  `full-beside` drops to `k = 1`.

**5. P1. Type: thin capitals, and a loose quiet tier.** All renders.

- Evidence: weak point 4.
- Fix:
  - (a) In the 8 px-advance face, redraw the capitals to the game's widths. Measure each one on
    `g1` (HP row) and `menu-config` (`CONFIG`, `BGM`, `VE`, `SE`). Known values: `H` 7 px,
    `P` 6 px. Lower case and digits stay as they are; they already match.
  - (b) The quiet tier on black uses the 6 px advance with the current 5 px glyphs. The 6 px
    advance is the one A7 measured on `Day:`. This covers `Tired`, `Lumina:`, the scroll
    names and the find words.
  - The window (`ITEMS`, the caption) keeps the 8 px menu advance.
  - Counts stay in fixed 8 px cells, right-aligned.
  - The narrow runs need their own capital set at ≤ 5 px, because 7 px capitals collide at a
    6 px advance.
- Cost: there are two widths of capitals in the atlas. A7 must check both.

**6. P1. The tiers do not share a column.** `ideal-thor`.

- Evidence:
  - Clock ink starts at x 14. The ruler and the window start at x 11.
  - The finds' counts end at x 272. The ruler ends at x 298. The HUD's right text column ends
    at about x 263.
  - The cause of the clock offset is `BOLD['1']` (`'...##.'`): the `1` is drawn right of
    centre.
- Fix:
  - Every tier's left edge is x 11 and every tier's right edge is x 298 (the ruler's frame),
    on the Thor. The HUD dials keep x 4 and x 305 (the game's).
  - The clock's first ink column, its outline included, sits on x 11.
  - Counts are right-aligned to x 298.
  - The quiet tier spans x 161–298.
  - Redraw the bold `1` centred, with a full-width foot:
    `['..##..', '.###..', '..##..', '..##..', '..##..', '.####.']`. This also closes the
    hole in `2 1:30` (`tired70-*`).
- Cost: the clock's tabular advance stays, so `11:11` still has light gaps. That is accepted:
  a clock that steps must not jitter.

**7. P2. Strip: a ragged day block, and the content hangs from the top.** `ideal-strip`,
`full-strip`.

- Evidence: weak point 6.
- Fix:
  - On the strip, the ruler pitch is 10 (240 wide). The two finds columns (112 + 6 + 112 = 230)
    then fit inside the ruler. Nothing in the day block reaches past the ruler's right end.
  - With `2×4 + 122 + 123 + 248 + 134 = 635`, the three gaps become 8. The clusters move
    closer to the centre blocks, and the strip reads as one band.
  - The clock is `m = 4`. The scroll rows follow defect 3 (4 pairs a row).
  - The last content row must be within 12 of the bottom edge. The ladder lowers `m` before
    it lets the quiet tier pass the bottom edge.
- Cost: an 8 px gap is the minimum. A longer word in a later build pushes the strip to the
  next rung (pitch 8).

**8. P2. BP's empty part cannot be seen on black.** `empty-thor`, `empty-beside`,
`empty-strip`.

- Evidence: at BP 0 there is no bar at all, only the text `BP·0/150`.
- Fix: draw BP's empty part in `well` `#404040`. This is the same ground adaptation that
  departure 7 made for the tiredness gauge. It is not a claim about the game's colour; §14
  item 6 still decides that.

**9. P2. The take shows the X server's pointer.** `take-1240x1080.mp4`.

- Evidence: from 0 s, a white 5×5 native "X" sits at x 198–202, y 178–182. It is hidden only
  when the finds rows cover it.
- Fix: hide the pointer in the capture rig (move it off-screen, or start Xvfb with no cursor).
  Then take the video again.

**10. P2. The pages rung shows the title twice.** `ideal-tiny`.

- Evidence: the `ITEMS` tab sits directly over a window titled `ITEMS`.
- Fix: on the pages rung, the window drops its title bar. The tab names it. The window is
  13 rows shorter.

Checked and kept:

- `Day:   1 Mon` with a wide gap: g1 draws `Day:` and `1 Mon` the same way.
- The `Day:` line's narrow advance.
- `HP·98/150` without padding.

### Departures (HANDOFF-rebuild.md)

| # | Departure | Ruling |
|---|---|---|
| 1 | Bold clock face, 84×20 on the Thor | **Rejected in part.** The bold face with 2 px stems and one shared 1 px outline is accepted. It reads as one mass and keeps one stroke weight. The size is rejected: use defects 1 and 2 (`m = 6` on the Thor, ladder 6 to 2), and the centred `1` from defect 6. |
| 2 | 3× at 480×1080, 1320×260, 412×915 | Accepted as a principle (the largest multiple that fits). Superseded by the new ladder in defect 1. |
| 3 | ITEMS 134×85 (71 bare) | Accepted for that build. Superseded by defect 4 (`63 + 14k`, 69 bare). |
| 4 | Right text column 80 px | Accepted. `Day: 99 Skyday` must fit, and g1 has the same gap in the `Day:` line. |
| 5 | HUD row pitch 10 | Accepted (measured on g1). |
| 6 | `HP·98/150` unpadded | Accepted. g1 shows no padded value. |
| 7 | Tiredness empty part in `well`; notch a black cut | Accepted. It is extended to BP (defect 8). |
| 8 | `ink.gold` in three bands | Accepted (measured). |
| 9 | 15 and 3 gradient bands | Accepted. 15-bit steps are the PS1's own. |
| 10 | Darker dials | Accepted. |
| 11 | Portrait ground `#30e030` / `#189018` | Accepted. |
| 12 | Stale 5 s after the disconnect | Accepted. |
| 13 | A12 at 2 ± 1 cells | Accepted as a measurement tolerance. |
| 14 | Gaps to 2 below the target sizes | Accepted. No target size reaches it. |
| 15 | Invented `item-herb`, `item-key` | Accepted for the mock-up. The real art replaces them. |
| 16 | No white atlas strip | Accepted. |

The builder's own A15 pass is also rejected as evidence: A15 requires the direction's review.

### Changes to §13 (acceptance bar)

These close the gaps that let this build pass. They are rules for the next build. Run them on
the three target sizes unless a row says otherwise.

| # | Change | Check | Pass |
|---|---|---|---|
| A5 | change | Clock cap height over the cap height of any other text | ≥ 5× on the Thor (36 over 6), ≥ 4× at 480 and on the strip |
| A6 | change | As before, plus a ratio | The clock's blob is ≥ 2× the largest other blob (now 1.14×) |
| A11 | change | Words at rest in `ideal-thor` | ≤ 28: the old 23, plus `Lumina:`, `Water` and `Fire` (defect 3), plus the second caption row's `Milk` and its time (defect 4). Recount after the build, and list each word in the report |
| A15 | change | Taste pass | Only the direction can write it. A builder's self-review is a note, not a pass |
| A16 | new | **Density.** Point-sample `ideal` and `full` to native. Count the rows with no pixel other than `ground` | Three conditions: (1) empty rows ≤ 33 % of the canvas height; (2) no empty run longer than the clock's native height (38 on the Thor); (3) the last content row within 12 of the bottom edge |
| A17 | new | **Empty columns inside a tier.** Inside the content column (x 11–298 on the Thor), along each text row of the day tier and the bottom tier, find the longest run of empty columns | ≤ 48 native on the Thor (15 % of the canvas width), scaled by width elsewhere. The gap between the window and the quiet tier is exempt |
| A18 | new | **Shared column.** Collect the left and right edges of every tier's outer box. The clock is measured at its first ink column with the outline | The left edges are only {4 (dials), 11, the quiet tier's x}. The right edges are only {298, 305 (dials)}. 0 px tolerance |
| A19 | new | **A mark explains itself.** Walk the draw list. Every icon, bar, gauge and glyph-icon must share its row (the same 14 px band) or its well column with a text run that names it or gives its value | 0 unexplained marks. The exempt list is closed: the two HUD dials and the HUD bars (the game's, named by `HP·`/`BP·`), the now marker (named by the clock), and item icons in wells (the game's convention; perishable foods are named in the caption). Any new exemption needs the direction's sign-off |
| A20 | new | **Stress set in the taste pass.** The direction's A15 review must show one crop per stress case at each target size, with the defects found | Every case listed in §11 is shown, or listed as unreachable with the reason |

### Evidence to add to §14

7. **Night hours.** Step the clock with the verified hour byte (`0x80078EB1`), or wait out one
   game day (12 real minutes). Take one capture of the same field scene per game hour. If the
   scene's light changes at fixed hours, those hours become a fact. Night shading on the ruler
   can then be proposed again. Until then, it stays held back.
8. **Clock resolution.** The decomp's notes say game time "advances in 15-min jumps". Our clock
   steps every game minute and shows `19:48`. If the game never holds a minute that is not a
   multiple of 15, the clock invents precision. Check the minute field, or the game's own time
   readout, before the clock and the marker step are final. That changes §6.2 and §8 (the step
   becomes 15 game minutes, 7.5 real s, and 3 native px of marker).

### What must not be lost in the next pass

The grid, the single window and the bitmap face are now right. Do not trade them for density.
Fill the panel with the hero and with words for every mark. Do not add boxes, rims or
decoration.

## Round 3 (direction review)

Reviewer: direction. Date: 2026-12-10. Commits reviewed: `c45fbab..b2fd7df` (fix round 2).
This section is the newer instruction. Where it disagrees with round 2 or with
`UI-DIRECTION.md`, follow this section.

What I looked at, as copies under `~/.cache/r3/` (the read tool can return stale images):

- All 27 stills in `docs/mockup/`, and from aka (`out/stills/`) `blank-*`, `waiting-thor`,
  `hp125-thor`, `ideal-portrait`, `ideal-half`, `ideal-phone`, `ideal-small` and `ideal-thin`.
- `take-1240x1080.mp4` (the same file on aka and in `docs/mockup/`) as a 6×3 contact sheet,
  one frame every 3 s, and the filmstrip `strip-well`.
- `out/look/report.md` (A1–A20).
- `docs/HANDOFF-fix2.md`, `docs/DIRECTION.md`, and `view/logic.js` (`K`, `REF`, `plan`).
- Native measurements: each render point-sampled at its S (Thor 4, 480 column 3, strip 2). An
  "empty" row or column holds no pixel other than `ground` black.
- One simulation: `ideal-thor` with its tiers moved to the frame of decision 1
  (`~/.cache/r3/sim-frame-ideal-thor.png`). I read it before I chose decision 1.

Nothing was seen on the Thor.

### Verdict

| Check | Result |
|---|---|
| A15 | **Fail.** The composition is now right. I would put my name on the hierarchy, the grid and the hero of `ideal-thor`. I do not pass it for two reasons. (1) The take shows the whole panel jump 7 native px three times in 49 s, and the stress stills put the same tiers at 5 different heights. (2) Two craft defects are visible on `ideal-thor` itself: the scroll icons sit on three different x positions, and `Ol' Bread` reads as three words. Fix 1 also moves every tier of `ideal-thor`, so the still that I would sign does not exist yet. |
| A20 | **Pass.** I looked at every case of §11 at all three target sizes (table below). The defects that I found there are in the fix list. |

This is not a new direction. The fixes are bounded: one layout rule, three alignments, two
glyph and copy details. When they land and A1–A19 and the new A21 pass, I review the new
`ideal-thor`, the take and the stress stills once more. If I find no new defect, A15 passes
on that review without another round.

### Ranked fixes (native px)

P1: a viewer notices it. P2: a craft defect.

**1. P1. The frame: every position comes from the size alone.** The take, every stress still.

- Evidence:
  - The clock's top is at y 75 (`ideal-thor`), 65 (`full`), 82 (`one`), 79 (`tired70`) and 87
    (`empty`, `nobag`).
  - The take cuts the tiers at 15.57 s (up 7), 32.47 s (down 7) and 38.50 s (up 3).
  - On the strip, the quiet tier's first row is at y 69 (`ideal`), 58 (`full`), 83 (`nobag`) and
    97 (`one`): it hangs from the bottom edge.
  - `empty-beside` has gaps of 65 and 66 rows because the same slack shares out over less content.
- Fix: see decision 1 below. The frame is the layout of `full` at that size. Every other state
  draws its content into that frame and leaves absent rows black.

**2. P2. The Lumina row breaks the scroll grid.** `ideal-thor`, `full-*`, `ideal-strip`.

- Evidence: on `ideal-thor` the scroll icons start at x 161 (`Water`), x 233 (`Fire`) and x 257
  (`Earth`). The equipped scroll does not stand over either column. On the strip, `Lumina:`
  ends at x 185 and the icon starts at x 336: 150 empty columns between a label and its value
  (the builder's open item 3).
- Fix: departure 5 is rejected. `Lumina:` takes scroll column 1. The equipped scroll's
  glyph-icon and name start on scroll column 2:
  - Thor: x 233, over `Fire`.
  - 480 column: x 83, over `Fire`.
  - Strip: x 190 (the strip's columns change in fix 3).
- Cost: on the Thor the row ends near x 274, so the row no longer reaches x 298. A18 is not
  affected: the finds' counts still end on x 298. Per glyph row, the 480 column then has 34 empty
  columns between `Lumina:` and the icon. A17 measures the quiet tier as one band (reading
  ruled below), so that passes.

**3. P2. Strip: a count reads as part of the next column.** `ideal-strip`, `full-strip`.

- Evidence: the count `2` ends at x 254. The `Figures` icon starts at x 261, 6 columns later,
  while `Bincho` ends 69 columns before the `2`. The eye pairs `2` with `Figures`. `full-strip`
  does the same with `99` and `Armor`.
- Fix: departure 8 is rejected in part. The finds columns are 104 + 32 + 104 = 240:
  - column 1: x 138–241; column 2: x 274–377. The counts end on x 241 and x 377.
  - scroll columns: x 138, 190, 274 and 326.
  - The widest row, `Techniques 99`, is 8 + 3 + 60 + 8 + 16 = 95, so it fits.
- Cost: the 32-column gap is the strip's widest gap inside the day column. It is a gutter
  between two lists, and the eye needs it.

**4. P2. 480 column: the tiredness gauge reads as a second ruler.** `ideal-beside`, every
`*-beside` with a clock.

- Evidence: the gauge runs from x 42 to x 150, directly over the ruler (x 8–151). It is a
  thin pale bar with a notch, in the same span as the day. On `ideal-beside` its fill ends near
  70 % while the marker stands at 82 %. A viewer can read the gauge as the day's progress.
- Fix: departure 3 is rejected. The tiredness unit is the Thor's: `Tired`, 2 px, then the
  49-wide gauge, 82 wide in total, right-aligned to x 151 (so x 70–151). The notch stays at 70 %.
  It keeps one gauge length at every size.
- Cost: that row has 62 empty columns left of `Tired`. A17 treats the row as a label and value
  unit, the same as a finds row. That is the reading the builder already applies to the finds
  rows.

**5. P2. `Ol' Bread` reads as three words.** `ideal-thor`, `full-*`, every caption.

- Evidence: in the 8 px face the `l` and the apostrophe are both centred in their cells. The
  ink gap from `l` to `'` is the same as from `'` to `B` with the space.
- Fix: draw the apostrophe's ink in columns 1–2 of its cell, in both faces, so that it closes on
  the glyph before it. Change nothing else in the advance.
- Cost: one glyph in `make-font.py`. It is my judgement, not a measurement: no game capture
  shows an apostrophe.

**6. P2. No clock: the HUD loses its `Day:` row.** `noclock-*`.

- Evidence: the right cluster drops from three rows to two, so the game's silhouette changes,
  while the panel shows `--:--` for the same missing data.
- Fix: keep the row. Draw `Day:` in its usual ink and `--` in `ink.quiet` in the value cells,
  the same sentinel as `--:--`.
- Cost: one more `--` string in §10.

### Decisions on the builder's three open items

**1. The tiers move when the content changes. Decision: the frame. Positions are a function
of the size only.**

The plan already picks S, the form, the pitch and the clock multiple against the fullest
content (departure 7, `REF`). Take the rest of the positions from the same place. At each size,
the frame is the layout of `full`: every scroll, all five finds rows, and `k_max` caption rows.
`k_max` is the largest number of caption rows (at most 3) that the frame holds with every gap
at 8 or more. Every state then draws into the frame:

- The day tier never moves.
- The window's top never moves. A caption row that arrives adds 14 rows to the window's
  bottom edge, into black reserved for it. A caption row that goes away gives the 14 rows back
  to black. The window stays sized to its content (A4), so the reserve is black, never blue.
- The quiet tier's first row never moves. Rows append downward.
- In the stack form, the quiet tier starts under the window's `k_max` height, so the window's
  growth never pushes it.

Frame positions at the target sizes, read off the `full` renders (native px):

| Size | Clock top | Ruler | Window top | Quiet tier, first row | `k_max` |
|---|---|---|---|---|---|
| Thor 310×270 | y 65 | y 107 | y 149 | y 153 | 3 |
| 480 column 160×360 | y 92 | y 139 | y 166 | y 251 | 1 |
| Strip 660×130 | y 2 | y 31 | y 2 | y 58 | 3 |

| Option | Moves left | Cost | Ruling |
|---|---|---|---|
| Accept the cuts | 3 in the take; a different height in each state | the panel jumps at each food event, in the same frame as the well flash | rejected: a second screen that jumps draws the eye away from the game |
| Reserve the caption rows inside the window | the quiet tier still moves the tiers when it outgrows the window (38.50 s) | up to 42 rows of empty blue (round 1, finding 2); A4 fails | rejected |
| Re-plan at the high-water mark of the quiet tier | a cut each time a new find category or scroll first appears | two rules instead of one; the cut is rarer but still there | rejected |
| **The frame** | **none** | see below | **chosen** |

Cost of the frame:

- `ideal-thor`: the day tier rises 10 rows and the bottom tier 19 rows. The gaps become 22 and
  24 (now 32 and 33). The bottom margin becomes 30 rows under the window (now 11). The empty
  rows stay at 83 of 270 (31 %); they move to the bottom. I read the simulation: the panel
  hangs from the game's edge, and the black at the bottom reads as room for the bag and the
  finds to grow. I accept it.
- `ideal-beside`: the gaps drop from 14 to 8, about 45 rows are empty at the bottom, and only
  the soonest food has a caption row (`k_max = 1`). Milk's time is not on the 480 column at all
  in the ideal state; this is the round-2 cost of `full-beside` (`k = 1`), now in every state.
  The pages rung still reaches it.
- Empty states keep their rows in the frame's places. `empty-beside` ends with about 127 black
  rows. This is decision 2.
- A12 changes: the "Tiers" row of `DIRECTION.md` becomes "never: the positions are constant
  over the take".

Checks:

| # | Change | Check | Pass |
|---|---|---|---|
| A16 | change | Density, as round 2, run on `full` only (the frame) at the three target sizes | the three conditions of round 2 |
| A21 | new | **Frame.** For every state in §11 and for every frame of the take, measure the top y of the clock, the ruler, the window and the quiet tier's first row, and the left x of every column | equal to `full` at the same size; 0 px |

**2. Empty states are sparse. Decision: A16 covers the frame only. Every stress case passes A21
instead.**

The 66-row gaps in `empty-beside` are not caused by emptiness. The plan shares out the slack
over less content, so the clock floats in the middle of the column. With the frame, the empty
states look like this:

- The HUD, the clock, the ruler and the window are in their frame places. The window shows its
  12 empty wells and no caption row. The quiet tier is absent.
- The black under them is where the finds and the scrolls appear. They appear in the same
  place in every state, so the eye learns the place.
- No filler, no "none", no placeholder rows (round 1, finding 17).

A density limit on `empty` would force one of two defects: invented content, or tiers that
move. So A16 applies to `full`, and A21 applies to every case. A18 (shared column) also runs on
every state from now on. That is cheap, and alignment does not depend on content.

Cost: `empty-thor` shows 54 empty rows at the bottom and an empty right half beside the window.
`empty-beside` is about 35 % black at the bottom. This is the true state of a new game, drawn
where it will fill.

**3. The floor rose. Decision: accept.**

- No target size is near the floor. The Thor panel, the 480 column and the strip fit at S = 4,
  3 and 2, with room to spare.
- The new floor comes from the fuller quiet tier (8 rows, from the named scrolls). Its words are
  the information that round 2 asked for. A lower floor would cost those words.
- Below the floor, the plan draws the pages rung and the window cuts it. The cut row is visible,
  so the panel shows that more exists. It does not hide it silently.

Conditions:

- `tests/test-plan.js` asserts the floor: for each height, the least width that fits a layout,
  so that a later change cannot move the floor up without a failed test.
- The README names the floor and the user's remedy: `hud = false` frees the HUD band's 42 rows.
- Cost: 412×192, 480×192, 590×140 and 203×260 clip. If Simon ever runs the panel in a window
  that short, it needs a third page. I do not recommend building one now.

### Departures (HANDOFF-fix2.md)

| # | Departure | Ruling |
|---|---|---|
| 1 | Window with no perishable food: 67 | **Accepted.** 6 rows of padding under the wells, as above them (A4). |
| 2 | 480×1080: `m = 5` | **Accepted.** It follows the rule (the largest `m` that the fullest content fits). |
| 3 | 480: the tiredness gauge runs to the ruler's end | **Rejected.** Fix 4: the 82-wide unit, right-aligned to x 151. |
| 4 | Bold `1`: `######` foot | **Accepted.** My round-2 drawing (`.####.`) contradicted my own words ("a full-width foot"). The words win. |
| 5 | Equipped scroll right-aligned like a count | **Rejected.** Fix 2: it starts on scroll column 2. |
| 6 | 2 scroll columns per finds column | **Accepted.** The aligned grid is worth more than a third pair on the Thor. |
| 7 | The clock multiple from the size alone | **Accepted, and extended.** Decision 1 applies the same rule to every position. |
| 8 | Strip finds columns 117 + 6 + 117 | **Rejected in part.** The 240 total stays. The split becomes 104 + 32 + 104 (fix 3). |
| 9 | Stress time `23:45` | **Accepted.** The feed now moves in 15-minute steps. |

### Readings of the checks (HANDOFF-fix2.md)

| Check | Reading | Ruling |
|---|---|---|
| A6 | the clock is its 5 blobs; its largest single blob ≥ 2× the largest blob outside it | **Accepted.** It is stricter than the whole-clock reading. |
| A16 (3) | ≤ 12 empty rows under the last content row | **Accepted.** It now runs on `full` only (decision 2). |
| A17 | text rows as bands: the clock line, the ruler with its labels, the bottom tier | **Accepted, with two rules made explicit.** (a) A label-and-value row (word left, value right) is one unit and is exempt inside itself: the finds rows, and the 480 tiredness row of fix 4. (b) The quiet tier is measured as one band, so a grid column (fix 2) is not a gap. |
| A17, A18 on `ideal` and `full` only | as A16 | **A17 accepted. A18 rejected:** it runs on every state (decision 2). |
| A18 | per-form columns (480: x 8–151; strip: the day column on x 138 and x 377) | **Accepted.** |
| A19 | a text run in the same block meets the 14 px band round the mark | **Accepted.** |

The builder's other open items:

- Item 3 (the strip's `Lumina:` row is 240 wide) is closed by fix 2.
- Item 5 (A3 at 18.7 % on the 480 column) is accepted. It is inside the 20 % budget.
- Item 6 (nothing checked on the Thor) stays open. It is the first thing to do after A15.

### Stress set, every case at each target size (A20)

Stills: `docs/mockup/<case>-{thor,beside,strip}.png`. `blank-*` and `waiting-thor` come from
`out/stills/` on aka. "Frame" means that the case moves the tiers (fix 1).

| §11 case | Still | Thor | 480 column | Strip |
|---|---|---|---|---|
| Blank | `blank-*` | black (0 non-ground px) ✓ | black ✓ | black ✓ |
| Standby | `standby-*` | as ideal, frozen at `20:45` ✓ | ✓ | ✓ |
| No clock | `noclock-*` | `--:--` in `ink.quiet`, no marker, no gauge, the ruler stays ✓; the `Day:` row is gone (fix 6); frame | same; frame | same; the quiet tier hangs at y 83 (frame) |
| No bag | `nobag-*` | 12 empty wells, no caption ✓; frame (clock y 87) | ✓; gaps 27; frame | ✓; frame |
| Error (stale) | `error-*` | clock flat `ink.quiet`, the values kept ✓ | ✓ | ✓ |
| Items 0 | `empty-*` | 12 empty wells, no caption ✓; frame | ✓; gaps 65 and 66 (decision 2) | ✓ |
| Items 1 | `one-*` | one well, `Milk 45m` ✓; frame (clock y 82) | ✓; gaps 33; frame | ✓; quiet tier at y 97; frame |
| Items 12 | `full-*` | 12 icons, 3 caption rows, `Rotbread...` cut before the time ✓ | 12 icons, 1 caption row (`k = 1`) ✓ | 3 caption rows ✓ |
| Finds 0 / 99 | `empty-*`, `full-*` | rows absent / five rows at `99` ✓ | ✓ | ✓; two columns; fix 3 |
| Scrolls 0 / 5 | `empty-*`, `full-*` | rows absent / `Lumina:` and 4 named ✓; misaligned (fix 2) | ✓; fix 2 | ✓; fix 2 |
| Longest values | `full-*` | `HP·999/999`, `9999999`, `Superca...`, `Day: 99 Skyday`, `Techniques 99` ✓ | ✓ | ✓ |
| HP 0, BP 0 | `empty-*` | HP all red, BP's empty part in `well` ✓ | ✓ | ✓ |
| Tiredness 0, 69, 70, 100 | `empty`, the take (`strip-tired70`), `tired70`, `full` | empty; pale under 70 %; red at 70 % and 100 % ✓ | ✓; gauge too long (fix 4) | ✓ |
| Time 00:00, 23:45 | `empty-*`, `one-*` | the marker on the left stud and on the right end ✓ | ✓ | ✓ |

Seen outside the target sizes, not ranked: in `ideal-portrait` (1080×1240) and `ideal-phone`,
the clock is held by the ruler's width, so the slack goes to gaps of about 60 native rows.
Neither is a target size. Look at it again only if one becomes a target.

### Day and night: where a night span would go (not a design)

If Simon asks for it back, it goes inside the ruler and its label row. It needs no new row:

- The span: inside the ruler's `well` interior, over the night hours (on the Thor, x 11–298 at
  12 px an hour, y 108–113 at the frame's ruler; on the strip and the 480 column, their own
  rulers). The now marker draws over it.
- Its word: in the hour-label row, right of `18`. On the Thor that row has 58 free columns
  (x 240–298). On the 480 column it has about 35 (x 116–151), which holds one 5-letter word at
  the 6 px advance.
- Checks: A16, A17, A18 and A21 do not change (no new row, no new column). A19 needs the word
  in the span's band. A2 adds at most one colour. A11 adds the word count of the label.
- Held back until Simon answers. The label must say that the hours are a guess, because §14
  item 7 is still not captured.

### What must not be lost

The hero clock, the one column on x 11 and x 298, the single window and the words beside
every mark are now right. Fix the frame and the alignments without trading any of them.

## Round 4 (direction review)

Reviewer: direction. Date: 2026-12-10. Commits reviewed: `2903a61..968ee30` (fix round 3).
This section is the newer instruction. Where it disagrees with round 3, follow this section.

What I looked at, as copies under `~/.cache/r4/` (the read tool can return stale images):

- All 37 files in `docs/mockup/`: the 27 state stills (`ideal`, `full`, `standby`, `noclock`,
  `nobag`, `error`, `empty`, `one`, `tired70` at `-thor`, `-beside` and `-strip`), `ideal-tiny`,
  the 7 filmstrips, `take-1240x1080.mp4` (20 frames, 1 s to 48.5 s, and the moments 15.5/15.7,
  26.5/26.7, 32.4/32.7, 38.4/38.8 s), two frames of `take-1240x1080.gif`, and 6 frames of
  `reduced-1240x1080.mp4`.
- Native crops of the `ideal-thor` caption row and quiet tier, point-sampled at S = 4.
- `docs/HANDOFF-fix3.md`, `docs/DIRECTION.md`, `view/logic.js` (`quietGrid`, `K`).
- Two checks of my own on the take (every decoded frame, 1472 at 30 fps cfr):
  - The panel's edges: the clock's top and first column, the ruler's top, the window's top and
    left edge, the quiet tier's first row and first column. Each has one value in all 1367 frames
    that show the panel (the quiet tier: in the 1109 frames that show it). This confirms A21.
  - The quiet tier's row bands over time: 8.60 s one row; 20.60 s five rows; 38.60 s six rows;
    the first row stays on y 154 (my threshold reads 1 row inside the outline) in every frame.
- The ruler's own top row on the `full` stills: Thor y 107, 480 column y 140, strip y 32. The
  3 px rows above them (y 106, 139, 31) are the now marker's top.

Nothing was seen on the Thor.

### Verdict

| Check | Result |
|---|---|
| A15 | **Pass.** I put my name on `ideal-thor`. The eye lands on `19:45`, then the marker on the ruler, then the window, then the quiet tier. Every tier stands on the one column (x 11 and x 298). The scroll grid holds (x 161 and x 233), `Ol' Bread` reads as two words, and the frame holds still over the whole take. The six round-3 fixes are in the pixels, not only in the handoff. The four findings below are P3 polish. None of them is on the hierarchy, the grid or the hero, and none blocks A15. |
| A20 | **Pass.** Every §11 case at the three target sizes (table below). The frame holds in every case: the same clock top, ruler, window top and quiet-tier first row in all 9 states at each size. |

### Departures (HANDOFF-fix3.md)

| # | Departure | Ruling |
|---|---|---|
| 1 | Ruler y 140 (480) and y 32 (strip), not 139 and 31 | **Accepted.** Measured above: 139 and 31 are the marker's 3 px top. My table read the marker, not the ruler. |
| 2 | `RIGHT()` per glyph | **Accepted.** On `ideal-thor` the counts `2`, `1`, `1` end on one column. A right-aligned value must end on its own last ink column. |
| 3 | `const HUD = true` in `view/logic.js` | **Accepted for the mock-up.** Cost: a source constant is not a user setting. If the panel ships, `HUD` becomes a setting with the same default. |
| 4 | The strip's gutter yields to 6 under a 240-wide tier | **Accepted.** A gap yields before content. Cost: under 240 the count-to-next-column confusion of round 3 fix 3 comes back; no target size is there. |
| 5 | Apostrophe as a 1 px slant, `.#` over `#.` | **Accepted.** It closes on the `l`. See finding 1 for the gap after it. |
| 6 | Filmstrips in `docs/mockup/` | **Accepted.** |
| 7 | `UI-DIRECTION.md` not edited | **Accepted.** It is my document. The record for §10 is here: the `Day:` row with no clock shows `--` in `ink.quiet`, narrow face, right-aligned where the day value ends. |

### Readings of the checks (HANDOFF-fix3.md)

| Check | Reading | Ruling |
|---|---|---|
| A17 | 480 tiredness row is one unit; the quiet tier is one band | **Accepted.** These are rules (a) and (b) of round 3. |
| A18 | 30 stills; the marker's overhang blanked; with no quiet tier the window's own box | **Accepted.** The overhang is a pointer, not a tier edge (`K.OVERHANG`, 4 px). |
| A21 | Measured on pixels; `--:--` top-ink offset subtracted; the marker-covered ruler end skipped; h264 ink above 18 | **Accepted.** My own pass on the take agrees (0 px). One correction to the handoff's text: the 105 black frames are at the end of the take (45.50–48.97 s, after the feed stops), not before the feed. The mp4 holds 1455 coded frames; a 0.53 s capture stall after frame 1 is filled by the 30 fps decode, which gives the handoff's 1472. Neither changes the result. |

### Ruling: the quiet tier inserts rows; it does not keep empty slots

Round 3 said two things that do not agree: "rows append downward" and "they appear in the same
place in every state". The build follows the first. At 20.60 s in the take, the first scrolls and
two find categories arrive in one feed event, and `Bincho` moves from the first row to the third
(28 native px). The fixed place is the tier's first row and its columns, not each row.

| Option | Cost | Ruling |
|---|---|---|
| Rows pack in the fixed order (as built) | a row moves once when a category that sorts above it first appears: at most 6 times in a playthrough, each in the same cut as the rows that arrive | **chosen** |
| One slot per category, from `full` | holes in the middle of the tier in most states (`tired70-thor`: a blank row between `Minku` and `Armor`); round 1 finding 17 | rejected |

No change to the build or to A21.

### Findings, ranked (P3: polish, after A15; none blocks)

**1. P3. The word gap after `Ol'` is 4 px wider than other word gaps.** `ideal-thor`, `full-*`,
every caption with `Ol' Bread`.

- Evidence: ink to ink, `'` to `B` is 16 empty columns. `Sour` to `Milk` is 12. At S = 4 the
  extra 4 columns are 16 screen px; the eye sees `Ol'` and `Bread` a little far apart.
- Cause: my round-3 fix put the ink in cell columns 1–2 and kept the 8-column advance.
- Fix: give the apostrophe a 4-column advance in both faces (`make-font.py`, and the text layout
  if it assumes one advance). The ink stays in columns 1–2. Then `'` to `B` is 12.
- Cost: the caption face is no longer strictly monospace. Names are left-aligned and times are
  right-aligned, so no column moves. A18 and A21 do not change.

**2. P3. 480 column, longest value: `Day:` touches `99`.** `full-beside`.

- Evidence: on row y 77–84 the colon's outline ends at x 51 and the `9` starts at x 56: 4 empty
  columns. The word gap inside the value (`99` to `Skyday`) is 5. The label reads as part of the
  value. The Thor and the strip keep a full gap.
- Fix: in `drawHud`, when the gap between the label's last ink and the value's first ink falls
  under 6 columns, set the day value in the narrow face (the face that `--` already uses).
- Cost: two faces in one row, only at two-digit days with the longest weekday name. I do not
  know the game's highest day; if it never reaches 10 with `Skyday`, this case cannot occur.

**3. P3. No clock: `--` ends 1 px short.** `noclock-thor`.

- Evidence: on the `Day:` row, the `n` of `1 Mon` (`ideal-thor`) has its last ink on x 263 and
  its outline on x 264. The second `-` (`noclock-thor`) has its last ink on x 262 and its outline
  on x 263. Round 3 fix 6 asked for "right-aligned where the day value ends".
- Fix: end the `--` on the same last ink column as the day value (x 263 on the Thor), at every
  size. Check the narrow face's `right` for `-` in `font.json` against the drawn glyph, and add the
  `Day:` row to A18's column lines for `noclock-*`.
- Cost: none visible beyond the 1 px; the check is the point, so that the next glyph change cannot
  move it.

**4. P3. Handoff text.** `HANDOFF-fix3.md`, A21 row: "the rest black before the feed" becomes
"the rest black after the feed stops (45.50 s on)". No render changes.

### Stress set, every case at each target size (A20)

| §11 case | Still | Thor | 480 column | Strip |
|---|---|---|---|---|
| Blank | the take, 45.50 s on | black ✓ | (round 3) ✓ | (round 3) ✓ |
| Standby | `standby-*`, `strip-standby` | frozen at `20:45`; the frame ✓ | ✓ | ✓ |
| No clock | `noclock-*` | `--:--` quiet, no marker, no gauge; `Day:` row kept; `--` 1 px short of the value's end (finding 3) | ✓ | ✓ |
| No bag | `nobag-*` | 12 empty wells; quiet tier on y 153 ✓ | quiet tier on y 251 ✓ | ✓ |
| Error (stale) | `error-*` | clock flat `ink.quiet`, values kept ✓ | ✓ | ✓ |
| Items 0 | `empty-*` | 12 empty wells, no caption, no quiet tier ✓ | ✓ | ✓ |
| Items 1 | `one-*` | `Milk 45m`; the frame ✓ | ✓ | ✓ |
| Items 12 | `full-*` | 12 icons, 3 caption rows, `Rotbread...` ✓ | `k = 1` ✓ | 3 rows ✓ |
| Finds 0 / 99 | `empty-*`, `full-*` | absent / five rows, counts end on x 298 ✓ | ✓ | two columns, counts end on x 241 and x 377 ✓ |
| Scrolls 0 / 5 | `empty-*`, `full-*` | absent / `Lumina:` and 4 on x 161 and x 233 ✓ | ✓ | x 138, 190, 274, 326 ✓ |
| Longest values | `full-*` | ✓ | `Day:99` crowded (finding 2) | ✓ |
| HP 0, BP 0 | `empty-*` | ✓ | ✓ | ✓ |
| Tiredness 0, 69, 70, 100 | `empty`, `strip-tired70`, `tired70`, `full` | ✓ | the 82-wide unit, x 70–151 ✓ | ✓ |
| Time 00:00, 23:45 | `empty-*`, `one-*` | marker on the left stud and the right end ✓ | ✓ | ✓ |
| Pages rung | `ideal-tiny` | — | — | — (180×320: `ITEMS` / `FOUND` tabs, window shown ✓) |
| Reduced motion | `reduced-1240x1080.mp4`, `strip-reduced-newday` | no flash, marker in one step ✓ | | |

### The builder's open items

1. The well flash at 3, 3, 2 cells: **accepted** inside A12's one-cell tolerance. Measure it
   again on the Thor; the 60 Hz panel there has no capture-phase error.
2. Nothing checked on the Thor: **the next step.** Run the panel on the Thor at 1240×1080,
   photograph `ideal` and one caption change, and check the frame and the ink colours on its
   screen.
3. `ideal-portrait` and `ideal-phone` gaps: unchanged from round 3; not target sizes.

### What must not be lost

The hero clock, the one column, the single window, the words beside every mark, and a frame
that does not move. Findings 1–4 are polish; make them without touching any of these.

## Round 5 (spec)

Author: direction. Date: 2026-12-10. This is a spec for the next build, not a review. It sits on
top of polish4's 3× build (`CLOCK_MAX_M = 3`, the spare height split evenly), committed as
`c298900` while I wrote it. I measured its `full-*` renders: Thor clock y 67 and lower block
y 134; 480 column clock y 92 and `k_max` 2; strip last row y 111–119. Where it disagrees with rounds 1–4 or with `UI-DIRECTION.md`,
follow this section.

What I looked at, as copies under `~/.cache/r5/`:

- `m3-ideal-{thor,beside,strip}.png` from `~/.cache/musashi-mock/clock-variants/stills/`,
  point-sampled to native px (Thor S = 4, 480 column S = 3, strip S = 2). Measured on
  `m3-ideal-thor`: the clock is x 11–94 (84×20), the `Tired` unit is x 217–297, the clock line is
  empty from x 95 to x 216 (122 columns). On `m3-ideal-beside`: the clock is x 8–91, the clock line
  is empty from x 92 to x 151 (60), and `18` is x 110–123.
- `menu-config.png` (zao, `/tmp/musashi-evidence/`): the game marks a selected row with the red
  hand at the row's left end. The selected row's ink does not change.
- `view/logic.js` (`dayParts`, `spread`, `drawDay`, `drawQuiet`, `drawLive`, `events`), `font.json`
  (narrow face widths), `docs/FEED.md`, `docs/research.md` row 3 (the 27 skills),
  `docs/SCOPE-QUESTIONS.md` question 10.
- The parent's answer about the skills (2026-12-10): names, not a count. On the 480 column and
  the strip, the names must be one tap away.

Widths of narrow-face runs below are `6 × (n − 1) + right + 1`, with `right` from `font.json`.
Nothing was seen on the Thor.

### Correction: round 3 gave the wrong room for the night word on the 480 column

Round 3 said that the 480 hour-label row has "about 35" free columns right of `18` (x 116–151).
That is wrong for the current build. `18` is drawn at x 109–123, so the free run is x 124–151:
28 columns. `Night?` needs 37. The cause: I measured from the 18 h tick, not from the end of the
label. The fix is in item 2: on the 480 column the `18` label gives way to the word.

### The five items at a glance

| # | Item | Decision |
|---|---|---|
| 1 | The clock line, A17 | `Tired` goes over its gauge (the HUD's HP construction) and the unit moves next to the clock. The empty run moves from between the parts to the end of the line |
| 2 | Day and night | A night span in `#181838` inside the ruler's well, 18:00–06:00. The word `Night?` in the hour-label row, right-aligned to the ruler's end |
| 3 | Learned Fusion skills | Thor: a `Fusion:` paragraph of every learned name, full width under the lower block. 480 column and strip: a `Fusion >` count row that opens the names page with one tap |
| 4 | Standby | The clock turns `ink.quiet` after 1 s of standby. On the Thor and the strip, `Standby` shows in the clock line's free run. Nothing else changes; the blue is not touched |
| 5 | A change in the quiet tier | A 1 px `#f8f8f8` ring round the changed row, scroll or name, for 2 frames: the same signal as the well flash |

### 1. The clock line (fixes the A17 gap)

| Option | Clock line on the Thor | Ruling |
|---|---|---|
| As built: clock left, `Tired` unit right-aligned to x 298 | 122 empty columns between two parts (limit 48) | rejected |
| Move the unit next to the clock, inline (`Tired`, 2, gauge: 82 wide) | 11 between the parts; 105 empty at the end. Does not fit the 480 column (84 + 11 + 82 > 144) | rejected: two forms of the unit |
| A longer gauge to fill the run | none | rejected: round 3 fix 4. A long pale bar over the ruler reads as a second ruler |
| Centre the clock | two runs of about 100 | rejected |
| **Stacked unit next to the clock** | 11 between the parts; 144 empty at the end | **chosen** |

**The stacked unit.** `Tired` (31 wide, narrow face, `ink.pale`) sits on its own text row. One
empty row is under it, then the 49×4 gauge. Both are left-aligned. This is the HUD's own HP
construction: text, one row, bar. The unit is 49×13. Its bottom row is the clock's bottom row.
With the clock's top at `yc`, `Tired` is on rows `yc+7`–`yc+14` and the gauge on rows
`yc+16`–`yc+19`. The 70 % notch and the colours do not change.

**Place.** The unit starts 11 empty columns after the clock's box (`clockW(3)` = 84), at every
size. The rule for the ladder: the unit goes on the clock line when `clockW(m) + 11 + 49 ≤` the
ruler width. Otherwise it takes its own row, as before. At 3× all three target sizes fit.

| Size | Clock | Empty | `Tired` | Gauge | End of the line |
|---|---|---|---|---|---|
| Thor (ruler x 11–298) | x 11–94 | x 95–105 | x 106–136 | x 106–154 | 144 empty, x 155–298 |
| 480 (ruler x 8–151) | x 8–91 | x 92–102 | x 103–133 | x 103–151 | 0: it ends on the ruler's end |
| Strip (ruler x 138–377) | x 138–221 | x 222–232 | x 233–263 | x 233–281 | 96 empty, x 282–377 |

- The 480 column gets 12 rows back: the tiredness row goes, so the day tier is 42 rows tall at
  every size.
- The free run at the end of the clock line is the slot for `Standby` (item 4).
- Cost: the hero line no longer reaches x 298. The black now sits at the ragged end of a
  left-aligned group, over the evening hours, not between two parts. The ruler under it still
  closes the tier on x 298. A17 changes its reading for this (§13 below).

### 2. Day and night (a labelled guess)

**The span.** It is drawn inside the ruler's `well` (rows `r+2`–`r+5`, where `r` is the ruler's
top row), in `#181838`. That is `ink.pale`'s outline colour, so it adds no colour. It is the night
as a darker well. There are two parts. Each stops one column short of the 6 h and 18 h ticks, so
those two ticks keep their gold on grey edge:

| Size | Pitch | Morning, 00:00–06:00 | Evening, 18:00–24:00 |
|---|---|---|---|
| Thor | 12 | x 13–82 | x 228–296 |
| 480 | 6 | x 10–43 | x 117–149 |
| Strip | 10 | x 140–197 | x 319–375 |

- The hour ticks inside the span (1–5 h and 19–23 h) draw in `well` `#404040` instead of
  `gold.0`. A `gold.0` tick on `#181838` cannot be seen.
- The new-day tick flash lights every tick `#f8f8f8`, as before.
- The now marker draws over the span.
- The span is a constant. It does not depend on the feed. It stays with no clock (`--:--`).

**The word.** `Night?` (37 wide, narrow face, `ink.quiet`) sits in the hour-label row. It is
right-aligned to the ruler's end.

| Size | `Night?` | `18` label | Room |
|---|---|---|---|
| Thor | x 262–298 | x 220–234 | 27 empty columns between them |
| Strip | x 341–377 | x 311–325 | 15 |
| 480 | x 115–151 | **not drawn** | `18` would overlap. The word starts on the 18 h tick (x 116), so the span's edge carries the hour |

- Rule: an hour label gives way to the night word when fewer than 6 empty columns would
  separate them. Only the 480 column reaches this rule.
- The `?` is the short form of "unconfirmed". When §14 item 7 is captured, the word becomes
  `Night`, and the two spans take the captured hours.
- Cost: the 480 column reads `6 12 Night?`. It loses its `18`. A longer word, for example
  `Night (guess)` (77 wide), does not fit at any size: the Thor has 64 free columns.

### 3. The learned Fusion skills

**Thor: every name, always visible.** This is a new tier under the lower block, full width
(x 11–298):

- `Fusion:` in `ink.pale` (narrow face) runs in as the first word. The learned names follow in
  `ink.quiet` (narrow face), 6 empty columns apart, and wrap at x 298. A wrapped line starts again
  at x 11. The pitch is 10, the HUD's text pitch.
- The order is the game's skill id order (`fusion.py`, 0x01–0x1E): Depress, Mint, Satiate,
  Antidote, Perfume, Stun, Gunshot, D-kick, Hurl, Fence, Hop, Shrink, Bowl, Steel, Sleepy,
  Toxin, Rip-off, B.O., Firefly, Clone, Sublime, Acid, Map, 3-Way, Homing, Grenade, Javelin.
  *Inferred*: that this is the game's own order. The names are the research's words until the
  game's own words are read on the build host.
- A name never breaks, not at `-` and not at `.`.
- **The held skill**, as the game marks a selection:
  - its name draws in `ink.pale`, not `ink.quiet`. This is the `Lumina:` grammar: equipped pale,
    others quiet;
  - the red hand points at its row from the left margin. The hand is an 8×7 glyph-icon at
    x `col − 9` to `col − 2`, with one empty column before the text (Thor: x 2–9). It uses
    `hp.missing` `#f80000`, `money` `#f88800` as the light, and the outline `#181838`. It adds no
    colour.
  - The hand sits in the margin, so it costs no width. An inline hand would make 27 names need 5
    rows in the worst case, not 4.
- 0 learned: the tier is absent. Its rows stay black, kept by the frame. The HUD says `Fusion`.
- The frame keeps rows for all 27 names: 4 rows, 38 native rows (`10 × 3 + 8`).
  `tests/test-plan.js` asserts that no subset of the 27 needs more rows than the full set at
  each width.

**Cost on the Thor, and the arrangements I tried for more air** (`full`, 270 rows; fixed rows:
the HUD 40, the day 42, the lower block 110, plus the tier):

| Arrangement | Tier rows | Gaps (under the HUD, ruler to lower, lower to the tier) and bottom margin | Ruling |
|---|---|---|---|
| No skills (polish4 now) | 0 | about 25 each (25, 25, margin 26) | — |
| **Run-in paragraph, pitch 10, hand in the margin** | 38 | **9, 9, 9, margin 11** | **chosen** |
| Hanging label (`Fusion:` in its own column), pitch 10 | 48 | 8, 8, 8, margin 4 (the even share is 7, under G) | rejected |
| Run-in paragraph, pitch 14 | 50 | 8, 8, 8, margin 2 | rejected |
| Hand inline before the held name | 48 (worst case) | 8, 8, 8, margin 4 | rejected |
| Two name columns beside the finds (138 wide, pitch 14) | 14 rows of names: about 190 | does not fit 270 | rejected |
| Pitch 9 (outlines 1 row apart) | 35 | 10, 10, 10, margin 9 | rejected: one more row of air for cramped text |

- The air that Simon chose on the Thor goes from about 25 rows a gap (100 screen px) to 9
  (36 px), in every state, because the frame keeps the 27-name room.
- In `ideal` (5 learned, 1 row) the 30 kept rows are black at the bottom, under the tier.
- This is the true price of every name on the main screen. I know no arrangement that keeps more
  air with all 27 visible.

**480 column and strip: a count row, and the names one tap away.**

- The row: `Fusion` in `ink.pale` (narrow face) in the finds word column (the icon cell stays
  empty), then `>` in `ink.quiet` one space after it, then the count in gold, right-aligned to the
  finds column's end (480: x 151; strip: x 377). It is the last entry of the quiet tier. On the 480
  it is a ninth row in `full`. On the strip it is the sixth cell of the two finds columns (column
  2, row 3), so no row is added.
- The tap target is the whole row, at least `K.HIT` (48 screen px) tall, centred on the row.
- **The page.** A tap swaps the lower region for the names. On the 480 the region is from the
  window's top to the bottom margin. On the strip it is the quiet tier's box. The page shows the
  same run-in paragraph as the Thor, with the same hand and inks:
  - 480: the text column is x 18–151 (indented so the hand fits at x 9–16). 27 names take 10 rows
    (98) of the 205-row region.
  - Strip: x 138–377, hand at x 129–136. 27 names take 5 rows (48) of 64.
- The page closes on a tap anywhere in it, 10 s after it opens, or at once when a well or the
  quiet tier changes, so that the change signal (item 5) is seen.
- 0 learned: no row, no page.
- Cost on the 480 column, in rows: the stacked unit gives back 12 rows and the `Fusion >` row takes 14.
  Net, the column is 2 rows fuller than polish4's build, and 1 row short of a second caption row.
  So `k_max` on the 480 goes from 2 (polish4, `c298900`) back to 1, as in rounds 3 and 4: the
  ideal state shows `Ol' Bread 4h00` and not `Milk 9h00`. Gaps 9, bottom margin 11.
- Cost: on these two sizes the names need a tap, and the window and finds are hidden while the
  page is open. The tap is not easy to find: `>` is the only hint.

### 4. Standby: the clock says that it is frozen

Round 1 rejected the 40 % dim because it turned the blue to mud. The new signal touches only the
pale clock and black:

- After the feed has said `standby` for 1000 ms, the clock draws in `ink.quiet` (the
  `clock-quiet-3` sheet, flat `#7878b8`). The 1 s hold stops a short load between rooms from
  blinking the clock. Sleep, long loads and cutscenes are longer.
- On the Thor and the strip, the word `Standby` (43 wide, narrow face, `ink.quiet`) shows in the
  clock line's free run. It starts 11 empty columns after the gauge, and its bottom row is the
  clock's bottom row (`yc+12`–`yc+19`): Thor x 166–208, strip x 293–335. It shares the frozen
  clock's ink, so the two read as one statement.
- On the 480 column the clock line has no free run, so the quiet clock alone carries the signal.
- Nothing else changes: the HUD, the bars, the window, the blue, the marker and the gauge keep
  their live pixels. A22 proves it.
- Exit: on the first field line, the clock returns to pale and the word goes, in the same cut.
  After a sleep, this is cell 0 of the new-day moment.
- Cost: the error (stale) state also draws a quiet clock (after 5 s). On the 480 column, standby
  and a lost feed then look the same. On the Thor and the strip, the word tells them apart.

### 5. A signal when a find, a scroll or a skill changes

The same signal as the well flash. Today the window does it, and the quiet tier does not.

- **The signal.** A 1 px ring in `#f8f8f8` (`T.flash`, already in the palette), one pixel
  outside the changed unit's ink box (outline included), for 2 frames (67 ms), step.
- **The changed unit, and so the ring's box:**

| Change | Unit |
|---|---|
| A finds count changes, or a category first appears | that row: from the glyph-icon to the count's last column |
| A scroll is found | its pair (glyph-icon and name) |
| The equipped scroll changes | the pair on the `Lumina:` row |
| A skill is learned | its name in the paragraph (Thor, or an open page); the `Fusion >` row (480 and strip) |
| The held skill changes | no ring. The hand and the pale ink cut to the new name, and the HUD's label changes in the game |

- Rows and names that move because something arrived above them (the round-4 ruling) do not
  flash. Only the arrival flashes.
- A change made during standby flashes on the first field line, as the wells do.
- No ring on the first line after `valid` turns true, or after a feed gap (the wells' `hasBag`
  guard).
- At pitch 14 two rings never touch (each is 10 rows tall). In the paragraph, the 1 px offset
  leaves one empty row between neighbours.
- Reduced motion: no ring, as for the wells.
- Cost: 67 ms is easy to miss when the eye is on the game. A flash in the side of the eye draws
  the eye, but the panel then shows no lasting "new" mark. I keep one change signal for the whole
  panel rather than add a second, longer one to the quiet tier.

### The frame at the three target sizes (`full`, native px)

| Block | Thor 310×270 | 480 column 160×360 | Strip 660×130 |
|---|---|---|---|
| HUD | y 2–41 | left y 2–41, right y 44–83 | y 2–41, both ends |
| Gap | 9 | 9 | — |
| Clock | y 51–70, x 11–94 | y 93–112, x 8–91 | y 2–21, x 138–221 |
| `Tired` / gauge | y 58–65 / y 67–70, x 106 | y 100–107 / y 109–112, x 103 | y 9–16 / y 18–21, x 233 |
| Ruler, labels | y 75–82, y 85–92 | y 117–124, y 127–134 | y 26–33, y 36–43 |
| Gap | 9 | 9 | — |
| Window (k max) | y 102–206 (k = 3) | y 144–220 (k = 1) | y 2–106, x 390 |
| Quiet tier, first row | y 106, x 161 | y 229 (9 rows, to 348) | y 55 (5 rows, to 118) |
| Gap | 9 | — | — |
| Fusion tier | y 221, 231, 241, 251 (to 258) | the quiet tier's last row | finds column 2, row 3 |
| Bottom margin | 11 | 11 | 11 |

These numbers follow from polish4's even split (`spread`) with the new blocks. The Fusion tier
is a third flexible gap of the row form. The plan computes the frame. If polish4's final rule
differs by a row, the plan wins. A21 then checks the plan's numbers, not this table.

```
Thor, ideal (native; ×4 for screen px)
y  2  (dial) HP·98/150                                   ¤      1150  (portrait)
      ▐yellow▌▐red▌                                      Shrink
 41   BP·110/150                                         Day:  1 Mon
 51  ███ ███   Tired
     19:45     ▐███████▌|▐▌                             (Standby in standby only)
 75  ╞▓▓▓▓▓▓┼──┼──┼──┼──┼──╪──┼──┼──┼──┼──┼──╪──┼──┼──┼──┼─◉┼──╪▓▓▓▓▓▓▓╡   ▓ = night span
 85          6                 12                18           Night?
102  ┌════ITEMS════┐   Lumina:      ▮ Earth
     │ [▣][▣][ ]...│   ▮ Water      ▮ Fire
     │             │   ▮ Bincho              2
     │ Ol' Bread 4h00  ▮ Minku               1
     │ Milk      9h00  ▮ Figures             1
192  └═════════════┘
221 ☞Fusion: Mint Stun Hop Shrink Steel                        (Shrink pale, others quiet)
     (rows 231–258 kept black for up to 27 names)
```

```
480 column, ideal                 Strip, ideal (the day column, x 138–377)
 19:45 Tired                      19:45 Tired          (Standby)
       ▐██████▌|▐▌                      ▐████▌|▐▌
 ╞▓▓▓┼┼┼┼╪┼┼┼┼┼╪┼┼┼┼┼◉▓▓▓╡       ╞▓▓▓▓┼┼┼┼┼╪┼┼┼┼┼╪┼┼┼┼◉┼▓▓▓▓╡
      6     12   Night?                6     12     18     Night?
 ┌═══ITEMS═══┐                    Lumina:  ▮ Earth
 ...                              ▮ Water  ▮ Fire
 ▮ Figures            1           ▮ Bincho      2   ▮ Figures      1
   Fusion >           5           ▮ Minku       1     Fusion >     5
```

### Motion (additions to `DIRECTION.md`; every other row stays)

| Element | Kind | Trigger | Property | From → to | Start | Duration | Easing |
|---|---|---|---|---|---|---|---|
| Night span | — | none: a constant | — | — | — | — | — |
| Standby, enter | state | `scene` has been standby for 1000 ms | clock ink; the `Standby` word | `ink.pale` → `ink.quiet`; absent → shown | 1000 ms after the first standby line | cut | — |
| Standby, exit | state | the first field line | the same | back | 0 | cut | — |
| Quiet-tier change | answers a game event | a finds count, a scroll, the equipped scroll, or a learned skill changes | a 1 px `#f8f8f8` ring round the unit | absent → shown → absent | 0 | 2 frames (67 ms at 30 fps) | step |
| Arrival above other rows or names | answers a game event | a new category, scroll or name sorts before others | the later rows or names | old → new place | 0, the same frame as the ring | cut | — |
| Held skill | answers a game event | `fusion.active` changes | the hand's row; the pale name | old → new | 0 | cut | — |
| Fusion page, open (480, strip) | user | a tap on `Fusion >` | the lower region | items → names | 0 | cut | — |
| Fusion page, close | user or event | a tap; 10 s after it opened; a change in a well or the quiet tier | the lower region | names → items | 0 | cut | — |

Reduced motion (`MOTION = false`): no ring. The cuts and the 1 s standby hold stay: the hold
stops flicker; it is not motion.

### Copy (additions to §10)

| String | Where | Ink, face |
|---|---|---|
| `Night?` | the hour-label row, right-aligned to the ruler's end | `ink.quiet`, narrow |
| `Standby` | the clock line's free run (Thor, strip) | `ink.quiet`, narrow |
| `Fusion:` | the run-in label of the names (Thor tier; the 480 and strip page) | `ink.pale`, narrow |
| skill names | after `Fusion:`, in id order; the held one pale | `ink.quiet`, narrow |
| `Fusion`, `>`, the count | the count row (480, strip) | `ink.pale`, `ink.quiet` (narrow); gold (8 px face) |

The HUD's label is unchanged: `Fusion`, or the held name. Every one of the 27 names fits the
10-cell field: the longest is `Antidote` (8). `Rip-off` is 7.

### Effect on each §13 check

| # | Effect | Pass |
|---|---|---|
| A1 | none: every new mark is on the native grid | as before |
| A2 | no new colour: the span is `#181838`, the hand uses `#f80000`, `#f88800` and `#181838`, the ring is `#f8f8f8` | ≤ 64 colours, 0 undeclared, on `ideal-thor` **and** `standby-thor` |
| A3 | none: nothing new is blue | as before |
| A4 | none | as before |
| A5 | none beyond polish4 (`c298900`): at 3× the clock's cap is 18 over the text cap of 6 | ≥ 3.0× at every target size |
| A6 | as polish4 committed (`c298900`): the clock's blobs together ≥ 1× each HUD dial blob, and ≥ 2× the largest blob below the HUD band. New: the hand, the night span and the Fusion tier must not become that largest blob | as `c298900`. If it fails, report it to me with the numbers; do not grow the clock |
| A7, A8 | none | as before |
| A9 | the 480 and strip show the names on the Fusion page | exemption declared: the names are one tap away there. 0 other cases |
| A10 | **extended** | the frame keeps the 27-name rows; no subset of the names needs more; the stacked unit's rule `clockW + 11 + 49 ≤` the ruler; the `18` label gives way only on the 480; the `Fusion >` hit box ≥ 48 screen px; the page's region and rows; the Thor table above |
| A11 | **changed.** `Night?` (+1); `Fusion:` and the learned names (+1 + n) | `ideal-thor` (5 learned) ≤ 35 words. List each word. Report the count on `full-thor` with no limit |
| A12 | **extended** | ring: 2 cells (± 1) round exactly the changed unit, and nothing else lit; standby: the clock stays pale for 30 cells (± 1) after the first standby line, then turns quiet in one cell; exit in one cell; hand and page: single cuts. At rest, no other cell-to-cell change |
| A13 | the hand is a new sprite | on the contact sheet; §7's bar (outline, ≤ 16 colours, no partial alpha) |
| A14 | none | as before |
| A15, A20 | the new stress cases below are in the set | my review |
| A16 | the Fusion tier is in `full`; polish4's even-share clauses (`c298900`) stay | on `full`: empty rows ≤ 33 %; no empty run, and no bottom margin, longer than the plan's `share` + 1 (expected 10 on the Thor) |
| A17 | **reading changed** | the longest run *between two ink runs* of one text row: ≤ 48 Thor, ≤ 24 480, ≤ 102 strip. Expected: 11 on every clock line. The run after the last ink of the clock line is exempt: it is the left-aligned group's ragged end and the `Standby` slot, and the ruler under it closes the tier. No other row is exempt |
| A18 | new edges | the Fusion tier on x 11; `Night?` ends on the ruler's end (298, 151, 377); the stacked unit starts on clock end + 12. The hand is a pointer like the marker's overhang: it is blanked before the check |
| A19 | new marks | the night span is named by `Night?` (the word's row is within 14 of the span); the gauge by `Tired` on the row above (within 14); the hand by the held name on its row. The ring is not a mark at rest |
| A21 | new positions | every state, the standby stills and the take: the clock line's parts, the Fusion tier's first row (Thor), the `Fusion >` row's place (480, strip), the `Standby` word's place, and on an open page its first row on the window's top. 0 px |
| **A22** | **new: standby** | on `standby-*`: every clock pixel is an `ink.quiet` colour; `Standby` is at its place (Thor, strip); every pixel outside the clock and the word equals the live still at the same moment (0 differing px), so the blue is not touched |
| **A23** | **new: change signal** | on the take: every finds, scroll and skill change gives one ring of 2 cells (± 1) round its unit; a row or name that only moved gives none |
| **A24** | **new: night span** | `#181838` fills exactly the two ranges in the table of item 2, rows `r+2`–`r+5`; the ticks inside are `#404040`; the 6 h and 18 h ticks are `gold.0` on `#404040`; `Night?` ends on the ruler's end |

### Stress cases to add to §11 (render each at the three target sizes)

| Case | Thor | 480 column | Strip |
|---|---|---|---|
| Skills 0 | no tier (rows black); HUD `Fusion` | no row | no cell |
| Skills 1, held | `☞Fusion: Shrink`, pale | `Fusion > 1`; page: one name, hand | the same |
| Skills 1, none held | `Fusion: Shrink` quiet, no hand; HUD `Fusion` | `Fusion > 1` | the same |
| Skills 12 | 2 rows | `Fusion > 12`; page 5 rows | page 3 rows |
| Skills 27 | 4 rows, the gaps 9 | `Fusion > 27`; page 10 rows | page 5 rows |
| Held `Rip-off` | HUD `Rip-off` (7 cells); the hand on its row; not broken at `-` | page: the same | the same |
| Longest name `Antidote` (49 columns) on the first or last place of a line | wraps whole | the same at x 18–151 | the same |
| Names with marks: `B.O.`, `3-Way`, `D-kick` | not broken | the same | the same |
| Fusion page open | — | the window and finds hidden; the HUD and day unchanged | the quiet tier's box only |
| Page closes on an item event | — | it closes, and the well rings in the same frame | the same |
| Standby, after 1 s | quiet clock + `Standby` at x 166 | quiet clock only | quiet clock + `Standby` at x 293 |
| Standby for under 1 s | no change | no change | no change |
| Standby with no clock | `--:--` quiet + `Standby` | `--:--` | `--:--` + `Standby` |
| Time 05:45, 06:00, 18:00, 23:45 | the marker over the morning span, on each boundary tick, at the right end | the same | the same |
| Change rings | a count, a first scroll, an equipped change, a new skill in the middle of the list (later names shift, only it rings), three at once | the same; the `Fusion >` row rings | the same |

### Other documents

- `FEED.md`: `fusion.learned` is drawn again, as ids in the game's id order. `fusion.active`
  picks the pale name and the hand. `scene` is unchanged.
- `SCOPE-QUESTIONS.md` question 10: answered, a quiet list of names (Simon, 2026-12-10).
- `UI-DIRECTION.md` §9 "Held back": night shading and the skill list leave it. Round 1's rule
  "the hand nowhere" changes: the hand marks the held skill only. Cost: it is the game's menu
  cursor, and on the Thor nothing is selectable, so it can suggest a touch that does nothing.
  The standby dim stays out.
- The take (`mock/session.json`) needs: a learned skill in the middle of the list, a change of the
  held skill, a find count change on its own, and a standby of under 1 s.

### What must not be lost

The one grid, the single window, the words beside every mark and the frame that does not move.
The clock is now smaller by Simon's choice. Do not win the space back with boxes or rules. The
new parts are quiet ink on black, and the only new colour use is the night's darker well.

## Round 5 (direction review)

Reviewer: direction. Date: 2026-12-10. Commits reviewed: `cf48aeb..f3ef077` (polish4's round-5
build `4b6daa5` and its handoff). This section is the newer instruction. Where it disagrees with
the round-5 spec, follow this section.

What I looked at, as copies under `~/.cache/r5rev/` (the read tool can return stale images):

- All 52 files in `docs/mockup/`: the 35 state stills at the three target sizes (with
  `skills12-*`, `sbnoclock-*`, `standby-*` and the four `page*` stills), `ideal-tiny`, the 13
  filmstrips, `take-1240x1080.mp4` (a 12-frame overview at 1 frame per 4 s, and 10 fps of the
  Fusion tier from 29.3 s to 30.5 s: the held-skill change), and `reduced-1240x1080.mp4` (4
  frames). The gif holds the same frames as the mp4; I did not read it again.
- Native samples of the Fusion tier (Thor, S = 4) and the `Fusion >` row (480 column, S = 3).
- The font sheets `font-pale-n.png` and `font-quiet-n.png`, `view/logic.js` (`drawStatic`),
  `tests/capture.py` (`stills`, `CLICK`), `tests/check-look.py` (`a17`).
- `node` on `inspect()` for the strip page (`full` and `skills12`, `fusion = true`).
- ImageMagick `compare -metric AE` on the page stills against their closed twins.

Nothing was seen on the Thor.

### Verdict

| Check | Result |
|---|---|
| A15 | **Pass.** I put my name on `ideal-thor`. The eye lands on `19:45`, then `Tired` beside it, then the ruler, then the window. The clock line is one group now: 11 empty columns between the clock and the unit. The night span reads as a darker well at both ends of the ruler, and `Night?` names it. The Fusion tier is quiet ink on x 11. Every new part is ink on black; no box and no rule came back. The held name is quiet enough to stay out of the way and bright enough to find (ruling 1). |
| A20 | **Fails on two stills.** `page12-strip` and `page27-strip` show the closed strip, not the page (finding 1). Every other §11 case and every round-5 case passes at the three target sizes (table below). |

### Ruling 1: the held skill in the brighter ink alone (no hand)

**It passes. No change.**

| Evidence | What I saw |
|---|---|
| The ink | `ink.pale` is a gradient: of its 1004 ink pixels in the narrow face, 268 are `#f0f0f8`, 366 are `#b8b8e0` and 370 are `#7878b8`. `ink.quiet` is flat `#7878b8`. The pale name is brighter in its top two thirds. Its mean ink level is about 175 against 120 (my estimate from those counts) |
| `ideal-thor` at 1:1 | `Shrink` is a little brighter than `Mint`, `Stun`, `Hop` and `Steel`. The difference is small, because the bottom rows of both inks are the same colour |
| `ideal-thor` at 50 % (filtered) | `Shrink` reads clearly whiter than its neighbours, the same as `Fusion:`. The eye averages the gradient in the same way at arm's length (inferred). The same is true of `Rip-off` (`skills12-thor`) and `Antidote` (`full-thor`) at 50 % |
| `page27-beside` at 1:1 | `Antidote` (line 2) is the second-brightest word on the page after `Fusion:`. It is easy to find |
| The take, 29.3–30.5 s | The bright word moves from `Shrink` to `Stun` in one cut, and the HUD label changes in the same cut. In the h264 at half size, the change can be seen |
| No skill held (`nobag-thor`) | 8 `#f0f0f8` px in the tier, all in `Fusion:`. The list has no bright name, and the HUD says `Fusion` |

Why quiet is right here: the HUD names the held skill in the game's own blue label about 195 native
rows above the tier, on every form. The paragraph's job is the *learned* set. The pale name is a
link to the HUD, not the primary signal. It also uses the `Lumina:` grammar: the label and the
item in use are pale, the others are quiet.

**If the photo on the Thor shows that it is too quiet** (the next on-device step), this is the fix,
with no cursor: draw the held name in the HUD's own label face (`font-blue`, the face of `Shrink`
in the HUD), narrow cells, at the same place. The same face then means the same thing in both
places. Cost: the blue share rises a little on the Thor (one name; my estimate is under 0.1 %). The `Lumina:` grammar
then has two marks for "in use" (pale for the scroll, blue for the skill). A3 and A2 need a
re-run. Do not use a flat `#f0f0f8` face: it would be the brightest text on the panel and would
compete with the clock.

### Ruling 2: `>` alone does not tell the player that the row can be tapped

**It fails. Fix it (finding 2).**

- Nothing else on the panel can be tapped at the 480 and strip sizes. The player has no reason to
  try a touch.
- The `>` sits next to the word, not at the end of the row. On the 480 column, `Fusion` is
  x 19–55, `>` is x 61–67, and the count is x 145–151: 77 empty columns between `>` and the count.
  So the row reads "Fusion, pointing at 5", a leader to the value, not "this opens".
- The `>` is in `ink.quiet`, the weakest ink in the row. The word is in the finds column without
  an icon, so the row first reads as one more find category.
- Shipped touch lists (iOS Settings, Android settings) put the chevron at the trailing edge,
  after the value: `Wi-Fi   Home >`. That position is the learned "opens a page" signal. I did not
  search Mobbin in this run (no tool here); this is from memory of the platforms (opinion).

Even with the fix, a single glyph does not guarantee that a player finds the page. The names are
in the game's own menu too, so the loss is small if the player never taps.

### Departures (HANDOFF-polish4.md, round 5)

| # | Departure | Ruling |
|---|---|---|
| 1 | No hand; the held name in `ink.pale` only | **Accepted** (the parent's override). Ruling 1. The §9 note in my spec ("the hand marks the held skill only") is void; "the hand nowhere" from round 1 stands |
| 2 | The floor rises: 200 high 255 → 591; 260 high 204 → 255; 160 high without the HUD 244 → 342 | **Accepted** (the parent ruled option A). Cost: a panel 200 high now needs 591 wide for the full form. No target size is affected. I did not check the FLOOR table against pixels |
| 3 | Thor row form: the names go behind a `Fusion >` row where the tier does not fit | **Accepted.** This is the ladder's overflow step. No capability leaves |
| 4 | Off the target sizes, the margin may be `share` + (flexible gaps − 1) | **Accepted.** At the three target sizes the margin keeps `share` + 1 |
| 5 | `Antidote` at a line's first or last place: unreachable on the Thor | **Accepted.** The reasoning holds: with every earlier name learned, line 1 ends at x 230, and the 58 columns left take any name. 480 and strip: `page27-beside` shows it at the end of line 2. The strip still does not show it (finding 1) |
| 6 | Transient cases (standby under 1 s, page close on an item event, rings at 480 and strip) as tick tests and filmstrips, not stills | **Accepted.** `strip-standby-short` shows no change in 0.8 s; `strip-ring` and `strip-skill` show a 3-cell ring round exactly the unit |
| 7 | Times 05:45, 06:00, 18:00 folded into `skills12`, `nobag`, `tired70` | **Accepted.** Seen: the marker over the morning span at 05:45, on the 6 h tick at 06:00, on the 18 h tick at 18:00 (on the 480 column, where `18` gives way, the marker and the span edge carry the hour) |
| 8 | The `Fusion >` row's place not measured on pixels | **Rejected.** Finding 1 shows why: a check that reads the plan, not the pixels, passed a page that was never drawn. Measure the row's first ink (word and count) on the stills against the plan's row, in every state that has the row |
| 9 | `SCOPE-QUESTIONS` date 2026-12-09 | **Accepted.** My date was wrong |
| 10 | `capture.py` settle bug fixed | **Accepted.** One more capture bug remains (finding 1) |

### Reading of A17 (HANDOFF-polish4.md)

**Accepted.** `a17()` reads the longest empty run between the first and last ink of each text
row, which is the spec's reading: the run after the last ink is exempt. Treating the Fusion tier
as one band is right: its lines are one paragraph, and the 6-column word gap is far under every
limit. Measured by the check: clock line 11 at every size; the worst rows are Thor 18, 480 20 and
strip 38, all under their limits (48, 24, 102).

### Findings, ranked

**1. P1 (blocks A20). The strip page was never rendered.** `page12-strip`, `page27-strip`.

- Evidence: `compare -metric AE` gives 0 differing pixels between `page12-strip` and
  `skills12-strip`, and between `page27-strip` and `full-strip`. `page12-beside` differs from
  `skills12-beside` in 117685 px, as it should. The logic draws the strip page: `inspect()` with
  `fusion = true` at 1320×260 puts `Fusion:` and the names in the box x 138, y 55, 240×64, 5
  lines from y 55 to y 95 for `full`.
- Cause (inferred from `tests/capture.py`): `stills()` groups cases by (session, second, extra,
  settle, click), so `page27-beside` and `page27-strip` share one companion process. The first
  tap opens the page at 480×1080. The window is then resized to 1320×260 with the page still
  open, and the second tap lands on the open page's `close` target. The still shows the closed
  strip.
- A21's handoff line "the open page's first row on the page's top, 144 and 55" is true on the
  strip only because the closed quiet tier's first row is also y 55. It proves nothing there.
- Fix: put the size in the group key when a case has a click (or send `page close` before each
  tap). Render the two strip page stills again. Add to A21: inside the page box, each `page*`
  still differs from its closed twin, and the box holds `Fusion:` in `ink.pale` on its first row
  (strip: y 55, x 138; 480: y 144, x 8).
- Then show me `page27-strip`: `Antidote` must end line 1 of the strip page (departure 5).

**2. P2. Put the chevron at the end of the `Fusion >` row.** `ideal-beside`, `ideal-strip`, and every
state with the row.

- Change: the row is `Fusion`, then the count, then `>`. The `>` is right-aligned: its last
  outline column on the finds column's end (480: x 151; strip: x 377). The count is right-aligned
  with its last outline column 7 columns before the `>`'s first outline column (6 empty columns).
  With the narrow `>` (right 5 in `font.json`), expect the `>` on x 146–151 and the count ending
  on x 139 (480); the `>` on x 372–377 and the count ending on x 365 (strip). The plan wins if a
  column differs.
- Ink: `Fusion` stays `ink.pale`; the count stays gold; the `>` goes from `ink.quiet` to
  `ink.pale`. The pale `>` is the brightest mark at the row's end, where the thumb goes.
- The tap target does not change: the whole row, at least 48 screen px tall.
- Copy: no new words.
- Checks: A18 gets one exemption: the `Fusion >` row's count ends on its own column (x 139 /
  x 365), not on the counts' column. The row is a control, not a find, and its different end says
  so. A19: `>` is named by `Fusion` on its row. A11: no change.
- Cost: the counts no longer share one right edge on these two sizes; the Fusion count stands
  7 columns in. The player compares find counts, not the skill count with them, so I accept it.
  A single chevron still does not promise discovery (ruling 2).
- Rejected: a frame round the row (it would look like the change ring, which means "changed"),
  a filled box (round 5: do not win space back with boxes), the hand (the parent's override).

**3. P3. `DIRECTION.md` motion table, row "Standby".** It says "frozen; no change after the entry
frame". Since round 5, the clock turns quiet and `Standby` shows after 1 s. Change the row to
"frozen for 1 s, then the clock quiet and `Standby` in one cut (see the round-5 rows)". The
`strip-standby` filmstrip (43.8–44.6 s) ends before the 1 s hold, so it now shows the same thing
as `strip-standby-short`. Either extend it to 45.4 s or drop it in favour of
`strip-standby-enter`.

**4. P3. The Fusion tier floats on the Thor in early states.** `ideal-thor`, the take from 1 s to
20 s. With 1–6 names the tier is one line with 28 black rows above it (window bottom y 192 in
`ideal`, tier y 221) and 41 below. This is the price of the 27-name room and the frame that does
not move, which I chose in the spec. **No change.** I record it so that Simon hears it from us
first: the black under the window in `ideal-thor` is the room for the names still to come.

### Stress set, every case at each target size (A20)

| Case | Still | Thor | 480 column | Strip |
|---|---|---|---|---|
| §11 cases from round 4 | the same stills | ✓ (frame, clock line, ruler, window and quiet tier as before) | ✓ | ✓ |
| Skills 0 | `noclock-*`, `tired70-*`, `empty-*` | no tier, rows black; HUD `Fusion` ✓ | no row ✓ | no cell ✓ |
| Skills 1, held | `one-*` | `Fusion: Shrink`, `Shrink` pale ✓ | `Fusion > 1` ✓ | ✓ |
| Skills 1, none held | `nobag-*` | `Shrink` quiet; HUD `Fusion` ✓ | `Fusion > 1` ✓ | ✓ |
| Skills 12 | `skills12-*`, `page12-*` | 2 lines; `Rip-off` pale, not broken ✓ | `Fusion > 12`; page 4 lines ✓ | `Fusion > 12` ✓; **page not rendered** ✗ |
| Skills 27 | `full-*`, `page27-*` | 4 lines, `Antidote` pale; gaps 9 ✓ | `Fusion > 27`; page 9 lines, `Antidote` ends line 2 ✓ | `Fusion > 27` ✓; **page not rendered** ✗ |
| `B.O.`, `3-Way`, `D-kick` | `skills12-*`, `full-*` | not broken ✓ | ✓ | ✓ (closed) |
| Fusion page open | `page*-*` | — | window and finds hidden; HUD and day unchanged ✓ | ✗ (finding 1) |
| Standby after 1 s | `standby-*` | quiet clock + `Standby` at x 166 ✓ | quiet clock only ✓ | quiet clock + `Standby` at x 293 ✓ |
| Standby under 1 s | `strip-standby-short` | no change ✓ | (tick test) | (tick test) |
| Standby, no clock | `sbnoclock-*` | `--:--` quiet + `Standby` ✓ | `--:--` ✓ | `--:--` + `Standby` ✓ |
| Times 05:45, 06:00, 18:00, 23:45 | `skills12`, `nobag`, `tired70`, `one` | ✓ | ✓ (`18` gives way; the marker sits on the span edge) | ✓ |
| Night span, `Night?` | every state | ✓ | ✓ | ✓ |
| Change rings | `strip-ring`, `strip-skill`, the take | a count; `Stun` in the middle: only it rings, 3 cells ✓ | (tick test) | (tick test) |
| Reduced motion | `reduced-1240x1080.mp4` | no ring; standby and cuts as specified ✓ | | |

### What must not be lost

The one grid, the single window, the words beside every mark and the frame that does not move.
The held skill stays a quiet link to the HUD, not a cursor. Fix the strip page capture first; it
is the only thing between this build and Simon.

## Round 5b (A20 re-check)

Reviewer: direction. Date: 2026-12-10. Commits reviewed: `be8fec8..260275e` (fixes in `98989ac`).
Scope: only what changed. The 36 stills in `docs/mockup/` that are not 1240×1080 (every `-beside`
and `-strip` state, with `page12-*` and `page27-*`) and `strip-standby`. I read copies under
`~/.cache/r5b-*/`, not the repo paths. Nothing was seen on the Thor.

### Verdict

| Check | Result |
|---|---|
| A20 | **Pass.** The strip page is in the pixels, and every §11 and round-5 case now passes at the three target sizes. |
| A15 | Pass stands (round 5). Nothing on the Thor changed. |

### What I checked

| Item | Still | What I saw | Result |
|---|---|---|---|
| Fix 1: strip page, 27 names | `page27-strip` | The page replaces the quiet tier. `Fusion:` pale on the tier's first row; 5 lines; `Antidote` pale and last on line 1 (departure 5). Window, HUD and day line unchanged. The longest line (`Rip-off … Acid`) stops before the `Night?` column's end | ✓ |
| Fix 1: strip page, 12 names | `page12-strip` | 3 lines; `Rip-off` pale, not broken; `3-Way` and `B.O.` not broken | ✓ |
| Fix 1: the page differs from its closed twin | `page12-strip` / `skills12-strip`, `page27-strip` / `full-strip` | `compare -metric AE` on screen px: 15153 and 29000 (was 0 and 0). At 2x that is 3788 and about 7250 native, as the handoff says | ✓ |
| Fix 2: chevron at the row's end | `ideal-*`, `one-*`, `nobag-*`, `skills12-*`, `full-*`, `standby-*`, `sbnoclock-*` | `Fusion`, gold count, 6 empty columns, then `>` in `ink.pale` on the finds column's end, on both sizes. The `>` is the brightest mark at the row's end. The row now reads "opens", not "Fusion points at 5" | ✓ |
| Fix 2: no row with 0 skills | `noclock-*`, `tired70-*`, `empty-*` | no row, no stray `>` | ✓ |
| 480 page | `page12-beside`, `page27-beside` | as in round 5; `Antidote` ends line 2 | ✓ |
| Fix 3: standby past the hold | `strip-standby` (48 cells) | 36 cells with the bright clock and no word, then the clock quiet and `Standby` in one cut; the last 12 cells hold. Nothing else moves | ✓ |
| Frame | every `-beside` and `-strip` still | clock top, ruler, window top and the quiet tier's first row on the same rows in every state | ✓ |

### Stress set, the cells that changed (A20)

| Case | Thor | 480 column | Strip |
|---|---|---|---|
| Skills 12 | ✓ (unchanged) | `Fusion 12 >`; page 4 lines ✓ | `Fusion 12 >` ✓; page 3 lines ✓ |
| Skills 27 | ✓ (unchanged) | `Fusion 27 >`; page 9 lines, `Antidote` ends line 2 ✓ | `Fusion 27 >` ✓; page 5 lines, `Antidote` ends line 1 ✓ |
| Fusion page open | — | ✓ | window and HUD unchanged; finds hidden ✓ |
| Standby after 1 s | ✓ | ✓ | ✓ (`strip-standby` now shows the cut) |

Every other cell is as in the round 5 table.

### Findings (none blocks)

1. **P3. The open page shows no way back.** `page12-*`, `page27-*`. No mark on the page says
   that a tap closes it. The page also closes by itself on an item event (departure 6), so a
   player cannot get stuck. No change now. If the Thor photo shows that players tap and wait,
   add a pale `<` before `Fusion:` on the page's first row (480: x 8, the label moves 12 px right;
   strip: x 138, the same). Cost: one more glyph, and the first line of the page loses 12 px, so
   one name can move to the next line.
2. **P3 (round 5 finding 4, unchanged).** The Fusion tier floats on the Thor in early states.
   No change.

### What must not be lost

The same as round 5. The build is ready for the Thor photo; the held-skill ink (ruling 1) is
the first thing to look at there.
