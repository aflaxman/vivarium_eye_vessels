#!/bin/bash
# The 3 mm field of eye 6001 built with less tissue round it (a smaller halo, a smaller margin, a constant of the
# code at 0) against the default build, piece by piece over what the smaller build saves.
#   queue_reach_compare.sh DESIGN [DESIGN ...]
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
R=$J/work/rules; mkdir -p "$R"
for design in "$@"; do
  for built in "$J/nets/$design"/6001_fovea3_*.build.json; do
    [ -f "$built" ] || continue
    variant=$(basename "$built" .build.json); variant=${variant#6001_fovea3_}
    case "$variant" in hash*) continue;; esac
    [ -f "$R/reach_${design}_$variant.json" ] || "$HERE/run1.sh" "$HERE/same_tissue.py" "$J/nets/$design/6001_fovea3_$variant" "$J/nets/$design/6001_fovea3" "$R/reach_${design}_$variant.json" > "$R/reach_${design}_$variant.out" 2>&1
    # the same over the field proper alone (what a designer's own test of reach looked at)
    [ -f "$R/reachfield_${design}_$variant.json" ] || "$HERE/run1.sh" "$HERE/same_tissue.py" "$J/nets/$design/6001_fovea3_$variant" "$J/nets/$design/6001_fovea3" "$R/reachfield_${design}_$variant.json" --region field > "$R/reachfield_${design}_$variant.out" 2>&1
  done
  echo "$(date -u +%H:%M:%S) reach compared: $design"
done
