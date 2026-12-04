#!/bin/bash
# Round 1: the cut and the length of a stem, eye 6001 (one process at a time).
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/dissolve
KEEP=1 PICS=1 work/variant.sh r1_c20 6001 --set cut_um=20
work/variant.sh r1_id 6001 --set cut_um=1
work/variant.sh r1_c15 6001 --set cut_um=15
KEEP=1 PICS=1 work/variant.sh r1_c235 6001 --set cut_um=23.5
work/variant.sh r1_c235_l06 6001 --set cut_um=23.5 --set give_per_mm=0.6
work/variant.sh r1_c235_t02 6001 --set cut_um=23.5 --set tip_share=0.2
echo "$(date -u +%H:%M:%S) q1 finished"
