#!/bin/bash
# step 2a, measured: pieces of the bed inside drawn lumens in space (the second judge's jm_through.py, unchanged) and the judge's
# wiring rows on the four disc fields built with the wall asked in space
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
D=$B/work/nets/s2a; M=$B/work/m/s2a; mkdir -p $M
while pgrep -f q_2a.sh > /dev/null; do sleep 5; done
for e in 6001 6002 6003 6004; do
  [ -f $M/through_${e}_disc.json ] || MEM_KB=3500000 $B/work/run.sh $B/jcode/jm_through.py $D/eye${e}_4p5mm_disc $M/through_${e}_disc.json > $M/through_${e}_disc.out 2>&1
  [ -f $M/wiring_${e}_disc.json ] || MEM_KB=3500000 $B/work/run.sh $B/jcode/jm_wiring3.py ${e}_disc $D/eye${e}_4p5mm_disc $M/wiring_${e}_disc.json > $M/wiring_${e}_disc.out 2>&1
done
echo "$(date -u +%H:%M:%S) q_2a_measure done"
