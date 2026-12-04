#!/bin/bash
# Q3: the reach. The same field built with halos of 0.2 to 1.5 mm against the default 1.0 mm; what is saved compared piece by piece
# (jm_other.py: the bed and its links apart from the other beds; same_tissue.py over what is saved). Eyes and fields other than the
# builder's (his: fovea of 6001, 6003, 6007; dense field of 6001, 6002; disc field of 6001), and his one difference (6003, 0.2 mm).
source "$(dirname "${BASH_SOURCE[0]}")/qlib.sh"
LOG=$W/q3.log
P=$N/nfl2
one() { # base name, seed, side, halo, build options of the base...
  local base=$1 e=$2 side=$3 h=$4; shift 4
  local name=${base}_halo$h
  if ! have $W/reach/${name}_roles.json $W/reach/${name}_saved.json; then
    bld nfl2 $((8000 + RANDOM % 900)) $e $side $name "$@" --halo $h
    run $W/reach/${name}_roles.json jm_other.py $P/$name $P/$base $W/reach/${name}_roles.json
    run $W/reach/${name}_saved.json same_tissue.py $P/$name $P/$base $W/reach/${name}_saved.json --region saved
  fi
  drop nfl2/$name
}
# bases that are not delivered
bld nfl2 8001 6801 3.0 6801_fovea3
bld nfl2 8002 6005 3.0 6005_nasal3 --centre 1.45 0.45
bld nfl2 8003 6804 3.0 6804_nasal3 --centre 1.45 0.45
bld nfl2 8004 6802 4.5 6802_disc45 --centre 4.856176685586218 0.5843183325724446
for h in 0.2 0.4 0.6 0.8 1.5; do
  one 6003_disc45 6003 4.5 $h --centre 4.499662133820238 0.1583319890965607
  one 6802_disc45 6802 4.5 $h --centre 4.856176685586218 0.5843183325724446
  one 6002_fovea3 6002 3.0 $h
  one 6005_fovea3 6005 3.0 $h
  one 6801_fovea3 6801 3.0 $h
done
one 6003_fovea3 6003 3.0 0.2
one 6003_fovea3 6003 3.0 0.4
for h in 0.2 0.4 0.6 0.8; do
  one 6005_nasal3 6005 3.0 $h --centre 1.45 0.45
  one 6804_nasal3 6804 3.0 $h --centre 1.45 0.45
done
drop nfl2/6005_nasal3 nfl2/6804_nasal3 nfl2/6802_disc45
echo "$(date -u +%H:%M:%S) Q3 done; folder $(du -sm $J | cut -f1) MB" >> $LOG
