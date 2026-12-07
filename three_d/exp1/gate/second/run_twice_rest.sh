#!/bin/bash
# The second gate, the rest of 'twice the same' (arm R0 a second time, arm 2D-V twice) and
# four short runs under a trace of every file that is opened: a training of arm N, a
# training of arm R, the thresholds of a 30-step run on eye 6006 and the search of rule 1
# on eye 6006. One process at a time, nice 15, two threads. Eyes 6001 and 6006 and tube
# field 7001 of the cache of a few volumes. Nothing here names a test eye, and no score is
# printed.
E=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1
G=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/gate/second
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
export EXP3D_CACHE=$E/harness/cache_few EXP3D_RUNS=$G/trial_runs
PYT="$E/../../octa/eval/venv/bin/python -B"
said() { echo "[$(date -u +%H:%M:%S)] $*" | tee -a $G/logs/twice.log; }
cd $E/harness
for pair in R0:b 2D-V:a 2D-V:b; do arm=${pair%%:*}; turn=${pair##*:}
  said "$arm $turn; load $(cut -d' ' -f1-3 /proc/loadavg)"
  ( ulimit -v 6000000; timeout 600 nice -n 15 $PYT $G/twice.py $arm $G/twice/${arm}_$turn >> $G/logs/twice.log 2>&1; echo "exit $?" >> $G/logs/twice.log )
done
said "trace: a training of arm N on tube field 7001 (2 steps)"
( ulimit -v 6000000; timeout 600 nice -n 15 strace -f -e trace=openat,open -o $G/trace/train_N.strace $PYT train.py N 0 --steps 2 --fields 7001 --scans 0 --out $G/trace/N_s0_2 >> $G/logs/twice.log 2>&1; echo "exit $?" >> $G/logs/twice.log )
said "trace: a training of arm R on eye 6001 (2 steps)"
( ulimit -v 6000000; timeout 600 nice -n 15 strace -f -e trace=openat,open -o $G/trace/train_R.strace $PYT train.py R 0 --steps 2 --fields 6001 --scans 0,1 --out $G/trace/R_s0_2 >> $G/logs/twice.log 2>&1; echo "exit $?" >> $G/logs/twice.log )
said "trace: thresholds of the 30-step run of arm R on eye 6006, scan 0"
cp -r $G/twice/R_a $G/trace/R_thresholds
( ulimit -v 6000000; timeout 900 nice -n 15 strace -f -e trace=openat,open -o $G/trace/threshold_R.strace $PYT evaluate.py threshold $G/trace/R_thresholds --scans 0 >> $G/logs/twice.log 2>&1; echo "exit $?" >> $G/logs/twice.log )
said "trace: the search of rule 1 on eye 6006, held scan 0"
( ulimit -v 6000000; timeout 900 nice -n 15 strace -f -e trace=openat,open -o $G/trace/rules_search.strace $PYT rules.py search --scans 0 --rules 1 >> $G/logs/twice.log 2>&1; echo "exit $?" >> $G/logs/twice.log )
said "done"
