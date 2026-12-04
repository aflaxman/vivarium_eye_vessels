#!/bin/bash
# seventh set (second agent, 14:22): the queue of batch6 from where it stood, with a probe of the deep composition first
cd "$(dirname "$0")/.."
while pgrep -f "code/run_models.py" > /dev/null || pgrep -f "code/run_average.py" > /dev/null; do sleep 3; done
py() { code/py.sh "$@" 2>&1 | grep --line-buffered -v Warning; }
for v in A0 VLB D20_VLB; do py code/run_average.py angiovue_3mm lobules_6001_3 $v frames=5; done
for device in angiovue_3mm triton_3mm; do py code/run_models.py $device lobules_6001_3 VLR pairs=0; done
py code/run_models.py triton_3mm lobules_6001_3 A0 VLB D20_VLB seeds=5
for v in A0 VLB D20_VLB; do py code/run_average.py triton_3mm lobules_6001_3 $v frames=5; done
py code/pairs_shift.py triton_3mm lobules_6001_3 A0 D20_VL
py code/sampling_e.py triton_3mm A0 VLB D20_VLB
for eye in 6002 6003 6004; do for device in angiovue_3mm triton_3mm; do for design in lobules sprouts; do py code/run_models.py $device ${design}_${eye}_3 A0 VLB D20_VLB pairs=0; done; done; done
for eye in 6002 6003 6004; do for device in angiovue_3mm triton_3mm; do py code/run_models.py $device units_${eye}_3 A0 VLB D20_VLB pairs=0; done; done
py code/pairs_shift.py angiovue_3mm lobules_6001_3 D20_VL
