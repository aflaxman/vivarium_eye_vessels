#!/bin/bash
# how much tissue round the field proper is needed: the 3 mm field with a smaller halo against the 6 mm field
R=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/lobules
cd $R/proto
for h in 0.5 0.3 0.1; do
  $R/py.sh $R/work/variant.py 6001 3.0 $R/work/n/6001_halo "{'halo': $h}" > /dev/null 2>&1
  echo "halo $h"
  $R/py.sh same_place.py $R/work/n/6001_halo $R/networks/6001_fovea6mm | head -1 | cut -c1-900
done
rm -f $R/work/n/6001_halo*
