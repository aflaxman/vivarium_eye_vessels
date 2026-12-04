#!/bin/bash
# after the calibration: numbers into the module, stroke, tests, experiments, regions, sheets. One process at a time.
cd "$(dirname "$0")/.."
export MPLBACKEND=Agg OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 SDL_VIDEODRIVER=dummy
PY=/opt/vev/bin/python
step() { name=$1; shift; echo "== $name $(date +%H:%M:%S)" >> work/after.status; "$@" > work/$name.log 2>&1; echo "   exit $? $(date +%H:%M:%S)" >> work/after.status; }
rm -f work/after.status work/after.done
step apply_calibration $PY -I -B work/apply_calibration.py
step stroke $PY -I -B work/stroke.py
step apply_stroke $PY -I -B work/apply_stroke.py
step test_render $PY -I -B test_render.py
step reproduce_experiments $PY -I -B reproduce_experiments.py
step angiovue_regions $PY -I -B angiovue_regions.py
step make_sheets $PY -I -B make_sheets.py
echo finished > work/after.done
