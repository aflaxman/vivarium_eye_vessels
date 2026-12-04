#!/bin/bash
# eighth set (second agent, 14:36): both network probes at once at the cut of 15 um; then PLEX Elite if it runs
cd "$(dirname "$0")/.."
while pgrep -f "code/batch7.sh" > /dev/null || pgrep -f "code/run_models.py" > /dev/null; do sleep 3; done
py() { code/py.sh "$@" 2>&1 | grep --line-buffered -v Warning; }
for device in angiovue_3mm triton_3mm; do for design in lobules sprouts; do py code/run_models.py $device ${design}_6001_3 FD15_VLB pairs=0; done; done
for design in lobules sprouts; do py code/run_models.py plex_3mm ${design}_6001_3 A0 VLB D20_VLB pairs=0; done
