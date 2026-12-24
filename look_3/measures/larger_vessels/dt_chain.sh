#!/bin/bash
cd /dev/shm/look2; L=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p
until ! ps -eo args | grep -v grep | grep -q "deep_try.py .* dt1.json 2001,2005,6001 dt1 $1 3"; do sleep 2; done
OMP_NUM_THREADS=1 exec /opt/vev/bin/python -B deep_try.py $L/deep_design10.json dt2.json 2001,2005,6001 dt1 $1 3 > dt2_$1.log 2>&1
