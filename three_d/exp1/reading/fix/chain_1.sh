#!/bin/bash
# From the clean copies: every case made anew and read by both makings, then the tests of
# both makings and of the generator. One process at a time, at nice 15, each call of new
# code under a bound on memory and 300 seconds.
set -u
FIX="$(cd "$(dirname "$0")" && pwd)"
PY=/opt/vev/bin/python
LOGS="$FIX/logs"
mkdir -p "$LOGS"
: > "$LOGS/chain_1.log"
say() { echo "$(date -u +%H:%M:%S) $*" >> "$LOGS/chain_1.log"; }

cd "$FIX"
for call in $(seq 1 15); do
  ( ulimit -v 4000000; timeout 300 nice -n 15 $PY -B clean_pass.py ) > "$LOGS/clean_pass_$call.log" 2>&1
  code=$?
  say "clean_pass call $call: exit $code: $(tail -n 1 "$LOGS/clean_pass_$call.log")"
  [ $code -eq 0 ] && break
  [ $code -eq 3 ] || [ $code -eq 124 ] || break
done

cd "$FIX/clean/reading/a"
( ulimit -v 4000000; timeout 300 nice -n 15 $PY -B -m pytest -q -p no:cacheprovider test_read.py ) > "$LOGS/tests_of_a.log" 2>&1
say "tests of making a: exit $?: $(tail -n 1 "$LOGS/tests_of_a.log")"

cd "$FIX/clean/reading/records"
( ulimit -v 4000000; timeout 300 nice -n 15 $PY -B -m pytest -q -p no:cacheprovider test_records.py ) > "$LOGS/tests_of_the_records.log" 2>&1
say "tests of the records: exit $?: $(tail -n 1 "$LOGS/tests_of_the_records.log")"

cd "$FIX/clean/reading/b"
( ulimit -v 4000000; timeout 120 nice -n 15 $PY -B -m pytest -q -p no:cacheprovider --collect-only test_read.py ) 2> "$LOGS/tests_of_b_collected.err" | grep '::' > "$LOGS/tests_of_b_collected.txt"
say "tests of making b: $(wc -l < "$LOGS/tests_of_b_collected.txt") collected"
for part in 0 1 2; do
  awk -v p=$part 'NR % 3 == p' "$LOGS/tests_of_b_collected.txt" > "$LOGS/tests_of_b_part_$part.txt"
  ( ulimit -v 4000000; timeout 300 nice -n 15 $PY -B -m pytest -q -p no:cacheprovider $(cat "$LOGS/tests_of_b_part_$part.txt") ) > "$LOGS/tests_of_b_part_$part.log" 2>&1
  say "tests of making b, part $part of 3 ($(wc -l < "$LOGS/tests_of_b_part_$part.txt") tests): exit $?: $(tail -n 1 "$LOGS/tests_of_b_part_$part.log")"
done
say "chain 1 has ended"
