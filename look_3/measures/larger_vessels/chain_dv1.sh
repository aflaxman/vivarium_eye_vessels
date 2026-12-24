#!/bin/bash
cd /dev/shm/look2; L=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p
while pgrep -f "deep_try2.py .*du1.json" > /dev/null; do sleep 3; done
OMP_NUM_THREADS=1 setsid -w nohup /opt/vev/bin/python -B deep_try3.py $L/deep_design10.json dv1.json 2001,2005,6001 dv1 vx1.json $1 3 > dv1_$1.log 2>&1 < /dev/null
