#!/bin/bash
# Round 4: the mended reading on every made-up case, made anew, batch after batch; one
# process at a time, each batch under a bound of memory and of time.
HERE=$(cd "$(dirname "$0")" && pwd)
A="$HERE/../a"
date -u > "$HERE/cases_tried.err"
: > "$HERE/cases_tried.txt"
while read -r batch; do
    ( ulimit -v 4000000; cd "$A" && timeout 300 nice -n 15 /opt/vev/bin/python -B try_the_cases.py $batch ) \
        >> "$HERE/cases_tried.txt" 2>> "$HERE/cases_tried.err"
    echo "batch ended with $?" >> "$HERE/cases_tried.err"
done < "$HERE/batches.txt"
date -u >> "$HERE/cases_tried.err"
