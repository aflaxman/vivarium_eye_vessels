#!/bin/bash
# chain_1.sh: after the mutants: the rehearsal, the test files that were not run on the last code, and the numbers of the documents
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
W=$S/capillary_look/package_v2/deep/work_d
while pgrep -f "work_d/mutants.py" > /dev/null; do sleep 5; done
say() { echo "$(date -u +%H:%M:%S) $1" >> $W/out/chain_1.txt; }
: > $W/out/chain_1.txt
$W/rehearsal.sh $W/out/rehearsal.txt; say rehearsal
$W/t.sh tests/test_retina_beds.py tests/test_retina_engine.py tests/test_retina_capillaries.py tests/test_retina_capillaries_rules.py tests/test_retina_capillaries_flow.py tests/test_retina_interchange.py tests/test_retina_nerve_fibre.py tests/test_retina_dataset.py tests/test_retina_network.py tests/test_retina_hemo.py tests/test_retina_doors.py tests/test_reference_prototype.py > $W/out/tests_retina_2.txt 2>&1; say "retina 2"
$W/run.sh wt $W/numbers_of_documents.py > $W/out/numbers_1.txt 2>&1; say numbers
say END
