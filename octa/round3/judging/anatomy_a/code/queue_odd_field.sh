#!/bin/bash
# Same tissue in a field that is not centred on a round number: 3 mm about (0.137, -0.291) of eye 6001 against the
# 6 mm field at the fovea, piece by piece (a lattice that hangs on the corner of the built box instead of on the
# tissue agrees between concentric fields whose corners differ by a multiple of its step, and not here).
#   queue_odd_field.sh DESIGN [DESIGN ...]
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
R=$J/work/rules; mkdir -p "$R"
for design in "$@"; do
  M=""; [ "$design" = units ] && M="--margin 0.6"
  "$HERE/build.sh" "$design" 6001 3.0 6001_odd3 --centre 0.137 -0.291 $M
  large=$("$PY" "$HERE/manifest.py" "$design" | awk -F'\t' '$2=="6001_fovea6"{print $3}')
  for region in field saved; do
    [ -f "$R/odd_${design}_6001_$region.json" ] && continue
    "$HERE/run1.sh" "$HERE/same_tissue.py" "$J/nets/$design/6001_odd3" "$large" "$R/odd_${design}_6001_$region.json" --region $region > "$R/odd_${design}_6001_$region.out" 2>&1
  done
  echo "$(date -u +%H:%M:%S) odd field compared: $design $(cut -c1-330 "$R/odd_${design}_6001_field.out" | head -n 1)"
done
