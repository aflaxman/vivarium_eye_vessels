#!/bin/bash
# The eighteen trainings of experiment 3D-2, AT_ONCE side by side, each on one thread and in a session of its own that gives way to other work.
cd "$(dirname "$0")"
one() {
  echo "$(date -u +%H:%M:%S) begins $*"
  setsid -w bash -c 'echo 15 > /proc/self/autogroup 2>/dev/null; THREADS=1 exec nice -n 10 "$PYTHON" -B code/net.py train "$@"' _ "$@" > "runs/train_$1_$2${3:+_$3}.log" 2>&1
  echo "$(date -u +%H:%M:%S) ends $* with $?"
}
export -f one
for s in 201 202 203 204 205 206; do echo "random $s"; echo "held $s"; done > runs/list.txt
for s in 201 202 203; do echo "random $s 8000"; echo "held $s 8000"; done >> runs/list.txt
xargs -P "${AT_ONCE:-4}" -L 1 bash -c 'one "$@"' _ < runs/list.txt
