#!/bin/bash
# gated.sh COMMAND...: one command of mine between two jobs of a running queue (never beside one)
V=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/verify_counts
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
touch $V/work/PAUSE; sleep 2
while [ -e $V/work/RUNNING ]; do sleep 1; done
"$@"; rc=$?
rm -f $V/work/PAUSE
exit $rc
