#!/bin/bash
# Two questions that the first numbers of task 4 raised (log 11:00).
# 1. With a halo of 0.6 mm a few pieces of the deep bed differ 0.12 mm inside what is saved (eyes 6001 and 6007, 3 mm). Is that the removal or growth?
#    The same two builds with the removal as delivered (bound 0.5 mm, no bed 0): if the same pieces differ, it is growth.
# 2. The count "on no way over what is saved less a rim of 50 um" has a few vessels in the margin of most fields, mended and delivered alike. Are they
#    the cut of the save box? Eye 6001: a 7 mm field holds all that the 6 mm field saves in its field proper; the judge's row there, and the same tissue.
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
R=$B/rules; T=$B/tmpnet; mkdir -p $R $T
same() { for region in saved; do [ -e $3.$region.json ] || PYTHONPATH=$ENGINE:$KIT flock $B/work/.lock nice -n 15 $PY $JB/same_tissue.py $1 $2 $3.$region.json --region $region >> $R/same.out 2>&1; done; }
for f in "6007 0 0 3 f3" "6001 0 0 3 f3"; do
  set -- $f
  [ -e $R/halo_old_e$1_$5_0.6.saved.json ] && continue
  run1 proto $B/code/cand.py $1 $2 $3 $4 $R/halo_old_e$1_$5_1.0.json --no-judge --params '{"dead_wide": "leave"}' --keep $T/o10 > /dev/null 2>&1
  run1 proto $B/code/cand.py $1 $2 $3 $4 $R/halo_old_e$1_$5_0.6.build.json --no-judge --params '{"dead_wide": "leave"}' --halo 0.6 --keep $T/ox > /dev/null 2>&1
  same $T/ox $T/o10 $R/halo_old_e$1_$5_0.6
  rm -f $T/ox* $T/o10*
done
echo "$(date -u +%H:%M:%S) extra: halo with the old removal done" >> $B/work/rules.log
if [ ! -e $R/wide7_e6001_same.saved.json ]; then
  run1 proto $B/code/cand.py 6001 0 0 7 $R/wide7_e6001.json --keep $T/w7 > $R/wide7_e6001.out 2>&1
  same $B/networks/eye6001_6mm_fovea $T/w7 $R/wide7_e6001_same
  rm -f $T/w7*
fi
echo "$(date -u +%H:%M:%S) extra done" >> $B/work/rules.log
