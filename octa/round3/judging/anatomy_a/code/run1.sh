#!/bin/bash
# One heavy process of this judge at a time: every measuring or building script goes through this
# wrapper, which waits for a lock.   run1.sh script.py [args]
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
export PYTHONPATH=$ENGINE:$KIT:$HERE
waitload
flock "$J/work/.lock" "$PY" "$@"
status=$?
touch "$J/work/.last_end"
exit $status
