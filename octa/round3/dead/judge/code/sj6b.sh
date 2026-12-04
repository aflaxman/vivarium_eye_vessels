#!/bin/bash
# The second judge, queue 6, part 2: the 6 mm fields of the other 15 judging eyes by code/sj_left.py (records only).
# It waits for part 1 (code/sj6.sh) to end, so that one queue runs at a time. Resumable.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"; source "$HERE/qlib.sh"
while pgrep -f "code/sj6.sh" > /dev/null; do sleep 5; done
left() {
  local rec=$J/rec/left/$1.json
  [ -f "$rec" ] && return 0
  stop_asked && return 1
  PYTHONHASHSEED=0 jrun code "$J/code/sj_left.py" --proto "$J/$2" --seed "$3" --centre "$4" "$5" --side "$6" --rec "$rec" >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED left $1"
}
say "SJ6 part 2 begins"
for eye in 6702 6802 6804 6921 6922 6923 6924 6925 6926 6929 6930 6932 6933 6934 6936; do
  left after_e${eye}_f6 proto_m $eye 0 0 6
done
say "SJ6 part 2 done"
