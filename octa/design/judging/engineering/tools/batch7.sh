#!/bin/bash
# Odd fields: on the nerve head, inside the avascular zone, far out, tiny. Does it run, and is what comes out whole?
HERE=$(cd "$(dirname "$0")/.." && pwd)
P="$HERE/tools/py.sh"
for D in "$@"; do
  LOG=$HERE/$D/logs/batch7.log
  : > $LOG
  run() { echo "### $* $(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg)" >> $LOG; timeout 1200 "$@" >> $LOG 2>&1; echo "### exit $?" >> $LOG; }
  run $P $HERE/tools/run_field.py $D 3011 disc 0 1 edge_disc1
  run $P $HERE/tools/run_field.py $D 3011 0 0 0.6 edge_fovea0p6
  run $P $HERE/tools/run_field.py $D 3011 -9 0 1.5 edge_temporal9
  run $P $HERE/tools/run_field.py $D 3011 13 3 1.5 edge_far13
  run $P $HERE/tools/run_field.py $D 3011 1.0 1.0 0.3 edge_tiny0p3
  for N in edge_disc1 edge_fovea0p6 edge_temporal9 edge_far13 edge_tiny0p3; do
    run $P $HERE/tools/check_network.py $D $N
  done
done
