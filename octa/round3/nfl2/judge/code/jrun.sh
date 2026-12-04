#!/bin/bash
# One process of this judge at a time (the lock of build.sh and run1.sh), nice 15, one thread, at most 4 GB of address space.
#   jrun.sh script.py [args]        PROTO=nfl|before puts that copy of the prototype on the path (before the judge's code)
#   REPO=1 puts the repository's src on the path instead of the pinned engine (the package's layer model)
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
if [ -n "$REPO" ]; then export PYTHONPATH=/home/user/vivarium_eye_vessels/src:$HERE
elif [ -n "$PROTO" ]; then export PYTHONPATH=$ENGINE:$KIT:$J/build/$PROTO/proto:$HERE
else export PYTHONPATH=$ENGINE:$KIT:$HERE; fi
export PYTHONHASHSEED=${HASHSEED:-0}
waitload
ulimit -v ${MEM_KB:-3000000}
flock "$J/work/.lock" timeout ${TLIMIT:-2400} nice -n 15 "$PY" "$@"
