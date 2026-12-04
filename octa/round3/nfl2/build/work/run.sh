#!/bin/bash
# One process of this stage at a time (one lock), nice 15, one thread, at most MEM_KB (default 2.5 GB) of address space, at most TIME_S seconds (default 900).
#   run.sh script.py [args]     PROTO=dir puts another copy of the prototype on the path (default: build/proto)
#   HASHSEED=n sets PYTHONHASHSEED (default 0). The judges' measuring code (build/jcode) is on the path after the prototype.
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
W=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
P=${PROTO:-$B/proto}
export PYTHONPATH=$W/wt/engine_pin/src:$W/octa/design/kit:$P:$B/jcode:$B/work
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONHASHSEED=${HASHSEED:-0}
# wait while the machine is very full (load 10 and more, or under 2 GB of memory available), up to 5 minutes
n=0
while awk '{exit !($1 >= 10.0)}' /proc/loadavg || [ "$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo)" -lt 2000 ]; do
  sleep 10; n=$((n+1)); [ $n -ge 30 ] && break
done
ulimit -v ${MEM_KB:-2500000}
# (05:26, the coordinator's note of 05:15) every run also has a time limit: TIME_S seconds (default 900) once it holds the lock
exec flock "$B/work/.lock" timeout ${TIME_S:-900} nice -n 15 /opt/vev/bin/python "$@"
