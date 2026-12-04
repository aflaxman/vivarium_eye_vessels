#!/bin/bash
# Q19: the two comparisons of Q11 that failed (the PROBE without the bed had its record and no tables any more, so it was not built
# again, and the wrapper wrote "exit 0" for a step that had failed: both mended in qlib.sh): the 6 mm fields of eyes 6005 and 6002
# with revive off against the PROBE without the bed.
source "$(dirname "${BASH_SOURCE[0]}")/qlib.sh"
LOG=$W/q19.log
off() { TLIMIT=900 run $N/probe_revive_off/$3.build.json jw_probe_nfl.py $J/build/nfl2/proto $1 $2 $N/probe_revive_off/$3 --nfl '{"revive": false}' "${@:4}"; }
for e in 6005 6002; do
  if ! have $W/other/probe_revive_off_${e}_fovea6_vs_no_bed0.json; then
    if [ ! -f $N/probe_revive_off/${e}_fovea6_segments.parquet ]; then mv $N/probe_revive_off/${e}_fovea6.build.json $N/probe_revive_off/${e}_fovea6.build_first.json 2>/dev/null; off $e 6.0 ${e}_fovea6; fi
    probe0 $e 6.0 ${e}_fovea6
    run $W/other/probe_revive_off_${e}_fovea6_vs_no_bed0.json jm_other.py $N/probe_revive_off/${e}_fovea6 $N/probe_no_bed0/${e}_fovea6 $W/other/probe_revive_off_${e}_fovea6_vs_no_bed0.json
  fi
  drop probe_revive_off/${e}_fovea6 probe_no_bed0/${e}_fovea6
done
echo "$(date -u +%H:%M:%S) Q19 done" >> $LOG
