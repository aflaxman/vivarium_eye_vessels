#!/bin/bash
# run_alone.sh COMMAND [ARGS...]
# Runs ONE command of this test (one that loads PyTorch: wrong.py, rescore.py) while the queue is held, and lets the queue go on.
#   1. the file PAUSE must lie in the transfer folder already (the queue then holds before its next slot);
#   2. waits until the queue's running job and its post steps have ended, and until no process has PyTorch loaded;
#   3. runs the command with one thread at nice 5 (and with the weight of this shell's own scheduling group raised as the
#      queue's is: see run_queue.py, AUTOGROUP_NICE; only this shell's own session is touched);
#   4. removes PAUSE, whatever the command returned.
# So never two processes of this test with PyTorch at once, and the queue stands still no longer than the command runs.
O=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
T=$O/round2/judging/transfer
export OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
[ -e "$T/PAUSE" ] || { echo "no file PAUSE in $T: create it first, so that the queue holds"; exit 2; }
torch_running() {
  for p in /proc/[0-9]*; do
    if grep -q libtorch "$p/maps" 2>/dev/null; then return 0; fi
  done
  return 1
}
t0=$(date +%s)
while pgrep -f "evaluate_simulated.py|code/rescore.py|code/report.py" > /dev/null || torch_running; do sleep 2; done
echo "$(date -u +%H:%M:%S) the machine holds no process with PyTorch after $(( $(date +%s) - t0 )) s of waiting; load $(cut -d' ' -f1 /proc/loadavg); running: $*"
echo -5 > /proc/self/autogroup 2>/dev/null
t1=$(date +%s)
cd "$T" && nice -n 5 "$@"
rc=$?
rm -f "$T/PAUSE"
echo "$(date -u +%H:%M:%S) ended with exit $rc after $(( $(date +%s) - t1 )) s; PAUSE removed"
exit $rc
