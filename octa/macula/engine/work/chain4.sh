#!/bin/bash
# One process at a time, after chain3: the closing stage that holds every vessel a photograph shows.
E=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/engine
cd $E
while pgrep -f "work/chain3.sh" > /dev/null; do sleep 5; done
L=work/chain4.log
./py.sh code/same_as_pinned.py 6001 > work/same_as_pinned_last.log 2>&1
./py.sh code/scan.py variants/ref40_f15_tm1_nt_hold.json variants/ref40_f15_tm1_nt_hold_b03.json > work/scan_queue7.log 2>&1
for v in ref40_f15_tm1_nt_hold ref40_f15_tm1_nt_hold_b03; do ./py.sh code/kept_courses.py base $v > work/kept_courses__$v.md 2>&1; done
echo "scans and kept_courses done $(date -u +%H:%M:%S)" >> $L
./py.sh -m vivarium_eye_vessels.vnv.report variants/specs/ref40_f15_tm1_nt_hold.yaml --output-dir work/reports/ref40_f15_tm1_nt_hold > work/report_ref40_f15_tm1_nt_hold.log 2>&1
echo "report hold done $(date -u +%H:%M:%S)" >> $L
code/octa_step.sh "6001 6002" ref40_f15_tm1_nt_hold >> work/octa_step.log 2>&1
echo "octa step hold done $(date -u +%H:%M:%S)" >> $L
./py.sh code/pins.py ref40_f15_tm1_nt_hold >> work/pins.log 2>&1
echo "pins hold done $(date -u +%H:%M:%S)" >> $L
