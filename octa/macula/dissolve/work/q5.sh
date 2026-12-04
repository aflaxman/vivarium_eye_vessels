#!/bin/bash
# Round 3b: a swing of the stems on the cut C. Starts when q4 has finished.
D=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/dissolve
cd $D
while ! grep -q "q4 finished" work/q4.log; do sleep 5; done
C="--set cut_um=23.5 --set cut_inner_um=15 --set cut_radii=[0.8,1.2]"
KEEP=1 PICS=1 work/variant.sh r5_Cw_6001 6001 $C --set wave_um=8
work/variant.sh r5_Cw_6002 6002 $C --set wave_um=8
work/variant.sh r5_Cw_6003 6003 $C --set wave_um=8
work/variant.sh r5_Cw_6004 6004 $C --set wave_um=8
echo "$(date -u +%H:%M:%S) q5 finished"
