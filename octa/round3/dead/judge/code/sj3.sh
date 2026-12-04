#!/bin/bash
# The second judge, queue 3: (1) the marked drawing of the ties of eye 6927 again; (2) the candidate "feed" (vessels from
# the artery beside a part) on the two wide parts of eyes 6801 and 6803, by the second judge's solve; (3) what a vessel
# is that lies on a way by the graph and carries nothing in the solve (eye 6931 at 4 mm; the same before and after the
# mend): the roots of the solve; (4) a check by a raster of my own on the first judge's share beyond 30 um (eye 6801).
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"; source "$HERE/qlib.sh"
while pgrep -f "code/sj[12].sh" > /dev/null; do sleep 10; done
say "SJ3 begins (second judge)"
P=$J/pictures/sj; mkdir -p "$P" "$J/rec/sj"
look() {
  [ -f "$P/$1" ] && return 0
  local out=$1; shift
  jrun code_b "$J/code/sj_look.py" "$P/$out" "$@" >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED look $out"
}
flowbox() {
  [ -f "$J/rec/flowstat/$1.json" ] && return 0
  jrun code_b "$J/code_b/flow_solve.py" dead "$1" "$2" "$J/rec/flow/$1.json" --eye-cache "$J/cache" --save-flow "$J/work/sjflow.npz" > /dev/null 2>> "$J/work/queue.err" || { say "FAILED flow $1"; return 1; }
  jrun code_b "$J/code/jd_flowstat.py" "$1" "$2" "$J/work/sjflow.npz" "$J/rec/flowstat/$1.json" --other "$3" --box "$4" >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED flowstat $1"
  rm -f "$J/work/sjflow.npz"
}
# (1)
if [ ! -f "$P/ties_e6927_marked.png" ]; then
  one sjbefore proto_0 6927 f3 --centre 0 0 --side 3.0 --probe nobed0
  one sjafter proto_m 6927 f3 --centre 0 0 --side 3.0
  look ties_e6927_marked.png -0.50 1.30 0.5 --only-superficial "before: marked = what the mend took=$J/nets/c/sjbefore_e6927_f3::not_in=$J/nets/c/sjafter_e6927_f3" "after: marked = what the mend added=$J/nets/c/sjafter_e6927_f3::not_in=$J/nets/c/sjbefore_e6927_f3"
  dropc sjbefore_e6927_f3; dropc sjafter_e6927_f3
fi
# (3)
if [ ! -f "$J/rec/sj/roots_e6931_m4.json" ]; then
  one sjafter proto_m 6931 m4 --centre 0.5 0 --side 4.0
  jrun code "$J/code/sj_roots.py" "$J/nets/c/sjafter_e6931_m4" "$J/rec/sj/roots_e6931_m4.json" -0.5343,1.3426 -0.5767,1.7698 >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED roots"
  dropc sjafter_e6931_m4
fi
# (2) and (4)
for spec in "6801 0.2196,-2.3242,0.6768,-1.8162 0.448 -2.07 0.8" "6803 1.1837,1.8262,1.8623,2.1636 1.52 2.0 0.9"; do
  set -- $spec; eye=$1; box=$2; px=$3; py=$4; win=$5
  stop_asked && exit 0
  [ -f "$J/rec/flowstat/sjfeed_e${eye}_f6.json" ] && [ -f "$P/joins_e${eye}_feed_marked.png" ] && continue
  one sjafter proto_m $eye f6 --centre 0 0 --side 6.0
  if [ "$eye" = "6801" ] && [ ! -f "$J/rec/sj/far30_e6801_f6.json" ]; then
    jrun code "$J/code/sj_far30.py" "$J/nets/c/sjafter_e6801_f6" "$J/rec/sj/far30_e6801_f6.json" >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED far30"
  fi
  one sjfeed proto_m $eye f6 --centre 0 0 --side 6.0 --params '{"dead_wide":"join","join_policy":"feed","join_every":0.15}'
  flowbox sjfeed_e${eye}_f6 "$J/nets/c/sjfeed_e${eye}_f6" "$J/nets/c/sjafter_e${eye}_f6" "$box"
  look joins_e${eye}_feed_marked.png $px $py $win --only-superficial "the candidate 'feed': marked = joins (strong) and what they made live (pale)=$J/nets/c/sjfeed_e${eye}_f6::mended"
  dropc sjfeed_e${eye}_f6; dropc sjafter_e${eye}_f6
done
say "SJ3 done"
