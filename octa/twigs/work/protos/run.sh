#!/bin/bash
# Run a script of a copied prototype: run.sh DESIGN SCRIPT [ARGS]. The copy under work/protos/DESIGN/proto is
# byte for byte the proto folder of octa/round2/DESIGN; its eye cache fills itself under work/protos/DESIGN/cache.
T=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
D=$1; shift
export PYTHONPATH=$T/wt/engine_pin/src:$T/octa/design/kit:$T/octa/twigs/work/protos/$D/proto
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd $T/octa/twigs/work/protos/$D/proto && exec /opt/vev/bin/python "$@"
