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
