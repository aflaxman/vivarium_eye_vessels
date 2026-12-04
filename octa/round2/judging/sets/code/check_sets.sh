#!/bin/bash
# The harness's own check of every set folder, without training:
#     EVAL_PY -I -B eval/code/evaluate_simulated.py --set SET --tag NAME --check-only
# run with the harness's interpreter and the harness's code as it stands (not a copy), as the pilot ran it
# (pilot/code/06_check_sets.sh). Two things keep it from writing anything under eval/:
#   -B                 no byte code is written beside the harness's sources;
#   OCTA_EVAL_ROOT     the harness's own switch for where its folders are (paths.py): its import makes five
#                      folders if they are missing; with the root set to work/harness_root they are made there,
#                      empty, and eval/ is not touched. --check-only reads the set folder and nothing else.
# The output of every check goes to work/check/<set>.txt, one line per set to work/check/summary.txt.
#     check_sets.sh            every folder r2_* under sets/
#     check_sets.sh NAME ...   the named sets
HERE=$(cd "$(dirname "$0")" && pwd)
SETS=$(cd "$HERE/.." && pwd)
OCTA=$(cd "$SETS/../../.." && pwd)
EVAL_PY=$OCTA/eval/venv/bin/python
EVAL_CODE=$OCTA/eval/code
export OMP_NUM_THREADS=1 OCTA_EVAL_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export OCTA_EVAL_ROOT=$SETS/work/harness_root
mkdir -p "$SETS/work/check" "$OCTA_EVAL_ROOT"
if [ $# -gt 0 ]; then NAMES="$*"; else NAMES=$(cd "$SETS" && ls -d r2_*); fi
: > "$SETS/work/check/summary.txt"
FAILED=0
for NAME in $NAMES; do
  OUT=$SETS/work/check/$NAME.txt
  "$EVAL_PY" -I -B "$EVAL_CODE/evaluate_simulated.py" --set "$SETS/$NAME" --tag "$NAME" --check-only > "$OUT" 2>&1
  CODE=$?
  [ $CODE -ne 0 ] && FAILED=$((FAILED + 1))
  echo "$NAME: exit $CODE: $(grep -v Warning "$OUT" | head -1)" | tee -a "$SETS/work/check/summary.txt"
done
echo "sets that failed the harness's check: $FAILED" | tee -a "$SETS/work/check/summary.txt"
exit $FAILED
