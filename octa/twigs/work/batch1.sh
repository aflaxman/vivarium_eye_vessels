#!/bin/bash
# Part 1: eyes 6001 to 6008 of lobules and fitted as they are (T0), Triton and AngioVue, after the renderer's loss.
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/twigs
E=6001,6002,6003,6004,6005,6006,6007,6008
for dev in triton_3mm angiovue_3mm; do
  for d in lobules fitted; do
    nice -n 5 ./run.sh code/render_rules.py $d $dev --eyes $E --rules T0 --form loss >> work/renders/batch1.log 2>&1
  done
done
echo done >> work/renders/batch1.log
