#!/bin/bash
# Round 3, judge A: reach. The 3 mm field at the fovea built with less tissue round what is saved (a smaller halo)
# against the default build (halo 1.0 mm), piece by piece over what is saved and over the field proper.
# Halo 0.6 mm: twelve eyes; 0.3 mm: four eyes; none: eye 6001. Eye 6201 (the eye in which the builder saw pieces
# change with a halo of 0.6 mm) is built here for the first time by this judge. The files of the smaller builds are
# deleted when their comparisons are recorded.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
D=combined
B=$HERE/build.sh; R=$J/work/rules; N=$J/nets/$D
cmp() { [ -f "$R/$1.json" ] && return 0; "$HERE/run1.sh" "$HERE/same_tissue.py" "$2" "$3" "$R/$1.json" --region "$4" > "$R/$1.out" 2>&1; }
drop() { for suffix in _nodes.parquet _segments.parquet _layers.npz; do   # the description NAME.json stays (it holds the record of the removal)
  [ -f "$N/$1$suffix" ] && rm -f "$N/$1$suffix"; done; }
one() { # one SEED HALO
  local seed=$1 halo=$2
  [ -f "$R/reach_${D}_${seed}_halo$halo.json" ] && [ -f "$R/reachfield_${D}_${seed}_halo$halo.json" ] && return 0
  HASHSEED=$((seed % 97 + 1)) $B $D $seed 3.0 ${seed}_fovea3
  HASHSEED=$((seed % 71 + 400)) $B $D $seed 3.0 ${seed}_fovea3_halo$halo --halo $halo
  cmp reach_${D}_${seed}_halo$halo "$N/${seed}_fovea3_halo$halo" "$N/${seed}_fovea3" saved
  cmp reachfield_${D}_${seed}_halo$halo "$N/${seed}_fovea3_halo$halo" "$N/${seed}_fovea3" field
  [ -f "$R/reach_${D}_${seed}_halo$halo.json" ] && [ -f "$R/reachfield_${D}_${seed}_halo$halo.json" ] && drop ${seed}_fovea3_halo$halo
  echo "$(date -u +%H:%M:%S) $seed halo $halo: $(head -c 400 "$R/reach_${D}_${seed}_halo$halo.out" | tr '\n' ' ')"
}
for seed in 6001 6002 6003 6004 6005 6006 6007 6008 6101 6102 6103 6104 6201; do one $seed 0.6; done
for seed in 6001 6101 6102 6104 6201; do one $seed 0.3; done
one 6001 0.0
echo "$(date -u +%H:%M:%S) q3_reach done"
