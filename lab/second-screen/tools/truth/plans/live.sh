# live.sh (harness plan, sourced): keep one headless game alive for interactive probing with drive.py.
# Starts the game, loads START_SAVE (a test save name) when set, writes the session's handles to
# ~/build/musashi-truth/live.env and waits until ~/build/musashi-truth/live.stop exists or the game exits.
# drive.py sends pad input (this run only) and read_ram requests; nothing writes game memory.
T=$HOME/build/musashi-truth
rm -f "$T/live.stop"
game_start
[ -z "${START_SAVE:-}" ] || load_test_save "$START_SAVE"
printf '%s\n' "PORT=$PORT" "WAYLAND_DISPLAY=$WAYLAND_DISPLAY" "XDG_RUNTIME_DIR=$XDG_RUNTIME_DIR" \
  "EV=$EV" "RUN=$RUN" "GAME_PID=$GAME_PID" >"$T/live.env"
log "live: $(tr '\n' ' ' <"$T/live.env")"
while [ ! -f "$T/live.stop" ] && game_alive; do sleep 2; done
log "live: stop (stop file: $([ -f "$T/live.stop" ] && echo yes || echo no), game alive: $(game_alive && echo yes || echo no))"
rm -f "$T/live.env"
