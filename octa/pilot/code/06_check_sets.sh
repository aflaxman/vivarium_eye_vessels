#!/bin/bash
# Stage 6: the harness's own check of every set folder, without training:
#     EVAL_PY -I -B eval/code/evaluate_simulated.py --set SET --tag NAME --check-only
# run with the harness's environment and the harness's code as it stands (not a copy). Two things keep
# it from writing anything under eval/:
#   -B                 the interpreter writes no byte code beside the harness's sources;
#   OCTA_EVAL_ROOT     the harness's own switch for where its folders are (paths.py): its import makes
#                      five folders (runs, cache, weights, simsets, sheets) if they are missing; with the
#                      root set to work/harness_root they are made there, empty, and eval/ is not touched.
#                      --check-only reads the set folder and nothing else, so it needs no data there.
# (Shown once with strace: work/logs/check_strace.txt; see sets.md.)
# The output of every check goes to work/check/<set>.txt, one summary line per set to work/check/summary.txt.
#     06_check_sets.sh            every folder under sets/
#     06_check_sets.sh NAME ...   the named sets
HERE=$(cd "$(dirname "$0")" && pwd)
PILOT=$(cd "$HERE/.." && pwd)
OCTA=$(cd "$PILOT/.." && pwd)
EVAL_PY=$OCTA/eval/venv/bin/python
EVAL_CODE=$OCTA/eval/code
export OMP_NUM_THREADS=1
export OCTA_EVAL_ROOT=$PILOT/work/harness_root
mkdir -p "$PILOT/work/check" "$OCTA_EVAL_ROOT"
if [ $# -gt 0 ]; then NAMES="$*"; else NAMES=$(ls "$PILOT/sets"); fi
: > "$PILOT/work/check/summary.txt"
for NAME in $NAMES; do
  OUT=$PILOT/work/check/$NAME.txt
  "$EVAL_PY" -I -B "$EVAL_CODE/evaluate_simulated.py" --set "$PILOT/sets/$NAME" --tag "pilot_$NAME" --check-only > "$OUT" 2>&1
  CODE=$?
  echo "$NAME: exit $CODE: $(head -1 "$OUT")" | tee -a "$PILOT/work/check/summary.txt"
done
