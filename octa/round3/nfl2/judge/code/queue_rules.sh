#!/bin/bash
# The piece-by-piece comparisons of the rules, for the designs given (resumable only in that each is quick).
#   queue_rules.sh DESIGN [DESIGN ...]
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
R=$J/work/rules; mkdir -p "$R"
for design in "$@"; do
  small=$("$PY" "$HERE/manifest.py" "$design" | awk -F'\t' '$2=="6001_fovea3"{print $3}')
  large=$("$PY" "$HERE/manifest.py" "$design" | awk -F'\t' '$2=="6001_fovea6"{print $3}')
  for region in saved field; do
    "$HERE/run1.sh" "$HERE/same_tissue.py" "$small" "$large" "$R/same_${design}_6001_$region.json" --region $region > "$R/same_${design}_6001_$region.out" 2>&1
    "$HERE/run1.sh" "$HERE/same_tissue.py" "$J/nets/$design/6101_fovea3" "$J/nets/$design/6101_fovea6" "$R/same_${design}_6101_$region.json" --region $region > "$R/same_${design}_6101_$region.out" 2>&1
    "$HERE/run1.sh" "$HERE/same_tissue.py" "$J/nets/$design/6102_fovea3" "$J/nets/$design/6102_fovea6" "$R/same_${design}_6102_$region.json" --region $region > "$R/same_${design}_6102_$region.out" 2>&1
  done
  for halo in 0.0 0.3 0.6; do
    [ -f "$J/nets/$design/6001_fovea3_halo$halo.json" ] || continue
    "$HERE/run1.sh" "$HERE/same_tissue.py" "$J/nets/$design/6001_fovea3_halo$halo" "$J/nets/$design/6001_fovea3" "$R/reach_${design}_halo$halo.json" > "$R/reach_${design}_halo$halo.out" 2>&1
  done
  echo "$(date -u +%H:%M:%S) rules compared: $design"
done
