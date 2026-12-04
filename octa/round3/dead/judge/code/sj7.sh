#!/bin/bash
# The second judge, queue 7: does a field that the specification accepts SAVE what the mended removal leaves standing?
# The builder's own case (shaping eye 6916: a dead part left in the halo of the 6 mm field, about (4.9, 4.3)) lies in
# the field proper of the tile of 6 mm about (3, 3) of a 12 mm field. That tile with the frozen copy (file, rows, the
# judge's count, the rule's own measure and the rule asked again), and before the mend (record only).
# Every process takes the lock of the judge's folder, so one process runs at a time. Resumable.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"; source "$HERE/qlib.sh"
rowsc() {
  [ -f "$J/rec/rows/$1.json" ] && return 0
  jrun code_b "$J/code/jd_rows.py" "$1" "$J/nets/c/$1" "$J/rec/rows/$1.json" >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED rowsc $1"
}
say "SJ7 begins (second judge): the tile about (3, 3) of eye 6916"
one sjtile proto_m 6916 t33 --centre 3 3 --side 6
rowsc sjtile_e6916_t33
if [ ! -f "$J/rec/left/after_e6916_t33.json" ]; then
  PYTHONHASHSEED=0 jrun code "$J/code/sj_left.py" --proto "$J/proto_m" --seed 6916 --centre 3 3 --side 6 --rec "$J/rec/left/after_e6916_t33.json" >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED left tile"
fi
RECORD_IS_ENOUGH=1 one sjtilebefore proto_0 6916 t33 --centre 3 3 --side 6 --probe nobed0 --no-save
say "SJ7 done"
