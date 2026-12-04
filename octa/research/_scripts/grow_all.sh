#!/bin/bash
# Grow the eyes of the given seeds one process at a time and record cost.
# Usage: grow_all.sh OUT_JSONL SEED [SEED ...]
set -u
HERE=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/research/_scripts
CACHE=$HERE/cache
OUT=$1
shift
export PYTHONPATH=/home/user/vivarium_eye_vessels/src SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1
PY=/opt/vev/bin/python
: > "$OUT"
$PY $HERE/grow_one.py 0 baseline $CACHE >> "$OUT"
for seed in "$@"; do
  $PY $HERE/grow_one.py $seed growth $CACHE >> "$OUT"
  $PY $HERE/grow_one.py $seed geometry $CACHE >> "$OUT"
done
echo done >> "$OUT"
