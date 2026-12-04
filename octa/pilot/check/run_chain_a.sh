#!/bin/bash
# One process after the other (the machine is shared): policies, overlays, deep identity, visibility.
cd "$(dirname "$0")"
EVAL_PY=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
$EVAL_PY -I -B 04_policies.py > logs/04_policies.log 2>&1; echo "04 exit $?" >> logs/chain_a.log
/opt/vev/bin/python -I -B 06_overlays.py > logs/06_overlays.log 2>&1; echo "06 exit $?" >> logs/chain_a.log
/opt/vev/bin/python -I -B 07_deep_identity.py > logs/07_deep_identity.log 2>&1; echo "07 exit $?" >> logs/chain_a.log
$EVAL_PY -I -B 08_visibility.py > logs/08_visibility.log 2>&1; echo "08 exit $?" >> logs/chain_a.log
