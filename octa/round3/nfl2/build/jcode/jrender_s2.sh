#!/bin/bash
# a second acquisition (noise seed 2) of before / now / probe, form all, both devices; then judge B's pic_measure on what is new
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
for seed in "$@"; do "$HERE/jpic.sh" jrender_queue_s2.py $seed >> "$J/work/jrender.out" 2>&1; done
"$HERE/jpic.sh" pic_measure.py rendered >> "$J/work/jpic_measure.out" 2>&1
echo "$(date -u +%H:%M:%S) second acquisition: renders and picture measures done" >> "$J/work/jrender.out"
