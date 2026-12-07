#!/bin/bash
# The harness's side of point 3, after addendum 2 was brought in: the few volumes for
# building made again by the maker as it stands (its table names addendum 2, so its digest
# is another one), every test of the harness, its self-test, the gate's planted cases, the
# queue's list and dry run, and the gate on the few volumes. One process at a time, nice
# 15, two threads. Eyes 6001 to 6006 and tube fields 7001 and 7006 only; no test eye is
# read and no score is printed.
E=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1
H=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/followup/hold2
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
PYI="nice -n 15 /opt/vev/bin/python -B"
PYT="nice -n 15 $E/../../octa/eval/venv/bin/python -B"
said() { echo "[$(date -u +%H:%M:%S)] $*" | tee -a $H/logs/harness_side.log; }
FEW="6006/as_built/0 6005/fixed/0 6006/fixed/0 6004/held/0 6006/held/0 6001/random/0 6001/random/1 6002/random/0 6006/random/0 7001/random/0 7006/random/0 6001/random_notail/1 6003/random_notail/3 6006/random_notail/1"
said "0 free disk: $(df -BM --output=avail $E | tail -1); the experiment holds $(du -sm $E | cut -f1) MB"
said "1 the arrays of the few volumes as the maker of before made them"
( cd $H; $PYI arrays_of_the_few.py $H/arrays_of_the_few_before.json >> $H/logs/harness_side.log 2>&1 )
said "1b a copy of the few volumes, their index and their list as they stand, kept beside (17 MB)"
mkdir -p $H/cache_few_by_the_maker_of_before && cp -a $E/harness/cache_few/volumes $E/harness/cache_few/index.csv $E/harness/cache_few/digests.json $H/cache_few_by_the_maker_of_before/
said "2 the few volumes made again by the maker as it stands"
( cd $E/harness; ulimit -v 6000000; PYTHONPATH=$E/src_octa/src timeout 1500 $PYI make_cache.py --few $FEW --root $E/harness/cache_few > $H/logs/make_cache_few_addendum_2.log 2>&1; echo "exit $?" >> $H/logs/make_cache_few_addendum_2.log )
said "$(tail -2 $H/logs/make_cache_few_addendum_2.log | tr '\n' ' ')"
( cd $H; $PYI arrays_of_the_few.py $H/arrays_of_the_few_after.json >> $H/logs/harness_side.log 2>&1 )
said "3 the harness's tests, its self-test, the gate's planted cases"
( cd $E/harness; ulimit -v 6000000; PYTHONPATH=$E/src_octa/src timeout 900 $PYI -m pytest -p no:cacheprovider --basetemp=$H/tmp_pytest_h -q . > $H/logs/tests_harness.log 2>&1; echo "exit $?" >> $H/logs/tests_harness.log )
said "$(tail -2 $H/logs/tests_harness.log | tr '\n' ' ')"
( cd $E/harness; PYTHONPATH=$E/src_octa/src timeout 600 $PYI selftest.py > $H/logs/selftest.log 2>&1; echo "exit $?" >> $H/logs/selftest.log )
said "$(tail -2 $H/logs/selftest.log | tr '\n' ' ')"
( cd $E/harness; PYTHONPATH=$E/src_octa/src timeout 600 $PYI planted_by_the_gate.py > $H/logs/planted_by_the_gate.log 2>&1; echo "exit $?" >> $H/logs/planted_by_the_gate.log )
said "$(tail -2 $H/logs/planted_by_the_gate.log | tr '\n' ' ')"
said "4 the queue's list and dry run"
( cd $E/harness; PYTHONPATH=$E/src_octa/src timeout 300 $PYI run_queue.py --dry-run > $H/queue_dry_run.txt 2>&1; echo "exit $?" >> $H/queue_dry_run.txt; PYTHONPATH=$E/src_octa/src timeout 300 $PYI run_queue.py --list > $H/queue_list.txt 2>&1; echo "exit $?" >> $H/queue_list.txt )
said "$(grep -c . $H/queue_dry_run.txt) lines of dry run; $(tail -1 $H/queue_dry_run.txt); $(grep -c . $H/queue_list.txt) lines of list"
said "5 the gate on the few volumes"
( cd $E/harness; timeout 2700 $PYT gate.py --few > $H/logs/gate_few.log 2>&1; echo "exit $?" >> $H/logs/gate_few.log )
said "$(tail -2 $H/logs/gate_few.log | tr '\n' ' ')"
said "6 free disk: $(df -BM --output=avail $E | tail -1); the experiment holds $(du -sm $E | cut -f1) MB"
said "done"
