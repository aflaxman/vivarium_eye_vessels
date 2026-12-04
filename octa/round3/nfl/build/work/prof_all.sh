#!/bin/bash
# profile.py on a list of networks: prof_all.sh TAG prefix...
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl/build
tag=$1; shift
for p in "$@"; do flock $B/work/.lock $B/py.sh $B/work/bedprofile.py $p $B/work/profile/${tag}_$(basename $p).json | grep -v "rings:\|slab:" ; done
