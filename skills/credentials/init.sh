#!/bin/bash
# Usage: init.sh [file ...]
# Creates <repo>/.credentials/ (ignoring itself) and reports which of the given
# files are present. Checks only whether files exist; never reads them.
set -euo pipefail
root=$(git rev-parse --show-toplevel)
dir="$root/.credentials"
mkdir -p "$dir"
chmod 700 "$dir"
[ -f "$dir/.gitignore" ] || printf '*\n' > "$dir/.gitignore"
git -C "$root" check-ignore -q "$dir/probe" || { echo "error: $dir is not ignored by git"; exit 1; }
echo "credentials folder: $dir"
for f in "$@"; do
  if [ -f "$dir/$f" ]; then echo "  present  $f"; else echo "  missing  $f"; fi
done
