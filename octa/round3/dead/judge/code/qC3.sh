#!/bin/bash
# Phase C3: (1) why, on the judges' eyes: the fields of the three dead parts built without sleeves (a probe of the
# builder's reading "the seam"). (2) spot checks of the builder's census on shaping eyes. (3) fields away from the
# macula, where nothing was shaped: is anything left standing after the mend.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"; source "$HERE/qlib.sh"
rowsc() {
  [ -f "$J/rec/rows/$1.json" ] && return 0
  jrun code_b "$J/code/jd_rows.py" "$1" "$J/nets/c/$1" "$J/rec/rows/$1.json" >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED rowsc $1"
}
say "C3 begins"
# (0) the halo of 0.6 mm with the DELIVERED bound (no bed 0, bound 0.5), on the two fields where the mended copy differs from its default build: whose reach is it
for spec in "6921 f3 0 0 3.0" "6701 f3 0 0 3.0"; do
  set -- $spec; eye=$1; name=$2
  stop_asked && exit 0
  one oldhalo1.0 proto_0 $eye $name --centre $3 $4 --side $5 --probe nobed0
  one oldhalo0.6 proto_0 $eye $name --centre $3 $4 --side $5 --probe nobed0 --halo 0.6
  st oldhalo0.6_e${eye}_$name $J/nets/c/oldhalo0.6_e${eye}_$name $J/nets/c/oldhalo1.0_e${eye}_$name
  dropc oldhalo0.6_e${eye}_$name; dropc oldhalo1.0_e${eye}_$name
done
say "C3 part 0 done"
for eye in 6801 6803 6701; do
  stop_asked && exit 0
  RECORD_IS_ENOUGH=1 one nosleeve proto_0 $eye m4 --centre 0.5 0 --side 4.0 --probe nobed0 --params '{"sleeve_scale":0.0}' --no-save
done
say "C3 part 1 done"
for spec in "6911 m4 --centre 0.5 0 --side 4.0" "6916 f6 --centre 0 0 --side 6.0"; do
  set -- $spec; eye=$1; name=$2; shift 2
  stop_asked && exit 0
  one spotbefore proto_0 $eye $name "$@" --probe nobed0
  rowsc spotbefore_e${eye}_$name; dropc spotbefore_e${eye}_$name
  one spotafter proto_m $eye $name "$@"
  rowsc spotafter_e${eye}_$name; dropc spotafter_e${eye}_$name
done
say "C3 part 2 done"
for eye in 6701 6702 6801 6802 6803 6804; do
  for spec in "pa -3.0 2.0" "pc 2.6 3.0"; do
    set -- $spec
    stop_asked && exit 0
    one far proto_m $eye $1 --centre $2 $3 --side 3.0
    rowsc far_e${eye}_$1; dropc far_e${eye}_$1
  done
done
say "C3 part 3 done"
# (5) the blood in the two wide parts of eyes 6801 and 6803 when round 1's bed carries them (order B), by the second judge's solve,
# in the 6 mm field (so that the bed's long capillaries are not cut by the edge of what is saved)
boxflow() {  # boxflow EYE BOX
  local eye=$1 box=$2
  [ -f "$J/rec/flowstat/boxB_e${eye}_f6.json" ] && return 0
  one boxB proto_m $eye f6 --centre 0 0 --side 6.0 --params '{"bed0":"before"}'
  one boxA proto_m $eye f6 --centre 0 0 --side 6.0
  jrun code_b "$J/code_b/flow_solve.py" dead boxB "$J/nets/c/boxB_e${eye}_f6" "$J/rec/flow/boxB_e${eye}_f6.json" --eye-cache "$J/cache" --save-flow "$J/work/boxflow.npz" > /dev/null 2>> "$J/work/queue.err"
  jrun code_b "$J/code/jd_flowstat.py" boxB_e${eye}_f6 "$J/nets/c/boxB_e${eye}_f6" "$J/work/boxflow.npz" "$J/rec/flowstat/boxB_e${eye}_f6.json" --other "$J/nets/c/boxA_e${eye}_f6" --box "$box" >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED boxflow $eye"
  rm -f "$J/work/boxflow.npz"; dropc boxB_e${eye}_f6; dropc boxA_e${eye}_f6
}
boxflow 6801 0.2196,-2.3242,0.6768,-1.8162
boxflow 6803 1.1837,1.8262,1.8623,2.1636
say "C3 part 5 done"
# (4) A LOOK through the instrument model of the package's side branch (the coordinator's note of 12:49; no measurement):
# eye 6701 at 6 mm in order A and in order B, built with the prototype's own solve so that slow blood shows more weakly
render() {  # render NAME PREFIX PRESET
  [ -f "$J/rec/render/$1.npz" ] && return 0
  mkdir -p "$J/rec/render"
  ( ulimit -v 6000000; cd "$J/code" && PYTHONPATH=$W/wt/octa_6/src flock "$J/work/.lock" timeout 600 nice -n 15 "$PY" "$J/code/jd_render.py" "$2" "$3" "$J/rec/render/$1.npz" >> "$LOG" 2>> "$J/work/queue.err" ) || say "FAILED render $1"
}
for eye in ${EYES_RENDER:-6701}; do
  stop_asked && exit 0
  one renderA proto_m $eye f6 --centre 0 0 --side 6.0 --flow
  one renderB proto_m $eye f6 --centre 0 0 --side 6.0 --flow --params '{"bed0":"before"}'
  for preset in plex_6mm; do
    render A_e${eye}_$preset $J/nets/c/renderA_e${eye}_f6 $preset
    render B_e${eye}_$preset $J/nets/c/renderB_e${eye}_f6 $preset
  done
  dropc renderA_e${eye}_f6; dropc renderB_e${eye}_f6
done
say "C3 part 4 done"
