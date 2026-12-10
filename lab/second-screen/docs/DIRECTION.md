# Motion spec and tokens

Tokens: [UI-DIRECTION.md §4](UI-DIRECTION.md) as changed by
[UI-CRITIQUE.md rounds 2-5](UI-CRITIQUE.md) (one native grid at one integer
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
| Standby | scene | `scene` is not field | the values freeze; after 1 s the clock turns quiet and `Standby` shows (the round-5 rows below) | — | — | — | — |
| Night span (round 5) | — | none: a constant | — | — | — | — | — |
| Standby, enter (round 5) | state | `scene` has been standby for 1000 ms | clock ink; the `Standby` word (Thor, strip) | `ink.pale` → `ink.quiet`; absent → shown | 1000 ms after the first standby line | cut | — |
| Standby, exit (round 5) | state | the first field line | the same | back | 0 | cut | — |
| Quiet-tier change (round 5) | answers a game event | a finds count, a scroll, the equipped scroll, or a learned skill changes | a 1 px `#f8f8f8` ring one pixel outside the unit | absent → shown → absent | 0 | 2 frames (67 ms) | step |
| Arrival above other rows or names (round 5) | answers a game event | a new category, scroll or name sorts before others | the later rows or names | old → new place | 0, the frame of the ring | cut | — |
| Held skill (round 5) | answers a game event | `fusion.active` changes | the pale name (no hand: the parent's override) | old → new | 0 | cut | — |
| Fusion page, open (round 5; 480, strip) | user | a tap on `Fusion >` | the lower region | items → names | 0 | cut | — |
| Fusion page, close (round 5) | user or event | a tap; 10 s after it opened; a change in a well or the quiet tier | the lower region | names → items | 0 | cut | — |

Reduced motion (`MOTION = false`): no ring. The cuts and the 1 s standby hold stay (the hold
stops flicker; it is not motion). There is no idle loop. Timings come from the game's 30 fps (2 frames); the game's own HP drop
and any flash are still to be measured from `play.mp4` (UI-DIRECTION.md §14).

Fix round 3 (critique r3, decision 1): every position comes from the window size alone. The frame
is the layout of the fullest content at that size; every state draws into it. The day tier, the
window's top and the quiet tier's first row never move. A caption row that comes grows the
window's bottom edge by 14 native px into black kept for it, and one that goes gives the rows back
to black; the quiet tier's rows fill down from its first row. A21 measures this on every frame.

## Measured on the take (round 5, 2026-12-10)

`tests/capture.py take` (30 fps, 1240×1080, no pointer), filmstrips from `tests/strips.py` (one
cell = one frame = 33 ms; the marker row at 10 fps), checked by `tests/check-look.py` A12 and A21.
The take starts 0.73 s after the feed; the times below are take seconds.

| Row | Spec, in 30 fps cells | Measured cells | Filmstrip | Verdict |
|---|---|---|---|---|
| New day: `Day:` line and clock | cut | 1 cell (`20:45` → `07:00`, `Day: 1 Mon` → `2 Tue`) | `strip-newday` | pass |
| New day: ruler ticks lit | 2 | 2 (at 27.27 s) | `strip-newday` | pass |
| New day: marker 0 h → now | starts after the flash, 12 cells | 0 → 84 px in 13 cells, from cell 2 | `strip-newday` | pass |
| New day: tiredness fill | 12 cells, with the marker | red 0.74 → 0.05 over the same cells; the fill turns pale when it passes under 70 % | `strip-newday` | pass |
| Item well flash | 2 | 2, 2, 2 (16.27 s: a rename and a new item, the window grows to 2 caption rows; 33.23 s: two renames, the window back to 1 row; 39.27 s: a new item; the quiet tier adds a row under its others) | `strip-well` | pass within one cell: the capture's 30 fps grid samples the companion's 60 Hz frames at a random phase, and Xvfb's software GL renders a frame that also resizes the window late (A12 allows one cell, as motion-mockup §4 does) |
| HP/BP bars | cut | 1 cell (150 → 30, 150 → 60; BP's empty part in `well`) | `strip-hp` | pass |
| Tiredness at 70 % | cut | 1 cell (pale → red) | `strip-tired70` | pass |
| Clock and marker step | +15 min, +3 px, cut | 57 steps at rest, every one a whole 15-minute jump (3 px), single cells | `strip-marker` | pass |
| Tiers | never | 0 px: in all 1380 frames with the panel on screen, the clock's top (y 51) and first column (x 11), the tiredness unit (x 106, y 58), the ruler (y 75, x 11 to 298), the window's top (y 102, x 11), the quiet tier's first row (y 106, x 161), the Fusion tier's first row (y 221) and the HUD clusters' edges (x 4, x 305) equal `full-thor`'s (A21) | `strip-well` | pass |
| Window height | cut | 1 cell at each caption change (16.27 s: 77 → 91 rows tall; 33.23 s: 91 → 77), the top fixed | `strip-well` | pass (counted in "at rest" below) |
| Standby | frozen for 1 s, then the clock quiet and `Standby` in one cut (see the round-5 rows) | at 44.0 s: frozen, then the clock quiet and `Standby` in one cut 30 cells after the first standby line (A12); nothing else changes (A22) | `strip-standby` (43.8–45.4 s) | pass |
| At rest | no cell-to-cell change apart from the clock, marker and caption times | 32 cut changes outside them (round 5 adds the rings' and standby's cuts), none longer than one cell (each at a feed event) | (A12) | pass |
| Change ring (round 5) | 2 | 2 or 3 cells for each of the 16 arrivals; 0 on the 4 units that only moved (A23) | `strip-ring`, `strip-skill` | pass within one cell |
| Standby hold (round 5) | 30 cells, then a cut | 29 and 30 cells, then quiet in one cell; back to pale 0 cells after the field line; the 0.5 s standby changes nothing (A12) | `strip-standby-enter`, `strip-standby-short` | pass |
| Reduced motion | end states at 0 ms | no tick flash, the marker in one step, no well flash | `strip-reduced-newday`, `reduced-1240x1080.mp4` | pass |
