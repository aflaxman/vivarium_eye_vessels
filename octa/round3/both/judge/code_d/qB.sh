#!/bin/bash
# Phase B: the large fields and the two orders. Every eye:
#   6 mm at the fovea in four states: delivered (asis), before (no bed 0, bound 0.5), ORDER A (after: the frozen copy),
#   ORDER B (bedfirst: round 1's bed laid first and in the graph, bound 1.0): rows, my count, blood, what each takes of
#   the other, the gaps, the second judge's rows of the pattern;
#   4.5 mm about the nerve head before and after (order A);
#   3 mm at the fovea and 4 mm about (0.5, 0) in order B (rows, my count), and in order A again for the same tissue;
#   the same tissue of the smaller fields in the 6 mm field, under order A and under order B;
#   for the eyes of ODD an odd 3 mm field (order A) in the 6 mm field; for the eyes of NASAL the loops at 2 mm nasal.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"; source "$HERE/qlib.sh"
ODD=" 6701 6702 6801 6802 6803 6804 "
NASAL=" 6701 6801 6803 "
for eye in "$@"; do
  stop_asked && { say "stop asked"; exit 0; }
  [ -f "$J/rec/done/B_e$eye" ] && continue
  say "B eye $eye begins, load $(cut -d' ' -f1 /proc/loadavg)"
  build asis "$eye" f6 --centre 0 0 --side 6.0 && rows asis "$eye" f6
  pair "$eye" f6 --centre 0 0 --side 6.0
  build bedfirst "$eye" f6 --centre 0 0 --side 6.0 && { rows bedfirst "$eye" f6; flows bedfirst "$eye" f6 after; }
  diffs2 bedfirst after "$eye" f6; diffs2 asis bedfirst "$eye" f6; diffs2 asis after "$eye" f6
  gaps "$eye"
  holes "$eye"
  for v in asis bedfirst before after; do mnet $v "$eye" f6 basic; done
  if [[ "$NASAL" == *" $eye "* ]]; then for v in before after; do mnet $v "$eye" f6 basic,nasal; done; fi
  drop asis "$eye" f6; drop before "$eye" f6
  pair "$eye" d45 --at-disc --side 4.5
  drop before "$eye" d45
  same after "$eye" d45 f6
  drop after "$eye" d45
  build after "$eye" f3 --centre 0 0 --side 3.0 && same after "$eye" f3 f6
  build after "$eye" m4 --centre 0.5 0 --side 4.0 && same after "$eye" m4 f6
  build bedfirst "$eye" f3 --centre 0 0 --side 3.0 && { rows bedfirst "$eye" f3; diffs2 bedfirst after "$eye" f3; same bedfirst "$eye" f3 f6; }
  build bedfirst "$eye" m4 --centre 0.5 0 --side 4.0 && { rows bedfirst "$eye" m4; diffs2 bedfirst after "$eye" m4; flows bedfirst "$eye" m4 after; same bedfirst "$eye" m4 f6; same bedfirst "$eye" f3 m4; }
  drop after "$eye" f3; drop after "$eye" m4; drop bedfirst "$eye" f3; drop bedfirst "$eye" m4; drop bedfirst "$eye" f6
  if [[ "$ODD" == *" $eye "* ]]; then
    build after "$eye" o3 --centre 0.137 -0.291 --side 3.0 && { rows after "$eye" o3; same after "$eye" o3 f6; }
    drop after "$eye" o3
  fi
  drop after "$eye" f6
  mkdir -p "$J/rec/done"; date -u > "$J/rec/done/B_e$eye"
  say "B eye $eye done"
done
say "phase B queue ends"
