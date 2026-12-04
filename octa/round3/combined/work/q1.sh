#!/bin/bash
# q1.sh : first look of the second stage (one process at a time)
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/networks
./work/bq.sh 6002 b6002 basic,wiring,zone > work/r/b6002.out 2>&1
./py.sh work/lookr.py render r1 work/r/b6001 work/r/b6002
./py.sh work/lookr.py measure r1
./py.sh work/lookr.py sheet work/look/r1_triton.png triton_3mm r1
./py.sh work/lookr.py sheet work/look/r1_plex.png plex_3mm r1
echo "$(date -u +%H:%M:%S) R1 DONE"
./py.sh work/lookr.py render v1 networks/eye6001_3mm_fovea networks/eye6002_3mm_fovea
./py.sh work/lookr.py measure v1
echo "$(date -u +%H:%M:%S) V1 DONE"
./py.sh work/lookr.py render sprouts $S/eye6001_3mm_fovea $S/eye6002_3mm_fovea
./py.sh work/lookr.py measure sprouts
echo "$(date -u +%H:%M:%S) SPROUTS DONE"
