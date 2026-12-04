#!/bin/bash
export PYTHONPATH=/home/user/vivarium_eye_vessels/src:../../kit PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg SDL_VIDEODRIVER=dummy
rm -f run_all.done
/opt/vev/bin/python ../proto/build_sim.py build > build_sim.log 2>&1
/opt/vev/bin/python -I ../proto/peak_by_width.py build > peak.log 2>&1
/opt/vev/bin/python -I ../proto/vessel_grain.py build > grain.log 2>&1
/opt/vev/bin/python ../proto/tests.py build > tests.log 2>&1
/opt/vev/bin/python ../proto/lumen_experiment.py build > lumen.log 2>&1
/opt/vev/bin/python ../proto/label_stats.py build > label_stats.log 2>&1
echo done > run_all.done
