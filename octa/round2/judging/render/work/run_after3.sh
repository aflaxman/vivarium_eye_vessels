#!/bin/bash
# third queue: waits for the second; the stroke on a lower grid, the tests again, the label sheets again. One process at a time.
cd "$(dirname "$0")/.."
export MPLBACKEND=Agg OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 SDL_VIDEODRIVER=dummy
PY=/opt/vev/bin/python
until [ -f work/after2.done ]; do sleep 5; done
step() { name=$1; shift; echo "== $name $(date +%H:%M:%S)" >> work/after3.status; "$@" > work/$name.log 2>&1; echo "   exit $? $(date +%H:%M:%S)" >> work/after3.status; }
rm -f work/after3.status work/after3.done
step stroke $PY -I -B work/stroke.py
step apply_stroke $PY -I -B work/apply_stroke.py
step test_render $PY -I -B test_render.py
step label_sheets $PY -I -B make_sheets.py labels
echo finished > work/after3.done
