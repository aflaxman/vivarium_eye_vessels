#!/bin/bash
# The rules that are kept, in full: eyes 6001 to 6004 of lobules and fitted, Triton and AngioVue (T0 is there from batch 1).
# usage: batch3.sh RULE,RULE,...
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/twigs
until [ "$(tail -1 work/renders/batch2.log)" = "done" ]; do sleep 10; done
for dev in triton_3mm angiovue_3mm; do
  for d in lobules fitted; do
    nice -n 5 ./run.sh code/render_rules.py $d $dev --eyes 6001,6002,6003,6004 --rules "$1" --form loss >> work/renders/batch3.log 2>&1
  done
done
echo done >> work/renders/batch3.log
