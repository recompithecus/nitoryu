#!/usr/bin/env -S nix shell --builders '' nixpkgs#bash nixpkgs#coreutils nixpkgs#imagemagick nixpkgs#gawk --command bash
# cmpregion.sh A.png B.png GEOM COLS ROWS: where two game pictures differ inside one crop, as a character grid
# (blank = same, @ = very different), plus the mean colour of each picture in the cells that differ most.
# Pictures stay on unzen; only the grid and colour numbers come back.
set -euo pipefail
a=$1 b=$2 geom=$3 cols=${4:-60} rows=${5:-20}
tmp=$(mktemp -d /tmp/truth-cmp.XXXXXX); trap 'rm -rf "$tmp"' EXIT
magick "$a" -crop "$geom" +repage -resize "${cols}x${rows}!" -depth 8 rgb:"$tmp/a"
magick "$b" -crop "$geom" +repage -resize "${cols}x${rows}!" -depth 8 rgb:"$tmp/b"
od -An -v -tu1 -w3 "$tmp/a" >"$tmp/a.txt"; od -An -v -tu1 -w3 "$tmp/b" >"$tmp/b.txt"
paste "$tmp/a.txt" "$tmp/b.txt" | awk -v c="$cols" '
  { d = ($1>$4?$1-$4:$4-$1) + ($2>$5?$2-$5:$5-$2) + ($3>$6?$3-$6:$6-$3); i = int(d/40); if (i > 9) i = 9
    ramp = " .:-=+*#%@"; line = line substr(ramp, i+1, 1)
    if (d > 120) printf "cell %d,%d A=%d,%d,%d B=%d,%d,%d\n", (NR-1)%c, int((NR-1)/c), $1,$2,$3,$4,$5,$6 > "/dev/stderr"
    if (NR % c == 0) { print "|" line "|"; line = "" } }'
