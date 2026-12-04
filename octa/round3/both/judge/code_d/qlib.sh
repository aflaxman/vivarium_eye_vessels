# the steps of the judge's queues (source after env.sh). Every step is skipped when its record is there.
LOG=$J/work/queue.log
say() { echo "$(date -u +%H:%M:%S) $*" >> "$LOG"; }
stop_asked() { [ -f "$J/work/STOP" ]; }
# build VARIANT EYE NAME ARGS...   VARIANT: before (proto_0, probe nobed0), after (proto_m), asis (proto_0 as delivered)
build() {
  local variant=$1 eye=$2 name=$3; shift 3
  local out=$J/nets/$variant/e${eye}_$name rec=$J/rec/build/${variant}_e${eye}_$name.json
  if [ -f "$rec" ] && [ -f "${out}_segments.parquet" ]; then return 0; fi
  local proto=$J/proto_m extra=""
  case $variant in
    before) proto=$J/proto_0; extra="--probe nobed0 --check-text";;
    after) proto=$J/proto_m; extra="--check-text";;
    asis) proto=$J/proto_0;;
    bedfirst) proto=$J/proto_m; extra="--params {\"bed0\":\"before\"}";;
  esac
  mkdir -p "$J/nets/$variant" "$J/rec/build"
  PYTHONHASHSEED=${HASHSEED:-0} jrun code "$J/code/jd_build.py" --proto "$proto" $extra --seed "$eye" --out "$out" --rec "$rec" "$@" >> "$LOG" 2>> "$J/work/queue.err"
  local status=$?
  [ $status -ne 0 ] && say "FAILED build $variant $eye $name exit $status"
  return $status
}
rows() {  # rows VARIANT EYE NAME
  local variant=$1 eye=$2 name=$3
  local out=$J/rec/rows/${variant}_e${eye}_$name.json
  [ -f "$out" ] && return 0
  jrun code_b "$J/code/jd_rows.py" "${variant}_e${eye}_$name" "$J/nets/$variant/e${eye}_$name" "$out" >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED rows $variant $eye $name"
}
diffs() {  # diffs EYE NAME
  local eye=$1 name=$2
  local out=$J/rec/diff/e${eye}_$name.json
  [ -f "$out" ] && return 0
  jrun code_b "$J/code/jd_diff.py" "$J/nets/before/e${eye}_$name" "$J/nets/after/e${eye}_$name" "$out" >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED diff $eye $name"
}
flows() {  # flows VARIANT EYE NAME OTHERVARIANT
  local variant=$1 eye=$2 name=$3 other=$4
  local out=$J/rec/flowstat/${variant}_e${eye}_$name.json npz=$J/work/flow_${variant}_e${eye}_$name.npz
  [ -f "$out" ] && return 0
  jrun code_b "$J/code_b/flow_solve.py" dead "${variant}_e${eye}_$name" "$J/nets/$variant/e${eye}_$name" "$J/rec/flow/${variant}_e${eye}_$name.json" --eye-cache "$J/cache" --save-flow "$npz" > /dev/null 2>> "$J/work/queue.err" || { say "FAILED flow $variant $eye $name"; return 1; }
  local more=""
  [ -n "$other" ] && more="--other $J/nets/$other/e${eye}_$name"
  jrun code_b "$J/code/jd_flowstat.py" "${variant}_e${eye}_$name" "$J/nets/$variant/e${eye}_$name" "$npz" "$out" $more >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED flowstat $variant $eye $name"
  rm -f "$npz"
}
same() {  # same VARIANT EYE SMALL LARGE: what the smaller field saves; its field proper too where that shows a difference (the field proper is a part of what is saved)
  local variant=$1 eye=$2 small=$3 large=$4
  local out=$J/rec/same/${variant}_e${eye}_${small}_in_${large}_saved.json
  if [ ! -f "$out" ]; then
    jrun code_b "$J/code_b/same_tissue.py" "$J/nets/$variant/e${eye}_$small" "$J/nets/$variant/e${eye}_$large" "$out" --region saved >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED same $variant $eye $small $large saved"
  fi
  if [ -f "$out" ] && [ ! -f "${out%_saved.json}_field.json" ] && ! $PY -c "import json,sys; r=json.load(open('$out')); sys.exit(0 if all(r[w].get('without_the_same_piece',0)==0 and r[w].get('with_another_lumen',0)==0 and r[w].get('with_another_kind_bed_or_role',0)==0 for w in ('a_in_b','b_in_a')) else 1)"; then
    jrun code_b "$J/code_b/same_tissue.py" "$J/nets/$variant/e${eye}_$small" "$J/nets/$variant/e${eye}_$large" "${out%_saved.json}_field.json" --region field >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED same $variant $eye $small $large field"
  fi
}
drop() {  # drop VARIANT EYE NAME: the files of a network whose records are written
  local f
  for f in "$J/nets/$1/e${2}_$3"_nodes.parquet "$J/nets/$1/e${2}_$3"_segments.parquet "$J/nets/$1/e${2}_$3"_layers.npz "$J/nets/$1/e${2}_$3".json; do
    [ -f "$f" ] && rm -f "$f"
  done
  return 0
}
# one field before and after: builds, rows, what was taken and added, blood
pair() {  # pair EYE NAME ARGS...
  local eye=$1 name=$2; shift 2
  build before "$eye" "$name" "$@" && build after "$eye" "$name" "$@" || return 1
  rows before "$eye" "$name"; rows after "$eye" "$name"
  diffs "$eye" "$name"
  flows before "$eye" "$name" after; flows after "$eye" "$name" before
}
gaps() {  # gaps EYE: the 6 mm networks that are there (delivered = asis, bedfirst, before, after)
  local eye=$1 args="" v name
  [ -f "$J/rec/gaps/e$eye.json" ] && return 0
  mkdir -p "$J/rec/gaps"
  for v in asis bedfirst before after; do
    name=$v; [ $v = asis ] && name=delivered
    [ -f "$J/nets/$v/e${eye}_f6_segments.parquet" ] && args="$args $name=$J/nets/$v/e${eye}_f6"
  done
  jrun code "$J/code/jd_gaps.py" "$eye" "$J/rec/gaps/e$eye.json" "$J/rec/gaps/e$eye.npz" --draw "$J/pictures/gaps" $args >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED gaps $eye"
}
holes() {  # holes EYE: the papers' measures on the 6 mm networks that are there (delivered = asis, bedfirst, after)
  local eye=$1 args="" v name
  [ -f "$J/rec/holes/e$eye.json" ] && return 0
  mkdir -p "$J/rec/holes"
  for v in asis bedfirst after; do
    name=$v; [ $v = asis ] && name=delivered
    [ -f "$J/nets/$v/e${eye}_f6_segments.parquet" ] && args="$args $name=$J/nets/$v/e${eye}_f6"
  done
  jrun code "$J/code/jd_holes.py" "$eye" "$J/rec/holes/e$eye.json" "$J/rec/holes/e$eye.npz" $args >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED holes $eye"
}
diffs2() {  # diffs2 FROM TO EYE NAME: what TO lacks of FROM, and what it has more
  local from=$1 to=$2 eye=$3 name=$4
  local out=$J/rec/diff/${from}_to_${to}_e${eye}_$name.json
  [ -f "$out" ] && return 0
  jrun code_b "$J/code/jd_diff.py" "$J/nets/$from/e${eye}_$name" "$J/nets/$to/e${eye}_$name" "$out" >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED diff $from $to $eye $name"
}
mnet() {  # mnet VARIANT EYE NAME PARTS
  local variant=$1 eye=$2 name=$3 parts=$4
  local out=$J/rec/mnet/${variant}_e${eye}_$name.json
  mkdir -p "$J/rec/mnet"
  jrun code_b "$J/code_b/measure_net.py" dead "${variant}_e${eye}_$name" "$J/nets/$variant/e${eye}_$name" "$out" --parts "$parts" >> "$J/work/mnet.log" 2>> "$J/work/queue.err" || say "FAILED mnet $variant $eye $name"
}

one() {  # one TAG PROTO EYE NAME ARGS...  -> nets/c/TAG_eEYE_NAME, rec/build/TAG_eEYE_NAME.json
  local tag=$1 proto=$2 eye=$3 name=$4; shift 4
  local out=$J/nets/c/${tag}_e${eye}_$name rec=$J/rec/build/${tag}_e${eye}_$name.json
  if [ -f "$rec" ] && { [ -f "${out}_segments.parquet" ] || [ -n "$RECORD_IS_ENOUGH" ]; }; then return 0; fi
  mkdir -p "$J/nets/c"
  PYTHONHASHSEED=${HASHSEED:-0} jrun code "$J/code/jd_build.py" --proto "$J/$proto" --seed "$eye" --out "$out" --rec "$rec" "$@" >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED one $tag $eye $name"
}
cols() {  # cols OUTNAME A B
  [ -f "$J/rec/cols/$1.json" ] && return 0
  jrun code "$J/code/jd_cols.py" "$2" "$3" "$J/rec/cols/$1.json" >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED cols $1"
}
st() {  # st OUTNAME A B: same tissue in what is saved; in the field proper too where that shows a difference
  local out=$J/rec/same/$1_saved.json
  if [ ! -f "$out" ]; then
    jrun code_b "$J/code_b/same_tissue.py" "$2" "$3" "$out" --region saved >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED st $1"
  fi
  if [ -f "$out" ] && [ ! -f "$J/rec/same/$1_field.json" ] && ! $PY -c "import json,sys; r=json.load(open('$out')); sys.exit(0 if all(r[w].get('without_the_same_piece',0)==0 and r[w].get('with_another_lumen',0)==0 and r[w].get('with_another_kind_bed_or_role',0)==0 for w in ('a_in_b','b_in_a')) else 1)"; then
    jrun code_b "$J/code_b/same_tissue.py" "$2" "$3" "$J/rec/same/$1_field.json" --region field >> "$LOG" 2>> "$J/work/queue.err" || say "FAILED st $1 field"
  fi
}
dropc() { local f; for f in "$J/nets/c/$1"_nodes.parquet "$J/nets/c/$1"_segments.parquet "$J/nets/c/$1"_layers.npz "$J/nets/c/$1".json; do [ -f "$f" ] && rm -f "$f"; done; return 0; }
