# Feed: one JSON object per line on the Unix socket (draft, mock-up)

The real reader (later: a small mod plugin through `runtime/include/mod_plugins.h`) will
send this; today `mock/fake-feed.py` sends it from `mock/session.json`. A line goes out only
when its content changes. No RAM address behind any field is known yet.

| Field | Type | Meaning | Status |
|---|---|---|---|
| `valid` | bool | false: no game, title, or a state the reader cannot read; the view draws nothing | |
| `scene` | `"field"` or `"standby"` | standby: sleeping, loading, cutscene; the view dims | which game states count is unknown |
| `t` | number | the feed's clock, seconds | |
| `clock` | `{day, dow, min}` | game day number, weekday as the HUD prints it, minutes since midnight | is there an hour clock at all? |
| `hp`, `bp` | `[now, max]` | as the HUD | |
| `sleep` | 0–1 | tiredness | scale and existence unchecked |
| `drans` | int | money | the currency name is from memory |
| `fusion` | `{active, learned: [{id, name, icon}]}` | assimilated skills, in learning order | names are placeholders |
| `bag` | `[{id, name, stage, next_min}]` | food that spoils; `next_min` game minutes to the next stage, null at the last | stages and timing unchecked |
| `bincho`, `figures` | int | found counts | |
| `scrolls` | `[id]` | found scrolls | the five names are from memory |
