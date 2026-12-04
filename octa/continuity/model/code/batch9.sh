#!/bin/bash
# ninth set (second agent, 14:43; replaces batch8, which had not started): both network probes at the cut of
# 15 um; the check of the port into the common renderer; PLEX Elite if it runs
cd "$(dirname "$0")/.."
while pgrep -f "code/batch7.sh" > /dev/null || pgrep -f "code/run_models.py" > /dev/null; do sleep 3; done
py() { code/py.sh "$@" 2>&1 | grep --line-buffered -v Warning; }
for device in angiovue_3mm triton_3mm; do for design in lobules sprouts; do py code/run_models.py $device ${design}_6001_3 FD15_VLB pairs=0; done; done
for device in angiovue_3mm triton_3mm; do for design in lobules sprouts; do for which in asis vl; do py code/render_vl/port_check.py $device ${design}_6001_3 $which; done; done; done
for design in lobules sprouts; do py code/run_models.py plex_3mm ${design}_6001_3 A0 VLB D20_VLB pairs=0; done
for which in asis vl; do py code/render_vl/port_check.py plex_3mm lobules_6001_3 $which; done
