#!/bin/bash
# After part 1: (a) the flow of the rules with a cap and of the rules without a lumen change at the cut of 20 um;
# (b) the screening of the rules: lobules, eyes 6001 and 6002, Triton.
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/twigs
R2=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2
until [ "$(tail -1 work/renders/batch1.log)" = "done" ]; do sleep 10; done
nice -n 5 ./run.sh code/flow_rules.py $R2/lobules/networks/6001_fovea3mm work/flow/lobules_6001_more.json T1cap@18 T1cap@20 T6+T3@20 T6@20 T1cap+T6+T3@20 T1@18 > work/flow/lobules_6001_more.log 2>&1
nice -n 5 ./run.sh code/flow_rules.py $R2/fitted/networks/6001_fovea3mm work/flow/fitted_6001_more.json T1cap@18 T1cap@20 T6+T3@20 T6@20 T1cap+T6+T3@20 T1@18 > work/flow/fitted_6001_more.log 2>&1
nice -n 5 ./run.sh code/render_rules.py lobules triton_3mm --eyes 6001,6002 --rules T1,T1cap,T2,T6,T3,T1+T6+T3,T6+T3@20,T1+T6+T3@20,T1cap+T6+T3@20,T6+T3@18 --form loss >> work/renders/batch2.log 2>&1
echo done >> work/renders/batch2.log
