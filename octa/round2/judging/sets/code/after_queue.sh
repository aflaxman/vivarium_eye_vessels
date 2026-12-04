#!/bin/bash
# The steps after the queue, one process at a time, each started only when the load average is 4 or less.
#     after_queue.sh a     integrity of the 24 sets; what the rendered pictures show (large2_measure sim); the cut (calibrate)
#     after_queue.sh b     the sets of the second rule and their measurements; labels measured; meta.json; the harness's check;
#                          registration; integrity again; pictures measured; sheets; tables
# Every step is idempotent or resumable; a step that fails stops the run. Log: work/logs/after_queue.log
HERE=$(cd "$(dirname "$0")" && pwd)
WORK=$(cd "$HERE/../work" && pwd)
export MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY="/opt/vev/bin/python -I -B"
LOG=$WORK/logs/after_queue.log
cd "$HERE"
step() {
  while pgrep -f 'run_queue.py|build_network.py|render_sets.py' > /dev/null; do sleep 5; done
  while [ "$(awk '{print ($1 > 4.0) ? 1 : 0}' /proc/loadavg)" = 1 ]; do sleep 15; done
  echo "$(date -u +%H:%M:%S) START $*" >> "$LOG"
  local t0=$(date +%s)
  "$@" >> "$LOG" 2>&1
  local code=$?
  echo "$(date -u +%H:%M:%S) END exit $code after $(( $(date +%s) - t0 )) s: $*" >> "$LOG"
  if [ $code -ne 0 ]; then echo "STEP FAILED (exit $code): $*"; exit 1; fi
}
case "$1" in
  a)
    step $PY integrity.py
    step $PY large2_measure.py sim units loss
    step $PY large2_measure.py sim sprouts loss
    step $PY large2_rule.py calibrate
    ;;
  b)
    step $PY large2_rule.py sets
    step $PY large2_measure.py add-label units loss large2=r2_units_loss_inner_large2
    step $PY large2_measure.py add-label sprouts loss large2=r2_sprouts_loss_inner_large2
    step $PY large2_rule.py try-sim
    step $PY measure_labels.py sets
    step $PY finish_sets.py
    step ./check_sets.sh
    step $PY registration.py
    step $PY integrity.py
    step $PY visibility.py real
    step $PY visibility.py sets
    step $PY measure_pictures.py sets
    step $PY sheets.py sets
    step $PY sheets.py large2-real
    step $PY sheets.py large2-sim
    step $PY tables.py
    ;;
  *) echo "after_queue.sh a | b"; exit 2 ;;
esac
echo "after_queue.sh $1: all steps done"
