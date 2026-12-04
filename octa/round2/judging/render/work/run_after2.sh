#!/bin/bash
# second queue: waits for the first, then the tests and the experiments again. One process at a time.
cd "$(dirname "$0")/.."
export MPLBACKEND=Agg OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 SDL_VIDEODRIVER=dummy
PY=/opt/vev/bin/python
until [ -f work/after.done ]; do sleep 5; done
step() { name=$1; shift; echo "== $name $(date +%H:%M:%S)" >> work/after2.status; "$@" > work/$name.log 2>&1; echo "   exit $? $(date +%H:%M:%S)" >> work/after2.status; }
rm -f work/after2.status work/after2.done
step test_render $PY -I -B test_render.py
step reproduce_experiments $PY -I -B reproduce_experiments.py
echo finished > work/after2.done
