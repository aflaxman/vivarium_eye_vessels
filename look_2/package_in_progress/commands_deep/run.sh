#!/bin/bash
# run.sh wt|first|snap SCRIPT [ARGS]: a script of this folder on the tree that is worked on (wt), on the tree as this
# hand found it (first: /dev/shm/deep_d/first, a copy of src and tests), or on a snapshot (snap: snapshot.sh), at nice 10,
# one after the other with t.sh and with itself (a lock)
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
H=$S/capillary_look/package_v2/deep/work_d
case $1 in
  wt) ROOT=$S/wt/joined ;;
  first) ROOT=/dev/shm/deep_d/first ;;
  snap) ROOT=/dev/shm/deep_d/snap ;;
  *) echo "wt, first or snap?"; exit 2 ;;
esac
mkdir -p /dev/shm/deep_d/tmp
export DEEP_TREE=$1 TMPDIR=/dev/shm/deep_d/tmp
shift
PYTHONPATH=$ROOT/src:$H/reader:$H/checks:$H:$S/wt/joined/tests exec flock /dev/shm/deep_d/lock nice -n 10 /opt/vev/bin/python -B "$@"
