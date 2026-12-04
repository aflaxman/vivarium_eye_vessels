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
