#!/bin/bash
# measure4.sh FOLDER RUNS: waits for so many runs and measures them by all groups with four workers
cd /dev/shm/look2; until [ $(ls $1/*.png 2>/dev/null | grep -vc export) -ge $2 ]; do sleep 3; done; sleep 2
for w in 0 1 2 3; do (OMP_NUM_THREADS=1 /opt/vev/bin/python -B neigh_runs.py $1 $w 4; OMP_NUM_THREADS=1 /opt/vev/bin/python -B five_more.py $1 $w 4; OMP_NUM_THREADS=1 /opt/vev/bin/python -B measure_runs.py $1 $w 4 > /dev/null 2>&1) & done; wait
