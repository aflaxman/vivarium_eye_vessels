#!/bin/bash
# eye 6802, 6 mm: order first with the bed STAYING (F), to see whether the slab of F is the slab of G (the stage counted its holes on F)
source "$(dirname "$0")/qlib.sh"
K=$M/work/keep
mrun() { waitmem; ( ulimit -v 4000000; PROTO=$M/code flock "$M/work/.lock" timeout 900 "$M/py.sh" "$@" ); }
if [ ! -f $M/rec/holes/e6802_f6_F.json ]; then
  PYTHONHASHSEED=0 jrun "$M/code/build_one.py" 6802 0 0 6 "$K/F_e6802_f6" '{"bed0_order": "first"}' >> "$LOG" 2>> "$ERR" && mv "$K/F_e6802_f6.build.json" "$M/rec/build/F_e6802_f6.json"
  mrun $M/code/cn_holes.py $M/rec/holes/e6802_f6_F.json D=$K/D_e6802_f6 F=$K/F_e6802_f6 G=$K/G_e6802_f6 >> "$LOG" 2>> "$ERR" || say "FAILED holes F 6802"
  mrun $M/code/cn_take.py $M/rec/take/e6802_f6_F.json A=$K/F_e6802_f6 G=$K/G_e6802_f6 >> "$LOG" 2>> "$ERR" || say "FAILED take F 6802"
fi
say "F 6802 done"
