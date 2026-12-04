#!/bin/bash
# one process at a time; usage: run.sh script.py args...
D=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design
cd $D/judging/answer_work
export PYTHONPATH=/home/user/vivarium_eye_vessels/src:$D/kit
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
exec /opt/vev/bin/python "$@"
