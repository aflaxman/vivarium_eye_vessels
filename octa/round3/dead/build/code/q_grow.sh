#!/bin/bash
# grow the new shaping eyes one at a time (resumable: an eye that is cached is not grown again)
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
for s in "$@"; do
  if [ -e $B/cache/eye$s.pkl ]; then continue; fi
  t0=$(date +%s)
  TIMEOUT=1500 run1 proto0 $B/proto0/grow.py $s >> $B/work/grow.log 2>&1
  echo "$(date -u +%H:%M:%S) eye $s rc=$? $(( $(date +%s) - t0 )) s load $(cut -d' ' -f1 /proc/loadavg)" >> $B/work/grow.log
done
echo "$(date -u +%H:%M:%S) grow queue done" >> $B/work/grow.log
