#!/bin/bash
# every other eye: build six networks, measure (take, holes, blood), drop. Resumable: every record is skipped when it is there.
source "$(dirname "$0")/qlib.sh"
N=$M/work/nets
J=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/both/judge
mrun() { waitmem; ( ulimit -v 4000000; PROTO=$M/code flock "$M/work/.lock" timeout 900 "$M/py.sh" "$@" ); }
for eye in "$@"; do
  [ -f "$M/work/STOP" ] && break
  say "eye $eye"
  for st in D A G; do build $st $eye f6; done
  for st in D A G; do build $st $eye f3; done
  for f in f6 f3; do
    [ -f $M/rec/take/e${eye}_$f.json ] || mrun $M/code/cn_take.py $M/rec/take/e${eye}_$f.json D=$N/D_e${eye}_$f A=$N/A_e${eye}_$f G=$N/G_e${eye}_$f >> "$LOG" 2>> "$ERR" || say "FAILED take $eye $f"
  done
  [ -f $M/rec/holes/e${eye}_f6.json ] || mrun $M/code/cn_holes.py $M/rec/holes/e${eye}_f6.json D=$N/D_e${eye}_f6 A=$N/A_e${eye}_f6 G=$N/G_e${eye}_f6 >> "$LOG" 2>> "$ERR" || say "FAILED holes $eye"
  if [ "$eye" = "6802" ] && [ ! -f $M/rec/hold/jb_holes_e${eye}.json ]; then  # ONE field: the stage's own counter on my networks, to hold mine against
    mkdir -p $M/rec/hold
    ( waitmem; ulimit -v 4000000; PROTO=$J/code_d flock "$M/work/.lock" timeout 900 "$M/py.sh" $J/code/jb_holes.py $eye $M/rec/hold/jb_holes_e${eye}.json $M/work/jb_holes_e${eye}.npz D=$N/D_e${eye}_f6 A=$N/A_e${eye}_f6 G=$N/G_e${eye}_f6 >> "$LOG" 2>> "$ERR" ) || say "FAILED jb_holes hold $eye"
    rm -f $M/work/jb_holes_e${eye}.npz
  fi
  if [ -z "$NOBLOOD" ]; then
    [ -f $M/rec/blood/e${eye}.json ] || mrun $M/code/cn_blood.py $M/rec/blood/e${eye}.json $M/cache/eye${eye}.pkl $N/G_e${eye}_f6 $N/A_e${eye}_f6 --small $N/G_e${eye}_f3 $N/A_e${eye}_f3 >> "$LOG" 2>> "$ERR" || say "FAILED blood $eye"
  fi
  if [ -f $M/rec/take/e${eye}_f6.json ] && [ -f $M/rec/take/e${eye}_f3.json ] && [ -f $M/rec/holes/e${eye}_f6.json ]; then
    for st in D A G; do drop $st $eye f6; drop $st $eye f3; done
  fi
  say "eye $eye done"
done
say "queue ended"
