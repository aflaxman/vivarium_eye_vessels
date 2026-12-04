#!/bin/bash
# PHASE 1: the small macular fields in both orders: 3 mm at the fovea (A, F), 4 mm about (0.5, 0) (A, F, G): rows, what one order
# takes of the other, the blood, the same tissue of the 3 mm field in the 4 mm field; then the networks are dropped.
source "$(dirname "$0")/qlib.sh"
for eye in "$@"; do
  stop_asked && break
  say "phase 1 eye $eye"
  for st in A F; do build $st $eye f3 && rows $st $eye f3; done
  for st in A F G; do build $st $eye m4 && rows $st $eye m4; done
  diffs F A $eye f3; diffs F A $eye m4; diffs F G $eye m4
  flows F $eye m4 A; flows A $eye m4 F; flows F $eye f3 A; flows A $eye f3 F; flows G $eye m4 A
  same A $eye f3 m4; same F $eye f3 m4
  for st in A F; do drop $st $eye f3; done
  for st in A F G; do drop $st $eye m4; done
  say "phase 1 eye $eye done"
done
say "phase 1 queue ended"
