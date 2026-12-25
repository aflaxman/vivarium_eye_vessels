#!/bin/bash
# keeps.sh "FOLDER PREFIX ANSWER OUT" ... : kept arrays, one after the other, three eyes at a time
cd /dev/shm/look2; for q in "$@"; do set -- $q; for w in 0 1 2; do (OMP_NUM_THREADS=1 setsid -w nohup /opt/vev/bin/python -B fast.py keep tw1_design.json $3 $1 $2 2001,2005,6001 $4 $w 3 > $4_$w.log 2>&1 < /dev/null) & done; wait; done; echo done > keeps_$$.done
