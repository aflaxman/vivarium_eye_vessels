#!/bin/bash
# the census once more on a fourth field: 4.5 mm about the nerve head (the field in which the judges of the bed of the nerve fibre layer found the widest dead part of a development eye)
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
for s in 6001 6002 6003 6004 6005 6006 6007 6008 6901 6902 6903 6904 6905 6906 6907 6908 6909 6910 6911 6912 6913 6914 6915 6916; do
  out=$B/census/e${s}_d45.json; [ -e $out ] && continue
  t0=$(date +%s); run1 proto0 $B/code/census.py $s 0 0 4.5 $out --disc >> $B/work/census.log 2>&1
  echo "$(date -u +%H:%M:%S) e${s}_d45 rc=$? $(( $(date +%s) - t0 )) s load $(cut -d' ' -f1 /proc/loadavg)" >> $B/work/census.log
done
echo "$(date -u +%H:%M:%S) census of the disc fields done" >> $B/work/census.log
