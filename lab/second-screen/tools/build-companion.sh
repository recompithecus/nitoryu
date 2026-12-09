#!/usr/bin/env nix-shell
#! nix-shell -i bash -p bash
# On aka: build the x86_64 companion from companion/ (a verbatim copy of the Dread lab's
# companion) and leave the result link at companion/result.
set -euo pipefail
cd "$(dirname "$0")/../companion"
nix build --impure --out-link result \
  --expr '(import <nixpkgs> {}).callPackage ./package.nix {}'
readlink -f result/bin/botw-companion
