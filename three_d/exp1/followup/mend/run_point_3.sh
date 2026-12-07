#!/bin/bash
# Point 3 of the task: every test of both folders, C1 to C5 on the six scans of eye 6006 in
# every family, the gate on the few volumes, and the queue's dry run. One process at a time,
# nice 15, two threads. No test eye is read and no score is printed.
E=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1
M=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/followup/mend
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
PYI="nice -n 15 /opt/vev/bin/python -B"
PYT="nice -n 15 $E/../../octa/eval/venv/bin/python -B"
said() { echo "[$(date -u +%H:%M:%S)] $*" | tee -a $M/logs/point_3.log; }
said "1 the maker's tests"
( cd $E/volumes; ulimit -v 6000000; PYTHONPATH=$E/src_octa/src timeout 1200 $PYI -m pytest -p no:cacheprovider --basetemp=$M/tmp_pytest_v -q . > $M/logs/tests_volumes.log 2>&1; echo "exit $?" >> $M/logs/tests_volumes.log )
said "$(tail -2 $M/logs/tests_volumes.log | tr '\n' ' ')"
said "2 C1 to C5 on the six scans of eye 6006 in every family"
( cd $M; ulimit -v 6000000; PYTHONPATH=$E/src_octa/src EXP3D_CACHE=$E/harness/cache_few timeout 1800 $PYI checks_eye_6006.py $M/checks_eye_6006 > $M/logs/checks_eye_6006.log 2>&1; echo "exit $?" >> $M/logs/checks_eye_6006.log )
said "$(tail -2 $M/logs/checks_eye_6006.log | tr '\n' ' ')"
said "3 the gate on the few volumes (with the tests that load PyTorch as its step 2b)"
( cd $E/harness; timeout 2400 $PYT gate.py --few > $M/logs/gate_few.log 2>&1; echo "exit $?" >> $M/logs/gate_few.log )
said "$(tail -2 $M/logs/gate_few.log | tr '\n' ' ')"
said "4 the harness's tests, its self-test, the queue's list and dry run"
( cd $E/harness; ulimit -v 6000000; PYTHONPATH=$E/src_octa/src timeout 900 $PYI -m pytest -p no:cacheprovider --basetemp=$M/tmp_pytest_h -q . > $M/logs/tests_harness.log 2>&1; echo "exit $?" >> $M/logs/tests_harness.log )
said "$(tail -2 $M/logs/tests_harness.log | tr '\n' ' ')"
( cd $E/harness; PYTHONPATH=$E/src_octa/src timeout 600 $PYI selftest.py > $M/logs/selftest.log 2>&1; echo "exit $?" >> $M/logs/selftest.log )
said "$(tail -2 $M/logs/selftest.log | tr '\n' ' ')"
( cd $E/harness; PYTHONPATH=$E/src_octa/src timeout 300 $PYI run_queue.py --dry-run > $M/queue_dry_run.txt 2>&1; echo "exit $?" >> $M/queue_dry_run.txt; PYTHONPATH=$E/src_octa/src timeout 300 $PYI run_queue.py --list > $M/queue_list.txt 2>&1; echo "exit $?" >> $M/queue_list.txt )
said "$(grep -c . $M/queue_dry_run.txt) lines of dry run; $(tail -1 $M/queue_dry_run.txt)"
rm -rf $M/tmp_pytest_v $M/tmp_pytest_h $M/tmp_pytest_p $M/tmp_pytest_b
said "done"
