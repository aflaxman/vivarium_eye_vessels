#!/bin/bash
# 11:27. With a halo of 0.8 mm two fields near the nerve head (3 mm about the cases of eyes 6003 and 6904) keep every piece and move 10 and 13 lumens.
# The removal's doing, or growth's? The same builds with the removal as delivered (bound 0.5 mm, no bed 0), halo 0.8 against 1.0.
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
R=$B/rules; T=$B/tmpnet; mkdir -p $R $T
same() { for region in saved; do [ -e $3.$region.json ] || PYTHONPATH=$ENGINE:$KIT flock $B/work/.lock nice -n 15 $PY $JB/same_tissue.py $1 $2 $3.$region.json --region $region >> $R/same.out 2>&1; done; }
for f in "6904 3.33 -0.82 3 c3" "6003 3.86 -0.94 3 c3"; do
  set -- $f
  [ -e $R/halo_old_e$1_$5_0.8.saved.json ] && continue
  run1 proto $B/code/cand.py $1 $2 $3 $4 $R/halo_old_e$1_$5_1.0.json --no-judge --params '{"dead_wide": "leave"}' --keep $T/p10 > /dev/null 2>&1
  run1 proto $B/code/cand.py $1 $2 $3 $4 $R/halo_old_e$1_$5_0.8.build.json --no-judge --params '{"dead_wide": "leave"}' --halo 0.8 --keep $T/px > /dev/null 2>&1
  same $T/px $T/p10 $R/halo_old_e$1_$5_0.8
  rm -f $T/px* $T/p10*
done
echo "$(date -u +%H:%M:%S) extra2 done" >> $B/work/rules.log
