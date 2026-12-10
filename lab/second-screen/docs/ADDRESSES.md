# RAM addresses behind the feed (truth stage, 2026-12-10)

**Status: stopped by the stop rule.** 6 of the 21 RAM-backed feed fields moved as expected in this
build; 6 more read the expected value but were never seen to move; 9 are not verified or not found.
The cause: every state this run reached (the opening, the tutorial forest, the title's attract demos)
has the game clock stopped, an empty bag and no collectibles. The castle hub and Grillin' Village
were not reached in the time box (see EVIDENCE.md, "How far the run got").

## Build and method

- Build: `recompithecus/nitoryu` fc0bb86 (= 52ca4d6, the base of `lab/second-screen`, plus docs only),
  psxrecomp 578bd3b, `-DPSX_DEBUG_TOOLS=ON`, Release, built on unzen in
  `~/build/musashi-truth/work/stage.6E7dEb` (CMake cache: `PSX_DEBUG_TOOLS:BOOL=ON`).
- Device build (Simon's Thor, not read live here): `/nix/store/2dhs79sks78c7qlbv3hg8myxqrk7g3j3-bfm-engine-0-unstable-2026-12-09/libexec/Brave_Fencer_Musashi_Recompiled`.
  Its quick save state (written 08:39 on the device, copied to unzen as
  `saves/from-thor-20261210-0935/scph1001/state_80010000_quick.pst`, sha256 `2f75392f…36af3c5`)
  has the same `BXSP` header (version 0x11) as this build's states and loads in this build (receipt
  `last_ok 1`). The addresses are the game's (PS1 RAM), so they hold on both builds; this was not
  read on the device.
- Reads: the debug TCP server's `read_ram` only (`tools/truth/ram.py`, `tools/truth/drive.py`).
  No `write_ram` was sent. Input went only to this stage's own headless runs.
- PS1 addresses hold in the recomp: `read_ram 0x80072DFC` returns `BASLUS-00726MUSASHI`, the game's
  own product string at the address BFM-decomp gives (EXE `.data`). A 2 MB `read_ram 0x80000000` is
  one reply.
- "Play" below is this stage's own scripted play from the `forest-start` test save. "Demo" is the
  title's attract mode (gameMode 16): the game engine replays a later save, so its values are real
  game state, but no player is in control.
- Every field below that needs a later area can only be verified from Simon's own play, in the
  Device stage: his device save state is in the tutorial forest too (he is early in the game).
- Levels: **verified** = moved as expected across a known event; **partial** = reads the value the
  HUD shows, or changes between states, but never moved inside one state; **not verified** = no
  event reached; **not found** = no address.

## Fields

| Feed field | Address | Size | Meaning | Verification (event: before → after) | Level |
|---|---|---|---|---|---|
| `scene` (in game) | `0x800B99DE` | u8 | game mode. 0 boot, 1, 2 (intro logos, sub-step in `0x800B99E4` 1→6), 3 and 5 (title fade), 6 title and its START menu, 10 new-game load, **11 in game**, 15 attract-demo setup, 16 attract demo (also its NOW LOADING) | cold boot to field, sampled every ~6 frames: 0 (f6–868) → 1 → 2 (f907–1398) → 5 → 6 (f1518–2215; title picture f2031, START menu f2174) → 10 (f2222–2328) → 11 (f2334 on). Idle title: 6 → 15 → 16 → 5 → 6, four times | verified (title, demo, in game); area loading inside play not seen |
| `scene` (control) | `0x800B9A17` | u8 | 1 while the player has control; 0 in story scenes and dialogs | new game: 0 through the opening story (loc 0x3005, f2334–2954) and the forest dialog "What th…" (f2961–4057), 1 from f4063 (HUD on screen f4241). Tutorial hint dialog (`asm-hint` save): 0; same spot after the hint, field: 1 | verified for story and dialog; sleep and area loads not seen |
| `scene` (pause) | `0x800B9A13` | u8 | 1 while the Start box (CONFIG) is open | Start: 0 → 1 (box on screen, f4672–4785) → Start: 0. Live: field 0 → open 1 → closed 0, the only bytes in `0x800B9900–0x800BA400` that came and went with the box (with `0x800B9A15`, which follows it) | verified |
| location (context) | `0x800B9A08` | u16 | area id | 0 before the game; 0x3005 opening story; 0x3006 opening castle save; 0x3008 tutorial forest; demos 0x301C, 0x303B, 0x302D, 0x3050 | verified as an area id (changes with the area); names beyond these unknown |
| `hp[0]` | `0x80078EB4` | u16 | HP now | play, forest enemy hits: 150 → 135 → 120 (HUD "HP: 120/150"); pit falls −15 each; at 0 the tutorial respawns Musashi at the forest start with 150. Demo 1: 250 → 238 | verified |
| `hp[1]` | `0x80078EB2` | u16 | HP max | stays 150 through every hit in play; 150 (new game) ↔ 250 (demo saves) at each demo start and end | verified |
| `bp[0]` | `0x80078EB8` | u16 | BP now | demo 2 (loc 0x303B): 250 → 246 (f7645) → 242 (f8447) → 238 (f8691), max unchanged. Play: 150, HUD "BP: 150/150"; it did not drain in about an hour of forest play. Simon's device state: 138/150 (HUD "BP: 138/150"); what spent it is unknown (R1 dash, Fusion throw, Square and the other buttons spend none) | verified (demo) |
| `bp[1]` | `0x80078EB6` | u16 | BP max | stays 250 while BP now falls in demo 2; 150 ↔ 250 at demo start and end | verified (demo) |
| `drans` | `0x80078E8C` | u32 | Drans ÷ 10 | play: 100 and the HUD shows "1000"; Simon's device state: 195, HUD "1950". Demo 1: 100 → 101 (f3101) → 104 (f3172) → 105 (f3219) → 155 (f4399), so 1000 → 1550 Drans | verified (demo) |
| `clock.day` | `0x80078EAC` | u16 | day number | 1 in every state reached; HUD "Day: 1" | partial |
| `clock.dow` | `0x80078EBA` | u8 | weekday, 0 = Mon | 0 in every state; HUD "1 Mon" | partial |
| `clock.min` | `0x80078E92` | u16 | minutes since midnight (lead) | 510 (= 8:30) in play and three demos, 0 in demo 1; the hour byte below agrees (510 // 60 = 8). AP-World writes 540 here as "clock to 9am". Never moved: the clock is stopped in the forest and the demos | partial |
| (clock) hour | `0x80078EB1` | u8 | hour 0–23 | 8 with min 510, 0 with min 0 | partial |
| (clock) fraction? | `0x80078E90` | u16 | unknown | 0 in play; 1320 during demo 1 only; static | not verified: not reachable from the forest saves in this run (mine or Simon's) |
| `sleep` (tiredness) | `0x80078EA4` | u16 | tiredness, raw (lead) | 0 in every state; `0x80078EA6` reads 160 everywhere. Raw range and the HUD mapping: unknown | not verified: not reachable from the forest saves in this run (mine or Simon's) |
| `fusion.active` | `0x80078EC1` | u8 | held Fusion skill id (AP-World lead) | 0 everywhere. The tutorial assimilation was tried 30+ times: R1 fills `0x80078EBF` 0 → 0x80 (the "speed gauge"), Square throws Fusion (`0x80126B9C` 0 → 0x24 → 0x04 → 0, `0x80126CDC` 0x24), but the throw never hit the tutorial enemy | not verified: not reachable from the forest saves in this run (mine or Simon's) |
| `fusion.learned` | — | — | — | no read tried has a list; nothing learned in reach | not found: not reachable from the forest saves in this run |
| `bag` (12 slots) | `0x800BA1E7` | 12 × u8 | item id per slot (lead) | all 0 in play and demos | not verified: not reachable from the forest saves in this run (mine or Simon's) |
| food spoil timers | — | — | — | no food in reach | not found: not reachable from the forest saves in this run |
| `scrolls.found` | `0x800AE64A` | 3 B | scroll and L-armor bits (lead) | play 00 00 00; demos 00 40 00 | partial (changes between saves only) |
| `scrolls.equipped` | `0x80078EC0` | u8 | equipped scroll (AP-World lead) | play 0; demos 1 | partial |
| `bincho` | `0x800AE671` | 9 B (35 bits) | rescued Bincho bits (lead) | 0 everywhere | not verified: not reachable from the forest saves in this run (mine or Simon's) |
| `minku` | `0x800AE650` | 2 B (13 bits) | Minku bits (lead) | 0 everywhere | not verified: not reachable from the forest saves in this run (mine or Simon's) |
| `figures` | `0x800BA21B` | 43 × u8 | toy bytes (lead) | not seen to change | not verified: not reachable from the forest saves in this run (mine or Simon's) |
| `armor` | `0x800AE64B`–`0x800AE64C` | bits | L-armor (lead, shares bytes with the scrolls) | see `scrolls.found` | not verified: not reachable from the forest saves in this run (mine or Simon's) |
| `techniques` | `0x800AE658` | u8/u16 | sword technique bits (lead) | play 0x00; demos 0x2D | partial |

## Found on the way (not feed fields)

| Address | Size | Meaning | Evidence |
|---|---|---|---|
| `0x80078EBF` | u8 | R1 charge ("speed gauge") | holding R1: 0 → 0x6C → 0x80 and stays; release: 0 |
| `0x80126B58` | u8 | player action state | 0 idle, 0x11 R1 held, 0x19 and 0x1A R1 dash and bounce (AP-World: "character state") |
| `0x80126B9C` | u8 | Fusion throw state | 0 idle, 0x24 thrown, 0x04 coming back (AP-World: "assimilation state") |
| `0x80126BF0`/`BF2`/`BF4` | s16 × 3 | player X, Y (smaller is higher), Z | follows every move and jump; used to steer the scripted play |
| `0x80078E7C` | u32 | a counter (AP-World: "timer") | rises about 4 per frame with jumps; not the game clock |
| `0x800B99E4` | u8 | sub-step of the mode | 1 → 6 inside mode 2, 2 → 7 inside mode 6 |

## Rules a reader can take from this

- Valid game state needs `0x800B99DE == 11`. Mode 16 (attract demo) fills the player block with a
  demo save (HP 250, Drans 1550, a scroll); a reader that ignores the mode shows the demo as play.
- `0x800B9A17 == 0` in mode 11 is standby (story, dialog); `0x800B9A13 == 1` is the Start box.
  Sleep and area loading inside play were not reached, so their values are unknown.
