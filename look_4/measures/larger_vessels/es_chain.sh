#!/bin/bash
cd /dev/shm/look2; E=141,142,143,144,145,146,147,148,149; F=gain,n1_off,n1_30,n1_g,loss,veil,veil_pow
OMP_NUM_THREADS=1 /opt/vev/bin/python -B es.py kept3 $E es_v1s.json es_v1.json 20 free=$F,loss_pow,grain w:bands=1.5 procs=4 > es_v1.log 2>&1 < /dev/null
OMP_NUM_THREADS=1 /opt/vev/bin/python -B es.py kept3 $E es_v2s.json es_v2.json 20 free=$F,loss_pow w:bands=1.5 procs=4 > es_v2.log 2>&1 < /dev/null
OMP_NUM_THREADS=1 /opt/vev/bin/python -B es.py kept3 $E es_v3s.json es_v3.json 20 free=$F,grain w:bands=1.5 procs=4 > es_v3.log 2>&1 < /dev/null
echo done > es_chain.done
