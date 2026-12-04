#!/bin/bash
# Q8: flow by the specification's solve (judge B's flow_solve.py, unchanged) on the mended bed of two eyes, and the ties' rows
source "$(dirname "${BASH_SOURCE[0]}")/qlib.sh"
LOG=$W/q8.log
P=$N/nfl2
for e in 6002 6007 6001 6003 6004 6005 6006 6008; do
  run $W/flow/nfl2_${e}_fovea3.json flow_solve.py nfl ${e}_fovea3 $P/${e}_fovea3 $W/flow/nfl2_${e}_fovea3.json --eye-cache $J/build/cache_shared --save-flow $W/flow/nfl2_${e}_fovea3_flow.npz
done
for e in 6001 6002 6003 6004; do run $W/ties/${e}_disc45.json jw_ties.py $P/${e}_disc45 $W/ties/${e}_disc45.json; done
echo "$(date -u +%H:%M:%S) Q8 done" >> $LOG
