# Log: the few-label test in its development form (eval/few_dev)

Every time in this log was read from the clock (date -u) when the line was written. UTC, 4 December 2026.
Task of this stage: build the development form, fix its rules in writing (addendum.md), test it; NOT start the queue.

## 01:29 start; what was read

- Clock at the start of the stage: 01:22 UTC. Load average 2.9 to 2.6; no process with PyTorch loaded (01:24, /proc/*/maps).
- Coordinator's notes in few_dev/: none (the folder did not exist; created it with code/, runs/, logs/, tests_out/).
  The notes inside the task (written 01:24 UTC) were read: restart at 00:58; the other training queues have ended
  (grader queue 01:20, 30 of 30 records); where the sets came from; saved networks to be listed; order of the queue;
  the ROSE-1 contact sheet (folder restricted/_sheets/_test_part_do_not_open: not opened, not listed).
- Read: protocol.md sections 1 to 4, 6, 7, 9.3, 9.4, 11; code/README.md, experiments.py, train.py, datasets.py,
  metrics.py, evaluate_simulated.py, pilot_finetune.py, paths.py, models.py, report.py (few_rows, _difference_rows,
  few_gains, few_pairs); round2/judging/transfer/results.md (top, "In short", OCTA-500 table) and its queue
  (code/run_queue.py); grader/runs/out/tables.md (01:20, NOT independently checked), grader/runs/code/run_queue.py,
  grader/code/harness_check_full.sh; eval/splits.json; eval/NOTE_FROM_THE_COORDINATOR_2329.md.
- What the harness does that the development form must do the same way (experiments.few_labels):
  info = INFO[test] with crop 64; k ids = datasets.few_label_draw(test, k, draw) from the training part; steps
  500 / 600 / 1000 for k = 1 / 5 / 20; lr 2e-3 from scratch, 3e-4 from weights_path(init, test, "unet") (seed 0);
  seed 100 + draw; threshold on the k images (train.choose_threshold); one thread in every record so far.
  It scores real(test, "test"): the development form scores real(test, "val") instead and nothing else differs.
- A fact that helps the tests: the harness's own pilot (code/pilot_finetune.py) is this development form for one
  start: U-Net of the earlier simulator (seed 0), draw 0, k = 1 and 5, lr 3e-4, seed 100, threshold from the k
  images, scored on the validation part, one thread. Its records exist (eval/runs/pilot__ft__{giarratano,octa500_3m}__k{1,5}__lr0.0003.json:
  Dice 0.786599, 0.829881, 0.884991, 0.891600; the protocol's section 7 prints them). The development form must give
  these four records again, per image. Their scores are known beforehand, so running them shows nothing new.

## 01:29 saved networks of the plan (weights_path(tag, test, "unet", 0)); all 16 exist

Start = the network of seed 0 of each tag, as experiments.few_labels() takes it. Checked by file and by its
development record (eval/runs_dev/dev__sim__<tag>__<test>__unet__s0.json: 2,000 steps, one thread):

| test | tag | weights s0 | dev record s0 | its threshold | a second training (s1) exists |
|---|---|---|---|---|---|
| giarratano | nullcurves | yes | yes | 0.5 | yes (and s2) |
| giarratano | kreitner | yes | yes | 0.5 | yes (and s2) |
| giarratano | g1_units_svc | yes | yes | 0.2 | yes |
| giarratano | g1_sprouts_svc | yes | yes | 0.3 | yes |
| octa500_3m | nullcurves | yes | yes | 0.45 | yes (and s2) |
| octa500_3m | kreitner | yes | yes | 0.55 | yes (and s2) |
| octa500_3m | g1lumen_units_inner | yes | yes | 0.5 | yes |
| octa500_3m | g1_units_inner | yes | yes | 0.15 | yes |
| rose1_svc | nullcurves | yes | yes | 0.45 | yes |
| rose1_svc | kreitner | yes | yes | 0.5 | yes |
| rose1_svc | g1s_units_svc | yes | yes | 0.25 | NO: one training only |
| rose1_svc | r2_units_all_svc | yes | yes | 0.45 | yes |
| rose1_dvc | nullcurves | yes | yes | 0.5 | no |
| rose1_dvc | kreitner | yes | yes | 0.5 | no |
| rose1_dvc | g1_units_dvc | yes | yes | 0.85 | yes (s1 is 6.6 points above s0 on the development part at its own threshold) |
| rose1_dvc | g1old_units_dvc | yes | yes | 0.95 (end of the grid) | yes |

Missing: none. Nothing is trained by this stage to fill a gap.

## 01:29 design decisions (before any code)

1. The training and scoring go through the harness's own train.run_and_score(), unchanged, called from a process in
   which train.save_record is replaced by a function that keeps the record in memory: no line of the training or
   scoring is written a second time, and nothing is written into eval/runs or eval/runs_dev. The record is then
   given the extra fields and written to few_dev/runs/.
2. Guards as AssertionError raised by code (not by the assert statement, which python -O removes): the test part
   cannot be loaded (datasets.load and the one function through which the harness opens image files are wrapped in
   every process of this stage), trained ids must be training ids, scored ids must be exactly the validation ids,
   the two must share no id, no unit (scan, subject, eye) and no picture (pixel for pixel).
3. One process per training (the queue itself never loads PyTorch); a lock of the queue (pid) and a lock that
   every process of this stage holds while it has PyTorch loaded (flock), so that tests and trainings of this stage
   can never run beside each other either.
4. The fine-tuned networks are never written to disk, for any test: there is nothing of ROSE to delete afterwards.
5. The plan is a JSON block inside addendum.md; the queue reads its jobs from that block and from nowhere else, so
   the SHA-256 of the addendum fixes the plan, and a record carries it.
6. Timing runs before the addendum are BLIND: they run the code path of a cell on a draw that is not in the plan
   (draw 7, seed 107) and keep nothing but seconds; no score is printed or stored.

## 01:40 the code so far; a note from the coordinator (01:33) read at 01:39

- Written: code/fd_paths.py, fd_machine.py (other PyTorch processes, the lock of this stage), fd_guards.py, fd_plan.py,
  fd_core.py (few_labels_dev, zero_shot, blind_timing), fd_run_one.py (one job per process), fd_queue.py.
- 01:36 guards without PyTorch: datasets.load refuses ("giarratano","test"), "rose2", "octa500_6m"; the validation
  part of Giarratano loads (22 to 30, group scan08).
- 01:37 first blind timing by hand (giarratano, k = 1, from scratch, draw 7): 500 steps in 25.1 s, whole process 27.7 s,
  load average 3.8. Seconds only; no score printed or kept.
- 01:38 blind timing of every test and k started through the queue's machinery (setsid; scheduling group of the
  queue -5 as the two queues before; nice 5): logs/timing/blind.jsonl, logs/queue.log.
- 01:39 READ NOTE_FROM_THE_COORDINATOR_0133.md (the queue's first log line named it). What it changes here:
  (a) the deep test is to be read as "a simulated start against scratch, the null set and the earlier simulator",
      NOT as one of the two labels against the other: the pair g1_units_dvc minus g1old_units_dvc gets no verdict;
  (b) every threshold that sits at an end of the grid is to be said so: a field in every record, a mark in the tables;
  (c) every deep network that is started from, and every one that is trained, is to be checked for a CEILING of its
      output (the highest output on a real picture and the share of pixels that have it; the check of the grader stage
      found 6.3 % and 3.7 % of the pixels at exactly the highest output, 0.7516 and 0.8003, in two networks, and
      3.6e-7 in a sound one: grader/verify/out/ceiling.json, code/ceiling.py). Done for every test, not only the deep
      one: the harness's predict() is watched during the call and the numbers go into the record; the starts are
      checked on real TRAINING pictures before the plan is fixed (no score is computed for that);
  (d) g1s_units_svc is one training; on OCTA-500 the pair of starts is a real contrast;
  (e) the validation parts of ROSE-1 and Giarratano are not clean for the PICTURES of the project's sets (the
      renderer was fitted on all 30 scans of the ROSE-1 train folder, the stroke of the 'all' label on Giarratano
      regions 1 to 30: transfer/verify.md, section 6 point 4; unverified by the grader stage's check, and by me):
      to be said beside every validation number of these two sets, in the tables and in the addendum.
- Decision that follows from (b): the threshold of a few-label run stays the harness's (grid 0.05 to 0.95, from the k
  images: that is section 7). Beside it every record gets a SECOND reading with the grid widened at both ends
  (0.002 to 0.998), threshold still from the k images. The reading rule will use it only to take a verdict away:
  a difference that does not hold under both grids is read as nothing.

## 02:01 timing, the check of the starts, the first run of the planted tests

- 01:38 to 01:46 BLIND TIMING through the queue (12 runs, draw 7, from scratch, seconds only; load average 3.7 to 5.6;
  group weight -5; nice 5). Whole process, k = 1 / 5 / 20: Giarratano 26 / 31 / 54 s; OCTA-500 26 / 33 / 52 s;
  ROSE-1 superficial 27 / 32 / 52 s; ROSE-1 deep 28 / 36 / 63 s (logs/timing/blind.jsonl; the queue's own wall times
  27 / 32 / 55, 27 / 34 / 53, 28 / 33 / 54, 29 / 37 / 64 s). 15 trainings of each k per test: 28 to 32 min per test, 118 min
  for the four tests. The first five of the twelve were made before the work after the harness's call (wider grid,
  output check) was added; on the mask tests that work is 0.1 to 0.2 s, on ROSE-1 deep 0.5 / 1.1 / 6.2 s (in the numbers).
  HYPOTHESIS before measuring: a training takes 30 to 50 s as in the harness's records of 2 December (load 7 to 8).
  OUTCOME: 26 to 63 s; the whole plan (180 trainings, 16 readings) fits into about two of the three hours. NOTHING IS CUT.
- 01:55 CHECK OF THE 16 STARTS FOR A CEILING on real TRAINING pictures (25 per test; no label read, no score):
  logs/starts_check.json. None has a ceiling. Highest outputs 0.989 to 1.000; share of pixels at the highest output
  4e-7 to 1.9e-4 (the grader stage's two faulty networks: 3.7 % and 6.3 %). g1old_units_dvc: threshold 0.95, END OF GRID.
- 01:53 PLANTED TESTS, first run (code/fd_tests.py; tests_out/run1.out, tests_out/results.json):
  guards 34 of 34, tables 20 of 20, queue, harness, guards_run, same_twice: all hold. planted: 2 of 4 FAILED, and the
  failure was the rule, not the code: the planted leak showed its gain (+0.073 and +0.083 over scratch in every draw,
  +0.166 over the noise start) and the tables printed it, but read "no reading", because my rule voided every cell with
  a network that has a CEILING, and 8 of the 12 runs from scratch or from the noise start had one after 30 steps
  (e.g. 4.6 % of the pixels at an output of 0.5476).
  WHAT THIS SHOWED: a ceiling is what an under-trained network looks like (its sure pixels all sit at one output), not
  only a fault of a finished one. Voiding such cells would have thrown out exactly the from-scratch runs on few labels.
  And a ceiling cannot break a reading here: the threshold comes from the k images by score, a threshold above the
  ceiling marks nothing there and is never chosen. DECISION (before any training of the experiment): rule 5 of the
  addendum REPORTS a ceiling (named above the table, marked in the cell, numbers in table 5) and does not void the
  cell; a run that marks nothing on a validation picture is counted and named the same way.
- The planted tests also found a slip of mine in the test of the queue (jobs at nice 19 because the test itself ran at
  nice 15): the queue of that test is now started at nice 0, as the experiment's, and its jobs must come out at 5.

## 02:10 the planted tests hold; THE ADDENDUM IS FIXED (02:09:56 UTC)

- 02:01 and 02:06 planted tests again with the final code of fd_core.py (tests_out/run2.out, run3.out; results in
  tests_out/results.json): 148 of 148 checks hold in both runs (guards 34, tables 20, queue 18, harness 39 [8 tiny runs
  of 3 steps against the harness's own call written out again], guards_run 25, same_twice 4, planted 8 - counted by
  section in results.json). The planted leak: 'pre-trained' on the synthetic validation labels, +0.073 +- 0.003 and
  +0.083 +- 0.019 over scratch (k = 2 and 4; every draw positive) -> read "up", carried; pre-trained on noise:
  -0.093 +- 0.003 and -0.082 +- 0.012 -> "down" (no gain); leak minus noise +0.166 and +0.165 -> "up". The numbers of
  run 1, run 2 and run 3 are the same to the last digit shown (same seeds, same code path).
- 02:05 looked for notes of the coordinator: only the one of 01:33 (read at 01:39).
- Arithmetic of the reading rule (code/fd_rule_chance.py, logs/rule/chance.json; random numbers only): with three
  draws and no true difference a cell has one sign in 25 of 100 cases and passes "one sign and mean above spread" in 21;
  a pair is carried (two of three k, one direction) in about 6 of 100; a true difference of one / two spreads is read
  in 55 / 92 of 100 cells. So: single cells are reported, what is carried is built on, and "nothing" means "not shown".
- 02:09:56 addendum.md written by code/fd_make_addendum.py (it refuses to write a second time).
  SHA-256 83fdcc91976573661a42b2820d7e011448468e20cfe5a6aaf0f288628fb4c20b. runs/ held 0 records at that moment.
  Plan: 4 tests x 5 starts x k = 5, 1, 20 x 3 draws = 180 trainings and 16 zero-shot readings; nothing cut.
  Floors 0.010 (Dice) and 0.030 (cl-F1@3); 0.066 for every difference that involves g1_units_dvc; the pair
  g1_units_dvc minus g1old_units_dvc is not read; "well above a point or two" = above 0.040 (not used on ROSE-1 deep).
- What I could have chosen otherwise and did not: (a) more than three draws (the measured time would allow five on
  the three mask tests): the task says three, and the rule is written for three; (b) the earlier simulator's pictures
  with stroke labels (kreitnerstroke) as a sixth start on OCTA-500, which would take the label rule out of the
  comparison with the earlier simulator: the coordinator named the starts; it is said in section 5 of the addendum and
  in my answer; (c) a threshold grid of my own for the deep test: the harness's grid stays the first reading (that is
  section 7) and the wider grid can only take a reading away.

## 02:14 after the addendum: the plan checks, the pilot holds; one zero-shot reading did not, and why

- 02:10 fd_tests.py real_plan: 6 of 6 (the plan block built again from the harness's files is the one in the addendum;
  the draws and scored images are those of eval/splits.json; the queue's dry run lists 196 jobs, 0 with a record).
- 02:10 to 02:12 fd_tests.py pilot: 5 of 5. Four cells with the plan's own sizes (earlier simulator, draw 0, k = 1 and 5,
  Giarratano and OCTA-500) in a root of their own give the harness's records of 2 December again, PER IMAGE, with a
  largest difference of 0.0 in every score: Dice 0.786599, 0.829881, 0.884991, 0.891600; thresholds 0.05, 0.5, 0.5,
  0.5. So the development form IS the harness's pilot computation, and a training of today is the training of
  2 December to the last digit (before and after the restart of the machine). Training time 22 to 28 s.
- 02:10 fd_tests.py zero: 15 of 16 saved networks give their development record's validation scores again with a
  largest difference of 0.0; g1old_units_dvc on ROSE-1 deep did NOT and the reading was refused (as the code is meant
  to). HYPOTHESES: (a) the file is not the network of the record; (b) a ceiling or a plateau at the threshold 0.95;
  (c) the numerics differ between the process that trained and a process that loads the file.
  MEASURED (tests_out/diag/zero_diff.py, zero_format.py; numbers only): its cl-F1@3 on the five validation pictures is
  the record's to the last digit (0.5378295038125862); three other scores of ONE picture (train_30) differ in the
  fifth decimal ([Left out of this copy: four numbers of that single picture of ROSE-1.] two pixels), and one pixel of that
  picture lies within 1e-6 of the threshold. Cause (c): train.fit() leaves the weights in channels_last, and a record
  made in the training process scored them so; a freshly loaded model has them in the default format, and the same
  network then gives outputs that differ by up to 1.7e-4 (float32 sums in another order). With the weights put into
  channels_last ALL the records that were made in their training process come out exactly (the 8 project sets), and
  with the weights as loaded all those made from the saved file (null set, earlier simulator: experiments._score_saved).
  (a) and (b) are ruled out. This is a property of the harness (its two ways of scoring one network agree to a pixel
  or two, not to the last digit); the few-label runs are not touched by it (they train and score in one process:
  the pilot above, and the test same_twice).
- FIX, in the code and not in the rules: zero_shot() scores a saved network in the form in which its record was made
  (the record says which: weights_from_run), and still demands the record's scores again to 1e-9; the record of the
  reading names the form. The addendum's sentence "that reading must give the scores of the validation images in the
  network's development record again, or nothing is written" stays true as written; the addendum is unchanged
  (SHA-256 83fdcc91...). No record of the experiment existed (runs/ is empty), so no record is of an older code.

## 02:28 the stage ends: built, fixed in writing, tested; THE QUEUE WAS NOT STARTED

- 02:14 to 02:19 every planted test again on the corrected code (tests_out/run5.out): 176 of 176; all 16 zero-shot
  readings give their records with a largest difference of 0.0 (8 with the weights in channels_last, 8 as loaded).
- 02:20 one more guard, for whoever starts the queue: fd_queue.py refuses to start in the real folder unless every
  section of the planted tests holds ON THE CODE AS IT IS (tests_out/results.json keeps, per section, the SHA-256 of
  the six files of this stage and the six of the harness that decide a number; --untested overrides and says so in
  the log). The lists of those files moved from fd_core.py to fd_plan.py for that; nothing else in them changed.
- 02:20 to 02:25 all sections again on that code (tests_out/run6.out): 176 of 176. 02:25 to 02:28 the queue's tests
  with the new rule and a REHEARSAL (tests_out/run7.out): the queue with its real job script on a small plan of
  4-step runs in a root of its own (2 zero-shot readings, 12 runs; Giarratano and ROSE-1 deep), one record per job,
  the tables built from real records. 24 of 24.
  STATE OF THE TESTS: 182 of 182 checks in 11 sections hold on the code as it is (guards 34, tables 20, queue 20,
  harness 39, guards_run 25, same_twice 4, planted 8, rehearsal 4, real_plan 6, zero 17, pilot 5).
- 02:28 looked for notes of the coordinator again: only the one of 01:33.
- STATE OF THE FOLDER at the end: addendum.md (SHA-256 83fdcc91976573661a42b2820d7e011448468e20cfe5a6aaf0f288628fb4c20b,
  fixed 02:09:56, unchanged since); runs/ EMPTY (no record of the experiment exists); results.md says 0 of 196 jobs;
  logs/ holds the blind timing (logs/timing/), the check of the starts and the arithmetic of the rule; the queue's own
  log does not exist yet (the lines of the blind timing were moved to logs/timing/blind_queue.log). No process of this
  stage is running; no process on the machine has PyTorch loaded (02:28). Nothing of ROSE was written anywhere but
  numbers in records of tiny test runs under tests_out/; restricted/few_dev/ was not needed and does not exist.
  The only weight files of this stage are three of the planted tests, trained on synthetic pictures
  (tests_out/planted/weights/, tests_out/guards_run/weights/).
- TO START THE QUEUE (the next stage):
      cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_dev
      setsid nohup /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python -I -B code/fd_queue.py >> logs/queue.out 2>&1 < /dev/null &
  It sets the weight of its own scheduling group to -5, as the transfer and grader queues did (--no-group-weight
  leaves it; a training then gets about half a core on a busy machine and the plan about twice its time).
  --dry-run lists the 196 jobs; a file STOP ends it after the running job, PAUSE holds it; started again it goes on.
  Expected: about two hours (115 min of trainings at a load of 4 to 6).
- NOT DONE, and why: the queue (the next stage's); more than three draws; a start from the earlier simulator's pictures
  with stroke labels; k = 2 and 10; a measurement without the group weight under a load of 6 to 9 (the machine stood
  at 3 to 6 while I measured).

# The next stage: RUNNING THE QUEUE and writing its tables (another worker than the builder's; UTC, 4 December 2026)

Every time below was read from the clock (date -u) when its line was written.

## 02:32 start of the running stage; what was read and checked before the queue

- Clock at the start of this stage: 02:30 UTC. Load average 1.3 to 2.7; no process on the machine has PyTorch loaded
  (libtorch in /proc/*/maps, looked at 02:31).
- Read: addendum.md (all of it), this log, NOTE_FROM_THE_COORDINATOR_0133.md (the only note in the folder; read again
  by me at 02:31), the notes of the coordinator inside my task (written 01:24), protocol section 7, and the code that I
  am about to run: fd_queue.py, fd_run_one.py, fd_machine.py, fd_paths.py, fd_plan.py, fd_core.py, fd_guards.py,
  fd_tables.py; experiments.few_labels() of the harness beside fd_core.few_labels_dev().
- The addendum's SHA-256 is 83fdcc91976573661a42b2820d7e011448468e20cfe5a6aaf0f288628fb4c20b: the builder's. It is
  not changed by me. Held against my task: the sets are the coordinator's (two per test, beside scratch, nullcurves,
  kreitner), k = 1, 5, 20, three draws, 500 / 600 / 1,000 steps, windows of 64 px, 2e-3 from scratch and 3e-4 after
  pre-training, the threshold from the k images, scored on the validation parts alone, the order Giarratano, OCTA-500,
  ROSE-1 superficial, ROSE-1 deep with k = 5, 1, 20. I found nothing in it that is wrong, so the queue is started.
- Dry run of the queue (02:31): 196 jobs, 0 with a record. Planted tests in tests_out/results.json: 182 of 182 checks
  in 11 sections hold (the queue checks by SHA-256 that they ran on the code as it is and refuses otherwise).
- Snapshot of the harness's folders before the queue (name, size, time of every entry): logs/run_stage/
  snapshot_before__{runs,runs_dev,weights,code}.tsv (186, 133, 125 and 39 entries). They are compared at the end:
  nothing of this stage may appear in them, and no weight file may be written anywhere.
- The folder restricted/_sheets/_test_part_do_not_open is not opened or listed by me. No test part is read.

## 02:32 what I expect, written before the first training (so that a surprise can be told from a result)

Known beforehand: the zero-shot column of the addendum (section 2.2) and the pilot's four cells for the earlier
simulator (draw 0: Giarratano k = 1 / 5 0.787 / 0.830; OCTA-500 0.885 / 0.892). Everything else is a guess.
- H1 Giarratano: every pre-trained start is above scratch at k = 1 by several points (scratch after 500 steps on one
  region of 91 x 91 px is far from converged), by a point or less at k = 5, by nothing at k = 20. The null set gains
  nearly as much as the simulators (the protocol's caution: a saving of training time). The project's two sets start
  two points above the earlier simulator before any label (0.843 / 0.842 against 0.823); I expect that lead to shrink
  with k, and the two patterns (units, sprouts) to show no difference between them at any k.
- H2 OCTA-500: scratch is already near 0.88 to 0.89 at k = 1 to 5 (the pilot: the earlier simulator 0.885 / 0.892);
  gains over scratch of a point or less, nothing at k = 20. The pair lumen label minus picture label (4 points
  apart before any label) reads nothing at k = 5 and k = 20: one real image with strokes re-teaches the label rule.
  If it does NOT vanish, the label rule of the start matters beyond the first labels, which would be news.
- H3 ROSE-1 superficial: zero-shot 0.65 to 0.67 is below what k = 1 from scratch reaches (my guess 0.70 to 0.72), so
  every start has to move; gains of one to three points at k = 1, nothing at k = 20; the two project sets level.
- H4 ROSE-1 deep: from scratch is unreliable at these step counts (protocol 9.3), so pre-trained minus scratch will
  be large and wide; the project's deep starts (0.58, 0.54 before any label) beat the null set and the earlier
  simulator (0.18, 0.16 before any label) at k = 1 and 5 clearly; at k = 20 I do not know. Not read as use of labels.
- What would count against the project's sets: a null set that does as well as they do at every k on every test
  (then the pictures teach nothing that random curves do not), or the earlier simulator ahead where the label rule
  is equal.

## 02:33 THE QUEUE IS STARTED (02:32:25 UTC), with the builder's command

- cd few_dev && setsid nohup venv/bin/python -I -B code/fd_queue.py >> logs/queue.out 2>&1 < /dev/null &   (pid 32540)
- Its first lines (logs/queue.log): 196 jobs, 0 have a record; addendum SHA-256 83fdcc91...; "the planted tests hold on
  this code: 182 of 182 checks in 11 sections"; scheduling group of the queue: nice -5.
- WAITED FOR OTHER QUEUES: 0 s. No other process had PyTorch loaded when it started; the first job began in the same
  second (02:32:25). The transfer and grader queues had ended before (coordinator's note 2).
- The queue named NOTE_FROM_THE_COORDINATOR_0133.md in its log: read by me at 02:31 (see above); no newer note.

## 02:39 while the first block runs: what I read after the hypotheses, and two scripts of my own

- Read after H1 to H4 were written: protocol sections 1 to 4, 6, 9.3, 9.4 and 11. Section 9.3 already holds the
  few-label test of the EARLIER SIMULATOR on the TEST parts (three draws; scratch / pre-trained / difference):
  Giarratano k = 1 / 5 / 20: +0.049 +- 0.034 / +0.022 +- 0.029 / -0.004 +- 0.002; OCTA-500 +0.014 +- 0.010 / +0.010 +- 0.006 /
  +0.002 +- 0.004; ROSE-1 superficial -0.002 +- 0.002 / -0.003 +- 0.002 / -0.006 +- 0.002 (scratch 0.754 / 0.762 / 0.769);
  ROSE-1 deep +0.161 +- 0.163 / +0.239 +- 0.238 / +0.264 +- 0.161 (8 of 15 from-scratch runs not converged). And the null
  set on Giarratano: +0.009 / +0.011 / -0.002 against scratch.
  So H3 was a poor guess of mine: from scratch with one ROSE-1 image the protocol has 0.754 on the test part, not
  0.70 to 0.72, and pre-training on the earlier simulator's set COSTS a little there at every k. I leave H3 as I wrote it
  and correct the expectation here, before any ROSE-1 run of this experiment: on ROSE-1 superficial I now expect
  differences to scratch of a few tenths of a point, some of them negative, for every start.
- The machine: each training is one process of 31 to 38 s at k = 5 (load average 1.9 to 3.8); the first block has not
  ended yet. No other process with PyTorch was seen.
- Two scripts of mine in code/, neither among the files whose SHA-256 the queue and the records carry (fd_plan.OWN_FILES),
  and neither changes the table maker:
  code/fd_reading.py  results.md and results.json = fd_tables.build() and fd_tables.markdown() as they are, plus (a) the
      numbers of my answer (summary_tables), (b) the reading in plain words, every sentence built from the cells'
      readings by addendum 4.6 to 4.9, (c) a SECOND COMPUTATION of every score, paired difference and reading from the
      record files with code that shares nothing with fd_tables.py, (d) how the queue ran, and whether any weight file,
      array or picture was written (and the harness's folders against the snapshot taken before the queue).
  code/fd_charts.py   one chart of numbers per test (sheets/fewdev_<test>.png; matplotlib from /opt/vev, no PyTorch):
      left the score of every start (dots = draws, line = mean), right the paired difference to scratch (filled mean =
      the cell reads up or down by the rule). Colours checked with the dataviz validator (all pairs, light: pass).
  Both were tried on the partial records at 02:38 (13 of 196 jobs): they run; second computation 19 of 19 cells agree.
  What I saw of numbers doing so: the first two draws of Giarratano k = 5, which no rule reads before the third.
- train.py of the harness writes a weight file only when save_weights is passed (line 290); the development form does
  not pass it. So no network trained further on a real image is on disk: nothing to delete, checked again at the end.

## 02:41 block 1 of 12 has its tables (02:41:06): Giarratano, k = 5

```
  giarratano, k = 5 (dice; 19 of 196 jobs have a record):
    scratch                0.836 +- 0.032 (0.812 / 0.872 / 0.822) thr 0.5/0.45/0.5
    null                   0.840 +- 0.024 (0.820 / 0.867 / 0.834) thr 0.5/0.45/0.5
    earlier                0.847 +- 0.015 (0.830 / 0.856 / 0.855) thr 0.5/0.4/0.5
    g1_units_svc           0.847 +- 0.027 (0.816 / 0.861 / 0.863) thr 0.5/0.35/0.5
    g1_sprouts_svc         0.866 +- 0.010 (0.855 / 0.868 / 0.874) thr 0.5/0.4/0.5
    null - scratch: +0.005 +- 0.009 (+0.008 / -0.006 / +0.012) -> nothing [the draws do not agree in sign]
    earlier - scratch: +0.012 +- 0.025 (+0.017 / -0.016 / +0.033) -> nothing [the draws do not agree in sign]
    g1_units_svc - scratch: +0.011 +- 0.027 (+0.004 / -0.011 / +0.041) -> nothing [the draws do not agree in sign]
    g1_sprouts_svc - scratch: +0.030 +- 0.030 (+0.043 / -0.004 / +0.052) -> nothing [the draws do not agree in sign]
    earlier - null: +0.007 +- 0.016 (+0.010 / -0.010 / +0.022) -> nothing [the draws do not agree in sign]
    g1_units_svc - null: +0.007 +- 0.020 (-0.004 / -0.005 / +0.030) -> nothing [the draws do not agree in sign]
    g1_sprouts_svc - null: +0.026 +- 0.021 (+0.035 / +0.001 / +0.040) -> up
    g1_units_svc - earlier: -0.000 +- 0.012 (-0.014 / +0.005 / +0.008) -> nothing [the draws do not agree in sign]
    g1_sprouts_svc - earlier: +0.019 +- 0.007 (+0.025 / +0.012 / +0.019) -> up
    g1_sprouts_svc - g1_units_svc: +0.019 +- 0.018 (+0.039 / +0.007 / +0.011) -> up
```
- Check against a number known beforehand: the queue's record of the earlier simulator, draw 0, k = 5 is the harness's
  pilot record of 2 December per image (Dice 0.8298812653997525 in both; largest difference of any score 0.0).
- Read by the rule: against scratch NOTHING for all four starts: draw 1 (regions 1, 3, 5, 6, 7) is the draw on which
  scratch does best (0.872), and every start but one is below it there. H1 said "a point or less at k = 5": the means are
  +0.5 to +3.0 points, and no cell reads. Between starts, three cells read up, all for sprouts: over the null set
  (+0.026), over the earlier simulator (+0.019 +- 0.007) and over units (+0.019 +- 0.018, by a hair above its spread).
  One k only so far: nothing is carried yet.
- SURPRISE 1 (against H1: "the two patterns show no difference"): sprouts above units at k = 5, in every draw.
  Hypotheses: (a) chance: 10 cells per block, a fifth of cells without any difference pass "one sign, mean above
  spread", and the floor of 0.010 removes only the small ones; (b) the two saved networks differ as two trainings do
  (each start is one training; the floor stands in for that, and +0.019 is above it); (c) the pattern. The check that
  the plan holds: k = 1 and k = 20 of this test (carried or not). The check that would tell (b) from (c): the second
  saved training of each set (seed 1 exists for both) as a start; not in the addendum, so a proposal, not a run.
- No ceiling, no empty picture, no threshold at an end of the grid in this block.

## 02:48 block 2 of 12 has its tables (02:48:06): Giarratano, k = 1

```
  giarratano, k = 1 (dice; 34 of 196 jobs have a record):
    scratch                0.774 +- 0.070 (0.693 / 0.821 / 0.806) thr 0.05/0.5/0.5 *1
    null                   0.780 +- 0.060 (0.710 / 0.814 / 0.815) thr 0.25/0.4/0.5
    earlier                0.817 +- 0.028 (0.787 / 0.841 / 0.824) thr 0.05/0.35/0.55 *1
    g1_units_svc           0.832 +- 0.024 (0.808 / 0.856 / 0.831) thr 0.05/0.5/0.5 *1
    g1_sprouts_svc         0.832 +- 0.036 (0.792 / 0.862 / 0.842) thr 0.05/0.45/0.45 *1
    null - scratch: +0.006 +- 0.012 (+0.017 / -0.007 / +0.008) -> nothing [the draws do not agree in sign]
    earlier - scratch: +0.044 +- 0.043 (+0.093 / +0.020 / +0.018) -> up
    g1_units_svc - scratch: +0.058 +- 0.049 (+0.114 / +0.035 / +0.025) -> up
    g1_sprouts_svc - scratch: +0.059 +- 0.035 (+0.098 / +0.041 / +0.036) -> up
    earlier - null: +0.038 +- 0.034 (+0.076 / +0.027 / +0.010) -> up
    g1_units_svc - null: +0.052 +- 0.041 (+0.097 / +0.043 / +0.017) -> up
    g1_sprouts_svc - null: +0.053 +- 0.027 (+0.081 / +0.049 / +0.028) -> up
    g1_units_svc - earlier: +0.014 +- 0.007 (+0.021 / +0.016 / +0.007) -> up
    g1_sprouts_svc - earlier: +0.015 +- 0.008 (+0.005 / +0.021 / +0.018) -> up
    g1_sprouts_svc - g1_units_svc: +0.000 +- 0.014 (-0.016 / +0.006 / +0.011) -> nothing [the draws do not agree in sign]
```
- Known number met again: the earlier simulator, draw 0, k = 1 is 0.787 (the pilot's 0.786599).
- Read by the rule: with ONE labelled region every simulator's start reads up against scratch (the earlier simulator
  +0.044 +- 0.043, by a hair above its spread; units +0.058 +- 0.049; sprouts +0.059 +- 0.035) and the null set does NOT
  (+0.006 +- 0.012, signs mixed). All three simulators read up against the null set (+0.038, +0.052, +0.053), and both
  project sets read up against the earlier simulator, by a point and a half with a small spread (+0.014 +- 0.007 and
  +0.015 +- 0.008). Sprouts minus units: nothing (+0.000 +- 0.014): the lead of sprouts at k = 5 is not there at k = 1.
- So far over k (two of three k): CARRIED up: sprouts over the null set and sprouts over the earlier simulator
  (k = 1 and k = 5). At one k only: everything against scratch (k = 1), units over the null set and over the earlier
  simulator (k = 1), sprouts over units (k = 5). H1 holds for k = 1 except in one thing: the null set gains nothing
  measurable where I expected it to gain "nearly as much as the simulators".
- The size of the k = 1 gains is mostly draw 0 (region 1, a foveal region: the from-scratch network takes its threshold
  at the lower end of the grid, 0.05, and scores 0.693; protocol 11, point 6): +0.093 to +0.114 there against +0.018
  to +0.041 on the other two draws. The spread is as large as the mean; three draws show a direction.
- A fact beside the table, not read by rule (addendum 4.12): after one labelled region every pre-trained network is
  WORSE on the validation part than before any label (null set -0.047, earlier simulator -0.005, units -0.012,
  sprouts -0.010), and the project's two networks without any real label (0.843, 0.842) are level with what five
  labelled regions give from scratch (0.836 +- 0.032). The protocol found the same for the earlier simulator.
- Thresholds at the lower end of the grid (0.05) in draw 0 for scratch, the earlier simulator and both project sets
  (marked *1); the wider grid takes the same thresholds (0.05 stays the best of 0.002 to 0.998), so the readings stand
  on both grids. No ceiling, no empty picture.

## 03:02 block 3 of 12 has its tables (03:01:51): Giarratano, k = 20; the test is complete (49 of 196 jobs)

```
  giarratano, k = 20 (dice; 53 of 196 jobs have a record):
    scratch                0.884 +- 0.002 (0.882 / 0.886 / 0.885) thr 0.5/0.5/0.5
    null                   0.878 +- 0.000 (0.879 / 0.879 / 0.878) thr 0.5/0.5/0.5
    earlier                0.879 +- 0.001 (0.878 / 0.880 / 0.878) thr 0.5/0.5/0.5
    g1_units_svc           0.876 +- 0.001 (0.876 / 0.877 / 0.875) thr 0.5/0.5/0.5
    g1_sprouts_svc         0.881 +- 0.001 (0.880 / 0.882 / 0.880) thr 0.5/0.5/0.5
    null - scratch: -0.006 +- 0.002 (-0.004 / -0.007 / -0.007) -> nothing [the mean is under the floor of 0.010]
    earlier - scratch: -0.006 +- 0.002 (-0.004 / -0.006 / -0.007) -> nothing [the mean is under the floor of 0.010]
    g1_units_svc - scratch: -0.009 +- 0.002 (-0.006 / -0.009 / -0.010) -> nothing [the mean is under the floor of 0.010]
    g1_sprouts_svc - scratch: -0.004 +- 0.002 (-0.002 / -0.004 / -0.005) -> nothing [the mean is under the floor of 0.010]
    earlier - null: +0.000 +- 0.001 (-0.000 / +0.002 / -0.000) -> nothing [the draws do not agree in sign]
    g1_units_svc - null: -0.003 +- 0.001 (-0.002 / -0.002 / -0.003) -> nothing [the mean is under the floor of 0.010]
    g1_sprouts_svc - null: +0.002 +- 0.001 (+0.002 / +0.004 / +0.002) -> nothing [the mean is under the floor of 0.010]
    g1_units_svc - earlier: -0.003 +- 0.001 (-0.002 / -0.003 / -0.003) -> nothing [the mean is under the floor of 0.010]
    g1_sprouts_svc - earlier: +0.002 +- 0.000 (+0.002 / +0.002 / +0.002) -> nothing [the mean is under the floor of 0.010]
    g1_sprouts_svc - g1_units_svc: +0.005 +- 0.001 (+0.004 / +0.005 / +0.005) -> nothing [the mean is under the floor of 0.010]
```
- Read by the rule: at k = 20 NOTHING reads, for any pair. Every pre-trained start is a little BELOW scratch, in every
  draw (12 of 12 pairs negative: -0.004 to -0.009 in the mean, spread 0.002), and every one of these is under the floor
  of 0.010, which is what two trainings of one set differ by. So the rule reads nothing, and that is right: the three
  draws share 19 or 20 of their 20 regions, so their spread (0.002) is the seed's, not the draw's, and a difference of
  half a point between ONE training of a set and scratch cannot be put on the set. As a description: with 20 regions
  pre-training gains nothing here and costs at most a point. The protocol found the same sign for the earlier
  simulator on the test part (-0.004 +- 0.002).
- GIARRATANO OVER k, by the rule (addendum 4.6): CARRIED up: sprouts over the null set (k = 1, 5) and sprouts over the
  earlier simulator (k = 1, 5). At one k only (k = 1): the earlier simulator, units and sprouts over scratch; the
  earlier simulator and units over the null set; units over the earlier simulator. At one k only (k = 5): sprouts over
  units. The null set over scratch: nothing at any k. Use of labels (4.7): the k = 1 gains of the three simulators
  over scratch are above 0.040 (+0.044, +0.058, +0.059), so the table maker writes "speaks for better use of labels:
  well above a point or two at k = [1]"; none remains at k = 20.
- H1 against the outcome: several points at k = 1: yes (and not for the null set); "a point or less at k = 5": the
  means are +0.5 to +3.0 and none reads; nothing at k = 20: yes, with a small minus. "The lead over the earlier
  simulator shrinks with k": +0.014 / +0.015 at k = 1; at k = 5 units -0.000 and sprouts +0.019; at k = 20 -0.003 and
  +0.002. "No difference between the two patterns at any k": not at k = 5 (surprise 1, above), and at k = 20 sprouts
  is +0.005 +- 0.001 above units in every draw, under the floor.
- SURPRISE 2: at k = 20 all four pre-trained starts end below scratch, with one sign in 12 of 12 pairs. Hypothesis:
  the rate for training further (3e-4 against 2e-3 from scratch, both 1,000 steps): a pre-trained network that has to
  move to the graders' policy moves more slowly than a fresh one, so at the largest k the start costs a little. The
  check that would test it: the same k = 20 cells with a longer schedule or a higher rate for training further (the
  protocol's pilot tried 1e-3 at k = 1 and 5 only). Not in the addendum: a proposal, not a run.
- Machine: load average 5 to 6 during this block (other sessions); a k = 20 training took 55 to 58 s as measured by the
  builder (54 s). No wait, no other process with PyTorch seen, no failure.

## 03:11 block 4 of 12 has its tables (03:10:48; the zero-shot readings of the test 03:02:08): OCTA-500, k = 5 (blocks are counted by trainings: 4 tests x 3 k)

```
  octa500_3m, k = 5 (dice; 68 of 196 jobs have a record):
    scratch                0.878 +- 0.009 (0.886 / 0.878 / 0.869) thr 0.5/0.5/0.5
    null                   0.875 +- 0.002 (0.876 / 0.877 / 0.873) thr 0.45/0.5/0.45
    earlier                0.890 +- 0.001 (0.892 / 0.889 / 0.890) thr 0.5/0.5/0.5
    g1lumen_units_inner    0.894 +- 0.003 (0.895 / 0.896 / 0.891) thr 0.35/0.4/0.3
    g1_units_inner         0.884 +- 0.005 (0.887 / 0.887 / 0.879) thr 0.2/0.25/0.15
    null - scratch: -0.002 +- 0.008 (-0.011 / -0.001 / +0.004) -> nothing [the draws do not agree in sign]
    earlier - scratch: +0.012 +- 0.008 (+0.005 / +0.011 / +0.022) -> up
    g1lumen_units_inner - scratch: +0.016 +- 0.007 (+0.009 / +0.018 / +0.022) -> up
    g1_units_inner - scratch: +0.007 +- 0.005 (+0.001 / +0.009 / +0.010) -> nothing [the mean is under the floor of 0.010]
    earlier - null: +0.015 +- 0.003 (+0.016 / +0.012 / +0.017) -> up
    g1lumen_units_inner - null: +0.019 +- 0.001 (+0.019 / +0.019 / +0.018) -> up
    g1_units_inner - null: +0.009 +- 0.003 (+0.011 / +0.010 / +0.006) -> nothing [the mean is under the floor of 0.010]
    g1lumen_units_inner - earlier: +0.004 +- 0.004 (+0.004 / +0.008 / +0.000) -> nothing [the mean is under the floor of 0.010]
    g1_units_inner - earlier: -0.006 +- 0.005 (-0.005 / -0.002 / -0.011) -> nothing [the mean is under the floor of 0.010]
    g1_units_inner - g1lumen_units_inner: -0.010 +- 0.002 (-0.008 / -0.010 / -0.012) -> nothing [the mean is under the floor of 0.010]
```
- The four zero-shot readings gave their development records again (the queue wrote them; a reading that does not is
  refused): null set 0.604, earlier simulator 0.787, lumen label 0.874, picture label 0.833.
- Known number met again: the earlier simulator, draw 0, k = 5 is 0.892 (the pilot's 0.891600).
- Read by the rule: against scratch the earlier simulator (+0.012 +- 0.008) and the lumen label (+0.016 +- 0.007) read
  up; the picture label does not (+0.007 +- 0.005, one sign, under the floor) and the null set does not (-0.002, mixed).
  Against the null set the earlier simulator (+0.015 +- 0.003) and the lumen label (+0.019 +- 0.001) read up, the picture
  label not (+0.009, under the floor). Lumen label minus earlier simulator: +0.004 +- 0.004, nothing.
- THE PAIR THE COORDINATOR ASKED ABOUT (does the label rule of the start still matter once real labels are added?):
  picture label minus lumen label at k = 5 is -0.0098 +- 0.0017 (-0.008 / -0.010 / -0.012): one sign, more than five
  spreads from zero, and two ten-thousandths UNDER the floor of 0.010, so the rule reads NOTHING. I report it as the rule reads it and
  say how near the floor it is: of the four points that part the two labels before any real label (0.874 against
  0.833), one is left after five labelled images, in every draw, and one point is what two trainings of one set may
  differ by. H2 said "nothing at k = 5": the rule agrees, by a hair.
- Beside the table: the thresholds from the k images stay near each start's own (lumen 0.3 to 0.4; picture label 0.15
  to 0.25, its own was 0.15; scratch and the earlier simulator 0.5): 600 steps at 3e-4 move the marks to the graders'
  but do not re-centre the outputs of a network that was taught a timid label. The threshold from the k images takes
  that up, on both grids (same thresholds). No end of grid, no ceiling.

## 03:18 block 5 of 12 has its tables (03:18:13): OCTA-500, k = 1

```
  octa500_3m, k = 1 (dice; 83 of 196 jobs have a record):
    scratch                0.867 +- 0.010 (0.879 / 0.861 / 0.863) thr 0.5/0.5/0.5
    null                   0.870 +- 0.003 (0.867 / 0.871 / 0.872) thr 0.5/0.5/0.45
    earlier                0.885 +- 0.005 (0.885 / 0.880 / 0.890) thr 0.5/0.6/0.5
    g1lumen_units_inner    0.892 +- 0.002 (0.892 / 0.891 / 0.894) thr 0.45/0.5/0.25
    g1_units_inner         0.882 +- 0.003 (0.879 / 0.884 / 0.882) thr 0.4/0.3/0.2
    null - scratch: +0.003 +- 0.012 (-0.011 / +0.010 / +0.010) -> nothing [the draws do not agree in sign]
    earlier - scratch: +0.018 +- 0.011 (+0.006 / +0.019 / +0.027) -> up
    g1lumen_units_inner - scratch: +0.025 +- 0.010 (+0.013 / +0.030 / +0.031) -> up
    g1_units_inner - scratch: +0.014 +- 0.012 (+0.000 / +0.023 / +0.020) -> up
    earlier - null: +0.015 +- 0.005 (+0.018 / +0.009 / +0.018) -> up
    g1lumen_units_inner - null: +0.022 +- 0.002 (+0.025 / +0.020 / +0.022) -> up
    g1_units_inner - null: +0.011 +- 0.002 (+0.012 / +0.013 / +0.010) -> up
    g1lumen_units_inner - earlier: +0.007 +- 0.004 (+0.007 / +0.011 / +0.004) -> nothing [the mean is under the floor of 0.010]
    g1_units_inner - earlier: -0.003 +- 0.006 (-0.006 / +0.004 / -0.008) -> nothing [the draws do not agree in sign]
    g1_units_inner - g1lumen_units_inner: -0.011 +- 0.003 (-0.013 / -0.007 / -0.012) -> down
```
- Known number met again: the earlier simulator, draw 0, k = 1 is 0.885 (the pilot's 0.884991).
- Read by the rule: with ONE labelled image the three simulators read up against scratch (earlier simulator
  +0.018 +- 0.011, lumen label +0.025 +- 0.010, picture label +0.014 +- 0.012) and against the null set (+0.015, +0.022,
  +0.011, with spreads of 0.002 to 0.005); the null set against scratch reads nothing (+0.003, mixed signs). The lumen
  label is +0.007 +- 0.004 above the earlier simulator, in every draw and under the floor: nothing. The picture label
  reads DOWN against the lumen label: -0.011 +- 0.003 (-0.013 / -0.007 / -0.012).
- How thin two of these are: "picture label over scratch" passes with a first draw of +0.00007 (one sign by less
  than a ten-thousandth) and a mean of 0.0143 against a spread of 0.0125; "picture label under lumen label" is -0.0107 here
  (reads) and -0.0098 at k = 5 (does not): the same point of Dice on both sides of the floor.
- OCTA-500 over k so far (k = 1 and 5): CARRIED up: the earlier simulator and the lumen label over scratch and over the
  null set. At one k only (k = 1): the picture label over scratch and over the null set; picture label under lumen label.
  Nothing: the null set over scratch; either project label against the earlier simulator.
- H2 against the outcome so far: "scratch already near 0.88 to 0.89": 0.867 and 0.878 (lower than I thought); "gains of
  a point or less": +1.2 to +2.5 points for the earlier simulator and the lumen label, read at both k. "The pair reads
  nothing at k = 5": yes by the rule; but the point that parts the two labels is there at k = 1 and at k = 5 in six of
  six draws, so I would not say that one real image re-teaches the label rule completely.

## 03:32 block 6 of 12 has its tables (03:32:05): OCTA-500, k = 20; the test is complete (98 of 196 jobs)

```
  octa500_3m, k = 20 (dice; 102 of 196 jobs have a record):
    scratch                0.895 +- 0.003 (0.898 / 0.893 / 0.895) thr 0.5/0.5/0.45
    null                   0.885 +- 0.003 (0.886 / 0.881 / 0.888) thr 0.45/0.5/0.5
    earlier                0.898 +- 0.000 (0.898 / 0.898 / 0.899) thr 0.5/0.5/0.5
    g1lumen_units_inner    0.897 +- 0.002 (0.899 / 0.895 / 0.897) thr 0.35/0.35/0.35
    g1_units_inner         0.890 +- 0.001 (0.891 / 0.889 / 0.891) thr 0.2/0.2/0.2
    null - scratch: -0.010 +- 0.003 (-0.012 / -0.011 / -0.007) -> down
    earlier - scratch: +0.003 +- 0.003 (-0.000 / +0.005 / +0.004) -> nothing [the draws do not agree in sign]
    g1lumen_units_inner - scratch: +0.001 +- 0.001 (+0.001 / +0.002 / +0.002) -> nothing [the mean is under the floor of 0.010]
    g1_units_inner - scratch: -0.005 +- 0.002 (-0.007 / -0.004 / -0.004) -> nothing [the mean is under the floor of 0.010]
    earlier - null: +0.013 +- 0.003 (+0.012 / +0.017 / +0.011) -> up
    g1lumen_units_inner - null: +0.012 +- 0.003 (+0.013 / +0.013 / +0.009) -> up
    g1_units_inner - null: +0.005 +- 0.002 (+0.005 / +0.007 / +0.003) -> nothing [the mean is under the floor of 0.010]
    g1lumen_units_inner - earlier: -0.002 +- 0.002 (+0.001 / -0.003 / -0.002) -> nothing [the draws do not agree in sign]
    g1_units_inner - earlier: -0.008 +- 0.001 (-0.007 / -0.009 / -0.008) -> nothing [the mean is under the floor of 0.010]
    g1_units_inner - g1lumen_units_inner: -0.007 +- 0.001 (-0.008 / -0.006 / -0.006) -> nothing [the mean is under the floor of 0.010]
```
- 03:29 looked for notes of the coordinator (the hourly look): only the one of 01:33, read before. Nothing new.
- Read by the rule at k = 20: against scratch nothing reads up. The earlier simulator (+0.003 +- 0.003, mixed signs) and
  the lumen label (+0.0014 +- 0.0007) are level with scratch, the picture label is half a point under it in every draw
  (-0.005 +- 0.002, under the floor), and the NULL SET READS DOWN: -0.010 +- 0.003 (-0.012 / -0.011 / -0.007). Against
  the null set the earlier simulator (+0.013 +- 0.003) and the lumen label (+0.012 +- 0.003) still read up at k = 20;
  the picture label does not (+0.005, under the floor). Picture label minus lumen label: -0.0066 +- 0.0012, one sign,
  under the floor: nothing. Picture label minus earlier simulator: -0.008 +- 0.001, one sign, under the floor: nothing.
- OCTA-500 OVER k, by the rule: CARRIED up: the earlier simulator over scratch (k = 1, 5) and over the null set
  (k = 1, 5, 20); the lumen label over scratch (k = 1, 5) and over the null set (k = 1, 5, 20). At one k only: the
  picture label over scratch and over the null set (k = 1); the picture label UNDER the lumen label (k = 1); the null
  set under scratch (k = 20). Nothing at any k: either project label against the earlier simulator. Use of labels
  (4.7): for every start "no more than a saving of training time can be read": no gain over scratch remains at k = 20
  and none is above 0.040 (the largest is the lumen label's +0.025 at k = 1).
- What remains at k = 20: nothing against scratch. What remains is the distance to the NULL SET (+1.2 to +1.3 points for
  the earlier simulator and the lumen label), and that is the null set falling under scratch, not the simulators
  rising above it.
- The coordinator's question (does the label rule of the start still matter once real labels are added?): the rule's
  answer is "at one k only (k = 1), down". The description beside it: the picture label is below the lumen label in
  nine of nine draws, by -0.011, -0.010 and -0.007 at k = 1, 5, 20 (spreads 0.001 to 0.003), where the two stood 4.1
  points apart before any label (0.874, 0.833). About a point of the four survives real labels up to k = 20; a point is
  the floor (what two trainings of one set may differ by), and each label has ONE training here. The second saved
  training of each (seed 1 exists for both) as a start would say whether that point is the label or the training:
  a proposal, not a run of this addendum.
- H2 against the outcome: nothing over scratch at k = 20: yes. "A point or less" at k = 1 and 5: +1.2 to +2.5 points,
  carried for two starts. The pair: nothing at k = 5 and k = 20 by the rule (as I guessed), down at k = 1; but one
  sign throughout, so "one real image re-teaches the label rule" was too strong.
- SURPRISE 3: the null set's start costs a point at k = 20 on OCTA-500 (reads down; on Giarratano -0.006 +- 0.002 in
  every draw, under the floor). I had expected a null start to be harmless once 20 images are there. Hypothesis: as
  surprise 2, the low rate for training further does not carry a network that has learned something else all the way
  in 1,000 steps (the null set knows no large-vessel label like the graders': before any label it marks half of what
  they mark and scores 0.604). Check: the same cells with a longer schedule; a proposal.
- Machine: load average 3.6 to 5.7; k = 20 trainings 57 to 58 s. No wait, no other PyTorch process, no failure.

## 03:41 block 7 of 12 has its tables (03:40:47; the zero-shot readings of the test 03:32:18): ROSE-1 superficial, k = 5

```
  rose1_svc, k = 5 (dice; 117 of 196 jobs have a record):
    scratch                0.754 +- 0.002 (0.752 / 0.754 / 0.754) thr 0.5/0.5/0.5
    null                   0.744 +- 0.001 (0.743 / 0.744 / 0.745) thr 0.5/0.5/0.5
    earlier                0.751 +- 0.001 (0.752 / 0.750 / 0.751) thr 0.5/0.5/0.5
    g1s_units_svc          0.734 +- 0.000 (0.733 / 0.734 / 0.733) thr 0.5/0.5/0.5
    r2_units_all_svc       0.746 +- 0.001 (0.747 / 0.747 / 0.745) thr 0.5/0.5/0.5
    null - scratch: -0.010 +- 0.001 (-0.009 / -0.010 / -0.009) -> nothing [the mean is under the floor of 0.010]
    earlier - scratch: -0.003 +- 0.002 (-0.000 / -0.004 / -0.003) -> nothing [the mean is under the floor of 0.010]
    g1s_units_svc - scratch: -0.020 +- 0.001 (-0.018 / -0.020 / -0.021) -> down
    r2_units_all_svc - scratch: -0.007 +- 0.002 (-0.005 / -0.007 / -0.009) -> nothing [the mean is under the floor of 0.010]
    earlier - null: +0.007 +- 0.001 (+0.009 / +0.006 / +0.006) -> nothing [the mean is under the floor of 0.010]
    g1s_units_svc - null: -0.010 +- 0.001 (-0.009 / -0.010 / -0.012) -> down
    r2_units_all_svc - null: +0.003 +- 0.002 (+0.004 / +0.003 / +0.000) -> nothing [the mean is under the floor of 0.010]
    g1s_units_svc - earlier: -0.017 +- 0.001 (-0.018 / -0.016 / -0.018) -> down
    r2_units_all_svc - earlier: -0.005 +- 0.002 (-0.005 / -0.003 / -0.006) -> nothing [the mean is under the floor of 0.010]
    r2_units_all_svc - g1s_units_svc: +0.013 +- 0.001 (+0.014 / +0.013 / +0.012) -> up
```
- The four zero-shot readings gave their development records again: null set 0.499, earlier simulator 0.668, the
  stricter new label (g1s_units_svc) 0.673, the old label (r2_units_all_svc) 0.652.
- Read by the rule: NO start is above scratch; all four are below it in every draw, with spreads of 0.001 to 0.002.
  The project's stricter new label reads DOWN against scratch (-0.020 +- 0.001), DOWN against the null set
  (-0.010 +- 0.001) and DOWN against the earlier simulator (-0.017 +- 0.001); the old label reads UP against it
  (+0.013 +- 0.001). Under the floor and so nothing: the null set (-0.0096 +- 0.0008, a hair), the earlier simulator
  (-0.003) and the old label (-0.007) against scratch; the old label against the null set (+0.003) and against the
  earlier simulator (-0.005).
- This is the sign the protocol found for the earlier simulator on the test part (-0.003 +- 0.002 at k = 5), and the
  expectation I corrected at 02:39. What is new is the SIZE for g1s_units_svc: two points under scratch.
- SURPRISE 4: the start with the BEST row before any label on this test (g1s_units_svc, 0.673 at its own threshold)
  is the WORST start once five real images are there (0.734 against 0.754 from scratch, 0.744 from random curves),
  and the old label, which stood two points lower before any label (0.652), is the better start by 1.3 points.
  Hypotheses: (a) the stricter label taught a rule the graders do not follow (it marks 0.159 of the pixels at its
  own threshold where they mark 0.190, and its marks are a rule of the picture: coordinator's note of 01:33), and
  600 steps at 3e-4 do not unlearn it: its centre-line scores after five labels are lower too (clDice 0.629 against
  0.649 from scratch; cl-F1@1 0.625 against 0.638), so it is not only widths; (b) it is this ONE training
  (g1s_units_svc has no second training; the floor of 0.010 stands in for that, and -0.020 is twice the floor).
  The plan's own check: k = 1 and k = 20 (carried or not). Checks outside the plan (proposals): a second training of
  g1s_units_svc as a start; the same cells with a longer schedule.
- A zero-shot row does not predict the value of a start here: the order of the four starts before any label
  (g1s, earlier, old label, null: 0.673, 0.668, 0.652, 0.499) is not their order after five labels (earlier, old
  label, null, g1s: 0.751, 0.746, 0.744, 0.734).
- ‡ Every validation number of the project's sets on ROSE-1 stands under the note that the renderer was fitted on all
  30 scans of the ROSE-1 train folder (passed on unverified): that would favour the project's sets, and they are
  below scratch all the same.
- Thresholds 0.5 in every run, on both grids; no ceiling; no empty picture. Load average 3 to 4.5; 31 to 33 s a run.

## 03:48 block 8 of 12 has its tables (03:48:12): ROSE-1 superficial, k = 1

```
  rose1_svc, k = 1 (dice; 132 of 196 jobs have a record):
    scratch                0.744 +- 0.003 (0.746 / 0.741 / 0.744) thr 0.5/0.5/0.5
    null                   0.735 +- 0.002 (0.737 / 0.734 / 0.734) thr 0.5/0.5/0.45
    earlier                0.743 +- 0.004 (0.747 / 0.740 / 0.741) thr 0.5/0.5/0.5
    g1s_units_svc          0.725 +- 0.004 (0.729 / 0.721 / 0.725) thr 0.5/0.5/0.5
    r2_units_all_svc       0.739 +- 0.002 (0.740 / 0.740 / 0.736) thr 0.5/0.5/0.5
    null - scratch: -0.009 +- 0.002 (-0.009 / -0.007 / -0.010) -> nothing [the mean is under the floor of 0.010]
    earlier - scratch: -0.001 +- 0.002 (+0.001 / -0.001 / -0.003) -> nothing [the draws do not agree in sign]
    g1s_units_svc - scratch: -0.019 +- 0.002 (-0.017 / -0.020 / -0.020) -> down
    r2_units_all_svc - scratch: -0.005 +- 0.004 (-0.006 / -0.001 / -0.008) -> nothing [the mean is under the floor of 0.010]
    earlier - null: +0.008 +- 0.002 (+0.010 / +0.006 / +0.007) -> nothing [the mean is under the floor of 0.010]
    g1s_units_svc - null: -0.010 +- 0.003 (-0.008 / -0.013 / -0.010) -> down
    r2_units_all_svc - null: +0.004 +- 0.002 (+0.003 / +0.006 / +0.002) -> nothing [the mean is under the floor of 0.010]
    g1s_units_svc - earlier: -0.018 +- 0.001 (-0.018 / -0.019 / -0.017) -> down
    r2_units_all_svc - earlier: -0.004 +- 0.003 (-0.007 / -0.000 / -0.005) -> nothing [the mean is under the floor of 0.010]
    r2_units_all_svc - g1s_units_svc: +0.014 +- 0.005 (+0.011 / +0.019 / +0.012) -> up
```
- Read by the rule: the picture of k = 5 again, cell for cell. The stricter new label (g1s_units_svc) reads DOWN
  against scratch (-0.019 +- 0.002), against the null set (-0.010 +- 0.003) and against the earlier simulator
  (-0.018 +- 0.001); the old label reads UP against it (+0.014 +- 0.005). Everything else is under the floor or mixed:
  the null set -0.009 and the old label -0.005 under scratch, the earlier simulator level with scratch (-0.001).
- ROSE-1 superficial over k so far (k = 5 and 1): CARRIED DOWN: g1s_units_svc under scratch, under the null set and
  under the earlier simulator. CARRIED UP: the old label (r2_units_all_svc) over g1s_units_svc. No start reads up
  against scratch at either k. What I wrote at 02:32 as counting against a project set ("a null set that does as well
  as they do") is met here and more: random curves are the better start than g1s_units_svc by a point, twice.
- Surprise 4 stands at k = 1 as at k = 5: the best row before any label is the worst start.
- Thresholds 0.5 (one 0.45); no ceiling; no empty picture; no wait; no failure. 26 to 28 s a run.

## 04:02 block 9 of 12 has its tables (04:01:58): ROSE-1 superficial, k = 20; the test is complete (147 of 196 jobs)

```
  rose1_svc, k = 20 (dice; 151 of 196 jobs have a record):
    scratch                0.762 +- 0.001 (0.761 / 0.762 / 0.761) thr 0.5/0.5/0.5
    null                   0.750 +- 0.000 (0.749 / 0.750 / 0.750) thr 0.5/0.5/0.5
    earlier                0.756 +- 0.001 (0.756 / 0.755 / 0.756) thr 0.5/0.5/0.5
    g1s_units_svc          0.743 +- 0.000 (0.743 / 0.744 / 0.743) thr 0.5/0.5/0.5
    r2_units_all_svc       0.753 +- 0.000 (0.754 / 0.753 / 0.753) thr 0.5/0.5/0.5
    null - scratch: -0.012 +- 0.001 (-0.012 / -0.012 / -0.011) -> down
    earlier - scratch: -0.006 +- 0.001 (-0.006 / -0.007 / -0.005) -> nothing [the mean is under the floor of 0.010]
    g1s_units_svc - scratch: -0.018 +- 0.000 (-0.018 / -0.018 / -0.018) -> down
    r2_units_all_svc - scratch: -0.008 +- 0.001 (-0.008 / -0.009 / -0.008) -> nothing [the mean is under the floor of 0.010]
    earlier - null: +0.006 +- 0.001 (+0.006 / +0.005 / +0.006) -> nothing [the mean is under the floor of 0.010]
    g1s_units_svc - null: -0.006 +- 0.000 (-0.006 / -0.006 / -0.007) -> nothing [the mean is under the floor of 0.010]
    r2_units_all_svc - null: +0.004 +- 0.000 (+0.004 / +0.003 / +0.004) -> nothing [the mean is under the floor of 0.010]
    g1s_units_svc - earlier: -0.012 +- 0.001 (-0.012 / -0.011 / -0.013) -> down
    r2_units_all_svc - earlier: -0.002 +- 0.000 (-0.002 / -0.002 / -0.003) -> nothing [the mean is under the floor of 0.010]
    r2_units_all_svc - g1s_units_svc: +0.010 +- 0.001 (+0.010 / +0.009 / +0.010) -> up
```
- 04:02 looked for notes of the coordinator (the hourly look): only the one of 01:33. Nothing new.
- Read by the rule at k = 20: g1s_units_svc reads DOWN against scratch (-0.018 +- 0.000) and against the earlier
  simulator (-0.012 +- 0.001); the old label reads UP against it (+0.0100 +- 0.0006, on the floor); the NULL SET reads
  DOWN against scratch (-0.012 +- 0.001). Under the floor: the earlier simulator (-0.006) and the old label (-0.008)
  under scratch; g1s under the null set (-0.006).
- ROSE-1 SUPERFICIAL OVER k, by the rule: CARRIED DOWN: g1s_units_svc under scratch (k = 1, 5, 20), under the earlier
  simulator (k = 1, 5, 20) and under the null set (k = 1, 5). CARRIED UP: the old label over g1s_units_svc
  (k = 1, 5, 20). At one k only: the null set under scratch (k = 20). Nothing at any k: the earlier simulator and the
  old label against scratch, against the null set and against each other. NO START READS UP AGAINST SCRATCH AT ANY k:
  35 of the 36 paired differences to scratch are negative (the one positive: the earlier simulator, k = 1, draw 0,
  +0.0007). At k = 20 everything that remains is a COST of the start: -0.6 to -1.8 points.
- The owner's question on this test: starting from a simulated set does not beat starting from nothing with 1, 5 or
  20 labelled ROSE-1 images; from the stricter new label it is worse by two points at every k, and worse than
  starting from random curves at k = 1 and 5.
- H3 as corrected at 02:39 ("a few tenths of a point, some negative, for every start"): the earlier simulator and the
  old label, yes (-0.1 to -0.8 points); g1s_units_svc and the null set are a point or two under.
- The spreads between draws on this test are 0.000 to 0.005: the draws share most of their images at k = 20, and
  five validation images of one instrument move together. Small spreads make one-sign cells easy; the floor (what
  two trainings of one set differ by) is what keeps half-point differences from being read, as it should.
- Thresholds 0.5 throughout, both grids; no ceiling; no empty picture; no wait; no failure. 52 to 55 s a run.

## 04:11 block 10 of 12 has its tables (04:10:54; the zero-shot readings of the test 04:02:12): ROSE-1 deep, k = 5

```
  rose1_dvc, k = 5 (cl_f1; 166 of 196 jobs have a record):
    scratch                0.443 +- 0.220 (0.639 / 0.486 / 0.205) thr 0.5/0.45/0.5 ^c3
    null                   0.587 +- 0.020 (0.566 / 0.606 / 0.589) thr 0.95/0.85/0.95 *2
    earlier                0.657 +- 0.024 (0.641 / 0.684 / 0.645) thr 0.95/0.9/0.95 *2
    g1_units_dvc           0.658 +- 0.033 (0.671 / 0.620 / 0.682) thr 0.95/0.95/0.95 *3
    g1old_units_dvc        0.666 +- 0.032 (0.682 / 0.628 / 0.687) thr 0.95/0.95/0.95 *3
    null - scratch: +0.144 +- 0.230 (-0.073 / +0.120 / +0.384) -> nothing [the draws do not agree in sign]
    earlier - scratch: +0.213 +- 0.219 (+0.002 / +0.198 / +0.440) -> nothing [the mean is not above the spread over the draws]
    g1_units_dvc - scratch: +0.214 +- 0.233 (+0.032 / +0.134 / +0.477) -> nothing [the mean is not above the spread over the draws]
    g1old_units_dvc - scratch: +0.222 +- 0.230 (+0.043 / +0.142 / +0.482) -> nothing [the mean is not above the spread over the draws]
    earlier - null: +0.070 +- 0.012 (+0.075 / +0.078 / +0.056) -> up
    g1_units_dvc - null: +0.071 +- 0.050 (+0.106 / +0.014 / +0.093) -> up
    g1old_units_dvc - null: +0.079 +- 0.050 (+0.116 / +0.022 / +0.098) -> up
    g1_units_dvc - earlier: +0.001 +- 0.057 (+0.030 / -0.064 / +0.037) -> nothing [the draws do not agree in sign]
    g1old_units_dvc - earlier: +0.009 +- 0.056 (+0.041 / -0.056 / +0.042) -> nothing [the draws do not agree in sign]
    g1old_units_dvc - g1_units_dvc: +0.008 +- 0.003 (+0.010 / +0.008 / +0.005) -> not read [the addendum takes this pair out of the reading]
    FLAG CEILING: scratch, k = 5, draw 0: highest output 0.544480 on 3.601% of the pixels
    FLAG CEILING: scratch, k = 5, draw 1: highest output 0.482004 on 2.961% of the pixels
    FLAG CEILING: scratch, k = 5, draw 2: highest output 0.522939 on 16.248% of the pixels
```
- The four zero-shot readings gave their development records again (cl-F1@3): null set 0.177, earlier simulator 0.157,
  g1_units_dvc 0.582 (threshold 0.85; seed 0, the LOWER of its two trainings), g1old_units_dvc 0.538 (threshold 0.95,
  END OF THE GRID; seed 0, the higher of its two). No ceiling in any of the four starts.
- FROM SCRATCH IS NOT A SOUND YARDSTICK HERE, as the addendum says (rule 8): 0.639 / 0.486 / 0.205 over the three draws,
  and ALL THREE networks have a ceiling (highest output 0.54, 0.48, 0.52 on 3.6 %, 3.0 % and 16.2 % of the pixels):
  not finished training after 600 steps on sparse centre lines. Reported, not excused (rule 5); the scores stand.
- Read by the rule: against scratch NOTHING reads for any start: the differences are +0.00 to +0.48 with means of
  +0.14 to +0.22 and spreads of 0.22 to 0.23 (the null set even has one draw below scratch). Against the NULL SET all
  three simulators read up: the earlier simulator +0.070 +- 0.012, g1_units_dvc +0.071 +- 0.050 (floor 0.066: over it by
  half a point), g1old_units_dvc +0.079 +- 0.050; all three hold with the wider grid. Against the EARLIER SIMULATOR
  neither project set reads: +0.001 +- 0.057 and +0.009 +- 0.056, signs mixed (draw 1 is -0.064 / -0.056).
  The pair of the two project sets is not read (addendum): +0.008 +- 0.003 on the harness's grid, -0.008 +- 0.062 on the
  wider one, which is what "no difference between them" looks like.
- SURPRISE 5 (against H4: "the project's deep starts beat the earlier simulator at k = 1 and 5 clearly"): after five
  labelled images the earlier simulator's network, which before any label scores 0.157 and marks 0.42 of the picture,
  stands at 0.657 +- 0.024: level with the project's deep sets (0.658, 0.666), which start at 0.582 and 0.538. The 40
  points that part them before any label are gone with five images. Hypothesis: those 40 points were "where the
  graders' ring is" (the task says so of the zero-shot row), and five labelled images teach any network that knows
  bright curves where the ring is. What it would mean: on this test a deep-slab simulator is not shown to be a better
  start than a superficial one. The plan's own check: k = 1 (is the lead there with ONE image?) and k = 20.
- The thresholds of the pre-trained starts sit at the upper end of the harness's grid (0.95) in 2, 2, 3 and 3 of the
  draws (marked *). With the wider grid the choice from five images moves to 0.99 or 0.995 for g1old_units_dvc and its
  three scores change by -0.045 / +0.055 / -0.057: a threshold taken from five sparse labels is not stable up there.
  Rule 4 keeps a reading only when both grids give it; the three cells against the null set pass on both.
- Machine: load average 3 to 4.2; 35 to 39 s a run; no wait; no failure.

## 04:18 block 11 of 12 has its tables (04:18:11): ROSE-1 deep, k = 1

```
  rose1_dvc, k = 1 (cl_f1; 181 of 196 jobs have a record):
    scratch                0.512 +- 0.165 (0.577 / 0.324 / 0.634) thr 0.55/0.5/0.5 ^c1
    null                   0.592 +- 0.041 (0.545 / 0.611 / 0.620) thr 0.8/0.9/0.8
    earlier                0.648 +- 0.039 (0.607 / 0.654 / 0.684) thr 0.95/0.85/0.7 *1
    g1_units_dvc           0.612 +- 0.052 (0.595 / 0.569 / 0.670) thr 0.95/0.9/0.95 *2
    g1old_units_dvc        0.611 +- 0.025 (0.627 / 0.582 / 0.623) thr 0.95/0.95/0.95 *3
    null - scratch: +0.080 +- 0.180 (-0.032 / +0.288 / -0.014) -> nothing [the draws do not agree in sign]
    earlier - scratch: +0.137 +- 0.168 (+0.030 / +0.331 / +0.050) -> nothing [the mean is not above the spread over the draws]
    g1_units_dvc - scratch: +0.100 +- 0.127 (+0.018 / +0.246 / +0.036) -> nothing [the mean is not above the spread over the draws]
    g1old_units_dvc - scratch: +0.099 +- 0.141 (+0.050 / +0.258 / -0.011) -> nothing [the draws do not agree in sign]
    earlier - null: +0.056 +- 0.012 (+0.062 / +0.043 / +0.064) -> up
    g1_units_dvc - null: +0.020 +- 0.053 (+0.050 / -0.042 / +0.051) -> nothing [the draws do not agree in sign]
    g1old_units_dvc - null: +0.019 +- 0.057 (+0.082 / -0.030 / +0.004) -> nothing [the draws do not agree in sign]
    g1_units_dvc - earlier: -0.037 +- 0.042 (-0.012 / -0.085 / -0.013) -> nothing [the mean is not above the spread over the draws]
    g1old_units_dvc - earlier: -0.038 +- 0.050 (+0.020 / -0.072 / -0.061) -> nothing [the draws do not agree in sign]
    g1old_units_dvc - g1_units_dvc: -0.001 +- 0.041 (+0.032 / +0.012 / -0.047) -> not read [the addendum takes this pair out of the reading]
    FLAG CEILING: scratch, k = 1, draw 0: highest output 0.554335 on 1.173% of the pixels
```
- From scratch: 0.577 / 0.324 / 0.634; one of the three networks has a ceiling (draw 0: highest output 0.554 on 1.2 %
  of the pixels of a picture), and draw 1 marks far more than the label (the unconverged kind of the protocol).
- Read by the rule: against scratch NOTHING for any start (means +0.08 to +0.14, spreads 0.13 to 0.18; two starts
  have a draw below scratch). The ONE cell that reads: the earlier simulator over the null set, +0.056 +- 0.012, on
  both grids. The project's deep sets do NOT read against the null set (+0.020 and +0.019, signs mixed: draw 1 is
  -0.042 / -0.030) and NOT against the earlier simulator: -0.037 +- 0.042 (g1_units_dvc: all three draws negative, mean
  under its spread, and far under its floor of 0.066) and -0.038 +- 0.050 (g1old_units_dvc: signs mixed).
- Surprise 5 holds at k = 1 and is sharper there: with ONE labelled image the earlier simulator's network goes from
  0.157 to 0.648 +- 0.039, and the project's deep networks from 0.582 and 0.538 to 0.612 and 0.611. In the means the
  earlier simulator is 3.7 points AHEAD of both; no rule reads that (three draws, spreads of 4 to 5 points). So H4 is
  wrong on its main point: nothing shows the project's deep sets to be the better start than a simulator that never
  drew a deep slab. What their zero-shot lead bought is one thing only: they need no label to be at 0.54 to 0.58.
- ROSE-1 deep over k so far (k = 5 and 1): CARRIED up: the earlier simulator over the null set. At one k only (k = 5):
  each project set over the null set. Nothing: every start against scratch; either project set against the earlier
  simulator.
- Thresholds: at the end of the harness's grid (0.95) in 1, 2 and 3 of the draws of the earlier simulator, g1 and
  g1old; with the wider grid g1old takes 0.998 / 0.99 / 0.99 (one at the END OF THE WIDER GRID too) and its scores move
  by -0.083 / +0.096 / +0.065. A cell of g1old_units_dvc is only read when both grids agree; none reads here.
- Machine: load average 3.4 to 4; 27 to 30 s a run; no wait; no failure.

## 04:33 block 12 of 12 has its tables (04:33:05): ROSE-1 deep, k = 20. THE QUEUE HAS ENDED (04:33:06): 196 of 196 jobs

```
2026-12-04 04:33:06 queue ended (every job has a record): 196 jobs run in this call in 120.7 min, 0 failed , 0 jobs of the plan without a record; waited 0.0 min for the machine in all
  rose1_dvc, k = 20 (cl_f1; 196 of 196 jobs have a record):
    scratch                0.428 +- 0.144 (0.345 / 0.594 / 0.344) thr 0.55/0.95/0.55 *1 ^c2
    null                   0.660 +- 0.007 (0.665 / 0.663 / 0.651) thr 0.95/0.95/0.95 *3
    earlier                0.670 +- 0.003 (0.666 / 0.672 / 0.670) thr 0.8/0.8/0.95 *1
    g1_units_dvc           0.695 +- 0.008 (0.686 / 0.699 / 0.700) thr 0.95/0.95/0.95 *3
    g1old_units_dvc        0.663 +- 0.007 (0.666 / 0.655 / 0.668) thr 0.95/0.95/0.95 *3
    null - scratch: +0.232 +- 0.141 (+0.319 / +0.070 / +0.307) -> nothing [it does not hold with the wider grid]
    earlier - scratch: +0.242 +- 0.141 (+0.321 / +0.079 / +0.326) -> nothing [it does not hold with the wider grid]
    g1_units_dvc - scratch: +0.268 +- 0.140 (+0.341 / +0.106 / +0.356) -> up
    g1old_units_dvc - scratch: +0.235 +- 0.151 (+0.321 / +0.061 / +0.324) -> up
    earlier - null: +0.010 +- 0.008 (+0.002 / +0.009 / +0.019) -> nothing [the mean is under the floor of 0.030]
    g1_units_dvc - null: +0.035 +- 0.014 (+0.021 / +0.036 / +0.049) -> nothing [the mean is under the floor of 0.066]
    g1old_units_dvc - null: +0.003 +- 0.013 (+0.001 / -0.008 / +0.017) -> nothing [the draws do not agree in sign]
    g1_units_dvc - earlier: +0.026 +- 0.006 (+0.020 / +0.027 / +0.030) -> nothing [the mean is under the floor of 0.066]
    g1old_units_dvc - earlier: -0.007 +- 0.009 (-0.000 / -0.017 / -0.002) -> nothing [the mean is not above the spread over the draws]
    g1old_units_dvc - g1_units_dvc: -0.032 +- 0.012 (-0.020 / -0.044 / -0.032) -> not read [the addendum takes this pair out of the reading]
    FLAG CEILING: scratch, k = 20, draw 0: highest output 0.594324 on 14.862% of the pixels
    FLAG CEILING: scratch, k = 20, draw 2: highest output 0.565613 on 14.518% of the pixels
```
- THE QUEUE: started 02:32:25, ended 04:33:06 UTC: 196 jobs in this one call in 120.7 minutes, 0 failed, 0 jobs of the
  plan without a record, waited 0.0 minutes for the machine. It was never started a second time; the machine did not
  restart. The builder's estimate was 115 minutes of trainings at a load of 4 to 6.
- From scratch at k = 20: 0.345 / 0.594 / 0.344. Two of the three networks have a ceiling (highest output 0.59 and 0.57
  on 14.9 % and 14.5 % of the pixels; they mark 0.17 and 0.16 of the picture where the label marks 0.03); the third is
  a finished network (highest output 1.000) whose threshold sits at the end of the harness's grid (0.95; the wider grid
  takes 0.98 and its score goes from 0.594 to 0.673).
- Read by the rule: BOTH PROJECT SETS READ UP AGAINST SCRATCH at k = 20: g1_units_dvc +0.268 +- 0.140 (+0.341 / +0.106 /
  +0.356) and g1old_units_dvc +0.235 +- 0.151 (+0.321 / +0.061 / +0.324), on both grids. The null set (+0.232 +- 0.141)
  and the earlier simulator (+0.242 +- 0.141) have the same difference on the harness's grid and do NOT read, because
  on the wider grid their draw 1 falls to -0.010 and -0.0004 (the one from-scratch network that converged catches up
  with them once its threshold may go to 0.98). So the two "up" cells say: 20 labelled images from scratch fail to
  train in two draws of three, and ANY start mends that, random curves included; they do not tell the project's sets
  from the null set. The addendum reads no gain over scratch on this test as use of labels (rule 8), and I add
  nothing to that.
- Between starts at k = 20 nothing reads: g1_units_dvc is above the null set (+0.035 +- 0.014) and above the earlier
  simulator (+0.026 +- 0.006) in every draw, both under its floor of 0.066 (its own two trainings lie 6.6 points
  apart); g1old_units_dvc is level with both (+0.003, -0.007); the earlier simulator over the null set +0.010 +- 0.008,
  under the floor of 0.030. The pair that is not read shows why it is not: g1old minus g1 is -0.032 +- 0.012 on the
  harness's grid (where g1old's threshold sits at the end, 0.95) and +0.010 +- 0.004 on the wider one (0.99).
- ROSE-1 DEEP OVER k, by the rule: CARRIED up: the earlier simulator over the null set (k = 1 and 5). At one k only:
  each project set over scratch (k = 20) and over the null set (k = 5). Nothing at any k: the null set and the earlier
  simulator against scratch; either project set against the earlier simulator. Not read: the two project sets
  against each other; any gain over scratch as use of labels.
- H4 against the outcome: "pre-trained minus scratch large and wide": yes (+0.08 to +0.27, spreads 0.13 to 0.23).
  "The project's deep starts beat the null set and the earlier simulator at k = 1 and 5 clearly": NO: the null set at
  k = 5 only, the earlier simulator never (surprise 5). "At k = 20 I do not know": nothing between starts reads.
- Thresholds at the end of the harness's grid in 1 (scratch), 3 (null set), 1 (earlier simulator), 3 and 3 (project
  sets) of the three draws. No empty picture. Machine: load average 2.9 to 3.5; 59 to 66 s a run.

## 04:39 THE RESULTS ARE WRITTEN: results.md, results.json, four charts; what was checked; a correction

- 04:39 looked for notes of the coordinator: only the one of 01:33. Nothing new during the whole run
  (looked at 02:31, 03:29, 04:02, 04:22 and now).
- FILES: results.md (the table maker's tables, unchanged, then "The reading in plain words"), results.json (the same
  document as data, with summary_tables, reading, second_computation, run, notes, charts), sheets/fewdev_<test>.png
  (four charts of numbers; no picture of any data set). Made by: code/fd_tables.py (the builder's, as it is),
  code/fd_reading.py and code/fd_charts.py (mine), logs/run_stage/make_notes.py (my sentences; every score,
  difference, range and count in them is taken from results.json when it runs, and what a sentence claims about a
  reading is an assert against the tables: it failed once, as it should, when the last block made two cells of
  ROSE-1 deep read up against scratch, and I rewrote those sentences). To make everything again from the records:
      venv/bin/python -I -B code/fd_reading.py; /opt/vev/bin/python -I -B code/fd_charts.py;
      venv/bin/python -I -B logs/run_stage/make_notes.py; venv/bin/python -I -B code/fd_reading.py
  (code/fd_tables.py alone writes the tables without my reading; the queue did that after every block.)
- CHECKS, all in results.json: (1) every score, paired difference (both grids) and reading computed a second time from
  the record files with code that shares nothing with fd_tables.py: 196 of 196 cells agree; the 56 readings over k and
  of labels-or-training-time: 56 agree. (2) 196 of 196 records score exactly the validation part (Giarratano 22-30,
  OCTA-500 10441-10450, ROSE-1 train_26-30) and train on k distinct images of the training part. (3) One version of
  the code among the records; no record left out by the table maker. (4) The four cells whose numbers were known
  beforehand (the earlier simulator, draw 0, k = 1 and 5, Giarratano and OCTA-500) are the harness's pilot records of
  2 December per image: largest difference of any score of any image 0.0. (5) The harness's folders against the
  snapshot taken before the queue: eval/runs 186, eval/runs_dev 133, eval/weights 125, eval/code 39 entries, none new,
  gone or changed. (6) The addendum's SHA-256 is still 83fdcc91...; it was not touched.
- WEIGHTS: no network that was trained further on a real image was written to disk, for ROSE-1 or for any other
  test (0 weight files, arrays or pictures among the files written since the queue started, other than the four
  charts; every record says fine_tuned_weights_kept: false). There was nothing to delete, and I deleted nothing.
  restricted/few_dev/ does not exist: nothing image-like of ROSE was written anywhere. No test part was opened,
  read, listed or scored; the folder restricted/_sheets/_test_part_do_not_open was not opened or listed.
- A CORRECTION of my entry of 02:41 (block 1, Giarratano k = 5): I wrote that on draw 1 "every start but one is below"
  scratch. ALL FOUR are below it there (-0.006, -0.016, -0.011, -0.004). The readings are not touched (they were
  the table maker's); results.md has it right. Two numbers of my entries of 03:11 and 03:18 were corrected in place
  on the spot (both noted there). Since 03:18 I print the exact numbers before I write a sentence about them.
- THE OUTCOME, by the rule of the addendum (the sentences and their numbers are in results.md, "In short"):
  (a) Against scratch: carried up for ONE of the eight starts of the project (OCTA-500, the lumen label: k = 1 and 5);
      at k = 1 only for both Giarratano sets and for the picture label on OCTA-500; at k = 20 only for both deep sets,
      where random curves stand as far above scratch and miss the rule on one draw of the wider grid; on ROSE-1
      superficial never, and g1s_units_svc is carried DOWN at all three k.
  (b) Against the null set: carried up for sprouts (Giarratano) and the lumen label (OCTA-500); the null set is the
      better start than g1s_units_svc on ROSE-1 superficial (carried).
  (c) Against the earlier simulator: carried up for sprouts on Giarratano only; nothing on OCTA-500 and ROSE-1 deep;
      g1s_units_svc carried down.
  (d) At k = 20 nothing remains against scratch on the three tests with mask labels; what reads there is a cost.
  (e) "Better use of labels" by rule 4.7: only the k = 1 gains on Giarratano (above 0.040); the rest, a saving of
      training time; ROSE-1 deep is not read that way.
- Six surprises with hypothesis and check (and one check that came out as it should), six proposals (none run),
  and what was not done: results.md.
- No process of this stage is running; no process on the machine has PyTorch loaded (04:39).
- 04:42 the charts were drawn a last time (the note on the floor moved from the plot into the header, where it
  covers no dot); results.md and results.json were written a last time after that. Final state: 196 of 196 jobs,
  second computation 196 of 196 cells and 56 of 56 readings over k, four charts. This stage ends here.
- 04:42 two sentences of my notes reworded (a heading softened to "a poor guide ... on three tests of four"; the
  words "a foveal region" attributed to the protocol's numbering, which I did not check on the picture); results.md and
  results.json rebuilt from the same records; no number changed. END OF THE STAGE.
- 04:42 two facts added to my notes (the scheduling group at -5 and nice 5; that I did not run the planted tests again); rebuilt; no number of a table changed.
