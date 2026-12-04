#!/bin/bash
# Q17: what "revive" hides. The 4 mm fields about (0.5, 0) of the judging eyes 6803 and 6801, where the bed's own record says that
# it brings 5.27 and 4.31 mm of vessels of other beds onto a way: (a) which pieces lie on a way only through the bed (jw_revived.py),
# with the speed of the blood in them by judge B's solve; (b) a PROBE without the bed on the same field: the three wiring counts
# (is the pattern's own field proper clean without the bed?) and the other beds piece for piece.
source "$(dirname "${BASH_SOURCE[0]}")/qlib.sh"
LOG=$W/q17.log
P=$N/nfl2
for e in 6803 6801; do
  outs="$W/revived/${e}_m4.json $W/w/probe_no_bed0_${e}_m4.json $W/own/probe_no_bed0_${e}_m4.json $W/saved_wiring/probe_no_bed0_${e}_m4.json $W/other/${e}_m4_now_vs_no_bed0.json"
  if ! have $outs; then
    bld nfl2 $((e+17)) $e 4.0 ${e}_m4 --centre 0.5 0.0
    run $W/flow/nfl2_${e}_m4.json flow_solve.py nfl ${e}_m4 $P/${e}_m4 $W/flow/nfl2_${e}_m4.json --eye-cache $J/build/cache_shared --save-flow $W/flow/nfl2_${e}_m4_flow.npz
    run $W/revived/${e}_m4.json jw_revived.py $P/${e}_m4 $W/revived/${e}_m4.json --flow $W/flow/nfl2_${e}_m4_flow.npz
    probe0 $e 4.0 ${e}_m4 --centre 0.5 0.0
    wir probe_no_bed0_${e}_m4 $N/probe_no_bed0/${e}_m4
    run $W/other/${e}_m4_now_vs_no_bed0.json jm_other.py $P/${e}_m4 $N/probe_no_bed0/${e}_m4 $W/other/${e}_m4_now_vs_no_bed0.json
  fi
  drop nfl2/${e}_m4 probe_no_bed0/${e}_m4
  rm -f $W/flow/nfl2_${e}_m4_flow.npz
  echo "$(date -u +%H:%M:%S) Q17 eye $e done" >> $LOG
done
echo "$(date -u +%H:%M:%S) Q17 done" >> $LOG
