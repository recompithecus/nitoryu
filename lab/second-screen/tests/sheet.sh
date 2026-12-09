#!/usr/bin/env nix-shell
#! nix-shell -i bash -p bash imagemagick dejavu_fonts
# Contact sheet of the stills: tests/sheet.sh <stills dir> <out.png> [name-glob]
set -euo pipefail
dir=$1; out=$2; glob=${3:-*}
montage -background '#202020' -fill '#e0e0e0' -pointsize 14 -label '%t  %wx%h' \
  $(ls "$dir"/$glob.png | sort) -geometry '420x420>+8+8' -tile 4x "$out"
echo "$out"
