#!/bin/bash
# Everything that follows the eight-eye run, one process after the other.
J=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging
R=$J/anatomy_code/run.sh
W=$J/anatomy_work
cd /tmp
until ! pgrep -f "anatomy_code/many.py" > /dev/null; do sleep 3; done
echo "many finished $(date -u +%H:%M:%S)"
$R $J/anatomy_code/m8b_node_tables.py > $W/m8b.log 2>&1; echo "m8b exit $? $(date -u +%H:%M:%S)"
$R $J/anatomy_code/m9b_overlap_57.py > $W/m9b.log 2>&1; echo "m9b exit $? $(date -u +%H:%M:%S)"
$R $J/anatomy_code/cycles.py > $W/cycles.log 2>&1; echo "cycles exit $? $(date -u +%H:%M:%S)"
$R $J/anatomy_code/collisions.py > $W/collisions.log 2>&1; echo "collisions exit $? $(date -u +%H:%M:%S)"
$R $J/anatomy_code/zones_many.py mesh 1 300 > $W/zones_many_mesh.log 2>&1; echo "zones mesh exit $? $(date -u +%H:%M:%S)"
$R $J/anatomy_code/zones_many.py units 1 300 > $W/zones_many_units.log 2>&1; echo "zones units exit $? $(date -u +%H:%M:%S)"
$R $J/anatomy_code/m6b_more_eyes.py > $W/m6b.log 2>&1; echo "m6b exit $? $(date -u +%H:%M:%S)"
$R $J/anatomy_code/zones_many.py growth 1 60 > $W/zones_many_growth.log 2>&1; echo "zones growth exit $? $(date -u +%H:%M:%S)"
echo "queue finished $(date -u +%H:%M:%S)"
