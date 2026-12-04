#!/bin/bash
# E35 scout: the measurements, one process at a time, each at nice 5 under a limit of memory and of time.
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/e35_design/scout
PY=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python
U=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/build/sets/U/g1lumen_units_inner
run() {
  name=$1; th=$2; shift 2
  echo "$(date -u +%H:%M:%S) start $name load $(cut -d' ' -f1-3 /proc/loadavg)" >> $S/driver.log
  ( ulimit -v 6000000; OMP_NUM_THREADS=$th MKL_NUM_THREADS=$th OPENBLAS_NUM_THREADS=$th OCTA_EVAL_THREADS=$th nice -n 5 timeout 300 $PY -I -B $S/probe.py --name $name --threads $th --set $U "$@" > $S/out_$name.log 2>&1 )
  echo "$(date -u +%H:%M:%S) end   $name rc $? load $(cut -d' ' -f1-3 /proc/loadavg)" >> $S/driver.log
}
for stage in "$@"; do
  case $stage in
    probes_small)
      run p96_w16 1 --channels 16,32,64 --crop 96 --max-steps 300 --max-seconds 240
      run p96_w32 1 --channels 32,64,128 --crop 96 --max-steps 300 --max-seconds 240 ;;
    probe_w48) run p96_w48 1 --channels 48,96,192 --crop 96 --max-steps 300 --max-seconds 240 ;;
    probe_w80) run p96_w80 1 --channels 80,160,320 --crop 96 --max-steps 300 --max-seconds 240 ;;
    t64)
      run t64_w16 1 --channels 16,32,64 --crop 64 --max-steps 45
      run t64_w32 1 --channels 32,64,128 --crop 64 --max-steps 45
      run t64_w48 1 --channels 48,96,192 --crop 64 --max-steps 45
      run t64_w80 1 --channels 80,160,320 --crop 64 --max-steps 35 ;;
    two_threads)
      run t64_w48_2thr 2 --channels 48,96,192 --crop 64 --max-steps 45
      run t96_w48_2thr 2 --channels 48,96,192 --crop 96 --max-steps 45 ;;
    w52)
      run t96_w52 1 --channels 52,104,208 --crop 96 --max-steps 30
      run t64_w52 1 --channels 52,104,208 --crop 64 --max-steps 30 ;;
    deep)
      run t96_d16 1 --channels 16,32,64,128 --crop 96 --max-steps 45
      run t64_d16 1 --channels 16,32,64,128 --crop 64 --max-steps 45 ;;
  esac
done
echo "$(date -u +%H:%M:%S) driver done ($*)" >> $S/driver.log
