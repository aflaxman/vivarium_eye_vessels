#!/bin/bash
# nv.sh VARIANTS.json EYES OUT : nets of single changes of the answer, their kept arrays
cd /dev/shm/look2; for w in 0 1 2; do (OMP_NUM_THREADS=1 setsid -w nohup /opt/vev/bin/python -B tw_try.py tw1_design.json tw1_ans.json $1 $2 $3 $w 3 nets > $3_$w.log 2>&1 < /dev/null) & done; wait
for v in $(/usr/bin/python3 -I -c "import json,sys; print(' '.join(json.load(open('/dev/shm/look2/$1'))))"); do for w in 0 1 2; do (OMP_NUM_THREADS=1 setsid -w nohup /opt/vev/bin/python -B fast.py keep tw1_design.json tw1_ans.json $3 $v $2 $3_kept_$v $w 3 > $3_kept_${v}_$w.log 2>&1 < /dev/null) & done; wait; done; echo done > $3.done
