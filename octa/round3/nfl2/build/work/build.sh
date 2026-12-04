#!/bin/bash
# build.sh DIR NAME SEED SIDE [build_one options: --centre CX CY --halo H --flow]  ->  DIR/NAME* with NAME.build.json (seconds, memory, md5)
# skipped when the record and the segment table are there. PROTO=dir builds with another copy of the prototype.
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
dir=$1; name=$2; seed=$3; side=$4; shift 4
out=$dir/$name
if [ -f "$out.build.json" ] && [ -f "${out}_segments.parquet" ]; then echo "there: $name"; exit 0; fi
mkdir -p "$dir"
"$B/work/run.sh" "$B/jcode/build_one.py" "${PROTO:-$B/proto}" "$seed" "$side" "$out" "$@" > "$out.out" 2> "$out.err"
status=$?
echo "$(date -u +%H:%M:%S) $name exit $status load $(cut -d' ' -f1 /proc/loadavg) $(grep -o '"seconds_make[^,]*' "$out.out" | head -1) $(grep -o '"peak_memory_mb[^,]*' "$out.out" | head -1)"
exit $status
