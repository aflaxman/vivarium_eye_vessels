#!/bin/bash
# q2.sh TAG : one look round of the second stage (one process at a time): builds, the judge's parts, the third dimension, renders, measures, sheets
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined
T=$1; L=$2
while pgrep -f "work/q1.sh|work/lookr.py|work/b.py|measure_net.py" > /dev/null; do sleep 3; done
say() { echo "$(date -u +%H:%M:%S) $*"; }
./work/bq.sh 6001 ${T}6001 basic,wiring,zone,free > work/r/${T}6001.out 2>&1; say "6001 built and measured"
./work/bq.sh 6002 ${T}6002 basic,wiring,zone > work/r/${T}6002.out 2>&1; say "6002"
./py.sh work/lookr.py render $L work/r/${T}6001 work/r/${T}6002
./py.sh work/lookr.py measure $L
./py.sh work/lookr.py sheet work/look/${L}_triton.png triton_3mm $L
./py.sh work/lookr.py sheet work/look/${L}_plex.png plex_3mm $L
say "LOOK DONE"
./work/bq.sh 6104 ${T}6104 basic,wiring,zone > work/r/${T}6104.out 2>&1; say "6104"
./work/bq.sh 6102 ${T}6102 basic,wiring,zone > work/r/${T}6102.out 2>&1; say "6102"
./work/bq.sh 6001 ${T}6001m4 nasal 4.0 0.5 0.0 > work/r/${T}6001m4.out 2>&1; say "6001 m4"
./work/bq.sh 6006 ${T}6006m4 nasal 4.0 0.5 0.0 > work/r/${T}6006m4.out 2>&1; say "6006 m4"
./work/ja.sh r3third.py combined ${T}6001 work/r/${T}6001 work/r/${T}6001.third.json > work/r/${T}6001.third.log 2>&1; say "third"
./work/ja.sh r3planes.py combined ${T}6001m4 work/r/${T}6001m4 work/r/${T}6001m4.planes.json > work/r/${T}6001m4.planes.log 2>&1; say "planes"
say "Q2 DONE"
