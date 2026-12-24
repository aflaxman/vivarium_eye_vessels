#!/bin/bash
cd /dev/shm/look2; until [ $(ls $1/*_deep.png 2>/dev/null | grep -vc export) -ge $3 ]; do sleep 2; done; sleep 1
for ((w = 0; w < $2; w++)); do (OMP_NUM_THREADS=1 nice -n 5 /opt/vev/bin/python -B meas_deep.py $1 $w $2 > /dev/null 2>&1) & done; wait; date -u +%H:%M:%SZ > $1.done
