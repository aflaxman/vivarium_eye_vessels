#!/bin/bash
# The second judge of the stage, queue 2: THE EDGE OF THE TISSUE. The first judge's fields "edge" lie 4 to 5 mm from the
# fovea, well inside the finely meshed ellipse of the engine (semi-axes 11.2 and 8.8 mm about the fovea). Here: 3 mm
# fields at the limit of what the specification's check_field accepts (a corner of field + margin with
# hypot(x / 11.0, y / 8.6) <= 1), so that their halo reaches beyond the finely meshed tissue: superior (0, 6.5),
# inferior (0, -6.5), temporal (-8.8, 0), nasal beyond the nerve head (8.8, 0), and the specification's "temporal
# field" (-4.24, 4.24). The mended copy with the second judge's rows; the prototype as it is (no bed 0, bound 0.5) for
# what the mend takes there (record only).
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"; source "$HERE/qlib.sh"
while pgrep -f "code/sj1.sh" > /dev/null; do sleep 10; done
rowsc() {
  [ -f "$J/rec/rows/$1.json" ] && return 0
  jrun code_b "$J/code/jd_rows.py" "$1" "$J/nets/c/$1" "$J/rec/rows/$1.json" >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED rowsc $1"
}
say "SJ2 begins (second judge): the edge of the finely meshed tissue"
for eye in ${EYES_SJ2:-6802 6922}; do
  for spec in "xs 0 6.5" "xi 0 -6.5" "xt -8.8 0" "xn 8.8 0" "xq -4.24 4.24"; do
    set -- $spec
    stop_asked && exit 0
    one sjedge proto_m $eye $1 --centre $2 $3 --side 3.0
    rowsc sjedge_e${eye}_$1
    RECORD_IS_ENOUGH=1 one sjedgebefore proto_0 $eye $1 --centre $2 $3 --side 3.0 --probe nobed0 --no-save
    [ -f "$J/keep_sjedge" ] || dropc sjedge_e${eye}_$1
  done
done
say "SJ2 done"
