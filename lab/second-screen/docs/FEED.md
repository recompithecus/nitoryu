# Feed: one JSON object per line on the Unix socket (draft, mock-up)

The real reader (later: a small mod plugin through `runtime/include/mod_plugins.h`) will
send this; today `mock/fake-feed.py` sends it from `mock/session.json` and `mock/stress.json`.
A line goes out only when its content changes. No RAM address behind any field is known yet.
Changes for the look rebuild (UI-DIRECTION.md §12, 2026-12-09) are marked **new**.

| Field | Type | Meaning | Status |
|---|---|---|---|
| `valid` | bool | false: no game, title, or a state the reader cannot read; the view draws nothing (black) | |
| `scene` | `"field"` or `"standby"` | standby: sleeping, loading, cutscene; the view freezes the last field values (no dim). Round 5: after 1 s of standby the clock turns `ink.quiet` and `Standby` shows (Thor, strip) | which game states count is unknown |
| `t` | number | the feed's clock, seconds | |
| `clock` | `{day, dow, min}` | game day number, weekday as the HUD prints it (`Mon Tue Wed Thu Skyday Sat Sun`), minutes since midnight, in whole 15-minute steps (the game's clock jumps 15 minutes at a time, decomp notes; `00:00` to `23:45`). Absent: the clock shows `--:--`, no marker, no tiredness | the game's short form of Skyday is unseen |
| `hp`, `bp` | `[now, max]` | as the HUD; the view clamps each to 3 cells (999) | |
| `sleep` | 0–1 | tiredness; 0.7 is the verified slow-down point | scale and the game's own reading unchecked |
| `drans` | int | money; the view shows up to 7 digits | |
| `fusion` | `{active, learned: [id]}` | **round 5** (UI-CRITIQUE.md "Round 5 (spec)", item 3): `learned` is the learned skills' ids; the view draws their names in the game's id order (`depress mint satiate antidote perfume stun gunshot dkick hurl fence hop shrink bowl steel sleepy toxin ripoff bo firefly clone sublime acid map threeway homing grenade javelin`; 0x01–0x1E in AP-World `fusion.py`). `active` is the held skill's id or null: the HUD names it and the list draws it in `ink.pale`. The view keeps the 27 names (research words); unknown ids are dropped | the id order is inferred to be the game's; the names are placeholders until the game's own words are read |
| `bag` | `[{id, name, stage, next_min, stage_min}]` | the 12 item slots in order. `name` is the game's current name (`Ol' Bread`); `stage` picks the icon; `next_min`: game minutes to the next rename (15-minute steps, with the clock), null at the last stage or for food that does not spoil. `stage_min`: game minutes in the current stage in total; **no longer drawn** (the spoil bar went in fix round 2). Absent: 12 empty wells, no caption | stages and timing unchecked |
| `scrolls` | `{found: [id], equipped: id or null}` | found scrolls (`earth water fire wind sky`); the equipped one is named on the `Lumina:` row (the manual's Lumina Status), the others by name below it | the five names are from research |
| `bincho`, `minku`, `figures`, **new** `armor`, **new** `techniques` | int | found counts; a row shows only at 1 or more, capped at 99 on screen | |

`mock/fake-feed.py` sends game time in whole 15-minute steps (the session's `clock_rate` sets how
often a step comes; the session's beats are unchanged), counts each food's `next_min` down with
the game clock, in the same steps, from the step that sets the bag, treats a null `clock` or `bag` in a step as absent, and takes
`--stop-at S` to close the socket after S seconds (the error case of §11: after 5 s the clock
turns `ink.quiet`), and `--scene field|standby` to send every state with that scene (the live twin of a
standby still, for check A22).
