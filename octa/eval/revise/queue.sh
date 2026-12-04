#!/bin/bash
# The queue of the third session (3 December 2026): one process at a time, one thread, resumable
# (a run that has a record is not repeated). Usage: queue.sh STAGE[,STAGE] [BUDGET_HOURS]
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval
export OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
cd /
exec 9>"$S/revise/queue.lock"
flock 9   # one queue at a time: a second call waits for the first
echo "== $(date +%H:%M:%S) start $1 (load $(cut -d' ' -f1 /proc/loadavg))" >> "$S/logs/run_all_third_session.log"
"$S/venv/bin/python" -I "$S/code/run_all.py" --only "$1" --budget-hours "${2:-3}" >> "$S/logs/run_all_third_session.log" 2>&1
echo "== $(date +%H:%M:%S) end $1 (exit $?)" >> "$S/logs/run_all_third_session.log"
