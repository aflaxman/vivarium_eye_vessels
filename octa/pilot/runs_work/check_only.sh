#!/bin/bash
# The harness's own layout check (--check-only: nothing is trained, no record is written) for the
# eight sets of this run's queue, with the tags the runs will use and the tests each is meant for.
set -u
. "$(dirname "$0")/env.sh"
out=$WORK/check_only
mkdir -p "$out"
: > "$out/summary.txt"
for s in units_export_svc trees_export_svc units_physics_svc trees_physics_svc mesh_physics_svc meshnotwigs_physics_svc units_export_dvc units_physics_dvc; do
  case $s in *_svc) tests=giarratano,rose1_svc,octa500_3m ;; *) tests=rose1_dvc ;; esac
  "$PY" -I "$CODE/evaluate_simulated.py" --set "$SETS/$s" --tag "$(tag_of $s)" --nets unet --dev --seeds 0 --tests $tests --check-only > "$out/$s.txt" 2>&1
  rc=$?
  echo "$s exit $rc: $(head -1 "$out/$s.txt")" >> "$out/summary.txt"
done
cat "$out/summary.txt"
