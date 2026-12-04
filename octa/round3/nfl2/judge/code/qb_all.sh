#!/bin/bash
# Round 3, judge B: ONE queue for everything that is left on the anatomy side, in the order of what matters (written
# at 19:14, when three queues of mine were taking turns on one lock and the rule tests were the ones that waited).
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
D=combined
B=$HERE/build.sh; R=$J/work/rules; N=$J/nets/$D; DEL=$S/round3/combined/networks
cmp() { [ -f "$R/$1.json" ] && return 0; [ -f "$2_segments.parquet" ] && [ -f "$3_segments.parquet" ] || { echo "$(date -u +%H:%M:%S) MISSING for $1"; return 1; }
  "$HERE/run1.sh" "$HERE/same_tissue.py" "$2" "$3" "$R/$1.json" --region "$4" > "$R/$1.out" 2>&1; }
drop() { for suffix in _nodes.parquet _segments.parquet _layers.npz; do [ -f "$N/$1$suffix" ] && rm -f "$N/$1$suffix"; done; }
three() { if [ $1 -le 6008 ]; then echo "$DEL/eye$1_3mm_fovea"; else echo "$N/$1_fovea3"; fi; }
line() { echo "$(date -u +%H:%M:%S) eye $1: $(for k in same shift odd; do for region in field saved; do [ -f "$R/${k}_${D}_$1_$region.json" ] || continue; printf '%s_%s ' $k $region; "$PY" -c "
import json,sys
r=json.load(open(sys.argv[1]))
print('/'.join(str(r[w].get('pieces'))+':'+str(r[w].get('without_the_same_piece'))+'+'+str(r[w].get('with_another_lumen'))+'+'+str(r[w].get('with_another_kind_bed_or_role')) for w in ('a_in_b','b_in_a')), end='  ')" "$R/${k}_${D}_$1_$region.json" 2>/dev/null; done; done)"; }
# 1. rules: concentric, shifted and odd for 6002, 6003, 6006, 6007; shifted only for 6004, 6005, 6008 (time)
for seed in 6002 6003 6006 6007; do
  HASHSEED=$((seed % 89 + 500)) $B $D $seed 4.0 ${seed}_m4 --centre 0.5 0.0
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
  [ -f "$R/same_${D}_${seed}_saved.json" ] && [ -f "$R/odd_${D}_${seed}_saved.json" ] && [ -f "$R/same_${D}_${seed}_field.json" ] && [ -f "$R/odd_${D}_${seed}_field.json" ] && { drop ${seed}_fovea6; drop ${seed}_odd3; }
  line $seed
done
for seed in 6004 6005 6008 6301 6302; do
  [ $seed -gt 6008 ] && HASHSEED=$((seed % 97 + 1)) $B $D $seed 3.0 ${seed}_fovea3
  HASHSEED=$((seed % 89 + 500)) $B $D $seed 4.0 ${seed}_m4 --centre 0.5 0.0
  T=$(three $seed)
  for region in field saved; do cmp shift_${D}_${seed}_$region "$T" "$N/${seed}_m4" $region; done
  line $seed
done
for seed in 6103 6104; do HASHSEED=$((seed % 97 + 1)) $B $D $seed 3.0 ${seed}_fovea3; done
echo "$(date -u +%H:%M:%S) rules done"
# 2. the measurements
"$HERE/qb_measures.sh" eight_eyes_3mm nasal_window
"$HERE/qb_third.sh"
"$HERE/qb_flow.sh" 6001 6102
"$HERE/qb_measures.sh" unseen_3mm
for seed in 6301 6302; do
  "$HERE/run1.sh" "$HERE/measure_net.py" "$D" "${seed}_fovea3" "$N/${seed}_fovea3" "$J/work/m/$D/${seed}_fovea3.json" --parts basic,strands,zone,wiring >> "$J/work/m/$D/${seed}_fovea3.log" 2>&1
done
"$HERE/qb_third.sh"
# 3. reach, C3, cost, the 6 mm field
"$HERE/qb_reach.sh" 0.8 6007 6003
"$HERE/qb_reach.sh" 1.5 6101 6007
HASHSEED=77 $B $D 6102 3.0 6102_fovea3_flowtrue --flow
"$HERE/run1.sh" "$HERE/same_tissue.py" "$N/6102_fovea3_flowtrue" "$N/6102_fovea3" "$R/flowtrue_${D}_6102_saved.json" --region saved > "$R/flowtrue_${D}_6102_saved.out" 2>&1
"$PY" - "$N" > "$J/work/flowtrue_6102.out" 2>&1 <<'PYEOF'
import sys, numpy as np, pandas as pd
n = sys.argv[1]
a, b = pd.read_parquet(f"{n}/6102_fovea3_flowtrue_segments.parquet"), pd.read_parquet(f"{n}/6102_fovea3_segments.parquet")
print("rows", len(a), len(b), "radius identical", bool(np.array_equal(a["radius"].to_numpy(), b["radius"].to_numpy())), "ends identical", bool(np.array_equal(a["a"].to_numpy(), b["a"].to_numpy()) and np.array_equal(a["b"].to_numpy(), b["b"].to_numpy())),
      "flow written for", int(np.isfinite(a["flow"]).sum()), "of", len(a), "| without flow=True:", int(np.isfinite(b["flow"]).sum()))
PYEOF
drop 6102_fovea3_flowtrue
"$HERE/qb_cost.sh"
"$HERE/qb_measures.sh" wide_6mm
echo "$(date -u +%H:%M:%S) all done"
