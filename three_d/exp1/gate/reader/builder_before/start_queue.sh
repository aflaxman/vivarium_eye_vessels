#!/bin/bash
# Start the queue of stage S of experiment 3D-1 in the background (protocol, section 6).
# It refuses unless gate/gate.json says that the gate passed on the whole cache.
# The queue itself only waits for its jobs; it gives every training nice 5 and every
# other job nice 15, two threads each, one job at a time. Arguments go to run_queue.py
# (--cut N). To stop after the running job: touch runs/STOP.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
PY="$HERE/../../../octa/eval/venv/bin/python"
mkdir -p runs
"$PY" -B run_queue.py --list "$@" > runs/plan_at_start.txt
OMP_NUM_THREADS=2 nohup "$PY" -B run_queue.py "$@" >> runs/queue.out 2>&1 &
echo "queue started as process $! at $(date -u +%Y-%m-%dT%H:%M:%SZ); progress: $PY -B progress.py"
