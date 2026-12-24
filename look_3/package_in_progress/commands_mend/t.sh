#!/bin/bash
# t.sh ARGS: pytest on the tree that is worked on (TREE=NAME: on the copy /dev/shm/mend_i/NAME), under the lock of its lane (LANE=1 or 2)
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
if [ -n "$TREE" ]; then cd /dev/shm/mend_i/$TREE || exit 2; else cd $S/wt/whole; fi
mkdir -p /dev/shm/mend_i/tmp
export TMPDIR=/dev/shm/mend_i/tmp
PYTHONPATH=$PWD/src exec flock /dev/shm/mend_i/lock_${LANE:-1} nice -n 5 /opt/vev/bin/python -B -m pytest -q -p no:cacheprovider --basetemp=/dev/shm/mend_i/tmp/pt_$$ "$@"
