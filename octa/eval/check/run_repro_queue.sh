#!/bin/bash
# One training process at a time; thread counts as in the stored records.
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval
PY=$S/venv/bin/python
cd /
run() { th=$1; shift; echo "== $(date +%H:%M:%S) threads $th: $*"; OCTA_EVAL_THREADS=$th OMP_NUM_THREADS=$th MKL_NUM_THREADS=$th $PY -I $S/check/repro_their_code.py "$@" 2>&1; }
run 2 sup giarratano unet
run 1 sim giarratano unet
run 1 sup octa500_3m unet
run 1 sim octa500_3m unet
echo "== $(date +%H:%M:%S) QUEUE DONE"
