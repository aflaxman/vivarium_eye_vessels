#!/bin/bash
# The interpreter and paths of the trial: the package (read only), the kit, one thread per library.
HERE=$(cd "$(dirname "$0")/.." && pwd)
KIT=$(cd "$HERE/../../kit" && pwd)
export PYTHONPATH=/home/user/vivarium_eye_vessels/src:$KIT${EXTRA_PYTHONPATH:+:$EXTRA_PYTHONPATH}
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
exec /opt/vev/bin/python "$@"
