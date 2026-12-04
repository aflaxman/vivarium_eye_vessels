#!/bin/bash
M=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/branches
while pgrep -f "queue_final.sh|queue_checks.sh|queue_probes.sh" > /dev/null; do sleep 5; done
cd $M
for s in 6001 6101; do [ -f work/out/reach_$s.json ] || ./py.sh work/code/reach_test.py $s work/out/reach_$s.json > work/out/reach_$s.log 2>&1; done
echo "$(date -u +%H:%M:%S) done"
