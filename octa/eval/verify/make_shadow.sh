#!/bin/bash
# A shadow copy of the evaluation folder for the verification (OCTA_EVAL_ROOT): links to the data, the code, the simulated
# sets and the checker's folder (all only read), copies of the records, the weights and the small files. No results*.md,
# results*.json or protocol.md: the described sequence has to make them from a clean start.
# Usage: make_shadow.sh NAME   -> verify/NAME
set -euo pipefail
OCTA=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
S="$OCTA/eval/verify/$1"
[ -e "$S" ] && { echo "$S exists"; exit 1; }
mkdir -p "$S/eval/simsets"
for d in data research restricted; do ln -s "$OCTA/$d" "$S/$d"; done
ln -s "$OCTA/eval/code" "$S/eval/code"
ln -s "$OCTA/eval/check" "$S/eval/check"
for d in kreitner2024 kreitner2024_strokes null_curves; do ln -s "$OCTA/eval/simsets/$d" "$S/eval/simsets/$d"; done
for d in runs runs_dev weights runs_superseded logs; do cp -a "$OCTA/eval/$d" "$S/eval/$d"; done
for f in splits.json pilot_finetune.json giarratano_shared_lines.json determinism_check.json; do cp -a "$OCTA/eval/$f" "$S/eval/$f"; done
echo "made $S"; ls -la "$S" "$S/eval"
