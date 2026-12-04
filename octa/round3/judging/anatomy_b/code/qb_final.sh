#!/bin/bash
# Round 3, judge B, 19:50: (1) the 6 mm field of eye 6004, in whose description the removal reports 21 pieces left
# standing on no way in what is saved, built again and its wiring measured (measure_net.py, part wiring);
# (2) the refiner's other two unseen eyes, 6201 and 6202, built and their wiring measured (his claim for B1).
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
D=combined; N=$J/nets/$D
rm -f "$N/6004_fovea6.build.json"
HASHSEED=31 "$HERE/build.sh" $D 6004 6.0 6004_fovea6
"$HERE/run1.sh" "$HERE/measure_net.py" "$D" "6004_fovea6" "$N/6004_fovea6" "$J/work/m/$D/6004_fovea6.json" --parts wiring >> "$J/work/m/$D/6004_fovea6.log" 2>&1
for seed in 6201 6202; do
  HASHSEED=$((seed % 97 + 1)) "$HERE/build.sh" $D $seed 3.0 ${seed}_fovea3
  "$HERE/run1.sh" "$HERE/measure_net.py" "$D" "${seed}_fovea3" "$N/${seed}_fovea3" "$J/work/m/$D/${seed}_fovea3.json" --parts basic,strands,zone,wiring >> "$J/work/m/$D/${seed}_fovea3.log" 2>&1
done
echo "$(date -u +%H:%M:%S) final done"
