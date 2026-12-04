#!/bin/bash
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
for s in 6001 6002 6003 6004 6005 6006 6007 6008; do
  out=$B/census/e${s}_f3.json; [ -e $out ] && continue
  t0=$(date +%s); run1 proto0 $B/code/census.py $s 0 0 3 $out >> $B/work/census.log 2>&1
  echo "$(date -u +%H:%M:%S) e${s}_f3 (again, the count over what is saved corrected) rc=$? $(( $(date +%s) - t0 )) s" >> $B/work/census.log
done
