#!/bin/bash
# Round 3, judge A: the rule tests of the prototype "combined", one process after the other (resumable:
# a field that is there is not built again, a comparison that is there is not made again).
#   q3_rules.sh
# For each of ten eyes (6001 to 6008, 6101, 6102): the 3 mm field at the fovea (built again with the judge's
# unchanged copy of the prototype, under a PYTHONHASHSEED that changes with the eye), the 4 mm field about
# (0.5, 0), the 6 mm field at the fovea and the 3 mm field about (0.137, -0.291); then piece by piece
# (same_tissue.py, the round 2 judge's, unchanged) concentric (3 mm in 6 mm), shifted (3 mm against 4 mm) and odd
# (odd 3 mm in 6 mm), each over the field proper and over what is saved. The files of the 6 mm and of the odd
# fields are deleted when their comparisons are recorded (their records of cost and their checksums stay).
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
D=combined
B=$HERE/build.sh; R=$J/work/rules; N=$J/nets/$D
mkdir -p "$R"
cmp() { # cmp NAME PREFIX_A PREFIX_B REGION
  [ -f "$R/$1.json" ] && return 0
  [ -f "$2_segments.parquet" ] && [ -f "$3_segments.parquet" ] || { echo "$(date -u +%H:%M:%S) MISSING for $1"; return 1; }
  "$HERE/run1.sh" "$HERE/same_tissue.py" "$2" "$3" "$R/$1.json" --region "$4" > "$R/$1.out" 2>&1
}
drop() { # the four files of one network, by name (the record NAME.build.json stays)
  for suffix in _nodes.parquet _segments.parquet _layers.npz .json; do [ -f "$N/$1$suffix" ] && rm -f "$N/$1$suffix"; done
}
# 1. the same bytes from two fresh processes, and the delivered files again
HASHSEED=0 $B $D 6001 3.0 6001_fovea3
HASHSEED=4242 $B $D 6001 3.0 6001_fovea3_hash4242
for seed in 6001 6002 6003 6004 6005 6006 6007 6008 6101 6102; do
  HASHSEED=$((seed % 97 + 1)) $B $D $seed 3.0 ${seed}_fovea3          # 6001 is there already (hash seed 0)
  HASHSEED=$((seed % 89 + 100)) $B $D $seed 4.0 ${seed}_m4 --centre 0.5 0.0
  HASHSEED=$((seed % 83 + 200)) $B $D $seed 6.0 ${seed}_fovea6
  HASHSEED=$((seed % 79 + 300)) $B $D $seed 3.0 ${seed}_odd3 --centre 0.137 -0.291
  for region in field saved; do
    cmp same_${D}_${seed}_$region  "$N/${seed}_fovea3" "$N/${seed}_fovea6" $region
    cmp shift_${D}_${seed}_$region "$N/${seed}_fovea3" "$N/${seed}_m4" $region
    cmp odd_${D}_${seed}_$region   "$N/${seed}_odd3"   "$N/${seed}_fovea6" $region
  done
  if [ -f "$R/same_${D}_${seed}_saved.json" ] && [ -f "$R/odd_${D}_${seed}_saved.json" ] && [ -f "$R/same_${D}_${seed}_field.json" ] && [ -f "$R/odd_${D}_${seed}_field.json" ]; then
    drop ${seed}_fovea6; drop ${seed}_odd3
  fi
  echo "$(date -u +%H:%M:%S) eye $seed: $(for k in same shift odd; do for region in field saved; do printf '%s_%s ' $k $region; "$PY" -c "
import json,sys
r=json.load(open(sys.argv[1]))
print('/'.join(str(r[w].get('without_the_same_piece'))+'+'+str(r[w].get('with_another_lumen'))+'+'+str(r[w].get('with_another_kind_bed_or_role')) for w in ('a_in_b','b_in_a')), end='  ')" "$R/${k}_${D}_${seed}_$region.json" 2>/dev/null; done; done)"
done
# 2. the unseen eyes that are not built yet
for seed in 6103 6104; do HASHSEED=$((seed % 97 + 1)) $B $D $seed 3.0 ${seed}_fovea3; done
echo "$(date -u +%H:%M:%S) q3_rules done"
