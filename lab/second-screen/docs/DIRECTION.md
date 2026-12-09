# Motion spec and tokens

Tokens: see the table in [BRIEF.md](BRIEF.md) (colours sampled from the reference captures on
2026-12-09; font and art are placeholders). Every move below is computed in `view/logic.js` from
`env.t`, so a frame is the same on every run; `MOTION = false` gives end states (reduced motion).

| Element | Kind | Trigger | Property | From → to | Start | Duration | Easing |
|---|---|---|---|---|---|---|---|
| HP/BP bar red end | structural (answers a game event) | the value drops | red segment width | old value → new value | +350 ms hold | 400 ms | cubic ease-out |
| Panel rim | idle-free signal | the panel's content changes | rim colour | gold `#f8f048` → white `#f8f8f8` | 0 | 900 ms | linear |
| Whole view | structural | scene leaves or enters field play | opacity | 1 → 0.4, or back | 0 | 300 ms | cubic ease-out |
| Overflow tab | focus travel | a tap, or the newest change | which panel shows | old → new | 0 | 0 ms (instant) | none |

Timings are guesses: the game's own hit flash and menu timings are not measured yet. Measure
them from a 60 fps capture of the game before the polish round (game-files.md).

## Measured on the take (tests/capture.py, 2026-12-09, 30 fps, filmstrip cells of 100 ms)

| Row | Measured | Verdict |
|---|---|---|
| Bar red end | red holds 4 cells, then eases into the track within 3 cells; the cubic tail is below one pixel after that | pass (within one cell of 350 ms + 400 ms visible part) |
| Panel rim | gold at the change, back to white after 8 cells | pass (900 ms within one cell) |
| Whole view dim | 3 cells to 40 % | pass |
| Reduced motion | no red end, no glint, dim at once | pass |
