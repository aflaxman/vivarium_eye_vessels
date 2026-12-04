#!/bin/bash
# Phase C2: tries to break the mend. (a) fields whose edges cut a known dead patch: the edge of what is saved, of the
# field proper and of the built box through the middle of the patch, and the patch just inside the built box; each held
# against a 5 mm field that holds all of them. (b) fields whose edges pass through the fovea, for the eye with the
# largest and the eye with the smallest avascular zone. (c) the edge of the finely meshed tissue. (d) a 12 mm field in
# four tiles of 6 mm, the strips that two tiles both save held against each other.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"; source "$HERE/qlib.sh"
rowsc() {  # rowsc TAG_eEYE_NAME
  [ -f "$J/rec/rows/$1.json" ] && return 0
  jrun code_b "$J/code/jd_rows.py" "$1" "$J/nets/c/$1" "$J/rec/rows/$1.json" >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED rowsc $1"
}
say "C2 begins"
# ---- (a) edges through a patch: EYE PX PY (the middle of the dead part as built before the mend)
for spec in $PATCHES; do
  IFS=, read eye px py <<< "$spec"
  stop_asked && exit 0
  ref=$(python3 -c "print(round($px + 1.9, 3))")
  one cutref proto_m $eye p --centre $ref $py --side 5.0
  rowsc cutref_e${eye}_p
  for shift in 1.9 1.5 2.9 2.45; do
    cx=$(python3 -c "print(round($px + $shift, 3))")
    one cut$shift proto_m $eye p --centre $cx $py --side 3.0
    rowsc cut${shift}_e${eye}_p
    st cut${shift}_e${eye}_p $J/nets/c/cut${shift}_e${eye}_p $J/nets/c/cutref_e${eye}_p
    dropc cut${shift}_e${eye}_p
  done
  # the same four edges on the other side and above, through the same patch
  for dir in "-1.9 0" "0 1.9" "0 -2.9"; do
    set -- $dir
    cx=$(python3 -c "print(round($px + $1, 3))"); cy=$(python3 -c "print(round($py + $2, 3))")
    tag=cut_$(echo "$1_$2" | tr -d ' ')
    one $tag proto_m $eye p --centre $cx $cy --side 3.0
    rowsc ${tag}_e${eye}_p
    dropc ${tag}_e${eye}_p
  done
  dropc cutref_e${eye}_p
done
say "C2 a done"
# ---- (b) the fovea at the edges: EYES_ZONE = the eye with the largest and the eye with the smallest zone
for eye in $EYES_ZONE; do
  stop_asked && exit 0
  one zref proto_m $eye z --centre 1.9 0 --side 5.0
  rowsc zref_e${eye}_z
  for cx in 1.9 2.9 2.6; do
    one z$cx proto_m $eye z --centre $cx 0 --side 3.0
    rowsc z${cx}_e${eye}_z
    st z${cx}_e${eye}_z $J/nets/c/z${cx}_e${eye}_z $J/nets/c/zref_e${eye}_z
    dropc z${cx}_e${eye}_z
  done
  dropc zref_e${eye}_z
done
say "C2 b done"
# ---- (c) the edge of the tissue
for eye in $EYES_EDGE; do
  for spec in "tl -4.3 0" "tu 0.8 4.0" "td 0.8 -4.0" "tc -3.6 3.2"; do
    set -- $spec
    stop_asked && exit 0
    one edge proto_m $eye $1 --centre $2 $3 --side 3.0
    rowsc edge_e${eye}_$1
    RECORD_IS_ENOUGH=1 one edgebefore proto_0 $eye $1 --centre $2 $3 --side 3.0 --probe nobed0 --no-save
    dropc edge_e${eye}_$1
  done
done
say "C2 c done"
# ---- (d) a 12 mm field in four tiles of 6 mm
for eye in $EYES_TILES; do
  for spec in "pp 3 3" "pm 3 -3" "mp -3 3" "mm -3 -3"; do
    set -- $spec
    stop_asked && exit 0
    one tile proto_m $eye $1 --centre $2 $3 --side 6.0
    rowsc tile_e${eye}_$1
  done
  st tiles_e${eye}_pp_pm $J/nets/c/tile_e${eye}_pp $J/nets/c/tile_e${eye}_pm
  st tiles_e${eye}_pp_mp $J/nets/c/tile_e${eye}_pp $J/nets/c/tile_e${eye}_mp
  st tiles_e${eye}_mm_pm $J/nets/c/tile_e${eye}_mm $J/nets/c/tile_e${eye}_pm
  st tiles_e${eye}_mm_mp $J/nets/c/tile_e${eye}_mm $J/nets/c/tile_e${eye}_mp
  st tiles_e${eye}_pp_mm $J/nets/c/tile_e${eye}_pp $J/nets/c/tile_e${eye}_mm
  for t in pp pm mp mm; do dropc tile_e${eye}_$t; done
done
say "C2 d done"
