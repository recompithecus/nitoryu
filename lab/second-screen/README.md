# Second screen for Brave Fencer Musashi (lab, mock-up stage)

A status panel for a second screen, fed by the running recomp, drawn as a second PS1 screen in
the game's own HUD and menu style. **This is a mock-up**: a scripted fake feed drives the real
companion app; no reader exists yet, and no address in the game is known.

- The look: [docs/UI-DIRECTION.md](docs/UI-DIRECTION.md) (the spec), after
  [docs/UI-CRITIQUE.md](docs/UI-CRITIQUE.md); its sections "Round 2 (direction review)" and
  "Round 3 (direction review)" and "Round 4 (direction review)" are the newer instruction, and the newest wins where they disagree. Motion table and measured cells:
  [docs/DIRECTION.md](docs/DIRECTION.md). Feed schema: [docs/FEED.md](docs/FEED.md).
- Open scope questions: [docs/SCOPE-QUESTIONS.md](docs/SCOPE-QUESTIONS.md).
- Renders and the take: [docs/mockup/](docs/mockup/) (`ideal-thor.png` is the Thor bottom
  panel; `take-1240x1080.mp4` is the 48 s scripted session; `reduced-1240x1080.mp4` has
  reduced motion; `strip-*.png` are the motion filmstrips, one cell a frame; round 5 adds
  `skills12-*`, `sbnoclock-*` and the open Fusion page `page27-*`, `page12-*` at the 480 column and
  the strip, and the `ring`, `skill`, `standby-enter` and `standby-short` filmstrips).
- Rebuild state and departures: [docs/HANDOFF-rebuild.md](docs/HANDOFF-rebuild.md); fix rounds 2
  and 3 (the direction's reviews): [docs/HANDOFF-fix2.md](docs/HANDOFF-fix2.md),
  [docs/HANDOFF-fix3.md](docs/HANDOFF-fix3.md); the round-4 P3 polish and the clock-cap variants:
  [docs/HANDOFF-polish4.md](docs/HANDOFF-polish4.md).

## Layout

```
companion/   the Rust/Slint companion, copied as is from korri-plugins-private
             lab/dread-second-screen (2bff07c, plugins/metroid-dread/lab/second-screen/companion)
view/        logic.js (tick, the model, the drawing lists), layout.js (the measures and plan(w, h,
             hud, c); logic.js loads it) and main.slint (draws the lists at S)
view/art/    glyph sheets and placeholder sprites, drawn by tools/make-font.py and
             tools/make-placeholders.py (no game data)
mock/        fake-feed.py and the scripted sessions (session.json, stress.json)
tests/       test-plan.js (layout invariants), capture.py (stills, take, filmstrips),
             check-look.py (acceptance checks A1-A24; A22-A24 in look_r5.py), test-r5.js (round 5
             logic and tick checks), strips.py (motion filmstrips)
tools/       aka.sh (copy the lab to aka and run a script there), build-companion.sh, make-art.sh
```

## Run (on aka, never on zao)

```sh
tools/aka.sh tools/build-companion.sh          # once: the x86_64 companion
tools/aka.sh tools/make-art.sh                 # glyph sheets and sprites; then rsync view/art/ back
tools/aka.sh tests/run-plan.sh                 # layout invariants and the round 5 tick checks (A10)
tools/aka.sh tests/capture.py stills           # out/stills/*.png: the ladder and the stress set
tools/aka.sh tests/capture.py take             # out/take/take-1240x1080.{mp4,gif}
tools/aka.sh tests/capture.py reduced          # out/take/reduced-1240x1080.mp4
tools/aka.sh tests/strips.py                   # out/take/strip-*.png, one per motion row
tools/aka.sh tests/check-look.py               # A1-A24 (A15, A20: pending direction review); out/look/report.md
tools/aka.sh tests/capture.py variant 4 [case ...]       # out/variants/m4/: a copy of the view with CLOCK_MAX_M = 4
tools/aka.sh tests/check-look.py --variant out/variants/m4 A5 A6 A16   # the checks on that variant
rsync -a simon@aka:build/musashi-second-screen/out/ out/
```

## The frame and the floor

Every position comes from the window size alone: the frame is the layout of the fullest content
(every scroll, all five finds, up to 3 caption rows) at that size. Other states draw into it and
leave absent rows black; a caption row grows the window down into black kept for it. A21 checks
this on every state and on every frame of the take.

The floor is the smallest window that holds a layout. Below it the panel draws its last rung (two
pages behind tabs) and the window cuts it, so the cut row shows that more exists. Least widths
(window px) for a height, asserted by `tests/test-plan.js` so that a change cannot raise them:

| Window height | 120 | 140 | 160 | 180 | 200 | 240 | 260 | 300 | 1080 |
|---|---|---|---|---|---|---|---|---|---|
| Least width, with the HUD | 591 | 591 | 591 | 591 | 591 | 255 | 255 | 138 | 138 |
| Least width, `HUD = false` | 342 | 342 | 342 | 138 | 138 | 138 | 138 | 138 | 138 |

Round 5 raised three entries (200: 255 → 591; 260: 204 → 255; 160 without the HUD: 244 → 342):
the `Fusion >` row, the learned-skill names Simon asked for, needs 14 rows (the parent's ruling,
2026-12-10; `docs/HANDOFF-polish4.md`). For example 412×192, 480×192, 590×140, 590×200 and
254×260 are below the floor. Every target size (the
Thor panel, the 480 column, the strip) is far above it. The remedy for a window under the floor:
set `const HUD = false` at the top of `view/logic.js`. The panel then drops the HUD band (the
game shows the same HUD on the main screen) and frees its 42 native rows.

A7 reads the g1 capture from `~/musashi-evidence/g1-first-control.png` on aka and writes its
overlay there; game pixels never enter this folder.

## Data rule

Game-derived data (disc extracts, decoded art, the game's font, saves) never goes into this
folder, git, zao or the Nix store. Real art extraction runs on unzen and stays there.
Everything here is invented or drawn by script; A14 regenerates every art file and compares.
