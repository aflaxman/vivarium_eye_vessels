#!/bin/bash
# chain_2.sh: behind chain_1: the rehearsal with numbers that can be built, the tests of the data sets, and those of vnv
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
W=$S/capillary_look/package_v2/deep/work_d
while pgrep -f "work_d/chain_1.sh" > /dev/null; do sleep 5; done
say() { echo "$(date -u +%H:%M:%S) $1" >> $W/out/chain_2.txt; }
: > $W/out/chain_2.txt
$W/rehearsal.sh $W/out/rehearsal.txt; say rehearsal
$W/t.sh tests/test_octa_dataset.py -s > $W/out/tests_octa_dataset.txt 2>&1; say "octa dataset"
$W/t.sh tests/test_vnv_*.py --deselect tests/test_vnv_octa_continuity.py --deselect tests/test_vnv_octa_measures.py > $W/out/tests_vnv.txt 2>&1; say vnv
$W/box_of_fields.sh $W/out/box_of_fields.txt; say box
say END
