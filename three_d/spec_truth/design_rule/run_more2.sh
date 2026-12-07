#!/bin/bash
D=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/spec_truth/design_rule
N=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/networks
export PYTHONPATH=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_base/src
export PYTHONDONTWRITEBYTECODE=1
cd /tmp
( ulimit -v 4000000; timeout 600 nice -n 15 /opt/vev/bin/python -B $D/probe_more.py crossings $D/crossings.json $N/eye6001_3mm_fovea $N/eye6002_3mm_fovea $N/eye6003_3mm_fovea $N/eye6004_3mm_fovea $N/eye6005_3mm_fovea $N/eye6006_3mm_fovea ) > $D/crossings.out 2>&1
echo "$(date -u +%H:%M:%S) crossings ended with $?" >> $D/run_more.log
( ulimit -v 4000000; timeout 600 nice -n 15 /opt/vev/bin/python -B $D/probe_more.py pattern $D/pattern.json ) > $D/pattern.out 2>&1
echo "$(date -u +%H:%M:%S) pattern ended with $?" >> $D/run_more.log
