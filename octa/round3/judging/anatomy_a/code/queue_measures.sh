#!/bin/bash
# Every measurement of every network of the designs given, one process after the other. Resumable:
# a part of a network that is in its result file is not measured again.
#   queue_measures.sh DESIGN [DESIGN ...]
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
for group in eight_eyes_3mm nasal_window wide_6mm unseen_3mm; do
  for design in "$@"; do
    mkdir -p "$J/work/m/$design"
    "$PY" "$HERE/manifest.py" "$design" | while IFS=$'\t' read -r g name prefix parts there; do
      [ "$g" = "$group" ] || continue
      if [ "$there" != there ]; then echo "$(date -u +%H:%M:%S) MISSING $design $name"; continue; fi
      "$HERE/run1.sh" "$HERE/measure_net.py" "$design" "$name" "$prefix" "$J/work/m/$design/$name.json" --parts "$parts" > "$J/work/m/$design/$name.log" 2>&1
      echo "$(date -u +%H:%M:%S) $design $name exit $? $(grep -c ' s$' "$J/work/m/$design/$name.log") parts measured now"
    done
  done
done
echo "$(date -u +%H:%M:%S) measures done: $*"
