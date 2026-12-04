#!/bin/bash
# Round 3, judge B: the round 2 judge's measurements (measure_net.py, unchanged) on the networks of the manifest
# of "combined", group by group.   qb_measures.sh GROUP [GROUP ...]   (eight_eyes_3mm nasal_window unseen_3mm wide_6mm)
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
design=combined
mkdir -p "$J/work/m/$design"
for group in "$@"; do
  "$PY" "$HERE/manifest.py" "$design" | while IFS=$'\t' read -r g name prefix parts there; do
    [ "$g" = "$group" ] || continue
    if [ "$there" != there ]; then echo "$(date -u +%H:%M:%S) MISSING $design $name"; continue; fi
    "$HERE/run1.sh" "$HERE/measure_net.py" "$design" "$name" "$prefix" "$J/work/m/$design/$name.json" --parts "$parts" >> "$J/work/m/$design/$name.log" 2>&1
    echo "$(date -u +%H:%M:%S) $design $name exit $? $(grep -c ' s$' "$J/work/m/$design/$name.log") parts"
  done
done
echo "$(date -u +%H:%M:%S) measures done: $*"
