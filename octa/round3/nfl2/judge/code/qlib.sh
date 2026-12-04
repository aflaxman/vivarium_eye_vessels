# helpers of the queues of this judging (source it). Everything is skipped when its result is there; a queue can be started again.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
N=$J/nets; W=$J/work
have() { local f; for f in "$@"; do [ -s "$f" ] || return 1; done; return 0; }
bld() { # design hashseed seed side name [build_one options]
  HASHSEED=$2 "$HERE/build.sh" "$1" "$3" "$4" "$5" "${@:6}" >> "$LOG" 2>&1; }
run() { # OUT script args...   (env PROTO=... passes through)
  local out=$1; shift; [ -s "$out" ] && return 0; mkdir -p "$(dirname "$out")"
  "$HERE/jrun.sh" "$@" >> "$LOG" 2>&1; local st=$?; echo "$(date -u +%H:%M:%S) exit $st $(basename "$out") load $(cut -d' ' -f1 /proc/loadavg)" >> "$LOG"; }
drop() { # design/name ... : the three table files of a network of mine go (never a link to a delivered file; records stay)
  local n s; for n in "$@"; do for s in _nodes.parquet _segments.parquet _layers.npz; do if [ -f "$N/$n$s" ] && [ ! -L "$N/$n$s" ]; then rm -f "$N/$n$s"; fi; done; done; }
wir() { # name prefix : judge B's rows on the field proper, the same over what is saved, and my own count
  run "$W/w/$1.json" jm_wiring3.py "$1" "$2" "$W/w/$1.json"
  run "$W/saved_wiring/$1.json" jm_saved_wiring.py "$1" "$2" "$W/saved_wiring/$1.json"
  run "$W/own/$1.json" jw_own.py "$1" "$2" "$W/own/$1.json"; }
same() { # small large tag (names under nets/nfl2)
  run "$W/same/$3_saved.json" same_tissue.py "$N/nfl2/$1" "$N/nfl2/$2" "$W/same/$3_saved.json" --region saved
  run "$W/same/$3_field.json" same_tissue.py "$N/nfl2/$1" "$N/nfl2/$2" "$W/same/$3_field.json" --region field; }
probe0() { # seed side name [--centre X Y] : PROBE without the bed of the nerve fibre layer -> nets/probe_no_bed0/name
  # (built again when its record is there and its tables were dropped)
  if [ -s "$N/probe_no_bed0/$3.build.json" ] && [ ! -f "$N/probe_no_bed0/$3_segments.parquet" ]; then mv "$N/probe_no_bed0/$3.build.json" "$N/probe_no_bed0/$3.build_first.json"; fi
  run "$N/probe_no_bed0/$3.build.json" jm_probe_build.py "$J/build/nfl2/proto" "$1" "$2" "$N/probe_no_bed0/$3" --probe no_bed0 "${@:4}"; }
