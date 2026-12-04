#!/bin/bash
# The gaps of the beds before and after the mend (coordinator's note of 10:35), 6 mm field, for the eyes whose full run is through
# (the full run does the others with the network it has). Resumable; ends when all 24 eyes have their record.
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
mkdir -p $B/gaps
all="6003 6904 6911 6906 6912 6002 6004 6005 6001 6006 6007 6008 6901 6902 6903 6905 6907 6908 6909 6910 6913 6914 6915 6916"
for pass in $(seq 1 200); do
  missing=0
  for eye in $all; do
    [ -e $B/gaps/e${eye}.json ] && continue
    missing=1
    [ -e $B/full/e${eye}_done ] || continue
    after=""
    [ -e $B/networks/eye${eye}_6mm_fovea_segments.parquet ] && after="--after $B/networks/eye${eye}_6mm_fovea"
    run1 proto $B/code/gaps.py $eye 0 0 6 $B/gaps/e${eye}.json $after --draw $B/gaps > $B/gaps/e${eye}.out 2>&1
  done
  [ $missing = 0 ] && break
  sleep 15
done
echo "$(date -u +%H:%M:%S) gaps queue done" >> $B/work/full.log
