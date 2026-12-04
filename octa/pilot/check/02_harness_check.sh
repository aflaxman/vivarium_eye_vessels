#!/bin/bash
# Check 4: the harness's own check of every set (evaluate_simulated.py --check-only), run with the
# harness's interpreter and code as they stand. -I -B: the environment is ignored and no bytecode is
# written, so nothing lands under eval/code. OCTA_EVAL_ROOT is the harness's own switch for where its
# folders are made on import (paths.py makes runs/, cache/, ... under <root>/eval): pointed into the
# check's folder. A marker file shows afterwards that nothing under eval/ is newer than the start.
set -u
OCTA=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
CHECK=$OCTA/pilot/check
PY=$OCTA/eval/venv/bin/python
OUT=$CHECK/out/harness_check
mkdir -p "$OUT" "$CHECK/out/harness_root"
touch "$OUT/_start_marker"
sleep 1
: > "$OUT/summary.txt"
for set in "$OCTA"/pilot/sets/*/; do
  name=$(basename "$set")
  OCTA_EVAL_ROOT=$CHECK/out/harness_root OMP_NUM_THREADS=1 "$PY" -I -B "$OCTA/eval/code/evaluate_simulated.py" \
      --set "$set" --tag "check_$name" --check-only > "$OUT/$name.txt" 2>&1
  code=$?
  echo "$name exit $code: $(tr '\n' ' ' < "$OUT/$name.txt" | cut -c1-600)" >> "$OUT/summary.txt"
done
echo "files under eval/ newer than the start of this check (expected: none from this check):" >> "$OUT/summary.txt"
find "$OCTA/eval" -newer "$OUT/_start_marker" -not -path "*/venv/*" 2>/dev/null | head -20 >> "$OUT/summary.txt"
echo "what the harness made under the check's own root:" >> "$OUT/summary.txt"
find "$CHECK/out/harness_root" | head -20 >> "$OUT/summary.txt"
cat "$OUT/summary.txt"
