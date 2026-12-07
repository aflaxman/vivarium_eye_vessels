#!/bin/bash
# The test that a making leaves everything as it was, on every made-up case, in parts of
# six cases: one process at a time, at nice 15, each call under a bound on memory and 300
# seconds. A part that runs out of its time is run again case by case.
set -u
FIX="$(cd "$(dirname "$0")" && pwd)"
PY=/opt/vev/bin/python
LOGS="$FIX/logs"
TEST=test_a_making_leaves_everything_as_it_was.py
mkdir -p "$LOGS"
: > "$LOGS/chain_2.log"
say() { echo "$(date -u +%H:%M:%S) $*" >> "$LOGS/chain_2.log"; }

cd "$FIX"
( ulimit -v 4000000; timeout 120 nice -n 15 $PY -B -m pytest -q -p no:cacheprovider --collect-only $TEST ) 2> "$LOGS/the_test_collected.err" | grep '::' > "$LOGS/the_test_collected.txt"
total=$(wc -l < "$LOGS/the_test_collected.txt")
say "$total cases collected"
part=0
first=1
while [ $first -le $total ]; do
  part=$((part + 1))
  sed -n "${first},$((first + 5))p" "$LOGS/the_test_collected.txt" > "$LOGS/the_test_part_$part.txt"
  mapfile -t ids < "$LOGS/the_test_part_$part.txt"
  ( ulimit -v 4000000; timeout 300 nice -n 15 $PY -B -m pytest -q -p no:cacheprovider "${ids[@]}" ) > "$LOGS/the_test_part_$part.log" 2>&1
  code=$?
  say "part $part (${#ids[@]} cases from $first): exit $code: $(tail -n 1 "$LOGS/the_test_part_$part.log")"
  if [ $code -eq 124 ] || [ $code -eq 137 ]; then
    n=0
    for id in "${ids[@]}"; do
      n=$((n + 1))
      ( ulimit -v 4000000; timeout 300 nice -n 15 $PY -B -m pytest -q -p no:cacheprovider "$id" ) > "$LOGS/the_test_part_${part}_case_$n.log" 2>&1
      say "part $part, case $n alone ($id): exit $?: $(tail -n 1 "$LOGS/the_test_part_${part}_case_$n.log")"
    done
  fi
  first=$((first + 6))
done
say "chain 2 has ended"
