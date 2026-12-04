#!/bin/bash
# Queue 2: the development eyes under U, S, S0 and the four strict bounded forms; measured. One process at a time.
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/build
for seed in 6001 6002 6003 6004 6005 6006 6007 6008; do
  ./py.sh code/grow.py $seed U S S0 Bm1 Bm2 B01 B02 --snap
  ./py.sh code/measure.py $seed U S S0 Bm1 Bm2 B01 B02
done
date -u
