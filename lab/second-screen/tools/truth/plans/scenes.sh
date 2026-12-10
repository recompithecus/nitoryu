# scenes.sh (harness plan, sourced): cold boot -> title -> new game -> opening story -> first control in the
# forest -> CONFIG box, with a background sampler (ram.py watch, ~10 reads a second) of the scene candidates and
# a picture every 120 frames, so each sampled value can be matched to what was on screen.
# Input: title and story presses only (this run). Memory: read only.
T=$HOME/build/musashi-truth
R="python3 $T/tools/ram.py"
ev() { echo "$(frame) $*" | tee -a "$EV/events.txt"; }
game_start
$R "$PORT" watch "$EV/scenes.jsonl" & W=$!
ev boot
wait_until_like t1-title "$REFS/title.png" 0.06 3000; ev title
press_until_like t2-title-menu "$REFS/title-menu.png" 0.06 -g 60 -t 6 start; ev title-menu
press cross; ev new-game
for i in $(seq -w 1 45); do
  if hud_visible; then ev "hud-visible"; break; fi
  wait_frames 120; peek "story-$i"
  [ $((10#$i % 2)) -eq 0 ] && press cross
done
press_until_hud field-first 30 cross; ev field
wait_frames 300; peek field-300
press start; wait_frames 60; peek config-open; ev config-open
press start; wait_frames 60; peek config-closed; ev config-closed
wait_frames 120
kill "$W" 2>/dev/null || true
