#!/bin/bash
# build the 3 mm field of a seed, draw its beds, render it through the instrument beside a real scan
seed=$1; tag=$2; real=${3:-10-19/1/ojo derecho}
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts
./py.sh work/make1.py $seed 3.0 $tag | cut -c1-330
PYTHONPATH= /opt/vev/bin/python -B work/render1.py /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work/nets/${seed}_$tag $tag "$real"
