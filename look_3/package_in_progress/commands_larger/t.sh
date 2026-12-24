#!/bin/bash
# t.sh ARGS: pytest on the tree that is worked on, one after the other with run.sh (a lock)
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole
mkdir -p /dev/shm/larger_f/tmp
export TMPDIR=/dev/shm/larger_f/tmp
PYTHONPATH=$PWD/src exec flock /dev/shm/larger_f/lock nice -n 10 /opt/vev/bin/python -B -m pytest -q -p no:cacheprovider --basetemp=/dev/shm/larger_f/tmp/pt_$$ "$@"
