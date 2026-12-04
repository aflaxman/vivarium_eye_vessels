#!/bin/bash
HERE=$(cd "$(dirname "$0")/.." && pwd)
P="$HERE/tools/py.sh"
for D in mesh units growth; do
  LOG=$HERE/$D/logs/batch2.log
  : > $LOG
  $P $HERE/tools/check_network.py $D 3011_fovea3 4242_fovea3 3011_disc4p5 4242_disc4p5 3011_off3 3011_fovea6 > $HERE/$D/logs/checks.out 2>> $LOG
  echo "checks exit $?" >> $LOG
  $P $HERE/tools/compare_fields.py $D 3011_fovea3 3011_fovea6 fields_3_in_6 > $HERE/$D/logs/fields_3_in_6.out 2>> $LOG
  echo "fields exit $?" >> $LOG
done
