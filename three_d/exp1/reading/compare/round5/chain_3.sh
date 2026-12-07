#!/bin/bash
# Round 5, third chain, after the second has ended: the two makings from their own places,
# and the records' own tests on the records as this round leaves them.
C=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/reading/compare/round5
R=$C/../../records
P="nice -n 15 /opt/vev/bin/python -B"
ulimit -v 4000000
cd $C
say() { echo "== $1 $(date -u +%H:%M:%S)" >> chain.log; }
until grep -q "end of chain 2" chain.log; do sleep 3; done
say "start of chain 3"
timeout 300 $P at_their_place.py best_rules_are_four_other_rules all_pass S4_five_seeds_pass > at_their_place.log 2>&1; say "at their place: exit $?"
( cd $R && timeout 900 nice -n 15 /opt/vev/bin/python -B -m pytest -p no:cacheprovider -q test_records.py ) > records_tests.log 2>&1; say "records tests: exit $?"
say "end of chain 3"
