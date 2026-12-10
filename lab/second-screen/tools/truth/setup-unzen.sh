#!/usr/bin/env -S nix shell --builders '' nixpkgs#bash nixpkgs#coreutils nixpkgs#gnused --command bash
# setup-unzen.sh: make the truth stage's own work folder on unzen, ~/build/musashi-truth/.
#
# It copies (reads only) Simon's Musashi harness, its TCP helper and its flake from ~/build/musashi/
# and the test saves and marker pictures it needs. It never writes to ~/build/musashi*, ~/recomp/ or any
# widescreen folder. Everything this stage makes on unzen lives under ~/build/musashi-truth/.
# Run on unzen: ~/build/musashi-truth/tools/setup-unzen.sh
set -euo pipefail
[ "$(hostname)" = unzen ] || { echo "setup-unzen: run this on unzen" >&2; exit 1; }
SRC=$HOME/build/musashi
DST=$HOME/build/musashi-truth
mkdir -p "$DST"/{work,saves,refs,plans,tools,evidence}
for f in bfm-harness bfm-tcp flake.nix flake.lock; do
  cp --no-preserve=ownership "$SRC/$f" "$DST/$f"
done
chmod +x "$DST/bfm-harness" "$DST/bfm-tcp"
echo "harness copied from $SRC at $(git -C "$SRC" rev-parse --short HEAD)" >"$DST/HARNESS-ORIGIN"
# Marker pictures (game pictures: they stay on unzen) and the base test saves.
cp "$SRC"/refs/*.png "$DST/refs/"
for s in forest-start forest-stream opening-castle menu-config; do
  for e in pst png slot; do cp "$SRC/saves/$s.$e" "$DST/saves/"; done
done
ls -la "$DST" "$DST/saves" "$DST/refs"
