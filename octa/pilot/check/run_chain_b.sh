#!/bin/bash
# After the fix of the line labels, one process after the other: the colleague's code again on eye 6001 for
# the other combinations, then the numbers that the fix changes.
cd "$(dirname "$0")"
EVAL_PY=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
: > logs/chain_b.log
for N in units growth trees; do
  /opt/vev/bin/python -I -B 12_reproduce_6001.py export $N > logs/12_reproduce_export_$N.log 2>&1; echo "12 export $N exit $?" >> logs/chain_b.log
done
for N in units growth trees meshnotwigs; do
  ../code/py.sh 12_reproduce_6001.py physics $N > logs/12_reproduce_physics_$N.log 2>&1; echo "12 physics $N exit $?" >> logs/chain_b.log
done
