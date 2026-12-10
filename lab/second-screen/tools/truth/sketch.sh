#!/usr/bin/env -S nix shell --builders '' nixpkgs#bash nixpkgs#coreutils nixpkgs#imagemagick nixpkgs#gawk --command bash
# sketch.sh PNG GEOM COLS ROWS: a coarse luminance sketch (characters) of one crop of a game picture, so an
# agent can find shapes without the picture leaving unzen. Also prints the crop's mean colour per row band.
set -euo pipefail
img=$1 geom=$2 cols=${3:-80} rows=${4:-20}
magick "$img" -crop "$geom" +repage -resize "${cols}x${rows}!" -colorspace gray -depth 8 txt:- |
  awk -F'[ ,:()]+' 'NR>1 {x=$1; y=$2; g=$3; ramp=" .:-=+*#%@"; i=int(g/25.6); if(i>9)i=9; line[y]=line[y] substr(ramp,i+1,1)}
       END {for (y=0; y in line; y++) print "|" line[y] "|"}'
