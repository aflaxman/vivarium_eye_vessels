#!/bin/bash
# veil_run.sh VARIANTS NETS PREFIX EYES OUT WORKERS : pictures, then their numbers
cd /dev/shm/look2; for w in $(seq 0 $(($6-1))); do (OMP_NUM_THREADS=1 setsid nohup /opt/vev/bin/python -B veil_try.py $1 $2 $3 $4 $5 $w $6 > $5_$w.log 2>&1 < /dev/null) & done; wait
for w in $(seq 0 $(($6-1))); do (OMP_NUM_THREADS=1 setsid nohup /opt/vev/bin/python -B veil_score.py measure $5 $w $6 > $5_num_$w.log 2>&1 < /dev/null) & done; wait; echo "done $(date -u +%H:%M:%SZ)" > $5.done
