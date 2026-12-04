#!/bin/bash
# The second judge of the stage, queue 1 (every step under the lock of the first judge's queue, one process at a time,
# skipped when its record is there):
# (1) the ties that the mend adds, to be drawn: eye 6927 at 3 mm and eye 6803 at 6 mm, before and after;
# (2) the candidate that was set aside (the copy's switch "join"), on judging eyes: the two wide parts of eyes 6801
#     and 6803 and the island of eye 6701, in the 6 mm field (so that no part is cut by the edge of what is saved):
#     policy "lack" (the copy's default) and "both"; blood by the second judge's solve in what the joins made live,
#     beside its bed; drawings of the graph with and without marks.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"; source "$HERE/qlib.sh"
say "SJ1 begins (second judge)"
P=$J/pictures/sj; mkdir -p "$P" "$J/rec/flow" "$J/rec/flowstat"
look() {  # look OUT ARGS...
  [ -f "$P/$1" ] && return 0
  local out=$1; shift
  jrun code_b "$J/code/sj_look.py" "$P/$out" "$@" >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED look $out"
}
# ---- (1) ties
one sjbefore proto_0 6927 f3 --centre 0 0 --side 3.0 --probe nobed0
one sjafter proto_m 6927 f3 --centre 0 0 --side 3.0
look ties_e6927_plain.png -0.50 1.30 0.5 --only-superficial "before (no bed 0, bound 0.5)=$J/nets/c/sjbefore_e6927_f3" "after (the mended copy)=$J/nets/c/sjafter_e6927_f3"
look ties_e6927_marked.png -0.50 1.30 0.5 --only-superficial "before: marked = what the mend took=$J/nets/c/sjbefore_e6927_f3::not_in=$J/nets/c/sjafter_e6927_f3" "after: marked = what the mend added=$J/nets/c/sjafter_e6927_f3::not_in=$J/nets/c/sjbefore_e6927_f3"
look ties_e6927_allbeds.png -0.50 1.30 0.5 "before, all beds=$J/nets/c/sjbefore_e6927_f3" "after, all beds=$J/nets/c/sjafter_e6927_f3"
dropc sjbefore_e6927_f3; dropc sjafter_e6927_f3
# ---- (2) joins, and (1) for eye 6803
flowbox() {  # flowbox NAME PREFIX OTHER BOX
  [ -f "$J/rec/flowstat/$1.json" ] && return 0
  jrun code_b "$J/code_b/flow_solve.py" dead "$1" "$2" "$J/rec/flow/$1.json" --eye-cache "$J/cache" --save-flow "$J/work/sjflow.npz" > /dev/null 2>> "$J/work/queue.err" || { say "FAILED flow $1"; return 1; }
  jrun code_b "$J/code/jd_flowstat.py" "$1" "$2" "$J/work/sjflow.npz" "$J/rec/flowstat/$1.json" --other "$3" --box "$4" >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED flowstat $1"
  rm -f "$J/work/sjflow.npz"
}
for spec in "6801 0.2196,-2.3242,0.6768,-1.8162 0.448 -2.07 0.8" "6803 1.1837,1.8262,1.8623,2.1636 1.52 2.0 0.9" "6701 -0.0069,-1.842,0.2341,-1.3351 0.114 -1.59 0.8"; do
  set -- $spec; eye=$1; box=$2; px=$3; py=$4; win=$5
  stop_asked && exit 0
  one sjafter proto_m $eye f6 --centre 0 0 --side 6.0
  one sjlack proto_m $eye f6 --centre 0 0 --side 6.0 --params '{"dead_wide":"join"}'
  flowbox sjlack_e${eye}_f6 "$J/nets/c/sjlack_e${eye}_f6" "$J/nets/c/sjafter_e${eye}_f6" "$box"
  look joins_e${eye}_lack_plain.png $px $py $win --only-superficial "the frozen rule (the part is gone)=$J/nets/c/sjafter_e${eye}_f6" "the candidate 'join', policy lack=$J/nets/c/sjlack_e${eye}_f6"
  look joins_e${eye}_lack_marked.png $px $py $win --only-superficial "policy lack, superficial bed and vessels between beds: marked = joins (strong) and what they made live (pale)=$J/nets/c/sjlack_e${eye}_f6::mended"
  look joins_e${eye}_lack_marked_all.png $px $py $win "policy lack, all beds: marked = joins (strong) and what they made live (pale)=$J/nets/c/sjlack_e${eye}_f6::mended"
  if [ "$eye" != "6701" ]; then
    one sjboth proto_m $eye f6 --centre 0 0 --side 6.0 --params '{"dead_wide":"join","join_policy":"both"}'
    flowbox sjboth_e${eye}_f6 "$J/nets/c/sjboth_e${eye}_f6" "$J/nets/c/sjafter_e${eye}_f6" "$box"
    look joins_e${eye}_both_marked.png $px $py $win "policy both, all beds: marked = joins and what they made live=$J/nets/c/sjboth_e${eye}_f6::mended"
    dropc sjboth_e${eye}_f6
  fi
  if [ "$eye" = "6803" ]; then
    one sjbefore proto_0 $eye f6 --centre 0 0 --side 6.0 --probe nobed0
    look ties_e6803_plain.png 1.55 1.92 0.4 "before, all beds=$J/nets/c/sjbefore_e6803_f6" "after, all beds=$J/nets/c/sjafter_e6803_f6"
    look ties_e6803_marked.png 1.55 1.92 0.4 "before: marked = what the mend took=$J/nets/c/sjbefore_e6803_f6::not_in=$J/nets/c/sjafter_e6803_f6" "after: marked = what the mend added=$J/nets/c/sjafter_e6803_f6::not_in=$J/nets/c/sjbefore_e6803_f6"
    look part_e6803_wide.png 1.52 2.0 1.2 --only-superficial "before: marked = what the mend took=$J/nets/c/sjbefore_e6803_f6::not_in=$J/nets/c/sjafter_e6803_f6" "after=$J/nets/c/sjafter_e6803_f6"
    dropc sjbefore_e6803_f6
  fi
  dropc sjlack_e${eye}_f6; dropc sjafter_e${eye}_f6
done
say "SJ1 done"
