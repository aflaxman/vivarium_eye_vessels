#!/bin/bash
# Cost at scale: what dominates at 6 mm (profile), and a 12 mm field.
HERE=$(cd "$(dirname "$0")/.." && pwd)
P="$HERE/tools/py.sh"
ulimit -v 11500000
for D in "$@"; do
  LOG=$HERE/$D/logs/batch4.log
  : > $LOG
  run() { echo "### $* $(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg)" >> $LOG; timeout 2400 "$@" >> $LOG 2>&1; echo "### exit $?" >> $LOG; }
  run $P $HERE/tools/run_field.py $D 3011 0 0 6 3011_fovea6_profile --profile --no-save
  run $P $HERE/tools/run_field.py $D 3011 0 0 12 3011_fovea12
  run $P $HERE/tools/check_network.py $D 3011_fovea12
done
