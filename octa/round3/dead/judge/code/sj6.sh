#!/bin/bash
# The second judge, queue 6: the branches that the removal decides, by the rule's own measure, and the same rule asked
# again on what it left (code/sj_left.py; records only, no network is saved). Resumable: a build whose record is there
# is skipped.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"; source "$HERE/qlib.sh"
left() {  # left NAME PROTO SEED CX CY SIDE
  local rec=$J/rec/left/$1.json
  [ -f "$rec" ] && return 0
  stop_asked && return 1
  PYTHONHASHSEED=0 jrun code "$J/code/sj_left.py" --proto "$J/$2" --seed "$3" --centre "$4" "$5" --side "$6" --rec "$rec" >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED left $1"
}
say "SJ6 begins (second judge): the rule's own measure, and the rule asked again"
left after_e6916_f6 proto_m 6916 0 0 6
for eye in 6802 6922; do
  left after_e${eye}_xs proto_m $eye 0 6.5 3
  left after_e${eye}_xi proto_m $eye 0 -6.5 3
  left after_e${eye}_xt proto_m $eye -8.8 0 3
  left after_e${eye}_xn proto_m $eye 8.8 0 3
  left after_e${eye}_xq proto_m $eye -4.24 4.24 3
done
for eye in 6803 6801 6935 6931 6928 6927 6701; do
  left after_e${eye}_f6 proto_m $eye 0 0 6
done
say "SJ6 part 1 done"
