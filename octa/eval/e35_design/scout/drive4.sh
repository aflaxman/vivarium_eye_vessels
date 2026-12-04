#!/bin/bash
# E35 scout, fourth round: longer runs at 64 px for the two largest widths (the short runs of the first round read high for the small network).
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/e35_design/scout
PY=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python
U=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/build/sets/U/g1lumen_units_inner
run() {
  name=$1; th=$2; shift 2
  echo "$(date -u +%H:%M:%S) start $name load $(cut -d' ' -f1-3 /proc/loadavg)" >> $S/driver.log
  ( ulimit -v 6000000; OMP_NUM_THREADS=$th MKL_NUM_THREADS=$th OPENBLAS_NUM_THREADS=$th OCTA_EVAL_THREADS=$th nice -n 5 timeout 300 $PY -I -B $S/probe.py --name $name --threads $th --set $U "$@" > $S/out_$name.log 2>&1 )
  echo "$(date -u +%H:%M:%S) end   $name rc $? load $(cut -d' ' -f1-3 /proc/loadavg)" >> $S/driver.log
}
while pgrep -f "scout/drive3.sh" > /dev/null; do sleep 2; done
run t64_w48_long 1 --channels 48,96,192 --crop 64 --max-steps 150
run t64_w80_long 1 --channels 80,160,320 --crop 64 --max-steps 100
{ echo "== $(date -u '+%Y-%m-%d %H:%M:%S') UTC after the measurements"; uptime; free -m | head -2; echo "-- processes by CPU (top 8)"; ps -eo pid,ni,pcpu,pmem,etimes,args --sort=-pcpu | head -9 | cut -c1-200; } > $S/machine_after.txt 2>&1
echo "$(date -u +%H:%M:%S) fourth round done" >> $S/driver.log
