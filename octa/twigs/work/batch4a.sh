#!/bin/bash
# After the full runs: the cut at the lumen below which a fundus photograph shows no vessel (23.5 um): screening on four
# eyes, flow, same tissue; then labels and section 4 numbers for every kept rule.
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/twigs
R2=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2
until [ "$(tail -1 work/renders/batch3.log 2>/dev/null)" = "done" ]; do sleep 10; done
nice -n 5 ./run.sh code/render_rules.py lobules triton_3mm --eyes 6001,6002,6003,6004 --rules "T6+T3@23.5" --form loss >> work/renders/batch4a.log 2>&1
echo screened >> work/renders/batch4a.log
nice -n 5 ./run.sh code/flow_rules.py $R2/lobules/networks/6001_fovea3mm work/flow/lobules_6001_23.json "T6+T3@23.5" > work/flow/lobules_6001_23.log 2>&1
nice -n 5 ./run.sh code/flow_rules.py $R2/fitted/networks/6001_fovea3mm work/flow/fitted_6001_23.json "T6+T3@23.5" > work/flow/fitted_6001_23.log 2>&1
nice -n 5 ./run.sh work/same_tissue_rules.py lobules "T6+T3@23.5" > work/same_tissue_23_lobules.log 2>&1
nice -n 5 ./run.sh work/same_tissue_rules.py fitted "T6+T3@23.5" > work/same_tissue_23_fitted.log 2>&1
nice -n 5 ./run.sh work/label_counts.py T1 T6+T3 "T6+T3@20" "T1+T6+T3@20" "T6+T3@23.5" > work/label_counts.log 2>&1
echo done >> work/renders/batch4a.log
