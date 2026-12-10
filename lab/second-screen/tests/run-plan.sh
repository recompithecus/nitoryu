#!/usr/bin/env nix-shell
#! nix-shell -i bash -p bash nodejs python3
# On aka: the plan(w, h, hud) invariants and the drawing checks (A10).
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
python3 tests/states.py > "$tmp/states.json"
STATES="$tmp/states.json" timeout 120 node tests/test-plan.js
STATES="$tmp/states.json" timeout 120 node tests/test-r5.js
