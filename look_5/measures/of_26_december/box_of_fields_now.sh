#!/bin/bash
# box_of_fields.sh OUT: whether a field saves the same tissue whatever its box is, as docs/model.md, 12.15, says of twelve
# fields and six overlaps; half an hour. Twelve fields of 1 to 2 mm of the eyes 12 and 2003 with halos of 1.5 and 2.0 mm (at the
# fovea, beside it, on the nerve head, at the edges of the fine mesh), whether each is a whole network, and six pairs of fields that
# overlap, of the eyes 12, 2001, 2003 and 2005. At the end the lines that count: "alone" is to be 0 in every one.
W=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/larger/work/d
: > $1
bash $W/../run_now.sh wt $W/reader/places_of_fields.py 12 1.5 2.0 0.6137,-0.4051,1.5 -9.4,0,1 0,7.2,1 4.5,0.4,2 -6.5,5.0,1 0,0,1.5 >> $1 2>&1
bash $W/../run_now.sh wt $W/reader/places_of_fields.py 2003 1.5 2.0 -2.4,1.7,1.5 4.6,0.4,2 0,0,1.5 -9.3,0.5,1 0,-7.2,1 8.8,-3.0,1 >> $1 2>&1
bash $W/../run_now.sh wt $W/reader/overlap_more.py >> $1 2>&1
bash $W/../run_now.sh wt $W/reader/overlap.py >> $1 2>&1
echo "END $(date -u +%H:%M)" >> $1
echo "--- the lines that count" >> $1
grep "alone\|Error\|Traceback" $1 >> $1.short; cat $1.short >> $1; rm $1.short
