#!/bin/bash
# The rest of round 2, one process at a time: the records with their new cases, the bundles,
# both makings on every case, the faults that no case noticed, records outside the cases,
# the makings as the harness runs them, and the records' own tests.
C=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/reading/compare/round2
R=$C/../../records
P="nice -n 15 /opt/vev/bin/python -B"
ulimit -v 4000000
cd $C
while pgrep -f "faults.py b" > /dev/null; do sleep 2; done
say() { echo "== $1 $(date -u +%H:%M:%S)" >> rest.log; }
say start
( cd $R && timeout 300 $P write_cases.py && timeout 300 $P answers/work.py && timeout 600 $P make_records.py --digests $C/work/digests ) >> rest.log 2>&1; say "records: exit $?"
timeout 300 $P make_bundles.py > make_bundles_3.log 2>&1; say "bundles: exit $?"
timeout 300 $P run_all.py > run_all_3.log 2>&1; say "run_all: exit $?"
timeout 100 $P - >> rest.log 2>&1 <<'PY'
import hashlib, json
import faults, tools
held = json.loads(faults.FOUND.read_text())
for making, listed in (("a", faults.FAULTS_A), ("b", faults.FAULTS_B)):
    path = tools.HERE / making / "read.py"
    for name, kind, old, new in listed:
        if name in held.get(making, {}):
            held[making][name]["digest"] = hashlib.sha256(
                json.dumps([old, new, tools.sha256_of(path)]).encode()
            ).hexdigest()
faults.FOUND.write_text(json.dumps(held, indent=1) + "\n")
print("digests of the faults brought to the new form:", {m: len(v) for m, v in held.items()})
PY
for i in 1 2; do timeout 300 $P faults.py a >> faults_a.log 2>&1; echo "exit $? $(date -u +%H:%M:%S)" >> faults_a.log; done
for i in 1 2; do timeout 300 $P faults.py b >> faults_b.log 2>&1; echo "exit $? $(date -u +%H:%M:%S)" >> faults_b.log; done
say "faults done"
timeout 300 $P outside.py 900 > outside.log 2>&1; say "outside: exit $?"
timeout 300 $P as_the_harness.py --no-helper > as_the_harness_0.log 2>&1; say "no helper: exit $?"
timeout 600 $P as_the_harness.py step_11_two_rows_at_different_steps best_rule_without_an_entry best_rule_without_a_number best_rule_is_an_empty_text five_seeds_asked_three_d_i cut_written_as_3.0 cut_written_as_true 2D-P_not_trained_out_without_runs_of_4000 no_rules_json_and_H_without_twin S4K_wiring_stays_in_one_form S2x_within_in_one_score all_pass > as_the_harness_1.log 2>&1; say "as the harness: exit $?"
( cd $R && timeout 900 nice -n 15 /opt/vev/bin/python -B -m pytest -p no:cacheprovider -q test_records.py ) > records_tests.log 2>&1; say "records tests: exit $?"
say end
