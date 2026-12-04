#!/bin/bash
# the census of task 1: every shaping eye, 3 mm at the fovea, 4 mm about (0.5, 0), 6 mm at the fovea; small fields first; resumable
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
EYES="6001 6002 6003 6004 6005 6006 6007 6008 6901 6902 6903 6904 6905 6906 6907 6908 6909 6910 6911 6912 6913 6914 6915 6916"
one() {  # one EYE CX CY SIDE NAME
  local out=$B/census/e$1_$5.json
  [ -e $out ] && return
  local t0=$(date +%s)
  run1 proto0 $B/code/census.py $1 $2 $3 $4 $out >> $B/work/census.log 2>&1
  echo "$(date -u +%H:%M:%S) e$1_$5 rc=$? $(( $(date +%s) - t0 )) s load $(cut -d' ' -f1 /proc/loadavg)" >> $B/work/census.log
}
for s in $EYES; do one $s 0 0 3 f3; done
for s in $EYES; do one $s 0.5 0 4 m4; done
for s in $EYES; do one $s 0 0 6 f6; done
echo "$(date -u +%H:%M:%S) census queue done" >> $B/work/census.log
