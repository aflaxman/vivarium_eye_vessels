#!/bin/bash
# fifth set (second agent, 14:01): what the network alone carries (the probe under every instrument model); the hand
# tracings through the chain; the twig rule of the colleague as a design-level probe; the dose of drawn vessels.
cd "$(dirname "$0")/.."
while pgrep -f "code/batch4.sh" > /dev/null || pgrep -f "code/run_models.py" > /dev/null; do sleep 3; done
py() { code/py.sh "$@" 2>&1 | grep --line-buffered -v Warning; }
for device in angiovue_3mm triton_3mm; do py code/run_models.py $device lobules_6001_3 D20_A0 D20_L D20_VL D15_VL D12_VL F_VL FD20_VL; done
py code/run_tracing.py A0 L VL seeds=2
for device in angiovue_3mm triton_3mm; do py code/run_models.py $device lobulesT1_6001_3 VL VLB pairs=0; done
for device in angiovue_3mm triton_3mm; do py code/run_models.py $device sprouts_6001_3 D20_A0 D20_VL D15_VL; done
for device in angiovue_3mm triton_3mm; do py code/run_models.py $device units_6001_3 D20_VLB D20_A0 D20_VL pairs=0; done
