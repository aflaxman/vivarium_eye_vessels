#!/bin/bash
# Q4: the six judging eyes that have no 6 mm field (6103, 6104, 6801 to 6804), at the macula: 3 mm at the fovea, 4 mm about (0.5, 0),
# 3 mm about (0.137, -0.291): the three wiring counts, the same tissue (3 mm and the odd field in the 4 mm field), the bed's rows; a
# PROBE without the bed for three of them and for two more development eyes; second builds under another hash seed for the bytes.
source "$(dirname "${BASH_SOURCE[0]}")/qlib.sh"
LOG=$W/q4.log
P=$N/nfl2
hs=8100
for e in 6801 6104 6803 6103 6802 6804; do
  hs=$((hs+10))
  outs="$W/w/${e}_fovea3.json $W/own/${e}_fovea3.json $W/saved_wiring/${e}_fovea3.json $W/w/${e}_m4.json $W/own/${e}_m4.json $W/saved_wiring/${e}_m4.json $W/w/${e}_odd3.json $W/own/${e}_odd3.json"
  outs="$outs $W/same/${e}_fovea3_in_m4_saved.json $W/same/${e}_fovea3_in_m4_field.json $W/same/${e}_odd3_in_m4_saved.json $W/same/${e}_odd3_in_m4_field.json $W/bed/now_${e}_fovea3.json $W/through/${e}_fovea3.json $W/bed/now_${e}_m4.json $W/m/nfl/${e}_m4.json"
  case $e in 6104|6801|6803) outs="$outs $W/other/${e}_fovea3_now_vs_no_bed0.json";; esac
  if ! have $outs; then
    bld nfl2 $hs $e 3.0 ${e}_fovea3
    bld nfl2 $((hs+1)) $e 4.0 ${e}_m4 --centre 0.5 0.0
    bld nfl2 $((hs+2)) $e 3.0 ${e}_odd3 --centre 0.137 -0.291
    wir ${e}_fovea3 $P/${e}_fovea3; wir ${e}_m4 $P/${e}_m4; wir ${e}_odd3 $P/${e}_odd3
    same ${e}_fovea3 ${e}_m4 ${e}_fovea3_in_m4
    same ${e}_odd3 ${e}_m4 ${e}_odd3_in_m4
    run $W/bed/now_${e}_fovea3.json jm_bed.py $P/${e}_fovea3 $W/bed/now_${e}_fovea3.json
    run $W/bed/now_${e}_m4.json jm_bed.py $P/${e}_m4 $W/bed/now_${e}_m4.json --window 2.0 0.0
    run $W/m/nfl/${e}_m4.json measure_net.py nfl ${e}_m4 $P/${e}_m4 $W/m/nfl/${e}_m4.json --parts nasal,strands
    run $W/through/${e}_fovea3.json jm_through.py $P/${e}_fovea3 $W/through/${e}_fovea3.json
    case $e in 6104|6801|6803)
      probe0 $e 3.0 ${e}_fovea3
      run $W/other/${e}_fovea3_now_vs_no_bed0.json jm_other.py $P/${e}_fovea3 $N/probe_no_bed0/${e}_fovea3 $W/other/${e}_fovea3_now_vs_no_bed0.json
      drop probe_no_bed0/${e}_fovea3;;
    esac
  fi
  # the same field a second time under another hash seed (the record keeps the md5 sums)
  bld nfl2 $((hs*13+7)) $e 3.0 ${e}_fovea3_h2; drop nfl2/${e}_fovea3_h2
  case $e in 6803) bld nfl2 99991 $e 4.0 ${e}_m4_h2 --centre 0.5 0.0; drop nfl2/${e}_m4_h2;; esac
  drop nfl2/${e}_m4 nfl2/${e}_odd3
  case $e in 6801) : ;; *) drop nfl2/${e}_fovea3;; esac   # 6801_fovea3 is a base of the halo builds
  echo "$(date -u +%H:%M:%S) Q4 eye $e done; folder $(du -sm $J | cut -f1) MB" >> $LOG
done
# the bed's rows on the small and the large zone eyes of Q1 (their 3 mm fields are still there), and the PROBE without the bed on two more development eyes
for e in 6101 6102 6701 6702; do
  run $W/bed/now_${e}_fovea3.json jm_bed.py $P/${e}_fovea3 $W/bed/now_${e}_fovea3.json
  bld nfl2 $((e*3+1)) $e 3.0 ${e}_fovea3_h2; drop nfl2/${e}_fovea3_h2
done
for e in 6004 6006; do
  probe0 $e 3.0 ${e}_fovea3
  run $W/other/${e}_fovea3_now_vs_no_bed0.json jm_other.py $P/${e}_fovea3 $N/probe_no_bed0/${e}_fovea3 $W/other/${e}_fovea3_now_vs_no_bed0.json
  drop probe_no_bed0/${e}_fovea3
done
drop nfl2/6101_fovea3 nfl2/6102_fovea3 nfl2/6701_fovea3 nfl2/6702_fovea3
echo "$(date -u +%H:%M:%S) Q4 done" >> $LOG
