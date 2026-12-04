#!/bin/bash
# A shadow root for the verification's own trainings (the harness's own switch OCTA_EVAL_ROOT), so that nothing
# is written under octa/eval/: links to the data folders and to the harness's code (only read), a copy of the
# harness's test-part records (report_dev.py reads the all-label rows from them) and of the development records
# of the bar (filters, null set, earlier simulator). NO record of the pilot or of round 2 and NO weights: a
# training in the shadow starts from nothing.
# Usage: make_shadow.sh   -> round2/judging/transfer/verify/shadow
set -euo pipefail
OCTA=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
S="$OCTA/round2/judging/transfer/verify/shadow"
[ -e "$S" ] && { echo "$S exists"; exit 1; }
mkdir -p "$S/eval/runs_dev" "$S/eval/weights"
for d in data research restricted; do ln -s "$OCTA/$d" "$S/$d"; done
ln -s "$OCTA/eval/code" "$S/eval/code"
cp -a "$OCTA/eval/runs" "$S/eval/runs"
for f in "$OCTA"/eval/runs_dev/dev__*.json; do
  case "$(basename "$f")" in
    dev__sim__pilot_*|dev__sim__r2_*) ;;        # the colleagues' records stay out
    *) cp -a "$f" "$S/eval/runs_dev/" ;;
  esac
done
echo "made $S"
ls "$S" "$S/eval"
echo "records of the bar copied: $(ls "$S/eval/runs_dev" | wc -l); pilot or r2 records in the shadow: $(ls "$S/eval/runs_dev" | grep -c -e pilot_ -e r2_ || true); weights: $(ls "$S/eval/weights" | wc -l)"
