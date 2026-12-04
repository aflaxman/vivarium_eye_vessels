#!/bin/bash
source "$(dirname "$0")/qlib.sh"
mrun() { waitmem; ( ulimit -v 4000000; PROTO=$M/code flock "$M/work/.lock" timeout 900 "$M/py.sh" "$@" ); }
mkdir -p $M/rec/why
for eye in "$@"; do
  [ -f $M/rec/why/e$eye.json ] && continue
  rm -f $M/rec/build/D_e${eye}_f6.json.dropped $M/rec/build/G_e${eye}_f6.json.dropped
  mv $M/rec/build/D_e${eye}_f6.json $M/rec/build/D_e${eye}_f6.first.json; mv $M/rec/build/G_e${eye}_f6.json $M/rec/build/G_e${eye}_f6.first.json
  build D $eye f6; build G $eye f6
  mrun $M/code/cn_why.py $M/rec/why/e$eye.json $M/work/nets/D_e${eye}_f6 $M/work/nets/G_e${eye}_f6 >> "$LOG" 2>> "$ERR" || say "FAILED why $eye"
  drop D $eye f6; drop G $eye f6
done
say "why done"
