#!/bin/bash
# The first chain of the verification: one process at a time, each skipped when its result exists.
# 1. every eye: pinned engine (digest), patched copy at the defaults, patched copy with the best variant,
#    and the best variant again in another process with another PYTHONHASHSEED;
# 2. the package's report on the seeds 101 to 108, unchanged and best variant.
V=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/engine_verify
cd $V
say() { echo "$(date -u +%H:%M:%S) $*" >> work/chain1.log; }
say "chain1 starts (pid $$)"
for eye in 11c 11 103 2001 6001 6003 7009 7008 204c 68c 6002 0 11c_cut 6004 6005 6006 6007 6008; do
  ./pyp.sh code/grow_one.py $eye pin_base >> work/grow.log 2>&1 || say "FAILED $eye pin_base"
  PYTHONHASHSEED=0 ./pyv.sh code/grow_one.py $eye base >> work/grow.log 2>&1 || say "FAILED $eye base"
  PYTHONHASHSEED=101 ./pyv.sh code/grow_one.py $eye best >> work/grow.log 2>&1 || say "FAILED $eye best"
  case $eye in 600[4-8]) ;; *)
    PYTHONHASHSEED=20261203 ./pyv.sh code/grow_one.py $eye best_plain >> work/grow.log 2>&1 || say "FAILED $eye best_plain";;
  esac
  say "eye $eye done"
done
say "eyes done"
for name in base best; do
  if [ ! -f work/reports/$name/report.json ]; then
    say "report $name starts"
    ./pyv.sh -m vivarium_eye_vessels.vnv.report specs/$name.yaml --seeds 101,102,103,104,105,106,107,108 --output-dir work/reports/$name > work/report_$name.log 2>&1 || say "FAILED report $name"
    say "report $name ended"
  fi
done
say "chain1 ended"
