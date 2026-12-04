#!/bin/bash
# PHASE 5: tries to break it. (1) an eye with wide dead parts found by the judge of the removal (6928), 4 mm, three states;
# (2) the dense nasal field with a larger halo; (3) the same tissue at the saved edges of six small fields laid over the 6 mm field.
source "$(dirname "$0")/qlib.sh"
buildx() { FIELD_ARGS="$4" build $1 $2 $3 "${5:-}"; }
eye=6928
for st in A F G; do build $st $eye m4 && rows $st $eye m4; done
diffs F A $eye m4; diffs F G $eye m4; flows F $eye m4 A; flows G $eye m4 A
for st in A F G; do drop $st $eye m4; done
say "phase 5 eye 6928 done"
for st in A F; do
  stop_asked && break
  buildx $st 7117 n3y "2.6 0.5 3"; buildx $st 7117 n3y_halo15 "2.6 0.5 3" 1.5 && same $st 7117 n3y_halo15 n3y; drop $st 7117 n3y_halo15; drop $st 7117 n3y
done
say "phase 5 halo 1.5 done"
for st in A F G; do
  stop_asked && break
  buildx $st 7118 f6y "0 0 6" || continue
  k=0
  for c in "-1.7 -1.7" "-1.7 1.7" "1.7 -1.7" "1.7 1.7" "0.1 1.9" "1.9 -0.2"; do
    k=$((k+1))
    buildx $st 7118 t2_$k "$c 2" && same $st 7118 t2_$k f6y; drop $st 7118 t2_$k
  done
  drop $st 7118 f6y
  say "phase 5 small fields $st done"
done
say "phase 5 queue ended"
