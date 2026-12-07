#!/bin/bash
# The maker's side of point 3, after its table named addendum 2: every test of the
# maker's folder, then C1 to C5 on the six scans of eye 6006 in every family. One process
# at a time, nice 15, two threads. No test eye is read and no score is printed.
E=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1
H=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/followup/hold2
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
PYI="nice -n 15 /opt/vev/bin/python -B"
said() { echo "[$(date -u +%H:%M:%S)] $*" | tee -a $H/logs/maker_side.log; }
said "1 the maker's tests"
( cd $E/volumes; ulimit -v 6000000; PYTHONPATH=$E/src_octa/src timeout 1500 $PYI -m pytest -p no:cacheprovider --basetemp=$H/tmp_pytest_v -q . > $H/logs/tests_volumes.log 2>&1; echo "exit $?" >> $H/logs/tests_volumes.log )
said "$(tail -2 $H/logs/tests_volumes.log | tr '\n' ' ')"
said "2 C1 to C5 on the six scans of eye 6006 in every family"
( cd $H; ulimit -v 6000000; PYTHONPATH=$E/src_octa/src EXP3D_CACHE=$E/harness/cache_few timeout 1800 $PYI checks_eye_6006.py $H/checks_eye_6006 > $H/logs/checks_eye_6006.log 2>&1; echo "exit $?" >> $H/logs/checks_eye_6006.log )
said "$(tail -2 $H/logs/checks_eye_6006.log | tr '\n' ' ')"
rm -rf $H/tmp_pytest_v
said "done"
