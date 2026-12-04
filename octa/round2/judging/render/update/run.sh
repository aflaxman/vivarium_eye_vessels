#!/bin/bash
# One Python process of the renderer's update, alone and at low priority.
#     run.sh LOGNAME SCRIPT [ARGS...]      -> logs/LOGNAME.log (appended); logs/LOGNAME.done when it ends (with its exit code)
# Waits while another job of this update runs (logs/RUNNING) and while the load average is above 4 (at most
# WAIT_MINUTES, default 6: other agents' queues keep the load near 4 all afternoon), then runs the script
# with one thread per numerical library, no window, no byte code, nice 15. -I: these scripts open downloaded pictures.
HERE=$(cd "$(dirname "$0")" && pwd)
LOG="$HERE/logs/$1.log"; shift
export MPLBACKEND=Agg SDL_VIDEODRIVER=dummy PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
while [ -e "$HERE/logs/RUNNING" ] && kill -0 "$(cat "$HERE/logs/RUNNING" 2>/dev/null)" 2>/dev/null; do sleep 5; done
echo $$ > "$HERE/logs/RUNNING"
trap 'rm -f "$HERE/logs/RUNNING"' EXIT
waited=0
while [ "$(awk '{print ($1 > 4.0) ? 1 : 0}' /proc/loadavg)" = 1 ] && [ $waited -lt $(( ${WAIT_MINUTES:-6} * 60 )) ]; do sleep 15; waited=$((waited + 15)); done
echo "=== $(date -u +%H:%M:%S) start (waited ${waited} s for the load; load $(cut -d' ' -f1-3 /proc/loadavg)): $*" >> "$LOG"
nice -n 15 /opt/vev/bin/python -I -B "$@" >> "$LOG" 2>&1
code=$?
echo "=== $(date -u +%H:%M:%S) end, exit code $code" >> "$LOG"
echo "$code $(date -u +%H:%M:%S)" > "${LOG%.log}.done"
exit $code
