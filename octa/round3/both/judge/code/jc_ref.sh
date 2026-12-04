#!/bin/bash
# (second agent) WHAT THE REFERENCE NETWORKS OF THE DELIVERED PATTERN LOSE UNDER EACH ORDER: eye 6001 (a shaping eye; the port's reference) at 3 mm and
# at 6 mm, built under A and under G and held piece by piece against combined/networks (jd_diff.py of the removal's judge). After the other jobs.
J=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/both/judge
R=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3
while pgrep -f jc_break.sh > /dev/null || pgrep -f jc_more.sh > /dev/null || pgrep -f jc_revive.sh > /dev/null; do sleep 5; done
jrun() { local dir=$1; shift; ( ulimit -v 4000000; PROTO=$dir flock "$J/work/.lock" timeout 900 "$J/py.sh" "$@" ); }
params_of() { case $1 in A) echo '{}';; G) echo '{"bed0_order": "first", "bed0_in_graph": "may_go"}';; esac; }
for fld in "3mm 3" "6mm 6"; do
  set -- $fld
  for st in A G; do
    out=$J/nets/x/${st}_e6001_$1; rec=$J/rec/ref/D_${st}_e6001_$1.json
    [ -s "$rec" ] && continue
    PYTHONHASHSEED=61 jrun "$J/proto" "$J/code/jb_build.py" 6001 0 0 $2 "$out" "$(params_of $st)" >> "$J/work/more.log" 2>> "$J/work/more.err" || continue
    cp "$out.build.json" "$J/rec/ref/${st}_e6001_$1.build.json"
    jrun "$J/code_b" "$J/code_d/jd_diff.py" "$R/combined/networks/eye6001_${1}_fovea" "$out" "$rec" >> "$J/work/more.log" 2>> "$J/work/more.err"
    rm -f "${out}"_nodes.parquet "${out}"_segments.parquet "${out}"_layers.npz "$out".json "$out".build.json
    echo "$(date -u +%H:%M:%S) ref $st 6001 $1 done" >> "$J/work/more.log"
  done
done
