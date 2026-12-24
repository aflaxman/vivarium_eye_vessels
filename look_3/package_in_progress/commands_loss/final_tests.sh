#!/bin/bash
# final_tests.sh OUT [FILE ...]: the test files of octa/ one after the other, the seams, the documents and the packaging among them, each under the lock of
# run.sh and t.sh; then black, isort and git diff --check on what was changed.
OUT=$1; shift
W=$(dirname "$(realpath "$0")"); T=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/loss
cd $T
FILES=${@:-"tests/test_documents.py tests/test_packaging.py $(ls tests/test_octa_*.py | grep -v dataset) tests/test_octa_dataset.py tests/test_vnv_octa_measures.py"}
echo "BEGIN $(date -u +%H:%M:%S)" > $OUT
for f in $FILES; do
  $W/t.sh --tb=short $f > $OUT.part 2>&1
  echo "$(date -u +%H:%M:%S) $f: $(tail -1 $OUT.part)" >> $OUT
  grep "^FAILED\|^ERROR\|^E  " $OUT.part | cut -c1-300 >> $OUT
done
rm -f $OUT.part
C=$(git diff --name-only | grep "\.py$")
/opt/vev/bin/black --check $C >> $OUT 2>&1; /opt/vev/bin/isort --check $C >> $OUT 2>&1 && echo "isort: clean" >> $OUT; git diff --check >> $OUT && echo "git diff --check: clean" >> $OUT
echo "END $(date -u +%H:%M:%S)" >> $OUT
