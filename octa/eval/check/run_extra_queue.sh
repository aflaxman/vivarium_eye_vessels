#!/bin/bash
# After the fake-set run: seed spread and training length of the simulated-only rows (one process, one thread).
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval
PY=$S/venv/bin/python
cd /
run() { echo "== $(date +%H:%M:%S) $*"; OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 $PY -I $S/check/sim_seed_and_steps.py "$@" 2>&1 | grep -v "^[0-9:]* audit__"; }
run seed octa500_3m 1
run seed giarratano 1
run steps octa500_3m 6000
run steps giarratano 6000
run seed octa500_3m 2
run seed giarratano 2
echo "== $(date +%H:%M:%S) EXTRA QUEUE DONE"
