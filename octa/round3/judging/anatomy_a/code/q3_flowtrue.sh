#!/bin/bash
# Round 3, judge A (requirement C3): the 3 mm field of two eyes built with flow=True against the build without flow,
# piece by piece: does a solve change a piece, a lumen or a label?
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
D=combined; B=$HERE/build.sh; R=$J/work/rules; N=$J/nets/$D
for seed in 6001 6006; do
  HASHSEED=77 $B $D $seed 3.0 ${seed}_fovea3_flowtrue --flow
  for region in field saved; do
    [ -f "$R/flowtrue_${D}_${seed}_$region.json" ] || "$HERE/run1.sh" "$HERE/same_tissue.py" "$N/${seed}_fovea3_flowtrue" "$N/${seed}_fovea3" "$R/flowtrue_${D}_${seed}_$region.json" --region $region > "$R/flowtrue_${D}_${seed}_$region.out" 2>&1
  done
  echo "$(date -u +%H:%M:%S) flow=True $seed: $(head -c 300 "$R/flowtrue_${D}_${seed}_saved.out" | tr '\n' ' ')"
done
echo "$(date -u +%H:%M:%S) q3_flowtrue done"
