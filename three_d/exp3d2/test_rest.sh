#!/bin/bash
# After the test eyes are grown: their truth, two scans of each, the answers of all networks and of the method without training. The reading is made by hand, once.
cd SCRATCH/t3d
while kill -0 18127 2>/dev/null; do sleep 5; done
[ -s data/test_eyes.json ] || { echo "no test eyes" ; exit 1; }
export OMP_NUM_THREADS=1
JOBS=3 /opt/vev/bin/python -B code/data.py truth _ test || exit 1
JOBS=3 /opt/vev/bin/python -B code/data.py scans test held test 2 || exit 1
NAMES=""
for s in 201 202 203 204 205 206; do NAMES="$NAMES random_s$s held_s$s"; done
for s in 201 202 203; do NAMES="$NAMES random_s${s}_8000 held_s${s}_8000"; done
JOBS=3 /opt/vml/bin/python -B code/evaluate.py answers test held $NAMES || exit 1
date -u +%FT%TZ
echo "all answers counted"
