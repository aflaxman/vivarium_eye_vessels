#!/bin/bash
# The interpreter and paths of the stages that need the engine and the interchange kit (growing the eyes,
# the four capillary prototypes). The engine is the pinned copy that the prototypes of round 2 run on.
# One thread per numerical library: the machine is shared. No byte code is written anywhere.
HERE=$(cd "$(dirname "$0")" && pwd)
SCRATCH=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
export PYTHONPATH=$SCRATCH/wt/engine_pin/src:$SCRATCH/octa/design/kit:$HERE
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
exec /opt/vev/bin/python -B "$@"
