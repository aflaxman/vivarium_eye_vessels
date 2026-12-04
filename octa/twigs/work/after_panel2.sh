#!/bin/bash
# After after_panel.sh: same tissue of the two rules of the panel with the final code, AngioVue sheets, the tiles checked.
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/twigs
until [ "$(tail -1 work/after_panel.log 2>/dev/null)" = "done" ]; do sleep 10; done
nice -n 5 ./run.sh work/same_tissue_rules.py lobules "T6+T3@20" "T1+T6+T3@20" > work/same_tissue_AB_lobules.log 2>&1
nice -n 5 ./run.sh work/same_tissue_rules.py fitted "T6+T3@20" "T1+T6+T3@20" > work/same_tissue_AB_fitted.log 2>&1
nice -n 5 ./run.sh code/make_sheets.py lobules 6001 angiovue_3mm 20-29_2_L T0 T1 T6+T3 "T6+T3@20" "T1+T6+T3@20" >> work/sheets2.log 2>&1
nice -n 5 ./run.sh code/make_sheets.py fitted 6002 angiovue_3mm 50-59_1_L T0 T1 T6+T3 "T6+T3@20" "T1+T6+T3@20" >> work/sheets2.log 2>&1
nice -n 5 ./run.sh work/check_tiles.py > work/panel_check.log 2>&1
echo done >> work/after_panel2.log
