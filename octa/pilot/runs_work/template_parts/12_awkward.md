## 10. What went wrong or was awkward on the path

Nothing failed: every job of the queue ended with its record, and every saved network gives its record
again. What follows is what a later run on new sets should know. In order of weight.

**The sets and their labels**

1. *The `large` label teaches a network to stop at the main trunks.* Trained on a cut by lumen
   (19.8 um) that the picture does not show, the six networks mark {{XR(SVC6, 'octa500_3m', 'pred_fraction')}}
   of a real OCTA-500 image against the graders' {{X('units_export_svc', 'octa500_3m', 'label_fraction')}},
   and this operating point, not the pictures' worth, orders the rows of the one test that can tell
   simulators apart (section 6); the reverse test points the same way (section 7), and the slab of the
   test images may add to it. The next sets need a `large` rule that follows what a picture shows,
   and the rule should be tried on training-part images before 20 trainings depend on it.
2. *The deep ring rule rewards the worse picture.* The row of the thin-volume deep set is the best of
   this pilot because its network could not learn its own label and kept the band round the zone
   (section 8). Until the deep rule traces what a grader would trace and marks only what an acquisition
   shows, a deep row cannot be read as a property of a simulator.
3. *The picture-plane label's excess is hidden, not absent.* On ROSE-1 the count of marked pixels
   comes out right for the wrong reason (section 6); the predicted-against-labelled fraction alone
   would have passed it.
4. *`pilot/sets.md` still carries the numbers of `labels/thin` from before the check mended the lines*
   (it does not say so itself; `meta.json` and `pilot/check.md` do). The records were made from the
   mended files: "the set's own label marks" in the tables above is measured by the harness on the 116
   training pictures and agrees with the check's table of after the mend (thick or thin of
   units_export_svc: {{OWN('units_export_svc', 'rose1_svc')}}).
5. *The threshold of a set comes from 12 pictures of three eyes.* It came out at
   {{min(t for test in ('octa500_3m', 'rose1_svc', 'giarratano') for r in doc['tests'][test]['rows'] for t in r['thresholds'])}}
   to {{max(t for test in ('octa500_3m', 'rose1_svc', 'giarratano') for r in doc['tests'][test]['rows'] for t in r['thresholds'])}}
   for every superficial run and at {{REC('units_physics_dvc', 'rose1_dvc', 'thresholds')[0]}} and
   {{REC('units_export_dvc', 'rose1_dvc', 'thresholds')[0]}} for the two deep runs, the last at the top of
   the grid.

**The harness**

6. *Its tables cannot tell an operating point from a ranking.* A row gives the score at one threshold
   and the two fractions. On OCTA-500 that hid that the prototypes rank pixels as well as the earlier
   simulator (section 6). A column that does not depend on the threshold (the Dice at the label's
   number of pixels, as `runs_work/diagnose.py` computes it from the saved weights, or the best
   threshold on the validation part as a marked diagnosis) would have shown it in the first table.
7. *The grid of thresholds ends too early at both ends for sets like these:* on OCTA-500 the best
   threshold on the real images is the lowest of the grid
   ({{min(dia(n, 'octa500_3m')['oracle_threshold'] for n in SVC6)}}) for
   {{sum(1 for n in SVC6 if dia(n, 'octa500_3m')['oracle_threshold'] == 0.05)}} of the six sets, and the
   top ({{REC('units_export_dvc', 'rose1_dvc', 'thresholds')[0]}}) was chosen for units_export_dvc.
8. *No way to train on real labels and keep the network.* `experiments.supervised()` scores the test
   part and saves no weights, so the reverse test could not be a call of the harness; it is
   `runs_work/reverse_test.py`, which runs the harness's own lines without the test part
   (section 7: {{REVERSE_SAME()}}).
9. *Every `--dev` call writes `eval/results_dev.md` and `.json` anew, in place.* With two calls at a
   time the later writer can lack the other's row. {{RACE_NOTE()}}
10. *The log of a call stays empty until its first training has ended:* the first lines are printed
    without flushing. No effect on a number.
11. *`train_time_s` in a record is wall time.* On a shared machine it measures the neighbours:
    {{f"{doc['compute']['wall_s_per_simulated_training']['min']:.0f}"}} to
    {{f"{doc['compute']['wall_s_per_simulated_training']['max']:.0f}"}} s of wall time for
    {{f"{min(j['cpu_user_s'] + j['cpu_sys_s'] for j in doc['compute']['jobs'] if j['kind'] == 'simulated'):.0f}"}} to
    {{f"{max(j['cpu_user_s'] + j['cpu_sys_s'] for j in doc['compute']['jobs'] if j['kind'] == 'simulated'):.0f}"}}
    s of CPU here, and for the {{doc['compute']['jobs_paused']}} jobs that this queue paused it holds the
    pause ({{', '.join(f"{j['set']} on {j['test']}: {j['paused_s']:.0f} s" for j in doc['compute']['jobs'] if j['pauses'])}}).
    `runs_work/logs/queue_jobs.jsonl` has CPU time and pauses per job.
12. *A network scored from its weights file is not bit for bit the network scored after training:* the
    pilot's records are reproduced to {{REPRO()}} or better in every score of every image, the bar's
    exactly (the verification of the harness had noted the fourth or fifth digit).
13. *The harness's own check does not pass after a development run.* `eval/code/check_protocol.py`
    (it compares the harness's tables and protocol with its records and writes nothing), run after the
    queue: {{doc['checks']['check_protocol']['passed']}} checks passed,
    {{doc['checks']['check_protocol']['failed']}} failed:
    "{{doc['checks']['check_protocol']['failed_lines'][0].replace('FAIL ', '')}}". The protocol's text is
    filled from the development records too: the rows "development: simulated" of its table of run
    times and the sum under it (section 8), and the list of spreads between seeds in section 9.4, which
    would now name `pilot_trees_export_svc` and `pilot_units_export_svc`. So every `--dev` run of a new
    set leaves `protocol.md` behind its own template until `fill_protocol.py` is run, while the protocol
    says of the development mode (section 6) that it does not touch the protocol. The difference is
    {{doc['checks']['protocol_diff']['lines_removed']}} lines for {{doc['checks']['protocol_diff']['lines_added']}}
    (`runs_work/logs/protocol_diff_after_pilot.txt`, made in memory, nothing written). I did not run
    `fill_protocol.py`: it rewrites the harness's protocol and would put rows of prototype sets into it;
    whoever owns the protocol should decide whether they belong there or whether its template should
    take the bar's records only. The checks that concern this run pass: `results_dev.json` is what the
    records of the development mode give, `results_dev.md` is its rendering, and the saved weights all
    come from runs on simulated images alone.

**The queue and the machine**

14. The load rule cost time, not results: other sessions' work shared the machine throughout.
    {{doc['compute']['started_beside_another_job']}} of the {{doc['compute']['job_starts']}} jobs could be
    started beside another, the last of them at {{doc['compute']['last_start_beside_another_job']}}; every
    later job ran alone, at a load average of up to
    {{f"{max(j['load_at_start'] for j in doc['compute']['jobs']):.1f}"}} (section 12). A background command
    ends after two hours here; the queue is resumable and stage v was started as a second call; no job
    was cut off.
15. My own diagnosis run at 08:58 raised the load above 3 and made the queue pause a job for 100 s.
    Inference beside the queue was run at low priority afterwards.

**The report**

16. Most comparisons of this run are one training against one, and the second seed showed that this
    can be worth little: it moved the rows of units_export_svc by
    {{pts(max(SEEDR('units_export_svc', t) for t in ('octa500_3m', 'rose1_svc')))}} points and those of
    trees_export_svc by up to {{pts(max(SEEDR('trees_export_svc', t) for t in ('octa500_3m', 'rose1_svc')))}}
    (section 4). Which kind a set is cannot be told beforehand; a comparison of sets needs two trainings
    of each at least, as the protocol asks.
17. The whole development part is home ground for label rules, and the ROSE-1 rows are not free of
    the test pictures (section 2). Neither can be mended by a run; both have to stand beside the
    numbers.

