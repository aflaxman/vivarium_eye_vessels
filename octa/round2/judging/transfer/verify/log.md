# Log of the verification of the pre-training test of the round 2 designs

Folder: `octa/round2/judging/transfer/verify/`. Times are UTC, 3 December 2026 (`date -u`). Every entry: what was
thought (H), what was run (R), what came out (O). A "point" is 0.01 of a score.

## 22:12 Start

- Machine at 22:12:54: load average 5.8 / 6.1 / 7.0; 11 GB of disk free; 11 GB of memory available. Processes of
  other sessions: pytest runs of the package build, `run_design.py giarratano hand_w` (a grader experiment, 2.5 GB,
  not a network training of this test), `grow_one.py`. No `run_queue.py` and no `evaluate_simulated.py` of the
  colleague's queue is running (it ended 22:00:46 by its log).
- Read so far: the task, `pilot/verify.md` (whole), `transfer/results.md` (whole), `transfer/log.md` (whole).

## 22:14 to 22:17 What the harness is; state kept before anything was run

- Read: the harness's `paths.py`, `evaluate_simulated.py`, `experiments.py`, `train.py`, `datasets.py`, `simset.py`, `metrics.py`, `models.py`;
  the colleague's `code/rescore.py` and `code/report.py` (for the definitions of the readings, not to be imported); the README of the sets
  (In short, sections 1 to 5).
- One slip of mine, said here because my scripts are to have no path to a test part: a one-off look at the FORMAT of the real files
  (22:20, a few lines typed into the interpreter, not a script of this folder) listed the three folders of the OCTA-500 copy, `test` among
  them, and asked every file there for its mode, size and data type (all `L`, 304 x 304, uint8; 50 files, numbers 10451 to 10500). No
  pixel value was looked at, printed, kept or used; nothing was measured. No script under `verify/` names a test folder or a test number as
  something to open.
- 22:16 no process on the machine has PyTorch loaded (`/proc/*/maps`); the colleague's queue ended at 22:00:46 by its log.
- 22:17 checksums kept (`out/state_before/`): the harness's code (47 files), its records, weights and tables (390), the 26 sets (7,361
  files outside `work/`), the transfer folder (294), the renderer's top folder (20).
- The harness's 35 code files are, by checksum, the files of the colleague's list of 16:29 (`transfer/out/state_before/harness.sha256`);
  of the 41 entries of that list three differ now: `protocol.md`, `results_dev.md`, `results_dev.json` (written by the harness itself).

## 22:17 to 22:24 Task 3: one run trained again from scratch

- H: the record of `r2_sprouts_loss_inner_large2` on OCTA-500, seed 0 (the best inner set; the headline row 0.865), is what the set, the
  seed and the code give. R: `make_shadow.sh` (a shadow root: links to data and code, the bar's 29 development records, no record of the
  pilot or of round 2, no weights), `retrain.py` (the queue's command, `nice -n 5`, one thread, `OCTA_EVAL_ROOT` at the shadow, tag
  `vfy_r2_sprouts_loss_inner_large2`; it waits while any other process has PyTorch loaded and writes down any that appears beside it).
  22:17:31 to 22:23:58: 387 s wall, 258 s CPU, 661 MB; load average 6.2 to 7.2 (other sessions); no other PyTorch process beside it.
- O (`v3_compare_retrained.py`, `out/v3_retrained.json`): 150 of 150 images identical in every score (largest difference 0); threshold
  0.5 and score on the simulated validation pictures 0.8799259752 in both; first and last loss the same; the two weights files hold the
  same numbers (32 of 32 tensors, 118,305 values, largest difference 0). Bit for bit.

## 22:21 Task 2, first part: the records by their statements and by the files (`v2_records_audit.py`, `out/v2_audit.json`)

- 54 records of tags `r2_*`, the 54 of the plan (typed again from the task), none missing, none outside it. 17 checks per record; all
  hold for 54 of 54: name, stage `simulated_dev`, folder and name of the set, trained in the call that wrote it (2,000 steps, batch 4, no
  `weights_from_run`), one thread, the U-Net of 118,305 values, "no real label" and "simulated validation part" by its words, policy,
  the fingerprint of the folder NOW by my own recipe, 87 and 9 pictures, validation eyes (e6323, e6324 in every set) not among the
  training eyes, `sim_label_fraction` against my own reading of the training target (difference under 1e-12), exactly the development
  identifiers of my own split table in order, no test identifier, the labelled fraction of every scored image against the real
  development image of that name by my own reader (difference under 1e-12), a weights file written with the record, the slab warning
  exactly where a superficial set is read on OCTA-500.
- `eval/runs_dev`: 103 files, stages `filter_dev` (8) and `simulated_dev` (95), none with a test identifier, none of another tag since
  16:29. `eval/runs` (test mode, few labels): 186 files, newest of 06:53, none names `r2_`, none written since the test began.
- Weights written anywhere under `octa/` since 16:29: the 54 `eval/weights/r2_*` and nothing else (one hit is a `.pth` path file of a
  virtual environment, not a network); none under `restricted/`; `restricted/_eval_work` does not exist.
- Job logs: 54, each with a call in DEVELOPMENT mode and exit 0; one log has two starts (`r2_sprouts_loss_inner`, seed 0: the start of
  16:58:45 that the first colleague stopped after 18 s, as his log says).
- `restricted/_sheets/round2_judging/` holds three pictures of 20:14 (`*_vl_*_rose.png`), which the colleague's log calls not of this
  task; not opened by me. Besides, at the top of `restricted/_sheets/` lies `rose1_test_01_05_08.png` of 2 December 19:28: by its name a
  picture of three ROSE-1 TEST images, made a day before this test by someone else; not opened; named here for the coordinator.

## 22:24 to 22:26 The readings: my own code (`mylib.py`, `v4_rescore.py`), tried on two networks

- `mylib.py`: readers of the real development parts and of a set, the standardisation, the scores, written for this verification (no
  import of the harness's loaders or metrics, of the colleague's `tlib.py` or of the earlier verifier's `vlib.py`; of the harness only
  the definition of the network). Centre-line detection by nearest-neighbour distances from a k-d tree, the labelled zone by a convex
  hull from scipy and a half-plane test.
- H: with the network in the memory format in which the harness scored it, my scores are the records' to the last digit. O, two networks
  (`r2_units_loss_svc` on Giarratano, `r2_units_loss_dvc` on ROSE-1 deep): 30 of 30 images identical in every one of 12 and 18 scores
  (largest difference 0), thresholds chosen again 0.35 and 0.95 with the records' scores.
- 22:26 the whole reading started (82 networks, one process, nice 5; `logs/v4_rescore.log`).

## 22:26 to 22:50 While the readings run: what was read, what was written (nothing else was run beside them)

- The run trained again was held against the record before anything else (22:24, above). The reading of the 82 networks then took the
  machine alone as far as this session goes (one process, nice 5, 22 to 40 s per network of OCTA-500; the load average stood at 5 to 7
  from other sessions throughout).
- First lines of the reading (`logs/v4_rescore.log`): every record of a round 2 network seen so far is made again to the last digit with
  the network in channels last (150 of 150 or 30 of 30 images identical in every score, largest difference 0), thresholds chosen again
  are the records'. Three records of the BAR are made again to 5e-04 to 8e-04 only (seed 0 of the earlier simulator, of its stroke-label
  set and of the null set on OCTA-500; seed 0 of the null set on ROSE-1 superficial): the harness scored those from their weights files
  (they had been trained by its test mode), in the default memory format; the earlier verification of the pilot found this cause. Not a
  matter of round 2.
- Written meanwhile, not run: `model.py` (my own data model of readings, pairs and yardsticks), `v1_tables.py` (the report parsed from its
  markdown, every cell against my numbers), `v7_summary.py` (the 29 rows that were sent), `v8_wrong.py` (the table of what the networks
  get wrong, by my own code), `v5_sets.py` and `v5c_slabs.py` (task 4), `v6_effects.py` (task 5).
- Read for task 4: the set maker's code for the second rule (`large2_measure.py`, `large2_rule.py`, `large2_cuts.py`): the only real
  images they load are `datasets.load("octa500_3m", "train")`, with an assert that the identifiers are 10301 to 10440; every other
  script of `sets/code/` that reads a real set asks for `"train"`; the words `val` and `test` do not occur as a part to load.
- Read for task 6: the renderer's own files. Its AngioVue numbers (floor, noise, the number 0.6525 of the stand-in loss) were fitted on
  statistics of "ROSE-1, the 30 scans of the training folders" (`render/real_reference.py`, line 6; its maker's summary): that is the
  harness's training AND validation part of ROSE-1 (01 to 25 and 26 to 30). The rule of the task allows the training folders; what
  follows is that for a set through this renderer the validation part of ROSE-1 is no cleaner than the training part.
- `eval/protocol.md` differs from the colleague's copy of 16:29 in 11 lines (the timing rows of the development runs, the sum of minutes,
  the list of spreads between trainings, which now names the round 2 sets): written by the harness's own `fill_protocol.py`, which the
  colleague ran in his closing step (`logs/finish.log`). The harness's 35 code files are unchanged.
- `/proc/sys/kernel/sched_autogroup_enabled` is 1, as the colleague's log says. I start my processes with `nice -n 5` as told and
  change nothing of the scheduling.
