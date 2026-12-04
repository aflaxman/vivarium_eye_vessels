#!/bin/bash
# One job of the check: low priority, one thread, isolated interpreter.
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
cd "$(dirname "$0")"
exec nice -n 15 /opt/vev/bin/python -I -B "$@"
