#!/bin/bash
# (second agent) Order after with the switch 'revive' on: does it change a byte now that the bound is 1.0 mm? Eye 6803 at 4 mm (nothing left standing)
# and eye 6916 at 6 mm (a dead part wider than the bound in the halo). The md5 of the tables are in the build records. After jc_break.sh.
J=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/both/judge
while pgrep -f jc_break.sh > /dev/null || pgrep -f jc_more.sh > /dev/null; do sleep 5; done
jrun() { local dir=$1; shift; ( ulimit -v 4000000; PROTO=$dir flock "$J/work/.lock" timeout 900 "$J/py.sh" "$@" ); }
one() {  # one NAME SEED CX CY SIDE
  local out=$J/nets/x/R_$1
  [ -s "$J/rec/break/R_$1.build.json" ] && return 0
  PYTHONHASHSEED=55 jrun "$J/proto" "$J/code/jb_build.py" $2 $3 $4 $5 "$out" '{"nfl": {"revive": true}}' >> "$J/work/more.log" 2>> "$J/work/more.err" || return 1
  cp "$out.build.json" "$J/rec/break/R_$1.build.json"
  rm -f "${out}"_nodes.parquet "${out}"_segments.parquet "${out}"_layers.npz "$out".json "$out".build.json
  echo "$(date -u +%H:%M:%S) revive $1 done" >> "$J/work/more.log"
}
one e6803_m4 6803 0.5 0 4
one e6916_f6 6916 0 0 6
