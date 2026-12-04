#!/bin/bash
# (second agent) the tables of the first agent's scripts again, from the records as they stand
J=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/both/judge
$J/py.sh $J/code/jb_sum.py $J/rec/summary.json > $J/work/tables.txt 2>&1 && $J/py.sh $J/code/jb_tables.py
$J/py.sh $J/code/jb_holesum.py $J/rec/holes_summary.json > $J/work/holesum.txt 2>&1 && $J/py.sh $J/code/jb_holetables.py
date -u
