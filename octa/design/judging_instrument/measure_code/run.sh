#!/bin/bash
# One job, one process. Usage: run.sh physics JOBS.json | export JOBS.json | real DEVICE | rendered TAG PROTO
#                               | bench PROTO OUT.json [tests...] | py SCRIPT [args...]
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
J=$S/design/judging_instrument
cd $J || exit 1
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
kind=$1; shift
case $kind in
  physics)  PYTHONPATH=/home/user/vivarium_eye_vessels/src:$S/design/kit /opt/vev/bin/python measure_code/render_batch.py physics "$@" ;;
  export)   /opt/vev/bin/python -I -B measure_code/render_batch.py export "$@" ;;
  real)     /opt/vev/bin/python -I -B measure_code/measure_run.py real "$@" ;;
  rendered) /opt/vev/bin/python -I -B measure_code/measure_run.py rendered "$@" ;;
  bench)    proto=$1; if [ "$proto" = physics ]; then PYTHONPATH=/home/user/vivarium_eye_vessels/src:$S/design/kit /opt/vev/bin/python measure_code/bench.py "$@"; else /opt/vev/bin/python -I -B measure_code/bench.py "$@"; fi ;;
  py)       /opt/vev/bin/python -I -B "$@" ;;
  *) echo "unknown job kind $kind"; exit 2 ;;
esac
