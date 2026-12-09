#!/usr/bin/env nix-shell
#! nix-shell -i bash -p bash nodejs
# On aka: the plan(w, h) invariants.
set -euo pipefail
cd "$(dirname "$0")/.."
timeout 60 node tests/test-plan.js
