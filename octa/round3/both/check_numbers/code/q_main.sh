#!/bin/bash
# the main queue: what is left of eye 6929, the part by hand of eye 6803, the cut of the field on eye 6929, then the other eyes
source "$(dirname "$0")/qlib.sh"
N=$M/work/nets
J=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/both/judge
mrun() { waitmem; ( ulimit -v 4000000; PROTO=$M/code flock "$M/work/.lock" timeout 900 "$M/py.sh" "$@" ); }
say "main queue"
[ -f $M/rec/take/e6929_f3.json ] || mrun $M/code/cn_take.py $M/rec/take/e6929_f3.json D=$N/D_e6929_f3 A=$N/A_e6929_f3 G=$N/G_e6929_f3 >> "$LOG" 2>> "$ERR"
# eye 6803: the second judge's solve (its own script, unchanged, run from the stage's snapshot; it writes only what I name), then mine
if [ ! -f $M/rec/blood/e6803_m4.json ]; then
  mkdir -p $M/rec/their_flow
  [ -f $M/work/their_flow_G_e6803_m4.npz ] || ( waitmem; ulimit -v 4000000; PROTO=$J/code_b flock "$M/work/.lock" timeout 900 "$M/py.sh" $J/code_b/flow_solve.py both G_e6803_m4 $N/G_e6803_m4 $M/rec/their_flow/G_e6803_m4.json --eye-cache $M/cache --save-flow $M/work/their_flow_G_e6803_m4.npz >> "$LOG" 2>> "$ERR" ) || say "FAILED their flow 6803"
  extra=""; [ -f $M/work/their_flow_G_e6803_m4.npz ] && extra="--their-flow $M/work/their_flow_G_e6803_m4.npz"
  mrun $M/code/cn_blood.py $M/rec/blood/e6803_m4.json $M/cache/eye6803.pkl $N/G_e6803_m4 $N/A_e6803_m4 --part 1.5 2.0 $extra >> "$LOG" 2>> "$ERR" || say "FAILED blood 6803"
  [ -f $M/rec/take/e6803_m4.json ] || mrun $M/code/cn_take.py $M/rec/take/e6803_m4.json A=$N/A_e6803_m4 G=$N/G_e6803_m4 >> "$LOG" 2>> "$ERR"
fi
[ -f $M/rec/blood/e6803_m4.json ] && { drop G 6803 m4; drop A 6803 m4; rm -f $M/work/their_flow_G_e6803_m4.npz; }
# eye 6929: the cut of the field
if [ ! -f $M/rec/cut/e6929.json ]; then
  mkdir -p $M/rec/cut
  for st in D A G; do build $st 6929 m4; done
  EYE=6929 mrun $M/code/cn_cut.py $M/rec/cut/e6929.json f6 m4 f3 > $M/work/cut_6929.out 2>> "$ERR" || say "FAILED cut 6929"
fi
if [ -f $M/rec/cut/e6929.json ] && [ -f $M/rec/take/e6929_f3.json ]; then for st in D A G; do drop $st 6929 f6; drop $st 6929 f3; drop $st 6929 m4; done; fi
say "main queue: first part done"
exec $M/code/q_eye.sh "$@"
