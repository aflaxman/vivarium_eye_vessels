#!/bin/bash
# PHASE 3: the rules by my own runs (A2 bytes, A3 halos, A1 pairs of fields that nobody used), and the nerve head.
source "$(dirname "$0")/qlib.sh"
# buildx STATE EYE NAME "CX CY SIDE" [HALO]: a field by its own name
buildx() { FIELD_ARGS="$4" build $1 $2 $3 "${5:-}"; }
disc_of() { /opt/vev/bin/python -c "import json,sys; c=json.load(open('$J/rec/build/${1}_e${2}_d45.json'))['centre']; print(round(c[0]+($3),4), round(c[1]+($4),4))"; }
# ---- the nerve head: 4.5 mm about it, three states: rows
for eye in "$@"; do
  stop_asked && break
  say "phase 3 nerve head eye $eye"
  for st in A F G; do build $st $eye d45 && rows $st $eye d45; done
  if [ $eye = 7113 ] || [ $eye = 6803 ]; then   # the same tissue in a 3 mm field moved onto the margin of the head
    c=$(disc_of A $eye -0.7 0.5)
    for st in A F G; do buildx $st $eye h3 "$c 3" && same $st $eye h3 d45; drop $st $eye h3; done
  fi
  diffs F A $eye d45; diffs F G $eye d45
  flows F $eye d45 A
  for st in A F G; do drop $st $eye d45; done
done
# ---- A2: the same bytes from two fresh processes with different PYTHONHASHSEED (the md5 are in the build records)
for st in A F G; do
  stop_asked && break
  HASHSEED=101 buildx $st 7114 f3_h1 "0 0 3"; HASHSEED=202 buildx $st 7114 f3_h2 "0 0 3"; drop $st 7114 f3_h1; drop $st 7114 f3_h2
done
# ---- A3: smaller and larger halos against the default (what is saved is the same box)
for st in A F G; do
  stop_asked && break
  buildx $st 7116 f3x "0 0 3"
  for h in 0.6 1.5; do t=$(echo $h | tr -d .); buildx $st 7116 f3x_halo$t "0 0 3" $h && same $st 7116 f3x_halo$t f3x; drop $st 7116 f3x_halo$t; done
  drop $st 7116 f3x
done
for st in A F; do
  stop_asked && break
  buildx $st 7117 n3 "2.6 0.5 3"
  for h in 0.6; do t=$(echo $h | tr -d .); buildx $st 7117 n3_halo$t "2.6 0.5 3" $h && same $st 7117 n3_halo$t n3; drop $st 7117 n3_halo$t; done
  drop $st 7117 n3
done
# ---- A1: pairs that nobody used: an odd 3 mm field and a 3 mm field in the corner of the 6 mm field
for st in A F; do
  stop_asked && break
  buildx $st 7118 f6x "0 0 6" || continue
  buildx $st 7118 o3 "0.737 -0.611 3" && same $st 7118 o3 f6x; drop $st 7118 o3
  buildx $st 7118 s3 "1.45 1.35 3" && same $st 7118 s3 f6x; drop $st 7118 s3
  rows $st 7118 f6x
  drop $st 7118 f6x
done
say "phase 3 queue ended"
