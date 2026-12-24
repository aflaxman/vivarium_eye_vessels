#!/bin/bash
# t.sh ARGS: pytest on the tree, as the brief says, one after the other with run.sh (a lock)
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/joined
mkdir -p /dev/shm/deep_d/tmp
export TMPDIR=/dev/shm/deep_d/tmp
PYTHONPATH=$PWD/src exec flock /dev/shm/deep_d/lock nice -n 10 /opt/vev/bin/python -B -m pytest -q -p no:cacheprovider --basetemp=/dev/shm/deep_d/tmp/pt_$$ "$@"
