# Direction brief: Brave Fencer Musashi second screen (mock-up, 2026-12-09)

Status: mock-up before scoping. The feed is invented, the art and font are placeholders, and
the content list is unchecked against the game. Polish waits for the scope answers
([SCOPE-QUESTIONS.md](SCOPE-QUESTIONS.md)).

## Mode and subject

**Product mode.** The game is the design system. The baseline is the field HUD and the CONFIG
menu box in the reference captures (`/tmp/musashi-evidence/` on zao: `g1-first-control.png`,
`menu-config.png`; colours sampled 2026-12-09, [DIRECTION.md](DIRECTION.md)). Boldness goes
into what each element encodes, not into a new look.

- **Audience:** Simon, playing the recomp; the companion sits below or beside the game.
- **Primary job:** hold the HUD when the game's own HUD is hidden, and add the state the game
  keeps but shows only in menus or not at all (time of day, tiredness, spoil timers, finds).
- **Target:** the AYN Thor bottom panel, 1240×1080 (assumed; the size is the first case of
  the Dread lab's size matrix). The same `plan(w, h)` lays out a phone and a strip.

## Tokens (all from the captures unless marked)

| Role | Value | Source |
|---|---|---|
| HP bar | `#f8d800`, red end `#f82000` after a hit | HUD; menu-config shows the red end at 140/150 |
| BP bar | `#00f850` | HUD |
| Bar track | `#404040` | the vertical gauge's empty track; the HUD bars have none on the scene |
| HUD text | gradient `#f0f0f8 → #b8b8e0 → #7878b8`, outline `#181838` | "HP·150/150", money |
| BP text | gradient `#f8f830 → #98f830 → #30e030` | "BP·150/150" |
| Fusion text | gradient `#f8f8f8 → #b8d8f8 → #6098f8`, outline `#001898` | "Fusion" |
| Day text | gradient `#f8f878 → #f8e030` | "Day: 1 Mon" |
| Gold dials | `#181000 #403008 #503810 #705010 #988020 #c09828 #e8d038 #f8f048` | both dials |
| Menu box | rim `#f8f8f8`, inner rim `#b3badd`, fill `#00045c → #0004cd` top to bottom, title bar `#0008c0 → #0000b0` | CONFIG |
| Cursor | red pointing hand | CONFIG |
| Font | Press Start 2P (OFL), 8 px grid, whole multiples only | **placeholder** for the game's font |
| Night, sleep, spoil colours | `#000000`, `#b8b8e0`, `#f88800` | **placeholder**: the game shows none of these here |

The saturated menu blue is the game's own and stays; it is used only where the game uses it
(boxes), never as an accent. Simon reads saturated blue as corporate in his own apps; here it
is the game's vernacular. That is a judgement to confirm with him (question 6).

## Layout concept

`plan(w, h)` in `view/logic.js` is the only layout decision; `tests/test-plan.js` proves
its invariants at 11 sizes (all inside the window, nothing overlaps, every panel reachable,
pure).

```
Thor 1240×1080 (row HUD)           480×1080 beside the game (stack)   1320×260 strip (column)
┌─────────────────────────────┐    ┌──────────────┐                    ┌──────┬────┬────┬────┬────┐
│(o) HP·98/150   $ 1150   (☺)│    │(o) HP·98/150 │                    │(o)HP │TIME│FUS │BAG │FND │
│    ▬▬▬▬       Shrink       │    │    BP·…      │                    │(☺)$  │    │    │    │    │
│    BP·110/150 Day: 1 Mon   │    │  $ 1150  (☺) │                    └──────┴────┴────┴────┴────┘
├──────────────┬──────────────┤    ├──────────────┤
│ TIME         │ FUSION       │    │ TIME         │
├──────────────┼──────────────┤    │ FUSION       │
│ BAG          │ FOUND        │    │ BAG          │
└──────────────┴──────────────┘    │ FOUND        │
                                   └──────────────┘
```

- The HUD keeps the game's shape: the left dial and the HP/BP block, and the money, Fusion,
  day and portrait block on the right. On the Thor it sits on the top edge, next to the game
  screen's bottom edge where the HUD was.
- HUD font F is the largest step that fits (row before stack). It drops one step (no more)
  when that lets every panel show without tabs.
- Panels: two columns when 14 characters fit per panel; four in a strip; one column when
  narrow. When they cannot all fit, a tab bar (one row, or 2×2 when labels would cut) shows
  one panel. The tab follows the newest change unless the player tapped one in the last 20 s.
- Left aligned throughout; numbers right aligned in their field, as in the HUD.

## Eye flow

| Screen | First | Then | Then | Quiet | Primary action |
|---|---|---|---|---|---|
| Thor, play | HP/BP numbers and bars (the HUD's own weight) | portrait and the Fusion name | TIME strip | BAG and FOUND (change rarely; they glint when they do) | none: it informs; tabs only when tabbed |
| Standby (sleep, load) | all dimmed to 40 % | | | everything | none |
| No game | black | | | | none |

## Encodings

| Visual | Encodes | Word kept |
|---|---|---|
| HP and BP bars | the share of the maximum; the red end is the last hit | "HP·98/150" |
| Portrait eyes | tiredness: open, half, closed (placeholder face, not Musashi) | the Sleep bar names it |
| Day strip | the 24 h day: night spans dark, the white mark is now | the clock "14:08" and the sun or moon |
| Sleep bar | tiredness 0–1 | "Sleep" |
| Red hand | the active Fusion skill (the game's menu cursor) | the skill name, in the Fusion blue |
| Food icon tone | spoil stage | "Stale"/"Fresh" when wide; "Spoiled" in orange |
| Time to the next stage | game time | "4h00 left" or "4h00" when narrow |
| Scroll icons | which scrolls are found, one icon each | "Scrolls" |
| Panel rim glint (gold, 0.9 s) | this panel just changed | the changed row itself |

## Held back

- **Totals** ("2/37 Bincho", empty skill slots, missing scrolls): they reveal what is not yet
  found. Counts show only what is found.
- **The vertical gold gauge above the left dial:** the HUD has it, but its meaning is unknown;
  nothing is drawn until the research or the game files settle it.
- **A week row (Mon–Sun):** the HUD's "Day: 1 Mon" already carries the weekday.
- **The day line in TIME:** removed after the first render; it repeated the HUD.
- **An area map:** no evidence yet that the game has a map screen to copy (question 5).
- **Night countdown ("dark in 3h52"):** the night hours are a placeholder; a countdown would
  state a guess as a fact.

## Reference

No companion page exists that Simon has approved. The reference is the game's own HUD and
CONFIG box; every render was judged against those two captures and the eye-flow table.

## Text budget

Words visible at rest on the Thor still (`ideal-thor`), counted by hand: 29 (HUD 7, TIME 2, FUSION 3,
BAG 6, FOUND 7, titles 4).

## Stress set (rendered, `tests/capture.py stills`)

| Case | Result |
|---|---|
| blank (no game) | black, as Dread |
| standby | everything at 40 % |
| empty lists, zeros | "None yet", "No food", "×0", "Scrolls none" |
| many (11 skills, 5 foods, 5 scrolls) | skills flow into columns; "+N more" cell when cut; foods "+N more"; scroll icons wrap to their own line when narrow |
| long name | the HUD Fusion label and food names end in "…" |
| extreme numbers (9999 HP, 99999999 money, BP −5) | fit; the bar clamps |

## Defects fixed in this round

1. A Slint element without `y` was centred: "Bincho" drew at the bottom of FOUND.
2. Bars had no visible track on black: 98/150 did not read as a share.
3. Night spans had the box's own colour and were invisible.
4. TIME repeated the HUD's day line (rule 7) and cut it short in the strip.
5. The 1320×260 strip used tabs with width to spare; the HUD now drops one step instead.
6. 11 skills and 5 foods were cut with no sign; long food names overlapped their times;
   scroll icons overlapped their label in the strip; tab labels cut to "FUS…" at 180 px.

## Still open in the look

- The boxes are large and mostly empty at 1240×1080 with this early-game content. Whether to
  fill them (bigger type, skills as a tile grid) or give the space to something else (a
  map, if the game has one) depends on scope.
- At 1240×1080 BAG shows the stage (Stale) by icon tone only; the 480 px column prints the word. Decide after question 5.
- The glint is quiet (a 2 px rim). Raise it only if Simon misses changes.
- 8 px text at 400×300 and 1320×140 is legible on a desktop render but unproven on a panel.
