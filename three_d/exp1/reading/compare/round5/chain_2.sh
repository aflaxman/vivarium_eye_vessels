#!/bin/bash
# Round 5, second chain, one process at a time: every planted fault on all 115 cases, the
# form, the makings as the harness runs them, the states of the helper, the faults where the
# helper is loaded, the names of a best rule, records outside the cases, the helper anew.
C=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/reading/compare/round5
P="nice -n 15 /opt/vev/bin/python -B"
ulimit -v 4000000
cd $C
say() { echo "== $1 $(date -u +%H:%M:%S)" >> chain.log; }
say "start of chain 2"
for m in a b; do
  for i in 1 2 3 4 5 6; do
    timeout 300 $P faults.py $m >> faults_$m.log 2>&1; echo "exit $? $(date -u +%H:%M:%S)" >> faults_$m.log
    if ! tail -3 faults_$m.log | grep -q "run again"; then break; fi
  done
  say "faults of $m done"
done
timeout 120 $P check_form.py > check_form.log 2>&1; say "form: exit $?"
timeout 300 $P as_the_harness.py --no-helper > as_the_harness_0.log 2>&1; say "no helper: exit $?"
timeout 300 $P helper_states.py > helper_states.log 2>&1; say "helper states: exit $?"
timeout 300 $P helper_faults.py > helper_faults.log 2>&1; say "helper faults: exit $?"
timeout 120 $P names.py > names.log 2>&1; say "names: exit $?"
timeout 900 $P as_the_harness.py best_rules_are_four_other_rules best_rule_is_rule8 best_rule_is_rule10 best_rule_is_rule0 best_rule_with_a_blank_before best_rule_with_a_leading_zero best_rule_with_a_line_end best_rule_is_the_prior best_rule_is_an_empty_text_with_an_entry best_rule_without_an_entry best_rule_without_a_number all_pass S4_five_seeds_pass step_11_two_rows_at_different_steps no_rules_json_and_H_without_twin cut_6_N_seeds not_trained_out_at_4000 2D-P_not_trained_out_without_runs_of_4000 no_scores_json cut_written_as_3.0 S3_five_seeds_e_on_five S4K_wiring_did_not_call S2_not_read_does_not_call_five_seeds guard_not_checked_N_five_seeds S5_fail_K2_first_form_does_not_call > as_the_harness_1.log 2>&1; say "as the harness: exit $?"
timeout 300 $P outside.py 800 > outside.log 2>&1; say "outside: exit $?"
timeout 300 $P by_hand.py > by_hand.log 2>&1; say "by hand: exit $?"
timeout 500 $P helper_again.py 400 > helper_again.log 2>&1; say "helper again: exit $?"
say "end of chain 2"
