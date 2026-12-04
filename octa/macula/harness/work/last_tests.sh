#!/bin/bash
# The three tests that changed after the full run of 17:18 (one process at a time).
H=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/harness
cd "$H" || exit 1
for t in "test_measure.py" "test_pictures.py angiovue_3mm" "test_pictures.py triton_3mm"; do
  echo "== $(date -u +%H:%M:%S) $t"
  ./py.sh tests/$t 2>&1 | grep -v "^pass  form V" | tail -n 16
done
echo "== $(date -u +%H:%M:%S) done"
