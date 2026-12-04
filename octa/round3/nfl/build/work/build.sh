#!/bin/bash
# build.sh NAME SEED SIDE CX CY [options of the judge's build_one.py: --halo H, --flow]
# -> work/nets/NAME (the four files and NAME.build.json with seconds, memory and md5), by the judge's build_one.py, unchanged,
#    in a fresh process under its own PYTHONHASHSEED ($HASHSEED, default 0); skipped when it is there.
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl/build
name=$1; seed=$2; side=$3; cx=$4; cy=$5; shift 5
out=${OUT:-$B/work/nets}/$name
mkdir -p "$(dirname "$out")"
[ -f "$out.build.json" ] && [ -f "${out}_segments.parquet" ] && exit 0
PYTHONHASHSEED=${HASHSEED:-0} flock "$B/work/.lock" "$B/py.sh" "$B/judge/code/build_one.py" "${PROTO:-$B/proto}" "$seed" "$side" "$out" --centre "$cx" "$cy" "$@" > "$out.out" 2> "$out.err" || { echo "FAILED $name"; tail -3 "$out.err"; exit 1; }
echo "$(date -u +%H:%M:%S) $name load $(cut -d' ' -f1 /proc/loadavg) $(grep -o '"seconds_make": [0-9.]*' "$out.out") $(grep -o '"peak_memory_mb": [0-9.]*' "$out.out")"
