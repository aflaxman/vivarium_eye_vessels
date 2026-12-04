#!/bin/bash
# Q10: a PROBE of the text: the two places where the amended text says another thing than the code (1.8 item 5: the lumen of a tie
# against a join; 1.10 item 3: the order of the ears through a node), built as the text has them. Do the networks differ?
source "$(dirname "${BASH_SOURCE[0]}")/qlib.sh"
LOG=$W/q10.log
P=$N/nfl2
bld probe_text 501 6001 3.0 6001_fovea3
bld probe_text 502 6002 3.0 6002_fovea3
bld probe_text 503 6001 4.5 6001_disc45 --centre 4.379850336481855 0.5168442525091866
bld probe_text 504 6002 4.5 6002_disc45 --centre 4.583872236645949 0.6728996794113589
for n in 6001_fovea3 6002_fovea3 6001_disc45 6002_disc45; do
  run $W/other/probe_text_$n.json jm_other.py $N/probe_text/$n $P/$n $W/other/probe_text_$n.json
done
drop probe_text/6001_fovea3 probe_text/6002_fovea3 probe_text/6001_disc45 probe_text/6002_disc45
# the ties of the judging eyes' heads (their disc fields are built again; the same bytes as in Q2 by their records)
while read -r e dx dy; do
  if ! have $W/ties/${e}_disc45.json $W/tips/${e}_disc45.json; then
    bld nfl2 $((e+5)) $e 4.5 ${e}_disc45 --centre $dx $dy
    run $W/ties/${e}_disc45.json jw_ties.py $P/${e}_disc45 $W/ties/${e}_disc45.json
    run $W/tips/${e}_disc45.json jw_tips.py $P/${e}_disc45 $W/tips/${e}_disc45.json
  fi
  drop nfl2/${e}_disc45
done <<'LIST'
6801 4.251363907984133 1.005047478691801
6802 4.856176685586218 0.5843183325724446
6803 4.20386315325753 0.5450879434632372
6804 4.508076800089901 0.6321518686872
LIST
# the two pieces of the deep bed that carry another lumen in the 3 mm field on the head of eye 6003 against its disc field: are they
# there without the bed of the nerve fibre layer too? (a PROBE: both fields without the bed)
if ! have $W/same/probe_no_bed0_6003_hs3_in_disc45_saved.json; then
  probe0 6003 4.5 6003_disc45 --centre 4.499662133820238 0.1583319890965607
  probe0 6003 3.0 6003_hs3 --centre 4.999662133820238 -0.2416680109034393
  run $W/same/probe_no_bed0_6003_hs3_in_disc45_saved.json same_tissue.py $N/probe_no_bed0/6003_hs3 $N/probe_no_bed0/6003_disc45 $W/same/probe_no_bed0_6003_hs3_in_disc45_saved.json --region saved
fi
drop probe_no_bed0/6003_disc45 probe_no_bed0/6003_hs3
for e in 6001 6002 6003 6004; do run $W/tips/${e}_disc45.json jw_tips.py $P/${e}_disc45 $W/tips/${e}_disc45.json; done
echo "$(date -u +%H:%M:%S) Q10 done" >> $LOG
