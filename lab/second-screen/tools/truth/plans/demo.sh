# demo.sh (harness plan, sourced): boot and leave the title alone so the game plays its attract demos; read
# every lead field each 30 frames (ram.py fields) with a picture every 300 frames. No input at all.
T=$HOME/build/musashi-truth
R="python3 $T/tools/ram.py"
game_start
for i in $(seq 1 ${DEMO_READS:-400}); do
  wait_frames 30
  $R "$PORT" fields "d$i" >>"$EV/fields.jsonl"
  [ $((i % 10)) -ne 0 ] || peek "d$i"
done
