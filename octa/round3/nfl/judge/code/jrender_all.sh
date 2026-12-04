#!/bin/bash
# the render queue one eye at a time, so that the lock is free between eyes (jrender_queue.py passes over what is done)
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
for round in 1 2; do
  for seed in "$@"; do "$HERE/jpic.sh" jrender_queue.py $seed >> "$J/work/jrender.out" 2>&1; done
done
"$HERE/jpic.sh" pic_measure.py rendered >> "$J/work/jpic_measure.out" 2>&1
echo "$(date -u +%H:%M:%S) renders and picture measures done" >> "$J/work/jrender.out"
