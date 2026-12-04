#!/bin/bash
# Q12: the reach through pieces left standing. A 3 mm field of eye 6003 whose saved edge (x = 3.6) lies just beside the dead patch of
# the superficial bed that the bed brings back onto a way (x 3.64 to 4.07, y -1.11 to -0.77), built with halos of 0.2 to 1.5 mm; what
# is saved held against the build with 1.5 mm, the bed and its links apart (jm_other.py) and all pieces (same_tissue.py).
source "$(dirname "${BASH_SOURCE[0]}")/qlib.sh"
LOG=$W/q12.log
P=$N/nfl2
bld nfl2 6601 6003 3.0 6003_patch3_halo1.5 --centre 1.7 -0.94 --halo 1.5
for h in 0.2 0.4 0.6 0.8 1.0; do
  name=6003_patch3_halo$h
  if ! have $W/reach/${name}_roles.json $W/reach/${name}_saved.json; then
    bld nfl2 $((6600 + RANDOM % 90)) 6003 3.0 $name --centre 1.7 -0.94 --halo $h
    run $W/reach/${name}_roles.json jm_other.py $P/$name $P/6003_patch3_halo1.5 $W/reach/${name}_roles.json
    run $W/reach/${name}_saved.json same_tissue.py $P/$name $P/6003_patch3_halo1.5 $W/reach/${name}_saved.json --region saved
  fi
  drop nfl2/$name
done
run $W/revived/6003_patch3_halo1.5.json jw_revived.py $P/6003_patch3_halo1.5 $W/revived/6003_patch3_halo1.5.json
drop nfl2/6003_patch3_halo1.5
echo "$(date -u +%H:%M:%S) Q12 done" >> $LOG
