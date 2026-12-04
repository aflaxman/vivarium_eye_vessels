#!/bin/bash
export PYTHONPATH=/home/user/vivarium_eye_vessels/src:../../kit PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg SDL_VIDEODRIVER=dummy
rm -f run_after.done
while [ ! -f run_all.done ]; do sleep 5; done
/opt/vev/bin/python ../proto/build_sim.py build triton_3mm triton_6mm > build_sim2.log 2>&1
/opt/vev/bin/python -I ../proto/peak_by_width.py build > peak.log 2>&1
/opt/vev/bin/python -I ../proto/vessel_grain.py build > grain.log 2>&1
/opt/vev/bin/python ../proto/tests.py build widening plateau empty_slab > tests2.log 2>&1
/opt/vev/bin/python ../proto/motion_lines.py build real_measures.json triton_3mm > motion_lines2.log 2>&1
echo done > run_after.done
