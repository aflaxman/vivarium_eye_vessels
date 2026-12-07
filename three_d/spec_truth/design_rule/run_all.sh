#!/bin/bash
# One process at a time, each under nice, a memory limit and a timeout.
D=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/spec_truth/design_rule
N=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/networks
export PYTHONPATH=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_base/src
export PYTHONDONTWRITEBYTECODE=1
run() { ( ulimit -v 4000000; timeout 600 nice -n 15 /opt/vev/bin/python -B $D/probe_rule.py "$@" ) > /dev/null 2>> $D/run_all.err; echo "$(date -u +%H:%M:%S) exit $? $1 $2 $3 $4 $5" >> $D/run_all.log; }
cd /tmp
run big $D/tubes_eye6001_field.npz 500 12.0 4 $D/big_500x12um_fine4.json
run planted $D/planted.json
for e in 6002 6003 6004 6005 6006; do run eye $N/eye${e}_3mm_fovea plex_3mm 4 $D/eye${e}_plex_3mm_fine4.json; done
run eye $N/eye6001_3mm_fovea plex_3mm 8 $D/eye6001_plex_3mm_fine8.json
run big $D/tubes_eye6001_field.npz 500 12.0 8 $D/big_500x12um_fine8.json
run big $D/tubes_eye6001_field.npz 400 15.0 4 $D/big_400x15um_fine4.json
echo "$(date -u +%H:%M:%S) all done" >> $D/run_all.log
