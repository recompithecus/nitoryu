# Feed: one JSON object per line on the Unix socket (draft, mock-up)

The real reader (later: a small mod plugin through `runtime/include/mod_plugins.h`) will
send this; today `mock/fake-feed.py` sends it from `mock/session.json` and `mock/stress.json`.
A line goes out only when its content changes. No RAM address behind any field is known yet.
Changes for the look rebuild (UI-DIRECTION.md §12, 2026-12-09) are marked **new**.

| Field | Type | Meaning | Status |
|---|---|---|---|
| `valid` | bool | false: no game, title, or a state the reader cannot read; the view draws nothing (black) | |
| `scene` | `"field"` or `"standby"` | standby: sleeping, loading, cutscene; the view freezes the last field values (no dim) | which game states count is unknown |
| `t` | number | the feed's clock, seconds | |
| `clock` | `{day, dow, min}` | game day number, weekday as the HUD prints it (`Mon Tue Wed Thu Skyday Sat Sun`), minutes since midnight. Absent: the clock shows `--:--`, no marker, no tiredness | the game's short form of Skyday is unseen |
| `hp`, `bp` | `[now, max]` | as the HUD; the view clamps each to 3 cells (999) | |
| `sleep` | 0–1 | tiredness; 0.7 is the verified slow-down point | scale and the game's own reading unchecked |
| `drans` | int | money; the view shows up to 7 digits | |
| `fusion` | `{active, learned: [{id, name}]}` | the held skill's id; `learned` gives its name. The list itself is **no longer drawn** (§9) | names are placeholders |
| `bag` | `[{id, name, stage, next_min, stage_min}]` | the 12 item slots in order. `name` is the game's current name (`Ol' Bread`); `stage` picks the icon; `next_min`: game minutes to the next rename, null at the last stage or for food that does not spoil. **new** `stage_min`: game minutes in the current stage in total (the spoil bar's denominator). Absent: 12 empty wells, no caption | stages and timing unchecked |
| `scrolls` | **new** `{found: [id], equipped: id or null}` | found scrolls (`earth water fire wind sky`); the equipped one is drawn first with its name (the HUD's Lumina status) | the five names are from research |
| `bincho`, `minku`, `figures`, **new** `armor`, **new** `techniques` | int | found counts; a row shows only at 1 or more, capped at 99 on screen | |

`mock/fake-feed.py` also counts each food's `next_min` down with the game clock from the step
that sets the bag, treats a null `clock` or `bag` in a step as absent, and takes
`--stop-at S` to close the socket after S seconds (the error case of §11: after 5 s the clock
turns `ink.quiet`).
