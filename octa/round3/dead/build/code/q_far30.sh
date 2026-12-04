#!/bin/bash
# 11:36, the coordinator's note of 11:16, measure (a), as far as the builder still measures: the share of tissue farther than 30 um from the nearest
# centre line, on the graph, before / order alone / after, 6 mm field of the eight development eyes.
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
mkdir -p $B/far30
for eye in 6001 6002 6003 6004 6911 6005 6006 6007 6008; do
  [ -e $B/far30/e${eye}.json ] && continue
  after=""; [ -e $B/networks/eye${eye}_6mm_fovea_segments.parquet ] && after="--after $B/networks/eye${eye}_6mm_fovea"
  run1 proto $B/code/gaps.py $eye 0 0 6 $B/far30/e${eye}.unused $after --far30 $B/far30/e${eye}.json --skip-gaps > $B/far30/e${eye}.out 2>&1
done
echo "$(date -u +%H:%M:%S) far30 queue done" >> $B/work/rules.log
