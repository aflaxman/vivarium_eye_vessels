#!/bin/bash
# The harness's real command, `evaluate_simulated.py --check-only`, for every set under grader/sets. It loads PyTorch, so each
# call is started only at a moment when no process on the machine has PyTorch loaded (a training of the queue must never run
# beside another process with PyTorch); it waits for such a moment at most WAIT_S seconds per set and gives up otherwise.
# Nothing under eval/ is written: -B, and --check-only reads the set folder and the records of the tag (none for g1*).
#     harness_check_full.sh [WAIT_S]      -> out/harness_check_full.txt
O=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
G=$O/grader
WAIT_S=${1:-600}
export OMP_NUM_THREADS=1 OCTA_EVAL_THREADS=1 PYTHONDONTWRITEBYTECODE=1
torch_running() { for p in /proc/[0-9]*; do grep -q libtorch "$p/maps" 2>/dev/null && return 0; done; return 1; }
: > "$G/out/harness_check_full.txt"
FAILED=0; NOT_RUN=0
for SET in "$G"/sets/g1*; do
  NAME=$(basename "$SET"); T0=$(date +%s)
  while torch_running; do
    if [ $(( $(date +%s) - T0 )) -ge "$WAIT_S" ]; then break; fi
    sleep 1
  done
  if torch_running; then echo "$NAME: not run: a process with PyTorch was running for $WAIT_S s" | tee -a "$G/out/harness_check_full.txt"; NOT_RUN=$((NOT_RUN + 1)); continue; fi
  OUT=$(nice -n 15 "$O/eval/venv/bin/python" -I -B "$O/eval/code/evaluate_simulated.py" --set "$SET" --tag "$NAME" --check-only 2>&1); CODE=$?
  [ $CODE -ne 0 ] && FAILED=$((FAILED + 1))
  echo "$(date -u +%H:%M:%S) $NAME: exit $CODE: $(echo "$OUT" | grep -v Warning | tr '\n' ' ' | cut -c1-400)" | tee -a "$G/out/harness_check_full.txt"
done
echo "failed: $FAILED; not run: $NOT_RUN" | tee -a "$G/out/harness_check_full.txt"
exit $((FAILED + NOT_RUN))
