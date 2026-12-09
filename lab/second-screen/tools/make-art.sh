#!/usr/bin/env bash
# On aka: draw every glyph sheet and placeholder sprite into view/art/ (no game data).
# Run from zao: tools/aka.sh tools/make-art.sh, then fetch view/art/ back with rsync.
set -euo pipefail
cd "$(dirname "$0")/.."
timeout 300 tools/make-font.py
timeout 300 tools/make-placeholders.py >/dev/null
ls view/art
