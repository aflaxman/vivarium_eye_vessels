#!/bin/bash
# The tests of the harness that load PyTorch (networks, training loop, thresholds), on the
# cache of a few volumes. Nice 15, two threads; no test eye is read and no score is printed.
E=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1
H=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/followup/hold2
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
cd $E/harness
date -u > $H/logs/torch_tests.log
( ulimit -v 6000000; timeout 1800 nice -n 15 $E/../../octa/eval/venv/bin/python -B run_torch_tests.py >> $H/logs/torch_tests.log 2>&1; echo "exit $?" >> $H/logs/torch_tests.log )
date -u >> $H/logs/torch_tests.log
