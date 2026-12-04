#!/bin/bash
# Wait for N more finished trainings of my own queue (or its end, or SECONDS), then show where it stands.
# Names only files of this stage: a command that waits must not hold the name of another stage's queue
# (my queue takes such a command line for a queue with priority; coordinator's note of 08:14).
#   code/look.sh [N=3] [SECONDS=590] [PATTERN-OF-RECORDS-TO-SHOW]
T=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/build
L=$T/logs/queue.log
n0=$(grep -c " done   tbt_" $L); end=$(( $(date +%s) + ${2:-590} ))
until [ $(grep -c " done   tbt_" $L) -ge $((n0 + ${1:-3})) ] || grep -q "queue ended" $L || [ $(date +%s) -ge $end ]; do sleep 10; done
date -u +%H:%M:%S
echo "trainings with a record: $(ls $T/runs | grep -c '^tbt__') of 36; notes in the folder: $(ls $T/.. | grep -c NOTE)"
grep "fail\|FAIL\|REFUSED\|gave way\|waiting\|waited\|ended\|exit [1-9]" $L | tail -n 2 | cut -c1-150
/usr/bin/python3 -I -B $T/work/peek.py | grep -- "${3:-.}" | cut -c1-200
