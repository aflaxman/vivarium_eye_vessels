#!/bin/bash
# The rest of round 3, one process at a time: the faults that are new or that no case
# noticed, the form, the helper's states, the makings as the harness runs them, records
# outside the cases, the digests of every case made anew, and the records' own tests.
C=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/reading/compare/round3
R=$C/../../records
P="nice -n 15 /opt/vev/bin/python -B"
ulimit -v 4000000
cd $C
say() { echo "== $1 $(date -u +%H:%M:%S)" >> rest.log; }
say start
for m in a b; do
  for i in 1 2 3; do
    timeout 300 $P faults.py $m >> faults_$m.log 2>&1; echo "exit $? $(date -u +%H:%M:%S)" >> faults_$m.log
    if ! tail -3 faults_$m.log | grep -q "run again"; then break; fi
  done
done
say "faults done"
timeout 120 $P check_form.py > check_form.log 2>&1; say "form: exit $?"
timeout 300 $P helper_states.py > helper_states.log 2>&1; say "helper states: exit $?"
timeout 300 $P as_the_harness.py --no-helper > as_the_harness_0.log 2>&1; say "no helper: exit $?"
timeout 600 $P as_the_harness.py best_rule_is_the_prior best_rule_is_an_empty_text_with_an_entry best_rule_without_an_entry best_rule_without_a_number best_rule_is_an_empty_text all_pass S4_five_seeds_pass step_11_two_rows_at_different_steps no_rules_json_and_H_without_twin cut_6_N_seeds not_trained_out_at_4000 2D-P_not_trained_out_without_runs_of_4000 > as_the_harness_1.log 2>&1; say "as the harness: exit $?"
timeout 300 $P outside.py 500 > outside.log 2>&1; say "outside: exit $?"
cp $R/digests_of_the_cases.json $C/work/digests_before_the_whole_remake.json
( cd $R && timeout 900 $P make_records.py --digests $C/work/digests ) >> rest.log 2>&1; say "every case made anew for its digest: exit $?"
cmp $R/digests_of_the_cases.json $C/work/digests_before_the_whole_remake.json >> rest.log 2>&1; say "the digests are the bytes they were: cmp exit $?"
( cd $R && timeout 900 nice -n 15 /opt/vev/bin/python -B -m pytest -p no:cacheprovider -q test_records.py ) > records_tests.log 2>&1; say "records tests: exit $?"
say end
