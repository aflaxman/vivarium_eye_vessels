#!/bin/bash
# Fourth queue of the verification (after the third; one process, one thread): the CORRECTED code through the command at
# 2,000 steps. In the shadow copy the development mode trains seed 2 of the earlier simulator's set under the tag kverify
# (its other records there were made by the code as found and hold no fingerprint); the colleague's record of that
# seed, dev__sim__kreitner__giarratano__unet__s2, was trained by the code as found. Then the sequence once more.
E=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval
V="$E/verify"; S="$V/shadow/eval"; PY="$E/venv/bin/python"; M="$PY -I $V/measured.py"
export OCTA_EVAL_ROOT="$V/shadow" OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p "$V/out/queue4"; L="$V/out/queue4"
cd /
while pgrep -f "verify/queue3.sh" > /dev/null; do sleep 5; done
echo "== $(date +%H:%M:%S) I: corrected code, development mode, seed 2 (load $(cut -d' ' -f1 /proc/loadavg))"
$M "$L/I_dev_seed2.log" $PY -I "$E/code/evaluate_simulated.py" --set "$S/simsets/kreitner2024" --tag kverify --nets unet --dev --seeds 2 --tests giarratano
echo "== $(date +%H:%M:%S) J: sequence with the corrected code"
"$V/sequence.sh" shadow corrected_code_after_new_run
echo "== $(date +%H:%M:%S) end of queue 4"
