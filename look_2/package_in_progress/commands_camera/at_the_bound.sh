#!/bin/bash
# the two scenes at the bound of a data set with what plex_3mm_matched has and their preset has not: four forms, tissue between two slabs, 12 looks (docs/model.md, 13.8); ten minutes
W=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/instrument_3/work; R="$W/run.sh wt"; T=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/camera
date -u
$R $W/at_the_bound.py $T stand_in forms apart looks
date -u
$R $W/at_the_bound.py $T grown forms apart looks
date -u
echo "== done"
