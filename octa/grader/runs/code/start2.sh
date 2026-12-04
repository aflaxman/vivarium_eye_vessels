#!/bin/bash
# Changes the running queue for the code as it now stands, WITHOUT cutting a training:
# the file STOP makes the running queue end after its training; as soon as that training's record is there and no
# training child is left, the old queue is told to stop (it is then in its closing steps: at most a reading is cut, and
# readings are made again), and the queue is started again. Started with setsid, so that the new queue leads a session.
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/grader/runs
OLD=$(cat logs/queue.lock)
REC=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/runs_dev/dev__sim__g1old_units_dvc__rose1_dvc__unet__s0.json
touch STOP
while [ ! -e "$REC" ] || pgrep -P "$OLD" -f evaluate_simulated.py > /dev/null; do sleep 1; done
sleep 2
kill -TERM "$OLD" 2>/dev/null
while [ -e logs/queue.lock ] && [ -d /proc/$OLD ]; do sleep 0.5; done
rm -f STOP logs/queue.lock
echo "$(date -u '+%Y-%m-%d %H:%M:%S') start2.sh: the queue is started again with the code as it now stands" >> logs/queue.out
exec /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python -I /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/grader/runs/code/run_queue.py >> /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/grader/runs/logs/queue.out 2>&1
