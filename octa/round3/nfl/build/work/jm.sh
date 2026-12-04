#!/bin/bash
# the judge's measure_net.py (unchanged copy, judge/code) on a network:  jm.sh NAME PREFIX PARTS
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl/build
EXTRA_PATH=$B/judge/code flock $B/work/.lock $B/py.sh $B/judge/code/measure_net.py nfl "$1" "$2" "$B/work/m/$1.json" --parts "$3" > "$B/work/m/$1.log" 2>&1 || { echo "FAILED $1"; tail -5 "$B/work/m/$1.log"; }
