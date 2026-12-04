#!/bin/bash
# ex.sh SEED NAME PARAMS_JSON PARTS [SIDE CX CY] : experiment build into work/r and the judge's parts
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined
./py.sh work/exp.py $1 work/r/$2 "$3" ${5:-3.0} ${6:-0.0} ${7:-0.0} 2>&1 | tail -1 | cut -c1-600
[ "$4" = none ] || ./work/m.sh work/r/$2 work/r/$2.m.json $4 > work/r/$2.m.log 2>&1 || tail -3 work/r/$2.m.log
