#!/bin/bash
# E35 scout, third round: widths 48 and 52 back to back (the first round timed them under different loads).
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/e35_design/scout
PY=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python
U=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/build/sets/U/g1lumen_units_inner
run() {
  name=$1; th=$2; shift 2
  echo "$(date -u +%H:%M:%S) start $name load $(cut -d' ' -f1-3 /proc/loadavg)" >> $S/driver.log
  ( ulimit -v 6000000; OMP_NUM_THREADS=$th MKL_NUM_THREADS=$th OPENBLAS_NUM_THREADS=$th OCTA_EVAL_THREADS=$th nice -n 5 timeout 300 $PY -I -B $S/probe.py --name $name --threads $th --set $U "$@" > $S/out_$name.log 2>&1 )
  echo "$(date -u +%H:%M:%S) end   $name rc $? load $(cut -d' ' -f1-3 /proc/loadavg)" >> $S/driver.log
}
while pgrep -f "scout/drive2.sh" > /dev/null; do sleep 2; done
run t96_w48_c 1 --channels 48,96,192 --crop 96 --max-steps 30
run t96_w52_c 1 --channels 52,104,208 --crop 96 --max-steps 30
run t96_w48_d 1 --channels 48,96,192 --crop 96 --max-steps 30
run t96_w52_d 1 --channels 52,104,208 --crop 96 --max-steps 30
( ulimit -v 6000000; cd $S && nice -n 15 timeout 120 $PY -I -B - > $S/curve_time.txt 2>&1 <<'PYEOF'
import sys, time
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/code")
sys.dont_write_bytecode = True
import make_null_set
t = []
for i in range(4):
    t0 = time.perf_counter()
    im, labels = make_null_set.image(i, seed=987654321)   # another seed than the set's; in memory only, nothing is written
    t.append(time.perf_counter() - t0)
print("seconds per picture of random curves (4 pictures, in memory, nothing written):", [round(x, 2) for x in t], "shape", im.shape, "labels", sorted(labels))
PYEOF
)
{ echo "== $(date -u '+%Y-%m-%d %H:%M:%S') UTC after the measurements"; uptime; free -m | head -2; echo "-- processes by CPU (top 8)"; ps -eo pid,ni,pcpu,pmem,etimes,args --sort=-pcpu | head -9 | cut -c1-200; } > $S/machine_after.txt 2>&1
echo "$(date -u +%H:%M:%S) third round done" >> $S/driver.log
