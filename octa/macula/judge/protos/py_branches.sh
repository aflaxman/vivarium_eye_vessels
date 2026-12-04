#!/bin/bash
# One Python process on the judge's copy of the prototype "branches": pinned engine, design kit, the prototype; one thread, nice 15.
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
export PYTHONPATH=$S/wt/engine_pin/src:$S/octa/design/kit:$S/octa/macula/judge/protos/branches
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export BRANCHES_EYES=$S/octa/macula/judge/harness/work/eyes
exec nice -n 15 /opt/vev/bin/python "$@"
