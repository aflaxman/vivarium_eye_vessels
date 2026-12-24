#!/bin/bash
# run.sh TREE SCRIPT [ARGS]: a script of this folder on a tree, at nice 10, one after the other with itself and with t.sh (a lock).
# TREE is wt (the tree that is worked on), before (a copy of it as it was) or the name of a copy in /dev/shm/loss_h.
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
H=$S/capillary_look/package_v2/loss/work
case $1 in
  wt) ROOT=$S/wt/loss ;;
  *) ROOT=/dev/shm/loss_h/$1 ;;
esac
[ -d $ROOT/src ] || { echo "no tree $ROOT"; exit 2; }
mkdir -p /dev/shm/loss_h/tmp /dev/shm/loss_h/out
export LOSS_TREE=$1 LOSS_ROOT=$ROOT TMPDIR=/dev/shm/loss_h/tmp MPLBACKEND=Agg SDL_VIDEODRIVER=dummy
shift
SCRIPT=$(realpath "$1"); shift
cd /dev/shm/loss_h/out
PYTHONPATH=$ROOT/src:$H:$ROOT/tests exec flock /dev/shm/loss_h/lock nice -n 10 /opt/vev/bin/python -B "$SCRIPT" "$@"
