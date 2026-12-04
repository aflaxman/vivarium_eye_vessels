#!/bin/bash
# Round 2b: three cuts on four eyes, with the entries and the drive of the design (dissolve.BED_PARAMS).
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/dissolve
for seed in 6001 6002 6003 6004; do
  KEEP=$([ $seed = 6001 ] && echo 1) PICS=1 work/variant.sh r3_A_$seed $seed --set cut_um=20 --set cut_inner_um=20
  work/variant.sh r3_B_$seed $seed --set cut_um=20 --set cut_inner_um=15 --set 'cut_radii=[0.7,1.0]'
  work/variant.sh r3_C_$seed $seed --set cut_um=23.5 --set cut_inner_um=15 --set 'cut_radii=[0.8,1.2]'
done
for seed in 6002 6003 6004; do
  work/variant.sh r3_id_$seed $seed --set cut_um=1 --set cut_inner_um=1 --plain-beds
done
echo "$(date -u +%H:%M:%S) q3 finished"
