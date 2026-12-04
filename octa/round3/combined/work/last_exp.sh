#!/bin/bash
# last_exp.sh : three short experiments at the end, for whoever goes on from here. They do NOT change the prototype or what is delivered:
# each builds two eyes with one parameter changed (work/exp.py, params override) into work/x and measures them with the judge's code.
#  icp7  : the intermediate bed begins 7 um of inner retina beyond the critical thickness (delivered: 2; v1: 12)   -> lumens through lumens, zones
#  lean  : a vessel leaves the ring at 20 to 60 degrees to the radius (delivered: 35 to 70)                          -> judge's bands, tracing code
#  dip9  : the dip of the superficial length round the zone at 9 % (delivered: 17 %; v1: none)                       -> B1, rings
R=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined
cd $R; X=work/x; mkdir -p $X
say() { echo "$(date -u +%H:%M:%S) $*"; }
bx() { [ -f $X/$2.json ] || ./py.sh work/exp.py $1 $X/$2 "$3" > $X/$2.build.txt 2>&1 || { say "BUILD FAILED $2"; tail -3 $X/$2.build.txt; }; }
for s in 6002 6003; do
  bx $s icp7_$s '{"icp_from_um": 7.0}'
  ./work/ja.sh measure_net.py combined icp7_$s $X/icp7_$s $X/icp7_$s.m.json --parts zone --force > $X/icp7_$s.m.log 2>&1
  ./work/ja.sh r3third.py combined icp7_$s $X/icp7_$s $X/icp7_$s.third.json > $X/icp7_$s.third.log 2>&1
done; say "icp7 done"
for s in 6004 6006; do
  bx $s lean_$s '{"ring_spoke_lean_deg": [20.0, 60.0]}'
  ./work/ja.sh measure_net.py combined lean_$s $X/lean_$s $X/lean_$s.m.json --parts zone --force > $X/lean_$s.m.log 2>&1
done; say "lean done"
for s in 6004 6008; do
  bx $s dip9_$s '{"foveal_dip": {"svp": [0.09, 0.03, 0.27, 0.75]}}'
  ./work/ja.sh measure_net.py combined dip9_$s $X/dip9_$s $X/dip9_$s.m.json --parts basic,wiring --force > $X/dip9_$s.m.log 2>&1
done; say "LAST EXPERIMENTS DONE"
