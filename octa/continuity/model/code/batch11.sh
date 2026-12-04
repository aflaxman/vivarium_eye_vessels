#!/bin/bash
# eleventh set (second agent, 15:12): the stand-in form of the report's last section through the patched renderer
cd "$(dirname "$0")/.."
while pgrep -f "code/batch10.sh" > /dev/null || pgrep -f "code/run_models.py" > /dev/null || pgrep -f "port_check.py" > /dev/null; do sleep 3; done
py() { code/py.sh "$@" 2>&1 | grep --line-buffered -v Warning; }
for device in angiovue_3mm triton_3mm; do for design in lobules sprouts; do py code/render_vl/port_check.py $device ${design}_6001_3 vlprobe; done; done
