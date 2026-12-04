#!/bin/bash
# Queue 9: after queue 6 has ended: the tests of the pinned commit (copies of its test files, equal to the
# files of the pinned worktree) against MY copy of the package, the bounded option being off in every test.
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/build
while pgrep -f "code/queue6.sh" > /dev/null; do sleep 5; done
gate() { while [ -f /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/build/work/PAUSE ]; do sleep 2; done; }
gate; ./py.sh -m pytest work/tests_pin/test_retina_engine.py -q -p no:cacheprovider > work/logs/tests_engine.log 2>&1
echo "engine tests $(date -u +%H:%M:%S): $(tail -1 work/logs/tests_engine.log)"
gate; ./py.sh -m pytest work/tests_pin/test_retina_network.py work/tests_pin/test_vasculature_component.py work/tests_pin/test_shipped_specifications.py -q -p no:cacheprovider > work/logs/tests_others.log 2>&1
echo "other tests $(date -u +%H:%M:%S): $(tail -1 work/logs/tests_others.log)"
