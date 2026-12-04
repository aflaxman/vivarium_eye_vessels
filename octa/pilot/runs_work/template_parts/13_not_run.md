## 11. Not run

The coordinator's queue was run and nothing after it. Not run:

{{T('not_run')}}

## 12. Compute

- {{doc['compute']['simulated_trainings']}} trainings on simulated sets and
  {{doc['compute']['reverse_trainings']}} on real labels, from {{doc['compute']['first_start'][11:16]}} to
  {{doc['compute']['last_end'][11:16]}} UTC; {{minutes(doc['compute']['cpu_s_total'])}} minutes of CPU in the
  training jobs (sum of their wall times {{minutes(doc['compute']['wall_s_sum_of_jobs'])}} minutes, of which
  {{minutes(doc['compute']['paused_s_total'])}} paused). A training on a simulated set took
  {{f"{doc['compute']['wall_s_per_simulated_training']['min']:.0f}"}} to
  {{f"{doc['compute']['wall_s_per_simulated_training']['max']:.0f}"}} s of wall time
  (mean {{f"{doc['compute']['wall_s_per_simulated_training']['mean']:.0f}"}} s) with its scoring of the
  development part; the largest process held {{f"{doc['compute']['peak_rss_mb_max']:.0f}"}} MB.
- One thread per process (`OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1`), at most two training processes at a
  time and one while the load average was above 3: the queue started a second job only at a load of 2.0
  or less and stopped it (SIGSTOP) while the load was above 3.0; {{doc['compute']['jobs_paused']}} jobs
  were paused so. Other sessions' work shared the machine throughout: the load average was above 3 at
  the start of {{sum(1 for j in doc['compute']['jobs'] if j['load_at_start'] > 3.0)}} of the
  {{len(doc['compute']['jobs'])}} jobs (highest {{f"{max(j['load_at_start'] for j in doc['compute']['jobs']):.1f}"}}),
  and {{sum(1 for j in doc['compute']['jobs'] if j['load_at_start'] <= 2.0)}} jobs started at a load of 2.0
  or less.
- {{'No job failed and none had to be run again.' if doc['compute']['n_jobs_failed_or_cut'] == 0 else str(doc['compute']['n_jobs_failed_or_cut']) + ' start(s) of a job failed or were cut off; those jobs were run again from their start.'}}
- Diagnoses, sheets and the application of the reverse test are inference only (seconds per network
  and set) and ran at low priority beside the queue.

{{T('jobs')}}

## 13. Files

| what | where |
|---|---|
| this report, and its numbers | `pilot/results.md`, `pilot/results.json` |
| running log: every hypothesis, what was run, what came out | `pilot/runs_log.md` |
| scripts (queue, reverse test, diagnosis, sheets, collection, tables, report text; the checks of the harness's table and folders) | `pilot/runs_work/` (`run_queue.py`, `reverse_test.py`, `diagnose.py`, `sheets.py`, `collect.py`, `tables.py`, `write_report.py`, `template_parts/`; `check_only.sh`, `check_tables.py`, `check_untouched.sh`) |
| logs of the queue and of every job; checksums of the harness's folders and of the sets before and after the run; the harness's consistency check after the run and the difference of its protocol | `pilot/runs_work/logs/` (`queue.log`, `queue_jobs.jsonl`, `eval_untouched.json`, `check_protocol_after_pilot.log`, `protocol_diff_after_pilot.txt`) |
| the harness's check of the eight sets | `pilot/runs_work/check_only/` |
| diagnoses per record (numbers only) | `pilot/runs_work/diagnose/` |
| reverse test: records per network and set; weights of the two networks trained on real open labels (Giarratano, OCTA-500; no ROSE) | `pilot/runs_work/reverse/`, `pilot/runs_work/reverse/weights/` |
| sheets without ROSE images | `pilot/runs_sheets/` |
| sheets that show ROSE-1 images (restricted: not to leave that folder) | `restricted/_sheets/pilot/runs_real_rose1_svc__best_and_worst.png`, `..._crop.png`, `runs_real_rose1_dvc__units.png` |
| the harness's records of these runs, its weights (networks trained on simulated pictures only), its tables | `eval/runs_dev/dev__sim__pilot_*`, `eval/weights/pilot_*`, `eval/results_dev.md`, `eval/results_dev.json` |

No weights of a network that saw ROSE images or labels exist: the 20 networks of the harness saw
simulated pictures only, and the two networks of the reverse test saw Giarratano and OCTA-500. No ROSE
image or label is under `pilot/`; the JSON files under `pilot/` hold numbers measured on ROSE-1 (Ma et
al. 2021, IEEE Trans Med Imaging 40:928-939), no picture.
