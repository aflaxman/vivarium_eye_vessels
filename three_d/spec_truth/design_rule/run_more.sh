#!/bin/bash
D=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/spec_truth/design_rule
N=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/networks
export PYTHONPATH=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_base/src
export PYTHONDONTWRITEBYTECODE=1
until grep -q "all done" $D/run_all.log; do sleep 3; done
run() { ( ulimit -v 4000000; timeout 600 nice -n 15 /opt/vev/bin/python -B $D/probe_more.py "$@" ) > /dev/null 2>> $D/run_more.err; echo "$(date -u +%H:%M:%S) exit $? $1" >> $D/run_more.log; }
cd /tmp
run tilt $D/tilt.json
run crossings $D/crossings.json $N/eye6001_3mm_fovea $N/eye6002_3mm_fovea $N/eye6003_3mm_fovea $N/eye6004_3mm_fovea $N/eye6005_3mm_fovea $N/eye6006_3mm_fovea
run pattern $D/pattern.json
echo "$(date -u +%H:%M:%S) all done" >> $D/run_more.log
