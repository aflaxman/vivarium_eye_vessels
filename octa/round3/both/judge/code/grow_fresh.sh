#!/bin/bash
# the judge's fresh eyes, one at a time
J=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/both/judge
for s in "$@"; do
  [ -f $J/cache/eye$s.pkl ] && continue
  ( ulimit -v 4000000; flock $J/work/.lock timeout 900 $J/py.sh $J/proto/grow.py $s ) >> $J/work/grow.log 2>&1
  echo "$(date -u +%H:%M:%S) eye $s grown: $(ls -la $J/cache/eye$s.pkl 2>/dev/null | awk '{print $5}') bytes" >> $J/work/grow.log
done
