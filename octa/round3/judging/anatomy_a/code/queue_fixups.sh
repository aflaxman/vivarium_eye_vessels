#!/bin/bash
# Parts measured before a measure was extended are measured again (zone: closure of the ring on wider bands;
# wiring: stubs of drawn vessels, lumens side by side). Run after queue_measures.sh has finished for the design.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
for design in "$@"; do
  "$PY" "$HERE/manifest.py" "$design" | while IFS=$'\t' read -r g name prefix parts there; do
    out="$J/work/m/$design/$name.json"
    [ -f "$out" ] || continue
    need=$("$PY" - "$out" "$parts" <<'PYEOF'
import json, sys
r = json.load(open(sys.argv[1])); parts = sys.argv[2].split(",")
need = []
z = r.get("zone")
if "zone" in parts and isinstance(z, dict) and "not_measured" not in z:
    ring = z.get("ring_of_the_superficial_slab (beds 0, 1 and drawn vessels)")
    if ring is None or "closed_by_junctions_within_30um_of_the_zone" not in ring:
        need.append("zone")
w = r.get("wiring")
if "wiring" in parts and isinstance(w, dict) and ("lumens_side_by_side" not in w or "longest_such_stub_um" not in w.get("ends_and_islands", {})):
    need.append("wiring")
print(",".join(need))
PYEOF
)
    [ -n "$need" ] || continue
    "$HERE/run1.sh" "$HERE/measure_net.py" "$design" "$name" "$prefix" "$out" --parts "$need" --force >> "$J/work/m/$design/$name.log" 2>&1
    echo "$(date -u +%H:%M:%S) $design $name again: $need (exit $?)"
  done
done
echo "$(date -u +%H:%M:%S) fix-ups done: $*"
