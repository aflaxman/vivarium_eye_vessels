#!/bin/bash
# check_copy: run a script with MY COPY of the probe (check_copy/proto, byte for byte the stage's judge/proto), the pinned engine and the interchange kit; one thread, nice 15
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
export PYTHONPATH=$S/wt/engine_pin/src:$S/octa/design/kit:${PROTO:-$S/octa/round3/both/check_copy/proto}
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
exec nice -n 15 /opt/vev/bin/python "$@"
