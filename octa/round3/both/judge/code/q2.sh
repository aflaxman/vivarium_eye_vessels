#!/bin/bash
# PHASE 2: the 6 mm field at the fovea as delivered (D) and in both orders (A, F): rows, the holes, blood, what F holds that A lacks.
source "$(dirname "$0")/qlib.sh"
holes() {  # holes EYE
  local eye=$1
  [ -f "$J/rec/holes/e$eye.json" ] && return 0
  mkdir -p "$J/rec/holes"
  PYTHONPATH_EXTRA= jrun "$J/code_d" "$J/code/jb_holes.py" "$eye" "$J/rec/holes/e$eye.json" "$J/rec/holes/e$eye.npz" --draw "$J/pictures/holes" D=$J/nets/D/e${eye}_f6 A=$J/nets/A/e${eye}_f6 F=$J/nets/F/e${eye}_f6 >> "$LOG" 2>> "$ERR" || say "FAILED holes $eye"
}
for eye in "$@"; do
  stop_asked && break
  say "phase 2 eye $eye"
  for st in D A F; do build $st $eye f6 || continue 2; done
  for st in D A F; do rows $st $eye f6; done
  holes $eye
  diffs F A $eye f6; diffs D A $eye f6
  flows F $eye f6 A; flows A $eye f6 F; flows D $eye f6 A
  if [ -f "$J/rec/holes/e$eye.json" ] && [ -z "$KEEP" ]; then for st in D A F; do drop $st $eye f6; done; fi
  say "phase 2 eye $eye done"
done
say "phase 2 queue ended"
