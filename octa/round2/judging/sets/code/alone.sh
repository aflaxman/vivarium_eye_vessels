#!/bin/bash
# Run one command of this task ALONE: the queue is asked to start nothing new (work/PAUSE), its running
# job is waited for, the load average is waited for (4 or less), the command runs, the queue goes on.
#     alone.sh COMMAND ARGS...
# One thread per numerical library; no byte code is written.
HERE=$(cd "$(dirname "$0")" && pwd)
WORK=$(cd "$HERE/../work" && pwd)
export MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
OWN_PAUSE=0
if [ ! -e "$WORK/PAUSE" ]; then touch "$WORK/PAUSE"; OWN_PAUSE=1; fi
trap '[ "$OWN_PAUSE" = 1 ] && rm -f "$WORK/PAUSE"' EXIT
while pgrep -f 'build_network.py|render_sets.py' > /dev/null; do sleep 2; done
while [ "$(awk '{print ($1 > 4.0) ? 1 : 0}' /proc/loadavg)" = 1 ]; do sleep 15; done
"$@"
