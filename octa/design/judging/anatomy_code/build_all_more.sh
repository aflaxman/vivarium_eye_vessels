#!/bin/bash
# Everything that is built for the judge, one process at a time: the eyes, a rebuild of the
# 3 mm field of seed 2001 with each prototype (is it what the designer delivered?), and
# 4 x 4 mm fields at (0.5, 0) of seeds 1 to 6 for mesh and units (growth delivered them).
J=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging
$J/anatomy_code/run.sh $J/anatomy_code/build_cache.py 2001 57 1 2 3 4 5 6
for d in mesh units growth; do $J/anatomy_code/build_more.sh $d 2001 0 0 3 rebuilt_fovea3_2001; done
for s in 1 2 3 4 5 6 57; do for d in mesh units; do $J/anatomy_code/build_more.sh $d $s 0.5 0 4 macula4_$s; done; done
echo finished
