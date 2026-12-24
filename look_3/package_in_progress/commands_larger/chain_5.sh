#!/bin/bash
# the counts of the tests into the documents, then the last tests
W=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/larger/work
while pgrep -f "larger/work/chain_4.sh" > /dev/null; do sleep 3; done
$W/run.sh wt $W/d/counts_of_tests.py --write > $W/out/counts_of_tests.txt 2>&1
$W/final_tests.sh $W/out/final_tests.txt
