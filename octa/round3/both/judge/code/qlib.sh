# the steps of the judge's queues (stage "both"). Every step is skipped when its record is there. One process at a time (flock).
export J=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/both/judge
LOG=$J/work/queue.log
ERR=$J/work/queue.err
say() { echo "$(date -u +%H:%M:%S) $*" >> "$LOG"; }
stop_asked() { [ -f "$J/work/STOP" ]; }
waitmem() { local n=0; while [ "$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo)" -lt 2500 ]; do sleep 10; n=$((n+1)); [ $n -ge 30 ] && break; done; return 0; }
# jrun PROTO_DIR script args...
jrun() { local dir=$1; shift; waitmem; ( ulimit -v 4000000; PROTO=$dir flock "$J/work/.lock" timeout 900 "$J/py.sh" "$@" ); }
params_of() {
  case $1 in
    D) echo '{"bed0": "before", "dead_wide": "leave"}';;                  # the pattern as delivered: round 1's bed first and in the graph, bound 0.5 mm
    A) echo '{}';;                                                         # ORDER AFTER: removal 1.0 mm, ties, the mended bed, revive off
    F) echo '{"bed0_order": "first"}';;                                    # ORDER FIRST: the mended bed, then the removal 1.0 mm with the bed in its graph (stays), ties
    G) echo '{"bed0_order": "first", "bed0_in_graph": "may_go"}';;         # the same, the bed's pieces may go
    N) echo '{"bed0": "none"}';;                                           # the removal's frozen copy: no bed 0
    R) echo '{"nfl": {"revive": true}}';;                                  # order after with revive on
  esac
}
field_of() { case $1 in f3) echo "0 0 3";; m4) echo "0.5 0 4";; f6) echo "0 0 6";; d45) echo "disc 0 4.5";; *) echo "$FIELD_ARGS";; esac; }
# build STATE EYE FIELD [HALO] [TAG]
build() {
  local state=$1 eye=$2 fld=$3 halo=${4:-} tag=${5:-}
  local out=$J/nets/$state/e${eye}_$fld$tag rec=$J/rec/build/${state}_e${eye}_$fld$tag.json
  if [ -f "$rec" ] && { [ -f "${out}_segments.parquet" ] || [ -f "$rec.dropped" ]; }; then return 0; fi
  mkdir -p "$J/nets/$state" "$J/rec/build"
  PYTHONHASHSEED=${HASHSEED:-0} jrun "$J/proto" "$J/code/jb_build.py" $eye $(field_of $fld) "$out" "$(params_of $state)" $halo >> "$LOG" 2>> "$ERR"
  local status=$?
  if [ $status -ne 0 ]; then say "FAILED build $state $eye $fld$tag exit $status"; return $status; fi
  mv "$out.build.json" "$rec"; rm -f "$rec.dropped"
}
rows() {  # rows STATE EYE FIELD
  local out=$J/rec/rows/${1}_e${2}_$3.json
  [ -f "$out" ] && return 0
  jrun "$J/code_b" "$J/code_d/jd_rows.py" "${1}_e${2}_$3" "$J/nets/$1/e${2}_$3" "$out" >> "$LOG" 2>> "$ERR" || say "FAILED rows $1 $2 $3"
}
diffs() {  # diffs FROM TO EYE FIELD: what TO lacks of FROM and what it has more
  local out=$J/rec/diff/${1}_${2}_e${3}_$4.json
  [ -f "$out" ] && return 0
  jrun "$J/code_b" "$J/code_d/jd_diff.py" "$J/nets/$1/e${3}_$4" "$J/nets/$2/e${3}_$4" "$out" >> "$LOG" 2>> "$ERR" || say "FAILED diff $1 $2 $3 $4"
}
flows() {  # flows STATE EYE FIELD [OTHERSTATE]
  local state=$1 eye=$2 fld=$3 other=${4:-}
  local out=$J/rec/flowstat/${state}_e${eye}_$fld.json npz=$J/work/flow_${state}_e${eye}_$fld.npz
  [ -f "$out" ] && return 0
  jrun "$J/code_b" "$J/code_b/flow_solve.py" both "${state}_e${eye}_$fld" "$J/nets/$state/e${eye}_$fld" "$J/rec/flow/${state}_e${eye}_$fld.json" --eye-cache "$J/cache" --save-flow "$npz" > /dev/null 2>> "$ERR" || { say "FAILED flow $state $eye $fld"; return 1; }
  local more=""
  [ -n "$other" ] && more="--other $J/nets/$other/e${eye}_$fld"
  PYTHONPATH_EXTRA= jrun "$J/code_b" "$J/code/jb_flowstat.py" "${state}_e${eye}_$fld" "$J/nets/$state/e${eye}_$fld" "$npz" "$out" $more >> "$LOG" 2>> "$ERR" || say "FAILED flowstat $state $eye $fld"
  rm -f "$npz"
}
same() {  # same STATE EYE SMALL LARGE [TAGSMALL] [TAGLARGE]: what the smaller field saves, both ways (the second judge's same_tissue.py)
  local state=$1 eye=$2 small=$3 large=$4
  local out=$J/rec/same/${state}_e${eye}_${small}_in_${large}.json
  [ -f "$out" ] && return 0
  jrun "$J/code_b" "$J/code_b/same_tissue.py" "$J/nets/$state/e${eye}_$small" "$J/nets/$state/e${eye}_$large" "$out" --region saved >> "$LOG" 2>> "$ERR" || say "FAILED same $state $eye $small $large"
}
drop() {  # drop STATE EYE FIELD[TAG]: the files of a network whose records are written
  local f
  for f in "$J/nets/$1/e${2}_$3"_nodes.parquet "$J/nets/$1/e${2}_$3"_segments.parquet "$J/nets/$1/e${2}_$3"_layers.npz "$J/nets/$1/e${2}_$3".json; do [ -f "$f" ] && rm -f "$f"; done
  touch "$J/rec/build/${1}_e${2}_$3.json.dropped"
  return 0
}
