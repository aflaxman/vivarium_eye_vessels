#!/bin/bash
# the ladder rows of mine on round 1's bed (the delivered refined prototype), the first rebuild (its delivered networks) and the
# mended bed (delivered bytes), eyes 6001 to 6008, 3 mm; my count of ways on round 1's bed and the first rebuild too
source "$(dirname "${BASH_SOURCE[0]}")/qlib.sh"
LOG=$W/qlad.log
R3=$(dirname $(dirname $J))
for e in 6001 6002 6003 6004 6005 6006 6007 6008; do
  run $W/ladder/mended_$e.json jw_ladder.py $N/nfl2/${e}_fovea3 $W/ladder/mended_$e.json
  run $W/ladder/first_$e.json jw_ladder.py $R3/nfl/build/networks/eye${e}_3mm_fovea $W/ladder/first_$e.json
  run $W/ladder/r1_$e.json jw_ladder.py $R3/combined/networks/eye${e}_3mm_fovea $W/ladder/r1_$e.json
  run $W/own/first_${e}_fovea3.json jw_own.py first_${e}_fovea3 $R3/nfl/build/networks/eye${e}_3mm_fovea $W/own/first_${e}_fovea3.json
  run $W/own/r1_${e}_fovea3.json jw_own.py r1_${e}_fovea3 $R3/combined/networks/eye${e}_3mm_fovea $W/own/r1_${e}_fovea3.json
done
echo "$(date -u +%H:%M:%S) qlad done" >> $LOG
