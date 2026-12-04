#!/bin/bash
# One Python process of the twigs work: pinned engine, kit and this folder's code on the path, one thread.
T=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
export PYTHONPATH=$T/wt/engine_pin/src:$T/octa/design/kit:$T/octa/twigs/code
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
exec /opt/vev/bin/python "$@"
