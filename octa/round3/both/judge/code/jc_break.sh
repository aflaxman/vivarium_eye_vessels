#!/bin/bash
# (second agent of the stage) TRIES TO BREAK IT, after jc_more.sh. One process at a time under the lock of the queues; resumable.
# (1) eye 6916 at 6 mm (a SHAPING eye of the removal: the one field of its 96 with a dead part wider than the bound in the halo): A, G: what is left
#     standing, of the bed too; the rows.
# (2) eye 6803: three 3 mm fields whose built box cuts through or ends just behind the patch of 0.78 mm at (1.5, 2.0) that the bed carries under order
#     first, held against the 6 mm field of the same state (A, G): the same tissue in what the small field saves?
J=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/both/judge
LOG=$J/work/more.log; ERR=$J/work/more.err
while pgrep -f jc_more.sh > /dev/null; do sleep 5; done
jrun() { local dir=$1; shift; ( ulimit -v 4000000; PROTO=$dir flock "$J/work/.lock" timeout 900 "$J/py.sh" "$@" ); }
params_of() { case $1 in A) echo '{}';; G) echo '{"bed0_order": "first", "bed0_in_graph": "may_go"}';; F) echo '{"bed0_order": "first"}';; esac; }
drop() { rm -f "$1"_nodes.parquet "$1"_segments.parquet "$1"_layers.npz "$1".json "$1".build.json; }
# build STATE EYE NAME CX CY SIDE
build() {
  local out=$J/nets/x/${1}_e${2}_$3
  [ -s "$J/rec/break/${1}_e${2}_$3.build.json" ] && [ -f "${out}_segments.parquet" ] && return 0
  PYTHONHASHSEED=77 jrun "$J/proto" "$J/code/jb_build.py" $2 $4 $5 $6 "$out" "$(params_of $1)" >> "$LOG" 2>> "$ERR" || { echo "FAILED build $1 $2 $3" >> "$ERR"; return 1; }
  cp "$out.build.json" "$J/rec/break/${1}_e${2}_$3.build.json"
}
# the order of importance: G first (what nobody has), A as the control
for st in G; do
  if [ ! -s "$J/rec/break/${st}_e6916_f6.rows.json" ]; then
    build $st 6916 f6 0 0 6 && jrun "$J/code_b" "$J/code_d/jd_rows.py" "${st}_e6916_f6" "$J/nets/x/${st}_e6916_f6" "$J/rec/break/${st}_e6916_f6.rows.json" >> "$LOG" 2>> "$ERR"
    drop "$J/nets/x/${st}_e6916_f6"
  fi
  echo "$(date -u +%H:%M:%S) break: 6916 $st done" >> "$LOG"
done
for st in G; do
  build $st 6803 f6c 0 0 6 || continue
  k=0
  for c in "1.5 -0.7" "1.5 -0.4" "-0.6 1.5"; do
    k=$((k+1))
    rec=$J/rec/break/${st}_e6803_c${k}_in_f6c.json
    [ -s "$rec" ] && continue
    build $st 6803 c$k $c 3 && jrun "$J/code_b" "$J/code_b/same_tissue.py" "$J/nets/x/${st}_e6803_c$k" "$J/nets/x/${st}_e6803_f6c" "$rec" --region saved >> "$LOG" 2>> "$ERR"
    jrun "$J/code_b" "$J/code_d/jd_rows.py" "${st}_e6803_c$k" "$J/nets/x/${st}_e6803_c$k" "$J/rec/break/${st}_e6803_c$k.rows.json" >> "$LOG" 2>> "$ERR"
    drop "$J/nets/x/${st}_e6803_c$k"
  done
  drop "$J/nets/x/${st}_e6803_f6c"
  echo "$(date -u +%H:%M:%S) break: cuts at the patch of 6803 $st done" >> "$LOG"
done
for st in A; do
  if [ ! -s "$J/rec/break/${st}_e6916_f6.rows.json" ]; then
    build $st 6916 f6 0 0 6 && jrun "$J/code_b" "$J/code_d/jd_rows.py" "${st}_e6916_f6" "$J/nets/x/${st}_e6916_f6" "$J/rec/break/${st}_e6916_f6.rows.json" >> "$LOG" 2>> "$ERR"
    drop "$J/nets/x/${st}_e6916_f6"
  fi
  echo "$(date -u +%H:%M:%S) break: 6916 $st done" >> "$LOG"
done
for st in A; do
  build $st 6803 f6c 0 0 6 || continue
  k=0
  for c in "1.5 -0.7" "1.5 -0.4" "-0.6 1.5"; do
    k=$((k+1))
    rec=$J/rec/break/${st}_e6803_c${k}_in_f6c.json
    [ -s "$rec" ] && continue
    build $st 6803 c$k $c 3 && jrun "$J/code_b" "$J/code_b/same_tissue.py" "$J/nets/x/${st}_e6803_c$k" "$J/nets/x/${st}_e6803_f6c" "$rec" --region saved >> "$LOG" 2>> "$ERR"
    jrun "$J/code_b" "$J/code_d/jd_rows.py" "${st}_e6803_c$k" "$J/nets/x/${st}_e6803_c$k" "$J/rec/break/${st}_e6803_c$k.rows.json" >> "$LOG" 2>> "$ERR"
    drop "$J/nets/x/${st}_e6803_c$k"
  done
  drop "$J/nets/x/${st}_e6803_f6c"
  echo "$(date -u +%H:%M:%S) break: cuts at the patch of 6803 $st done" >> "$LOG"
done
echo "$(date -u +%H:%M:%S) break: all done" >> "$LOG"
