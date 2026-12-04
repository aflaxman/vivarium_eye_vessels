#!/bin/bash
# Waits until the queue has finished N more trainings (default 2), has ended, or MAX seconds have passed (default 570);
# then prints where the queue stands. Reads only.
T=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/judging/transfer
N=${1:-2}; MAX=${2:-570}
n0=$(grep -c ' done   \| FAILED ' $T/logs/queue.log); t0=$(date +%s)
while [ $(( $(grep -c ' done   \| FAILED ' $T/logs/queue.log) - n0 )) -lt $N ] && pgrep -f run_queue.py > /dev/null && [ $(( $(date +%s) - t0 )) -lt $MAX ]; do sleep 10; done
echo "$(date -u +%H:%M:%S) load $(cut -d' ' -f1-3 /proc/loadavg); records r2: $(ls $T/../../../eval/runs_dev | grep -c 'dev__sim__r2_') of 54; failed: $(grep -c ' FAILED ' $T/logs/queue.log); queue $(pgrep -f run_queue.py > /dev/null && echo running || echo NOT RUNNING)"
tail -${3:-3} $T/logs/queue.log | cut -c1-230
