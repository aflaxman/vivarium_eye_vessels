#!/bin/bash
# the runs of the part, one process after the other; finished variants are skipped
# usage: batch.sh STAGE ...
cd "$(dirname "$0")/.."
while pgrep -f "code/run_models.py" > /dev/null; do sleep 5; done
run() { code/py.sh code/run_models.py "$@" 2>&1 | grep --line-buffered -v Warning; }
for stage in "$@"; do
  case $stage in
    1) for design in lobules sprouts units; do run angiovue_3mm ${design}_6001_3 A0 L LB LBChuman B Chuman W WL WLB WLBChuman; done ;;
    2) for design in lobules sprouts units; do run triton_3mm ${design}_6001_3 A0 L WL WLB WL32 WLB32 WLBChuman32; done ;;
    3) for eye in 6002 6003 6004; do for device in angiovue_3mm triton_3mm; do for design in lobules sprouts units; do run $device ${design}_${eye}_3 A0 $BEST; done; done; done ;;
    4) for design in lobules sprouts units; do run angiovue_3mm ${design}_6001_3 $PROBES; done ;;
  esac
done
