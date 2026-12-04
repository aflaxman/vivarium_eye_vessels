#!/bin/bash
# What follows the build queue, one process at a time, nice 15, every step logged; a step whose result exists is skipped.
#   setsid nohup code/tt_after_queue.sh >> work/logs/after_queue.out 2>&1 < /dev/null &
# It waits for the build queue to end. Steps: (1) the pinned engine's whole runs of four of the eyes and the comparison
# of their digests with the U eyes; (2) the field far from the fovea of eye 6501 under U, S, B*; (3) three eyes of the U
# set built a second time (root U2) and compared byte for byte; (4) meta.json of the twelve sets and the label
# statistics; (5) the grader stage's check of the sets, root by root; (6) the harness's check without PyTorch;
# (7) the check that the roots differ in the trees and in nothing else; (8) the sheets. The picture measures are made AFTER the
# addendum is fixed (code/tt_pictures.py), not here.
T=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/build
BB=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/build
H=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/harness
EVALPY=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 SDL_VIDEODRIVER=dummy
LOG=$T/work/logs/after_queue.log
say() { echo "$(date -u +%H:%M:%S) $*" | tee -a $LOG; }
gate() { while [ -f $T/work/PAUSE ]; do sleep 2; done; }
PYV="nice -n 15 /opt/vev/bin/python -I -B"
while pgrep -f "code/tt_build_queue.sh" > /dev/null; do sleep 5; done
say "after-queue started"
PIN="6501 6508 6516 6524"
for s in $PIN; do [ -f $T/work/digests/${s}__pin.json ] || { gate; $BB/pyp.sh -B $T/code/tt_pin_digest.py $s >> $T/work/logs/pin.log 2>&1; }; done
gate; $BB/py.sh -B $T/code/tt_pin_digest.py compare $PIN >> $T/work/logs/pin.log 2>&1; say "pinned engine against U ($PIN): exit $? (work/logs/pin.log)"
FS=6501
if [ ! -f $T/work/far_compare_$FS.json ]; then
  gate; $BB/py.sh -B $T/code/tt_eyes.py $FS farU farS farBs >> $T/work/logs/far.log 2>&1
  gate; $BB/py.sh -B $T/code/tt_far.py find $FS >> $T/work/logs/far.log 2>&1
  CX=$(sed -n '/"chosen"/,$p' $T/work/far_find_$FS.json | grep -oE '\-?[0-9]+\.[0-9]+' | sed -n 1p); CY=$(sed -n '/"chosen"/,$p' $T/work/far_find_$FS.json | grep -oE '\-?[0-9]+\.[0-9]+' | sed -n 2p)
  if [ -n "$CX" ] && [ -n "$CY" ]; then
    for r in farU farS farBs; do gate; $BB/py.sh -B $T/code/tt_network.py $r $FS --far $CX $CY >> $T/work/logs/far.log 2>&1; done
    gate; $BB/py.sh -B $T/code/tt_far.py compare $FS >> $T/work/logs/far.log 2>&1; say "far field of eye $FS at ($CX, $CY): exit $? (work/far_compare_$FS.json)"
  else
    say "far field of eye $FS: NO centre of the list has the same trees under the three roots (work/far_find_$FS.json)"
  fi
  rm -f $T/work/networks/far*/units/e${FS}_far* $T/work/eyes/far*/eye$FS.pkl
fi
TW="6503 6512 6524"
if [ ! -f $T/work/built_twice.json ]; then
  SEEDS="$TW" ROOTS=U2 $T/code/tt_build_queue.sh >> $T/work/logs/build_queue.out 2>&1
  gate; $PYV $T/code/tt_check_sets.py twice $TW >> $T/work/logs/checks.log 2>&1; say "U built twice ($TW): differing comparisons: $? (work/built_twice.json)"
fi
gate; $PYV $T/code/tt_finish_sets.py >> $T/work/logs/finish.log 2>&1; say "meta.json of the sets: exit $? (work/logs/finish.log)"
for r in U S Bs; do gate; $PYV $T/code/tt_check_sets.py grader $r >> $T/work/logs/checks.log 2>&1; say "the grader stage's check of the sets of $r: sets with a fault: $?"; done
gate; nice -n 15 $EVALPY -I -B $T/code/tt_harness_check.py $T/sets/U/g1lumen_units_inner $T/sets/U/g1_units_svc $T/sets/U/g1s_units_svc $T/sets/U/g1_units_dvc $T/sets/S/g1lumen_units_inner $T/sets/S/g1_units_svc $T/sets/S/g1s_units_svc $T/sets/S/g1_units_dvc $T/sets/Bs/g1lumen_units_inner $T/sets/Bs/g1_units_svc $T/sets/Bs/g1s_units_svc $T/sets/Bs/g1_units_dvc >> $T/work/logs/checks.log 2>&1; say "the harness's check (its own functions, no PyTorch): sets that fail: $?"
gate; $PYV $T/code/tt_check_sets.py same >> $T/work/logs/checks.log 2>&1; say "the roots differ in the trees and in nothing else: checks that do not hold: $?"
gate; $PYV $T/code/tt_sheets.py >> $T/work/logs/sheets.log 2>&1; say "sheets: exit $?"
say "after-queue ended"
