# check_numbers: one process at a time (flock), every step skipped when its record is there
export M=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/both/check_numbers
LOG=$M/work/queue.log; ERR=$M/work/queue.err
say() { echo "$(date -u +%H:%M:%S) $*" >> "$LOG"; }
waitmem() { local n=0; while [ "$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo)" -lt 2500 ]; do sleep 10; n=$((n+1)); [ $n -ge 30 ] && break; done; return 0; }
jrun() { waitmem; ( ulimit -v 4000000; flock "$M/work/.lock" timeout 900 "$M/py.sh" "$@" ); }
params_of() {
  case $1 in
    D) echo '{"bed0": "before", "dead_wide": "leave"}';;
    A) echo '{}';;
    F) echo '{"bed0_order": "first"}';;
    G) echo '{"bed0_order": "first", "bed0_in_graph": "may_go"}';;
  esac
}
field_of() { case $1 in f3) echo "0 0 3";; m4) echo "0.5 0 4";; f4) echo "0 0 4";; f6) echo "0 0 6";; esac; }
build() {  # build STATE EYE FIELD
  local state=$1 eye=$2 fld=$3
  local out=$M/work/nets/${state}_e${eye}_$fld rec=$M/rec/build/${state}_e${eye}_$fld.json
  if [ -f "$rec" ] && { [ -f "${out}_segments.parquet" ] || [ -f "$rec.dropped" ]; }; then return 0; fi
  mkdir -p "$M/work/nets" "$M/rec/build"
  PYTHONHASHSEED=${HASHSEED:-0} jrun "$M/code/build_one.py" $eye $(field_of $fld) "$out" "$(params_of $state)" >> "$LOG" 2>> "$ERR"
  local status=$?
  if [ $status -ne 0 ]; then say "FAILED build $state $eye $fld exit $status"; return $status; fi
  mv "$out.build.json" "$rec"; rm -f "$rec.dropped"
}
drop() {  # drop STATE EYE FIELD
  local f
  for f in "$M/work/nets/${1}_e${2}_$3"_nodes.parquet "$M/work/nets/${1}_e${2}_$3"_segments.parquet "$M/work/nets/${1}_e${2}_$3"_layers.npz "$M/work/nets/${1}_e${2}_$3".json; do [ -f "$f" ] && rm -f "$f"; done
  touch "$M/rec/build/${1}_e${2}_$3.json.dropped"; return 0
}
