#!/bin/bash
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
cd $B
./work/q_dev.sh v4
./work/q_measure.sh v4 wiring saved
./work/q_measure.sh v4 through head
# the same bytes from a second process with another hash seed: eye 6001 at 3 mm and the disc field of eye 6003
HASHSEED=777 ./work/run.sh work/make.py work/nets/v4b/eye6001_3mm_fovea 6001 3.0 > work/nets/v4b_6001.out 2>&1
HASHSEED=4242 ./work/run.sh work/make.py work/nets/v4b/eye6003_4p5mm_disc 6003 4.5 --disc > work/nets/v4b_6003.out 2>&1
./work/run.sh work/cmp_bytes.py work/nets/v4 work/nets/v4b > work/m/v4/bytes.txt 2>&1
# the same tissue: 3 mm in 6 mm (eyes 6001, 6005), field proper and what is saved
for e in 6001 6005; do for region in field saved; do
  ./work/run.sh jcode/same_tissue.py work/nets/v4/eye${e}_3mm_fovea work/nets/v4/eye${e}_6mm_fovea work/m/v4/same_${e}_3in6_$region.json --region $region > work/m/v4/same_${e}_3in6_$region.out 2>&1
done; done
echo "$(date -u +%H:%M:%S) q_v4 done"
