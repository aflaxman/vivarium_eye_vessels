#!/bin/bash
# One job of this experiment: low priority, one thread, isolated interpreter (the scripts open downloaded pictures).
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
exec nice -n 15 /opt/vev/bin/python -I -B "$@"
