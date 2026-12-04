#!/bin/bash
# Audit, task 6: the command of the protocol on the tiny fake set, in a copy of the evaluation
# folder (OCTA_EVAL_ROOT) so that the colleague's runs/, weights/ and tables are not touched.
# The scripts that run are the colleague's own, at their own path.
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
SH=$S/eval/check/out/shadow_root
PY=$S/eval/venv/bin/python
SET=$S/eval/check/out/fakesets/fake_ok
export OCTA_EVAL_ROOT=$SH OMP_NUM_THREADS=1 OCTA_EVAL_THREADS=1
cd /
echo "== $(date +%H:%M:%S) check only"
$PY -I $S/eval/code/evaluate_simulated.py --set $SET --tag auditfake --nets unet --check-only 2>&1
echo "== $(date +%H:%M:%S) without real labels, the four tests"
$PY -I $S/eval/code/evaluate_simulated.py --set $SET --tag auditfake --nets unet 2>&1
echo "exit status $?"
echo "== $(date +%H:%M:%S) with few labels, Giarratano"
$PY -I $S/eval/code/evaluate_simulated.py --set $SET --tag auditfake --tests giarratano --nets unet --few-labels 2>&1
echo "exit status $?"
echo "== $(date +%H:%M:%S) report.py"; $PY -I $S/eval/code/report.py 2>&1; echo "exit status $?"
echo "== $(date +%H:%M:%S) fill_protocol.py"; $PY -I $S/eval/code/fill_protocol.py 2>&1; echo "exit status $?"
echo "== $(date +%H:%M:%S) check_protocol.py --data"; $PY -I $S/eval/code/check_protocol.py --data 2>&1 | grep -v "^ok " ; echo "exit status ${PIPESTATUS[0]}"
echo "== $(date +%H:%M:%S) FAKE SET DONE"
