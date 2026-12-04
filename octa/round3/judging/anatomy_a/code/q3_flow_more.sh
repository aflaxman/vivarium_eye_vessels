#!/bin/bash
# Round 3, judge A: the flow solve (flow_solve.py, unchanged) for further eyes of "combined" given as arguments.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
D=combined
for seed in "$@"; do
  prefix=$("$PY" "$HERE/manifest.py" "$D" | awk -F'\t' -v n="${seed}_fovea3" '$2==n{print $3}')
  [ -f "$J/work/flow/${D}_${seed}_fovea3.json" ] || "$HERE/run1.sh" "$HERE/flow_solve.py" "$D" ${seed}_fovea3 "$prefix" "$J/work/flow/${D}_${seed}_fovea3.json" --eye-cache "$J/build/cache_shared" > "$J/work/flow/${D}_${seed}_fovea3.out" 2>&1
  echo "$(date -u +%H:%M:%S) flow $seed exit $?"
done
echo "$(date -u +%H:%M:%S) q3_flow_more done: $*"
