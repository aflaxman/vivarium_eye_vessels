## 1. What was run

The queue, in the order it ran (`runs_work/run_queue.py`; one job is one training):

| stage | what | trainings | state |
|---|---|---|---|
| i | seed 0 on OCTA-500 and ROSE-1 superficial for the six superficial sets units_export_svc, trees_export_svc, units_physics_svc, trees_physics_svc, mesh_physics_svc, meshnotwigs_physics_svc | 12 | {{STAGE('i')}} |
| ii | seed 0 on Giarratano for units_export_svc and trees_export_svc | 2 | {{STAGE('ii')}} |
| iii | seed 0 on ROSE-1 deep for units_export_dvc, then units_physics_dvc | 2 | {{STAGE('iii')}} |
| iv | seed 1 on OCTA-500 and ROSE-1 superficial for units_export_svc and trees_export_svc | 4 | {{STAGE('iv')}} |
| v | the reverse test: the harness's U-Net on the real Giarratano training labels and on the real OCTA-500 training labels, applied to the six superficial sets of stage i | 2, on real labels (no ROSE) | {{STAGE('v')}} |

- The command for a set, as the task gives it: `OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1 eval/venv/bin/python -I
  eval/code/evaluate_simulated.py --set pilot/sets/<set> --tag pilot_<set> --nets unet --dev --seeds <seed>
  --tests <test>`; one call per set, test and seed, so that the queue could be ordered by test.
- Tags: `pilot_<set name>`, fresh. Every record carries the fingerprint of the images and labels it was
  made from, so these rows belong to the sets as the check left them (thin labels mended): before the
  first run all {{doc['sets_as_checked']['files']}} files of `pilot/sets/` were compared with the check's
  list of checksums of after its mend, {{'and are identical' if doc['sets_as_checked']['identical'] else 'AND DIFFER'}}.
- Before the queue: the harness's `--check-only` on the eight sets with these tags: exit 0 for all
  (`runs_work/check_only/`); the superficial sets carry one warning, for OCTA-500 (the slab).
- Records: `eval/runs_dev/dev__sim__pilot_*` ({{N_RECORDS}} files); weights of these networks, which saw
  simulated pictures only: `eval/weights/pilot_*` ({{doc['records']['pilot_weight_files']}} files); the
  harness's own tables with these rows: `eval/results_dev.md`. The harness's code, the sets and the
  repository were not changed.
- After the trainings, without any further training: `runs_work/diagnose.py` (each saved network on the
  development images again: it reproduces its record to {{REPRO()}} or better in every score of every image; then the
  readings of sections 6 and 8), `runs_work/sheets.py`, `runs_work/collect.py` (the numbers of this file).

