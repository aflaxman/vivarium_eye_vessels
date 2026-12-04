#!/bin/bash
# Round 3, judge B, 19:46: the machine is quieter, so what was cut at 19:14 is done after all: the concentric and
# the odd field of eyes 6004, 6005, 6008; and more reach: halo 0.6 mm on eyes 6007 and 6003, halo 0.9 mm on 6003.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
D=combined
B=$HERE/build.sh; R=$J/work/rules; N=$J/nets/$D; DEL=$S/round3/combined/networks
cmp() { [ -f "$R/$1.json" ] && return 0; "$HERE/run1.sh" "$HERE/same_tissue.py" "$2" "$3" "$R/$1.json" --region "$4" > "$R/$1.out" 2>&1; }
drop() { for suffix in _nodes.parquet _segments.parquet _layers.npz; do [ -f "$N/$1$suffix" ] && rm -f "$N/$1$suffix"; done; }
"$HERE/qb_reach.sh" 0.6 6007 6003
"$HERE/qb_reach.sh" 0.9 6003
for seed in 6004 6005 6008; do
  HASHSEED=$((seed % 83 + 600)) $B $D $seed 6.0 ${seed}_fovea6
  HASHSEED=$((seed % 79 + 700)) $B $D $seed 3.0 ${seed}_odd3 --centre 0.137 -0.291
  for region in field saved; do
    cmp same_${D}_${seed}_$region "$DEL/eye${seed}_3mm_fovea" "$N/${seed}_fovea6" $region
    cmp odd_${D}_${seed}_$region  "$N/${seed}_odd3" "$N/${seed}_fovea6" $region
  done
  [ -f "$R/same_${D}_${seed}_saved.json" ] && [ -f "$R/odd_${D}_${seed}_saved.json" ] && [ -f "$R/same_${D}_${seed}_field.json" ] && [ -f "$R/odd_${D}_${seed}_field.json" ] && { drop ${seed}_fovea6; drop ${seed}_odd3; }
  echo "$(date -u +%H:%M:%S) eye $seed: $(cat "$R/same_${D}_${seed}_saved.out" "$R/odd_${D}_${seed}_saved.out" | tr '\n' ' ' | cut -c1-260)"
done
echo "$(date -u +%H:%M:%S) last done"
