#!/bin/bash
# one process of the picture work through the judge's lock: jpic.sh script.py [args]   (run from judge/pictures)
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
unset PYTHONPATH
export PYTHONHASHSEED=0
waitload
ulimit -v 4000000
cd "$J/pictures" && flock "$J/work/.lock" nice -n 15 "$PY" -B "$@"
