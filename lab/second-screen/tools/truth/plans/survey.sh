# survey.sh (harness plan, sourced): boot to the title with no input, read the lead fields every 60 frames,
# check the game's identity string in RAM, then load the forest-start test save and read the fields over
# 1,800 frames of standing still. Read-only: only read_ram and frame go to the server, and the only input is
# the harness's own savestate load.
R="python3 $HOME/build/musashi-truth/tools/ram.py"
F() { $R "$PORT" fields "$1" | tee -a "$EV/fields.jsonl"; }
game_start
for i in $(seq 1 40); do
  wait_frames 60; F "boot-$i"
  [ $((i % 5)) -ne 0 ] || peek "boot-$i"
done
echo "identity 0x80072DFC: $(python3 -c "import sys;print(bytes.fromhex(sys.argv[1]))" "$($R "$PORT" bytes 0x80072DFC 19)")" | tee -a "$EV/identity.txt"
echo "exe header 0x80010000: $($R "$PORT" bytes 0x80010000 16)" | tee -a "$EV/identity.txt"
$R "$PORT" snap "$EV/title.bin" >/dev/null
load_test_save forest-start
F loaded
$R "$PORT" snap "$EV/forest-0.bin" >/dev/null
for i in $(seq 1 12); do wait_frames 150; F "forest-$((i * 150))"; done
peek forest-end
$R "$PORT" snap "$EV/forest-1800.bin" >/dev/null
