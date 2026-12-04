#!/bin/bash
# one process of the picture work through the judge's one lock: jpic.sh script.py [args]   (run from judge/pictures)
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
unset PYTHONPATH
export PYTHONHASHSEED=0
waitload
ulimit -v ${MEM_KB:-3500000}
cd "$J/pictures" && flock "$J/work/.lock" timeout ${TLIMIT:-3000} nice -n 15 "$PY" -B "$@"
