#!/bin/bash
# The second judge, queue 4: the dead part that the mended copy leaves standing in the halo of the temporal edge field
# of eye 6922 (about (-11.0, -1.1), at the rim of the finely meshed ellipse). (a) a PROBE: a 1.5 mm field about the part
# (no field that the specification's check_field accepts: its corners lie outside the ellipse less the inset), to see
# the part whole; (b) two fields of 1.5 mm that check_field accepts and whose saved corner comes nearest to the part.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"; source "$HERE/qlib.sh"
rowsc() {
  [ -f "$J/rec/rows/$1.json" ] && return 0
  jrun code_b "$J/code/jd_rows.py" "$1" "$J/nets/c/$1" "$J/rec/rows/$1.json" >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED rowsc $1"
}
say "SJ4 begins (second judge): the rim of the fine tissue, eye 6922"
for spec in "ra -10.9 -1.1" "rb -9.70 -0.25" "rc -9.745 0.0"; do
  set -- $spec
  one sjrim proto_m 6922 $1 --centre $2 $3 --side 1.5
  rowsc sjrim_e6922_$1
  RECORD_IS_ENOUGH=1 one sjrimbefore proto_0 6922 $1 --centre $2 $3 --side 1.5 --probe nobed0 --no-save
done
say "SJ4 done"
