#!/bin/bash
# Q15: the lane beside drawn vessels (the first judge's jm_lane.py, unchanged) on the delivered 6 mm fields of eyes 6001 and 6005,
# which the builder did not measure again: density of the bed and of its links in bands from the wall of drawn vessels.
source "$(dirname "${BASH_SOURCE[0]}")/qlib.sh"
LOG=$W/q15.log
for e in 6001 6005; do run $W/lane/now_${e}_fovea6.json jm_lane.py $N/nfl2/${e}_fovea6 $W/lane/now_${e}_fovea6.json; done
echo "$(date -u +%H:%M:%S) Q15 done" >> $LOG
