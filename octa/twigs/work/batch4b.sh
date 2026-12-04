#!/bin/bash
# The tiles of the panel and the sheets. usage: batch4b.sh RULE_A RULE_B
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/twigs
A="$1"; B="$2"
until [ "$(tail -1 work/renders/batch4a.log 2>/dev/null)" = "done" ]; do sleep 10; done
nice -n 5 ./run.sh code/make_panel.py "$A" "$B" > work/panel.log 2>&1
echo "panel exit $?" >> work/panel.log
# the sheets need the pictures of both rules for the two eyes shown, if the full runs did not make them
nice -n 5 ./run.sh code/render_rules.py lobules triton_3mm --eyes 6001 --rules "$A,$B" --form loss >> work/renders/batch4b.log 2>&1
nice -n 5 ./run.sh code/render_rules.py fitted triton_3mm --eyes 6002 --rules "$A,$B" --form loss >> work/renders/batch4b.log 2>&1
nice -n 5 ./run.sh code/make_sheets.py lobules 6001 triton_3mm 20-29_2_L T0 T1 T6+T3 "$A" "$B" >> work/sheets.log 2>&1
nice -n 5 ./run.sh code/make_sheets.py lobules 6001 triton_3mm 20-29_2_L T0 T1 T6+T3 "$A" "$B" --mark >> work/sheets.log 2>&1
nice -n 5 ./run.sh code/make_sheets.py fitted 6002 triton_3mm 50-59_1_L T0 T1 T6+T3 "$A" "$B" >> work/sheets.log 2>&1
nice -n 5 ./run.sh code/make_sheets.py fitted 6002 triton_3mm 50-59_1_L T0 T1 T6+T3 "$A" "$B" --mark >> work/sheets.log 2>&1
echo done >> work/sheets.log
