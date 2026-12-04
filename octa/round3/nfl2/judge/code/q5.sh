#!/bin/bash
# Q5: the rows of the bed on the eight development eyes: the 3 mm fields (delivered bytes) and the 4 mm fields about (0.5, 0), which
# hold the window at 2 mm nasal. Judge B's measure_net.py unchanged; the first judge's jm_bed, jm_ends, jm_through; the same tissue
# of the 3 mm field in the 4 mm field; the three wiring counts on the 4 mm field.
source "$(dirname "${BASH_SOURCE[0]}")/qlib.sh"
LOG=$W/q5.log
P=$N/nfl2
hs=7800
for e in 6001 6002 6003 6004 6005 6006 6007 6008; do
  hs=$((hs+7))
  run $W/bed/now_${e}_fovea3.json jm_bed.py $P/${e}_fovea3 $W/bed/now_${e}_fovea3.json
  run $W/ends/now_${e}_fovea3.json jm_ends.py $P/${e}_fovea3 $W/ends/now_${e}_fovea3.json
  run $W/through/${e}_fovea3.json jm_through.py $P/${e}_fovea3 $W/through/${e}_fovea3.json
  outs="$W/m/nfl/${e}_m4.json $W/bed/now_${e}_m4.json $W/same/${e}_fovea3_in_m4_saved.json $W/same/${e}_fovea3_in_m4_field.json $W/w/${e}_m4.json $W/own/${e}_m4.json $W/saved_wiring/${e}_m4.json"
  if ! have $outs; then
    bld nfl2 $hs $e 4.0 ${e}_m4 --centre 0.5 0.0
    run $W/m/nfl/${e}_m4.json measure_net.py nfl ${e}_m4 $P/${e}_m4 $W/m/nfl/${e}_m4.json --parts nasal,strands
    run $W/bed/now_${e}_m4.json jm_bed.py $P/${e}_m4 $W/bed/now_${e}_m4.json --window 2.0 0.0
    same ${e}_fovea3 ${e}_m4 ${e}_fovea3_in_m4
    wir ${e}_m4 $P/${e}_m4
  fi
  drop nfl2/${e}_m4
  echo "$(date -u +%H:%M:%S) Q5 eye $e window done; folder $(du -sm $J | cut -f1) MB" >> $LOG
done
for e in 6001 6002 6003 6004 6005 6006 6007 6008; do
  run $W/m/nfl/${e}_fovea3.json measure_net.py nfl ${e}_fovea3 $P/${e}_fovea3 $W/m/nfl/${e}_fovea3.json --parts basic,strands,wiring
  echo "$(date -u +%H:%M:%S) Q5 eye $e 3 mm rows done" >> $LOG
done
PROTO=nfl2 run $W/expect/expect_8.json jm_expect.py $W/expect/expect_8.json 6001 6002 6003 6004 6005 6006 6007 6008
echo "$(date -u +%H:%M:%S) Q5 done" >> $LOG
