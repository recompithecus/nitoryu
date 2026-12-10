#!/usr/bin/env -S nix shell --builders '' nixpkgs#bash nixpkgs#coreutils nixpkgs#tesseract nixpkgs#imagemagick nixpkgs#gawk --command bash
# ocr.sh PNG [GEOM] [SCALE] [tsv]: print the text tesseract finds in a game picture on unzen (optionally a
# crop WxH+X+Y, scaled SCALE %). With tsv: one word per line with its box in the source picture's pixels.
# The picture never leaves unzen; only the words come back.
set -euo pipefail
img=$1 geom=${2:-} scale=${3:-200} mode=${4:-text}
tmp=$(mktemp -d /tmp/truth-ocr.XXXXXX); trap 'rm -rf "$tmp"' EXIT
if [ -n "$geom" ]; then magick "$img" -crop "$geom" +repage -resize "${scale}%" "$tmp/in.png"
else magick "$img" -resize "${scale}%" "$tmp/in.png"; fi
if [ "$mode" = tsv ]; then
  ox=0 oy=0; if [ -n "$geom" ]; then ox=$(echo "$geom" | cut -d+ -f2); oy=$(echo "$geom" | cut -d+ -f3); fi
  tesseract "$tmp/in.png" - --psm 11 tsv 2>/dev/null | awk -F'\t' -v s="$scale" -v ox="$ox" -v oy="$oy" \
    'NR>1 && $12 ~ /[^ ]/ && $11 > 30 {printf "  %-20s conf=%3d box=%dx%d+%d+%d\n", $12, $11, $9*100/s, $10*100/s, ox+$7*100/s, oy+$8*100/s}'
else
  tesseract "$tmp/in.png" - --psm 11 2>/dev/null | tr -s '\n' | sed 's/^/  /'
fi
