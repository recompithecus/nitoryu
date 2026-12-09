#!/usr/bin/env nix-shell
#! nix-shell -i bash -p bash rsync openssh
# Copy this lab folder to aka and run one of its scripts there.
# Usage: tools/aka.sh <script relative to the lab folder> [args...]
# Example: tools/aka.sh tools/build-companion.sh
# Builds and captures run on aka, never on zao (AGENTS.md). The lab holds no game-derived data.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
dest=build/musashi-second-screen
rsync -a --delete --exclude companion/target --exclude 'out/' --exclude 'result' \
  "$here/" "simon@aka:$dest/"
script=$1; shift
exec ssh -o BatchMode=yes simon@aka "cd $dest && ./$script $(printf '%q ' "$@")"
