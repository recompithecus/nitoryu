# Second screen for Brave Fencer Musashi (lab, mock-up stage)

A status panel for a second screen, fed by the running recomp, in the game's own HUD and menu
style. **This is a mock-up**: a scripted fake feed drives the real companion app; no reader
exists yet, and no address in the game is known.

- Direction brief: [docs/BRIEF.md](docs/BRIEF.md). Motion spec and measurements:
  [docs/DIRECTION.md](docs/DIRECTION.md). Feed schema: [docs/FEED.md](docs/FEED.md).
- Open scope questions: [docs/SCOPE-QUESTIONS.md](docs/SCOPE-QUESTIONS.md).
- Renders and the take: [docs/mockup/](docs/mockup/) (`ideal-thor.png` is the Thor bottom
  panel; `take-1240x1080.mp4` is the 48 s scripted session; `reduced-1240x1080.mp4` has
  reduced motion).

## Layout

```
companion/   the Rust/Slint companion, copied as is from korri-plugins-private
             lab/dread-second-screen (2bff07c, plugins/metroid-dread/lab/second-screen/companion)
view/        main.slint (draws) and logic.js (tick, plan(w, h)); both hot-reload
view/art/    placeholder art drawn by tools/make-placeholders.py (no game data)
view/fonts/  Press Start 2P (OFL), a stand-in for the game's font
mock/        fake-feed.py and the scripted sessions (session.json, stress.json)
tests/       test-plan.js (layout invariants), capture.py (stills, take, filmstrips on aka)
tools/       aka.sh (copy the lab to aka and run a script there), build-companion.sh
```

## Run (on aka, never on zao)

```sh
tools/aka.sh tools/build-companion.sh          # once: the x86_64 companion
tools/aka.sh tests/run-plan.sh                 # layout invariants at 11 sizes
tools/aka.sh tests/capture.py stills           # out/stills/*.png
tools/aka.sh tests/capture.py take             # out/take/take-1240x1080.{mp4,gif}
```

## Data rule

Game-derived data (disc extracts, decoded art, saves) never goes into this folder, git, zao
or the Nix store. Real art extraction runs on unzen and stays there. Everything here is
invented or drawn by script.
