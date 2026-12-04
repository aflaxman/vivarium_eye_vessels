#!/bin/bash
# The 24 networks of the blind panel: seeds 6401 to 6424, 3 mm at the fovea, odd seeds with the prototype
# "lobules", even seeds with "fitted" (copies under work/protos). One process at a time; a network that is
# there is not built again. Nothing is deleted.
T=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/twigs
for seed in $(seq 6401 6424); do
  if [ $((seed % 2)) -eq 1 ]; then d=lobules; else d=fitted; fi
  out=$T/work/nets/panel/${d}_${seed}_3mm
  if [ -f ${out}.json ]; then continue; fi
  nice -n 5 $T/work/protos/run.sh $d $T/work/build_one.py $seed 3.0 $out >> $T/work/nets/panel/builds.jsonl 2>> $T/work/nets/panel/builds.err
done
echo done >> $T/work/nets/panel/builds.err
