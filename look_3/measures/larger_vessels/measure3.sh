#!/bin/bash
# measure3.sh FOLDER WORKERS: measures every picture of a folder by all groups
cd /dev/shm/look2
for ((w = 0; w < $2; w++)); do (OMP_NUM_THREADS=1 /opt/vev/bin/python -B neigh_runs.py $1 $w $2; OMP_NUM_THREADS=1 /opt/vev/bin/python -B five_more.py $1 $w $2; OMP_NUM_THREADS=1 /opt/vev/bin/python -B measure_runs.py $1 $w $2 > /dev/null 2>&1) & done; wait
