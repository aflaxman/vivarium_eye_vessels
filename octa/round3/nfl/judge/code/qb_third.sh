#!/bin/bash
# Round 3, judge B: the third dimension (judge A's r3third.py and r3planes.py, read first) and the flow solves.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
design=combined
mkdir -p "$J/work/third" "$J/work/planes" "$J/work/flow"
"$PY" "$HERE/manifest.py" "$design" | while IFS=$'\t' read -r g name prefix parts there; do
  [ "$there" = there ] || { echo "$(date -u +%H:%M:%S) MISSING $design $name"; continue; }
  [ "$g" = wide_6mm ] && continue
  if [ ! -f "$J/work/third/${design}_$name.json" ]; then
    "$HERE/run1.sh" "$HERE/r3third.py" "$design" "$name" "$prefix" "$J/work/third/${design}_$name.json" > "$J/work/third/${design}_$name.log" 2>&1
    echo "$(date -u +%H:%M:%S) third $design $name exit $?"
  fi
  if [ "$g" = nasal_window ] && [ ! -f "$J/work/planes/${design}_$name.json" ]; then
    "$HERE/run1.sh" "$HERE/r3planes.py" "$design" "$name" "$prefix" "$J/work/planes/${design}_$name.json" > "$J/work/planes/${design}_$name.log" 2>&1
    echo "$(date -u +%H:%M:%S) planes $design $name exit $?"
  fi
done
echo "$(date -u +%H:%M:%S) third done"
