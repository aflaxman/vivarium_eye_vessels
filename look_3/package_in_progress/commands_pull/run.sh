#!/bin/bash
# run.sh TREE SCRIPT [ARGS]: a script of this folder on a tree, at nice 10, one after the other with itself and with t.sh (a lock).
# TREE is wt (the tree that is worked on) or the name of a copy in /dev/shm/pull_g. SCRIPT may be one of d/ (the vessels: set_numbers.py, measure_pins.py,
# numbers_of_documents.py, counts_of_tests.py) or of e/ (the camera: set_anew.py, what measure_all.sh calls).
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
H=$S/capillary_look/package_v2/pull/work
case $1 in
  wt) ROOT=$S/wt/whole ;;
  *) ROOT=/dev/shm/pull_g/$1 ;;
esac
[ -d $ROOT/src ] || { echo "no tree $ROOT"; exit 2; }
mkdir -p /dev/shm/pull_g/tmp /dev/shm/pull_g/camera
export PULL_TREE=$1 PULL_ROOT=$ROOT DEEP_TREE=$1 LARGER_TREE=$1 LARGER_ROOT=$ROOT TMPDIR=/dev/shm/pull_g/tmp MPLBACKEND=Agg SDL_VIDEODRIVER=dummy
shift
SCRIPT=$(realpath "$1"); shift
cd /dev/shm/pull_g/camera
PYTHONPATH=$ROOT/src:$H:$H/d:$H/d/reader:$H/d/checks:$ROOT/tests exec flock /dev/shm/pull_g/lock nice -n 10 /opt/vev/bin/python -B "$SCRIPT" "$@"
