#!/bin/bash
# All tests of the harness, one process at a time, each line with the clock; resumable in the plain sense
# that every test stands by itself and writes its own tests/results/<test>.json.
#   tests/run_tests.sh          everything (about 17 minutes on the shared machine)
#   tests/run_tests.sh quick    without the picture tests, the two prototypes of the rule test and the
#                               tests of the command (under a minute)
H=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
cd "$H" || exit 1
set -o pipefail
status=0
run() {
  echo "== $(date -u +%H:%M:%S) $*"
  ./py.sh tests/"$@" 2>&1 | tail -n 1 || { status=1; echo "   FAILED: $*"; }
}
run test_real.py
run test_table.py
run test_network.py
run test_flow.py
run test_rules.py toy
if [ "$1" != quick ]; then
  run test_measure.py
  run test_full.py
  run test_rules.py sprouts
  run test_rules.py lobules
  run test_pictures.py triton_3mm
  run test_pictures.py angiovue_3mm
fi
echo "== $(date -u +%H:%M:%S) done, status $status"
exit $status
