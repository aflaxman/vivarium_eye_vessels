#!/bin/bash
# Round 3, judge A: the third dimension of each bed (r3third.py) on every network of the manifest.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
for design in "$@"; do
  mkdir -p "$J/work/third"
  "$PY" "$HERE/manifest.py" "$design" | while IFS=$'\t' read -r g name prefix parts there; do
    [ "$there" = there ] || { echo "$(date -u +%H:%M:%S) MISSING $design $name"; continue; }
    [ "$g" = wide_6mm ] && continue
    [ -f "$J/work/third/${design}_$name.json" ] && continue
    "$HERE/run1.sh" "$HERE/r3third.py" "$design" "$name" "$prefix" "$J/work/third/${design}_$name.json" > "$J/work/third/${design}_$name.log" 2>&1
    echo "$(date -u +%H:%M:%S) third $design $name exit $?"
  done
done
echo "$(date -u +%H:%M:%S) q3_third done: $*"
