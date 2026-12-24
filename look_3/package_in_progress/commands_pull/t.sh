#!/bin/bash
# t.sh ARGS: pytest on the tree that is worked on, one after the other with run.sh (a lock)
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole
mkdir -p /dev/shm/pull_g/tmp
export TMPDIR=/dev/shm/pull_g/tmp
PYTHONPATH=$PWD/src exec flock /dev/shm/pull_g/lock nice -n 10 /opt/vev/bin/python -B -m pytest -q -p no:cacheprovider --basetemp=/dev/shm/pull_g/tmp/pt_$$ "$@"
