#!/bin/bash
# One process at a time. Usage: run.sh script.py [args]
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
export PYTHONPATH=/home/user/vivarium_eye_vessels/src:$S/design/kit:$S/design/judging/anatomy_code
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
exec /opt/vev/bin/python "$@"
