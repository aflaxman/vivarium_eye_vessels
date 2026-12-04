#!/bin/bash
# Q1: the twelve eyes of the first judge at 6 mm: wiring (three counts), the same tissue (3 mm in 6 mm; an odd field or the dense
# nasal field in 6 mm), the PROBE without the bed for four of them. Everything built is dropped when its block is measured.
source "$(dirname "${BASH_SOURCE[0]}")/qlib.sh"
LOG=$W/q1.log
hs=7000
for e in 6005 6701 6003 6002 6001 6004 6006 6007 6008 6101 6102 6702; do
  hs=$((hs+10))
  P=$N/nfl2
  outs="$W/w/${e}_fovea3.json $W/own/${e}_fovea3.json $W/saved_wiring/${e}_fovea3.json $W/w/${e}_fovea6.json $W/own/${e}_fovea6.json $W/saved_wiring/${e}_fovea6.json $W/same/${e}_fovea3_in_fovea6_saved.json $W/same/${e}_fovea3_in_fovea6_field.json $W/through/${e}_fovea6.json"
  case $e in
    6002|6004|6006|6008|6102|6702) second=odd3; opts="--centre 0.137 -0.291";;
    *) second=nasal3; opts="--centre 1.45 0.45";;
  esac
  outs="$outs $W/w/${e}_$second.json $W/own/${e}_$second.json $W/same/${e}_${second}_in_fovea6_saved.json $W/same/${e}_${second}_in_fovea6_field.json"
  case $e in 6005|6701|6002|6102) outs="$outs $W/other/${e}_fovea6_now_vs_no_bed0.json $W/own/probe_no_bed0_${e}_fovea6.json $W/w/probe_no_bed0_${e}_fovea6.json";; esac
  if ! have $outs; then
    bld nfl2 $hs $e 3.0 ${e}_fovea3
    bld nfl2 $((hs+1)) $e 6.0 ${e}_fovea6
    bld nfl2 $((hs+2)) $e 3.0 ${e}_$second $opts
    wir ${e}_fovea3 $P/${e}_fovea3
    wir ${e}_fovea6 $P/${e}_fovea6
    wir ${e}_$second $P/${e}_$second
    same ${e}_fovea3 ${e}_fovea6 ${e}_fovea3_in_fovea6
    same ${e}_$second ${e}_fovea6 ${e}_${second}_in_fovea6
    run $W/through/${e}_fovea6.json jm_through.py $P/${e}_fovea6 $W/through/${e}_fovea6.json
    case $e in 6005|6701|6002|6102)
      probe0 $e 6.0 ${e}_fovea6
      run $W/other/${e}_fovea6_now_vs_no_bed0.json jm_other.py $P/${e}_fovea6 $N/probe_no_bed0/${e}_fovea6 $W/other/${e}_fovea6_now_vs_no_bed0.json
      run $W/own/probe_no_bed0_${e}_fovea6.json jw_own.py probe_no_bed0_${e}_fovea6 $N/probe_no_bed0/${e}_fovea6 $W/own/probe_no_bed0_${e}_fovea6.json
      run $W/w/probe_no_bed0_${e}_fovea6.json jm_wiring3.py probe_no_bed0_${e}_fovea6 $N/probe_no_bed0/${e}_fovea6 $W/w/probe_no_bed0_${e}_fovea6.json
      drop probe_no_bed0/${e}_fovea6;;
    esac
  fi
  drop nfl2/${e}_fovea6 nfl2/${e}_$second
  echo "$(date -u +%H:%M:%S) Q1 eye $e done; folder $(du -sm $J | cut -f1) MB" >> $LOG
done
echo "$(date -u +%H:%M:%S) Q1 done" >> $LOG
