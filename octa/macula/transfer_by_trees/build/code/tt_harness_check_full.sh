#!/bin/bash
# The harness's real command, `evaluate_simulated.py --check-only`, for each of the twelve sets (it loads PyTorch, so
# each call goes through tt_run_one.py: the lock of this stage and the wait for a machine without another PyTorch
# process). After the model of octa/grader/code/harness_check_full.sh. -> logs/harness_check_full.log
T=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/build
EVALPY=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python
export OMP_NUM_THREADS=1 OCTA_EVAL_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p $T/logs
: > $T/logs/harness_check_full.log
FAILED=0
for root in U S Bs; do
  for name in g1lumen_units_inner g1_units_svc g1s_units_svc g1_units_dvc; do
    nice -n 15 $EVALPY -I -B $T/code/tt_run_one.py check --set $T/sets/$root/$name --tag tbt_${root}_$name --wait 900 >> $T/logs/harness_check_full.log 2>&1 || FAILED=$((FAILED + 1))
  done
done
echo "$(date -u +%H:%M:%S) failed: $FAILED" | tee -a $T/logs/harness_check_full.log
exit $FAILED
