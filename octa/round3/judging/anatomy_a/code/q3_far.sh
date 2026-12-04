#!/bin/bash
# Round 3, judge A: the same tissue in two fields away from the fovea (the task's tests are at the fovea; the
# prototype has to build any field). Two places: between the fovea and the nerve head, where the bed of the nerve
# fibre layer is thick (3 mm about (2.4, 0.3) against 4 mm about (2.7, 0.0)), and the specification's temporal
# field (3 mm about (-4.24, 4.24) against 4 mm about (-4.0, 4.5)). The smaller field's saved box lies inside the
# larger one's. Eyes given as arguments (default 6001 6101).
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
D=combined; B=$HERE/build.sh; R=$J/work/rules; N=$J/nets/$D
cmp() { [ -f "$R/$1.json" ] && return 0; [ -f "$2_segments.parquet" ] && [ -f "$3_segments.parquet" ] || { echo "$(date -u +%H:%M:%S) MISSING for $1"; return 1; }; "$HERE/run1.sh" "$HERE/same_tissue.py" "$2" "$3" "$R/$1.json" --region "$4" > "$R/$1.out" 2>&1; }
drop() { for suffix in _nodes.parquet _segments.parquet _layers.npz; do [ -f "$N/$1$suffix" ] && rm -f "$N/$1$suffix"; done; }
for seed in ${@:-6001 6101}; do
  HASHSEED=701 $B $D $seed 3.0 ${seed}_disc3 --centre 2.4 0.3
  HASHSEED=702 $B $D $seed 4.0 ${seed}_disc4 --centre 2.7 0.0
  HASHSEED=703 $B $D $seed 3.0 ${seed}_temp3 --centre -4.24 4.24
  HASHSEED=704 $B $D $seed 4.0 ${seed}_temp4 --centre -4.0 4.5
  for region in field saved; do
    cmp far_${D}_${seed}_disc_$region "$N/${seed}_disc3" "$N/${seed}_disc4" $region
    cmp far_${D}_${seed}_temp_$region "$N/${seed}_temp3" "$N/${seed}_temp4" $region
  done
  for place in disc temp; do
    echo "$(date -u +%H:%M:%S) $seed $place: $(head -c 420 "$R/far_${D}_${seed}_${place}_saved.out" | tr '\n' ' ')"
    [ -f "$R/far_${D}_${seed}_${place}_saved.json" ] && [ -f "$R/far_${D}_${seed}_${place}_field.json" ] && { drop ${seed}_${place}3; drop ${seed}_${place}4; }
  done
done
echo "$(date -u +%H:%M:%S) q3_far done"
