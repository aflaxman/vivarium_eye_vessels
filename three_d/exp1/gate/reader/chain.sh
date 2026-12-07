#!/bin/bash
# The reader's runs, one after another, never two at a time.
EXP=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1
H=$EXP/harness
R=$EXP/gate/reader
PY=$EXP/../../octa/eval/venv/bin/python
IPY=/opt/vev/bin/python
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
cd $H
stamp() { echo "== $1 $(date -u +%Y-%m-%dT%H:%M:%SZ) load $(cut -d' ' -f1-3 /proc/loadavg)"; }
stamp "selftest start"
( ulimit -v 6000000; timeout 300 nice -n 15 $PY -B selftest.py ) > $R/selftest.log 2>&1; echo "exit $?" >> $R/selftest.log
stamp "twice a start"
( ulimit -v 6000000; EXP3D_CACHE=$H/cache_few EXP3D_OPENED=$R/opened_twice_a.json timeout 600 nice -n 15 $PY -B $R/twice.py $R/twice_a R ) > $R/twice_a.log 2>&1; echo "exit $?" >> $R/twice_a.log
stamp "twice b start"
( ulimit -v 6000000; EXP3D_CACHE=$H/cache_few EXP3D_OPENED=$R/opened_twice_b.json timeout 600 nice -n 15 $PY -B $R/twice.py $R/twice_b R ) > $R/twice_b.log 2>&1; echo "exit $?" >> $R/twice_b.log
stamp "pytest start"
( ulimit -v 6000000; PYTHONPATH=$EXP/src_octa/src timeout 900 nice -n 15 $IPY -B -m pytest -p no:cacheprovider -q . ) > $R/pytest_harness.log 2>&1; echo "exit $?" >> $R/pytest_harness.log
stamp "torch tests start"
( ulimit -v 6000000; timeout 600 nice -n 15 $PY -B run_torch_tests.py ) > $R/torch_tests.log 2>&1; echo "exit $?" >> $R/torch_tests.log
stamp "gate few under strace start"
( ulimit -v 6000000; timeout 1200 nice -n 15 strace -f -e trace=open,openat -o $R/strace_gate_few.txt $PY -B gate.py --few ) > $R/gate_few_under_strace.log 2>&1; echo "exit $?" >> $R/gate_few_under_strace.log
stamp "chain end"
