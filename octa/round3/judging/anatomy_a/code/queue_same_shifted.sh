#!/bin/bash
# Same tissue in two fields with different centres: the 3 mm field at the fovea against the 4 mm field at (0.5, 0)
# of the same eye, piece by piece over the field proper of the smaller (eyes 6001 to 6008).
#   queue_same_shifted.sh DESIGN [DESIGN ...]
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
R=$J/work/rules; mkdir -p "$R"
for design in "$@"; do
  for seed in 6001 6002 6003 6004 6005 6006 6007 6008; do
    small=$("$PY" "$HERE/manifest.py" "$design" | awk -F'\t' -v n="${seed}_fovea3" '$2==n{print $3}')
    large=$J/nets/$design/${seed}_m4
    [ -f "$large.build.json" ] && [ -f "$small.json" ] || { echo "$(date -u +%H:%M:%S) MISSING $design $seed"; continue; }
    [ -f "$R/shift_${design}_${seed}_field.json" ] && continue
    "$HERE/run1.sh" "$HERE/same_tissue.py" "$small" "$large" "$R/shift_${design}_${seed}_field.json" --region field > "$R/shift_${design}_${seed}_field.out" 2>&1
  done
  echo "$(date -u +%H:%M:%S) shifted fields compared: $design"
done
