#!/bin/bash
# the picture queue after the renders: measures of the renders, then of the real scans (one process at a time)
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/../code/env.sh"
cd "$HERE"
flock "$J/work/.lock_pictures" nice -n 15 "$PY" -B pic_measure.py rendered > "$J/work/pic_rendered.out" 2>&1
flock "$J/work/.lock_pictures" nice -n 15 "$PY" -B pic_measure.py real triton_3mm > "$J/work/pic_real_triton.out" 2>&1
flock "$J/work/.lock_pictures" nice -n 15 "$PY" -B pic_measure.py real plex_3mm > "$J/work/pic_real_plex.out" 2>&1
echo "$(date -u +%H:%M:%S) pictures measured"
