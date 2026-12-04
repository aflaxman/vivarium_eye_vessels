#!/bin/bash
# Round 3, judge A: what follows the rule tests, in order. Every step is resumable.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
D=combined
until grep -q "q3_rules done" "$J/work/q3_rules.out"; do sleep 10; done
"$HERE/q3_reach.sh" > "$J/work/q3_reach.out" 2>&1
"$HERE/q3_box.sh" > "$J/work/q3_box.out" 2>&1
"$HERE/queue_measures.sh" $D > "$J/work/queue_measures.out" 2>&1
mkdir -p "$J/work/flow"
for seed in 6001 6006; do
  prefix=$("$PY" "$HERE/manifest.py" "$D" | awk -F'\t' -v n="${seed}_fovea3" '$2==n{print $3}')
  [ -f "$J/work/flow/${D}_${seed}_fovea3.json" ] || "$HERE/run1.sh" "$HERE/flow_solve.py" "$D" ${seed}_fovea3 "$prefix" "$J/work/flow/${D}_${seed}_fovea3.json" --eye-cache "$J/build/cache_shared" --save-flow "$J/work/flow/${D}_${seed}_fovea3_flow.npz" > "$J/work/flow/${D}_${seed}_fovea3.out" 2>&1
  "$HERE/run1.sh" "$HERE/check_dead_against_flow.py" "$D" "$prefix" "$J/work/flow/${D}_${seed}_fovea3_flow.npz" > "$J/work/flow/${D}_${seed}_dead_against_flow.out" 2>&1
  echo "$(date -u +%H:%M:%S) flow $seed done"
done
"$HERE/q3_third.sh" $D > "$J/work/q3_third.out" 2>&1
echo "$(date -u +%H:%M:%S) q3_chain done"
