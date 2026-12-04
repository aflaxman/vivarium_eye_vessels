#!/bin/bash
# Build networks of further eyes with unchanged copies of the three prototypes (one process at
# a time), into the judge's work folder. Usage: build_more.sh DESIGN SEED CX CY SIDE NAME
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
W=$S/design/judging/anatomy_work
design=$1; seed=$2; cx=$3; cy=$4; side=$5; name=$6
export PYTHONPATH=/home/user/vivarium_eye_vessels/src:$S/design/kit:$W/build/$design/proto
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd $W/build/$design/proto || exit 1
out=$W/more/$design/$name
case $design in
  mesh) /opt/vev/bin/python build.py $seed $cx $cy $side $out > $out.log 2>&1 ;;
  units) /opt/vev/bin/python -c "
import assemble as A
A.make($seed, ($cx, $cy), $side, 0.6, prefix='$out')
" > $out.log 2>&1 ;;
  growth) /opt/vev/bin/python make_network.py $seed $cx $cy $side $out $W/build/cache_shared > $out.log 2>&1 ;;
esac
echo "$design $name exit $?"
