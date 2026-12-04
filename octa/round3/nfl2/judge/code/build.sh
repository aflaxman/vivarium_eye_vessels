#!/bin/bash
# build.sh DESIGN SEED SIDE NAME [build_one options]   ->  nets/DESIGN/NAME*   (skipped if it is there)
# One process at a time (flock), a fresh process per field, PYTHONHASHSEED from $HASHSEED (default 0).
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
design=$1; seed=$2; side=$3; name=$4; shift 4
out=$J/nets/$design/$name
# a network whose files were deleted to save disk (its record of cost stays) is built again when asked for
if [ -f "$out.build.json" ] && [ -f "${out}_segments.parquet" ]; then echo "there: $design $name"; exit 0; fi
if [ -f "$out.build.json" ] && [ -n "$NOREBUILD" ]; then echo "recorded: $design $name"; exit 0; fi
mkdir -p "$J/nets/$design" "$J/work/buildlogs"
export PYTHONPATH=$ENGINE:$KIT:$J/build/$design/proto
export PYTHONHASHSEED=${HASHSEED:-0}
waitload
ulimit -v ${MEM_KB:-3000000}
flock "$J/work/.lock" timeout ${TLIMIT:-1500} nice -n 15 "$PY" "$HERE/build_one.py" "$J/build/$design/proto" "$seed" "$side" "$out" "$@" > "$J/work/buildlogs/${design}_$name.out" 2> "$J/work/buildlogs/${design}_$name.err"
status=$?
echo "$(date -u +%H:%M:%S) $design $name exit $status load $(cut -d' ' -f1 /proc/loadavg) $(tail -c 400 "$J/work/buildlogs/${design}_$name.out" | tr '\n' ' ' | grep -o '"seconds_make[^,]*,[^,]*' | head -1) $(grep -o '"peak_memory_mb[^,]*' "$J/work/buildlogs/${design}_$name.out" | head -1)"
exit $status
