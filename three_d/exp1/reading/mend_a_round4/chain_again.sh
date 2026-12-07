#!/bin/bash
# Round 4, the second run: the cases that the first run (chain.sh) had not read when it was
# stopped, in the order of the records, four to a batch, so that a batch ends within its
# bound of time on a machine that is busy. One process at a time.
HERE=$(cd "$(dirname "$0")" && pwd)
A="$HERE/../a"
date -u > "$HERE/cases_tried_again.err"
left=()
for case in $(cat "$HERE/batches.txt"); do
    grep -q "^$case: " "$HERE/cases_tried.txt" || left+=("$case")
done
echo "${#left[@]} cases were left: ${left[*]}" >> "$HERE/cases_tried_again.err"
for ((start = 0; start < ${#left[@]}; start += 4)); do
    batch="${left[*]:start:4}"
    ( ulimit -v 4000000; cd "$A" && timeout 300 nice -n 15 /opt/vev/bin/python -B try_the_cases.py $batch ) \
        >> "$HERE/cases_tried.txt" 2>> "$HERE/cases_tried_again.err"
    echo "batch ended with $? ($batch)" >> "$HERE/cases_tried_again.err"
done
date -u >> "$HERE/cases_tried_again.err"
