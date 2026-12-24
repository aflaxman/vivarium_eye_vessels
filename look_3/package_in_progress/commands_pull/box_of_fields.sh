#!/bin/bash
# box_of_fields.sh OUT [TREE]: whether a field saves the same tissue whatever its box is, as docs/model.md, 12.15, says of twelve fields and six overlaps, by the
# scripts of the hand before (d/reader), on the copy /dev/shm/pull_g/now of the tree; half an hour. "alone" is to be 0 in every line that counts.
W=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/pull/work
T=${2:-now}
export DEEP_KEEP=/dev/shm/pull_g/keep2; mkdir -p $DEEP_KEEP
echo "BEGIN $(date -u +%H:%M)" > $1
for f in 0.6137,-0.4051,1.5 0,0,1.5 -9.4,0,1 0,7.2,1 4.5,0.4,2 -6.5,5.0,1; do $W/run.sh $T $W/d/reader/places_of_fields.py 12 1.5 2.0 $f >> $1 2>&1; done
$W/run.sh $T $W/d/reader/overlap_more.py >> $1 2>&1
for f in -2.4,1.7,1.5 4.6,0.4,2 0,0,1.5 -9.3,0.5,1 0,-7.2,1 8.8,-3.0,1; do $W/run.sh $T $W/d/reader/places_of_fields.py 2003 1.5 2.0 $f >> $1 2>&1; done
$W/run.sh $T $W/d/reader/overlap.py >> $1 2>&1
echo "END $(date -u +%H:%M)" >> $1
