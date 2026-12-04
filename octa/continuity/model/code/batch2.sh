#!/bin/bash
# second set of runs (after the look law was found to need its own CV); finished variants are skipped
cd "$(dirname "$0")/.."
while pgrep -f "code/run_models.py" > /dev/null; do sleep 5; done
run() { code/py.sh code/run_models.py "$@" 2>&1 | grep --line-buffered -v Warning; }
for design in lobules sprouts units; do run angiovue_3mm ${design}_6001_3 A0 L LB LBChuman B Chuman W WL WLB VL VLB VLBChuman; done
for design in lobules sprouts units; do run triton_3mm ${design}_6001_3 A0 L WL VL VLB VL32 VLB32 VLBChuman32; done
