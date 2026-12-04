#!/bin/bash
# The two eyes on which nothing was chosen (6101, 6102): the delivered design and the bed generator as specified,
# each: build, harness --quick, harness network and flow.
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/dissolve
for seed in 6101 6102; do
  work/variant.sh r6_dissolve_$seed $seed
  work/variant.sh r6_id_$seed $seed --set cut_um=1 --set cut_inner_um=1 --plain-beds
done
echo "$(date -u +%H:%M:%S) q6 finished"
