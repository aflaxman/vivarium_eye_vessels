#!/bin/bash
# measure_loop.sh FOLDER UNTIL(seconds): measures what comes, one process
cd /dev/shm/look2; T=$(( $(date +%s) + $2 )); while [ $(date +%s) -lt $T ]; do OMP_NUM_THREADS=1 nice -n 4 /opt/vev/bin/python -B neigh_runs.py $1 0 1; OMP_NUM_THREADS=1 nice -n 4 /opt/vev/bin/python -B five_more.py $1 0 1; OMP_NUM_THREADS=1 nice -n 4 /opt/vev/bin/python -B measure_runs.py $1 0 1 > /dev/null 2>&1; sleep 5; done
