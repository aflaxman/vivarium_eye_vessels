#!/bin/bash
# tests.sh ARGUMENTS OF PYTEST: tests of the work tree
WT=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/camera
mkdir -p /dev/shm/camera_e; cd $WT; export PYTHONPATH=$WT/src
exec nice -n 10 /opt/vev/bin/python -B -m pytest -q -p no:cacheprovider --basetemp=/dev/shm/camera_e/tmp "$@"
