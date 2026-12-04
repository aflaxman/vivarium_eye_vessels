#!/bin/bash
# tenth set (second agent, 15:03; takes over from batch9, whose FD15 runs on eye 6001 are done): the check of
# the port into the common renderer; both network probes at 15 um on the other eyes; PLEX Elite if it runs
cd "$(dirname "$0")/.."
while pgrep -f "code/run_models.py" > /dev/null || pgrep -f "port_check.py" > /dev/null; do sleep 3; done
py() { code/py.sh "$@" 2>&1 | grep --line-buffered -v Warning; }
for device in angiovue_3mm triton_3mm; do for design in lobules sprouts; do for which in asis vl; do py code/render_vl/port_check.py $device ${design}_6001_3 $which; done; done; done
for eye in 6002 6003 6004; do for device in angiovue_3mm triton_3mm; do for design in lobules sprouts; do py code/run_models.py $device ${design}_${eye}_3 FD15_VLB pairs=0; done; done; done
for design in lobules sprouts; do py code/run_models.py plex_3mm ${design}_6001_3 A0 VLB D20_VLB pairs=0; done
for which in asis vl; do py code/render_vl/port_check.py plex_3mm lobules_6001_3 $which; done
