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
