#!/bin/bash
# Second queue: what was added while the first ran. One process after the other.
J=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging
R=$J/anatomy_code/run.sh
W=$J/anatomy_work
cd /tmp
until grep -q "queue finished" $W/queue.log; do sleep 3; done
$R $J/anatomy_code/bare_twigs.py > $W/bare_twigs.log 2>&1; echo "bare twigs exit $? $(date -u +%H:%M:%S)"
$R $J/anatomy_code/speed_ratio_by_label.py > $W/speed_ratio.log 2>&1; echo "speed ratio exit $? $(date -u +%H:%M:%S)"
$R $J/anatomy_code/collisions.py disc_57 temporal_2001 > $W/collisions_2.log 2>&1; echo "collisions disc and temporal exit $? $(date -u +%H:%M:%S)"
echo "queue2 finished $(date -u +%H:%M:%S)"
