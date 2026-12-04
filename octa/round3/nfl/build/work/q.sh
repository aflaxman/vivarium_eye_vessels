#!/bin/bash
# One process of this stage at a time (a lock), at nice 15 (py.sh), each job skipped when its mark is there.
#   q.sh MARK command...      (MARK: a file under work/done that says the job is finished)
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl/build
mark=$B/work/done/$1; shift
mkdir -p "$(dirname "$mark")" "$B/work/logs"
[ -f "$mark" ] && exit 0
log=$B/work/logs/$(basename "$mark").log
if flock "$B/work/.lock" "$@" > "$log" 2>&1; then date -u +%H:%M:%S > "$mark"; else echo "$(date -u +%H:%M:%S) FAILED $(basename "$mark")"; tail -5 "$log"; exit 1; fi
