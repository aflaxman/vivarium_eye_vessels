#!/bin/bash
# The harness of the macula study (octa/macula/harness, unchanged; quick mode: AngioVue 3 mm, form VL, the network part) on the
# delivered mended networks of eyes 6001 to 6004, two acquisitions (noise seeds 1 and 2), as the second judge ran it on the
# first rebuild. One process at a time through this stage's lock. Written under build/work/harness.
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
H=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/harness
OUT=$B/work/harness
for seed in 6001 6002 6003 6004; do
  prefix=$B/networks/eye${seed}_3mm_fovea
  [ -f $OUT/mended_$seed.md ] || (cd $H && ulimit -v 4000000 && flock $B/work/.lock timeout 600 ./py.sh measure.py $prefix --quick --out $OUT --name mended_$seed) >> $B/work/q_harness_runs.log 2>&1
  echo "$(date -u +%H:%M:%S) mended_$seed exit $?"
  [ -f $OUT/mended_${seed}_s2.md ] || (cd $H && ulimit -v 4000000 && flock $B/work/.lock timeout 600 ./py.sh measure.py $prefix --quick --seeds 2 --out $OUT --name mended_${seed}_s2) >> $B/work/q_harness_runs.log 2>&1
  echo "$(date -u +%H:%M:%S) mended_${seed}_s2 exit $?"
done
echo "$(date -u +%H:%M:%S) q_harness done"
