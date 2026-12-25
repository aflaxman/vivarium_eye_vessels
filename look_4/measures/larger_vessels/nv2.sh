#!/bin/bash
# nv2.sh VARIANTS.json EYES OUT ANSWER.json : nets of single changes of an answer, and their kept arrays (at the answer's height of the slab)
cd /dev/shm/look2; for w in 0 1 2; do (OMP_NUM_THREADS=1 setsid -w nohup /opt/vev/bin/python -B tw_try.py tw1_design.json $4 $1 $2 $3 $w 3 nets > $3_$w.log 2>&1 < /dev/null) & done; wait
for v in $(/usr/bin/python3 -I -c "import json,sys; print(' '.join(json.load(open('/dev/shm/look2/$1'))))"); do for w in 0 1 2; do (OMP_NUM_THREADS=1 setsid -w nohup /opt/vev/bin/python -B fast.py keep tw1_design.json $4 $3 $v $2 $3_kept_$v $w 3 > $3_kept_${v}_$w.log 2>&1 < /dev/null) & done; wait; done; echo done > $3.done
