#!/bin/bash
# The closing steps, to be run when the queue has ended (it refuses to run beside the queue or beside a process with PyTorch):
#   1. every record against its set (check_records.py) and the sets and the harness against their state before the first run (check_untouched.py)
#   2. the harness's own closing step after development runs: fill_protocol.py, then check_protocol.py (which loads PyTorch)
#   3. the report once more, and the summary that the coordinator's script reads (deliver.py --check)
# Everything is written to logs/finish.log as well. One process at a time, one thread, nice 5.
O=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
T=$O/round2/judging/transfer
PY=$O/eval/venv/bin/python
export OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd "$T" || exit 2
if pgrep -f "code/run_queue.py" > /dev/null && [ "$1" != "--beside-the-queue" ]; then echo "the queue is running: not started (pass --beside-the-queue for the steps without PyTorch only)"; exit 2; fi
{
  echo "==== finish.sh started $(date -u '+%Y-%m-%d %H:%M:%S') UTC; load $(cut -d' ' -f1-3 /proc/loadavg); argument: ${1:-none} ===="
  echo "--- check_records.py"; nice -n 5 "$PY" -I code/check_records.py; echo "exit $?"
  echo "--- check_untouched.py"; nice -n 5 "$PY" -I code/check_untouched.py | tail -25; echo "exit ${PIPESTATUS[0]}"
  if [ "$1" != "--beside-the-queue" ]; then
    echo "--- the harness: fill_protocol.py"; nice -n 5 "$PY" -I "$O/eval/code/fill_protocol.py" 2>&1 | tail -5; echo "exit ${PIPESTATUS[0]}"
    echo "--- the harness: check_protocol.py"; nice -n 5 "$PY" -I "$O/eval/code/check_protocol.py" 2>&1 | tail -12; echo "exit ${PIPESTATUS[0]}"
  fi
  echo "--- report.py"; nice -n 5 "$PY" -I code/report.py; echo "exit $?"
  echo "--- deliver.py --check"; nice -n 5 "$PY" -I code/deliver.py --check > /dev/null; echo "exit $?"
  echo "--- the folder"; du -sh "$T" | cut -f1; du -sh "$T"/* | sed "s|$T/||"
  echo "==== finish.sh ended $(date -u '+%Y-%m-%d %H:%M:%S') UTC ===="
} 2>&1 | tee -a "$T/logs/finish.log"
