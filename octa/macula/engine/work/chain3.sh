#!/bin/bash
# One process at a time, after chain2: measure again with the new rows, one more scan, the checks of the
# finalists, the drawings, then the OCTA step.
E=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/engine
cd $E
while pgrep -f "work/chain2.sh" > /dev/null; do sleep 5; done
L=work/chain3.log
./py.sh code/scan.py variants/ref40_f15_tm1_nt_b03.json > work/scan_queue6.log 2>&1
./py.sh code/scan.py variants/base.json variants/ref40_f15_tm1_nt.json variants/ref40_f3_tm1_nt.json variants/ref40_f0_tm1_nt.json variants/ref40_f15_tm1_nt_b03.json variants/tthinneg.json variants/tthinneg_f15.json variants/fine3_tthinneg.json variants/tthinneg_ref40.json variants/fgneg.json --force > work/scan_remeasure.log 2>&1
echo "scans done $(date -u +%H:%M:%S)" >> $L
for v in ref40_f15_tm1_nt ref40_f15_tm1_nt_b03 ref40_f0_tm1_nt tthinneg_f15 tthinneg; do ./py.sh code/kept_courses.py base $v > work/kept_courses__$v.md 2>&1; done
echo "kept_courses done $(date -u +%H:%M:%S)" >> $L
./py.sh code/pins.py base ref40_f15_tm1_nt tthinneg_f15 > work/pins.log 2>&1
echo "pins done $(date -u +%H:%M:%S)" >> $L
./py.sh code/time_stage.py ref40_f15_tm1_nt 6001 6002 > work/time_stage.log 2>&1
echo "timing done $(date -u +%H:%M:%S)" >> $L
./py.sh code/draw.py 6001 sheets/eye6001_finalists.png base ref40_f15_tm1_nt tthinneg_f15 tthinneg_ref40 > work/draw.log 2>&1
./py.sh code/draw.py 6002 sheets/eye6002_finalists.png base ref40_f15_tm1_nt tthinneg_f15 tthinneg_ref40 >> work/draw.log 2>&1
echo "drawings done $(date -u +%H:%M:%S)" >> $L
code/octa_step.sh "6001 6002" base ref40_f15_tm1_nt tthinneg_f15 > work/octa_step.log 2>&1
echo "octa step done $(date -u +%H:%M:%S)" >> $L
