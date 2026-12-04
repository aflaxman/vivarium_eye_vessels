#!/bin/bash
cd "$(dirname "$0")/.."
export MPLBACKEND=Agg OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 SDL_VIDEODRIVER=dummy
until [ -f work/after3.done ]; do sleep 5; done
rm -f work/after4.done
/opt/vev/bin/python -I -B test_render.py > work/test_render.log 2>&1; echo "exit $?" > work/after4.done
