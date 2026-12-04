#!/bin/bash
# One Python process of the design "branches": the pinned engine, the design kit and the prototype on the path,
# one thread, low priority, no window, no bytecode.
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
HERE="$(cd "$(dirname "$0")" && pwd)"
export PYTHONPATH=$S/wt/engine_pin/src:$S/octa/design/kit:$HERE/proto
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export BRANCHES_EYES=$S/octa/macula/harness/work/eyes   # the grown eyes that the harness's builder caches (read here)
exec nice -n 15 /opt/vev/bin/python "$@"
