#!/bin/bash
# (second agent of the stage) THE PROBE HELD AGAINST THE EARLIER STAGES ON FIELDS THAT THE FIRST AGENT DID NOT USE, and the peel under G.
# One process at a time under the lock of the queues; every step is skipped when its record is there.
J=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/both/judge
R=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3
jrun() { ( ulimit -v 4000000; flock "$J/work/.lock" timeout 900 "$J/py.sh" "$@" ); }
# hold NAME SEED CX CY SIDE PARAMS AGAINST_PREFIX
hold() {
  local name=$1 out=$J/nets/hold/$1 rec=$J/rec/hold/$1.txt
  [ -s "$rec" ] && return 0
  PYTHONHASHSEED=${HS:-31} jrun "$J/code/jb_build.py" $2 $3 $4 $5 "$out" "$6" > "$J/rec/hold/$1.build.txt" 2>> "$J/work/hold.err" || { echo "FAILED build $name" >> "$J/work/hold.err"; return 1; }
  jrun "$J/code/jb_same.py" "$out" "$7" > "$rec.tmp" 2>> "$J/work/hold.err" && mv "$rec.tmp" "$rec"
  cp "$out.build.json" "$J/rec/hold/$1.build.json"
  rm -f "${out}_nodes.parquet" "${out}_segments.parquet" "${out}_layers.npz" "$out.json" "$out.build.json"
  echo "$(date -u +%H:%M:%S) hold $name done" >> "$J/work/hold.log"
}
# 0. the job of the first agent that was cut: what the last peel takes under G (eye 6803, 4 mm about (0.5, 0))
if ! grep -q may_go "$J/rec/peel_e6803_m4.txt"; then
  jrun "$J/code/jb_peel.py" 6803 0.5 0 4 '{"bed0_order": "first", "bed0_in_graph": "may_go"}' >> "$J/rec/peel_e6803_m4.txt" 2>> "$J/work/hold.err"
  echo "$(date -u +%H:%M:%S) peel G done" >> "$J/work/hold.log"
fi
MEND='{"bed0": "mended", "bed0_order": "after", "dead_wide": "leave", "nfl": {"revive": true}}'
HS=31 hold D_e6002_f3_vs_combined 6002 0 0 3 '{"bed0": "before", "dead_wide": "leave"}' $R/combined/networks/eye6002_3mm_fovea
HS=32 hold N_e6003_f6_vs_dead 6003 0 0 6 '{"bed0": "none"}' $R/dead/build/networks/eye6003_6mm_fovea
HS=33 hold M_e6005_f6_vs_nfl2 6005 0 0 6 "$MEND" $R/nfl2/build/networks/eye6005_6mm_fovea
HS=34 hold M_e6002_d45_vs_nfl2 6002 4.583872236645949 0.6728996794113589 4.5 "$MEND" $R/nfl2/build/networks/eye6002_4p5mm_disc
HS=35 hold D_e6001_f6_vs_combined 6001 0 0 6 '{"bed0": "before", "dead_wide": "leave"}' $R/combined/networks/eye6001_6mm_fovea
HS=36 hold N_e6004_f3_vs_dead 6004 0 0 3 '{"bed0": "none"}' $R/dead/build/networks/eye6004_3mm_fovea
echo "$(date -u +%H:%M:%S) hold: all done" >> "$J/work/hold.log"
