#!/bin/bash
# A shadow root for the verification's own trainings (the harness's switch OCTA_EVAL_ROOT), so that nothing is
# written under octa/eval/: links to the data folders and to the harness's code (all only read), a copy of the
# harness's test-part records (report_dev.py reads the all-label rows from them) and of the 29 development records
# of the bar. NO record of the pilot and NO weights: a training in the shadow starts from nothing.
# Usage: make_shadow.sh   -> pilot/verify/shadow
set -euo pipefail
OCTA=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
S="$OCTA/pilot/verify/shadow"
[ -e "$S" ] && { echo "$S exists"; exit 1; }
mkdir -p "$S/eval/runs_dev" "$S/eval/weights"
for d in data research restricted; do ln -s "$OCTA/$d" "$S/$d"; done
ln -s "$OCTA/eval/code" "$S/eval/code"
cp -a "$OCTA/eval/runs" "$S/eval/runs"
for f in "$OCTA"/eval/runs_dev/dev__*.json; do
  case "$(basename "$f")" in
    dev__sim__pilot_*) ;;                       # the colleague's records stay out
    *) cp -a "$f" "$S/eval/runs_dev/" ;;
  esac
done
echo "made $S"
ls "$S" "$S/eval"
echo "records of the bar copied: $(ls "$S/eval/runs_dev" | wc -l); pilot records in the shadow: $(ls "$S/eval/runs_dev" | grep -c pilot_ || true); weights: $(ls "$S/eval/weights" | wc -l)"
