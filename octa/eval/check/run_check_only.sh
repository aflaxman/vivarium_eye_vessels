#!/bin/bash
# Audit, task 6: the command of the protocol with --check-only on the fake set and on each variant.
# --check-only trains nothing and writes nothing.
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval
PY=$S/venv/bin/python
F=$S/check/out/fakesets
cd /
one() {
  echo "=== $1"
  [ -n "$2" ] && echo "    ($2)"
  OMP_NUM_THREADS=1 OCTA_EVAL_THREADS=1 $PY -I $S/code/evaluate_simulated.py --set "$3" --tag auditfake --nets unet --check-only 2>&1 | tail -12 | cut -c1-400
  echo "    exit status ${PIPESTATUS[0]}"
}
one "fake_ok" "the set as the description asks for it" $F/fake_ok
for v in $(ls $F/variants); do
  note=$($PY -I -c "import json,sys; print(json.load(open(sys.argv[1]))[sys.argv[2]])" $F/variants.json $v)
  one "$v" "$note" $F/variants/$v
done
# a path relative to the working directory (the first version of this script ran it from /, where
# the folder is not: that refusal was this script's fault, not the harness's)
cd $S
one "relative path" "the description says /absolute/path/to/SET" check/out/fakesets/fake_ok
cd /
one "no such folder" "" $F/nothing_here
echo "=== tag scratch"
OMP_NUM_THREADS=1 OCTA_EVAL_THREADS=1 $PY -I $S/code/evaluate_simulated.py --set $F/fake_ok --tag scratch --nets unet --check-only 2>&1 | tail -1 | cut -c1-300
