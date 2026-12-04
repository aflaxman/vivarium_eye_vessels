#!/bin/bash
# Third queue of the verification (one process at a time, one thread), after the second:
#  G  the eight filter records made again by the code as it stands (filters.py was written last at 04:38, after the
#     records of 03:43 to 04:06), in a fresh shadow copy without them; resumable (run_all.py skips what has a record)
#  H  the calibration of the null set once more (make_null_set.py --calibrate; prints MEAN_CURVES, writes nothing)
E=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval
V="$E/verify"; PY="$E/venv/bin/python"; M="$PY -I $V/measured.py"
export OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir -p "$V/out/queue3"; L="$V/out/queue3"
cd /
while pgrep -f "verify/queue2.sh" > /dev/null; do sleep 5; done
echo "== $(date +%H:%M:%S) G: filter records by the present code (load $(cut -d' ' -f1 /proc/loadavg))"
if [ ! -d "$V/shadow3" ]; then
  "$V/make_shadow.sh" shadow3 > /dev/null
  rm -f "$V"/shadow3/eval/runs/filter__*.json
fi
OCTA_EVAL_ROOT="$V/shadow3" $M "$L/G_filters.log" $PY -I "$E/code/run_all.py" --only filters --budget-hours 1
echo "== $(date +%H:%M:%S) H: calibration of the null set again"
$M "$L/H_calibrate.log" $PY -I "$E/code/make_null_set.py" --calibrate
tail -2 "$L/H_calibrate.log"
echo "== $(date +%H:%M:%S) end of queue 3 (load $(cut -d' ' -f1 /proc/loadavg))"
