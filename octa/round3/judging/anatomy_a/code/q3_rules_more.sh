#!/bin/bash
# Round 3, judge A: the same comparisons as q3_rules.sh (concentric, shifted, odd; field proper and what is saved)
# for further eyes given as arguments. The descriptions of the dropped networks stay.
#   q3_rules_more.sh SEED [SEED ...]
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
D=combined
B=$HERE/build.sh; R=$J/work/rules; N=$J/nets/$D
cmp() { [ -f "$R/$1.json" ] && return 0; [ -f "$2_segments.parquet" ] && [ -f "$3_segments.parquet" ] || { echo "$(date -u +%H:%M:%S) MISSING for $1"; return 1; }; "$HERE/run1.sh" "$HERE/same_tissue.py" "$2" "$3" "$R/$1.json" --region "$4" > "$R/$1.out" 2>&1; }
drop() { for suffix in _nodes.parquet _segments.parquet _layers.npz; do [ -f "$N/$1$suffix" ] && rm -f "$N/$1$suffix"; done; }
for seed in "$@"; do
  HASHSEED=$((seed % 97 + 1)) $B $D $seed 3.0 ${seed}_fovea3
  HASHSEED=$((seed % 89 + 100)) $B $D $seed 4.0 ${seed}_m4 --centre 0.5 0.0
  HASHSEED=$((seed % 83 + 200)) $B $D $seed 6.0 ${seed}_fovea6
  HASHSEED=$((seed % 79 + 300)) $B $D $seed 3.0 ${seed}_odd3 --centre 0.137 -0.291
  for region in field saved; do
    cmp same_${D}_${seed}_$region  "$N/${seed}_fovea3" "$N/${seed}_fovea6" $region
    cmp shift_${D}_${seed}_$region "$N/${seed}_fovea3" "$N/${seed}_m4" $region
    cmp odd_${D}_${seed}_$region   "$N/${seed}_odd3"   "$N/${seed}_fovea6" $region
  done
  if [ -f "$R/same_${D}_${seed}_saved.json" ] && [ -f "$R/odd_${D}_${seed}_saved.json" ] && [ -f "$R/same_${D}_${seed}_field.json" ] && [ -f "$R/odd_${D}_${seed}_field.json" ] && [ -f "$R/shift_${D}_${seed}_saved.json" ]; then
    drop ${seed}_fovea6; drop ${seed}_odd3; drop ${seed}_m4
  fi
  echo "$(date -u +%H:%M:%S) eye $seed: $(for k in same shift odd; do for region in field saved; do printf '%s_%s ' $k $region; "$PY" -c "
import json,sys
r=json.load(open(sys.argv[1]))
print('/'.join(str(r[w].get('without_the_same_piece'))+'+'+str(r[w].get('with_another_lumen'))+'+'+str(r[w].get('with_another_kind_bed_or_role')) for w in ('a_in_b','b_in_a')), end='  ')" "$R/${k}_${D}_${seed}_$region.json" 2>/dev/null; done; done)"
done
echo "$(date -u +%H:%M:%S) q3_rules_more done: $*"
