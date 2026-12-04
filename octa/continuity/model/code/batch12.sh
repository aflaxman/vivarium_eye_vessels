#!/bin/bash
# twelfth set (second agent, 15:11): the probe at 15 um on round 1 units of eye 6001, for the sheets
cd "$(dirname "$0")/.."
while pgrep -f "code/batch10.sh" > /dev/null || pgrep -f "code/batch11.sh" > /dev/null || pgrep -f "code/run_models.py" > /dev/null || pgrep -f "port_check.py" > /dev/null; do sleep 3; done
py() { code/py.sh "$@" 2>&1 | grep --line-buffered -v Warning; }
for device in angiovue_3mm triton_3mm; do py code/run_models.py $device units_6001_3 FD15_VLB pairs=0; done
