#!/bin/bash
# First queue of the verification, one process at a time, one thread: (after my filter search has ended) the null set made
# again and compared, the development records scored again, the described sequence from a clean start in the shadow copy.
E=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval
V="$E/verify"; PY="$E/venv/bin/python"
export OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
cd /
while pgrep -f own_filter_search.py > /dev/null; do sleep 5; done
echo "== $(date +%H:%M:%S) null set again"
if [ ! -f "$V/null_again/null_curves/meta.json" ]; then
  mkdir -p "$V/null_again"
  $PY -I "$V/measured.py" "$V/out/make_null_set_again.log" $PY -I "$E/code/make_null_set.py" --out "$V/null_again/null_curves"
fi
$PY -I "$V/measured.py" "$V/out/compare_null_set.log" $PY -I "$V/compare_null_set.py" "$V/null_again/null_curves"
echo "== $(date +%H:%M:%S) development records scored again"
$PY -I "$V/measured.py" "$V/out/rescore_dev_records.log" $PY -I "$V/rescore_dev_records.py"
echo "== $(date +%H:%M:%S) the described sequence from a clean start (shadow)"
rm -f "$V/shadow/eval/results_dev.json" "$V/shadow/eval/results_dev.md"
ls "$V/shadow/eval" | tr '\n' ' '; echo
"$V/sequence.sh" shadow clean_start
echo "== $(date +%H:%M:%S) end of queue 1"
