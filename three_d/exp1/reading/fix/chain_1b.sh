#!/bin/bash
# The tests of making b from its clean copy, in three parts (the whole file takes longer
# than the 300 seconds of one call). The names of some tests hold blanks, so each part is
# handed over as a list and not as a line of words.
set -u
FIX="$(cd "$(dirname "$0")" && pwd)"
PY=/opt/vev/bin/python
LOGS="$FIX/logs"
: > "$LOGS/chain_1b.log"
say() { echo "$(date -u +%H:%M:%S) $*" >> "$LOGS/chain_1b.log"; }
cd "$FIX/clean/reading/b"
total=$(wc -l < "$LOGS/tests_of_b_collected.txt")
for part in 0 1 2; do
  awk -v p=$part 'NR % 3 == p' "$LOGS/tests_of_b_collected.txt" > "$LOGS/tests_of_b_part_$part.txt"
  mapfile -t ids < "$LOGS/tests_of_b_part_$part.txt"
  ( ulimit -v 4000000; timeout 300 nice -n 15 $PY -B -m pytest -q -p no:cacheprovider "${ids[@]}" ) > "$LOGS/tests_of_b_part_$part.log" 2>&1
  code=$?
  say "tests of making b, part $part of 3 (${#ids[@]} of $total tests): exit $code: $(tail -n 1 "$LOGS/tests_of_b_part_$part.log")"
done
say "chain 1b has ended"
