#!/bin/bash
# The described sequence in a shadow copy: selftest.py, report.py, fill_protocol.py, check_protocol.py --data.
# Usage: sequence.sh SHADOW_NAME LABEL   -> logs in verify/out/sequence_LABEL/
E=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval
export OCTA_EVAL_ROOT="$E/verify/$1" OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
PY="$E/venv/bin/python"
L="$E/verify/out/sequence_$2"; mkdir -p "$L"
cd /
for step in selftest report fill_protocol "check_protocol --data"; do
  name=${step%% *}; args=${step#$name}
  echo -n "$name$args: "
  $PY -I "$E/verify/measured.py" "$L/$name.log" $PY -I "${CODE:-$E/code}/$name.py" $args | tr '\n' ' '
  echo "| $(tail -1 "$L/$name.log" | cut -c1-160)"
done
