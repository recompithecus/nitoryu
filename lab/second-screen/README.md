# Second screen for Brave Fencer Musashi (lab, mock-up stage)

A status panel for a second screen, fed by the running recomp, drawn as a second PS1 screen in
the game's own HUD and menu style. **This is a mock-up**: a scripted fake feed drives the real
companion app; no reader exists yet, and no address in the game is known.

- The look: [docs/UI-DIRECTION.md](docs/UI-DIRECTION.md) (the spec), after
  [docs/UI-CRITIQUE.md](docs/UI-CRITIQUE.md); its section "Round 2 (direction review)" is the
  newer instruction and wins where the two disagree. Motion table and measured cells:
  [docs/DIRECTION.md](docs/DIRECTION.md). Feed schema: [docs/FEED.md](docs/FEED.md).
- Open scope questions: [docs/SCOPE-QUESTIONS.md](docs/SCOPE-QUESTIONS.md).
- Renders and the take: [docs/mockup/](docs/mockup/) (`ideal-thor.png` is the Thor bottom
  panel; `take-1240x1080.mp4` is the 48 s scripted session; `reduced-1240x1080.mp4` has
  reduced motion).
- Rebuild state and departures: [docs/HANDOFF-rebuild.md](docs/HANDOFF-rebuild.md); fix round 2
  (the direction's review): [docs/HANDOFF-fix2.md](docs/HANDOFF-fix2.md).

## Layout

```
companion/   the Rust/Slint companion, copied as is from korri-plugins-private
             lab/dread-second-screen (2bff07c, plugins/metroid-dread/lab/second-screen/companion)
view/        logic.js (tick, plan(w, h, hud), the drawing lists) and main.slint (draws them at S)
view/art/    glyph sheets and placeholder sprites, drawn by tools/make-font.py and
             tools/make-placeholders.py (no game data)
mock/        fake-feed.py and the scripted sessions (session.json, stress.json)
tests/       test-plan.js (layout invariants), capture.py (stills, take, filmstrips),
             check-look.py (acceptance checks A1-A20), strips.py (motion filmstrips)
tools/       aka.sh (copy the lab to aka and run a script there), build-companion.sh, make-art.sh
```

## Run (on aka, never on zao)

```sh
tools/aka.sh tools/build-companion.sh          # once: the x86_64 companion
tools/aka.sh tools/make-art.sh                 # glyph sheets and sprites; then rsync view/art/ back
tools/aka.sh tests/run-plan.sh                 # layout invariants (A10)
tools/aka.sh tests/capture.py stills           # out/stills/*.png: the ladder and the stress set
tools/aka.sh tests/capture.py take             # out/take/take-1240x1080.{mp4,gif}
tools/aka.sh tests/capture.py reduced          # out/take/reduced-1240x1080.mp4
tools/aka.sh tests/strips.py                   # out/take/strip-*.png, one per motion row
tools/aka.sh tests/check-look.py               # A1-A20 (A15, A20: pending direction review); out/look/report.md
rsync -a simon@aka:build/musashi-second-screen/out/ out/
```

A7 reads the g1 capture from `~/musashi-evidence/g1-first-control.png` on aka and writes its
overlay there; game pixels never enter this folder.

## Data rule

Game-derived data (disc extracts, decoded art, the game's font, saves) never goes into this
folder, git, zao or the Nix store. Real art extraction runs on unzen and stays there.
Everything here is invented or drawn by script; A14 regenerates every art file and compares.
