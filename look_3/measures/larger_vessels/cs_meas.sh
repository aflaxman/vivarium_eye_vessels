#!/bin/bash
# cs_meas.sh FOLDER WORKERS RUNS: measures both pictures of every run as they come
cd /dev/shm/look2; until [ $(ls $1/*_deep.png 2>/dev/null | grep -vc export) -ge $3 ]; do sleep 2; done; sleep 1
for ((w = 0; w < $2; w++)); do (OMP_NUM_THREADS=1 nice -n 5 /opt/vev/bin/python -B meas_fin.py $1 $w $2 > /dev/null 2>&1) & done; wait
rm -rf $1_up; mkdir $1_up; for p in $1/*.json; do s=$(basename $p .json); ln -s ../$1/$s.png $1_up/$s.png; cp $p $1_up/; done
for ((w = 0; w < $2; w++)); do (OMP_NUM_THREADS=1 nice -n 5 /opt/vev/bin/python -B neigh_runs.py $1_up $w $2; OMP_NUM_THREADS=1 nice -n 5 /opt/vev/bin/python -B five_more.py $1_up $w $2; OMP_NUM_THREADS=1 nice -n 5 /opt/vev/bin/python -B measure_runs.py $1_up $w $2 > /dev/null 2>&1) & done; wait; date -u +%H:%M:%SZ > $1.done
