#!/bin/bash
# grow the eyes with the pinned engine into build/cache_shared (one process at a time, nice 15); skipped when cached
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
export PYTHONPATH=$ENGINE:$KIT:$J/build/nfl2/proto
for seed in "$@"; do
  if [ -f "$J/build/cache_shared/eye$seed.pkl" ]; then continue; fi
  waitload
  flock "$J/work/.lock" nice -n 15 "$PY" "$J/build/nfl2/proto/grow.py" "$seed" 2>> "$J/work/grow.log"
  echo "$(date -u +%H:%M:%S) grown $seed load $(cut -d' ' -f1 /proc/loadavg)" >> "$J/work/grow.log"
done
