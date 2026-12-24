#!/bin/bash
# snapshot.sh: a copy of the sources that are worked on, for runs that go on while the tree changes
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
rm -rf /dev/shm/deep_d/snap && mkdir -p /dev/shm/deep_d/snap/src
cp -r $S/wt/joined/src/vivarium_eye_vessels /dev/shm/deep_d/snap/src/
find /dev/shm/deep_d/snap -name __pycache__ -prune -exec rm -rf {} +
