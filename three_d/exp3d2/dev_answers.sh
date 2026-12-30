#!/bin/bash
# the counts on the development scans, of the networks that are done; files that exist are skipped
cd SCRATCH/t3d
export OMP_NUM_THREADS=1 JOBS=2
R=""; for n in 201 202 203 204 205 206 201_8000 202_8000 203_8000; do [ -f runs/random_s$n/weights.pt ] && [ ! -f scores/dev_random/random_s$n.npz ] && R="$R random_s$n"; done
H=""; for n in 201 202 203 204 205 206 201_8000 202_8000 203_8000; do [ -f runs/held_s$n/weights.pt ] && [ ! -f scores/dev_held/held_s$n.npz ] && H="$H held_s$n"; done
date -u +%T; /opt/vml/bin/python -B code/evaluate.py answers dev held $H; date -u +%T; /opt/vml/bin/python -B code/evaluate.py answers dev random $R; date -u +%T
