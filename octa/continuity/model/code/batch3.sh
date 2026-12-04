#!/bin/bash
# third set: probes of the network and averages on AngioVue, then the other eyes on AngioVue
cd "$(dirname "$0")/.."
while pgrep -f "code/batch2.sh" > /dev/null || pgrep -f "code/run_models.py" > /dev/null; do sleep 5; done
run() { code/py.sh code/run_models.py "$@" 2>&1 | grep --line-buffered -v Warning; }
for design in lobules sprouts units; do run angiovue_3mm ${design}_6001_3 X_VLB F_VLB T60_VLB T40F_VLB VLBCrat VLChuman V; done
for design in lobules sprouts units; do
  run angiovue_3mm ${design}_6001_3 A0 VLB VLBChuman seeds=5
  for v in A0 VLB VLBChuman; do code/py.sh code/run_average.py angiovue_3mm ${design}_6001_3 $v frames=5 2>&1 | grep -v Warning; done
done
for eye in 6002 6003 6004; do for design in lobules sprouts units; do run angiovue_3mm ${design}_${eye}_3 A0 VLBChuman; done; done
