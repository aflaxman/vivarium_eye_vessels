#!/bin/bash
# After two more cases and two more faults a making: the records, the bundles, both makings
# on every case, the faults that are new or that no case noticed, the form, the records'
# tests, and the two new cases as the harness runs a making. One process at a time.
C=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/reading/compare/round2
R=$C/../../records
P="nice -n 15 /opt/vev/bin/python -B"
ulimit -v 4000000
cd $C
while pgrep -f "as_the_harness.py" > /dev/null; do sleep 1; done
say() { echo "== $1 $(date -u +%H:%M:%S)" >> rest_2.log; }
say start
$P -c "import shutil, pathlib; [shutil.rmtree(p) for p in pathlib.Path('work').glob('runs_*')]" >> rest_2.log 2>&1
( cd $R && timeout 300 $P write_cases.py && timeout 300 $P answers/work.py && timeout 600 $P make_records.py --digests $C/work/digests ) >> rest_2.log 2>&1; say "records: exit $?"
timeout 300 $P make_bundles.py > make_bundles_4.log 2>&1; say "bundles: exit $?"
timeout 300 $P run_all.py > run_all_4.log 2>&1; say "run_all: exit $?"
timeout 300 $P faults.py a >> faults_a.log 2>&1; echo "exit $? $(date -u +%H:%M:%S)" >> faults_a.log
timeout 300 $P faults.py b >> faults_b.log 2>&1; echo "exit $? $(date -u +%H:%M:%S)" >> faults_b.log
say "faults done"
timeout 120 $P check_form.py > check_form.log 2>&1; say "form: exit $?"
timeout 200 $P as_the_harness.py S1_fail_in_U S1_nothing_to_learn_in_U > as_the_harness_3.log 2>&1; say "as the harness: exit $?"
( cd $R && timeout 900 nice -n 15 /opt/vev/bin/python -B -m pytest -p no:cacheprovider -q test_records.py ) > records_tests.log 2>&1; say "records tests: exit $?"
say end
