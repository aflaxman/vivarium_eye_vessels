#!/bin/bash
# task 4, the rows of the pattern that the mend could move, by the second judge's code (measure_net.py, parts basic and nasal: the amount of each bed in
# rings and in the window of 1 mm at 2 mm nasal, loops, closedness), on the 4 mm field about (0.5, 0): the prototype as delivered (with round 1's bed 0),
# the same without bed 0 (the old removal), and the mended copy.
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
R=$B/rows; T=$B/tmpnet; mkdir -p $R $T
for s in 6001 6002 6003 6004 6005 6006 6007 6008 6911 6904; do
  for v in delivered nobed0 mended; do
    [ -e $R/e${s}_$v.json ] && continue
    case $v in
      delivered) run1 proto $B/code/cand.py $s 0.5 0 4 $R/e${s}_$v.build.json --params '{"bed0":"before","dead_wide":"leave"}' --flow --keep $T/rw > $R/e${s}_$v.out 2>&1 ;;
      nobed0) run1 proto $B/code/cand.py $s 0.5 0 4 $R/e${s}_$v.build.json --params '{"dead_wide":"leave"}' --flow --keep $T/rw > $R/e${s}_$v.out 2>&1 ;;
      mended) run1 proto $B/code/cand.py $s 0.5 0 4 $R/e${s}_$v.build.json --flow --keep $T/rw > $R/e${s}_$v.out 2>&1 ;;
    esac
    ( ulimit -v 4000000; PYTHONPATH=$ENGINE:$KIT:$JB flock $B/work/.lock timeout 900 nice -n 15 $PY $JB/measure_net.py dead e${s}_$v $T/rw $R/e${s}_$v.json --parts basic,nasal >> $R/e${s}_$v.out 2>&1 )
    rm -f $T/rw*
  done
done
echo "$(date -u +%H:%M:%S) rows queue done" >> $B/work/rules.log
