#!/bin/bash
V=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/engine_verify
cd $V
./pyv.sh code/extras.py > work/extras.log 2>&1
./pyv.sh code/card_14.py > work/card_14.log 2>&1
code/chain3.sh
