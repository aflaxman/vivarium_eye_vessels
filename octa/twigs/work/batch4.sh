#!/bin/bash
# After the full runs: labels and section 4 numbers per rule; the tiles of the panel; the sheets.
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/twigs
until [ "$(tail -1 work/renders/batch3.log 2>/dev/null)" = "done" ]; do sleep 10; done
nice -n 5 ./run.sh work/label_counts.py T1 T6+T3 T6+T3@20 T1+T6+T3@20 > work/label_counts.log 2>&1
nice -n 5 ./run.sh code/make_panel.py "T6+T3@20" "T1+T6+T3@20" > work/panel.log 2>&1
for pair in "lobules 6001 20-29_2_L" "fitted 6002 50-59_1_L"; do
  set -- $pair
  nice -n 5 ./run.sh code/make_sheets.py $1 $2 triton_3mm $3 T0 T1 T6+T3 T6+T3@20 T1+T6+T3@20 >> work/sheets.log 2>&1
  nice -n 5 ./run.sh code/make_sheets.py $1 $2 triton_3mm $3 T0 T1 T6+T3 T6+T3@20 T1+T6+T3@20 --mark >> work/sheets.log 2>&1
done
echo done >> work/sheets.log
