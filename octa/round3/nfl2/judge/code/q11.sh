#!/bin/bash
# Q11: a PROBE with the switch revive off (a link does not land on a vessel that the other beds' removal left standing on no way,
# and no ear runs through such a vessel): are the other beds then piece for piece what they are without the bed, and does the
# dead patch of eye 6003's disc field stand dead again, as the builder says it would?
source "$(dirname "${BASH_SOURCE[0]}")/qlib.sh"
LOG=$W/q11.log
P=$N/nfl2
off() { # seed side name [--centre X Y]
  TLIMIT=900 run $N/probe_revive_off/$3.build.json jw_probe_nfl.py $J/build/nfl2/proto $1 $2 $N/probe_revive_off/$3 --nfl '{"revive": false}' "${@:4}"
}
for e in 6005 6002; do
  if ! have $W/other/probe_revive_off_${e}_fovea6_vs_no_bed0.json $W/w/probe_revive_off_${e}_fovea6.json $W/own/probe_revive_off_${e}_fovea6.json; then
    off $e 6.0 ${e}_fovea6
    probe0 $e 6.0 ${e}_fovea6
    run $W/other/probe_revive_off_${e}_fovea6_vs_no_bed0.json jm_other.py $N/probe_revive_off/${e}_fovea6 $N/probe_no_bed0/${e}_fovea6 $W/other/probe_revive_off_${e}_fovea6_vs_no_bed0.json
    run $W/w/probe_revive_off_${e}_fovea6.json jm_wiring3.py probe_revive_off_${e}_fovea6 $N/probe_revive_off/${e}_fovea6 $W/w/probe_revive_off_${e}_fovea6.json
    run $W/own/probe_revive_off_${e}_fovea6.json jw_own.py probe_revive_off_${e}_fovea6 $N/probe_revive_off/${e}_fovea6 $W/own/probe_revive_off_${e}_fovea6.json
  fi
  drop probe_revive_off/${e}_fovea6 probe_no_bed0/${e}_fovea6
done
if ! have $W/w/probe_revive_off_6003_disc45.json $W/own/probe_revive_off_6003_disc45.json $W/saved_wiring/probe_revive_off_6003_disc45.json; then
  off 6003 4.5 6003_disc45 --centre 4.499662133820238 0.1583319890965607
  wir probe_revive_off_6003_disc45 $N/probe_revive_off/6003_disc45
fi
echo "$(date -u +%H:%M:%S) Q11 done (the revive-off disc field of eye 6003 stays for a look)" >> $LOG
