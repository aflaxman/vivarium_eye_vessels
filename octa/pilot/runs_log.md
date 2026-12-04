# Running log of the pilot's runs (3 December 2026)

One entry per step: what was expected (H), what was run (R), what came out (O). Times are the
machine's clock (UTC). Scripts: `pilot/runs_work/`; their logs: `pilot/runs_work/logs/`; the harness
writes its own records (`eval/runs_dev/dev__sim__pilot_*`), weights (`eval/weights/pilot_*`, networks
trained on simulated pictures alone) and tables (`eval/results_dev.*`). Report: `pilot/results.md`,
`pilot/results.json`.

## 08:21 Reading, and the scope

Read in full: `pilot/sets.md`, `pilot/check.md`, `restricted/README.txt`, `eval/code/README.md`,
`eval/results_dev.md`, protocol sections 6, 9.3, 9.4 and 11, the harness's `evaluate_simulated.py`,
`experiments.py`, `train.py`, `simset.py`, `datasets.py`, `metrics.py`, `models.py`, `paths.py`,
`report_dev.py`, and the end of `eval/verify/worklog.md` (what the pilot should keep in mind).

Scope set by the coordinator (it overrides the numbered steps of the task): both instrument
prototypes are superseded and the capillary patterns are being redesigned, so this pilot chooses
nothing. It shakes down the path (set, harness, report, verification) and gives a "before"
measurement. The queue, in this order, and nothing after it:

| stage | what | trainings |
|---|---|---|
| i | seed 0 on octa500_3m and rose1_svc for units_export_svc, trees_export_svc, units_physics_svc, trees_physics_svc, mesh_physics_svc, meshnotwigs_physics_svc | 12 |
| ii | seed 0 on giarratano for units_export_svc, trees_export_svc | 2 |
| iii | seed 0 on rose1_dvc for units_export_dvc, then units_physics_dvc | 2 |
| iv | seed 1 on octa500_3m and rose1_svc for units_export_svc, trees_export_svc | 4 |
| v | reverse test: the harness's U-Net on the real Giarratano training labels and on the OCTA-500 training labels, applied to the six superficial sets of (i) | 2 (on real labels, no ROSE) |

Development mode only; no test part is scored; no few-label run. Everything else (the other ten
sets, further seeds, the full-resolution network, the test mode) is outside the scope.

## 08:23 State before anything was run

- No record, weight or log of a pilot run existed (`eval/runs_dev/`: the 29 records of the bar;
  `eval/weights/`: 21 files of the earlier simulator and the null set; no `pilot/runs_*`).
- Checksums taken before the first run: `logs/eval_md5_before.txt` (186 + 29 + 21 files of
  `eval/runs`, `runs_dev`, `weights`), `logs/eval_code_md5_before.txt` (the harness's code and
  tables), `logs/sets_sha256_before.txt` (8,082 files of the 18 sets).
- H: the sets are the ones the check left (thin labels mended). R: sha256 of every file of
  `pilot/sets/` against `pilot/check/out/sha256_sets_after_fix.txt`. O: identical, 8,082 of 8,082.
- Machine: 4 cores (Xeon 2.1 GHz), 15.7 GB, 7.5 GB free, 14 GB of disk free; load average 2.8 to
  3.1 at 08:22 (another session's job, `compare_with_prototype.py`, at 187 % CPU), 0.3 at 08:27.
- Harness environment: Python 3.11.18, torch 2.15.0+cpu, numpy 2.4.6, scipy 1.17.1, skimage 0.26.0,
  Pillow 13.0.0; no matplotlib in it (sheets are made with Pillow).

## 08:25 The harness's check of the eight sets of the queue

- H: all eight pass with the tags of the runs (`pilot_<set name>`; fresh, no record carries them).
- R: `runs_work/check_only.sh`: `evaluate_simulated.py --set ... --tag pilot_<set> --nets unet --dev
  --seeds 0 --tests <tests> --check-only`, 16 s for the eight.
- O: exit 0 for all eight (`runs_work/check_only/summary.txt`). Superficial sets: label policies
  all, large, thick_thin, thin, thick; one warning, for octa500_3m ("slab of the set is svc, of the
  test set inner_retina"). Deep sets: policy thin, no warning. The check wrote nothing.
- The other ten sets were not checked again by this run (outside the scope); the check of the sets
  ran the same command on all 18 at 08:17 (exit 0).

## 08:27 The queue

`runs_work/run_queue.py`: one job is one training (one set, one test, one seed; U-Net; one thread:
`OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1`), in the order of the table above, set by set within (i)
(octa500_3m, then rose1_svc), so that an early stop leaves pairs. A job with a record is skipped; a
job that was cut off starts again. Load rule: one job always; a second only while the 1-minute load
average is at most 2.0, and it is stopped (SIGSTOP) while the load is above 3.0. Per job the driver
logs wall time, pauses, CPU time and peak memory from the system (`logs/queue_jobs.jsonl`).

## 08:27 Queue started (stages i to iv); scripts written while it runs

- R: `run_queue.py --stages i,ii,iii,iv` in the background (limit of a background command here: two
  hours; the queue is resumable). Stage v is started when `reverse_test.py` has been tried.
- Awkward 1: the harness prints the first lines of a call without flushing, so the log of a job
  stays empty until its training has ended (four minutes). No effect on a number.
- Awkward 2: every `--dev` call ends by writing `eval/results_dev.md` and `.json` anew, in place.
  With two calls at a time the later writer can have read the records before the other's record was
  there. To be checked at the end; `report_dev.py` is run once after the last job in any case.
- Scripts written meanwhile (none trains anything but `reverse_test.py train`):
  - `reverse_test.py`: stage v. Trains the harness's U-Net on real labels with the harness's own
    lines (`train.set_seed`, `models.build`, `train.make_items`, `train.fit`,
    `train.choose_threshold` on the real validation part: the lines of `train.run_and_score` that
    `experiments.supervised` calls, with `STEPS_FULL`, `LR_SCRATCH`, seed 0) but without loading or
    scoring the test part, which `supervised()` would do; the harness has no call that trains on
    real labels and keeps the network. Then applies it to the simulated pictures and scores with
    `train.evaluate` (the harness's `metrics.score`).
    H: the Giarratano network has only seen regions of 91 x 91 px standardised by their own grey
    values, so a 304 px picture standardised as a whole is not what it was trained on. Decision:
    read every picture as nine tiles of 91 px (3 x 3 about the middle) as well as whole, and take
    the tiles as the like-for-like reading.
  - `diagnose.py`: loads each saved network (trained on simulated pictures alone), scores the real
    development part again (must reproduce the record), and measures: the score at every threshold
    of the grid; the Dice when the network marks exactly as many pixels as the label of each image
    ("break-even": the label policy's density taken out); where marks and misses lie.
  - `sheets.py`, `collect.py` (writes `pilot/results.json`).
- Trial of the parts of `reverse_test.py` that need no training (`trial_reverse_parts.py`: an
  untrained network on two pictures; helpers on known answers): runs; the largest label-free disc
  of an empty 91 px region is 46 px, with one labelled border row 45 px; `share` gives 0.5 on a
  case made for it.

## 08:32 First records

- O: `units_export_svc` on OCTA-500: Dice 0.718 (marks 0.038 of the pixels, graders 0.066);
  on ROSE-1 superficial 0.694 (marks 0.207, graders 0.197). 229 s and 219 s of training, two jobs
  at a time, peak 706 and 640 MB.
- R: `diagnose.py --only pilot_units_export_svc` (inference, 24 s). O: the record's scores are
  reproduced from the weights file to 1.5e-4. On OCTA-500 the network marks next to nothing that
  the graders did not (0.4 % of its centre line is farther than 3 px from a labelled line) and
  misses 37 % of the labelled lines; the missed ones are the dimmer ones (grey 1.8 sd above the
  image mean against 2.4 sd for the found ones). No threshold of the grid makes it mark enough
  (0.047 of the pixels at 0.05); marking as many pixels as the label, its Dice would be 0.805.
  H from this: the cut of the `large` label by lumen (19.8 um) teaches "only the main trunks",
  and the graders of OCTA-500 marked finer branches as well; the picture-plane capillaries, drawn
  as bright as wide vessels, may add to it. To be held against the trees-only set and the other
  instrument when their records are in.
- R: `sheets.py real octa500_3m pilot_units_export_svc,kreitner --name trial_octa500` and a look
  at the sheet. O: as the numbers say: main trunks marked, at about the graders' width; the finer
  labelled branches missed (blue); almost no red. The earlier simulator's network marks more
  branches and draws them wider than the strokes (red rims).

## 08:33 to 09:05 Stage i as it came in (seed 0; Dice on the whole development part)

| set | OCTA-500 (marks / graders' 0.065) | ROSE-1 superficial (marks / graders' 0.197) |
|---|---|---|
| units_export_svc | 0.718 (0.038) | 0.694 (0.207) |
| trees_export_svc | 0.705 (0.037) | 0.673 (0.225) |
| units_physics_svc | 0.721 (0.038) | 0.668 (0.200) |
| trees_physics_svc | 0.736 (0.046) | 0.668 (0.171) |
| mesh_physics_svc | 0.656 (0.033) | 0.638 (0.197) |
| meshnotwigs_physics_svc | 0.644 (0.032) | (running) |

Bar: OCTA-500 filter 0.812, earlier simulator 0.791, null set 0.611; ROSE-1 superficial 0.740, 0.687,
0.521. (ROSE-1 rows: the instruments' presets were fitted on statistics of all 39 ROSE-1 pictures
of the slab, the 9 test pictures among them, and the prototypes' label constants on all 39 labels.)

- H (before the records): capillaries help on both tests. O: not so simply. Picture plane: units
  above trees by 1.4 and 2.1 points. Thin volume: trees ABOVE units by 1.5 points on OCTA-500 and
  level on ROSE-1; mesh 6.5 and 3.0 points below units. One seed each: the second seed of stage iv
  will say what a point is worth here.
- H: on OCTA-500 the order of the sets follows how much they mark, not how well they rank pixels.
  R: `diagnose.py` on the nine records that existed at 08:58 and on the bar's U-Nets of seed 0
  (kreitner, nullcurves, kreitnerstroke; inference only, at low priority). O: yes.

  | trained on | marks | Dice at its threshold | best threshold of the grid (uses real labels) | Dice at the label's number of pixels |
  |---|---|---|---|---|
  | units_export_svc | 0.038 | 0.718 | 0.779 (at 0.05) | 0.805 |
  | trees_export_svc | 0.037 | 0.705 | 0.774 (at 0.05) | 0.783 |
  | units_physics_svc | 0.038 | 0.721 | 0.784 (at 0.05) | 0.817 |
  | trees_physics_svc | 0.046 | 0.736 | 0.760 (at 0.1) | 0.763 |
  | mesh_physics_svc | 0.033 | 0.656 | 0.739 (at 0.05) | 0.800 |
  | earlier simulator | 0.082 | 0.788 | 0.803 (at 0.85) | 0.804 |
  | earlier simulator, stroke label | 0.060 | 0.832 | 0.834 (at 0.35) | 0.837 |
  | null set | 0.033 | 0.615 | 0.652 (at 0.1) | 0.625 |

  Marking as many pixels as the graders, the three sets with capillaries stand where the earlier
  simulator stands (0.80 to 0.82 against 0.804) and the two trees-only sets 2 to 5 points lower;
  at their own thresholds the sets with capillaries mark 0.033 to 0.038 of the pixels where the
  graders mark 0.065, and no threshold of the grid brings them up to it (the best is the lowest,
  0.05). So on this test the capillaries improve which pixels a network ranks first and make it
  mark less. On ROSE-1 superficial the three readings agree to half a point for every set: there
  the operating point is not what costs.
- The bar's networks reproduce their records exactly from the weights files (difference 0.0); the
  pilot's to 1e-4 or 2e-4 in single images (the verification's note: a network scored from its
  weights file can differ in the fourth or fifth digit from the one scored straight after training).
- Awkward 3 (of the queue, not of the harness): a job that the queue stopped while the load was
  above 3 carries the pause in the `train_time_s` of its record, which is wall time
  (trees_physics_svc on OCTA-500: 301 s with 70 s of pause; meshnotwigs_physics_svc on OCTA-500:
  333 s with 100 s). The job log (`logs/queue_jobs.jsonl`) has the pauses and the CPU time. My own
  diagnosis run at 08:58 to 09:02 raised the load above 3 and caused the second of these pauses.

## 09:05 to 09:26 End of stage i, stages ii and iii

- O (stage i, last set): `meshnotwigs_physics_svc` 0.644 on OCTA-500 (marks 0.032) and 0.642 on
  ROSE-1 superficial (marks 0.184). Against `mesh_physics_svc` (0.656, 0.638): +1.2 and -0.4
  points for the twigs. H was "no difference larger than a seed": holds as far as one seed says.
- O (stage ii, Giarratano, Dice): `units_export_svc` 0.837 (marks 0.540 of the pixels, rater
  0.415); `trees_export_svc` 0.573 (marks 0.179). Bar: filter 0.861, null set 0.836, earlier
  simulator 0.839. H: the set with capillaries is level with the null set, as the protocol says
  this test must come out; the trees-only set is far below. Both hold.
- O (stage iii, ROSE-1 deep, cl-F1@3): `units_export_dvc` 0.213 (threshold 0.95, the top of the
  grid; cl-F1@3 of single images from 0.00 to 0.50); `units_physics_dvc` 0.444 (threshold 0.7).
  Bar: filter 0.367, null set 0.190, earlier simulator 0.168.
  H (from the check of the sets): the thin-volume deep sets are the weaker ones. O: the opposite
  on the score: the thin-volume set is 23 points ahead and above the filter.
  H2: because its network learned the place of the ring and not a net. R: `diagnose.py` on both.
  O: of the marks of the thin-volume network 46 % lie in the labelled zone, which is 12 % of the
  image (it marks 0.30 of the zone and 0.06 of the rest); of the picture-plane network 19 % (0.13
  of the zone, 0.07 of the rest); of the null set 13 % and of the earlier simulator 11 % (no
  preference for the zone at all). On its own simulated validation pictures the thin-volume
  network reaches cl-F1@3 0.45 and the picture-plane one 0.70 (final training loss 0.81 against
  0.43): the thin-volume network could not learn its own label, whose lines its pictures show
  poorly, and what it kept is the band round the dark zone. H2 stands as far as these numbers go.
- R: `diagnose.py` on all 16 records (and the bar's). O, Giarratano: marking as many pixels as
  the rater, `units_export_svc` would score 0.867 (0.837 at its threshold; best threshold of the
  grid 0.9 with 0.866), the null set 0.844, the earlier simulator 0.850: three points of its Dice
  are the width of its marks. O, ROSE-1 superficial: threshold, best threshold and break-even
  agree to 0.6 points for every set; a fifth to a quarter of the marks lie neither in the thick
  label nor within a pixel of a traced line.
- R: sheets `pilot/runs_sheets/real_octa500_3m__best_and_worst*.png`,
  `real_giarratano__units_and_trees_export.png` (validation parts), looked at. O: OCTA-500: the
  trees-only network of the thin-volume instrument marks clumps of capillaries and line
  artifacts as large vessels (red patches) and finds more of the labelled branches; the networks
  of sets with capillaries mark no capillary and leave the finer labelled branches out (blue).
  Giarratano: `units_export_svc` marks nearly every labelled vessel and fills the gaps between
  neighbours (red patches), and marks grains inside the avascular zone; `trees_export_svc` marks
  the wide vessels and the edge of the zone only; the null set's network draws strokes through
  the zone.
- Load: from 09:16 the other session's work held the load average at 4.4 to 5.8; the queue kept to
  one job. A training took 320 s of wall time for 228 s of CPU.

## 09:26 to 09:47 Stage iv: the second seed

- H: a second training moves a row by less than a point, as it does for the earlier simulator's
  set (0.2 to 0.5 points in the bar), so that the differences of stage i can be read.
- O: true for one set and false for the other.

  | set | OCTA-500: seed 0 / seed 1 (marks) | ROSE-1 superficial: seed 0 / seed 1 (marks) |
  |---|---|---|
  | units_export_svc | 0.718 / 0.721 (0.038 / 0.038) | 0.694 / 0.696 (0.207 / 0.198) |
  | trees_export_svc | 0.705 / 0.657 (0.037 / 0.033) | 0.673 / 0.657 (0.225 / 0.254) |

  units_export_svc repeats to 0.2 points on both tests. trees_export_svc is 4.7 points apart on
  OCTA-500 and 1.6 on ROSE-1; more than the null set's trainings (2.4 and 2.3). Its second network
  marks less on OCTA-500 and more on ROSE-1 than its first.
- H: the spread of the trees-only set is the operating point again. R: `diagnose.py` on the four
  new records. O: partly. At the graders' number of pixels its two networks are still 2.0 points
  apart on OCTA-500 (0.783 and 0.763); those of units_export_svc 0.3 (0.805 and 0.808).
- What this does to stage i: the differences between single trainings (units against mesh in
  the thin-volume sets 6.6 and 3.0 points; trees ahead of units by 1.4 on OCTA-500; the twigs 1.2
  and -0.4) cannot be read with a yardstick of one point. The one pair with two seeds on both
  sides, units_export_svc minus trees_export_svc, is +1.4 and +6.3 points on OCTA-500 and +2.1 and
  +3.9 on ROSE-1: the sign holds, the size does not. I had written "the operating point is a
  property of a set and not an accident of one training" into the draft of the report after the
  first second seed (units_export_svc); the second (trees_export_svc) showed that to be wrong for
  that set, and the draft was corrected.
- R: `check_tables.py after_queue` (the harness's table as the last `--dev` call left it, before
  anything else wrote it). O: complete: 16 rows of the pilot with the seeds of all 20 records. The
  race of "awkward 2" did not happen (two calls at a time only until 09:05, and never two ending
  within the same seconds).
- The queue of stages i to iv ended at 09:47:20: 20 jobs, 0 failed, none cut off, inside one
  background command (limit two hours).

## 09:47 to 10:05 Stage v: the reverse test

- R: trial of the training path with 5 steps into a trial folder (removed afterwards), then
  `run_queue.py --stages v`: `reverse_test.py train giarratano` (1,000 steps, 131 s) and
  `train octa500_3m` (2,000 steps, 350 s), one after the other (load average 5.2 to 5.8).
- H: these are the networks of the harness's rows "all real labels". O: the OCTA-500 network has
  the threshold (0.3), the Dice on the validation part (0.9094788988750795) and the first and last
  losses of the harness's record `sup__octa500_3m__unet__s0` to the last digit. The Giarratano
  network has the same threshold (0.55) and 0.8836 on the validation part where the record
  `sup__giarratano__unet__s0` has 0.8844; that record is from the first session of the harness and
  carries no number of threads (the verification says that scores depend on it); mine had one.
- R: `reverse_test.py apply` (inference, 8 minutes at low priority): each network on all 128
  pictures of each of the six sets; the Giarratano network on nine tiles of 91 px per picture and
  on whole pictures.
- O, the OCTA-500 network (0.909 on real validation eyes; it marks 0.060, graders 0.062), Dice
  against the set's `large` label: units_export 0.706, trees_export 0.625, units_physics 0.751,
  trees_physics 0.696, mesh_physics 0.720, meshnotwigs_physics 0.722. It finds the labelled
  vessels (cl-rec@3 0.91 to 0.99) and marks 1.0 to 2.0 times what the label marks; 24 to 45 % of
  its centre line is away from a labelled large vessel and lies on vessels of the set's thick
  label or of the rest of its `all` label, next to nothing on background.
  H (from section 6 of the report draft): the `large` rule stops at a lumen that the pictures do
  not show, so that a network taught by it marks too little on real pictures. The reverse test is
  the same statement from the other side, and it holds: a network taught by the graders marks
  more than the rule in every set, most where there are no capillaries (2.0 and 1.7 times).
- O, the Giarratano network (0.884 on real validation regions), tiles, Dice against the set's
  `all` label: units_export 0.896; thin volume with capillaries 0.77 to 0.78; trees only 0.88 and
  0.87, with 0.48 and 0.61 in the tile at the fovea. In the thin-volume sets it finds 0.94 to 0.96
  of the wide vessels and 0.58 to 0.60 of the capillary part of the label, and the capillary label
  that it leaves out lies on pixels darker than the tile's mean (-0.3 sd): the check's finding
  (labels on what the picture does not show) by another road. In the empty middle tile of a
  trees-only picture it marks grains of noise (0.15 and 0.07 of the tile, label 0.03).
  H (before): whole pictures are not what this network was trained on. O: as whole pictures the
  sets with capillaries score 2.1 to 4.9 points lower than as tiles.
- R: sheets `pilot/runs_sheets/reverse_octa500_3m__*.png`, `reverse_giarratano__*.png`, looked at
  (e6001_a1 of each). O: as the numbers say: red continuations and side branches of the labelled
  vessels for the OCTA-500 network, most in the trees-only rows; blue patches of unmarked
  capillary label in the thin-volume rows for the Giarratano network, red specks in the empty
  middle of the trees-only rows.

## 10:05 to 10:10 After the last job: the harness's own files

- R: `eval/code/report_dev.py` once (the harness's own table writer); `check_tables.py final`.
  O: complete, 16 rows, 20 records.
- R: `eval/code/check_protocol.py` (reads only; without `--data`). H: passes. O: 138 checks
  passed, 1 failed: "protocol.md is the template filled with results.json (643 values)".
  R: the harness's `fill_protocol.render()` called in memory and compared with the file
  (`logs/protocol_diff_after_pilot.txt`; nothing written). O: 5 lines of `protocol.md` would be
  6 others: the rows "development: simulated" of the table of run times (their counts and times
  now hold the pilot's 20 records), the sum of run times (291 min would be 378), and the sentence
  of section 9.4 that lists the spread between seeds, which would now name
  `pilot_trees_export_svc` and `pilot_units_export_svc`. So the protocol's text depends on the
  development records, and any `--dev` run leaves `protocol.md` behind its template until
  `fill_protocol.py` is run, although the protocol says (section 6) that the development mode
  does not touch it. Not run by me: it would rewrite the harness's protocol with prototype rows.
- R: `check_untouched.sh`. O: of the 236 files that `eval/runs`, `runs_dev` and `weights` held
  before the run none is changed or gone; 40 new files, all the pilot's (20 records, 20 weight
  files); of the harness's code and tables only `results_dev.md` and `.json` changed; of the 8,082
  files of the sets none.

## 10:10 to 10:20 The report, and checks of its numbers

- `collect.py` writes `pilot/results.json`; `write_report.py` fills `template_parts/*.md` into
  `pilot/results.md` (every number in text and tables comes from the JSON; `--check` fails on a
  place that cannot be filled: none).
- H: my collected numbers are the harness's. R: 288 numbers of `pilot/results.json` (scores by
  part, fractions, centre-line scores, differences to the bar with their counts) against the
  harness's own `eval/results_dev.json`. O: none differs (largest difference 1e-16).
- H: the reading "Dice at the label's number of pixels" could hang on how pixels of equal
  probability are ordered, since these networks are confident. R: for seven networks, the share
  of pixels at a probability of exactly 1 or 0, and the reading under three random orders of
  tied pixels (`logs/break_even_ties.json`). O: no pixel at exactly 1 or 0 in any image; 98 to
  99 % of the probabilities of an image are distinct; the reading does not change at all between
  the orders in the mask tests. On the deep test it changes by up to 0.015 in an image; the report
  says that the column means little there.
- Corrections to the draft while the numbers came in (all before the report was first complete):
  the sentence on a steady operating point (see 09:26); "sixteen of the twenty rows are one
  training" (it is 12 of the 16 rows: 20 trainings make 16 rows of a set on a test); "the earlier
  simulator reached on one test of three" (reached on ROSE-1 superficial and level on Giarratano,
  which cannot tell); "the order is the same" for the Giarratano network on whole pictures (it is
  not: the trees-only sets move up); the best threshold on real OCTA-500 images is the lowest of
  the grid for five of the six sets, not for "the four with capillaries" only.
- Sheets looked at for section 8 and 7: OCTA-500 and Giarratano validation images
  (`pilot/runs_sheets/`), ROSE-1 superficial and deep validation images
  (`restricted/_sheets/pilot/runs_real_rose1_*.png`, three files, nowhere else), reverse test
  (`pilot/runs_sheets/reverse_*`). The trial sheet `trial_octa500.png` was removed.
- Last state: `check_untouched.sh` again (below); the machine did not restart (up since 00:22).

## 10:20 Closed

- `check_untouched.sh`, last run: of the 236 files that `eval/runs`, `runs_dev` and `weights` held
  before, none changed or gone; 40 new (20 records, 20 weight files of the pilot); `results_dev.md`
  and `.json` rewritten by the harness; no code file, no file of a set changed. `eval/protocol.md`
  is as it was (and one check of the harness fails for it: see 10:05).
- Report: `pilot/results.md` (written from `pilot/results.json`). Nothing else was run: the other
  ten sets, further seeds, the full-resolution network, the test mode and few-label runs are
  listed there as not run, outside the scope.

---

# Verification of the pilot's report (a second person; 3 December 2026, from 10:21 UTC)

Everything below this line is the log of the verification of `pilot/results.md`, appended by the person who
verifies; nothing above it was changed (the file as the colleague left it: `pilot/verify/out/state_before/
runs_log_colleague.md`, 334 lines). Form as above: what was expected (H), what was run (R), what came out (O).
Scripts: `pilot/verify/`; their outputs: `pilot/verify/out/`; logs: `pilot/verify/logs/`. Verdict:
`pilot/verify.md`.

## V 10:21 Reading; state found

Read in full: `pilot/sets.md`, `pilot/check.md`, `pilot/results.md`, this log, `restricted/README.txt`,
`eval/code/README.md`, protocol sections 1 to 6, 9.3, 9.4 and 11, and the harness's `evaluate_simulated.py`,
`experiments.py`, `train.py`, `simset.py`, `datasets.py`, `metrics.py`, `models.py`, `paths.py`, the head of
`report_dev.py`; the colleague's `run_queue.py`, `env.sh`, `logs/queue.log`, `logs/queue_jobs.jsonl`.

- State: `eval/runs_dev/` 49 records (29 of the bar, 20 `dev__sim__pilot_*`, written 08:31 to 09:47);
  `eval/weights/` 41 files (21 of the bar, 20 `pilot_*`); `pilot/runs_work/reverse/weights/` two files.
  Machine: 4 cores, 14.6 GB available, load average 2.5 to 2.9; two jobs of other sessions hold two cores
  (`run_pairs.py`, `measure_net.py`); no training process of the harness is running.
- R: checksums (sha256) of everything that this verification must leave as it is, before anything was run:
  `verify/out/state_before/` (276 files of `eval/runs`, `runs_dev`, `weights`; the harness's code and tables;
  the 8,082 files of the sets; 130 files of the colleague's work and report; the restricted sheets).
- Counts of the colleague's queue log, read off `logs/queue.log` and `queue_jobs.jsonl`: 22 jobs, exit 0 and a
  record each; 5 were started beside another (last 08:59); 2 pauses (70 s, 100 s); 9 jobs started at a load
  above 3 (highest 5.80), 6 at 2.0 or less. As the report says (section 12).

## V 10:25 Step 3 first, because it takes the longest: a training again from scratch

- Choice: `trees_export_svc` on OCTA-500, seed 1 and then seed 0. Reason: the two records of this set
  (0.657 and 0.705) are the report's yardstick for "what two trainings on one set can differ by" (4.7 points),
  and every effect of section 5 is read against it. If the two trainings come out again, the spread is a
  property of the seeds and not of a paused job, the load or two jobs at a time.
- How: the harness's command of the task, unchanged, with the harness's own switch `OCTA_EVAL_ROOT` pointed at
  a shadow root (`verify/make_shadow.sh` -> `verify/shadow`: links to the data and to the harness's code, a copy
  of the bar's 29 development records and of `eval/runs`, NO pilot record, NO weights), so that the network is
  trained from nothing and nothing under `eval/` is written. Tags fresh, naming the set: `vfy_trees_export_svc`.
  One thread, one training at a time (`verify/retrain_queue.py`, resumable: a job with a record is skipped).
- H: the harness is deterministic at one thread (its check got four records bit for bit), so every per-image
  score, the threshold, the score on the simulated validation pictures and both losses come out identical.
- R: started 10:26, in the background. O: below (V 10:3x).

## V 10:29 Step 1: the tables that come from run records, made again (`verify/v1_tables_from_records.py`)

- H: every cell of the tables of sections 3.1 to 3.4, 4, 5, 9.1 and 12 is what the records give.
- R: own code on the JSON records of `eval/runs_dev/` (and `eval/runs/sup__*` for the rows "all real labels"),
  nothing of the harness or of `runs_work` imported, `results.json` not read; the report's tables parsed from the
  markdown and every number of every cell held against the computed one at its printed precision. Definitions as
  the report states them: best filter = the one with the higher training score of its search; a row with several
  seeds = mean of the seeds' means; differences on the same images with the mean over the seeds per image; "a / b"
  of section 5 over the common seeds.
- O: 543 of 543 cells agree (1,165 numbers): 3.1 139, 3.2 122, 3.3 62, 3.4 72, section 4 30, section 5 80, 9.1 16,
  section 12 22 (the jobs: 82.9 min of CPU, 99.5 min of wall time of which 2.8 paused, largest process 713 MB;
  simulated sets 200 to 360 s of wall, mean 273, for 188 to 252 s of CPU). Negative control: three errors planted
  in a copy of the report (a seed's score, a count "better on", a range) are found, and nothing else is flagged.

## V 10:30 Step 3, first training: `trees_export_svc`, OCTA-500, seed 1, from scratch

- R: as planned (V 10:25); 265 s of wall time for 242 s of CPU, 707 MB, load average 2.8 to 4.5, one thread.
  `verify/v3_compare_retrained.py`: my record against `dev__sim__pilot_trees_export_svc__octa500_3m__unet__s1`.
- O: bit for bit. All 150 development images identical in every one of the 12 scores (largest difference 0),
  Dice 0.657482 against 0.657482, threshold 0.5 and the score on the simulated validation pictures identical,
  first and last loss identical, the same fingerprint of the set, and the two weight files hold the same numbers
  (largest difference of any weight 0). H holds: the record is what this set, this seed and this code give, and
  the low row of seed 1 (0.657 against 0.705 of seed 0) is no accident of the load. Seed 0 is training now.

## V 10:33 Step 2: every record, by its own statements and by content (`verify/v2_records_audit.py`)

- H (assume faults): a record names another set than it was made from; a test image is among the scored ones; a
  test-mode or few-label record of a pilot set exists; the sets changed after the check.
- R: for the 20 records `dev__sim__pilot_*`: fields against names; the fingerprint of the named folder made again
  from the files as they are now (own recipe); the listed images against my own split table (typed from the
  protocol); the labelled fraction of every image of every record against the real development image of that
  name read by my own reader; all 8,082 files of the sets against the check's list of after its mend;
  `eval/runs` for anything written since 08:20 or naming a pilot set; every weight file and picture written under
  `octa/` since 08:20; the 20 job logs; the harness's code against the list of the harness's verification.
- O: none of the faults. 20 of 20 records: in the queue (and every job of the queue has its record); stage
  `simulated_dev`; trained on 116 pictures of the named pilot set, threshold from its 12 validation pictures (the
  eyes 6030 to 6032); 2,000 steps, batch 4, one thread, U-Net; fingerprint = the files now; images = exactly the
  development part in order (150, 30, 30, 30), no test identifier; labelled fraction of every image identical
  (difference 0.0) to the real development image's; no few-label key; trained in the call (no saved network
  loaded). Sets: 8,082 files identical to the check's list. `eval/runs`: 186 files, newest 06:53, none names a
  pilot set; the 19 files `pilot__*` there are the harness's own timing runs of 2 December (21:07 to 22:49),
  no run of this pilot. Weights written since 08:20: the 20 `eval/weights/pilot_*`, the two of the reverse test
  (Giarratano, OCTA-500), mine in the shadow; none under `restricted/`, none elsewhere. Pictures of the runs: 7
  under `pilot/runs_sheets/`, 3 under `restricted/_sheets/pilot/`. Job logs: one DEVELOPMENT call each, no TEST
  call, exit 0. The harness's 35 code files are those of the harness's verification (md5), newest 06:33.
- Open at this point: that the images NAMED are the images SCORED, and that the threshold is what the simulated
  validation pictures give, is shown from the weights (V 10:36).

## V 10:35 Step 3, second training: `trees_export_svc`, OCTA-500, seed 0, from scratch

- O: bit for bit again: 150 of 150 images identical in every score, Dice 0.704739, threshold 0.5, losses, and
  the weight file (largest difference 0). 285 s of wall time, 242 s of CPU, 706 MB. So both trainings of the
  pair that carries the report's "4.7 points between seeds" are what the set and the two seeds give.

## V 10:36 The networks applied again with own code (`verify/v4_rescore.py`, `verify/vlib.py`); a finding on the way

- R: every pilot record's weights file (and the bar's U-Nets of seed 0) loaded; own reader of the real
  development parts and of the sets, own standardisation, own scores written from the protocol's definitions
  (centre-line tolerance by dilation with a disc, not by distance transforms); threshold chosen again on the
  simulated validation pictures; histograms of each network's output per image for the analysis of step 4.
  Running at low priority; Giarratano and the deep slab first.
- O so far: thresholds and their scores on the simulated validation pictures come out as the records have them;
  the Giarratano records are made again exactly (difference 0), the two deep records to 1.6e-3 and 1.8e-4 in
  single images (25 of 30 images identical).
- H: that remainder is the memory format. The harness scores straight after training, when `train.fit` has put
  the network into "channels last"; a network loaded from its file is in the default format and its
  convolutions round differently in the last bits, so a pixel at the threshold can fall on the other side.
  R: `verify/v4b_memory_format.py` on the two deep records. O: with the loaded network converted to channels
  last, 30 of 30 images are identical in every score for both (difference 0). So the weights files ARE the
  networks of the records, to the last digit; the colleague's "to 0.0006 or better" (section 10, point 12) is
  this effect, and the bar's records are exact because they were themselves scored from files. Consequence for
  the harness, not for this report: the test mode scores saved networks from their files, so a test-mode row of
  a network will not be the continuation of its development row to the last digit, and the harness's own check
  of a saved network (same threshold, score within 1e-4) can in principle refuse a network over one flipped pixel.

## V 10:46 Step 5, first half: the two networks of the reverse test trained again (`verify/v5_reverse_train.py`)

- H (assume a fault): a network of the reverse test saw something else than the open training labels (ROSE, or
  a test part), or is not the harness's network on all labels.
- R: own driver, the harness's training function and settings (seed 0, one thread; Giarratano 1,000 steps on its
  21 training regions, OCTA-500 2,000 steps on its 140 training eyes), the harness's loader wrapped so that
  every call is recorded and a test part or a ROSE set stops the run; then the trained weights against the
  colleague's files, tensor by tensor. One training at a time (180 s and 361 s under a load of 5 to 7). A first
  start at 10:36 ended at once without training: the command line used `/usr/bin/time`, which this machine does
  not have; started again without it. My weights are not kept.
- O: the loader was asked for `giarratano train`, `giarratano val` and for `octa500_3m train`, `octa500_3m val`,
  nothing else. Both networks come out bit for bit: 32 of 32 tensors (118,305 values) identical to the
  colleague's files, largest difference of a weight 0; thresholds 0.55 and 0.3, validation Dice 0.8836106882 and
  0.9094788989, first and last losses identical. So each of the two weight files is a function of the open
  training part of its set and nothing else; no ROSE entered. The Giarratano network is not the network of the
  harness's row (0.8836 against 0.8844) for the reason the colleague gives: the check of the harness reproduced
  that record bit for bit with TWO threads (`eval/check/worklog.md`, 01:46), and this one was trained with one.

## V 10:46 A count that does not mean what it seems to (from the records alone)

- H: "better on N of M images" between two sets says how consistently TWO NETWORKS differ over the images, not
  how the sets differ, because a network that marks less marks less in every image.
- R: the two trainings of ONE set against each other, image by image.
- O: `trees_export_svc`, seed 0 minus seed 1: +4.7 points on OCTA-500, better on 150 of 150 eyes; +1.6 on ROSE-1
  superficial, better on 30 of 30 images. The null set, seed 2 minus seed 1 on OCTA-500: +2.4, 147 of 150.
  (`units_export_svc`: -0.2, 64 of 150; -0.2, 8 of 30.) So "better on 150 of 150 eyes" (units against mesh),
  "131 of 150" (twigs), "30 of 30" (instrument on ROSE-1) are what two trainings of one set can show as well;
  in section 5 these counts carry no weight for a difference between sets.
- The one pair with two seeds on both sides, all four pairings of the seeds (the report pairs seed 0 with 0 and
  1 with 1, which is arbitrary): units_export minus trees_export on OCTA-500 +1.4, +6.1, +1.6, +6.3; on ROSE-1
  superficial +2.1, +3.7, +2.3, +3.9. The sign holds in four of four on both tests.

## V 10:52 Step 1, second part: the tables that come from the weights (sections 6 and 8), and the sentences

- R: `verify/v4_rescore.py` ended (29 networks: the 20 of the pilot and the bar's 9 U-Nets of seed 0; 5 to 62 s
  each at low priority); `verify/v4c_compare_tables.py` holds my numbers against the parsed tables of sections 6
  and 8; `verify/v7_summary_rows.py` the 16 rows of the colleague's structured summary against the records;
  `verify/v7_prose.py` writes my numbers into 75 sentence fragments of the report (ranges, margins, shares) and
  looks each up in the text.
- O, thresholds: chosen again on the 12 simulated validation pictures by the protocol's rule, mine equals the
  record's for 29 of 29 networks; its score there differs by 6.9e-6 at most (pilot). For 18 of the 20 pilot
  records the threshold is NOT the best one on the real labels (it would be if a real label had chosen it); for
  the two deep records it is, and it is also what their simulated pictures give.
- O, what was scored: every pilot record made again from its weights file on my own reading of the real
  development images: Dice and the two fractions to 2.6e-4 in any image, every other score to 2.2e-3, mean
  primary score to 3.4e-5 (default memory format; exact in channels last, V 10:36); the bar's records exactly.
  The label fraction of each set's training target, mine against the record: 3.9e-16.
- O, tables: sections 6 and 8: 476 of 477 cells agree (646 numbers; largest deviation half a unit of the last
  printed digit). The one that differs: section 6, ROSE-1 deep, `units_physics_dvc`, "Dice when it marks as many
  pixels as the label": 0.310 printed, 0.320 mine. Cause: this network's output has a flat top (below), so
  "its most probable pixels" is a draw among equals; the colleague's own log found the reading to move by 0.015
  in an image under other orders, and the report calls the column of little meaning there. Not an error.
- O, summary rows: 80 strings of 16 rows, 604 numbers: all agree. Sentences: 75 of 75 found as computed.
- So with step 1, first part: 1,244 cells of the report's tables against my own numbers (543 from records, 477
  from the weights of the pilot, 145 from the reverse test, 80 summary strings apart), one differs.

## V 10:53 Step 4: how much of each difference is how much a network marks (`verify/v6_effects.py`)

- H: on OCTA-500, where every set carries the same `large` label (0.057 to 0.058 of a picture), the differences
  between sets are differences of how much each network marks on real images; on ROSE-1, where the labels differ
  in fraction, the fraction explains part of the differences.
- R: from the histograms of every network's output per image: Dice at any threshold. For each pair: each at its
  own threshold (the row); one moved to the marked fraction of the other, both ways; both at the graders' mean
  fraction (ONE threshold per network, no oracle per image); each at its best single threshold; and the
  report's reading 3 (per image). The histograms give the records' mean Dice to 3e-5.
- O, OCTA-500 (points of Dice; row -> one moved to the other's fraction, both ways; at the graders' fraction):
  capillaries, picture plane: +1.4 (seed 0), +6.3 (seed 1) -> +0.5 to +1.1; +1.9 to +4.6.
  capillaries, thin volume, units: -1.4 -> +2.8 / +4.1; +5.8. mesh: -8.0 -> +1.4 / +3.4; +4.0.
  twigs: +1.2 -> +0.2 / +0.3; +0.8. design (units - mesh): +6.6 -> +0.5 / +0.3; +1.7.
  instrument, units: -0.3 -> -0.1; -1.2. trees: -3.1 -> +1.9 / +2.8; +2.7 (with seed 1 of trees_export: -7.8 ->
  +1.2 / +1.5; +0.2).
  The two seeds of trees_export_svc: +4.7 -> +0.1 at equal fractions; +2.4 at the graders' fraction.
  H holds: on OCTA-500 no row difference between two pilot sets keeps its size, and three keep not even their
  sign, once the two networks mark equally much. The colleague's reading 3 (per image) and my one-threshold
  reading agree within half a point for every network (e.g. units_physics 0.817 / 0.814, units_export 0.805 /
  0.802, earlier simulator 0.804 / 0.802), so reading 3 is no artifact of its per-image oracle.
- O, ROSE-1 superficial: H does NOT hold. capillaries, picture plane: +2.1 / +3.9 -> +1.6 to +4.2; thin volume
  units +0.1 -> -0.2 / +0.1; mesh -2.9 -> -3.2; twigs -0.4 -> -0.4 / -0.5; design +3.0 -> +3.0 / +3.1;
  instrument, units (labels 0.309 against 0.207 of a picture): +2.6 -> +2.7; trees: +0.6 -> +0.6 / -0.1. The
  marked fraction explains under a point of any of them. The two seeds of trees_export_svc: +1.6 -> +1.1; +2.1
  at the graders' fraction: there the spread between its trainings is NOT the operating point (the report,
  section 4, says "again the operating point" of both tests; its own table 6 has 0.676 and 0.655).
- O, against the null set on ROSE-1 superficial (seed 0 of the null set): rows +12.9 to +18.7 -> +2.4 to +7.3 at
  equal marked fractions, +3.6 to +9.4 at the graders' fraction. Three quarters of that margin is that the null
  set's network marks 0.083 where the graders mark 0.197. On OCTA-500 the margin grows instead (+2.9 to +12.1
  -> +13.4 to +19.2 at the graders' fraction).
- O, what the marked fraction is: on its OWN simulated validation pictures every pilot network marks what its
  label marks (OCTA-500 policy: 0.051 to 0.056 against 0.054 to 0.056); on the real images 0.032 to 0.046. The
  earlier simulator's network with the same rule (lumen from 19.8 um, strokes of 2.3 px): 0.072 on its own,
  0.060 on the real images. To mark what the graders mark (0.065), a pilot network's threshold has to go down
  to 0.003 to 0.008 (trees_physics: 0.036); the grid's lowest is 0.05.

## V 10:55 The deep row (`verify/v6b_deep.py`), and a ceiling

- H: the 23 points between the two instruments are the grid of thresholds (the picture-plane record sits at its
  top, 0.95). R: both networks at the grid's thresholds, beyond it (0.96 to 0.9999) and at equal marked fractions.
- O: H does not hold for the picture-plane network (best beyond the grid 0.219 at 0.98, against 0.213). But the
  thin-volume network has a ceiling: no pixel of any of the 30 real images gets an output above 0.758. Its score
  rises with the threshold up to 0.70 (0.444) and is 0.010 at 0.75 (on its own simulated validation pictures:
  0.452 at 0.70, 0.007 at 0.75). The threshold that the harness chose is the last step of the grid under the
  ceiling; one step higher and the row would read 0.01, a third of a step higher (0.732) 0.471. The ceiling is
  near the share of its ring that the grown label fills (0.75, check of the sets): the network gives the band
  the label's base rate. That is direct support for the colleague's reading ("it learned the band") and makes
  the row a matter of where a grid step falls. At equal marked fractions the pair is 23.5 and 25.8 points apart.

## V 10:56 Step 5, second half, and the harness's own check

- R: `verify/v5_reverse_apply.py` (own readers and scores; the colleague's two weight files; thresholds chosen
  again on the real validation parts), `verify/v5b_compare.py` against the two tables of section 7.
- O: thresholds 0.3 and 0.55 and validation Dice 0.9094788989 and 0.8836106882, as recorded; 145 of 145 cells of
  section 7 agree (227 numbers). No ROSE file is opened by the colleague's script or by mine.
- R: `eval/code/check_protocol.py` without `--data` (reads only; the five harness files have the same checksums
  after it). O: 138 passed, 1 failed ("protocol.md is the template filled with results.json"), as the report
  says in section 10, point 13.

## V 11:00 to 11:10 Further checks; two corrections to entries above

- Correction to V 10:53: the thresholds at which a pilot network marks what the graders mark are 0.0028 to
  0.0055 (trees_physics: 0.036), not "0.003 to 0.008"; the larger figures are the best single thresholds
  (0.0046 to 0.0085). Correction to V 10:52: the tables count 1,165 cells (2,038 numbers), of which one
  differs; the 80 strings of the summary are counted apart.
- H: the memory format explains every record, not only the two deep ones. R: `verify/v4b_memory_format.py` on
  all 20 pilot records. O: with the loaded network in channels last, all 1,560 development images of the 20
  records are identical to the records in every score (difference 0); loaded as it is, 1,497 are.
- R: the other seeds of the bar applied as well (`v4_rescore.py --bar-seeds 1,2`), for the spread between two
  trainings of one set at equal marked fractions. O (points; row -> at the graders' mean fraction): OCTA-500:
  null set up to 2.4 -> 1.7, earlier simulator up to 0.4 -> 0.5, trees_export_svc 4.7 -> 2.4, units_export_svc
  0.2 -> 0.3. ROSE-1 superficial: null set 2.3 -> 1.5 (the order of its two seeds turns), earlier simulator
  0.1 -> 0.2. The bar's records of seeds 1 and 2, which the harness scored straight after training, show the
  same small differences from their weights files as the pilot's; those of seed 0, scored from files, none.
- R: `verify/v6c_missed_outputs.py`. O: of the label's pixels that a pilot network leaves unmarked on
  OCTA-500, 48 to 65 % get an output under 0.01 (earlier simulator: 12 to 16 %).
- H: "within 2 px of the label" is one measure throughout the report. O: no: two steps of the 4-neighbourhood
  in the table of section 7.2 (which my numbers reproduce only so), a square of 5 x 5 in section 8; for the
  thin-volume sets the first gives 0.85 to 0.91 where the second gives 0.93 to 0.95. A slip of wording.
- H: the earlier simulator's stroke-label set carries the same rule as the pilot's `large`. R: its
  `meta.json` and `prepare_kreitner.py`. O: yes: radius above 9.9 um (lumen 19.8 um), strokes of 2.3 px. Its
  network marks 0.060 of the real pixels (0.072 of its own validation pictures); the pilot's networks 0.032 to
  0.046 (0.051 to 0.056 of their own). So the rule alone does not make a network mark too little.
- R: one eye twice in the OCTA-500 development part (10333 = 10388, two labels, Dice 0.952 between them): 150
  images of 149 eyes, as the protocol says; the report writes "150 eyes".

## V 11:15 Closed

- Report: `pilot/verify.md`, written by `verify/v9_write_report.py` from `verify/report_template.txt` and the
  outputs under `verify/out/` (every table and every number in a sentence is filled in, none typed).
- Verdict: the numbers stand (1,164 of 1,165 cells; the one is a reading that is not defined for its network);
  the run kept its rules (development parts only, no test image, no real label in a training on simulated
  pictures, no few-label run, no ROSE in the reverse test); both trainings behind the report's yardstick and
  both networks of the reverse test come out bit for bit. Several readings go further than the numbers: the
  cause of the low OCTA-500 rows (label against picture is open, and two facts speak against the label alone),
  "the sign is safe", the design effect as "likely", "about a point" for the twigs, counts "better on N of M"
  as support, the size of the margin over the null set on ROSE-1 superficial. On OCTA-500 the differences
  between sets are differences of marked fractions. Seven corrections are listed in section 7 of the report.
- Last state: checksums of `eval/runs`, `runs_dev`, `weights` (276 files), of the harness's code and tables
  (53), of the sets (8,082) and of the restricted sheets (32) are those of 10:23; of the colleague's 130 files
  only this log differs (appended; its first 334 lines are the colleague's, unchanged). The repository is
  clean at 3c41a5f. Trainings of this verification: four, one at a time, one thread; weights kept: the two of
  the shadow root (simulated pictures only); pictures written: none.
- Precision to the entry on the bar's other seeds above: of its ten records of seeds 1 and 2, four differ from
  what their weights files give (by 1.7e-4 to 1.4e-3 in a score of an image), six do not (the four of
  Giarratano among them, as with the pilot's Giarratano records).
- 11:17: the report written a last time after its wording was gone through (section 6.1 put in the order of
  the pilot's three questions; point 9 of section 6.2 reworded; the two notions of "within 2 px" added to the
  slips). No number changed; nothing was run after the entry above but the report's own writer.
