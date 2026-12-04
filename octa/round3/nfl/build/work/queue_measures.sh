#!/bin/bash
# The measurements of this stage, one process at a time (the lock), resumable: a result that is there is skipped.
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
B=$S/octa/round3/nfl/build
H=$S/octa/macula/harness
cd "$B" || exit 1
N=$B/networks; C=$S/octa/round3/combined/networks; W=$B/work/q
mkdir -p work/profile work/bed work/through work/m work/disc work/flow work/harness work/pictures
say() { echo "$(date -u +%H:%M:%S) $*"; }
P() { out=$1; shift; [ -f "$out" ] && return 0; flock work/.lock ./py.sh "$@" "$out" > "${out%.json}.out" 2>&1 || say "FAILED $*"; }
EYES="6001 6002 6003 6004 6005 6006 6007 6008"
LOOK="6001 6002 6004 6006"
# a. the bed by ring and side, its capillaries, joins, links and depth, its lumens against the others; the judge's parts
for s in $EYES; do
  P work/profile/now_${s}_3mm.json work/bedprofile.py $N/eye${s}_3mm_fovea
  P work/profile/before_${s}_3mm.json work/bedprofile.py $C/eye${s}_3mm_fovea
  P work/bed/now_${s}_f3.json work/bedmeasure.py $N/eye${s}_3mm_fovea
  P work/bed/before_${s}_f3.json work/bedmeasure.py $C/eye${s}_3mm_fovea
  P work/through/now_${s}.json work/through.py $N/eye${s}_3mm_fovea
  work/jm.sh now_${s}_fovea3 $N/eye${s}_3mm_fovea basic,strands,directions,wiring
done
say "3 mm fields measured"
[ -f work/profile/now_6001_6mm.json ] || flock work/.lock ./py.sh work/bedprofile.py $N/eye6001_6mm_fovea work/profile/now_6001_6mm.json --rings 0.25 --to 3.0 > work/profile/now_6001_6mm.out 2>&1
[ -f work/profile/before_6001_6mm.json ] || flock work/.lock ./py.sh work/bedprofile.py $C/eye6001_6mm_fovea work/profile/before_6001_6mm.json --rings 0.25 --to 3.0 > work/profile/before_6001_6mm.out 2>&1
for s in 6001 6002 6003; do P work/disc/now_${s}.json work/discmeasure.py $N/eye${s}_4p5mm_disc; done
P work/through/now_6001_disc.json work/through.py $N/eye6001_4p5mm_disc
work/jm.sh now_6001_disc $N/eye6001_4p5mm_disc wiring
say "6 mm and disc fields measured"
# b. the pictures of the harness (AngioVue, quick): before and now, four eyes; the probe without the bed
for s in $LOOK; do
  [ -f work/harness/now_$s.json ] || flock work/.lock bash -c "cd $H && ./py.sh measure.py $N/eye${s}_3mm_fovea --quick --name now_$s --out $B/work/harness" > work/harness/now_$s.out 2>&1
  [ -f work/harness/before_$s.json ] || flock work/.lock bash -c "cd $H && ./py.sh measure.py $C/eye${s}_3mm_fovea --quick --name before_$s --out $B/work/harness" > work/harness/before_$s.out 2>&1
done
[ -f work/harness/now_6001_no_nfl.out ] || flock work/.lock bash -c "cd $H && ./py.sh measure.py $N/eye6001_3mm_fovea --quick --probe no_nfl --name now_6001 --out $B/work/harness" > work/harness/now_6001_no_nfl.out 2>&1
[ -f work/harness/before_6001_no_nfl.out ] || flock work/.lock bash -c "cd $H && ./py.sh measure.py $C/eye6001_3mm_fovea --quick --probe no_nfl --name before_6001 --out $B/work/harness" > work/harness/before_6001_no_nfl.out 2>&1
say "harness done"
# c. the renders of round 3's renderer (Triton, PLEX Elite; forms all and loss) and the judge's picture measures
for s in $LOOK; do for which in now before; do
  MEM_KB=4500000 flock work/.lock ./py.sh work/pic.py render $which $s >> work/pictures/render.out 2>&1 || say "FAILED render $which $s"
done; done
say "renders done"
MEM_KB=4500000 flock work/.lock ./py.sh work/pic.py measure >> work/pictures/measure.out 2>&1 || say "FAILED picture measures"
say "picture measures done"
# d. what needs the 4 mm fields about (0.5, 0) and the flow builds of queue_all.sh: wait for them (at most 60 minutes)
for n in $(seq 1 360); do [ -f $W/6008_m4.build.json ] && [ -f $W/6005_f3_flow.build.json ] && break; sleep 10; done
for s in $EYES; do
  [ -f $W/${s}_m4_segments.parquet ] || { say "MISSING ${s}_m4"; continue; }
  work/jm.sh now_${s}_m4 $W/${s}_m4 nasal,strands
  P work/profile/now_${s}_m4.json work/bedprofile.py $W/${s}_m4
  [ -f work/bed/now_${s}_m4win.json ] || flock work/.lock ./py.sh work/bedmeasure.py $W/${s}_m4 work/bed/now_${s}_m4win.json --window 1.5 2.5 -0.5 0.5 > work/bed/now_${s}_m4win.out 2>&1
done
say "nasal windows measured"
for s in 6001 6005; do
  [ -f $W/${s}_f3_flow_segments.parquet ] || { say "MISSING ${s}_f3_flow"; continue; }
  [ -f work/flow/now_${s}.json ] || EXTRA_PATH=$B/judge/code flock work/.lock ./py.sh judge/code/flow_solve.py nfl ${s}_fovea3 $W/${s}_f3_flow work/flow/now_${s}.json --save-flow work/flow/now_${s}_flow.npz > work/flow/now_${s}.out 2>&1 || say "FAILED flow $s"
done
say "queue_measures finished"
