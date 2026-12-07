#!/bin/sh
# Every test of the harness, run by the reader from the harness's own folder (nothing is
# written there: the temporary folders of pytest lie under followup/reader), then the two
# scorers on the cached scans of eyes 6001 to 6006, the queue's dry run, the self-test,
# and the tests that load PyTorch. One process at a time, nice 15, two threads.
E=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1
R=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/followup/reader
export OMP_NUM_THREADS=2 PYTHONPATH=$E/src_octa/src
cd $E/harness || exit 1
L=$R/logs/tests_harness.log
date -u > $L; df -BM --output=avail $E | tail -1 >> $L
( ulimit -v 6000000; timeout 600 nice -n 15 /opt/vev/bin/python -B -m pytest -p no:cacheprovider -q --basetemp=$R/pytest_tmp_harness . ) >> $L 2>&1; echo "exit $?" >> $L; date -u >> $L
L=$R/logs/selftest.log
date -u > $L
( ulimit -v 6000000; timeout 300 nice -n 15 /opt/vev/bin/python -B selftest.py ) >> $L 2>&1; echo "exit $?" >> $L; date -u >> $L
L=$R/logs/two_scorers.log
date -u > $L
( ulimit -v 6000000; EXP3D_CACHE=$E/harness/cache_few timeout 600 nice -n 15 /opt/vev/bin/python -B $R/two_scorers_by_the_reader.py $R/two_scorers_by_the_reader.json ) >> $L 2>&1; echo "exit $?" >> $L; date -u >> $L
L=$R/logs/queue_dry_run.log
date -u > $L
( ulimit -v 6000000; timeout 120 nice -n 15 /opt/vev/bin/python -B run_queue.py --dry-run ) > $R/queue_dry_run_by_the_reader.txt 2>> $L; echo "exit $?" >> $L; date -u >> $L
L=$R/logs/tests_torch.log
date -u > $L
( ulimit -v 12000000; timeout 900 nice -n 15 /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python -B run_torch_tests.py ) >> $L 2>&1; echo "exit $?" >> $L; date -u >> $L
