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

## 22:55 to 23:08 The readings are in; the tables; the sets; the questions

- 22:55:16 the reading of the 82 networks ended (29 minutes). Every record of a round 2 network is made again to the last digit (54 of 54
  records, 4,740 images, difference 0 in every score), thresholds chosen again are the records' in 54 of 54. Of the 28 networks of the bar
  and of the pilot, 7 seed 0 networks of the bar to 5e-04 to 8e-04 only (scored by the harness from their files in the default memory
  format).
- `v1_tables.py` (22:55, again 23:07 with the tolerance of a threshold stated in logits): 1,341 cells and 3,571 numbers of the report's
  tables; all agree but one cell. H: that cell is the pilot's thin-volume deep network "at the fraction of the graders' grown lines", which
  has a flat top. O: yes: the report has 0.143 at 0.001 marked, mine 0.484 at 0.063 marked, the graders' share is 0.035 and no threshold
  gives it (largest output 0.756). Not defined for this network. `v7_summary.py`: the 29 rows of the summary, 203 cells, all agree.
- `v5c_slabs.py` (22:55 to 22:58): sprouts 6323 and units 6324 grown again (9 and 13 s), networks built again (the set maker's checksum
  in both), rendered by version 1 of the renderer through its Python calls: 24 of 24 and 30 of 30 stored pictures identical pixel for
  pixel, `labels/all` identical to the renderer's own traced label; and by the networks' own beds each picture shows its slab. Note: the
  renderer under `round2/judging/render/` is version 2 by now (another checksum); version 1, whose checksum the sets carry, lies under
  `round3/render_v1/`. I used that one.
- `v5_sets.py` (22:58 to 23:00): 26 sets of 96 pictures under the same names; validation tenth = eyes 6323 and 6324 in every set, no eye
  on both sides; 4,800 labels, 0 empty, 0 that fit better moved, mirrored, upside down or on the next eye; the large2 pictures are the
  inner pictures (96 of 96 files); `large` the same file in both forms (96 of 96) and in 19 to 23 of 24 eyes between inner and superficial
  set and between designs; the second rule's stored measurements hold eyes 10301 to 10440 and give 1.606 SD and 0.505 px again.
- `v6_effects.py` (23:00): every pair of every question by every reading; all of the report's pair tables come out (they are in v1).
  New facts for task 5 and 6: (1) what the labels mark on the 87 training pictures against the 9 validation pictures (large: 0.062
  against 0.051; second rule 0.083 to 0.085 against 0.067 to 0.069): the "own pictures" of the report are two sparse eyes. (2) Room
  between a set's row and its best single threshold: 0.4 and 0.7 points for the two sets of the second rule, 2.7 and 3.3 for the "all"
  inner sets, 6.5 to 7.7 for the "loss" inner sets: the form's +4.2 cannot be added to the second label. (3) On ROSE-1 superficial and
  Giarratano the label changes with the form (Dice 0.93 to 0.95 and 0.98 between the two forms' labels). (4) Pooled, an inner set on
  OCTA-500 repeats with an SD of 0.22 points in the rows.
- `v8_wrong.py`: a first start (23:00) was too slow (a k-d tree query of every pixel, five times per image: 4.5 minutes for one network);
  stopped by me at 23:05, the neighbourhood test replaced by shifted copies of the mask, started again 23:05: 127 cells of the table of
  what the networks get wrong, all agree (211 numbers at the printed precision, 6 within 1.5 units); the Q1 trial made again (104 against
  27 pieces, 0.13 against 0.05).
- Found by the check of the sentences (`v9_part2.py`, 38 pieces with 205 numbers): Q6, "the null set's network has 0.866 there" is that
  network's F1 inside the zone; its precision inside the zone, which the sentence is about, is 0.870 (the report's own bullet has 0.870).

## 23:08 to 23:18 A second training from scratch: the unsteady set

- H: the lower of the two rows of `r2_lobules_loss_svc` on OCTA-500 (seed 0, 0.594; seed 1 0.652) is what set, seed and code give.
  R: `retrain.py r2_lobules_loss_svc:octa500_3m:0`. It waited from 23:08:03 to 23:11:44 for a training of another session to end (a
  development run of a set `g1old_units_dvc` with the same harness, pid 30863; that session has been running such trainings since 22:02 and
  has written two records `dev__sim__g1*` into `eval/runs_dev/`, not of this test), and started when no process had PyTorch loaded.
- 23:15:39 it ended (235 s wall, 227 s CPU, 665 MB). O (`v3_compare_retrained.py`, 23:15:44): 150 of 150 images identical in every
  score, threshold 0.5, score on the simulated validation pictures 0.9154889958, first and last loss identical, 32 of 32 tensors of the
  weights identical (118,305 values, largest difference 0), mean Dice 0.593624 on both sides. The lower row of the unsteady set is what
  set, seed and code give; the 5.8 points between its two trainings are the seeds'.
- `retrain.py` saw one other process with PyTorch beside this training (pid 703). What it was (the other session's log,
  `grader/runs/logs/queue.log` and `g1_units_inner__octa500_3m__s0.log`, read only): that session's queue started its next training in
  the very second in which mine began (23:11:44; both had waited for the same training to end), saw my process at its first look and
  ended its own child at 23:11:49, nothing written. So for 5 of 235 seconds two trainings were on the machine. Not checked further than
  their log. The first training (22:17 to 22:23) had none beside it.

## 23:16 to 23:27 State after, the report, corrections to my own draft

- `v10_state_after.py` (23:17, again 23:19 and 23:26): against the checksums of 22:17 (`out/state_before/`). Harness code 47 of 47 the same
  bytes; the 26 sets and their code 7,361 of 7,361; the colleague's files under `transfer/` 294 of 294; the renderer's 20 top files 20 of
  20; records, weights and tables 388 of 390. What differs is the other session's: `eval/results_dev.json` and `.md` (rewritten with each
  of its records; last 23:25:22) and, new, four records `dev__sim__g1*` with their four weights files (23:00 to 23:25). No record or weight
  of round 2 or of the bar changed. First version of the script counted as "new" every file that my lists of 22:17 had not held (the
  lists did not go into `eval/code/__pycache__`, `sets/work`, the sub-folders of `render/`): mended by counting as new only what was
  written since the lists were made; the older ones are counted apart (35, 670, 875).
- By the time of the files (same script): nothing written since 22:13 under the three designers' folders of round 2, `design/units`,
  `design/kit`, the sets, both renderers, `transfer/` outside my folder, the pilot, `eval/code`, `eval/runs`, the pinned engine: 0 files.
  H: my use of `python -I` (which does not read PYTHONDONTWRITEBYTECODE) wrote bytecode files into folders I imported from. O: no: no
  `.pyc` under `octa/` outside my folder is newer than 22:13 (those of the harness's code are of 06:53); the ones in my own folder I removed.
- Weights kept anywhere under `octa/` (names only): `eval/weights` holds networks of simulated sets only (r2, pilot, the earlier simulator,
  the null set, and the other session's g1); the pilot's two reverse networks are of Giarratano and OCTA-500 labels (the earlier
  verification has them); none of ROSE.
- `work/` deleted (the two eyes grown for section 4.4, 21 MB; the two networks had been deleted when their eyes were done).
- Corrections to my own draft while proofreading (all in `v9_write_report.py` / `v9_part2.py`):
  1. H (mine, in the draft of 23:14): "slab and label added up" (+18.4 = +9.0 + 9.3 for units, +21.2 = +11.3 + 9.9 for sprouts).
     O: WITHDRAWN as a finding. With three corners of the square (superficial + pilot's label, inner + pilot's label, inner + second
     label) the two steps sum to the whole by arithmetic; the fourth corner (second label on superficial pictures) was not trained, so
     nothing is said about whether the label's step is the same on both slabs. What stands: the two best sets already hold both, so
     +9.6 and +11.8 are not gains still to be had over 0.860 to 0.864; of the three only the form is.
  2. "The form has under a point to add" made exact and marked as an expectation: room to the best single threshold (0.4 and 0.7 points)
     plus what the form lifts the best single threshold by under the pilot's label (0.5 and 0.7): 1.0 to 1.4 points at the most, against
     +4.2. That set was not trained.
  3. A sentence to the coordinator that the other session's records "make the harness's protocol check fail": I had not tested it, and
     the check reads the test parts, so I did not run it. Sentence replaced by what I saw (the development table is rewritten).
  4. "A quarter more than the graders mark" for the second label: on its training pictures it is 29 % more (0.084 against 0.065);
     the 24-eye mean (0.082 to 0.084) had given "a quarter". Now computed.
  5. The verdict said "four of the six answers stand as written"; exact now: Q1, Q2, Q4, Q6 stand; Q5 stands in sign only, which is the
     report's own rating; Q3 stands in sign only where the report rates it "yes".
  6. The check of the sentences reported "0 differ" after I had put the null set's F1 in the zone (0.866) in the place of the precision
     that the sentence speaks of (0.870): the line now says that one number agrees only as another quantity (section 6, point 6 (e)).
  7. Verdict: "no weights were written anywhere but the 54" was true at the audit (22:21) and not after the other session's trainings:
     now "the test wrote no weights but the 54", with what came since named in section 2.
  8. Added to 4.1 the overlap of the two validation eyes with each other as the yardstick of "unrelated" (0.09, 0.25, 0.25, 0.55 at the
     most for `large`, `thin`, `thick`, `all`, against 0.12, 0.30, 0.28, 0.59 for the largest of 44 comparisons with training eyes).
- Found while checking what `kreitnerstroke` carries (it is the pilot's rule: lumen of 19.8 um and more, strokes of 2.3 px, so "one
  label rule" in section 6, point 5 is right): the protocol says of that stroke that it was measured on all 200 OCTA-500 labels, the 50
  test eyes among them, and that the 140 training labels alone give the same width (2.735 against 2.730 px). Old, stated, not of this
  test; not measured again by me. One bullet in section 4.3.
- 23:27:03 `transfer/verify.md` written (79,334 characters, 438 lines) by `v9_write_report.py` from the outputs. Read through as a
  draft once in full (23:21) and its changed parts again (23:26) for numbers that do not fit their sentences.
- The folder: 35 MB when the report was written (out 29, shadow 6, logs 1), 34 MB after the drafts were removed; 10 GB free on the disk.
- 23:28:02 the report written once more after one more correction ("three smaller wordings" are five, (a) to (e)); state compared again just before (`out/state_after.txt`).
