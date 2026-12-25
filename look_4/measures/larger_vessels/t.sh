#!/bin/bash
# t.sh ARGS: pytest in WT as the build runs it, one thread
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole; PYTHONPATH=src OMP_NUM_THREADS=1 TMPDIR=/dev/shm/larger_f/tmp MPLBACKEND=Agg SDL_VIDEODRIVER=dummy exec /opt/vev/bin/python -B -m pytest -q -p no:cacheprovider "$@"
