#!/bin/bash
# One Python process of the checker "verify_look": MY copy of the bounded engine first on the path
# (verify_look/src, a copy of bounded/build/src, plexus.py sha256 c416561a...), then the design kit
# (interchange, for the bed generator); one thread, low priority, no window, no bytecode.
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
export PYTHONPATH=$S/octa/macula/bounded/verify_look/src:$S/octa/design/kit
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
exec nice -n 15 /opt/vev/bin/python "$@"
