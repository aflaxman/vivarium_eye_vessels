#!/bin/bash
# The first runs of one design, one process after the other.
#   batch1.sh DESIGN
HERE=$(cd "$(dirname "$0")/.." && pwd)
D=$1
R="$HERE/tools/py.sh $HERE/tools/run_field.py"
LOG=$HERE/$D/logs/batch1.log
: > $LOG
run() { echo "### $* $(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg)" >> $LOG; "$@" >> $LOG 2>&1; echo "### exit $?" >> $LOG; }
PYTHONHASHSEED=1 run $R $D 3011 0 0 3 3011_fovea3
PYTHONHASHSEED=2 run $R $D 3011 0 0 3 3011_fovea3_again
run $R $D 4242 0 0 3 4242_fovea3
run $R $D 3011 disc 0 4.5 3011_disc4p5
run $R $D 4242 disc 0 4.5 4242_disc4p5
run $R $D 3011 2.0 -2.5 3 3011_off3
run $R $D 3011 0 0 6 3011_fovea6
echo "### done $(date +%T)" >> $LOG
