#!/bin/bash
# The second judge, queue 5: the 6 mm field of the eight fresh eyes that the first judge's queues did not reach at
# that size (6929 to 6936): the mended copy with the rows of the second judge of round 3 and the count on the built
# graph; the prototype as it is (no bed 0, bound 0.5) for its record and the widths of its dead parts (no file).
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"; source "$HERE/qlib.sh"
rowsc() {
  [ -f "$J/rec/rows/$1.json" ] && return 0
  jrun code_b "$J/code/jd_rows.py" "$1" "$J/nets/c/$1" "$J/rec/rows/$1.json" >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED rowsc $1"
}
say "SJ5 begins (second judge): 6 mm of eyes 6929 to 6936"
for eye in 6929 6930 6931 6932 6933 6934 6935 6936; do
  stop_asked && exit 0
  one sj6 proto_m $eye f6 --centre 0 0 --side 6.0
  rowsc sj6_e${eye}_f6
  dropc sj6_e${eye}_f6
  RECORD_IS_ENOUGH=1 one sj6before proto_0 $eye f6 --centre 0 0 --side 6.0 --probe nobed0 --no-save
done
say "SJ5 done"
