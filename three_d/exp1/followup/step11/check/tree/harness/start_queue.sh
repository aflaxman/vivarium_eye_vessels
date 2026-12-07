#!/bin/bash
# Start the queue of stage S of experiment 3D-1 in the background (protocol, section 6).
# It refuses unless gate/gate.json says that the gate passed on the whole cache, and the
# protocol, the addenda in force, the volume maker and the cache are those the gate saw.
# The queue itself only waits for its jobs; it gives every training nice 5 and every
# other job nice 15, two threads each, one job at a time. Arguments go to run_queue.py;
# it has no option that cuts (a cut follows from harness/budget.txt as it stood at the
# first start, and from nothing else). To stop after the running job: touch runs/STOP.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
PY="$HERE/../../../octa/eval/venv/bin/python"
# Ask the gate before anything is made or started, so that a refusal is seen here.
WHY="$("$PY" -B -c 'import run_queue; print(run_queue.gate_allows() or "")')"
if [ -n "$WHY" ]; then
  echo "The queue does not start: $WHY"
  exit 2
fi
mkdir -p runs
"$PY" -B run_queue.py --list "$@" > runs/plan_at_start.txt
"$PY" -B run_queue.py --dry-run "$@" > runs/dry_run_at_start.txt
OMP_NUM_THREADS=2 nohup "$PY" -B run_queue.py "$@" >> runs/queue.out 2>&1 &
echo "queue started as process $! at $(date -u +%Y-%m-%dT%H:%M:%SZ); progress: $PY -B progress.py"
