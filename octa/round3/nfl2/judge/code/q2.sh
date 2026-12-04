#!/bin/bash
# Q2: the nerve head. Disc fields of eyes 6001 to 6004 (delivered bytes) and of 6801 to 6804 (nobody has built there): wiring (three
# counts), the head rows, lumens in space. Fields that cut the head (a 3 mm field moved on the head, two whose edge cuts it) against a
# 6 mm field beside the head and the disc field: the same tissue and the wiring. A PROBE without the bed for two; two second builds
# under another hash seed.
source "$(dirname "${BASH_SOURCE[0]}")/qlib.sh"
LOG=$W/q2.log
P=$N/nfl2
add() { /opt/vev/bin/python -c "print(repr($1 + ($2)))"; }
hs=7400
while read -r e dx dy full; do
  hs=$((hs+10))
  outs="$W/w/${e}_disc45.json $W/own/${e}_disc45.json $W/saved_wiring/${e}_disc45.json $W/head/${e}_disc45.json $W/through/${e}_disc45.json"
  if [ "$full" = full ]; then
    for f in hs3 hca3 hcb3; do outs="$outs $W/w/${e}_$f.json $W/own/${e}_$f.json $W/same/${e}_${f}_in_beside6_saved.json $W/same/${e}_${f}_in_beside6_field.json"; done
    outs="$outs $W/same/${e}_hs3_in_disc45_saved.json $W/same/${e}_hs3_in_disc45_field.json $W/w/${e}_beside6.json $W/own/${e}_beside6.json $W/saved_wiring/${e}_beside6.json"
  fi
  if [ "$full" = hs ]; then outs="$outs $W/same/${e}_hs3_in_disc45_saved.json $W/same/${e}_hs3_in_disc45_field.json $W/w/${e}_hs3.json $W/own/${e}_hs3.json"; fi
  case $e in 6002|6802) outs="$outs $W/other/${e}_disc45_now_vs_no_bed0.json";; esac
  if ! have $outs; then
    bld nfl2 $hs $e 4.5 ${e}_disc45 --centre $dx $dy
    wir ${e}_disc45 $P/${e}_disc45
    PROTO=nfl2 run $W/head/${e}_disc45.json jm_head.py $P/${e}_disc45 $W/head/${e}_disc45.json
    run $W/through/${e}_disc45.json jm_through.py $P/${e}_disc45 $W/through/${e}_disc45.json
    if [ "$full" = full ] || [ "$full" = hs ]; then
      bld nfl2 $((hs+1)) $e 3.0 ${e}_hs3 --centre $(add $dx 0.5) $(add $dy -0.4)
      wir ${e}_hs3 $P/${e}_hs3
      same ${e}_hs3 ${e}_disc45 ${e}_hs3_in_disc45
    fi
    if [ "$full" = full ]; then
      bld nfl2 $((hs+2)) $e 6.0 ${e}_beside6 --centre $(add $dx -1.0) $dy
      bld nfl2 $((hs+3)) $e 3.0 ${e}_hca3 --centre $(add $dx -1.7) $(add $dy 0.3)
      bld nfl2 $((hs+4)) $e 3.0 ${e}_hcb3 --centre $(add $dx 0.4) $(add $dy 1.2)
      wir ${e}_beside6 $P/${e}_beside6
      for f in hs3 hca3 hcb3; do
        [ $f = hs3 ] || wir ${e}_$f $P/${e}_$f
        same ${e}_$f ${e}_beside6 ${e}_${f}_in_beside6
      done
    fi
    case $e in 6002|6802)
      probe0 $e 4.5 ${e}_disc45 --centre $dx $dy
      run $W/other/${e}_disc45_now_vs_no_bed0.json jm_other.py $P/${e}_disc45 $N/probe_no_bed0/${e}_disc45 $W/other/${e}_disc45_now_vs_no_bed0.json
      drop probe_no_bed0/${e}_disc45;;
    esac
  fi
  # second builds under another hash seed (the record keeps the md5 sums; the tables go at once)
  case $e in
    6802) bld nfl2 31337 $e 4.5 ${e}_disc45_h2 --centre $dx $dy; drop nfl2/${e}_disc45_h2;;
    6803) bld nfl2 271828 $e 3.0 ${e}_hca3_h2 --centre $(add $dx -1.7) $(add $dy 0.3); drop nfl2/${e}_hca3_h2;;
  esac
  case $e in 6003|6802) : ;; *) drop nfl2/${e}_disc45;; esac    # the disc fields of 6003 and 6802 are the base of the halo builds (Q3)
  drop nfl2/${e}_hs3 nfl2/${e}_hca3 nfl2/${e}_hcb3 nfl2/${e}_beside6
  echo "$(date -u +%H:%M:%S) Q2 eye $e done; folder $(du -sm $J | cut -f1) MB" >> $LOG
done <<'LIST'
6003 4.499662133820238 0.1583319890965607 hs
6801 4.251363907984133 1.005047478691801 full
6802 4.856176685586218 0.5843183325724446 full
6002 4.583872236645949 0.6728996794113589 full
6803 4.20386315325753 0.5450879434632372 full
6804 4.508076800089901 0.6321518686872 full
6001 4.379850336481855 0.5168442525091866 none
6004 5.151671635863851 1.02 full
LIST
echo "$(date -u +%H:%M:%S) Q2 done" >> $LOG
