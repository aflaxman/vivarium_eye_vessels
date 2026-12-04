#!/bin/bash
# After the checks: the probe "without the bed of the nerve fibre layer" on the final network and on the network as
# specified, two acquisitions, both devices, form VL (pictures only).
M=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/branches
H=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/harness
while pgrep -f "queue_final.sh|queue_checks.sh" > /dev/null; do sleep 5; done
say() { echo "$(date -u +%H:%M:%S) $*"; }
cd $H
say "final network without the nerve fibre bed"
[ -f $M/work/out/final_6001__probe_no_nfl.json ] || ./py.sh measure.py $M/networks/eye6001_3mm_fovea --final --forms VL --probe no_nfl --name final_6001__probe_no_nfl --out $M/work/out 2>&1 | tail -1 | cut -c1-80
say "network as specified without the nerve fibre bed"
[ -f $M/work/out/spec_6001__probe_no_nfl_final.json ] || ./py.sh measure.py $M/work/nets/spec_eye6001_3mm --final --forms VL --probe no_nfl --name spec_6001__probe_no_nfl_final --out $M/work/out 2>&1 | tail -1 | cut -c1-80
say "done"
