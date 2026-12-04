#!/bin/bash
# The queue of the third session (3 December 2026): one process at a time, one thread, resumable
# (a run that has a record is not repeated). Usage: queue.sh STAGE[,STAGE] [BUDGET_HOURS]
# Memory and load of the process are written to logs/queue_memory_third_session.log every 30 s;
# the process is stopped if it passes 2 GB.
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval
export OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
cd /
exec 9>"$S/revise/queue.lock"
flock 9   # one queue at a time: a second call waits for the first
echo "== $(date +%H:%M:%S) start $1 (load $(cut -d' ' -f1 /proc/loadavg))" >> "$S/logs/run_all_third_session.log"
"$S/venv/bin/python" -I "$S/code/run_all.py" --only "$1" --budget-hours "${2:-3}" >> "$S/logs/run_all_third_session.log" 2>&1 &
PID=$!
while kill -0 $PID 2>/dev/null; do
  RSS=$(ps -o rss= -p $PID 2>/dev/null | tr -d ' ')
  echo "$(date +%H:%M:%S) $1 rss_kB ${RSS:-0} load $(cut -d' ' -f1 /proc/loadavg)" >> "$S/logs/queue_memory_third_session.log"
  if [ "${RSS:-0}" -gt 2000000 ]; then echo "$(date +%H:%M:%S) STOPPED above 2 GB" >> "$S/logs/run_all_third_session.log"; kill $PID; fi
  sleep 30
done
wait $PID
echo "== $(date +%H:%M:%S) end $1 (exit $?)" >> "$S/logs/run_all_third_session.log"
