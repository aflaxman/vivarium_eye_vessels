#!/bin/bash
# the picture queue: one eye at a time, so that the lock is free between eyes; then judge B's measures on what is new
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
for eye in 6001 6002 6003 6004; do "$HERE/jpic.sh" jp_render.py $eye >> "$J/work/jp_render.out" 2>&1; done
"$HERE/jpic.sh" pic_measure.py rendered >> "$J/work/jp_measure.out" 2>&1
echo "$(date -u +%H:%M:%S) renders and picture measures done" >> "$J/work/jp_render.out"
