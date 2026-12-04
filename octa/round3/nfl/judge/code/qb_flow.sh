#!/bin/bash
# Round 3, judge B: flow by the specification's solver and boundary conditions (flow_solve.py, the round 2 judge's,
# unchanged).   qb_flow.sh SEED [SEED ...]     (the delivered 3 mm field of 6001 to 6008, this judge's build of 61xx)
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
design=combined
mkdir -p "$J/work/flow"
for seed in "$@"; do
  if [ $seed -le 6008 ]; then prefix=$S/round3/combined/networks/eye${seed}_3mm_fovea; else prefix=$J/nets/$design/${seed}_fovea3; fi
  [ -f "$J/work/flow/${design}_${seed}_fovea3.json" ] && continue
  "$HERE/run1.sh" "$HERE/flow_solve.py" "$design" "${seed}_fovea3" "$prefix" "$J/work/flow/${design}_${seed}_fovea3.json" --eye-cache "$J/build/cache_shared" --save-flow "$J/work/flow/${design}_${seed}_fovea3_flow.npz" > "$J/work/flow/${design}_${seed}_fovea3.out" 2>&1
  echo "$(date -u +%H:%M:%S) flow $seed exit $? $(grep ' A not solved' "$J/work/flow/${design}_${seed}_fovea3.out" | cut -c1-260)"
  "$HERE/run1.sh" "$HERE/check_dead_against_flow.py" "$design" "$prefix" "$J/work/flow/${design}_${seed}_fovea3_flow.npz" > "$J/work/flow/${design}_${seed}_dead_against_flow.out" 2>&1
done
echo "$(date -u +%H:%M:%S) flow done: $*"
