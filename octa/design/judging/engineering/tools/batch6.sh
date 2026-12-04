#!/bin/bash
# The node table with fewer twigs: does each prototype still make a whole network?
HERE=$(cd "$(dirname "$0")/.." && pwd)
P="$HERE/tools/py.sh"
for D in "$@"; do
  LOG=$HERE/$D/logs/batch6.log
  : > $LOG
  run() { echo "### $* $(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg)" >> $LOG; timeout 1200 "$@" >> $LOG 2>&1; echo "### exit $?" >> $LOG; }
  run $P $HERE/tools/run_variant.py $D twigs 3011_fovea3_twigs
  run $P $HERE/tools/check_network.py $D 3011_fovea3_twigs
  run $P $HERE/tools/extra_checks.py $D 3011_fovea3_twigs
done
