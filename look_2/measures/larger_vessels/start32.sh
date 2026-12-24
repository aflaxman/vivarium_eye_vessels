#!/bin/bash
# start32.sh SETTINGS EYES FOLDER WORKERS [nets]: named settings about design 32, in the background
cd /dev/shm/look2; L=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p
for ((w = 0; w < $4; w++)); do OMP_NUM_THREADS=1 nohup nice -n 5 /opt/vev/bin/python -B check32.py ${DESIGN:-$L/design32.json} $1 $2 $3 $w $4 $5 > $3_$w.log 2>&1 & done
