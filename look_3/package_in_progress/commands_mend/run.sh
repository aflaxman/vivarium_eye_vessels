#!/bin/bash
# run.sh TREE SCRIPT [ARGS]: a script of this folder on a tree, at nice 5. TREE is wt (the tree that is worked on) or the name of a copy in
# /dev/shm/mend_i. One lock for each of two lanes (LANE=1 or 2, 1 unless it is given), so that no more than two of mine run at a time.
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
H=$S/capillary_look/package_v2/mend_2/work
case $1 in
  wt) ROOT=$S/wt/whole ;;
  *) ROOT=/dev/shm/mend_i/$1 ;;
esac
[ -d $ROOT/src ] || { echo "no tree $ROOT"; exit 2; }
mkdir -p /dev/shm/mend_i/tmp /dev/shm/mend_i/out
export MEND_TREE=$1 MEND_ROOT=$ROOT TMPDIR=/dev/shm/mend_i/tmp MPLBACKEND=Agg SDL_VIDEODRIVER=dummy
shift
SCRIPT=$(realpath "$1"); shift
cd /dev/shm/mend_i/out
PYTHONPATH=$ROOT/src:$H:$ROOT/tests exec flock /dev/shm/mend_i/lock_${LANE:-1} nice -n 5 /opt/vev/bin/python -B "$SCRIPT" "$@"
