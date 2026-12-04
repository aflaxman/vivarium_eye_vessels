#!/bin/bash
# Queue 3: trials on the development eyes: the slack of the bound, and other numbers of the stage under the strict bound.
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/build
V="Xm2_s10 Xm2_s20 Xm2_s30 Xm2_s50 X02_s10 X02_s20 X02_s30 X02_s50 Y_g3 Y_q10 Y_g3q10 Y_r120 Y_g6_b1"
for seed in 6001 6002 6003 6004 6005 6006 6007 6008; do
  ./py.sh code/grow.py $seed $V --force > work/logs/queue3_grow_$seed.log 2>&1
  ./py.sh code/measure.py $seed $V --force > work/logs/queue3_measure_$seed.log 2>&1
  echo $seed done
done
date -u
