# Motion spec and tokens

Tokens: [UI-DIRECTION.md §4](UI-DIRECTION.md) as changed by
[UI-CRITIQUE.md rounds 2 and 3](UI-CRITIQUE.md) (one native grid at one integer
scale S; colours sampled from the reference captures; the bitmap face and the art are drawn by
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
| Clock and now marker | clock | every 15 game minutes (the game's clock jumps 15 minutes at a time) | the clock's digits; the marker's x | +15 min; +3 native px at the Thor's pitch of 12 | 0 | cut | — |
| Tiers | — | never: the positions are constant over the take | — | — | — | — | — |
| Window height | answers a game event | a perishable food comes or goes (caption rows, up to the frame's `k_max`) | the window's bottom edge, into black kept for it | old → new, 14 native px a row | 0 | cut | — |
| Standby | scene | `scene` is not field | nothing; the values freeze | — | — | — | — |

There is no idle loop. Timings come from the game's 30 fps (2 frames); the game's own HP drop
and any flash are still to be measured from `play.mp4` (UI-DIRECTION.md §14).

Fix round 3 (critique r3, decision 1): every position comes from the window size alone. The frame
is the layout of the fullest content at that size; every state draws into it. The day tier, the
window's top and the quiet tier's first row never move. A caption row that comes grows the
window's bottom edge by 14 native px into black kept for it, and one that goes gives the rows back
to black; the quiet tier's rows fill down from its first row. A21 measures this on every frame.

## Measured on the take (fix round 3, 2026-12-10)

`tests/capture.py take` (30 fps, 1240×1080, no pointer), filmstrips from `tests/strips.py` (one
cell = one frame = 33 ms; the marker row at 10 fps), checked by `tests/check-look.py` A12 and A21.
The take starts 1.40 s after the feed; the times below are take seconds.

| Row | Spec, in 30 fps cells | Measured cells | Filmstrip | Verdict |
|---|---|---|---|---|
| New day: `Day:` line and clock | cut | 1 cell (`20:45` → `07:00`, `Day: 1 Mon` → `2 Tue`) | `strip-newday` | pass |
| New day: ruler ticks lit | 2 | 2 (at 26.60 s) | `strip-newday` | pass |
| New day: marker 0 h → now | starts after the flash, 12 cells | 0 → 84 px in 13 cells, from cell 2 | `strip-newday` | pass |
| New day: tiredness fill | 12 cells, with the marker | red 0.74 → 0.05 over the same cells; the fill turns pale when it passes under 70 % | `strip-newday` | pass |
| Item well flash | 2 | 3, 3, 2 (15.57 s: a rename and a new item, the window grows to 2 caption rows; 32.57 s: two renames, the window back to 1 row; 38.60 s: a new item; the quiet tier adds a row under its others) | `strip-well` | pass within one cell: the capture's 30 fps grid samples the companion's 60 Hz frames at a random phase, and Xvfb's software GL renders a frame that also resizes the window late (A12 allows one cell, as motion-mockup §4 does) |
| HP/BP bars | cut | 1 cell (150 → 30, 150 → 60; BP's empty part in `well`) | `strip-hp` | pass |
| Tiredness at 70 % | cut | 1 cell (pale → red) | `strip-tired70` | pass |
| Clock and marker step | +15 min, +3 px, cut | 57 steps at rest, every one a whole 15-minute jump (3 px), single cells | `strip-marker` | pass |
| Tiers | never | 0 px: in all 1367 frames with the panel on screen, the clock's top (y 65) and first column (x 11), the ruler (y 107, x 11 to 298), the window's top (y 149, x 11), the quiet tier's first row (y 153, x 161; 1109 frames that show it) and the HUD clusters' edges (x 4, x 305) equal `full-thor`'s (A21) | `strip-well` | pass |
| Window height | cut | 1 cell at each caption change (15.57 s: 77 → 91 rows tall; 32.57 s: 91 → 77), the top fixed | `strip-well` | pass (counted in "at rest" below) |
| Standby | frozen | no change after the entry frame | `strip-standby` | pass |
| At rest | no cell-to-cell change apart from the clock, marker and caption times | 17 cut changes outside them, none longer than one cell (each at a feed event) | (A12) | pass |
| Reduced motion | end states at 0 ms | no tick flash, the marker in one step, no well flash | `strip-reduced-newday`, `reduced-1240x1080.mp4` | pass |
