#!/bin/bash
# The WHOLE U set built a second time (root U2), after the after-queue has ended; then every file of the 24 eyes
# against root U, byte for byte (tt_check_sets.py twice). One process at a time, nice 15.
#   setsid nohup code/tt_u2_all.sh >> work/logs/u2_all.out 2>&1 < /dev/null &
T=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/build
while pgrep -f "code/tt_after_queue.sh" > /dev/null; do sleep 5; done
SEEDS="6501 6502 6503 6504 6505 6506 6507 6508 6509 6510 6511 6512 6513 6514 6515 6516 6517 6518 6519 6520 6521 6522 6523 6524"
SEEDS="$SEEDS" ROOTS=U2 $T/code/tt_build_queue.sh
while [ -f $T/work/PAUSE ]; do sleep 2; done
nice -n 15 /opt/vev/bin/python -I -B $T/code/tt_check_sets.py twice $SEEDS >> $T/work/logs/checks.log 2>&1
echo "$(date -u +%H:%M:%S) the whole U set built twice: differing comparisons: $? (work/built_twice.json)" | tee -a $T/work/logs/after_queue.log
