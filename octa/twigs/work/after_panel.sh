#!/bin/bash
# After the panel and the sheets: flow of rule B, the renderer as it is now against the frozen copy.
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/twigs
R2=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2
until [ "$(tail -1 work/sheets.log 2>/dev/null)" = "done" ]; do sleep 10; done
nice -n 5 ./run.sh code/flow_rules.py $R2/lobules/networks/6001_fovea3mm work/flow/lobules_6001_B.json "T1+T6+T3@20" "T1@20" > work/flow/lobules_6001_B.log 2>&1
nice -n 5 ./run.sh code/flow_rules.py $R2/fitted/networks/6001_fovea3mm work/flow/fitted_6001_B.json "T1+T6+T3@20" "T1@20" > work/flow/fitted_6001_B.log 2>&1
nice -n 5 ./run.sh work/compare_devices.py > work/compare_devices.log 2>&1
echo done >> work/after_panel.log
