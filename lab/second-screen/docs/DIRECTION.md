# Motion spec and tokens

Tokens: [UI-DIRECTION.md §4](UI-DIRECTION.md) (one native grid at one integer scale S; colours
sampled from the reference captures; the bitmap face and the art are drawn by
`tools/make-font.py` and `tools/make-placeholders.py`). Every move below is computed in
`view/logic.js` from the frame's present time (`env.present_t`, a 1/60 s grid), so a frame is
the same on every run; `MOTION = false` gives end states (reduced motion).

| Element | Kind | Trigger | Property | From → to | Start | Duration | Easing |
|---|---|---|---|---|---|---|---|
| **The new day** (orchestrated) | structural (answers a game event) | `scene` goes from standby to field and `clock.day` has grown | 1. `Day:` line and clock | old → new | 0 | cut | — |
| | | | 2. ruler ticks | `gold.0` → `#f8f8f8` → `gold.0` | 0 | 2 frames (67 ms) | step |
| | | | 3. now marker x | 0 h → now | 67 ms | 400 ms | linear, stepped on native px |
| | | | 4. tiredness fill | old → new | 67 ms | 400 ms | linear, stepped on native px |
| Item well | answers a game event | an item enters, leaves or is renamed | the well's 1 px frame | `slot.well` → `win.rim` → `slot.well` | 0 | 2 frames (67 ms) | step |
| HP/BP bars | answers a game event | the value changes | fill width | old → new | 0 | cut | — |
| Tiredness at 70 % | state | the value crosses 70 % | fill colour | `tired.fill` ↔ `hp.missing` | 0 | cut | — |
| Now marker | clock | every 5 game minutes (Thor pitch) | x | +1 native px | 0 | cut | — |
| Standby | scene | `scene` is not field | nothing; the values freeze | — | — | — | — |

There is no idle loop. Timings come from the game's 30 fps (2 frames); the game's own HP drop
and any flash are still to be measured from `play.mp4` (UI-DIRECTION.md §14).

## Measured on the take (2026-12-09)

`tests/capture.py take` (30 fps, 1240×1080), filmstrips from `tests/strips.py` (one cell = one
frame = 33 ms; the marker row at 10 fps), checked by `tests/check-look.py A12`.

| Row | Spec, in 30 fps cells | Measured cells | Filmstrip | Verdict |
|---|---|---|---|---|
| New day: `Day:` line and clock | cut | 1 cell (`20:47` → `07:00`, `Day: 1 Mon` → `2 Tue`) | `strip-newday` | pass |
| New day: ruler ticks lit | 2 | 2 (two earlier takes: 3) | `strip-newday` | pass. The capture's 30 fps grid samples the companion's 60 Hz frames at a random phase, and the frame after the new day (many lists change) renders late under Xvfb's software GL, so a take can show one cell more; A12 allows one cell, as motion-mockup §4 does |
| New day: marker 0 h → now | starts after the flash, 12 cells | 0 → 84 px in 13 cells, from cell 2 (earlier takes: 11 and 12) | `strip-newday` | pass (12 ± 1) |
| New day: tiredness fill | 12 cells, with the marker | red 0.74 → 0.05 over the same 12 cells; the fill turns pale when it passes under 70 % | `strip-newday` | pass |
| Item well flash | 2 | 3, 3, 2 (three events: a rename and a new item, two renames, a new item; earlier takes 2, 2, 2 and 3, 3, 3) | `strip-well` | pass within one cell, for the same capture-phase reason |
| HP/BP bars | cut | 1 cell (150 → 30, 150 → 60) | `strip-hp` | pass |
| Tiredness at 70 % | cut | 1 cell (pale → red) | `strip-tired70` | pass |
| Now marker clock step | +1 px cut | +1 px steps, single cells | `strip-marker` | pass |
| Standby | frozen | no change after the entry frame | `strip-standby` | pass |
| At rest | no cell-to-cell change apart from the clock, marker and caption time | 39 cut changes outside them, none longer than one cell (each at a feed event) | (A12) | pass |
| Reduced motion | end states at 0 ms | no tick flash, the marker in one step, no well flash | `strip-reduced-newday`, `reduced-1240x1080.mp4` | pass |
