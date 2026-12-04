#!/bin/bash
# run a script of this prototype with the pinned engine and the interchange kit, one thread, low priority
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl/build
export PYTHONPATH=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/engine_pin/src:/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/kit:$B/proto${EXTRA_PATH:+:$EXTRA_PATH}
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
# no process of this stage above 3 GB of address space (note of the coordinator, 22:46)
ulimit -v ${MEM_KB:-3000000}
exec nice -n 15 /opt/vev/bin/python "$@"
