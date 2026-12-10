# Truth-stage probes (run on unzen only)

Scripts that proved the RAM addresses in `docs/ADDRESSES.md`. They read game memory through the
psxrecomp debug TCP server (`read_ram`) and send pad input only to this stage's own headless runs.
No script sends `write_ram`. Pictures, RAM dumps and saves they make stay on unzen.

| File | Use |
|---|---|
| `setup-unzen.sh` | make `~/build/musashi-truth/` on unzen; copy Simon's Musashi harness (`~/build/musashi/`, read only), its flake and the base test saves |
| `truth.sh` | run the copied harness with this stage's folders: `build`, `wait`, `run PLAN [--env K=V]` |
| `ram.py` | `fields`, `snap`, `bytes`, `watch` (scene sampler), `diff`, `segments` |
| `drive.py` | interactive probe of a `live` run: pad holds, fields, OCR, sketches, savestates, RAM diffs, `goto`/`advance` steering by the player position |
| `cmpregion.sh` | where two pictures differ inside one crop (character grid and colours), made on unzen |
| `ocr.sh`, `sketch.sh` | words and a coarse character sketch of a picture, made on unzen |
| `plans/survey.sh` | boot, title, identity string, forest save, fields over time |
| `plans/scenes.sh` | cold boot to first control with the scene sampler |
| `plans/demo.sh` | idle title: fields through four attract demos |
| `plans/live.sh` | keep one game alive for `drive.py` |

Copy a script to `~/build/musashi-truth/tools/` (plans to `plans/`) with `scp` and run it there.
