#!/bin/bash
# One heavy process of this judge's anatomy queue at a time: every measuring or building script goes through this
# wrapper, which waits for a lock.   run1.sh script.py [args]      (LOCK=name gives another lock)
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
export PYTHONPATH=$ENGINE:$KIT:$HERE
waitload
flock "$J/work/.${LOCK:-lock}" nice -n 15 "$PY" "$@"
