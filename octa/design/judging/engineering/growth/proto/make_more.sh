#!/bin/sh
# Fields of further grown eyes for the measurements: 4 x 4 mm at (0.5, 0), which holds the
# parafovea and the place 2 mm nasal of the fovea. Two processes at a time.
G=$(cd "$(dirname "$0")/.." && pwd)
export PYTHONPATH=/home/user/vivarium_eye_vessels/src:$G/../kit:$G/proto SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1
PY=/opt/vev/bin/python
cd "$G/proto"
mkdir -p "$G/networks/more"
for pair in "57 1" "2 3" "4 5" "6"; do
  for s in $pair; do
    $PY make_network.py $s 0.5 0 4 "$G/networks/more/${s}_macula4" "$G/cache" > "$G/networks/more/${s}_macula4.log" 2>&1 &
  done
  wait
done
grep -h -A7 '"cost"' "$G"/networks/more/*.log | grep -E 'field_s|cpu_s|peak' | tr '\n' ' '; echo
