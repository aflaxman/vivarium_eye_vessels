#!/bin/sh
# The five networks of the brief, one process each (time and peak memory are per process).
G=$(cd "$(dirname "$0")/.." && pwd)
export PYTHONPATH=/home/user/vivarium_eye_vessels/src:$G/../kit:$G/proto SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1
PY=/opt/vev/bin/python
cd "$G/proto"
$PY make_network.py 2001 0 0 3 "$G/networks/2001_fovea3" "$G/cache" > "$G/networks/2001_fovea3.log" 2>&1
$PY make_network.py 57 0 0 3 "$G/networks/57_fovea3" "$G/cache" > "$G/networks/57_fovea3.log" 2>&1
$PY make_network.py 2001 0 0 6 "$G/networks/2001_fovea6" "$G/cache" > "$G/networks/2001_fovea6.log" 2>&1
DISC=$($PY -c "from grow_eye import grown; s,_=grown(57,'$G/cache'); d=s['anat']['disc']; print(round(float(d[0]),4), round(float(d[1]),4))")
$PY make_network.py 57 $DISC 4.5 "$G/networks/57_disc4.5" "$G/cache" > "$G/networks/57_disc4.5.log" 2>&1
$PY make_network.py 2001 -4.24 4.24 3 "$G/networks/2001_temporal3" "$G/cache" > "$G/networks/2001_temporal3.log" 2>&1
for n in 2001_fovea3 57_fovea3 2001_fovea6 57_disc4.5 2001_temporal3; do
  $PY slabs.py "$G/networks/$n" "$G/sheets/slabs_$n.png" 304
  grep -A6 '"cost"' "$G/networks/$n.log" | tr '\n' ' '; echo
done
