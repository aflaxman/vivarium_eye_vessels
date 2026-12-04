#!/bin/bash
# Round 3, judge A: the 3 mm field built with NO tissue beyond what is saved (halo 0) against the default build:
# every change with its distance from the edge of the built box (r3reach_depth.py). What changes farther than
# 1.0 mm from that edge is what a default build gets wrong inside what it saves. Also halo 0.3 and 0.6 again for
# the same account by distance. Eyes given as arguments (default: the eight eyes and 6101 to 6104).
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
D=combined; B=$HERE/build.sh; R=$J/work/reach; N=$J/nets/$D
mkdir -p "$R"
drop() { for suffix in _nodes.parquet _segments.parquet _layers.npz; do [ -f "$N/$1$suffix" ] && rm -f "$N/$1$suffix"; done; }
for halo in ${HALOS:-0.0}; do
  for seed in ${@:-6001 6002 6003 6004 6005 6006 6007 6008 6101 6102 6103 6104}; do
    [ -f "$R/depth_${seed}_halo$halo.json" ] && continue
    HASHSEED=$((seed % 97 + 1)) $B $D $seed 3.0 ${seed}_fovea3
    HASHSEED=$((seed % 71 + 400)) $B $D $seed 3.0 ${seed}_fovea3_halo$halo --halo $halo
    "$HERE/run1.sh" "$HERE/r3reach_depth.py" "$N/${seed}_fovea3_halo$halo" "$N/${seed}_fovea3" "$R/depth_${seed}_halo$halo.json" > "$R/depth_${seed}_halo$halo.out" 2>&1
    [ -f "$R/depth_${seed}_halo$halo.json" ] && drop ${seed}_fovea3_halo$halo
    echo "$(date -u +%H:%M:%S) $seed halo $halo: $(tr '\n' ' ' < "$R/depth_${seed}_halo$halo.out" | cut -c1-700)"
  done
done
echo "$(date -u +%H:%M:%S) q3_reach0 done"
