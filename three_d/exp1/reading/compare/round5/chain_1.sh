#!/bin/bash
# Round 5, first chain, one process at a time: every case that stood made anew and its
# texts held against the texts kept; then both makings on every case.
C=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/reading/compare/round5
P="nice -n 15 /opt/vev/bin/python -B"
ulimit -v 4000000
cd $C
say() { echo "== $1 $(date -u +%H:%M:%S)" >> chain.log; }
say start
for i in 1 2 3 4 5 6; do
  timeout 300 $P make_bundles.py > make_bundles_$i.log 2>&1; say "bundles $i: exit $?"
  if ! grep -q "run again" make_bundles_$i.log; then break; fi
done
timeout 300 $P run_all.py > run_all_1.log 2>&1; say "run_all: exit $?"
say "end of chain 1"
