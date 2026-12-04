#!/bin/bash
# The interpreter and paths of the stages that need the package and the interchange kit. The package is
# the snapshot of commit c632059 (package_c632059/src, made with "git archive"): the commit the eyes were
# grown with. The working tree of the repository changed while the pilot ran (log.md, 01:42).
# The stages:
# growing the eyes, the three capillary prototypes, the thin-volume instrument. One thread per library,
# because the machine is shared. An extra folder for the import path: EXTRA_PYTHONPATH.
HERE=$(cd "$(dirname "$0")" && pwd)
export PYTHONPATH=$HERE/package_c632059/src:$HERE/proto/kit:$HERE${EXTRA_PYTHONPATH:+:$EXTRA_PYTHONPATH}
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
exec /opt/vev/bin/python "$@"
