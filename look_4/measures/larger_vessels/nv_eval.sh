#!/bin/bash
# nv_eval.sh OUT EYES START.json VARIANT... : the camera set anew for every bed, then all counts
cd /dev/shm/look2; O=$1; E=$2; S=$3; shift 3; mkdir -p ${O}p
for v in "$@"; do until [ $(ls ${O}_kept_$v/*.npz 2>/dev/null | wc -l) -ge $(echo $E | tr ',' '\n' | wc -l) ]; do sleep 3; done; sleep 2
OMP_NUM_THREADS=1 /opt/vev/bin/python -B es.py ${O}_kept_$v $E $S ${O}_es_$v.json 14 free=gain,n1_off,n1_30,loss,loss_pow,veil,veil_pow w:bands=1.5 procs=3 > ${O}_es_$v.log 2>&1 < /dev/null
OMP_NUM_THREADS=1 /opt/vev/bin/python -B fast_pics.py ${O}_kept_$v $E ${O}_es_$v.json $v ${O}p > /dev/null 2>&1; for w in 0 1 2; do (OMP_NUM_THREADS=1 /opt/vev/bin/python -B veil_score.py measure ${O}p $w 3 > /dev/null 2>&1 < /dev/null) & done; wait; echo "$v done $(date -u +%H:%M:%SZ)" >> ${O}_eval.log; done
