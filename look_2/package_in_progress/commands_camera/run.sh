#!/bin/bash
# run.sh TREE SCRIPT [ARGUMENTS]: a script on the package of a tree (wt: the work tree; before: the copy of commit 87426e1 on /dev/shm/camera_e; any other
# name: a copy of that name there)
case $1 in
  wt) T=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/camera;;
  *) T=/dev/shm/camera_e/$1;;
esac
shift
export PYTHONPATH=$T/src:$T/tests MPLBACKEND=Agg SDL_VIDEODRIVER=dummy
mkdir -p /dev/shm/camera_e; cd /dev/shm/camera_e
exec nice -n 10 /opt/vev/bin/python -B "$@"
