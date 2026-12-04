#!/bin/bash
# Queue 7: the package's report on the seeds 101 to 108 per variant (through Vivarium, as the check ran it).
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/build
./py.sh code/mkspec.py U S S0 Bm B0 Bs > work/logs/mkspec.log 2>&1
mkdir -p work/reports
for name in U S Bs Bm B0; do
  if [ ! -f work/reports/$name/report.json ]; then
    ./py.sh -m vivarium_eye_vessels.vnv.report specs/$name.yaml --seeds 101,102,103,104,105,106,107,108 --output-dir work/reports/$name > work/logs/report_$name.log 2>&1 || echo "FAILED report $name"
  fi
  echo "report $name $(date -u +%H:%M:%S)"
done
./py.sh code/report_tables.py U S Bs Bm B0 > work/logs/report_tables.log 2>&1
date -u
