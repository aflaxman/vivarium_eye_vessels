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
