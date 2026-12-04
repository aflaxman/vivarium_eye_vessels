#!/bin/bash
# Room for disease: one change at a time, through the handle each prototype has.
HERE=$(cd "$(dirname "$0")/.." && pwd)
P="$HERE/tools/py.sh"
for D in "$@"; do
  LOG=$HERE/$D/logs/batch5.log
  : > $LOG
  run() { echo "### $* $(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg)" >> $LOG; timeout 1200 "$@" >> $LOG 2>&1; echo "### exit $?" >> $LOG; }
  for V in faz dropout deep veins; do
    run $P $HERE/tools/run_variant.py $D $V 3011_fovea3_$V
  done
  run $P $HERE/tools/check_network.py $D 3011_fovea3_faz 3011_fovea3_dropout 3011_fovea3_deep 3011_fovea3_veins
  run $P $HERE/tools/compare_disease.py $D 3011_fovea3 3011_fovea3_faz faz
  run $P $HERE/tools/compare_disease.py $D 3011_fovea3 3011_fovea3_dropout lesion
  run $P $HERE/tools/compare_disease.py $D 3011_fovea3 3011_fovea3_deep lesion
  run $P $HERE/tools/compare_disease.py $D 3011_fovea3 3011_fovea3_veins all
done
