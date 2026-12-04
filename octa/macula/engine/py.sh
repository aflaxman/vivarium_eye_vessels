#!/bin/bash
# One Python process of the engine study: the COPY of the package source first on the path (engine/src), then
# the design kit; one thread, low priority, no window, no bytecode.
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
export PYTHONPATH=$S/octa/macula/engine/src:$S/octa/design/kit
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
exec nice -n 15 /opt/vev/bin/python "$@"
