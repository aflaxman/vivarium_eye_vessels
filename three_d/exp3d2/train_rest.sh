#!/bin/bash
# The three trainings that were left at the end of the queue: random 202 and random 201 at once, random 203 when the process $1 has ended. The same command as in train_all.sh.
cd "$(dirname "$0")"
one() {
  echo "$(date -u +%H:%M:%S) begins $*"
  setsid -w bash -c 'echo 15 > /proc/self/autogroup 2>/dev/null; THREADS=1 exec nice -n 10 "$PYTHON" -B code/net.py train "$@"' _ "$@" > "runs/train_$1_$2${3:+_$3}.log" 2>&1
  echo "$(date -u +%H:%M:%S) ends $* with $?"
}
one random 202 &
one random 201 &
while kill -0 "$1" 2>/dev/null; do sleep 10; done
one random 203 &
wait
