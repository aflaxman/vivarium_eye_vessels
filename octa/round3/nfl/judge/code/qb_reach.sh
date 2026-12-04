#!/bin/bash
# Round 3, judge B: reach. The 3 mm field at the fovea built with another halo (tissue that is built round what is
# saved and not saved; default 1.0 mm) against the default build, piece by piece over what is saved
# (r3reach_depth.py: how far from the edge of the built box the farthest change lies) and over the field proper
# and what is saved (same_tissue.py). The default build is the delivered network for eyes 6001 to 6008 and this
# judge's build for the unseen eyes. The files of a build are deleted when its comparisons are recorded.
#   qb_reach.sh HALO SEED [SEED ...]
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
D=combined
B=$HERE/build.sh; R=$J/work/rules; N=$J/nets/$D; DEL=$S/round3/combined/networks
mkdir -p "$J/work/reach"
halo=$1; shift
for seed in "$@"; do
  if [ $seed -le 6008 ]; then T=$DEL/eye${seed}_3mm_fovea; else T=$N/${seed}_fovea3; fi
  name=${seed}_fovea3_halo$halo
  [ -f "$J/work/reach/${D}_$name.json" ] && [ -f "$R/reach_${D}_${seed}_halo${halo}_field.json" ] && continue
  [ -f "${T}_segments.parquet" ] || HASHSEED=$((seed % 97 + 1)) $B $D $seed 3.0 ${seed}_fovea3
  rm -f "$N/$name.build.json"
  HASHSEED=$((seed % 71 + 800)) $B $D $seed 3.0 $name --halo $halo
  "$HERE/run1.sh" "$HERE/r3reach_depth.py" "$N/$name" "$T" "$J/work/reach/${D}_$name.json" > "$J/work/reach/${D}_$name.out" 2>&1
  "$HERE/run1.sh" "$HERE/same_tissue.py" "$N/$name" "$T" "$R/reach_${D}_${seed}_halo${halo}_field.json" --region field > "$R/reach_${D}_${seed}_halo${halo}_field.out" 2>&1
  if [ -f "$J/work/reach/${D}_$name.json" ] && [ -f "$R/reach_${D}_${seed}_halo${halo}_field.json" ]; then
    for suffix in _nodes.parquet _segments.parquet _layers.npz; do rm -f "$N/$name$suffix"; done
  fi
  echo "$(date -u +%H:%M:%S) $seed halo $halo: $(tr '\n' ' ' < "$J/work/reach/${D}_$name.out" | cut -c1-420)"
done
echo "$(date -u +%H:%M:%S) qb_reach $halo done"
