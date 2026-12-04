#!/bin/bash
# Round 3, judge B: more rule tests. (1) The bound of the removal of vessels on no way by its own check, with
# cuts 0.7 down to 0.05 mm outside the saved edge (judge A's r3prune_reach.py: the prototype's own
# prune_check_shrink, nothing else changed). (2) Two eyes nobody has built (6301, 6302): the 3 mm field at the
# fovea against the 4 mm field about (0.5, 0), and the wiring of the 3 mm field.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
D=combined
B=$HERE/build.sh; R=$J/work/rules; N=$J/nets/$D
export PYTHONPATH=$ENGINE:$KIT:$J/build/$D/proto
for seed in 6001 6003 6006 6007 6101 6102 6103 6104; do
  PYTHONHASHSEED=$((seed % 61 + 900)) flock "$J/work/.lock" nice -n 15 "$PY" "$HERE/r3prune_reach.py" "$J/build/$D/proto" "$J/work/prune_reach.json" $seed >> "$J/work/prune_reach.out" 2>&1
  echo "$(date -u +%H:%M:%S) prune reach $seed: $(tail -1 "$J/work/prune_reach.out" | cut -c1-300)"
done
for seed in 6301 6302; do
  HASHSEED=$((seed % 97 + 1)) $B $D $seed 3.0 ${seed}_fovea3
  HASHSEED=$((seed % 89 + 500)) $B $D $seed 4.0 ${seed}_m4 --centre 0.5 0.0
  for region in field saved; do
    [ -f "$R/shift_${D}_${seed}_$region.json" ] || "$HERE/run1.sh" "$HERE/same_tissue.py" "$N/${seed}_fovea3" "$N/${seed}_m4" "$R/shift_${D}_${seed}_$region.json" --region $region > "$R/shift_${D}_${seed}_$region.out" 2>&1
  done
  "$HERE/run1.sh" "$HERE/measure_net.py" "$D" "${seed}_fovea3" "$N/${seed}_fovea3" "$J/work/m/$D/${seed}_fovea3.json" --parts basic,strands,zone,wiring >> "$J/work/m/$D/${seed}_fovea3.log" 2>&1
  echo "$(date -u +%H:%M:%S) new eye $seed: $(head -c 300 "$R/shift_${D}_${seed}_saved.out" | tr '\n' ' ')"
done
echo "$(date -u +%H:%M:%S) qb_more done"
