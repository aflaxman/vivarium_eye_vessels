# Log of the independent check of the third few-label experiment (few_equal)

Kept by the checker. Every time written here was read from the clock (date -u) in the step that wrote it.
I did not build the experiment. I write only under few_equal/verify/.

## 2026-12-04 14:36:58 UTC: start

- Clock read: 2026-12-04 14:36:58 UTC. Machine: four processors, load 5.4; 14 GB of memory available.
- Notes from the coordinator found: few_equal/NOTE_FROM_THE_COORDINATOR_1122.md (one draw per start) and
  few_equal/NOTE_FROM_THE_COORDINATOR_1357.md (second builder); eval/NOTE_FROM_THE_COORDINATOR_2329.md (ROSE-1
  test sheet); eval/FOR_THE_FINAL_COMPARISON.md items 1 to 10 read.
- The build folder as found: addendum.md (file time 07:56), answer.md (14:31), log.md (14:34), results.md and
  results.json (14:26), check.json, second.json, runs/, code/, logs/, tests_out/.
- Plan: (0) read the two earlier experiments and their checks; (1) rules fixed first; (2) guards; (3) the copy of
  the code; (4) the numbers again by code of my own, five cells trained again; (5) try to break the reading.

## 14:37:45 UTC: read (the two earlier experiments, their checks, the third addendum, the builders' log)

- Read in full: few_dev/addendum.md (rules 1 to 12, plan block); few_dev/verify/few_verify.md; few_rate/build/addendum.md
  (sections 1 to 7); few_rate/verify/log.md, closing entry THE FINDINGS (F0 to F11); few_equal/build/addendum.md
  (sections 1 to 8, the plan block by code below); few_equal/build/log.md (both builders, 523 lines).
- The third addendum as found: SHA-256 0bbb0227df0e2b64f8dcc6e97d91eaeacb7d30609126f7e50f2cd8149d365c3d; modified,
  changed and created 07:56:09.90 to 07:56:09.91 UTC (one write).
- The machine now: another queue trains (eval/draws/build/code/dr_queue.py, pid 21131; its jobs are fd_run_one.py of its
  own folder). My trainings will take turns with it job by job. Other stages run builders at nice 15.

## 14:46:11 UTC: the checker's code so far; the guards against planted paths; the queue of cells to train again is started

- Byte copies of the colleague's modules in verify/code_theirs/ (fd_*.py, fe_*.py; cp -p). My own: code/v_common.py
  (splits, draw, the rule of a cell and the watch, typed again from the texts), code/v_retrain.py (a cell by my own
  training loop), code/v_their_cell.py (a cell through the colleague's function few_labels_equal() under my watch, in
  a root of mine: out/their_root/), code/v_queue.py (my queue), code/v_guard_test.py.
- My diff of the eight copied modules against BOTH earlier experiments: out/diffs/. fd_guards.py, fd_machine.py and
  fd_tables.py are the first test's files byte for byte (SHA-256 b35c036a..., 8d25f5f9..., 568f2df5...).
  fd_queue.py was last written 08:02:47, after the first training (07:58:30): it is not among the six files whose
  SHA-256 the records carry; what changed is looked at below.
- 14:45:41 to 14:45:43 code/v_guard_test.py (no PyTorch, nice 15): 11 of 11 checks hold (out/guard_test.json).
  284 planted paths of test parts and of sets outside the experiment refused by check_path, 34 paths of training
  and validation parts allowed, a symbolic link into each test part refused; 31 ways through the harness's doors
  after install() refused, none reached my audit hook; the control loaded the training and validation parts of the
  three tests: 677 opens of training files, 73 of validation files (450 distinct files), 0 test, 0 other, no folder
  listed; 15 planted cases of the images of a run each refused or allowed as it must be. The paths of test files
  were constructed as text; none was opened, no folder listed (realpath resolves a path: an lstat per component).
  One way I did NOT try: the harness's inner loader datasets._octa500(name, 'test') asks whether the test files
  exist (Path.exists) before it opens one; the guarded door datasets.load refuses before that loader is called.
- The machine: eval/draws/build/code/dr_queue.py (another stage; 165 jobs, about 122 done) trains back to back. By
  its own text it knows another queue by a script name that ends in queue.py and then waits up to 30 s after each
  of its jobs for a job of that queue. My queue (code/v_queue.py) starts a job only when no other process has
  PyTorch loaded, looks again 5 s and 10 s after a start, and after each job waits (at most 40 s) until another
  queue's job has started: one job of theirs, one of mine. It ends when its list is done.
- The list (queue_jobs.json), eight cells: OCTA-500 k = 1 draw 1, from scratch at 0.002 and at 0.0003 and from the
  SECOND training of g1lumen_units_inner at 0.002 and at 0.0003 (my loop; all four arms of one draw, so that the
  threshold can be looked at on the outputs themselves); OCTA-500 k = 20 draw 0 from the second training of the
  earlier simulator at 0.0003 (the colleague's function, my watch); Giarratano k = 5 draw 2 from g1_sprouts_svc at
  0.0003 (the colleague's function, my watch) and from scratch at 0.0003 (my loop); ROSE-1 superficial k = 1 draw 0
  from scratch at 0.0003 (the colleague's function, my watch).

## 14:49:09 UTC: task 1, the rules were fixed first (code/v_audit.py, out/audit.txt: 25 of 25 checks hold)

- The addendum: SHA-256 0bbb0227...5c3d now; modified = changed = created 07:56:09.90 (one write); that SHA-256 in
  260 of 260 records. The first record of the experiment started 07:58:30 (a planted cell), 140 s after the
  addendum; the planted tests with PyTorch ran 07:57:54 to 07:57:58 (4 s, no training fits into them). No file
  under build/ that could come from a training is older than the addendum (find by time: before 07:56:09 there
  are the copies of the code, the patches, the planted tests' sources, the diffs and the addendum's generator).
- The plan typed again from the addendum's section 3: 270 trainings, each cell once; the plan block holds exactly
  those; 243 have a record, no record is outside the plan, no cell has two. Every block is whole or empty; the
  empty ones are the last three of the order (d1s giarratano, d1p rose1_svc, d1p giarratano: 3 + 12 + 12).
- THE CUT WAS MADE BY THE RULE. Replayed from the queue's job list (logs/queue_jobs.jsonl: 243 trainings, 3 blocks
  of readings, 1 planted test with PyTorch; 10,814.3 s = 180.24 min; 0 failed, 0 gave way, 0 busy; beside none
  was another PyTorch process seen): every block that ran fitted when it began; 'd1s rose1_svc' began at 178.62
  min + 1.35 planned = 179.97 <= 180 (it fitted by about 2 s); 'd1s giarratano' would have begun at 180.24 + 1.35
  = 181.59 > 180 and was not run, nor any block after it. The trainings ran in the order of the plan block.
  The plan assumed 27 / 32 / 52 s a training (k = 1 / 5 / 20); they took 32.3 / 41.0 / 63.9 s in the mean
  (28 to 41, 34 to 52, 53 to 81): that, not a choice, is why 157.5 planned minutes did not fit into 180.
- The code that the records name: six files of the stage and six of the harness, ONE version among 260 records,
  equal to the files now; last written 07:46:02 to 07:47:58. The harness files are those the first test's records
  name. Reconstructed from the kept diffs of 07:55:38 (patch on the second experiment's files): fd_core.py,
  fd_paths.py, fd_plan.py and fd_run_one.py are today what they were at 07:55; fd_queue.py differs from its 07:55
  form in exactly two lines (the switch --no-turn-wait and its use; file time 08:02:47): the budget rule and the
  order of the queue were not touched after the first training.
- The colleague's list of what changed after a number was seen, against the files:
  - fe_tables.py: file time 11:28:14; against logs/fe_tables_before_1129.py ONE line differs (a mean of fewer than
    three draws is not listed), as said. That the table maker was written 07:58 to 08:00 'before any number of this
    experiment was read' cannot be shown from file times (the file was written again at 11:28); my own tables settle
    what it does by the outcome (task 4).
  - fe_check.py 08:04:26, fe_tests_tables.py 08:06:24, fe_turns.py 08:07:19: all before the first record that is no
    copy of a first-test cell (slow, scratch, k = 1, draw 0: written 08:07:51). Confirmed by file times.
  - fe_rows.py: the list says 'First builder, 08:59'; the file is of 12:52:26. What changed then cannot be seen
    (no earlier copy). It makes the rows of a summary, not a table. (C: an item of the list that the files do not
    bear as dated.)
  - fe_answer.py 14:31 with two kept earlier forms (11:26, 14:08); fe_second.py, fe_return.py 14:31; fe_fill_1.py
    12:43; fe_fill_2..5.py 14:28 to 14:31: as listed.
- The colleague's planted tests (tests_out/results.json): 148 checks in six sections, all hold, on the code whose
  SHA-256 the records carry and under this addendum; sections guards and plan ended 07:56:16, refusals and weights
  07:57:56 to 07:57:57, reproduce 08:01:46, tables 11:28:15 (run again after the one-line change). I did not run
  them again.
- A file under restricted/ newer than the addendum: _label_shares/real_label_shares_training_parts.json (14:31:13).
  Nothing under build/ names it (grep): another stage's. I did not open it.

## 14:53:13 UTC: task 4, first half: every table again from the records (code/v_tables.py; out/tables_mine.json, out/tables.txt, out/tables_compare.json)

- My own code, written from the addendum's sections 4.1 to 4.10 (nothing of fe_tables.py, fd_tables.py, fe_check.py
  or fe_second.py is imported; scores are means of the per-image rows): the arms; start minus scratch at each
  rate; the rule of a cell on both grids; the range without one validation image and the marks THIN and NEAR THE
  FLOOR; the reading of a set from its two trainings; the statement over both rates; the nine, six and six pairs
  of sets with all their pairings; carried over k (statements, and per rate); the column 'chosen on the k images';
  the rate effect of every arm; the two parts of the first test's unequal difference; the tables that set three
  experiments side by side on ROSE-1 superficial and Giarratano (group d, from the records of all three).
- The colleague's results.json walked leaf by leaf: 12,442 leaves held against mine (8,668 numbers, 980 ranges
  without one image, 1,083 counts, 518 readings of a cell and 518 marks, 171 readings and 171 mark lists of a set
  or pair at a rate, 72 statements, 102 'carried', 132 sources, 27 lists of trainings). ONE differs, and it is no
  reading: a count 'image-draws with the sign of the mean' (g1_units_inner_t2 minus kreitnerstroke, k = 20, 0.002:
  theirs 21 of 30, mine 20; one eye, 10443 in draw 1, has exactly the same Dice in both arms, and their count takes
  a tie for agreement). Not computed again by me: the words 'why', the floor, the flags 'dagger' and the like.
- So the table maker does what the addendum says, by the outcome: every reading of every cell, set, pair and 'over
  k' is the one the rule gives when I apply it myself.
- The checker's queue so far: three cells trained again by my own loop, each IDENTICAL to its record (OCTA-500
  k = 1 draw 1: scratch at 0.002, scratch at 0.0003, g1lumen_units_inner_t2 at 0.002); one job of the other queue
  between each two of mine; nobody gave way.

## 14:54:10 UTC: task 3, the copy of the code (my diffs: out/diffs/third_vs_first__*.txt and third_vs_second__*.txt; the harness's train.py read in full)

- fd_guards.py, fd_machine.py, fd_tables.py: the first test's files, byte for byte (SHA-256).
- fd_paths.py (+18 / -14 against the second experiment's copy; +27 / -14 against the first test's): the folder, the
  name of the environment switch, where the two earlier experiments lie (read only).
- fd_plan.py (+59 / -38; +87 / -36): the prefix of a record; the two variants; a start is a named saved network
  (tag, seed, which training, SHA-256, threshold); a block of readings is one job; the budget is a required key.
  numbers(plan, variant, k, start) returns the first test's steps for k (the factor must be 1) and the variant's
  rate for the kind of start; for both variants the two rates are the same number.
- fd_core.py (+112 / -49; +91 / -126). In the path of a training, against the first test's few_labels_dev():
  (1) the two numbers of the call come from numbers() where the first test took plan["steps"] and one of two
  rates; (2) the saved network is found by the start's own tag and seed and refused unless its SHA-256 is the
  plan's; (3) the loss function is wrapped for the time of the call (the wrapper returns the harness's own tensor
  and draws no random number) and the record keeps every step's loss; (4) record fields (stage, variant);
  (5) the cell must be a cell of the plan block, and in the real folder each variant must be (1, 0.002, 0.002) or
  (1, 0.0003, 0.0003) against the harness's constants. The call itself is not in the diff:
  train.run_and_score(name, info, net, chosen, chosen, scored, steps, lr, seed, extra, init_weights=...).
- fd_run_one.py (+19 / -9; +29 / -59), fd_queue.py (+136 / -35; +166 / -90): the kind 'zero', the planted jobs,
  turns, the budget rule; how a training is started is unchanged (one process, nice 5, one thread, the lock, the
  look at the machine).
- IS THE SAVED NETWORK THE ONLY THING THAT DIFFERS between a start and scratch at the same rate? In the code, yes:
  within a cell (test, k, draw, variant) the call gets the same window, network, k images, scored images, steps,
  rate and seed; only init_weights (and the record's name) differ. Inside the harness: set_seed(seed), the network
  is built (from scratch its weights are this draw of PyTorch's generator; a saved network overwrites them), then
  fit() seeds again and makes its own NumPy generator from the seed, so the windows and the augmentation are the
  same for every arm of a draw; the network has group normalisation and no dropout, so nothing else of the random
  state enters a step. One consequence to know: the from-scratch arm of a draw is ONE initialisation (seed
  100 + draw), the same at both rates and the same as in the first test.
- IS THE RATE THE ONLY THING THAT DIFFERS between the two rates of one arm? Yes: lr is the one argument that the
  variant changes; what follows from it inside the harness is the size of the decoupled weight decay (rate x
  1e-4 x weight) and the absolute schedule (5 % warm-up, cosine to 1 % of the peak): both 6.7 times smaller at
  0.0003, neither a setting of its own.
- SHOWN, not only read: my own loop (code/v_retrain.py), which is given the saved network, the steps and the rate
  and nothing else of a variant, has so far reproduced four records to the last digit (both rates, scratch and a
  second training); and 75 of 75 cells that the first test also holds are its records, field for field (audit).

## 14:54:45 UTC: four cells added to the queue's list (for the question of the threshold at k = 20)

- queue_jobs.json now has 12 cells. Added: OCTA-500 k = 20 draw 0, from scratch and from g1lumen_units_inner (first
  training), each at 0.0003 and at 0.002, by my own loop: the cells behind 'it depends on the rate' at twenty
  labels (nothing at 0.002, up at 0.0003), so that the outputs can be compared at every threshold and without one.
  They are checks of records (each must be its record again), not new cells: all four have a record of the
  colleague's.

## 14:57:46 UTC: a first look at the outputs themselves (k = 1, draw 1), and nine more cells for the question of the threshold

- Six cells are trained again so far, each IDENTICAL to its record: four by my loop (OCTA-500 k = 1 draw 1: scratch
  and the second training of g1lumen_units_inner, each at 0.002 and at 0.0003: 500 of 500 step losses, both
  thresholds, the score on the k image and the Dice of every validation image on both grids), two through the
  colleague's function under my watch (OCTA-500 k = 20 draw 0 kreitner_t2 at 0.0003; Giarratano k = 5 draw 2
  g1_sprouts_svc at 0.0003: 0 fields differ). Every job opened, below the real sets, training and validation files
  only (OCTA-500: 560 opens of training files, 40 of validation files, 300 distinct: the whole training part and
  the whole validation part, pictures and labels), 0 test, 0 other; no folder listed; my watch refused nothing.
- What the four outputs of k = 1, draw 1 say (my loop keeps the validation Dice at every threshold; the best
  threshold uses validation labels and is a diagnostic only):
  from scratch at 0.002: 0.8606 at its threshold (0.5), 0.8628 at its best (0.7); soft Dice 0.824;
  from scratch at 0.0003: 0.8412 at its threshold (0.5), 0.8584 at its best (0.65); soft Dice 0.471; it marks
  0.0757 of a picture where 0.0623 is labelled;
  g1lumen_units_inner_t2 at 0.002: 0.8947 (0.45) / 0.8959 (0.6); at 0.0003: 0.8918 (0.5) / 0.8918 (0.5).
  So in this draw: start minus scratch at 0.002 is +3.41 points at the chosen thresholds and +3.31 at each arm's
  best threshold: NOT the threshold. At 0.0003 it is +5.06 at the chosen thresholds and +3.34 at each arm's best:
  a third of the slow-rate gain is the from-scratch arm's threshold (an unfinished network whose threshold, taken
  from its one training image, does not carry over). And 'the rate by itself' for scratch, +1.94 in this draw, is
  +0.44 at each run's best threshold. One draw; to see whether it holds in the others, and at twenty labels where
  the answer reads 'it depends on the rate', I add cells to the list.
- queue_jobs.json now has 21 cells (6 done): after the two that were next, OCTA-500 k = 20 from scratch and from
  g1lumen_units_inner at 0.0003 for ALL THREE draws, the same pair at 0.002 for draw 0, Giarratano k = 5 draw 2
  g1_sprouts_svc at 0.0003 by my loop (the cell that the colleague's function gave already: now with the outputs at
  every threshold), and OCTA-500 k = 1 from scratch at both rates for draws 0 and 2. Each has a record of the
  colleague's and must be that record again. If the clock presses I stop the queue with the file STOP.

## 15:03:04 UTC: task 2 (guards, what was kept, the second trainings), the builder's slip weighed, the rows handed on

- Notes from the coordinator, looked for at 15:00: none newer than 13:57 in few_equal/. eval/FOR_THE_FINAL_COMPARISON.md
  has a new item 11 (14:38): the second builder's slip of 14:07 (three records of the harness's earlier runs in
  eval/runs, which hold test-part scores, opened by a script that printed steps, rate, training time, seed and
  date), 'the independent check of the experiment weighs it'.
- THE SLIP, weighed. (1) The script is not kept (nothing under build/code or build/logs opens eval/runs; grep), so
  what it printed rests on the builder's account alone. (2) Access times decide nothing: the file system is mounted
  relatime, and the three files show 4 Dec 04:53, 3 Dec 22:35 and 4 Dec 03:45, each within a day before 14:07, so a
  read at 14:07 left no trace; no file of eval/runs has an access time after the addendum (stat by name; I opened
  none of them). (3) The three records are the harness's own baselines (random curves, the earlier simulator, its
  stroke-label form: no set of the project), whose test-part scores the protocol's own tables hold; the first
  addendum quotes one of them. (4) Nothing of the experiment could have used a score: rules fixed 07:56, the
  queue ended by its own rule at 14:25, and every number of the answer's tables and of its prose that I held
  against my own computation from the validation records agrees. What a score seen at 14:07 could have touched is
  wording written after it; I found no sentence that names a test-part number. So: a breach of 'not read' in the
  letter for three baseline records, disclosed by the builder, without a trace in any number. It belongs beside
  the final comparison as item 11 has it; it cannot be confirmed beyond the builder's word that no score was read.
- NO TEST PART, three ways. (a) By reading: a job (fd_run_one.py -> fd_core.few_labels_equal / zero_shot) loads
  the training and the validation part of its test through the guarded loader and nothing else; the table maker,
  fe_check.py, fe_second.py, fe_answer.py, fe_rows.py and fe_return.py read records only; the planted tests name
  test paths only to have them refused (grep of every loader, listing and real folder in build/code). The one
  touch of a test folder is the harness's own Path.exists() for a training or validation number under
  OCTA500_3M/test/image/ (a file that is not there). (b) By planted paths: 11 of 11 checks (entry of 14:46).
  (c) By watching: eight cells so far through my queue, five by my loop behind the first test's guards and three
  through the colleague's function, each under my audit hook: OCTA-500 560 opens of training files and 40 of
  validation files (300 distinct), Giarratano 42 + 18, ROSE-1 superficial 75 + 15; 0 test, 0 other, no folder
  listed, nothing for the watch to refuse.
- THE SCORED IMAGES are exactly the validation part, in its order, in 260 of 260 records (rows of both grids and
  of the output check; audit). The trained images are my own draw and of the training part in 243 of 243.
- NOTHING KEPT. 582 files under build/: json, jsonl, lock, log, md, out, py, txt; none of a type that holds a
  network, an array or a picture. Under eval/ and restricted/ no such file is newer than the addendum (folders
  named test and _test_part_do_not_open pruned, not entered); eval/weights: 125 files, the newest of 01:19. The
  call that trains gets no path to save to (run_and_score(..., save_weights=None); no torch.save in build/code).
  Elsewhere under octa/ other stages wrote networks and arrays today (macula/transfer_by_trees, round3): not this
  experiment's.
- THE SECOND TRAININGS were not made here. By their development records (eval/runs_dev; I did not read eval/runs):
  each of the four is a run of the harness's own simulated() on a simulated set alone ('no real label'), 2,000
  steps at 0.002, threshold on simulated validation pictures, seed 1, made in the process that wrote the weights
  (weights_from_run empty; record and weights file written in the same second: 3 Dec 04:42 and 04:46 for the earlier
  simulator and random curves, 4 Dec 00:09 and 00:18 for the project's two sets). Same folder and number of pictures
  as the first training of the set; same fingerprint of the set for the project's two (the two older sets' records
  carry no fingerprint). The file is the addendum's by SHA-256, now and in every record that started from it.
- The 23 rows of the summary that was handed on (build/return_rows.json), by code/v_rows.py: 678 numbers and 145
  readings, marks and statements held against my tables; 0 differ.

## 15:07:11 UTC: my queue ended itself on a result 'not identical'; looked; it is the last digit of my own mean; the queue is started again

- 15:04:44: the eleventh cell (OCTA-500 k = 20 draw 1, from scratch at 0.0003, my loop) came back 'not identical' and
  the queue ended, as it is written to. What differs: the score on the 20 training images, by 2.2e-16 (0.8867478639163137
  mine, 0.8867478639163139 in the record). It is my own mean of 20 Dice values, summed in order; the harness takes
  numpy's mean. Everything else is exactly the record's: both thresholds (0.5 / 0.5), the Dice of every one of the ten
  validation images on both grids, the first and the last loss, and 1,000 of 1,000 step losses. With k = 1 and 5 the
  two means had agreed to the last digit, so my comparison had asked for exact equality.
- What I changed (code/v_retrain.py, three lines of comment and two of code, at the place where the record is held
  against the result): that one mean is compared to 1e-12; a flag says whether it agrees in the last digit too.
  Every other comparison stays exact. The result file of the eleventh cell is annotated by hand with the same
  criterion and a note (out/retrain__own__slow__octa500_3m__k20__d1__scratch.json); the cell is NOT trained again.
- No turn was taken from the other queue between 15:04:44 and the restart. The queue is started again with the ten
  cells that are left; code/v_queue.py has from now on a third kind of job ('zero': code/v_zero.py, the 17 saved
  networks read by me on the validation parts, and planted refusals through the colleague's function; no
  training), which is put at the end of the list.

## 15:15:07 UTC: task 5 so far: the threshold at twenty labels, the marked share on Giarratano, one image, one draw, two trainings

- The queue: 15 cells trained again, each its record again (the eleventh with the note above); one job of the other
  queue between each two of mine; nobody gave way. Seven are left.
- A slip of mine at 15:07: a shell command that slept 150 s ran over the tool's limit of 120 s and went on in the
  background for half a minute; it only slept and read my own queue's log.
- THE THRESHOLD, from the records (code/v_break.py, out/break.txt): in 243 of 243 records the two grids choose the
  same threshold; none sits at an end of a grid; of the 393 paired differences of my tables none reads differently
  on the two grids. From scratch, random curves and the earlier simulator take 0.5 nearly always; the project's
  two sets take 0.15 to 0.5 (their outputs are calibrated lower). Marked shares on OCTA-500 are level: 0.058 to
  0.069 where 0.062 is labelled.
- THE THRESHOLD, from the outputs themselves (my loop keeps the validation Dice at every threshold of the wider grid;
  'best' uses validation labels: a diagnostic, never a reading). OCTA-500, k = 20, both arms at 0.0003, ALL THREE
  DRAWS, g1lumen_units_inner (first training) minus scratch: +1.16 points at the thresholds the k images chose
  (+1.41 / +1.06 / +0.99: the record's +0.0116) and +1.48 at each arm's best threshold (+1.64 / +1.44 / +1.35). The
  from-scratch arm loses 0.00 / 0.06 / 0.05 to its threshold, the start 0.23 / 0.43 / 0.41 (it took 0.35 where 0.15
  to 0.2 would have scored best). So the 'up at 0.0003' at twenty labels is NOT a gain of the threshold; with
  thresholds taken out it would be larger. At k = 1 (draw 1) it was the other way for the slow from-scratch arm
  (entry of 14:57); draws 0 and 2 of that arm are in the queue.
- GIARRATANO, k = 5 (code/v_marked.py, out/marked.json; numbers only). The labelled share of a region is 0.434 in the
  mean of the 21 training regions and 0.371 in the 9 validation regions. The five training regions of draws 0, 1,
  2 hold 0.475, 0.407 and 0.455. Every arm marks more of a validation region than is labelled (0.38 to 0.49), and
  within a draw the validation Dice of the ten arms follows their marked share: correlation -0.98, -0.79, -0.95.
  The two draws in which the starts at 0.0003 stand 1.4 to 6.1 points above scratch are the two whose training
  regions are denser than the validation part; there the starts at the slow rate mark least (g1_sprouts_svc 0.437
  and 0.392, scratch 0.487 and 0.455). So what reads on Giarratano at 0.0003 goes with marking less than five dense
  regions teach. Whether it is more than that waits for the outputs of g1_sprouts_svc (in the queue).
- ONE IMAGE, ONE DRAW: of the 70 cells 'a start minus scratch at the same rate', 41 read up (none down). One is
  THIN (Giarratano, random curves at 0.0003), seven have one draw under the floor, and one falls under the floor
  without one draw (the same Giarratano cell: +0.0099). On OCTA-500 at k = 1 both sets of the project are ahead of
  scratch on 30 of 30 image-draws in all eight cells; at k = 5 the lumen-label set on 30 of 30 (four cells), the
  picture-label set on 27 to 29.
- TWO TRAININGS: after the labels the two trainings of a set lie 0.00 to 0.58 points apart (random curves 0.24 to
  0.58; the three simulators 0.00 to 0.28); in 14 of the 24 cells training 2 is ahead in every draw (training 1 in
  one). Every gain that is read against scratch is several times what the two trainings of its set lie
  apart (the smallest ratios are computed in the next entry). Of the pair readings, two are 'up' in all four
  pairings (lumen-label set over random curves at 0.0003, k = 1 and 5: +1.8 to +2.4 and +1.4 to +1.9, where the
  trainings of random curves lie 0.40 and 0.51 apart): no difference between two sets is read where the trainings
  of one of them lie farther apart.

## 15:28:55 UTC: my queue has ended: 21 cells trained again, the 17 saved networks read, 18 refusals planted; task 5 finished

- Notes from the coordinator, looked for at 15:28:55 UTC: none newer than 13:57 in few_equal/; eval/FOR_THE_FINAL_COMPARISON.md
  unchanged since 14:38.
- The queue (logs/queue.log, logs/queue_jobs.jsonl): 22 jobs between 14:46:53 and 15:24:09, 1,090 s = 18.2 minutes of
  jobs; one job of the other queue (eval/draws/build) between each two of mine, by both logs (its log has 25 jobs
  of its own in that time, none gave way, no other PyTorch process seen beside one); mine gave way to nobody and
  saw nobody beside a job. No process of mine is left.
- 21 of 21 cells are their records again (code/v_close_tables.py, out/closing_tables.md): 18 by my loop, 3 through
  the colleague's function. In two cells of k = 20 the mean on the 20 training images differs in its last digit
  (2.2e-16; entry of 15:07); everything else to the digits written.
- The job of readings and refusals (code/v_zero.py; 17 s, no training): 17 of 17 saved networks give the validation
  rows of their development records again by my own Dice (largest difference 0) and are the addendum's files; the
  two trainings of each of the four OCTA-500 sets differ in 32 of 32 tensors; 18 of 18 planted refusals through the
  colleague's function were refused by a guard before any training, no record written. Watch: 560 + 113 opens of
  training and validation files, 0 test, 0 other, no folder listed. The two roots that it planted are removed.
- THE THRESHOLD, the rest (out/break.txt, part G). OCTA-500, one label, from scratch, all three draws: at 0.0003 the
  run loses 0.01 / 1.72 / 0.15 points to its threshold, at 0.002 0.01 / 0.21 / 0.07. So 'the rate by itself' with one
  label, +1.66 at the chosen thresholds (+2.52 / +1.94 / +0.53), is +1.14 at each run's best threshold (+2.52 / +0.44
  / +0.45): the threshold of the slow from-scratch arm is a matter of draw 1, half a point in the mean, and changes
  no reading. Twenty labels, both at 0.002, draw 0: lumen-label start minus scratch +0.59 at the chosen thresholds,
  +0.65 at the best; soft Dice level (0.880 against 0.882). Giarratano, five labels, draw 2, both at 0.0003:
  g1_sprouts_svc minus scratch +6.15 at the chosen thresholds, +5.00 at each arm's best: not the threshold alone.
- The from-scratch run of draw 0 at 0.0003 has its highest output at 0.5425, 0.5392, 0.5379 for k = 1, 5, 20: the
  'one run of three with a ceiling at every k' is one initialisation (seed 100) met three times.
- Every saved network is above the from-scratch run of its draw in every draw at k = 1 and 5, at both rates
  (smallest per-draw difference +0.0064).

## 15:29 UTC: THE FINDINGS (closing entry; the harness takes no separate report file, so they stand here in full)

Checked by a checker who built nothing of the experiment and ran none of its trainings: `eval/few_equal/build/` (`addendum.md`, `answer.md`, `log.md`, `code/`, the 260 records in `runs/`, `results.md`, `results.json`, `return_rows.json`, `logs/`, `tests_out/`) and the summary that the second builder handed on. Everything was computed by code of my own (`verify/code/`, outputs in `verify/out/`); the colleague's table maker, second computations and answer generator were not imported. A point is 0.01 of Dice.

Four things stand beside every number. (1) **Validation parts only**: nothing was confirmed on a test part, and no test part was opened, read, listed or scored, by the experiment or by me. (2) **OCTA-500's validation part is clean for the project's pictures; those of ROSE-1 and Giarratano are not** (the renderer behind every set of the project was fitted on picture statistics of all 30 scans of the ROSE-1 training folder and on Giarratano's regions 1 to 30; read at its source by the first test's verifier, not checked by me). (3) **This experiment was designed after the numbers of two experiments were seen**, and is scored on the same validation images, draws and starts: a third look with the arms completed, not a replication. (4) **Every simulated set is one draw** (coordinator's note of 11:22; found by the check of another experiment, passed on, not verified by me): nothing here ranks two simulated sets.

### V0. The verdict in brief

**The reading stands with limits.**

1. **The rules were fixed first, and the cut was made by the rule.** `addendum.md` was written once, at 07:56:09 UTC; its SHA-256 is in 260 of 260 records; the first training started 140 s later. The 27 trainings that are missing are the last three blocks of the order, left out by the budget rule that the addendum states, which I replayed from the queue's job list (V1).
2. **No leak found**, by methods that would each have found one: the guards are the first test's file, byte for byte; 11 checks with 284 planted paths and 18 planted refusals through the colleague's own function hold; 21 cells that I trained again opened training and validation files only under my watch; the scored images are exactly the validation parts in 260 of 260 records; no network, array or picture was written; the second trainings are runs on simulated pictures alone with the harness's constants and another seed, made before this experiment (V2).
3. **The copy of the code changes one thing between a start and scratch (the saved network) and one between the two rates of an arm (the rate).** My own training loop, given nothing but the saved network, the steps and the rate, gives the records again (V3, V4).
4. **Every number comes out again**: 12,441 of 12,442 leaves of `results.json` (the one is a count in which a tie is taken for agreement), every reading of every cell, set and pair by the rule, the 23 rows that were handed on, the numbers of the prose. 21 cells were trained again, one at a time on the machine and in turns with the other queue; each is its record again (V4).
5. **The reading is the rule's, and I could not break it where it says "helps"**: on OCTA-500 with one and with five labels both sets of the project are above training from scratch at the same rate, at both rates and for both pre-trainings; it is not the threshold, not one validation image, not one draw, and at least 3.5 times what two trainings of a set lie apart. With twenty labels "it depends on the rate" is right and thin (V5).
6. **The limits** (V5, V7): the from-scratch arm is three trainings for every nine comparisons, one initialisation per draw at every k and at both rates, so the agreeing counts are not independent and at twenty labels everything hangs on those three runs; "up at 0.0003" is held against a from-scratch arm that is not trained out (the answer says it), whose threshold with one label is part of the size of the gap in one draw; on Giarratano the gain at 0.0003 sits in the two draws whose training regions hold more vessel than the validation regions; two sentences of the summary that was handed on say more than the rule; three items of the list of changes are not borne by the files as dated; the builder's slip with three baseline records cannot be confirmed beyond its own account.
7. **What it comes to** (V8): the few-label gains of the first test on OCTA-500 were not made by its two rates. They are gains of pre-training on pictures of bright curves at equal steps: random curves give most of them at 0.002, the earlier simulator gives as much as the project's eyes, and by the rule that was fixed before the first test none of it speaks for more than a saving of training time.

### V1. Were the rules fixed first?

| what | finding |
|---|---|
| The addendum | SHA-256 `0bbb0227df0e2b64f8dcc6e97d91eaeacb7d30609126f7e50f2cd8149d365c3d` now; modified, changed and created 07:56:09.90 UTC (one write, never touched since). |
| In the records | that SHA-256 in 260 of 260 (243 trainings, 17 readings before any label). |
| First training of the experiment | started 07:58:30, 140 s after the addendum (a planted cell with the first test's constants); the planted tests with PyTorch ran 07:57:54 to 07:57:58 (4 s: no training fits into them). No two records overlap in time. |
| Trainings before the addendum | none that left a trace: no file under `build/` that a training would leave is older than 07:56:09 (before it lie the copies of the code, the two patch scripts, the sources of the planted tests, the kept diffs and the addendum's generator), and the queue that trained back to back on the machine from 07:32 to 07:57:54 (`macula/transfer_by_trees`) logs no other process with PyTorch beside any of its jobs. |
| The code of the records | six files of the stage and six of the harness, ONE version among the 260 records, equal to the files now; last written 07:46:02 to 07:47:58. The harness files are those the first test's records name. Rebuilt from the kept diffs of 07:55:38: `fd_core.py`, `fd_paths.py`, `fd_plan.py`, `fd_run_one.py` are today what they were at 07:55; `fd_queue.py` (not a file the records name) differs from its 07:55 form in two lines, the switch `--no-turn-wait` and its use (08:02:47): the budget rule and the order of the queue were not touched after the first training. |
| The plan | typed again by me from the addendum's section 3: 270 trainings, each cell once; the plan block holds exactly those. 243 have a record; no record is outside the plan, no cell has two; the trainings ran in the order of the plan block. |
| THE CUT | made by the rule that the addendum states. Replayed from the queue's job list (10,814.3 s = 180.24 min of jobs; 0 failed, 0 gave way): every block that ran fitted when it began; `d1s rose1_svc` began at 178.62 min + 1.35 planned = 179.97 <= 180 (by about 2 s) and ran; `d1s giarratano` would have begun at 180.24 + 1.35 > 180: not run, nor a block after it. Every block is whole or empty; the empty ones are the last three of the order (3 + 12 + 12 trainings). The plan assumed 27 / 32 / 52 s a training; they took 32.3 / 41.0 / 63.9 s in the mean on a busier machine: that is why 157.5 planned minutes did not fit. |
| The planted tests | `tests_out/results.json`: 148 checks in six sections, all hold, on the code whose SHA-256 the records carry and under this addendum (guards and plan 07:56:16; refusals and weights 07:57:56 to 07:57:57; the three planted cells against the first test 08:01:46; the table maker 11:28:15). Not run again by me; I planted checks of my own (V2). |

The colleague's list of what changed after a number was seen, against the log and the file times:

| item of the list | finding |
|---|---|
| addendum, the six files of the stage and six of the harness, plan, order of the queue: unchanged since before the first training | confirmed (SHA-256 in the records; file times; the 07:55 forms rebuilt from the kept diffs). |
| the table maker's rule unchanged; `fe_tables.py` written 07:58 to 08:00 "before any number of this experiment was read"; one display line changed 11:28 | the one-line change of 11:28 is confirmed (against the kept `logs/fe_tables_before_1129.py` exactly one line differs). That the file was written before any number was read cannot be shown from file times (it was written again at 11:28:14). It is settled by the outcome: every one of its readings is the one my own code gives (V4). |
| `fe_turns.py` and `--no-turn-wait` (08:02 to 08:07), "before any number of a variant was read" | confirmed by file times: 08:02:47 and 08:07:19; the first record that is no copy of a first-test cell was written 08:07:51. `fe_check.py` 08:04:26 and the planted test of the table maker 08:06:24 likewise. |
| `fe_rows.py` "08:59" | the file is of 12:52:26; what changed then cannot be seen (no earlier copy). It makes rows of a summary, no table. NOT AS DATED. |
| `fe_tables.py` "one line changed 08:07", `fe_answer.py` "one function changed 08:27" (section 8 of the answer) | stand in the first builder's draft of the answer, not in its log, which was to hold each change with its time. Cannot be confirmed. |
| `fe_answer.py`: the words "(one draw of each set)" at 11:26; the second builder's changes of 14:09 to 14:30 | the two kept earlier forms are there (11:26, 14:08). The second builder's diff is +109 / -10 lines; the ten lines that went are loops, a guard and one heading: no fixed form of words for an outcome of the rule was changed, four were added, as said. |
| "the last item of the addendum's section 5 held against k = 5" (second builder) | an added form that carries a criterion of its own: "a start is read as protected by the low rate only where its rate effect reads down". The addendum names the question and no criterion; this one was written after the numbers were seen (it is listed), it is the cautious one, and nothing reads by it. |
| no cell added, repeated or left out; what was cut was cut by the budget rule | confirmed (plan against records; the queue's job list: each of the 243 trainings run once, in the plan's order). |

### V2. The guards, the scored images, what was kept, the second trainings, the slip

- **The guards are the first test's file**: `fd_guards.py` has the same SHA-256 (`b35c036a...`) in `eval/few_dev/code`, in `eval/few_rate/build/code`, in the colleague's folder and in every one of the 260 records.
- **Planted paths and samples** (`code/v_guard_test.py`, `out/guard_test.json`; no PyTorch): 11 of 11 checks hold. 284 paths of test parts and of sets outside the experiment refused by `check_path`, 34 paths of training and validation parts allowed; a symbolic link into each test part refused; 31 ways through the harness's doors after `install()` each refused by their guard with nothing opened and nothing listed at my own audit hook; 15 planted cases of the images of a run each refused or allowed as it must be; the control loaded the training and validation parts of the three tests (450 distinct files, 0 test, 0 other, no folder listed). The paths of test files were constructed as text; none was opened, no folder was listed (resolving a path asks the file system for each of its parts by name, no more).
- **Planted refusals through the colleague's own function** (`code/v_zero.py`, a byte copy of their modules in a root of mine, the training function replaced by one that raises): see V4 for the count.
- **Watched**: every cell that I trained again ran under my audit hook on every open and every listing below the folders of the real sets (V4): training and validation files only, 0 test, 0 other, no folder listed, nothing for the watch to refuse.
- **By reading**: a job loads the training and the validation part of its test through the guarded loader and nothing else; the table maker, both second computations, the answer generator and the two row scripts read records only. The one touch of a test folder is the harness's own `Path.exists()` for a training or validation number under `OCTA500_3M/test/image/` (a file that is not there; nothing is opened or listed).
- **Scored images**: in 260 of 260 records the scored identifiers and the per-image rows of both threshold grids and of the output check are exactly the validation part in its order (OCTA-500 10441 to 10450, ROSE-1 `train_26` to `train_30`, Giarratano 22 to 30). The trained images are, in 243 of 243, my own draw (written again from the protocol's sentence) and of the training part.
- **Thresholds**: every threshold is of its grid; widening the grid never loses more than the tie on the k images; in 243 of 243 records the two grids choose the SAME threshold, none sits at an end of a grid, and no reading of any of the 393 paired differences of my tables differs between the grids.
- **Nothing kept**: 582 files under `build/` (json, jsonl, lock, log, md, out, py, txt): none of a type that holds a network, an array or a picture. Under `eval/` and `restricted/` no such file is newer than the addendum (the folders named `test` and `_test_part_do_not_open` were pruned, not entered); `eval/weights` holds 125 files, the newest of 01:19. The call that trains is given no path to save to. (Other stages wrote networks and arrays elsewhere under `octa/` today; not this experiment.)
- **The second trainings** were not made here, and nothing was pre-trained by this experiment. By their development records (`eval/runs_dev`: scored on real training and validation parts; I did not read `eval/runs`) each of the four is a run of the harness's own `simulated()` on a simulated set alone ("no real label"): 2,000 steps at 0.002, threshold from simulated validation pictures, seed 1 where the first training has seed 0, made in the process that wrote the weights (record and weights file written in the same second: 3 December 04:42 and 04:46 for the earlier simulator and random curves, 4 December 00:09 and 00:18 for the project's two sets). Same folder and number of pictures as the first training of the set; the same fingerprint of the set for the project's two (the records of the two older sets carry none). Each file is the addendum's by SHA-256, now and in every record that started from it.
- **The slip of the second builder** (14:07; item 11 of `eval/FOR_THE_FINAL_COMPARISON.md` asks this check to weigh it). The script is not kept, so what it printed rests on the builder's account. Access times decide nothing (the file system is mounted `relatime`; the three files show 4 December 04:53, 3 December 22:35 and 4 December 03:45, each within a day before 14:07; no file of `eval/runs` has an access time after the addendum; I opened none of them). The three records are the harness's own baselines (random curves, the earlier simulator, its stroke-label form; no set of the project), whose test-part scores the protocol's own tables hold. Nothing of the experiment could have used a score: the rules were fixed at 07:56, the queue ended by its own rule, and every number of the answer that I held against my own computation from the validation records agrees; I found no sentence that names a test-part number. So: three baseline records with test-part scores were opened against the rule, by the builder's own disclosure; that no score was read cannot be confirmed beyond the builder's word; no number and no reading of the experiment bears a trace of it.
- **What cannot be told**: access times, as above. Where the renderer's reference was fitted (the reason for ‡) is passed on from the first test's verifier, not checked by me.

### V3. The copy of the code

My own `diff` of every copied module against BOTH earlier experiments (`out/diffs/`), and the harness's `train.py`, `experiments.py` and `datasets.py` read in full.

| file | against the second experiment's copy / the first test's file | what changed |
|---|---|---|
| `fd_guards.py`, `fd_machine.py`, `fd_tables.py` | identical (SHA-256) | nothing. The rule of a cell is the first test's own function. |
| `fd_paths.py` | +18 / -14; +27 / -14 | the folder, the name of the environment switch, where the two earlier experiments lie (read only). |
| `fd_plan.py` | +59 / -38; +87 / -36 | the two variants are the two rates; a start is a named saved network (tag, seed, which training, SHA-256, threshold); a block of readings; the budget. `numbers()` returns the first test's steps for k and the variant's rate, the same number for scratch and for a saved network. |
| `fd_core.py` | +112 / -49; +91 / -126 | (1) steps and rate of the call come from `numbers()`; (2) the saved network is found by the start's tag and seed and refused unless its SHA-256 is the plan's; (3) the loss function is wrapped for the time of the call (the wrapper returns the harness's own tensor and draws no random number); (4) the first test's reading before any label is back; (5) a cell must be a cell of the plan block, and in the real folder each variant must be (1, 0.002, 0.002) or (1, 0.0003, 0.0003) against the harness's constants. The call that trains is not in the diff. |
| `fd_run_one.py`, `fd_queue.py` | +19 / -9, +136 / -35; +29 / -59, +166 / -90 | the kind `zero`; the planted jobs, the turns, the budget rule. How a training is started is unchanged. |

**Within a cell, is the saved network the only thing that differs between a start and scratch at the same rate?** In the code, yes: the call gets the same window, network, k images, scored images, steps, rate and seed; only `init_weights` (and the record's name) differ. Inside the harness the network is built after the seed is set (from scratch its weights are that draw of PyTorch's generator; a saved network overwrites them), then `fit()` sets the seed again and makes its own NumPy generator from it: the same windows and the same augmentation for every arm of a draw. The network has group normalisation and no dropout: nothing else of the random state enters a step.

**Is the rate the only thing that differs between the two rates of one arm?** Yes: `lr` is the one argument that the variant changes. What follows from it inside the harness is the size of the decoupled weight decay (rate x 1e-4 x weight) and the absolute schedule (5 % warm-up, cosine to 1 % of the peak; in my loop the summed rate of a run is 0.506 to 0.507 x peak x steps at either rate): neither is a setting of its own.

**Shown, not only read**: 75 of 75 cells that the first test also holds are its records again, field for field (35 fields compared by me); and my own training loop, which is given the saved network, the steps and the rate and nothing else of a variant, gives the records of V4 again.

One consequence that the answer does not spell out: **the from-scratch arm is three initialisations in all**. Its seed is 100 + draw, so draw 0 starts from the same weights at k = 1, 5 and 20 and at both rates (and in the first test), and every one of the nine "start minus scratch" comparisons of a k and a rate is held against the same three from-scratch trainings (V5.5).

### V4. The numbers

**From the records** (`code/v_audit.py`, `code/v_tables.py`, `code/v_rows.py`; `out/audit.txt`, `out/tables_mine.json`, `out/tables.txt`, `out/tables_compare.json`, `out/rows_compare.json`). My code is written from the addendum's sections 4.1 to 4.10; nothing of the colleague's table maker, of the first test's rule functions or of the two second computations is imported; a score is the mean of the per-image rows of a record.

| what | theirs | mine | agree |
|---|---|---|---|
| records, each a cell of the plan with the plan's images, steps, rate by the variant, seed 100 + draw, one thread, window 64, batch 4, the saved network by file and SHA-256, the validation part scored and nothing kept | 260 | 260 | 25 of 25 checks of my audit hold |
| cells that the first test also holds, as its records again | 75 of 75 | 75 of 75 (35 fields) | yes |
| leaves of `results.json` (8,668 numbers, 980 ranges without one image, 1,083 counts, 518 readings of a cell and 518 marks, 171 readings and 171 mark lists of a set or pair at a rate, 72 statements, 102 "carried", 132 sources, 27 lists) | 12,442 | 12,442 | 12,441; one count differs (image-draws with the sign of the mean, `g1_units_inner_t2` minus `kreitnerstroke`, k = 20, 0.002: 21 against my 20; one eye has exactly the same Dice in both arms and their count takes a tie for agreement). No reading hangs on it. |
| the reading of every cell by the rule (one sign; mean above spread; not under 0.010; the same on the wider grid), of every set from its two trainings, of every pair from all its pairings, the statement over both rates, carried over k, rule 7 | | written out again by me | every one the same |
| the tables that set three experiments side by side on ROSE-1 superficial and Giarratano (from the records of all three) | | | the same, with their sources |
| the 23 rows of the summary that was handed on (`return_rows.json`) | 23 | 23 | 678 numbers and 145 readings, marks and statements; 0 differ |
| the numbers of the prose (answer, sections 0, 6 and 9; `out/break.txt`, part F) | | | every one that I held against mine agrees: 89 of 90; 27 of 27; 24 of 24 pairings and 72 of 72 draws; 0.15 to 1.2; 2.3 of 2.9 and 2.0 of 2.2; within 1.1 and 2.4 points; seven eighths; 8 of 12; 0.812 / 0.872 / 0.822; the parts of the first test's differences |

**Trained again** (`code/v_queue.py`, in the manner of the colleague's queue: one process a job, nice 5, one thread, started only when no other process on the machine has PyTorch loaded, a second look 5 s and 10 s after the start, and after each job a wait until the other queue's job has started; `logs/queue.log`). "My loop" (`code/v_retrain.py`): the harness's network, windows, loss and forward pass behind the first test's guards; my own draw, my own training loop (AdamW, weight decay 1e-4, 5 % warm-up, cosine to 1 %; it gets the saved network, the steps and the rate and nothing else of a variant), my own choice of the threshold and my own Dice. "The colleague's function" (`code/v_their_cell.py`): `few_labels_equal()` from a byte copy of their modules, in a root of mine, under my watch.

| # | cell | by | steps at rate | Dice in the record | Dice now | the record again | files opened below the real sets: training / validation / test / other |
|---|---|---|---|---|---|---|---|
| 1 | OCTA-500, k = 1, draw 1, `scratch` | my loop | 500 at 0.002 | 0.8606225260503854 | 0.8606225260503854 | IDENTICAL | 560 / 40 / 0 / 0 |
| 2 | OCTA-500, k = 1, draw 1, `scratch` | my loop | 500 at 0.0003 | 0.8412482775907602 | 0.8412482775907602 | IDENTICAL | 560 / 40 / 0 / 0 |
| 3 | OCTA-500, k = 1, draw 1, `g1lumen_units_inner_t2` | my loop | 500 at 0.002 | 0.8947089535339877 | 0.8947089535339877 | IDENTICAL | 560 / 40 / 0 / 0 |
| 4 | OCTA-500, k = 1, draw 1, `g1lumen_units_inner_t2` | my loop | 500 at 0.0003 | 0.8918041338316233 | 0.8918041338316233 | IDENTICAL | 560 / 40 / 0 / 0 |
| 5 | OCTA-500, k = 20, draw 0, `kreitner_t2` | the colleague's function, my watch | 1000 at 0.0003 | 0.897071939960389 | 0.897071939960389 | IDENTICAL (0 fields differ) | 560 / 40 / 0 / 0 |
| 6 | Giarratano, k = 5, draw 2, `g1_sprouts_svc` | the colleague's function, my watch | 600 at 0.0003 | 0.8741873812215748 | 0.8741873812215748 | IDENTICAL (0 fields differ) | 42 / 18 / 0 / 0 |
| 7 | Giarratano, k = 5, draw 2, `scratch` | my loop | 600 at 0.0003 | 0.8127185660011517 | 0.8127185660011517 | IDENTICAL | 42 / 18 / 0 / 0 |
| 8 | ROSE-1 superficial, k = 1, draw 0, `scratch` | the colleague's function, my watch | 500 at 0.0003 | 0.7333219898524947 | 0.7333219898524947 | IDENTICAL (0 fields differ) | 75 / 15 / 0 / 0 |
| 9 | OCTA-500, k = 20, draw 0, `scratch` | my loop | 1000 at 0.0003 | 0.8846705464760127 | 0.8846705464760127 | IDENTICAL | 560 / 40 / 0 / 0 |
| 10 | OCTA-500, k = 20, draw 0, `g1lumen_units_inner` | my loop | 1000 at 0.0003 | 0.8987955405296699 | 0.8987955405296699 | IDENTICAL | 560 / 40 / 0 / 0 |
| 11 | OCTA-500, k = 20, draw 1, `scratch` | my loop | 1000 at 0.0003 | 0.8839018128952357 | 0.8839018128952357 | IDENTICAL (the mean on the 20 trained images differs by 2e-16; all else exact) | 560 / 40 / 0 / 0 |
| 12 | OCTA-500, k = 20, draw 1, `g1lumen_units_inner` | my loop | 1000 at 0.0003 | 0.8945459691515589 | 0.8945459691515589 | IDENTICAL | 560 / 40 / 0 / 0 |
| 13 | OCTA-500, k = 20, draw 2, `scratch` | my loop | 1000 at 0.0003 | 0.8866713715756877 | 0.8866713715756877 | IDENTICAL | 560 / 40 / 0 / 0 |
| 14 | OCTA-500, k = 20, draw 2, `g1lumen_units_inner` | my loop | 1000 at 0.0003 | 0.8965869128844071 | 0.8965869128844071 | IDENTICAL | 560 / 40 / 0 / 0 |
| 15 | OCTA-500, k = 20, draw 0, `scratch` | my loop | 1000 at 0.002 | 0.8981912452257493 | 0.8981912452257493 | IDENTICAL | 560 / 40 / 0 / 0 |
| 16 | OCTA-500, k = 20, draw 0, `g1lumen_units_inner` | my loop | 1000 at 0.002 | 0.9041059268998621 | 0.9041059268998621 | IDENTICAL (the mean on the 20 trained images differs by 2e-16; all else exact) | 560 / 40 / 0 / 0 |
| 17 | Giarratano, k = 5, draw 2, `g1_sprouts_svc` | my loop | 600 at 0.0003 | 0.8741873812215748 | 0.8741873812215748 | IDENTICAL | 42 / 18 / 0 / 0 |
| 18 | OCTA-500, k = 1, draw 0, `scratch` | my loop | 500 at 0.0003 | 0.8534764054622963 | 0.8534764054622963 | IDENTICAL | 560 / 40 / 0 / 0 |
| 19 | OCTA-500, k = 1, draw 2, `scratch` | my loop | 500 at 0.0003 | 0.8573776679538015 | 0.8573776679538015 | IDENTICAL | 560 / 40 / 0 / 0 |
| 20 | OCTA-500, k = 1, draw 0, `scratch` | my loop | 500 at 0.002 | 0.8786517687938928 | 0.8786517687938928 | IDENTICAL | 560 / 40 / 0 / 0 |
| 21 | OCTA-500, k = 1, draw 2, `scratch` | my loop | 500 at 0.002 | 0.8626702289158901 | 0.8626702289158901 | IDENTICAL | 560 / 40 / 0 / 0 |

21 of 21 cells are their records again (19 to the last digit of every compared number).

In each cell that my loop trained: both thresholds, the Dice of every validation image on both grids, the first and the last loss and every step's loss (500, 600 or 1,000 of them) are the record's to the digits written, and the score on the k images to the last digit in 16 cells of 18 (in two cells of k = 20 my mean of twenty Dice values, summed in order, differs from numpy's by 2.2e-16; my comparison asked for exact equality, my queue ended itself on the first of the two, I looked, and that one comparison is to 1e-12 since 15:07; nothing was trained twice). In each cell through the colleague's function: 0 fields differ but clock, path and the flag of the root. Among the 21 are both rates at k = 1 (all three draws of the from-scratch arm), three cells from a second training, all three tests, and the complete pair "from scratch / `g1lumen_units_inner`" at 0.0003 at twenty labels. The harness is seeded and repeats to the last digit on this machine with one thread, so a cell trained again checks the record AND what went into it.

**The 17 saved networks, and planted refusals** (`code/v_zero.py`, one job of 17 s, no training; `out/retrain__zero__*.json`). Each saved network, read by me on the validation part of its test with my own Dice at the threshold of its development record, gives that record's validation rows again (largest difference 0 in 17 of 17) and the colleague's reading (0); each loads with every key (118,305 parameters) and is the addendum's file by SHA-256. The two trainings of each of the four OCTA-500 sets are different networks (32 of 32 tensors differ; the largest difference of a weight is 1.0 to 1.3). 18 of 18 things that the colleague's own function must refuse before any training were refused by a guard, with the training function replaced by one that raises (a variant, a k, a draw, a test, a start, a third training, a network and two cells that the plan does not have; a reading of a start that the plan does not have; the test part through the guarded loader; a record of another addendum in the runs folder; a saved network whose SHA-256 is not the addendum's): no training started, no record written. The watch: 560 opens of training files and 113 of validation files, 0 test, 0 other, no folder listed.

The second table (the outputs themselves) belongs to V5.1:


| arm (my loop) | Dice at the threshold the k images chose | best Dice over every threshold of the wider grid (a diagnostic: it uses validation labels) | soft Dice (no threshold) | marked share (labelled) | highest output |
|---|---|---|---|---|---|
| OCTA-500, k = 1, draw 1, `scratch` at 0.002 | 0.8606 (at 0.5) | 0.8628 (at 0.7) | 0.824 | 0.0681 (0.0623) | 0.9999 |
| OCTA-500, k = 1, draw 1, `scratch` at 0.0003 | 0.8412 (at 0.5) | 0.8584 (at 0.65) | 0.471 | 0.0757 (0.0623) | 0.9884 |
| OCTA-500, k = 1, draw 1, `g1lumen_units_inner_t2` at 0.002 | 0.8947 (at 0.45) | 0.8959 (at 0.6) | 0.880 | 0.0637 (0.0623) | 1.0000 |
| OCTA-500, k = 1, draw 1, `g1lumen_units_inner_t2` at 0.0003 | 0.8918 (at 0.5) | 0.8918 (at 0.5) | 0.873 | 0.0625 (0.0623) | 1.0000 |
| Giarratano, k = 5, draw 2, `scratch` at 0.0003 | 0.8127 (at 0.5) | 0.8249 (at 0.65) | 0.709 | 0.4550 (0.3713) | 0.9913 |
| OCTA-500, k = 20, draw 0, `scratch` at 0.0003 | 0.8847 (at 0.45) | 0.8847 (at 0.45) | 0.474 | 0.0611 (0.0623) | 0.5379 |
| OCTA-500, k = 20, draw 0, `g1lumen_units_inner` at 0.0003 | 0.8988 (at 0.35) | 0.9011 (at 0.2) | 0.879 | 0.0586 (0.0623) | 1.0000 |
| OCTA-500, k = 20, draw 1, `scratch` at 0.0003 | 0.8839 (at 0.5) | 0.8845 (at 0.45) | 0.658 | 0.0597 (0.0623) | 0.9971 |
| OCTA-500, k = 20, draw 1, `g1lumen_units_inner` at 0.0003 | 0.8945 (at 0.35) | 0.8989 (at 0.2) | 0.875 | 0.0577 (0.0623) | 1.0000 |
| OCTA-500, k = 20, draw 2, `scratch` at 0.0003 | 0.8867 (at 0.5) | 0.8872 (at 0.55) | 0.569 | 0.0644 (0.0623) | 0.9924 |
| OCTA-500, k = 20, draw 2, `g1lumen_units_inner` at 0.0003 | 0.8966 (at 0.35) | 0.9007 (at 0.15) | 0.877 | 0.0582 (0.0623) | 1.0000 |
| OCTA-500, k = 20, draw 0, `scratch` at 0.002 | 0.8982 (at 0.5) | 0.8990 (at 0.35) | 0.882 | 0.0599 (0.0623) | 1.0000 |
| OCTA-500, k = 20, draw 0, `g1lumen_units_inner` at 0.002 | 0.9041 (at 0.25) | 0.9055 (at 0.2) | 0.880 | 0.0598 (0.0623) | 1.0000 |
| Giarratano, k = 5, draw 2, `g1_sprouts_svc` at 0.0003 | 0.8742 (at 0.5) | 0.8749 (at 0.45) | 0.830 | 0.3920 (0.3713) | 1.0000 |
| OCTA-500, k = 1, draw 0, `scratch` at 0.0003 | 0.8535 (at 0.45) | 0.8536 (at 0.5) | 0.350 | 0.0659 (0.0623) | 0.5425 |
| OCTA-500, k = 1, draw 2, `scratch` at 0.0003 | 0.8574 (at 0.55) | 0.8589 (at 0.6) | 0.348 | 0.0638 (0.0623) | 0.9520 |
| OCTA-500, k = 1, draw 0, `scratch` at 0.002 | 0.8787 (at 0.5) | 0.8788 (at 0.55) | 0.828 | 0.0626 (0.0623) | 0.9969 |
| OCTA-500, k = 1, draw 2, `scratch` at 0.002 | 0.8627 (at 0.5) | 0.8633 (at 0.4) | 0.808 | 0.0594 (0.0623) | 0.9983 |

### V5. Attempts to break the reading

`code/v_break.py` (`out/break.txt`, `out/break.json`), `code/v_marked.py` (`out/marked.json`), and the outputs of the 18 cells that my loop trained (the table above; numbers only).

**V5.1 Is a gain at an equal rate a gain of the threshold?** On OCTA-500, no; with one exception that is a matter of size, not of a reading.

- *From the records.* The two grids choose the same threshold in 243 of 243 records; none sits at an end of a grid; of the 393 paired differences of my tables none reads differently on the two grids. From scratch, random curves and the earlier simulator take 0.5 nearly always; the project's two sets take 0.15 to 0.5 (their outputs are calibrated lower). The marked share is level: 0.058 to 0.069 of a picture where 0.062 is labelled.
- *From the outputs, one label, draw 1.* `g1lumen_units_inner_t2` minus scratch with both at 0.002: +3.41 points at the thresholds that the k image chose, +3.31 at each arm's best threshold, +3.50 with both at 0.5; soft Dice +5.6. Not the threshold.
- *From the outputs, twenty labels, both at 0.0003, all three draws* (the cell behind "it depends on the rate"): `g1lumen_units_inner` minus scratch is +1.16 at the chosen thresholds (+1.41 / +1.06 / +0.99: the record's +0.0116) and +1.48 at each arm's best threshold (+1.64 / +1.44 / +1.35). The from-scratch arm loses 0.00 / 0.06 / 0.05 to its threshold; the start loses 0.23 / 0.43 / 0.41 (it took 0.35 where 0.15 to 0.2 would have scored best). With the thresholds taken out the "up at 0.0003" would be larger, not gone. With both at 0.002 (draw 0): +0.59 at the chosen thresholds, +0.65 at the best; and there the two outputs are level without any threshold (soft Dice 0.882 from scratch, 0.880 from the start).
- *The exception: the from-scratch arm at 0.0003 with one label.* Its threshold comes from one training image and an unfinished network. In draw 1 it scores 0.8412 at that threshold and 0.8584 at its best one (it marks 0.0757 of a picture where 0.0623 is labelled): 1.72 points are its threshold. In draws 0 and 2: 0.01 and 0.15. So "the rate by itself" at one label, +1.66 points at the chosen thresholds (+2.52 / +1.94 / +0.53), is +1.14 at each run's best threshold (+2.52 / +0.44 / +0.45), and of the 5.06 points by which the lumen-label start stands above scratch at 0.0003 in draw 1, 3.34 remain. No reading changes (every start is above scratch in every draw at both rates either way); what changes is the size of "more at 0.0003 than at 0.002" with one label, by about half a point in the mean.
- *Giarratano, five labels, draw 2, both at 0.0003*: `g1_sprouts_svc` minus scratch +6.15 at the chosen thresholds, +5.00 at each arm's best: mostly not the threshold either (see V5.6).

**V5.2 Is it one validation image, or one draw?** Of the 70 cells "a start minus scratch at the same rate" 41 read up (none down). One is THIN (Giarratano, random curves at 0.0003: +0.0092 without one region), seven have one draw under the floor, and the mean of one falls under the floor without one draw (the same Giarratano cell: +0.0099). On OCTA-500 with one label both sets of the project are ahead of scratch on 30 of 30 image-draws in all eight cells (two trainings, two rates); with five labels the lumen-label set on 30 of 30 in its four cells and the picture-label set on 27 to 29; with twenty the lumen-label set on 26 of 30 at 0.002 (not read) and on 28 and 30 at 0.0003 (read). The thinnest "up" that carries a statement is the first training of `g1lumen_units_inner` at twenty labels and 0.0003: +0.0116, +0.0103 to +0.0126 without one image, +0.0103 to +0.0124 without one draw. A limit that no count mends: all draws are scored on the same ten eyes.

**V5.3 Is it larger than what two trainings of that start lie apart?** Yes wherever a gain is read. After the labels the two trainings of a set lie 0.00 to 0.58 points apart (random curves 0.24 to 0.58; the three simulators 0.00 to 0.28); every gain that is read against scratch is at least 3.5 times that (random curves at 0.002: 2.00 against 0.58; the simulators with one and five labels at least 5.8 times; the lumen-label set at twenty labels and 0.0003: 1.16 and 1.43 against 0.28). **And between two starts**: only two pair readings have all pairings agree (the lumen-label set over random curves at 0.0003: +1.8 to +2.4 with one label, +1.4 to +1.9 with five; the two trainings of random curves lie 0.40 and 0.51 apart there). Every other difference between two sets sits where single pairings read and others do not, and the rule calls that "it depends on the training". No difference between two starts is read where the two trainings of one of them lie farther apart. On ROSE-1 superficial and Giarratano every set has one training, so nothing of the kind can be asked there; the pair readings at 0.0003 (`g1s_units_svc` below the earlier simulator by 1.7 points, below random curves by 1.0, THIN) rest on the floor alone.

**V5.4 Does the reading change with the rate, and is that said?** It changes in five places, and each is said, with both numbers and the column "chosen on the k images": random curves at five labels on OCTA-500 (up at 0.002; at 0.0003 its two trainings differ), the lumen-label set and the earlier simulator at twenty labels (nothing at 0.002; up at 0.0003), random curves and `g1_sprouts_svc` on Giarratano at five labels (nothing; up). What stands beside "up at 0.0003", and the answer says it (section 6, point 3; section 7): the from-scratch arm at 0.0003 is not trained out. In its records the end loss is 0.69 to 0.92 with one label and 0.47 to 0.65 with twenty where 0.002 ends at 0.19 to 0.29; in my outputs on OCTA-500 its soft Dice is 0.35 to 0.47 with one label and 0.47 to 0.66 with twenty where every other arm that I trained there has 0.81 to 0.88. At twenty labels both trainings of the lumen-label set and of the earlier simulator gain LESS from the higher rate than scratch does, in every draw (-0.47 and -0.63 points; -0.48 and -0.37), and random curves gain more (+0.63, +0.37): "up at 0.0003" is the from-scratch arm being held back more than the simulators are. The answer's "one of its three runs at every k has a ceiling of its output" is ONE initialisation met three times: the run of draw 0 (seed 100) has its highest output at 0.5425, 0.5392 and 0.5379 with one, five and twenty labels.

**V5.5 Three from-scratch trainings for nine comparisons.** The seed of a training is 100 + draw, so the from-scratch arm of a draw starts from the same weights at every k and at both rates, and at one k and one rate all nine saved networks are held against the same three from-scratch trainings. Counts such as "27 of 27 draws" (twenty labels, 0.002) or "every draw and both pre-trainings agree" are therefore three from-scratch runs met nine and four times, not 27 or 12 confirmations. What another initialisation of the from-scratch arm would do has not been measured in any of the three experiments. With one and five labels this cannot unmake a gain of two to four points (the three from-scratch runs have a spread of 1.0 and 0.9 points at 0.002, and every saved network is above the from-scratch run of its draw in every draw); at twenty labels, where everything sits within half a point of the floor, it can.

**V5.6 Giarratano: where the gain at 0.0003 sits.** The answer says that it sits in two draws of three (0 and 2), in which training from scratch is low. Why: the labelled share of a region is 0.434 in the mean of the 21 training regions and 0.371 in the 9 validation regions, and the five training regions of draws 0, 1 and 2 hold 0.475, 0.407 and 0.455. Every arm marks more of a validation region than is labelled (0.38 to 0.49), and within a draw the validation Dice of the ten arms follows their marked share (correlation -0.98, -0.79, -0.95). In the two dense draws the starts at 0.0003 mark least (`g1_sprouts_svc` 0.437 and 0.392; scratch 0.487 and 0.455) and score most. It is not the threshold alone: in draw 2, 5.0 of the 6.15 points remain when each arm is read at its best threshold. So "the low rate protects what a pre-trained network knows" is, at five labels, "it follows five regions that are denser than the validation regions less far". That is a statement about these three draws of regions; the protocol asks for ten draws on this set, and the validation part is not clean for the project's pictures.

**V5.7 Is a sentence of the reading or of the paragraph for the owner more than the rule gives?** In `answer.md`, sections 5 and 9: none found; where a sentence goes further it stands in section 6 or under "A description". In the summary that was handed on, two (V6, lines 23 and 24). The second check had found three such sentences in the second experiment's answer; the second builder of this one reworded three points of the first builder's description and took four sentences out of its paragraph for the owner before the answer was handed on (the answer's section 8 lists them); I searched the answer for each and found none left but where that list quotes them.

### V6. The colleague's statements, one by one

The summary that was handed on, and `answer.md` where the two differ.

| # | statement | verdict | evidence |
|---|---|---|---|
| 1 | The addendum was fixed once at 07:56:09 before the first training; its SHA-256 in all 260 records; designed after the numbers of two experiments were seen; pooled with nothing | **stands** | V1. What was seen is said in the addendum's section 1 and at the head of the answer. |
| 2 | Ran 243 of 270 trainings and 17 readings; 180.2 minutes of jobs; first job 07:57, last 14:25; 0 failed, 0 gave way; 28 to 41, 34 to 52, 53 to 81 s a training | **stands** | the queue's job list: 10,814.3 s; 28.1 to 41.1, 34.1 to 52.2, 53.1 to 81.3 s. |
| 3 | What is missing (training from scratch at 0.0003 at k = 1 on Giarratano; the four starts at 0.0003 at k = 1 on both tests) was cut by the addendum's budget rule | **stands** | replayed block by block (V1). |
| 4 | 75 of 75 cells that the first test also holds are its records again | **stands** | 45 + 15 + 15 by my comparison, 35 fields each. |
| 5 | Two computations with separate code agree with the tables | **stands**, and a third does | mine: 12,442 leaves of `results.json`, 1 differs (a count, no reading). |
| 6 | Validation parts only; no network, array or picture written; nothing written into `eval/weights` | **stands** | V2. |
| 7 | The slip of 14:07: three records with test-part scores opened, "no score was read" | **cannot be confirmed** beyond the builder's word; no trace in any number | V2. |
| 8 | Two trainings of every set on OCTA-500, the second made earlier with seed 1 on the same simulated pictures; none made here; before any label 0.6040 / 0.5873, 0.7869 / 0.7900, 0.8737 / 0.8764, 0.8329 / 0.8322, 0.8253 | **stands** | development records; the 17 readings give their rows again; my own reading of the 17 files (V4). |
| 9 | After the labels the two trainings lie 0.00 to 0.58 points apart (random curves 0.24 to 0.58; the three simulators 0.00 to 0.28): "small beside the differences to scratch at k = 1 and 5, and as large as the differences between two simulators at 0.002" | **stands** | every number mine. A detail: in 14 of the 24 cells the second training is ahead of the first in every draw (the first in one): for random curves the two trainings differ by a steady half point, not by scatter. |
| 10 | The 23 rows (start minus scratch at each equal rate, per training, with per-draw values, the range without one image, the first test's unequal difference, the statement) | **stand** | 678 numbers and 145 readings, marks and statements against my tables; 0 differ. |
| 11 | OCTA-500, one label: every set HELPS, random curves too; five labels: both sets of the project, the earlier simulator and its stroke-label form help, random curves "depend on the training" | **stands**, with the limit of V5.5 | by my own application of the rule. Not the threshold at 0.002 (V5.1), not one image (30 of 30 image-draws for both sets of the project at k = 1), not one draw, at least 3.5 times what two trainings of a set lie apart. The limit: every one of these readings is held against the same three from-scratch trainings. |
| 12 | Twenty labels: no set helps; `g1lumen_units_inner` and the earlier simulator "depend on the rate" (nothing at 0.002, up at 0.0003; chosen on the k images: nothing); the others no difference shown | **stands** as the rule's output; thin | the lumen-label set's first training is up by 0.0116 against a floor of 0.010 (without one image +0.0103 to +0.0126; without one draw +0.0103 to +0.0124). Not the threshold: at each arm's best threshold the difference is larger in all three draws (V5.1). The from-scratch arm at 0.0003 is not trained out, which the answer says. |
| 13 | Over k "helps" is carried for both sets of the project, the earlier simulator and its stroke-label form; by rule 7 no more than a saving of training time can be read | **stands** | rule 7 applied as written (none helps at k = 20; none above 0.040 at both rates: the lumen-label set is at 0.0416 and 0.0430 at 0.0003 and at 0.0277 and 0.0305 at 0.002). |
| 14 | "The first test's gains hold at equal rates where it read them"; its unequal differences hold a rate effect of 0.0166, 0.0112, 0.0102 | **stands** as the addendum's section 5 words it | the two parts are exact per draw. A limit on the SIZE at k = 1: V5.4. |
| 15 | Between two starts no statement is "a better start" or "a worse start" at any k; `g1lumen_units_inner` over random curves "carried at 0.0003 only"; nothing of a project set over the earlier simulator in either label form; one draw of each set, no ranking | **stands** | all 9 pairs x 3 k x 2 rates with their pairings, by my tables. No difference between two sets is read where the trainings of one of them lie farther apart (V5.3). |
| 16 | The rate chosen on the k training images is 0.002 in 90 of 90 arm-draws | **stands** | and 0.002 is the higher on the validation part in 89 of 90. It follows from what the column is: the faster run fits its own k images better every time. On OCTA-500 the column cannot differ from the 0.002 column. |
| 17 | "The rate, arm by arm": "the better rate differs by k" for `kreitner` training 2, `g1_units_inner` training 2 and `kreitnerstroke` | **stands** as the addendum's 4.8 words it; it is the floor | the three means are +0.0065 to +0.0111 at every k: the same sign and nearly the same size; the reading crosses 0.010. The answer says so ("the mean crosses the floor"). |
| 18 | ROSE-1 superficial, k = 5: no difference shown for any of the four starts; the rate by itself +0.0123 up; of the first test's -0.0198 for `g1s_units_svc`, -0.0123 is rate and -0.0076 remains at the equal low rate (not read) | **stands** | mine. One training per set; the validation part is not clean for the project's pictures (passed on). |
| 19 | Giarratano, k = 5: nothing at 0.002; at 0.0003 `g1_sprouts_svc` up (+0.0392) and random curves up, THIN (+0.0136): "it depends on the rate"; the earlier simulator and `g1_units_svc` no difference shown; no rate effect reads | **stands** as the rule's output, with the limits of V5.6 | the "up" of `g1_sprouts_svc` passes "mean above spread" by 0.0076 with one draw at +0.0031; the two that do not read (+0.0206, +0.0204) differ from it by one draw's sign. Where the gain sits: V5.6. |
| 20 | ROSE-1 superficial, k = 1: one arm (scratch at 0.0003, 0.7343 ± 0.0024); "no difference is formed inside this experiment and nothing is read"; what is set beside the earlier experiments' records is marked † | **stands** | 0.7343 (0.7333 / 0.7325 / 0.7370) mine; one of the three trained again through the colleague's function. |
| 21 | The description (answer, section 6; the summary's `description_beyond_the_rule`): random curves give most of the gain at 0.002 and about half at 0.0003; 89 of 90; the from-scratch arm at 0.0003 not trained out; 27 of 27 at k = 20; before any label; 24 of 24 pairings and seven eighths of the label rule's lead gone; Giarratano in two draws of three; ROSE-1 at k = 5 and k = 1 | **stands** as a description that is marked as one; every number mine | three things to add: the counts are not independent (V5.5); "one run of three has a ceiling at every k" is one initialisation met three times (V5.4); where the Giarratano gain sits (V5.6). |
| 22 | For the owner (answer, section 9): yes with one and five labels on OCTA-500 against scratch at the same rate; not shown with twenty; not shown against the earlier simulator; not shown as a better start against random curves; "none of this speaks for more than a saving of training time" | **stands** | each sentence is the rule's statement or is marked as a description. |
| 23 | For the owner (the summary that was handed on): "no start differs from scratch on ROSE-1" | **does not stand as worded** | the rule gives "no difference shown", and the first addendum says what that means ("not shown", not "absent"): `g1s_units_svc` is 0.76 points under scratch at 0.0003 in every draw and on 13 of 15 image-draws, under the floor. The answer's own section 9 has it right ("is shown to differ"). |
| 24 | For the owner (the summary): the project's set and the earlier simulator "lie within a point of each other everywhere, mostly within half" | **does not stand as worded**, by a hair | 47 of 48 pairings are within a point; the one that is not (+0.0101, second trainings, one label, 0.0003) is the one pairing that the rule reads up, THIN. Within half a point: 31 of 48. The answer's section 9 has "0.7 to 1.0". |
| 25 | What was changed after numbers were seen | **stands with three items that the files do not bear as dated** | V1: `fe_rows.py` (12:52, listed as 08:59); two changes of 08:07 and 08:27 that are in the first builder's draft and not in its log; and that the table maker was written before any number was read cannot be shown. None decides a number: my tables agree with every one. |
| 26 | Not done: the 27 trainings cut; no second draw of a simulated set; no rate between or above; no longer run at 0.0003; the planted tests not run again | **stands** | |

### V7. Faults

A: a number, a reading or a rule of evidence is wrong. B: a statement says more than the numbers bear, or a limit that changes how a result is to be used is missing. C: small, or cannot be checked.

**A: none found.**

| | fault | evidence | remedy |
|---|---|---|---|
| B1 | The answer counts agreements as if they were independent ("every draw and both pre-trainings agree"; "27 of 27 draws"; "all nine saved networks"), and nowhere says that the from-scratch arm is three trainings for all nine comparisons of a k and a rate: one initialisation per draw (seed 100 + draw), the same at k = 1, 5 and 20 and at both rates. What another initialisation of that arm would do is measured in none of the three experiments. | V3, V5.5; the run of draw 0 at 0.0003 has its highest output at 0.54 at every k (one initialisation, reported as "one run of three at every k"). | Say it beside the readings. In the final comparison: two or three seeds of the from-scratch arm per draw, and a difference to scratch read against their spread. With one and five labels the gain is too large for this to unmake it; at twenty labels it is not. |
| B2 | The paragraph for the owner in the summary that was handed on: "no start differs from scratch on ROSE-1". The rule gives "no difference shown". | `g1s_units_svc` is 0.76 points under scratch at 0.0003 in every draw (13 of 15 image-draws), under the floor; -0.95 with one label (†). | The answer's own words (section 9): "no start ... is shown to differ". |
| B3 | Giarratano at five labels: the description says that the gain at 0.0003 sits in two draws of three and calls it the low rate "protecting what a pre-trained network knows"; it does not say that these are the two draws whose five training regions hold more vessel (0.475, 0.455) than the validation regions (0.371), that every arm marks more than is labelled, and that within a draw the Dice of the ten arms follows their marked share. | V5.6 (`out/marked.json`): correlation -0.98, -0.79, -0.95; not the threshold alone (5.0 of 6.15 points remain at each arm's best threshold in draw 2). | The labelled share of the k regions and the marked share beside every Giarratano number; ten draws there, as the protocol asks. Until then "it depends on the rate" on Giarratano is a statement about these three draws of regions. |
| C1 | The summary's "the two lie within a point of each other everywhere, mostly within half". | 47 of 48 pairings within a point (the one outside, +0.0101, is the pairing that reads up, THIN); 31 of 48 within half. | The answer's "0.7 to 1.0 at 0.0003 with one label". |
| C2 | The sizes at 0.0003 with one label ("the rate by itself: 1.7 points"; "4.2 and 4.3 points at 0.0003 against 2.8 and 3.1") hold a threshold of the unfinished from-scratch arm: 1.72 points in draw 1, 0.01 and 0.15 in the others. No reading changes. | V5.1: at each run's best threshold the rate effect of scratch is +1.14 (+2.52 / +0.44 / +0.45) where the chosen thresholds give +1.66. | Say it beside point 3 of the answer's section 6. |
| C3 | Three items of the list of changes are not borne by the files as dated: `fe_rows.py` ("08:59"; the file is of 12:52:26); the changes "08:07" of `fe_tables.py` and "08:27" of `fe_answer.py` (in the first builder's draft, not in its log); that the table maker and the forms of words were written before any number was read (both files were written again later). | V1. None decides a number: my tables agree with every one. | "By the builder's account." |
| C4 | A criterion that the addendum does not have was written after the numbers were seen and is used in section 5 of the answer: "a start is read as protected by the low rate only where its rate effect reads down". | V1; it is in the list of changes; nothing reads by it. | Mark the sentence as a form fixed afterwards where it stands. |
| C5 | One count takes a tie for agreement (21 of 30 image-draws; 20 by a strict count). | V4. | Count strictly. |
| C6 | The slip of 14:07 (three records of the harness's earlier runs that hold test-part scores): "no score was read" cannot be confirmed; the script is not kept and the access times decide nothing. | V2. | Item 11 of `eval/FOR_THE_FINAL_COMPARISON.md` as it stands, with: not confirmed beyond the builder's word; no number of the experiment bears a trace of it. |

### V8. What the three experiments together say about pre-training on the project's simulated eyes

The first test's and the second experiment's numbers are their builders', checked by their own verifiers; I used their records only for the 75 cells that were made again here and for the tables that set the three side by side. Three experiments, one small network (118,305 parameters), 500 to 1,000 steps, two rates, three draws, validation parts of 10, 5 and 9 images.

- **Before any real label** the project's lumen-label set gives the best network of any simulated set on OCTA-500: 0.874 and 0.876 (two trainings), where the earlier simulator of Kreitner et al. (2024) has 0.787 and 0.790 (0.825 with stroke labels), random curves 0.604 and 0.587, and training from scratch on one labelled eye 0.867 at 0.002. None of the three experiments changes that. One real labelled image closes most of every gap: at 0.002 all nine saved networks then lie within 1.1 points of each other.
- **With one and five real labelled images on OCTA-500** (the one validation part that is clean for the project's pictures) a network pre-trained on the project's eyes is above training from scratch AT THE SAME RATE, at both rates, for both label rules and both pre-trainings: 2.8 and 3.1 points (lumen label) and 2.3 and 2.4 (picture label) with one label at 0.002, 4.2 to 4.3 and 3.1 to 3.3 at 0.0003; 2.2 and 1.5 to 1.7 with five labels at 0.002, 2.8 and 1.8 at 0.0003. The first test's 2.5 and 1.6 points were therefore not made by its two rates: its from-scratch arm ran at the rate that suits it, and its starts at the one that suits them less. I trained 21 cells again and could not move the gain by the threshold, by leaving out an eye or by leaving out a draw.
- **It is a gain of pre-training on pictures of bright curves, not shown to be a gain of simulated anatomy.** Random curves on noise, with no anatomy in them, are above scratch by 2.0 and 2.6 points with one label and by 1.7 and 2.2 with five at 0.002; the earlier simulator by 2.6 to 2.7 and 2.1 to 2.2. At equal rates no set of the project is shown to be a better start than the earlier simulator (in either label form) or than random curves; the lumen-label set is read above random curves only when both are trained at 0.0003. Each simulated set is one draw, so even that ranks nothing.
- **With twenty real labelled images** nothing reads at 0.002 on any of the three tests (OCTA-500 +0.3 to +0.9 points for all nine saved networks; ROSE-1 superficial -0.1 to +0.4; Giarratano -0.4 to -0.1, the last two from the second experiment). At 0.0003 the lumen-label set and the earlier simulator read up on OCTA-500 (1.2 to 1.4 points), against a from-scratch arm that is not trained out at that rate; the training images themselves choose 0.002 every time. So the first test's "no help at twenty labels" stands at the rate that training from scratch is given.
- **By the rule that was fixed before the first test, what is gained is a saving of training time**, not a better use of labels: it is not there at both rates with twenty labels and nowhere above four points at both rates; the pre-trained arms are further along on the very images they train on.
- **ROSE-1 superficial**: with the rates equal no start is shown to differ from scratch with one (†), five or twenty labels (-1.0 to +1.0 points at either rate); the first test's "it hurts" was the rate for three starts and for 1.0 to 1.2 of the 1.8 to 2.0 points of `g1s_units_svc`, which stays the lowest start in every comparison (0.8 to 1.0 under scratch at the equal slow rate, level at the fast one). One training of every start; a validation part that is not clean for the project's pictures.
- **Giarratano**: the first test's 5.8 and 5.9 points with one region were 1.8 and 1.1 at the equal fast rate (second experiment); at the equal slow rate they are still not measured (the budget rule cut the arm). With five regions nothing reads at 0.002, and at 0.0003 the sprouts set is 3.9 points above scratch, in the two draws whose training regions are denser than the validation regions. Before any label the project's two sets score 0.843 and 0.842 there, which five labelled regions at 0.002 do not improve (0.838, 0.841).
- **What decides as much as the start**, with this network: the rate (1.0 to 1.7 points for training from scratch at every number of labels on OCTA-500 and ROSE-1 superficial) and the number of steps (the second experiment: four times the steps are worth 1.4 points from scratch at twenty labels on ROSE-1 superficial).

**What is still not known.**

1. Whether any of it holds on a test part: nothing has been confirmed there, and the test parts (50 eyes, 9 images, 25 regions) can confirm a direction, not a point.
2. Whether the gain with one and five labels is MORE than training time saved: no from-scratch arm was trained longer, and at 0.0003 none is trained out. The protocol's own pilot had two to two and a half points per doubling of the steps with one image (as the first test's verifier quotes it).
3. Whether the project's eyes are a better start than the earlier simulator or than random curves: one draw of each set; how far two draws of one set lie apart after a few labels is being measured by another stage (`eval/draws/build`), whose results I did not read.
4. What another initialisation of the from-scratch arm does: three trainings per k and rate carry every comparison.
5. Whether a larger network, for which pre-training may have more to give, reads differently (another experiment).
6. Giarratano with one label at equal slow rates, and with ten draws; second trainings of the starts on ROSE-1 superficial and Giarratano (`g1s_units_svc` has one saved network).
7. Any rate between or above the two, a rate chosen per arm on training-side data other than the k images (which choose 0.002 every time, on Giarratano against the validation score of the starts in 8 of 12), and any other number of steps.

For the final comparison, beside items 6 to 10 of `eval/FOR_THE_FINAL_COMPARISON.md`: two or three seeds of the from-scratch arm per draw; the labelled share of the k images and the marked share beside every row; the outputs at every threshold kept as numbers, so that a difference can be read at each arm's best threshold as a diagnostic; and a from-scratch arm with twice the steps beside every gain that is to be called more than a saving of time.

### For the owner, in plain words

Three experiments now agree on the one question that could be asked cleanly. On OCTA-500, the only test whose validation eyes the project's renderer has never seen, a small network that was first trained on the project's simulated eyes and then given one or five real labelled images ends one and a half to four points of Dice above the same network trained from scratch, and it does so when both are trained at the same learning rate, at either of the two rates that were tried, for both ways of labelling the simulated vessels and for both pre-trainings of each (2.8 and 3.1 points for the lumen labels and 2.3 and 2.4 for the picture labels with one image at the faster rate; 2.2 and 1.5 to 1.7 with five). The gains of the first experiment were not made by its unequal rates. I trained 21 of the cells again and got each record to the digit, computed every table again, and could not make the gain go away by moving the threshold or by leaving out an eye or a draw. What it is not: with twenty labelled images the gain is under a point at the rate that the training images themselves choose and is read only at the slower rate, against a from-scratch network that has not finished training there; by the rule that was fixed before the first experiment all of it is a saving of training time, not a better use of labels. And it is not shown to belong to the project's eyes: the earlier simulator of Kreitner et al. (2024) is as good a start to within about a point, and pictures of random bright curves, with no anatomy in them, give most of the gain at the faster rate (2.0 to 2.6 points with one image where the project's eyes give 2.3 to 3.1). Where the project's eyes do stand apart is with no real label at all (0.874 to 0.876, the earlier simulator 0.787 to 0.790), a lead that one real labelled image mostly closes. On ROSE-1 superficial pre-training does nothing that can be read once the rates are equal (the harm that the first experiment showed there was mostly its rate), and on Giarratano what there is shows only at the slow rate, in the two draws of three whose training regions hold more vessel than the validation regions. Still not known: whether any of this holds on a test part (nothing has been confirmed there); whether the gain with one to five labels is more than training time saved (no from-scratch network was trained longer); whether the project's eyes are a better start than the earlier simulator or random curves (each simulated set is one draw, and how far two draws lie apart is being measured elsewhere, not checked by me); what another random start of the from-scratch network would do (three trainings carry every comparison); what a larger network does; Giarratano with one label at equal slow rates, which the budget cut, and with ten draws; and any rate other than the two.

### V9. What this check did not do, and how it used the machine

- I trained 21 of the 243 cells again, not all. The others rest on the seed, on the one code path that all share, on the 75 cells that are the first test's records, and on the audit of every record.
- I ran no cell that the experiment does not hold (another seed of the from-scratch arm, a longer run at 0.0003, a rate between the two, the arms that the budget cut): those would be new experiments on the validation parts, not checks.
- I did not run the colleague's 148 planted tests again and did not read their table maker and second computations line by line: my own tables agree with every number they wrote. I planted 11 checks on the guards and 18 refusals of my own.
- The first test's and the second experiment's records were used as they are (the 75 cells; the side-by-side tables); I did not audit them again.
- Passed on, not verified by me: where the renderer's reference was fitted (the reason for ‡; read at its source by the first test's verifier); that one simulated set is one draw (the check of another experiment; coordinator's note of 11:22).
- Scores other than Dice were not computed again. My own Dice gave the harness's number to the last digit in every cell and for every saved network.
- `eval/runs` (the harness's earlier records, which hold test-part scores): I opened none. I asked the file system for the access times of its files by name (186 files; the three records of the slip by constructed path). `eval/runs_dev` (development records) I read for the 17 saved networks.
- The paths of test files in my planted checks were constructed as text; none was opened and no test folder was listed. Resolving such a path asks the file system about each of its parts by name; I did not call the harness's inner loader `_octa500(name, "test")`, which asks whether test files exist before it opens one.
- No separate report file: this entry and what I return hold the findings.
- **The machine.** My queue ran 22 jobs (21 cells and one job of readings and refusals) between 14:46:53 and 15:24:09 UTC: 18.2 minutes of jobs, one job of the other queue (`eval/draws/build`, which trains throughout) between each two of mine, by both logs; nobody gave way, and no process with PyTorch was seen beside a job of either queue in that time. The largest process: 513 MB. Everything else ran at nice 15 without PyTorch. My queue ended itself once (15:04:44, a difference of 2.2e-16 in my own mean; entry of 15:07) and was started again at 15:07:11. One slip: a shell command of mine that slept 150 s ran over the tool's limit and went on in the background for half a minute; it read my own queue's log only.

### V10. Files

- This log: `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_equal/verify/log.md`
- Code: `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_equal/verify/code/` (`v_common.py` splits, draw, the rule of a cell and the watch, typed again; `v_audit.py` the records, the queue's list and the budget rule; `v_tables.py` every table and its comparison with `results.json`; `v_rows.py` the rows handed on; `v_break.py`, `v_marked.py` the attempts to break the reading; `v_guard_test.py` planted paths and samples; `v_retrain.py` a cell by my own loop; `v_their_cell.py` a cell through the colleague's function under my watch; `v_zero.py` the 17 saved networks and planted refusals; `v_queue.py` my queue; `v_close_tables.py` the tables of this entry)
- A byte copy of the colleague's modules that I ran or read: `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_equal/verify/code_theirs/`
- Outputs, numbers only: `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_equal/verify/out/` (`audit.txt`, `audit.json`, `tables.txt`, `tables_mine.json`, `tables_compare.json`, `rows_compare.json`, `break.txt`, `break.json`, `marked.json`, `guard_test.json`, `retrain__*.json`, `their_root/runs/` with the three records of the watched cells, `diffs/`, `recon/` with the code as the kept diffs of 07:55 give it, `closing_*.md` the parts of this entry as I drafted them)
- No ROSE picture, label or per-pixel array was written anywhere; no network was written.

## 15:30:11 UTC: the end of this stage

- Clock: 15:30:11 UTC, 4 December 2026. Read again before returning: no note of the coordinator newer than 13:57 in
  few_equal/; eval/FOR_THE_FINAL_COMPARISON.md as of 14:38 (its item 11 asks this check to weigh the slip: V2 and
  fault C6 are what I say to it; I write nothing outside few_equal/verify/, so the coordinator adds it).
- The closing entry above was read through once after it was written; five sentences were set right in place
  (the count of cells from a second training: three, not four; 'on OCTA-500' beside the soft Dice; 'one and a half
  to four points' and 'about a point' in the paragraph for the owner; the last sentence of V5.7).
- The colleague's folder is as I found it (newest files: summary_rows.json 14:31:38, log.md 14:34:25; addendum
  SHA-256 0bbb0227...); nothing in eval/weights is newer than 01:19; nothing was written by me outside
  few_equal/verify/. My folder holds text only (json, jsonl, log, md, out, py, txt, one empty lock file): no
  network, no array, no picture; two bytecode caches of my own modules were removed. No process of mine runs.
- Returned: the summary the workflow asks for (what stands, what does not, the faults, the verdict 'the reading
  stands with limits', the paragraph for the owner, what was not checked), with this log as its path.
