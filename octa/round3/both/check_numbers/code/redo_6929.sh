#!/bin/bash
# eye 6929 once more with the extended summary of the parts, from the hard links kept in work/keep
M=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/both/check_numbers
K=$M/work/keep
( ulimit -v 4000000; PROTO=$M/code flock $M/work/.lock timeout 900 $M/py.sh $M/code/cn_blood.py $M/rec/blood/e6929.json $M/cache/eye6929.pkl $K/G_e6929_f6 $K/A_e6929_f6 --small $K/G_e6929_f3 $K/A_e6929_f3 ) > $M/work/blood_6929b.out 2>&1
