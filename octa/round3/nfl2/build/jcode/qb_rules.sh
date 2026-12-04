#!/bin/bash
# Round 3, judge B: the rule tests of the refined prototype "combined" (v2), one process after the other
# (resumable). The delivered 3 mm fields of eyes 6001 to 6008 are compared, piece by piece (same_tissue.py, the
# round 2 judge's, unchanged), with fields this judge builds with an unchanged copy of the prototype: the 6 mm
# field at the fovea (concentric), the 4 mm field about (0.5, 0) (shifted) and a 3 mm field about
# (0.137, -0.291) against the 6 mm field (odd); each over the field proper and over what is saved. For the unseen
# eyes 6101 and 6102 the 3 mm field is built here too. Every build is a fresh process under its own PYTHONHASHSEED.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
D=combined
B=$HERE/build.sh; R=$J/work/rules; N=$J/nets/$D; DEL=$S/round3/combined/networks
mkdir -p "$R"
cmp() { # cmp NAME PREFIX_A PREFIX_B REGION
  [ -f "$R/$1.json" ] && return 0
  [ -f "$2_segments.parquet" ] && [ -f "$3_segments.parquet" ] || { echo "$(date -u +%H:%M:%S) MISSING for $1"; return 1; }
  "$HERE/run1.sh" "$HERE/same_tissue.py" "$2" "$3" "$R/$1.json" --region "$4" > "$R/$1.out" 2>&1
}
drop() { for suffix in _nodes.parquet _segments.parquet _layers.npz; do [ -f "$N/$1$suffix" ] && rm -f "$N/$1$suffix"; done; }
three() { # three SEED : prefix of its 3 mm field at the fovea
  if [ $1 -le 6008 ]; then echo "$DEL/eye$1_3mm_fovea"; else echo "$N/$1_fovea3"; fi
}
# 1. the same bytes from two fresh processes, and the delivered files again
HASHSEED=0 $B $D 6001 3.0 6001_fovea3
HASHSEED=4242 $B $D 6001 3.0 6001_fovea3_hash4242
for seed in 6101 6102 6001 6002 6003 6004 6005 6006 6007 6008; do
  [ $seed -gt 6008 ] && HASHSEED=$((seed % 97 + 1)) $B $D $seed 3.0 ${seed}_fovea3
  HASHSEED=$((seed % 89 + 500)) NOREBUILD=$( [ -f "$R/shift_${D}_${seed}_saved.json" ] && echo 1 ) $B $D $seed 4.0 ${seed}_m4 --centre 0.5 0.0
  if ! { [ -f "$R/same_${D}_${seed}_saved.json" ] && [ -f "$R/odd_${D}_${seed}_saved.json" ] && [ -f "$R/same_${D}_${seed}_field.json" ] && [ -f "$R/odd_${D}_${seed}_field.json" ]; }; then
    HASHSEED=$((seed % 83 + 600)) $B $D $seed 6.0 ${seed}_fovea6
    HASHSEED=$((seed % 79 + 700)) $B $D $seed 3.0 ${seed}_odd3 --centre 0.137 -0.291
  fi
  T=$(three $seed)
  for region in field saved; do
    cmp same_${D}_${seed}_$region  "$T" "$N/${seed}_fovea6" $region
    cmp shift_${D}_${seed}_$region "$T" "$N/${seed}_m4" $region
    cmp odd_${D}_${seed}_$region   "$N/${seed}_odd3"   "$N/${seed}_fovea6" $region
  done
  if [ -f "$R/same_${D}_${seed}_saved.json" ] && [ -f "$R/odd_${D}_${seed}_saved.json" ] && [ -f "$R/same_${D}_${seed}_field.json" ] && [ -f "$R/odd_${D}_${seed}_field.json" ]; then
    drop ${seed}_fovea6; drop ${seed}_odd3
  fi
  echo "$(date -u +%H:%M:%S) eye $seed: $(for k in same shift odd; do for region in field saved; do printf '%s_%s ' $k $region; "$PY" -c "
import json,sys
r=json.load(open(sys.argv[1]))
print('/'.join(str(r[w].get('pieces'))+':'+str(r[w].get('without_the_same_piece'))+'+'+str(r[w].get('with_another_lumen'))+'+'+str(r[w].get('with_another_kind_bed_or_role')) for w in ('a_in_b','b_in_a')), end='  ')" "$R/${k}_${D}_${seed}_$region.json" 2>/dev/null; done; done)"
done
# 2. the unseen eyes that are not built yet
for seed in 6103 6104; do HASHSEED=$((seed % 97 + 1)) $B $D $seed 3.0 ${seed}_fovea3; done
echo "$(date -u +%H:%M:%S) qb_rules done"
