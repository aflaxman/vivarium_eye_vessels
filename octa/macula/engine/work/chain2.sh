#!/bin/bash
# One process at a time: wait for the fourth scan queue, then two reports, two scans, a third report.
E=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/engine
cd $E
while pgrep -f "code/scan.py variants/ref40_f3_tm1_nt.json" > /dev/null; do sleep 5; done
for v in ref40_f15_tm1_nt tthinneg_f15; do
  ./py.sh -m vivarium_eye_vessels.vnv.report variants/specs/$v.yaml --output-dir work/reports/$v > work/report_$v.log 2>&1
  echo "report $v done $(date -u +%H:%M:%S)" >> work/chain2.log
done
./py.sh code/scan.py variants/ref40_f0_tm1_nt.json variants/tthinneg_ref40.json > work/scan_queue5.log 2>&1
echo "scan queue 5 done $(date -u +%H:%M:%S)" >> work/chain2.log
./py.sh -m vivarium_eye_vessels.vnv.report variants/specs/tthinneg.yaml --output-dir work/reports/tthinneg > work/report_tthinneg.log 2>&1
echo "report tthinneg done $(date -u +%H:%M:%S)" >> work/chain2.log
