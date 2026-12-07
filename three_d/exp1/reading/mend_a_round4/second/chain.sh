#!/bin/bash
# The mended reading on every made-up case of the records, each made anew, four to a
# batch, one process at a time, each batch under a bound of memory and of time. A case
# that a batch left unread is read again by itself at the end.
HERE=$(cd "$(dirname "$0")" && pwd)
A="$HERE/../../a"
RECORDS="$HERE/../../records"
date -u > "$HERE/cases_tried.err"
: > "$HERE/cases_tried.txt"
mapfile -t cases < <(/opt/vev/bin/python -B -c "
import json, sys
print('\n'.join(json.load(open(sys.argv[1]))['cases']))" "$RECORDS/cases.json")
echo "${#cases[@]} cases" >> "$HERE/cases_tried.err"
for ((start = 0; start < ${#cases[@]}; start += 4)); do
    batch="${cases[*]:start:4}"
    ( ulimit -v 4000000; cd "$A" && timeout 300 nice -n 15 /opt/vev/bin/python -B try_the_cases.py $batch ) \
        >> "$HERE/cases_tried.txt" 2>> "$HERE/cases_tried.err"
    echo "batch ended with $? ($batch)" >> "$HERE/cases_tried.err"
done
for case in "${cases[@]}"; do
    grep -q "^$case: " "$HERE/cases_tried.txt" && continue
    ( ulimit -v 4000000; cd "$A" && timeout 300 nice -n 15 /opt/vev/bin/python -B try_the_cases.py "$case" ) \
        >> "$HERE/cases_tried.txt" 2>> "$HERE/cases_tried.err"
    echo "read again by itself, ended with $? ($case)" >> "$HERE/cases_tried.err"
done
rm -rf "$A/tried"
date -u >> "$HERE/cases_tried.err"
echo "the chain has ended" >> "$HERE/cases_tried.err"
