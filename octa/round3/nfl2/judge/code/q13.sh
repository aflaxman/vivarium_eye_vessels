#!/bin/bash
# Q13: the nerve head of two judging eyes with the FIRST REBUILD's code (build/nfl1/proto, the first judge's byte copy), for the column
# "first rebuild" of the head rows on eyes that nobody built there: the amount beyond the margin and the spacing.
source "$(dirname "${BASH_SOURCE[0]}")/qlib.sh"
LOG=$W/q13.log
while read -r e dx dy; do
  if ! have $W/head/first_${e}_disc45.json $W/w/first_${e}_disc45.json; then
    bld nfl1 $((e+9)) $e 4.5 ${e}_disc45 --centre $dx $dy
    PROTO=nfl1 run $W/head/first_${e}_disc45.json jm_head.py $N/nfl1/${e}_disc45 $W/head/first_${e}_disc45.json
    run $W/w/first_${e}_disc45.json jm_wiring3.py first_${e}_disc45 $N/nfl1/${e}_disc45 $W/w/first_${e}_disc45.json
  fi
  drop nfl1/${e}_disc45
done <<'LIST'
6802 4.856176685586218 0.5843183325724446
6803 4.20386315325753 0.5450879434632372
LIST
echo "$(date -u +%H:%M:%S) Q13 done" >> $LOG
