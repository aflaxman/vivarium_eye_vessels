#!/bin/bash
# run a script of this stage with the pinned engine, the interchange kit and this stage's proto/ on the path:
# one thread, nice 15, at most 2.5 GB of address space (MEM_KB overrides), no bytecode written
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
P=${PROTO:-$B/proto}
export PYTHONPATH=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/engine_pin/src:/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/kit:$P${EXTRA_PATH:+:$EXTRA_PATH}
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -v ${MEM_KB:-2500000}
exec nice -n 15 /opt/vev/bin/python "$@"
