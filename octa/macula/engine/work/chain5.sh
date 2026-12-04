#!/bin/bash
# One process at a time, after chain4: one more scan (the template of the thin channels ends at 0.25 mm2).
E=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/engine
cd $E
while pgrep -f "work/chain4.sh" > /dev/null; do sleep 5; done
./py.sh code/scan.py variants/ref40_f15_tm1_nt_hold_tq25.json > work/scan_queue8.log 2>&1
./py.sh code/kept_courses.py base ref40_f15_tm1_nt_hold_tq25 > work/kept_courses__ref40_f15_tm1_nt_hold_tq25.md 2>&1
echo "scan tq25 done $(date -u +%H:%M:%S)" >> work/chain5.log
