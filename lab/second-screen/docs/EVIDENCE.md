# Game evidence for the second screen (truth stage, 2026-12-10)

Every picture named here is on unzen under `~/build/musashi-truth/evidence/` and nowhere else.
Words come from OCR (tesseract) and coarse luminance sketches made on unzen; no picture left unzen.
Build: nitoryu fc0bb86, psxrecomp 578bd3b, `PSX_DEBUG_TOOLS=ON` (see ADDRESSES.md).

## Summary

| UI-DIRECTION §14 item | Finding | Status |
|---|---|---|
| HUD clock readout | Not on the forest HUD. The lower-right block shows Drans, `Fusion` and `Day: 1 Mon` only. The game clock is stopped in the forest (8:30 the whole run), so the HUD may show the time only once the clock runs | unknown for running time |
| HUD tiredness readout | Not on the forest HUD (no gauge or number found); tiredness reads 0 the whole run | unknown |
| Night hours | The clock never moved in any reached state (forest 8:30; attract demos 0:00 and 8:30) | unknown |
| 15-minute clock steps | The clock never moved | unknown |
| Pause-menu pages | In the forest, Start opens one box only: CONFIG, a list of settings rows with left/right option arrows (one row reads `Sound`). No Items, Sword, Level or Fusion page opens there. The full sub-menu (castle hub) was not reached | partly known; learned-Fusion list unknown |
| Portrait states | Only the normal portrait was seen (round face, right end of the lower-right block). Sleepy, asleep and poisoned were not reached | unknown |
| HP drop and flash (§14.4), window fill (§14.5), BP below max colour (§14.6) | Not captured (no frame-rate video). BP below max does occur in play (Simon's state: `BP: 138/150`), but the empty part's colour was not isolated | unknown |

## HUD in field play (tutorial forest)

Pictures: `20261210-152948-live/hud1.png` (HP 120/150), `20261210-152522-survey/forest-end.png`,
`20261210-160314-scenes/field-first.png`.

- Lower left, beside an emblem: two text lines, `HP: 120/150` and `BP: 150/150` (label, colon, now,
  slash, max). The values match `0x80078EB4`/`0x80078EB2` and `0x80078EB8`/`0x80078EB6`.
- Lower right, one block: an icon and `1000` (Drans; RAM holds 100), the label `Fusion` (no skill held),
  `Day: 1 Mon`, and a round portrait of Musashi at the right end.
- No digits for the time and no tiredness readout anywhere on the forest HUD.
- The 4:3 picture spans x 240–1680 at 1920×1080; the HUD text sits at y 900–1030.

## Scenes and the values that separate them

From a cold boot to the first control, sampled about every 6 frames (`20261210-160314-scenes/`:
`scenes.jsonl`, `events.txt`, pictures `t1-title`, `t2-title-menu`, `story-01`…`story-11`,
`field-first`, `config-open`, `config-closed`), plus a 16,000-frame idle title
(`20261210-160850-demo/fields.jsonl`, pictures `d10`…`d400`).

| What is on screen | gameMode `0x800B99DE` | control `0x800B9A17` | Start box `0x800B9A13` |
|---|---|---|---|
| boot, BIOS, logos | 0, 1, 2 | 0 | 0 |
| title, START menu | 5, 6 (3 once) | 0 | 0 |
| new-game load (black) | 10 | 0 | 0 |
| opening story (loc 0x3005), forest story dialog ("What th…", story-09) | 11 | **0** | 0 |
| tutorial hint dialog (`ASSIMILATION`, asm-hint) | 11 | **0** | 0 |
| field play, HUD on | 11 | **1** | 0 |
| CONFIG box open | 11 | 1 | **1** |
| attract demo and its NOW LOADING (d170) | 15, then 16 | — | — |

- Attract demos fill the player block with demo saves: HP 250/250, BP 250, Drans 1550, a scroll bit,
  technique bits, areas 0x301C, 0x303B, 0x302D, 0x3050. A reader must refuse mode 16.
- HP 0 in the tutorial forest does not show a game-over screen: Musashi respawns at the forest start
  with full HP, mode stays 11 (`dead.png`, `after-death.png`). A real game over was not reached.
- Not reached: sleeping, area loading inside play, a full-screen cutscene after the opening.

## Tutorial facts (forest, area 0x3008)

- The forest path runs along +Z. A stream at Z ≈ −3040 needs a running jump from the edge; a fall
  costs 15 HP and puts Musashi back on the bank.
- At (64, −770, 1618) a story dialog stops the player: "Shoot! It's too far to jump." / "Hey I know!
  I'll use Fusion to get his abilities!" Then a hint box, `- ASSIMILATION -`: "Hold the R1 button
  until the speed gauge is full," "Then press the [□] button to throw Fusion. When it [hits] … button
  until the Assimilation Gauge is full." "When it's full, you'll receive the ability." "If you don't
  fill it up in time, you will still ob[tain] …" "Now, do a test run!" (OCR read the throw button's
  glyph as "O". In this build only Square started the throw, so the glyph is probably □: inferred.) Pictures `m3`, `m4`, `q1`…`q5`, `stuck3`.
- The throw never hit the tutorial enemy in 30+ scripted tries, so no skill was assimilated.

## Simon's device save state

- `saves/from-thor-20261210-0935/scph1001/state_80010000_quick.pst` (device build `bfm-engine-0-unstable-2026-12-09`)
  loads in this build. It is in the tutorial forest too: area 0x3008, position Z −299 (behind this
  run's farthest point, Z 1618), HP 140/150, BP 138/150, Drans 1950, Day 1 Mon, clock 8:30 and
  stopped, empty bag, tiredness 0. So it does not reach any new field.
- It gives one §14 item: BP below its maximum happens in normal play (HUD `BP: 138/150`). The
  colour of the gauge's empty part is still not settled; a crop comparison against a full-BP picture
  (`20261210-163718-live/thor1.png` vs `20261210-152948-live/hud1.png`) mixes the HP change and a
  different background, so it proves nothing.
- From it the scripted play reached Z 197 and stalled (`saves/thor-adv`, `saves/thor-base`).

## How far the run got

- About 2 h 40 min of scripted play from the `forest-start` test save, steered by the player position
  in RAM. Reached: across the stream, up the forest to the assimilation tutorial (Z 1618). Not
  reached: the end of the forest, the Spiral Tower, the Steam Knight fight, the castle hub, Grillin'
  Village. So no clock, sleep, shop, food, Bincho, Minku, figure, scroll or skill event happened.
- The next stage that needs these fields needs a save at the castle hub or later. Opinion: a person
  playing to the hub and saving there is faster than more blind scripting.

## Test saves made (unzen, `~/build/musashi-truth/saves/`)

Recomp savestates (`.pst` + `.slot` + reference `.png`), all build fc0bb86: `forest-hit` (HP 120),
`forest-2` (forest start), `forest-pit` (before the stream), `forest-across` (at the stream bank,
not across), `adv` (top of the forest at the assimilation dialog), `asm-hint` (hint box shown),
`asm-ready` (hint closed, ready to throw), `thor-quick` (Simon's device state, copied into slot 8),
`thor-base`, `thor-adv` (from it). No game-own memory-card save was made (no save point in
reach).
