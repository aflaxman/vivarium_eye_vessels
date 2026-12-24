#!/bin/bash
# t_copy.sh NAME ARGS: pytest on the copy /dev/shm/loss_h/NAME of the tree, under the lock of run.sh and t.sh
cd /dev/shm/loss_h/$1 || exit 2
shift
mkdir -p /dev/shm/loss_h/tmp
export TMPDIR=/dev/shm/loss_h/tmp
PYTHONPATH=$PWD/src exec flock /dev/shm/loss_h/lock nice -n 10 /opt/vev/bin/python -B -m pytest -q -p no:cacheprovider --basetemp=/dev/shm/loss_h/tmp/pt_$$ "$@"
