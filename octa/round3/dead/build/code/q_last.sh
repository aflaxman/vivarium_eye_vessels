#!/bin/bash
# 11:12. The full run was taking too long with four queues on one lock. It is stopped after eye 6007; this queue ends the work in the order of its worth:
# eye 6008 as the others (three fields, the judge's rows and solve, the same tissue, the gaps); then the twelve eyes 6901 to 6916 that are not through:
# the 6 mm field only, the judge's wiring rows without the solve, and the gaps (their 3 mm and 4 mm fields were built in the census, with every bound).
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
while pgrep -f "full_eye.sh 6007" > /dev/null; do sleep 5; done
$B/code/full_eye.sh 6008
mkdir -p $B/gaps $B/tmpnet
for eye in 6901 6902 6903 6905 6907 6908 6909 6910 6913 6914 6915 6916; do
  net=$B/tmpnet/last_$eye
  [ -e $B/full/e${eye}_f6.json ] || run1 proto $B/code/cand.py $eye 0 0 6 $B/full/e${eye}_f6.json --keep ${net}_f6 > $B/full/e${eye}_f6.out 2>&1
  if [ ! -e $B/gaps/e${eye}.json ]; then
    after=""; [ -e ${net}_f6_segments.parquet ] && after="--after ${net}_f6"
    run1 proto $B/code/gaps.py $eye 0 0 6 $B/gaps/e${eye}.json $after --draw $B/gaps > $B/gaps/e${eye}.out 2>&1
  fi
  rm -f ${net}_*
  echo "$(date -u +%H:%M:%S) light eye $eye done (6 mm field, wiring rows, gaps)" >> $B/work/full.log
done
echo "$(date -u +%H:%M:%S) last queue done" >> $B/work/full.log
