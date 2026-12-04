#!/bin/bash
# PHASE 4: the 6 mm field built WITH the prototype's own flow solve (speeds in the tables), one scan through the instrument's code
# (plex_6mm, no motion), for D, A and F: the arrays are kept (rec/render), the networks dropped.
source "$(dirname "$0")/qlib.sh"
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
mkdir -p $J/rec/render
for eye in "$@"; do
  stop_asked && break
  for st in D A F; do
    out=$J/nets/$st/e${eye}_f6w
    [ -f $J/rec/render/${st}_e${eye}_plex6_flow.npz ] && continue
    if [ ! -f ${out}_segments.parquet ]; then
      waitmem
      ( ulimit -v 4000000; PYTHONHASHSEED=0 PROTO=$J/proto flock $J/work/.lock timeout 900 $J/py.sh $J/code/jb_build.py $eye 0 0 6 $out "$(params_of $st)" "" --flow ) >> $LOG 2>> $ERR || { say "FAILED flow build $st $eye"; continue; }
      mv $out.build.json $J/rec/build/${st}_e${eye}_f6w.json
    fi
    ( ulimit -v 6000000; PYTHONPATH=$S/wt/octa_6/src SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 flock $J/work/.lock timeout 300 nice -n 15 /opt/vev/bin/python $J/code/jb_render.py $out plex_6mm $J/rec/render/${st}_e${eye}_plex6_flow.npz 1 ) >> $LOG 2>> $ERR || say "FAILED render $st $eye"
    [ $st = A ] || drop $st $eye f6w
  done
  say "phase 4 eye $eye rendered"
done
say "phase 4 queue ended"
