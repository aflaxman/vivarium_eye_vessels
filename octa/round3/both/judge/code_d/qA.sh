#!/bin/bash
# Phase A: the small fields first. Every eye: 3 mm at the fovea and 4 mm about (0.5, 0), before and after the mend; the
# second judge's rows, my count, what was taken and added, blood, and the same tissue of the 3 mm field in the 4 mm field.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"; source "$HERE/qlib.sh"
for eye in "$@"; do
  stop_asked && { say "stop asked"; exit 0; }
  [ -f "$J/rec/done/A_e$eye" ] && continue
  say "A eye $eye begins, load $(cut -d' ' -f1 /proc/loadavg)"
  pair "$eye" f3 --centre 0 0 --side 3.0
  pair "$eye" m4 --centre 0.5 0 --side 4.0
  same after "$eye" f3 m4
  for v in before after; do drop $v "$eye" f3; drop $v "$eye" m4; done
  mkdir -p "$J/rec/done"; date -u > "$J/rec/done/A_e$eye"
  say "A eye $eye done"
done
say "phase A queue ends"
