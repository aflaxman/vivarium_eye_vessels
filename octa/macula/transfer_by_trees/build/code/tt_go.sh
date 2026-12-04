#!/bin/bash
# After the addendum is fixed: the planted test with trainings, the harness's own check of the twelve sets, then the
# queue. Each step only if the one before it held. Every step that loads PyTorch waits, through this stage's own code,
# for the queue of the few-label stage to END and for a machine without another PyTorch process.
#   setsid nohup code/tt_go.sh >> logs/go.out 2>&1 < /dev/null &
T=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/build
EVALPY=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python
export OMP_NUM_THREADS=1 OCTA_EVAL_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p $T/logs
say() { echo "$(date -u +%H:%M:%S) $*" | tee -a $T/logs/go.log; }
[ -f $T/addendum.md ] || { say "no addendum: nothing is started"; exit 2; }
say "go: addendum SHA-256 $(sha256sum $T/addendum.md | cut -d' ' -f1)"
if ! grep -q '"planted": {' $T/tests_out/results.json 2>/dev/null; then
  nice -n 15 $EVALPY -I -B $T/code/tt_tests.py planted > $T/work/logs/tests_planted.out 2>&1
  say "planted tests: exit $? (work/logs/tests_planted.out)"
fi
tail -3 $T/work/logs/tests_planted.out | tee -a $T/logs/go.log
grep -q "checks that do not hold: 0 " $T/work/logs/tests_planted.out || { say "a planted test does not hold: the queue is NOT started"; exit 1; }
# the harness's real check loads PyTorch for a few seconds per set: not beside a queue that has priority
while pgrep -f "fd_queue.py" > /dev/null; do sleep 5; done
$T/code/tt_harness_check_full.sh > /dev/null 2>&1; code=$?
say "the harness's evaluate_simulated.py --check-only on the twelve sets: failed $code (logs/harness_check_full.log)"
[ $code = 0 ] || { say "a set fails the harness's check: the queue is NOT started"; exit 1; }
say "starting the queue"
cd $T && exec setsid nohup $EVALPY -I -B $T/code/tt_queue.py >> $T/logs/queue.out 2>&1 < /dev/null
