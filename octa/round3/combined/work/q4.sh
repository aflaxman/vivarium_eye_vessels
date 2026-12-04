#!/bin/bash
# q4.sh : round 3 of the looks: builds, the same tissue at another centre, nasal windows of a dense and a sparse eye, renders, measures, sheets
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined
while pgrep -f "work/q3.sh|work/lookr.py|work/b.py|work/exp.py|measure_net.py" > /dev/null; do sleep 3; done
say() { echo "$(date -u +%H:%M:%S) $*"; }
T=d; L=r3
./work/bq.sh 6001 ${T}6001 basic,wiring,zone,free,deep > work/r/${T}6001.out 2>&1; say "6001 built and measured"
./work/bq.sh 6002 ${T}6002 basic,wiring,zone > work/r/${T}6002.out 2>&1; say "6002"
./work/bq.sh 6001 ${T}6001m4 nasal 4.0 0.5 0.0 > work/r/${T}6001m4.out 2>&1; say "6001 m4"
for region in field saved; do ./work/ja.sh same_tissue.py work/r/${T}6001 work/r/${T}6001m4 work/r/${T}6001_shift_$region.json --region $region 2>&1 | cut -c1-400 | tr '\n' ' '; echo; done
./work/bq.sh 6006 ${T}6006m4 nasal 4.0 0.5 0.0 > work/r/${T}6006m4.out 2>&1; say "6006 m4"
./py.sh work/lookr.py render $L work/r/${T}6001 work/r/${T}6002
./py.sh work/lookr.py measure $L
./py.sh work/lookr.py sheet work/look/${L}_triton.png triton_3mm $L
./py.sh work/lookr.py sheet work/look/${L}_plex.png plex_3mm $L
say "LOOK DONE"
./work/ex.sh 6001 e4_6001 '{"grow": {"dcp": {"align": 0.35, "seed_dev_deg": 18.0}}, "axis_noise": {"svp": 0.25, "icp": 0.35, "dcp": 0.1}}' deep
say "Q4 DONE"
