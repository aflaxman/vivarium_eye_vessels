#!/bin/bash
# Round 2: a cut that falls towards the fovea; more entries per stem; the capillary length; whose spokes.
O=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
D=$O/macula/dissolve; H=$O/macula/harness
cd $D
echo "$(date -u +%H:%M:%S) probe no_nfl on r1_c20"
[ -f work/out/r1_c20__no_nfl.json ] || (cd $H && ./py.sh measure.py $D/work/nets/r1_c20 --quick --probe no_nfl --name r1_c20__no_nfl --out $D/work/out) > work/out/r1_c20__no_nfl.log 2>&1
KEEP=1 PICS=1 work/variant.sh r2_e1 6001 --set cut_um=23.5 --set cut_inner_um=15 --set 'cut_radii=[0.8,1.2]'
work/variant.sh r2_e2 6001 --set cut_um=20 --set cut_inner_um=15 --set 'cut_radii=[0.7,1.0]'
work/variant.sh r2_f 6001 --set cut_um=20 --bed 'landings=[1,4]' --bed 'flow_per_landing=1.2e-4' --bed 'arms={"icp_feed":[5,0.085],"icp_drain":[4,0.085]}'
echo "$(date -u +%H:%M:%S) q2 finished"
