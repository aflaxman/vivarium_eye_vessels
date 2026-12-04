#!/bin/bash
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval
cd /
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OCTA_EVAL_THREADS=1
echo "== $(date +%H:%M:%S) independent implementation, supervised"; $S/venv/bin/python -I $S/check/independent_run.py sup 2>&1 | tail -2
echo "== $(date +%H:%M:%S) independent implementation, simulated only"; $S/venv/bin/python -I $S/check/independent_run.py sim 2>&1 | tail -2
echo "== $(date +%H:%M:%S) INDEPENDENT DONE"
