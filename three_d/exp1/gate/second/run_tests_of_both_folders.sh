#!/bin/bash
# The second gate runs the tests of both folders once itself: one process at a time, nice 15,
# two threads. Eyes 6001 to 6006 and tube fields 7001 and 7006 only (the cache of a few
# volumes); no test eye is read and no score is printed.
E=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1
G=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/gate/second
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
PYI="nice -n 15 /opt/vev/bin/python -B"
PYT="nice -n 15 $E/../../octa/eval/venv/bin/python -B"
said() { echo "[$(date -u +%H:%M:%S)] $*" | tee -a $G/logs/tests.log; }
said "1 harness tests under pytest; load $(cut -d' ' -f1-3 /proc/loadavg)"
( cd $E/harness; ulimit -v 6000000; PYTHONPATH=$E/src_octa/src timeout 900 $PYI -m pytest -p no:cacheprovider --basetemp=$G/tmp_pytest_h -q . > $G/logs/tests_harness.log 2>&1; echo "exit $?" >> $G/logs/tests_harness.log )
said "$(tail -2 $G/logs/tests_harness.log | tr '\n' ' ')"
( cd $E/harness; PYTHONPATH=$E/src_octa/src timeout 600 $PYI selftest.py > $G/logs/selftest.log 2>&1; echo "exit $?" >> $G/logs/selftest.log )
said "2 selftest: $(tail -2 $G/logs/selftest.log | tr '\n' ' ')"
( cd $E/harness; PYTHONPATH=$E/src_octa/src timeout 600 $PYI planted_by_the_gate.py > $G/logs/planted_by_the_gate.log 2>&1; echo "exit $?" >> $G/logs/planted_by_the_gate.log )
said "3 the harness gate's planted cases: $(tail -2 $G/logs/planted_by_the_gate.log | tr '\n' ' ')"
( cd $E/harness; PYTHONPATH=$E/src_octa/src timeout 300 $PYI run_queue.py --dry-run > $G/queue_dry_run.txt 2>&1; echo "exit $?" >> $G/queue_dry_run.txt; PYTHONPATH=$E/src_octa/src timeout 300 $PYI run_queue.py --list > $G/queue_list.txt 2>&1; echo "exit $?" >> $G/queue_list.txt )
said "4 dry run: $(grep -c . $G/queue_dry_run.txt) lines; list: $(grep -c . $G/queue_list.txt) lines"
said "5 tests with PyTorch; load $(cut -d' ' -f1-3 /proc/loadavg)"
( cd $E/harness; ulimit -v 6000000; timeout 1800 $PYT run_torch_tests.py > $G/logs/torch_tests.log 2>&1; echo "exit $?" >> $G/logs/torch_tests.log )
said "$(tail -2 $G/logs/torch_tests.log | tr '\n' ' ')"
said "6 maker tests under pytest; load $(cut -d' ' -f1-3 /proc/loadavg)"
( cd $E/volumes; ulimit -v 6000000; PYTHONPATH=$E/src_octa/src timeout 1500 $PYI -m pytest -p no:cacheprovider --basetemp=$G/tmp_pytest_v -q . > $G/logs/tests_volumes.log 2>&1; echo "exit $?" >> $G/logs/tests_volumes.log )
said "$(tail -2 $G/logs/tests_volumes.log | tr '\n' ' ')"
rm -rf $G/tmp_pytest_v $G/tmp_pytest_h
said "done"
