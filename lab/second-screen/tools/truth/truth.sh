#!/usr/bin/env -S nix shell --builders '' nixpkgs#bash nixpkgs#coreutils --command bash
# truth.sh ARGS...: run the copied Musashi harness with this stage's own folders.
#
#   truth.sh build             start a PSX_DEBUG_TOOLS build of the pinned source (fc0bb86) in work/
#   truth.sh wait              wait for that build; prints the stage
#   truth.sh run PLAN [opts]   one headless run of plans/PLAN.sh in the newest stage (harness `run` options)
#   truth.sh <harness args>    anything else goes to the harness as is
#
# Every path is under ~/build/musashi-truth/; the widescreen folders (~/build/musashi*, ~/recomp/) are never
# written. The harness keeps its own rules: owner sessions first, GPU turnstile, own sway, own TCP port.
set -euo pipefail
T=$HOME/build/musashi-truth
export BFM_HOME=$T/work BFM_SAVES=$T/saves BFM_REFS=$T/refs
H=$T/bfm-harness
newest_stage() { ls -dt "$BFM_HOME"/stage.?????? 2>/dev/null | head -1; }
case ${1:-} in
  build)
    timeout 600 "$H" build-start "$HOME/Games/brave-fencer-musashi/Brave Fencer Musashi (USA).cue" \
      /srv/lakes/towada/gaming/system/sony-playstation/bios/SCPH1001.BIN ;;
  wait) timeout 5400 "$H" build-wait "$(newest_stage)" ;;
  run)
    shift; plan=$1; shift
    timeout "${TRUTH_TIMEOUT:-3600}" "$H" run "$(newest_stage)" "$T/plans/$plan.sh" \
      --evidence "$T/evidence/$(date +%Y%m%d-%H%M%S)-$plan" "$@" ;;
  *) timeout 600 "$H" "$@" ;;
esac
