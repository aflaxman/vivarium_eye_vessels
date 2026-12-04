#!/bin/bash
# Round 3, judge A: the reach of the removal by its own check, twelve eyes, one process per eye.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
export PYTHONPATH=$ENGINE:$KIT:$J/build/combined/proto
for seed in 6001 6002 6003 6004 6005 6006 6007 6008 6101 6102 6103 6104; do
  waitload
  PYTHONHASHSEED=$((seed % 61 + 600)) flock "$J/work/.lock" "$PY" "$HERE/r3prune_reach.py" "$J/build/combined/proto" "$J/work/prune_reach.json" $seed
  touch "$J/work/.last_end"
done
echo "$(date -u +%H:%M:%S) q3_prune done"
