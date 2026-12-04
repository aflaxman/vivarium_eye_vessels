#!/bin/bash
# Everything, in order, one process at a time. Every stage skips what exists, so this can be started
# again after an interruption and goes on where it stopped.
#     run_all.sh                 all stages
#     run_all.sh FIRST [LAST]    stages FIRST to LAST (1 eyes, 2 networks, 3 export renders, 4 response tables,
#                                5 physics renders, 6 meta and fractions, 7 harness check, 8 sheets)
#     PHYSICS_NETWORKS="units growth" run_all.sh 5 5     stage 5 for the named networks only (EXPORT_NETWORKS: stage 3)
# A run in the background of the pilot's session is stopped after two hours; the renders of stage 5 take
# longer than that together, so they were run in two parts.
# Progress: work/logs/run_all.log (one line per stage and eye), and the log of each stage beside it.
HERE=$(cd "$(dirname "$0")" && pwd)
PILOT=$(cd "$HERE/.." && pwd)
LOGS=$PILOT/work/logs
mkdir -p "$LOGS"
cd "$HERE" || exit 1
FIRST=${1:-1}
LAST=${2:-8}
SEEDS=$(seq 6001 6032)
PLAIN="/opt/vev/bin/python -I -B"   # the export prototype asks for -I -B; the stages without the package use it too
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1

note() { echo "$(date +%T) $*" >> "$LOGS/run_all.log"; }
stage() { [ "$FIRST" -le "$1" ] && [ "$LAST" -ge "$1" ]; }

if stage 1; then
  note "stage 1: eyes"
  ./py.sh 01_grow_eyes.py >> "$LOGS/01_grow_eyes.log" 2>&1 || note "stage 1 FAILED"
fi
if stage 2; then
  for N in mesh units growth meshnotwigs trees; do
    note "stage 2: networks $N"
    ./py.sh 02_build_networks.py $N $SEEDS >> "$LOGS/02_build_networks.log" 2>&1 || note "stage 2 FAILED for $N"
  done
fi
if stage 3; then
  for N in ${EXPORT_NETWORKS:-mesh units growth trees}; do
    note "stage 3: export renders of $N"
    for S in $SEEDS; do
      $PLAIN 04_render_export.py render $N $S >> "$LOGS/04_render_export.log" 2>&1 || note "stage 3 FAILED for $N $S"
    done
  done
fi
if stage 4; then
  note "stage 4: response tables of the thin-volume instrument"
  ./py.sh 03_render_physics.py responses >> "$LOGS/03_responses.log" 2>&1 || note "stage 4 FAILED"
fi
if stage 5; then
  for N in ${PHYSICS_NETWORKS:-mesh units growth trees meshnotwigs}; do
    note "stage 5: physics renders of $N"
    for S in $SEEDS; do
      ./py.sh 03_render_physics.py render $N $S >> "$LOGS/03_render_physics.log" 2>&1 || note "stage 5 FAILED for $N $S"
    done
  done
fi
if stage 6; then
  note "stage 6: meta.json and fractions"
  $PLAIN 05_finish_sets.py > "$LOGS/05_finish_sets.log" 2>&1 || note "stage 6 FAILED"
fi
if stage 7; then
  note "stage 7: the harness's check of every set"
  ./06_check_sets.sh > "$LOGS/06_check_sets.log" 2>&1 || note "stage 7 FAILED"
fi
if stage 8; then
  note "stage 8: sheets"
  for M in "instruments 6001 1" "giarratano 6001 1" "random 8"; do
    $PLAIN 07_sheets.py $M >> "$LOGS/07_sheets.log" 2>&1 || note "stage 8 FAILED for $M"
  done
fi
note "done (stages $FIRST to $LAST)"
