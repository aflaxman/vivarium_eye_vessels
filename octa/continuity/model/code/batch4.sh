#!/bin/bash
# fourth set (second agent, 13:50): probes of what the superficial slab holds, with the instrument model VLB
cd "$(dirname "$0")/.."
while pgrep -f "code/run_models.py" > /dev/null; do sleep 3; done
run() { code/py.sh code/run_models.py "$@" 2>&1 | grep --line-buffered -v Warning; }
for design in lobules sprouts; do run angiovue_3mm ${design}_6001_3 F_VLB T60F_VLB T40F_VLB D20_VLB FD20_VLB T40FD20_VLB X_VLB; done
for design in lobules sprouts; do run triton_3mm ${design}_6001_3 F_VLB T40F_VLB D20_VLB T40FD20_VLB; done
