#!/bin/bash
# (second agent of the stage) After jc_hold.sh: (1) THE BED UNDER EACH ORDER BY THE SECOND JUDGE'S ROWS OF THE PATTERN (measure_net.py: basic, nasal,
# wiring) on the 4 mm field about (0.5, 0) of two eyes, states A, F, G and H (= G with the bed's tip ties on the nerve head only: the alternative of
# decision 4); (2) what the last peel takes, on a 6 mm field and at a nerve head, under A and G. One process at a time under the lock of the queues.
J=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/both/judge
LOG=$J/work/more.log; ERR=$J/work/more.err
while pgrep -f jc_hold.sh > /dev/null; do sleep 5; done
jrun() { local dir=$1; shift; ( ulimit -v 4000000; PROTO=$dir flock "$J/work/.lock" timeout 900 "$J/py.sh" "$@" ); }
params_of() {
  case $1 in
    A) echo '{}';;
    F) echo '{"bed0_order": "first"}';;
    G) echo '{"bed0_order": "first", "bed0_in_graph": "may_go"}';;
    H) echo '{"bed0_order": "first", "bed0_in_graph": "may_go", "nfl": {"tip_ties": "head"}}';;
  esac
}
for eye in 6803 7115; do
  for st in A F G H; do
    out=$J/nets/x/${st}_e${eye}_m4; rec=$J/rec/mnet/${st}_e${eye}_m4.json
    [ -s "$rec" ] && [ -s "$J/rec/mnet/${st}_e${eye}_m4.rows.json" ] && continue
    PYTHONHASHSEED=0 jrun "$J/proto" "$J/code/jb_build.py" $eye 0.5 0 4 "$out" "$(params_of $st)" >> "$LOG" 2>> "$ERR" || { echo "FAILED build $st $eye" >> "$ERR"; continue; }
    cp "$out.build.json" "$J/rec/mnet/${st}_e${eye}_m4.build.json"
    jrun "$J/code_b" "$J/code_b/measure_net.py" dead "${st}_e${eye}_m4" "$out" "$rec" --parts basic,nasal,wiring >> "$LOG" 2>> "$ERR" || echo "FAILED mnet $st $eye" >> "$ERR"
    jrun "$J/code_b" "$J/code_d/jd_rows.py" "${st}_e${eye}_m4" "$out" "$J/rec/mnet/${st}_e${eye}_m4.rows.json" >> "$LOG" 2>> "$ERR" || echo "FAILED rows $st $eye" >> "$ERR"
    if [ "$st" != A ] && [ -f "$J/nets/x/A_e${eye}_m4_segments.parquet" ]; then
      jrun "$J/code_b" "$J/code_d/jd_diff.py" "$out" "$J/nets/x/A_e${eye}_m4" "$J/rec/mnet/${st}_A_e${eye}_m4.diff.json" >> "$LOG" 2>> "$ERR" || echo "FAILED diff $st $eye" >> "$ERR"
    fi
    echo "$(date -u +%H:%M:%S) mnet $st $eye done" >> "$LOG"
  done
  for st in A F G H; do rm -f "$J/nets/x/${st}_e${eye}_m4"_nodes.parquet "$J/nets/x/${st}_e${eye}_m4"_segments.parquet "$J/nets/x/${st}_e${eye}_m4"_layers.npz "$J/nets/x/${st}_e${eye}_m4".json "$J/nets/x/${st}_e${eye}_m4".build.json; done
done
peel() {  # peel STATE EYE NAME CX CY SIDE
  local rec=$J/rec/peel/${1}_e${2}_$3.json
  [ -s "$rec" ] && return 0
  jrun "$J/proto" "$J/code/jb_peel.py" $2 $4 $5 $6 "$(params_of $1)" > "$rec.tmp" 2>> "$ERR" && mv "$rec.tmp" "$rec"
  echo "$(date -u +%H:%M:%S) peel $1 $2 $3 done" >> "$LOG"
}
peel A 7113 f6 0 0 6; peel G 7113 f6 0 0 6
D=$(/opt/vev/bin/python -c "import json; c=json.load(open('$J/rec/build/A_e7114_d45.json'))['centre']; print(c[0], c[1])")
peel A 7114 d45 $D 4.5; peel G 7114 d45 $D 4.5
echo "$(date -u +%H:%M:%S) more: all done" >> "$LOG"
