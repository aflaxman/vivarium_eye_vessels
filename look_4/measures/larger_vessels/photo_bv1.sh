#!/bin/bash
# photo_bv1.sh WORKER: the pictures of B1 B2 B3 under the trial camera with the grey at the feet
cd /dev/shm/look2; for v in B1 B2 B3; do OMP_NUM_THREADS=1 /opt/vev/bin/python -B haze_net.py "/dev/shm/look2/bv1/${v}_*.pkl" /dev/shm/look2/t2_$v 186,187,188,189,190,191,192,193,194 $1 3; done
