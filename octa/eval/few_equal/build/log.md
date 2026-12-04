# Log of the third few-label experiment (both arms at the same rate), builder

Folder: octa/eval/few_equal/build/. I change nothing under eval/few_dev/ and nothing under eval/few_rate/.
Every time below is read from the clock (date -u) in the step that writes it.

## 07:44 UTC, 4 December 2026: start

- Clock at the start of the stage: 07:39:57 UTC (first command). Load 3.4 on four processors, 13 GB free.
- Notes from the coordinator: none in eval/few_equal/ (the folder did not exist; I made build/). Read: the notes in the
  task text (written 07:40), eval/NOTE_FROM_THE_COORDINATOR_2329.md, few_dev/NOTE_FROM_THE_COORDINATOR_0133.md,
  few_rate/NOTE_FROM_THE_COORDINATOR_0515.md, eval/FOR_THE_FINAL_COMPARISON.md (items 6 to 8), restricted/README.txt.
- Read in full before anything else: the first addendum (few_dev/addendum.md), the second addendum
  (few_rate/build/addendum.md), the second builder's answer (answer_prose.md) and the second check's log with its
  closing entry THE FINDINGS (F0 to F11); the second experiment's code (fd_core, fd_plan, fd_paths, fd_queue,
  fd_run_one, fd_machine, fd_guards), the first test's fd_core.py (zero_shot) and the harness's train.py and
  experiments.py.
- What I have SEEN of numbers before designing anything (all of it from the two earlier experiments): the first
  test's OCTA-500 records (49: per-draw Dice of every arm at k = 0, 1, 5, 20; printed by me at about 07:41 to find the
  pre-training seed, which is 0 for all four starts), the second experiment's tables as its check states them
  (F6.3: start by rate at k = 20 on ROSE-1 superficial and Giarratano), and the sentences of the task text.
  No training of this experiment exists.
- The machine: another queue (macula/transfer_by_trees/build, tt_queue.py, pid 21082) trains: 20 of 43 jobs done at
  07:42, about 240 s a job. Mine will take turns with it job by job.
- Saved networks on OCTA-500 (eval/weights): nullcurves s0 s1 s2, kreitner s0 s1 s2, g1_units_inner s0 s1,
  g1lumen_units_inner s0 s1, kreitnerstroke s0. The first test started from s0 of each (init_weights.pretraining_seed
  = 0 in 40 of 40 of its pre-trained OCTA-500 records), so the second training is s1 of each. No pre-training has to
  be made.

## 07:56 UTC: the copy of the code, the planted tests without PyTorch, and the design

- Copied into code/ from eval/few_rate/build/code (the second experiment's copies of the first test's modules):
  fd_core.py, fd_guards.py, fd_machine.py, fd_paths.py, fd_plan.py, fd_queue.py, fd_run_one.py, fd_tables.py; the
  untouched originals are kept in code/second_experiment_originals/. fd_guards.py, fd_machine.py and fd_tables.py are
  UNCHANGED and are the first test's files byte for byte (SHA-256 b35c036a..., 8d25f5f9..., 568f2df5...).
- What I changed, line by line, is in logs/diff_<file>.txt (diff against the second experiment's copy):
  - fd_paths.py (+18 / -14): the folder (eval/few_equal/build), the environment switch FEW_EQUAL_ROOT, the names
    FIRST and SECOND for the two earlier experiments (read only).
  - fd_plan.py (+59 / -38): the prefix of a record (fewequal__); the variants are `fast` and `slow`; a start is a
    named saved network of the plan (`starts`: tag, seed, training 1 or 2, SHA-256, threshold of its own record, set);
    a block may be a block of readings (kind zero, ONE job); zero_name(); zero_cells(); the plan must carry the budget.
    numbers() is unchanged in what it returns: the first test's steps for k, the variant's rate for the kind of start.
  - fd_core.py (+112 / -49; made by code/fe_patch_core.py, which is kept): (1) the head; (2) the check of the
    variants: fast = (1, 0.002, 0.002), slow = (1, 0.0003, 0.0003) against the harness's constants, and a reading
    has no k; (3) _weights() takes tag and seed of a start from the plan and refuses a file with another SHA-256;
    (4) zero_shot() and RealSource.zero_reference() of the first test are back (text of the first test's functions,
    with the start's own tag and seed); (5) names: few_labels_equal(), stage few_labels_equal. The call of the
    harness's train.run_and_score() is untouched: steps and lr are still its only arguments that a variant changes.
  - fd_run_one.py (+19 / -9): the kind `zero` (several readings in one process), the function's name.
  - fd_queue.py (+135 / -35; made by code/fe_patch_queue.py, kept): the queue's own planted jobs (tests with
    PyTorch before the planted cells, their comparison with the first test's records after them); a block of
    readings as one job; give_turn() (after each job of mine, wait up to 30 s for another queue to start its job);
    the budget rule of the addendum before each block; the comparison job waits for nobody.
- New: code/fe_make_addendum.py (the text and the plan block), code/fe_tests.py (planted tests without PyTorch:
  guards, plan, reproduce), code/fe_tests_torch.py (planted tests with PyTorch, no training: refusals, weights).
- 07:54:09: `fe_tests.py guards`: 23 of 23 checks hold (281 planted paths of test parts and of sets outside the
  experiment refused, 9 allowed; the test part refused through both doors for four tests; a validation image, a test
  image, a subset, another order, a shared unit and a pixel-identical picture refused by check_run). No PyTorch.
- 07:56: a dry run of the queue on a DRAFT of the plan in a root of its own (tests_out/dry, removed again): 273 jobs
  in the order planted, z, a1, a5, a20, b1, b5, b20, c1, c5, c20, d...; 270 trainings; planned 157.5 min.
- The design, decided before any training (it is the addendum's): two variants (every arm at 0.002; every arm at
  0.0003); on OCTA-500 scratch and nine saved networks (two trainings of four sets, one of kreitnerstroke) at both
  rates for k = 1, 5, 20 and three draws; on ROSE-1 superficial and Giarratano k = 5 whole and the slow arms at
  k = 1. The reading: the first test's cell rule per training; a set's reading needs both trainings; a statement
  needs both rates; a third column 'chosen on the k images' fixed beforehand. No pre-training is made.

## 07:56 UTC: THE ADDENDUM IS FIXED; planted tests under it; my expectations; the queue is started

- addendum.md written ONCE by code/fe_make_addendum.py at 07:56:09 UTC (file time 07:56:09.91); SHA-256
  0bbb0227df0e2b64f8dcc6e97d91eaeacb7d30609126f7e50f2cd8149d365c3d. 270 trainings and 17 readings before any label in
  19 blocks, planned at 157.5 minutes of jobs; budget 180 minutes, cut by the rule of its section 3.
  (A draft of it was written twice before, to addendum_draft.md, to see that the plan block parses and to dry-run
  the queue; the draft is removed. No training and no PyTorch before the text was fixed.)
- 07:56:16: `fe_tests.py guards plan` under the fixed text: guards 23 of 23, plan 57 of 57 (the plan's numbers are the
  first test's; the 17 saved networks are there with the plan's SHA-256, seed and threshold; the second trainings
  are other files of the same sets; 270 trainings, each cell once; OCTA-500 has 20 cells for every k and draw).
- 07:56:17: dry run of the real queue: 275 jobs (the planted tests with PyTorch, three planted cells, their
  comparison, then 270 jobs of the blocks), none has a record.
- MY EXPECTATIONS, written before the first training of this experiment (so that it can be seen afterwards where I
  was wrong): (1) the three planted cells are the first test's records again, number for number. (2) Training from
  scratch at 0.0003 is below training from scratch at 0.002 on OCTA-500 at every k: by 2 to 5 points at k = 1, 1.5
  to 3 at k = 5, 1 to 2 at k = 20. (3) A saved network at 0.002 ends within half a point of its own run at 0.0003
  at k = 5 and 20; at k = 1 a little above for the earlier simulator (the protocol's pilot had 0.890 at 0.001
  against 0.885), unclear for the others. (4) So at the equal SLOW rate every simulator reads up against scratch at
  k = 1 and 5 and probably at 20; at the equal FAST rate g1lumen_units_inner is above scratch by one to two points
  at k = 1 (it may read up), by under a point at k = 5, by nothing at k = 20. The statement for the project's sets
  would then be 'helps' at k = 1 at best and 'it depends on the rate' at k = 5 and 20. (5) Against the earlier
  simulator nothing reads at either rate (the first test's leads were 0.7 and 0.4 points); against random curves
  the project's sets read up at the slow rate and I do not know at the fast one. (6) The two trainings of a set end
  within half a point of each other after the labels.

## 08:03 UTC: the planted tests hold; a FAULT of mine in the turns, found and mended

- The queue started 07:56:39 and waited 75 s for the other queue's job. Then, 07:57:54 to 08:01:46, its first five jobs:
  - the planted tests with PyTorch (4 s, no training): refusals 22 of 22 (a record under another addendum is
    refused; cells, variants, draws, k, tests and starts that the plan does not have; a validation image and a test
    identifier planted as a draw; a saved network with another SHA-256; a second training named by the first one's
    SHA-256; the test part through the harness's own loader; no training was started by any refusal and no record
    written), weights 14 of 14 (each of the nine saved networks on OCTA-500 loads with every key, 118,305
    parameters; the second training of each of the four sets is another file and another network: 32 of 32 tensors
    differ, outputs on one real training picture differ by up to 0.77 to 0.92);
  - the three planted cells, and their comparison: reproduce 11 of 11. Each IS the first test's record, 34 fields,
    number for number: OCTA-500 k = 1 draw 0 from scratch at 0.002 (Dice 0.878652), k = 1 draw 0 from
    g1lumen_units_inner at 0.0003 (0.891961), k = 5 draw 1 from kreitner at 0.0003 (0.888797).
  - Also 08:01:14, by hand: `fe_tests_tables.py` (the table maker on 180 HAND-MADE records in a root of its own; no
    real number): 20 of 20 (every statement of the addendum's 4.4 and 4.5 planted and found; the paired difference,
    the range without one image, THIN, the two parts of the unequal difference, the chosen column, carried).
    code/fe_tables.py was written 07:58 to 08:00, after the addendum was fixed and BEFORE I had read any number of
    this experiment (the three planted cells are the first test's numbers, which I knew).
  So all six sections of the planted tests hold: 147 of 147 checks (tests_out/results.json).
- THE FAULT. The other queue (tt_queue.py) gives a process named fd_queue.py PRIORITY: it starts no job while one
  exists (its log, 07:57:54: 'waiting: a queue that has priority is running'). My queue's way of giving a turn (wait
  up to 30 s after each job for the other queue to start) therefore gave nothing: the other queue could not start,
  and mine went on. From 07:57:54 to 08:02:01 my queue held the machine for 4 min 7 s in a row (4 jobs with PyTorch:
  4 + 32 + 33 + 41 s; three waits of 30 s for a turn that could not be taken; 13 s of a PAUSE that I set at 08:01:41
  before I had understood that a paused queue blocks the other one just the same). The other queue waited 250 s
  (its log, 08:02:04). No two trainings ran side by side. I saw it at 08:01:20, stopped my queue at 08:01:59 (STOP),
  and the other queue started its job at 08:02:04.
- THE MEND (nothing that decides a number): code/fe_turns.py runs my queue ONE JOB AT A TIME while another queue is
  on the machine: the queue is started for one job (--max-jobs 1), waits until no process has PyTorch loaded, runs
  the job and ends; with no fd_queue.py left the other queue starts its next job; the script waits until it has,
  and starts my queue again, which then waits through the other queue's job and is found by it at the end. One job
  of mine, one of the other queue's. fd_queue.py got the switch --no-turn-wait for that. Neither file is among the
  six whose SHA-256 the records carry. Started 08:03:00.

## 08:07 UTC: turns work; the other queue is held by a process of its own stage; table maker, second computation, answer generator written

- 08:05:55: the first turn by the new manner: the other queue's job ended 08:05:56, my queue (alive and waiting)
  ran the block of nine readings before any label (13 s, 08:05:55 to 08:06:08) and ended 08:06:10.
- 08:06:10 to 08:07:21: the other queue did NOT take its turn. Its rule counts as a priority queue any process whose
  command line holds the text 'fd_queue.py'; at that time a shell command of the other queue's own stage (pid 21478,
  not mine: it appends a log entry that names my queue's file and then waits for its own queue) held that text, so
  the other queue waited for it. I changed nothing of theirs. My script waited for the other queue to start; I
  shortened that wait from 90 s to 30 s (code/fe_turns.py, TURN_WAIT_S; restarted 08:07:21): if the other queue
  starts no job within 30 s of the end of mine, mine takes the next job. The other queue polls every 5 s, so 30 s
  give it six looks.
- A caution for my own shell commands, from reading their rule: a command of mine whose text holds the folder
  /octa/eval/few... and the word queue in one piece would hold the other queue for as long as it runs. My commands
  name the folder through a variable; I keep them short.
- Written while the queue waited, all BEFORE any number of a variant was read by me: code/fe_tables.py (07:58 to
  08:00; planted test 08:01:14 and again 08:06:25 with the reading, 21 of 21), code/fe_check.py (the second
  computation, code of its own; 08:03 to 08:04), code/fe_answer.py (sets the tables and the reading into the
  answer; the reading is a fixed form of words per outcome of the addendum's 4.4, 4.5, 4.8 and 5; 08:05).
  What I HAVE seen by now of this experiment's numbers: the three planted cells (the first test's numbers), and
  the hand-made test tables. The job logs print each run's Dice; I have not opened one of a variant.
- Notes from the coordinator: none in eval/few_equal/ at 08:07.

## 08:28 UTC: the two queues alternate

- 08:07:21 to 08:15: the other queue stayed held by the shell command of its own stage (its log: 'waited 555 s for a
  queue that has priority', 08:15:11); in that time my queue ran one job after each wait of 30 s (8 trainings).
  Since 08:15:11 the two alternate: one job of the other queue (about 230 s), one of mine (about 30 s). No job of
  mine gave way and none failed. 13 trainings and the 9 readings have a record at 08:27.
- The other queue has 22 of its 43 jobs left (about 4 minutes each), so it will train until about 10:05, later than
  the 09:30 of the coordinator's note; until then I get one training per 4.5 minutes.
- Written meanwhile: answer_src.md (the text of the answer that does not depend on a number: question, rules; the
  tables and the reading are set in by code). No number of a variant has been looked at by me yet.
- Notes from the coordinator: none at 08:27.

## 09:08 UTC: waiting in turns

- 23 trainings and 9 readings have a record (block a1: 26 of its 28 jobs' cells, counting the two planted ones);
  no job failed, none gave way. The other queue has 12 jobs left.
- 08:38: I looked at results.md for the first time, to see that the tables render on real records (16 trainings
  then). Seen: the nine readings before any label (they are the development records' numbers, as known), and the
  first two draws of some arms at k = 1 (training from scratch at 0.0003 about two points under 0.002). Nothing was
  changed after that look.
- Written meanwhile: code/fe_rows.py (the rows of the summary that is handed on; before a block was complete).
- Notes from the coordinator: none at 08:47, 08:58, 09:08.

## 09:39 UTC: block a1 is complete; the other queue has ended; my queue runs alone

- The other queue ended 09:30:36 (its log: every job has a record). From then on my script starts my queue in calls
  of ten jobs with no wait between jobs. 34 trainings at 09:39: OCTA-500 k = 1 whole for the first trainings (30),
  4 of k = 5.
- 09:39: I read the k = 1 tables of block a1 (first trainings only; the second trainings are block b1). Seen: every
  first training of the four sets reads up against scratch at both equal rates, random curves too (+0.020 at
  0.002, +0.020 at 0.0003); training from scratch at 0.002 is 1.7 points above 0.0003. Nothing was changed.
  My expectation (2) was too large (I wrote 2 to 5 points for k = 1); expectation (4) did not foresee that random
  curves would read up at the fast rate.
- The jobs take longer than the plan assumed (about 30 s at k = 1 and 41 s at k = 5 where 27 and 32 were planned;
  the load is 3.5 to 5): by the budget rule of the addendum the last block or two of group d may not be started.
- Notes from the coordinator: none at 09:18, 09:29, 09:39.

## 10:30 UTC: block a5 complete (09:59); a20 running; a checker's queue takes turns with mine since 10:06

- 09:59: block a5 complete (35.0 minutes of jobs then; the plan had 29.8 for that point). a20 has 16 of 30 at 10:30.
- 10:06: another queue appeared (macula/transfer_by_trees/verify, code/v_queue.py: the check of the other
  experiment; five jobs by its list). My script went back to one job at a time: after each of mine the other one
  started within 30 s. No job failed, none gave way.
- A slip of mine at 10:10 to 10:20: a shell command of mine that waited and then listed every process ran over its
  time limit and went on in the background for some seconds; it read process lists only.
- Notes from the coordinator: none at 09:49, 09:59, 10:09, 10:20, 10:30.

## 10:49 UTC: group a is complete (OCTA-500, first trainings, k = 1, 5, 20); block b1 started

- 10:47: block a20 complete; 65.4 minutes of jobs so far (the plan had 55.8 for that point). 96 trainings.
  The checker's queue of the other experiment took turns with mine from 10:06 to about 10:40.
- 10:49: `fe_check.py` on the records so far: 0 faults of records, 0 values differ from the tables (847 numbers,
  414 readings, 99 marks, 198 ranges without one image, 42 statements).
- 10:30 and 10:49: I read the k = 5 and k = 20 tables of the first trainings. Seen: at 0.002 every first training
  is above scratch at k = 5 (+0.015 to +0.022, up; random curves +0.017) and by 0.3 to 0.8 points at k = 20
  (under the floor); at 0.0003 the earlier simulator and g1lumen_units_inner read up at k = 5 and 20, random curves
  do not; training from scratch at 0.002 is above 0.0003 by 1.7, 1.1 and 1.0 points at k = 1, 5, 20. The set
  readings wait for the second trainings (group b). Nothing was changed after these looks.
- By the minutes so far the two blocks d1p (the four starts at 0.0003 at k = 1 on ROSE-1 superficial and Giarratano)
  will probably not fit into the budget; the addendum says what is then said (4.11).
- Notes from the coordinator: none at 10:40, 10:49.

## 11:26 UTC: a NOTE FROM THE COORDINATOR (11:22), read 11:26; group b running

- eval/few_equal/NOTE_FROM_THE_COORDINATOR_1122.md, read at 11:26:25: every start here is ONE DRAW of its simulated
  set (the check of another experiment found that drawing a set again moves its score before any label by 0.003 to
  0.004 of Dice on the validation part of OCTA-500; I pass it on, I did not verify it). (1) A difference between
  two simulated starts is stated with the words 'one draw of each set' and no ranking of the starts is drawn from
  it. (2) 'Start minus scratch' is read by the addendum as written; beside it: its size may hang on the draw of
  the start, which this experiment does not measure. (3) Nothing further is trained for this; say what a null
  start would cost and leave the decision to the coordinator. (4) The check holds the answer's sentences against 1
  and 2.
- What I did at once: code/fe_answer.py, three places (the copy before the change is kept as
  logs/fe_answer_before_the_note_of_1122.py): the heading of 'each set against scratch' now carries the sentence of
  point 2; the heading of 'one set against another' carries point 1; every sentence about a pair of sets carries
  the words '(one draw of each set)'. THIS IS A CHANGE AFTER NUMBERS OF THIS EXPERIMENT WERE SEEN (the first
  trainings' tables of group a): it changes words of the answer, no number, no reading and no rule of the addendum.
- My addendum allows no added training ('no block is added'; 4.10: no cell added once the first training has been
  made). So nothing is trained for a second draw; the answer will say what it would cost.
- State: b1 complete at about 11:24 (78.0 minutes of jobs then), b5 running; 121 trainings at 11:26. No job failed,
  none gave way. The checker's queue of the other experiment took turns with mine until about 11:14.
- 11:28: a change of the table maker AFTER numbers were seen, display only: code/fe_tables.py, one line (the
  copy before it: logs/fe_tables_before_1129.py): the mean of a set's training that has fewer than three draws is
  no longer listed as a mean beside the set's reading (it stood there while a block was running). No complete cell,
  no reading and no statement changes; the planted test of the table maker holds again (21 of 21). Also new in
  code/fe_answer.py: a table of means in points for the DESCRIPTION section (describe()), written after the first
  trainings' tables were seen.

## 12:12 UTC: groups a and b are complete (OCTA-500, both trainings of the four sets, k = 1, 5, 20)

- 12:10: block b20 complete; 172 records (163 trainings, 9 readings); no job failed, none gave way. Another process
  with PyTorch (not mine, not a queue that I know) held the machine from 11:55 to about 12:04; my queue waited.
- 12:11: tables written and read by me (set readings, pairs, over k). By the rule, against scratch at the same rate:
  k = 1 every set helps (random curves too); k = 5 the two sets of the project and the earlier simulator help,
  random curves 'it depends on the training'; k = 20 g1lumen_units_inner and the earlier simulator 'it depends on
  the rate' (nothing at 0.002, up at 0.0003), g1_units_inner and random curves 'no difference shown'. Between two
  sets nothing is carried. 45 of 45 cells that the first test also holds are its records again.
- My expectations against this: (1) held. (2) too large: 1.7, 1.1, 1.0 points, not 2 to 5 / 1.5 to 3 / 1 to 2.
  (3) wrong in direction for most starts: every saved network ends HIGHER at 0.002 than at 0.0003 (by 0.3 to 2.0
  points). (4) the slow rate as I wrote; at the fast rate I wrote 'one to two points at k = 1, under a point at
  k = 5' for g1lumen_units_inner: it is 2.8 to 3.0 and 2.2. I did not expect random curves to help at all at the
  fast rate; they do (2.0 to 2.6 points at k = 1). (5) held against the earlier simulator; against random curves
  up at the slow rate, as I wrote, and mostly nothing at the fast one. (6) held (0.0 to 0.6 points).
- Notes from the coordinator: the one of 11:22; none newer at 12:11.

## 12:43 UTC: OCTA-500 is whole (groups a, b, c: 180 trainings); group d running

- 12:40: block c20 complete (135.0 minutes of jobs then). OCTA-500: scratch and nine saved networks at both rates,
  k = 1, 5, 20, three draws: 180 trainings, none failed, none gave way.
- 12:41: tables written; `fe_check.py`: 0 faults of records, 0 values differ (2,687 numbers, 426 readings, 327 marks,
  654 ranges without one image, 42 statements, 42 carried). 45 of 45 cells that the first test also holds are its
  records again. The stroke-label arm (one training): helps at k = 1 and 5, no difference shown at k = 20; against
  the earlier simulator with its authors' labels no difference shown at any k.
- Since about 12:15 another queue takes turns with mine again (jobs of about 45 s; not mine, I did not look whose):
  one of mine, one of its. Group d (ROSE-1 superficial and Giarratano) therefore runs at half the pace.
- Written 12:13 to 12:43, after the OCTA-500 numbers were seen: the text of the answer that depends on them
  (answer_section0.md, answer_ran.md, answer_after.md; code/fe_fill_1.py fills the parts that waited for group c).
  A first answer.md was generated at 12:44 (after a slip of the generator on a test without records was mended) to see
  that every table is set in; it waits for group d.
- Notes from the coordinator: none newer than 11:22 at 12:43.

## 13:10 UTC: group d runs in turns with another queue

- 204 trainings and 13 readings have a record: OCTA-500 whole; ROSE-1 superficial k = 5: 20 of 30. No job failed,
  none gave way. The other queue's jobs take about 45 s; mine about 45 s at k = 5; one job each in turn.
- I keep to the addendum's rule for the cut (the budget of job minutes; 135.0 at the start of this block), not to
  the clock: the two k = 5 blocks and the two blocks of scratch at 0.0003 at k = 1 still fit by its count.
- Notes from the coordinator: none newer than 11:22 at 12:52, 13:01, 13:10.

## 14:00 UTC: THE SECOND BUILDER TAKES OVER (the first was cut with the session's worker at about 13:54)

- Clock when this entry is written: 14:00:16 UTC, 4 December (my first command: 13:59:40). From here on the log is the
  second builder's. Everything above is the first builder's and stands as it is; I change no line of it.
- Notes from the coordinator, read first: eval/few_equal/NOTE_FROM_THE_COORDINATOR_1357.md (I am the second builder;
  the addendum of 07:56 holds as it is and is not written again; the planted tests are not run again; no second
  queue is started; the queue runs by itself; when the records are complete: the tables and the answer as the
  addendum fixes them, then the result) and NOTE_FROM_THE_COORDINATOR_1122.md (one draw per start). Then the first
  builder's log above, whole.
- The queue: code/fe_turns.py (pid 23169, started 08:07:21) is alive and runs fd_queue.py one job at a time, in
  turns with another queue (eval/draws/build/code/dr_queue.py, pid 21131: not mine; its jobs take about 70 s).
  245 files in runs/ at 14:00:16; the queue's log at 13:58:40: 275 jobs, 233 have a record, 42 to run (the rest of
  Giarratano k = 5, then the blocks of group d at k = 1, if the budget rule of the addendum lets them start).
  No job failed. I start nothing and stop nothing.
- What I do while it runs: read the addendum, the two earlier experiments, the first builder's code for the tables,
  the second computation and the answer, and its drafts of the answer; nothing is trained by me.

## 14:08 UTC: read; the queue is near the budget; a computation of my own agrees with the tables of group d

- Clock: 14:08:32 UTC. Read in full since 14:00: addendum.md (SHA-256 0bbb0227... as in the records; file time 07:56:09);
  the first addendum; the first test's check (few_verify.md); the second check's closing entry (F0 to F11);
  eval/FOR_THE_FINAL_COMPARISON.md (items 6 to 10); the first builder's code/fe_tables.py, fe_check.py, fe_answer.py,
  fe_rows.py, fe_fill_1.py, fe_turns.py, the budget rule in fd_queue.py; its drafts of the answer (answer_src.md,
  answer_section0.md, answer_ran.md, answer_after.md) and results.md as the queue last wrote it (14:00:29).
- WHAT I HAVE SEEN OF THIS EXPERIMENT'S NUMBERS (all of it, at once, because I came in at the end): every table of
  OCTA-500 (complete since 12:40), ROSE-1 superficial at k = 5 (complete), Giarratano at k = 5 for draws 0 and 1.
  Everything that I write or change from here on is written AFTER these numbers were seen, and is listed as such in
  the answer.
- The queue: 171.2 minutes of jobs after 19 of the 30 jobs of the block 'd5 giarratano' (14:00:29); a job of that
  block takes 39 to 47 s, so the block will end at about 179 minutes. The next block ('d1s rose1_svc', planned at
  1.35 minutes) fits only if the sum stays at or under 180.0: the queue decides by the addendum's rule, not I. I do
  not touch the queue, its files or its order. Jobs alternate with eval/draws/build (dr_queue.py), one each.
- Kept before I change anything of the answer: logs/fe_answer_before_the_second_builder.py and
  logs/answer_{src,section0,ran,after}_before_the_second_builder.md (byte copies of the first builder's files) and
  logs/answer_of_1244_first_builder.md (the first builder's generated draft).
- NEW, mine, after numbers were seen: code/fe_second.py (no PyTorch; imports nothing of the table maker, of the first
  test's rule or of the first builder's second computation). Part A computes the tables 'start by rate' of ROSE-1
  superficial and Giarratano (this experiment's means beside the two earlier experiments', the dagger differences,
  their readings and marks) from the records of the three experiments: fe_check.py does not cover them. On the
  records of 14:06: 892 values agree with results.json, 0 differ. Part B prints the ranges, counts and means that
  the hand-written parts of the answer state; I hold the first builder's sentences against it one by one (below).
- The first builder's numbers in sections 0 and 6 of the draft: every one that I held against part B so far is right
  (the statements at k = 1, 5, 20; the ranges over the pairings; 89 of 90 and 90 of 90; 27 of 27; 24 of 24; the two
  trainings apart; the stroke-label arm). What I will change is WORDING where a sentence says more than the rule or
  names 'the better rate' (addendum 4.8 allows no statement 'at its best rate' from validation scores): the
  paragraph for the owner, points 1, 4 and 5 of the description. The log will list each change.
- The cost of a pre-training in the first builder's 'not done' (211 to 217 s): the development records of the four
  networks of the project's sets on OCTA-500 say 210.5 to 216.8 s; over all eleven saved networks 163 to 220 s.
- Notes from the coordinator: none newer than 13:57 at 14:08:32.

## 14:17 UTC: the answer generator and the text of the answer changed by me (after numbers were seen); the queue has three jobs of its last block left

- Clock: 14:17:33 UTC. The queue: 254 files in runs/ at 14:16; 27 of the 30 jobs of 'd5 giarratano' have a record; no job
  failed, none gave way (0 rows of that kind in logs/queue_jobs.jsonl). I wait for it with a loop that reads
  logs/turns.log every 5 s and starts nothing.
- code/fe_answer.py changed by me at 14:09 to 14:15 (the first builder's file: logs/fe_answer_before_the_second_builder.py),
  ALL AFTER NUMBERS WERE SEEN; no number, no reading and no rule changes:
  1. rate_by_k(): the rate effect of a test of which ONE k was run whole is worded too (the first builder's function
     returned nothing with fewer than two k, so ROSE-1 superficial and Giarratano had no line on the rate);
  2. reading(): after 'the rate by itself', the sentence that section 5 of the addendum fixes for a rate effect that
     reads up ('the first test's unequal difference at that k holds a rate effect of that size');
  3. group_d_words(), new: the last item of section 5 of the addendum for a test of group d, in a fixed form filled
     by counting the statements of the sets and listing the rate effect of every arm;
  4. reading(): the heading on 'one draw of each set' names the test on which the coordinator's note measured the
     scatter (under ROSE-1 and Giarratano the first builder's heading said 'on this validation part of OCTA-500');
  5. by_rate(): one more row, what the higher rate gives a start beyond what it gives scratch, per draw (the row of
     the second check's table F6.3; marked a description);
  6. second_words(), new: what code/fe_second.py found, for section 10.
- The text, rewritten by me from the first builder's draft (its files are kept under logs/): answer_section0.md
  (who wrote; the addendum's wording for the rate effect in the first test's differences in place of 'was short by
  that much'; the first test's five-label gains; 'carried at 0.0003 only'), answer_ran.md (the change of builder; the
  queue of 10:06 to 11:14 was the check of the OTHER experiment, not of this one; the queue of eval/draws/build has
  taken turns with this one since 11:51 by both logs, not since 12:15), answer_after.md (sections 6 to 11: points 1,
  3, 4 and 6 of the description reworded where they named 'the better rate' or called a set 'the better start';
  four ranges corrected by a tenth of a point, the draft had rounded numbers that were already rounded; new: the
  end loss of the from-scratch arm at 0.0003, the row before any label, the points on group d; the paragraph for
  the owner rewritten: by the rule first, then a description that is marked), answer_src.md (the head and the
  introduction of section 5 say who changed which form of words when).
  The paragraphs on Giarratano wait for the last three records.
- The queue of eval/draws/build (another stage; started 11:50:23 by its own log) has 165 jobs and will go on after
  mine has ended; I read its log for the times only, none of its records or tables.
- Notes from the coordinator: none newer than 13:57 at 14:17:33.

## 14:26 UTC: THE QUEUE HAS ENDED, by the budget rule of the addendum (14:25:51)

- Clock: 14:26:14 UTC. The queue's own last lines (logs/queue.log):
  14:21:20 the last job of 'd5 giarratano' ended; 14:21:24 "block 'd1s rose1_svc: k=1, scratch at 0.0003': 3 jobs
  planned at 1.4 min; 178.6 min of jobs so far; budget 180 min" (178.6 + 1.35 = 179.95: the block fitted by three
  seconds, and was run: 14:22:27 to 14:25:46); 14:25:51 "queue ended (THE BUDGET: 180.2 min of jobs so far, the block
  'd1s giarratano: k=1, scratch at 0.0003' is planned at 1.4 min, the budget is 180 min; this block and those after
  it are not run)". logs/turns.log, 14:25:51: "the queue ended for good after 144 calls (133 of one job, taking
  turns): exit 0". No process of this stage is left (fe_turns.py, pid 23169, has ended by itself).
- 260 files in runs/: 243 trainings of the 270 planned and 17 readings before any label. NOT RUN, by the rule: the
  blocks 'd1s giarratano' (3 trainings: from scratch at 0.0003, k = 1), 'd1p rose1_svc' and 'd1p giarratano' (12 each:
  the first test's four starts at 0.0003 at k = 1, made again). Nothing is run by me to mend it; the addendum says
  what is then said (4.11: the slow-rate differences at k = 1 on ROSE-1 superficial are formed against the first
  test's records of the starts and are dagger descriptions; nothing is said about what was not run).
- Whether the block 'd1s rose1_svc' would run was decided by seconds (the last jobs of the block before it took 35
  to 39 s where 43 s had been the mean); I did not touch the queue while it decided, and would have taken the
  other outcome as well.
- No job failed and none gave way in the whole run (logs/queue_jobs.jsonl).
- Giarratano at k = 5 is complete since 14:21:20. My computation (code/fe_second.py) on the records of 14:22: part A,
  1,068 values of the tables 'start by rate' agree with results.json, 0 differ.
- Next: the table maker once more by hand (the first builder's file, unchanged), its second computation
  (fe_check.py), mine (fe_second.py), the rows, then the answer.
- Notes from the coordinator: none newer than 13:57 at 14:26:14.

## 14:31 UTC: the tables, both second computations, and the answer are made; A SLIP OF MINE to be known

- Clock: 14:31:10 UTC. 14:26:21 code/fe_tables.py by hand (the first builder's file, unchanged): 243 of 270 trainings,
  17 readings, 0 problems. 14:26:22 code/fe_check.py: 0 faults of records, 0 values differ (3,245 numbers, 593
  readings, 393 marks, 72 statements, 42 carried, 786 ranges); the first test's cells made again: OCTA-500 45 of 45,
  ROSE-1 superficial 15 of 15, Giarratano 15 of 15. 14:26:29 code/fe_second.py: part A 1,116 values agree with
  results.json, 0 differ; part C 243 of 270 planned trainings and 17 readings, 15 of 18 blocks whole and three with no
  record, no record outside the plan, none overlapping, one version of the code; 180.24 minutes of jobs, 0 failed,
  0 gave way. 14:29 code/fe_rows.py and code/fe_return.py (the rows that are returned: 23).
- The block 'd1s rose1_svc' gave this experiment ONE arm at k = 1: training from scratch at 0.0003 on ROSE-1
  superficial, Dice 0.7343 +- 0.0024 (0.7333 / 0.7325 / 0.7370). No start was run at k = 1 here, so by the addendum's
  4.11 every difference with it is formed against the earlier experiments' records and is a dagger description.
- code/fe_answer.py, further changes of mine at 14:28 to 14:30 (after numbers; words and display): a k at which only
  training from scratch was run is worded by one fixed sentence and left out of the set sentences, the overview and
  the table of means; a row form for a single arm; the double dagger beside a set of the project in two tables; a
  heading above each table 'start by rate' of group d (code/fe_fill_2.py to fe_fill_5.py are the small scripts that
  made these changes and the last changes of the text; they are kept).
- answer.md generated 14:30 (174,477 characters, no placeholder left) and read through by me: sections 0 to 3, the
  new tables of 4.7 and 4.8, the reading of ROSE-1 and Giarratano, sections 6 to 11.
- A SLIP OF MINE, 14:07:51: the script by which I looked up how long the pre-training of the saved networks had
  taken globbed two folders, eval/runs_dev (the development records, which was right) and eval/runs, where it opened
  three records of the harness's own earlier runs (sim__nullcurves, sim__kreitner, sim__kreitnerstroke on OCTA-500,
  seed 0). Those records hold scores of the TEST part. The script printed their steps, rate, training time, seed and
  date and nothing else; no score was read by me or printed, and no picture or label of a test part was opened, read
  or listed. It is said in the answer (section 10) and in what I return.
- Notes from the coordinator: none newer than 13:57 at 14:31:10.

## 14:32 UTC: THE FINDINGS (closing entry of the builders; the harness takes no separate report file, so they stand here and in answer.md)

- Clock: 14:32:48 UTC, 4 December 2026. Written by the second builder. The full answer with every table: answer.md
  (SHA-256 d6f38616... at 14:31:38; 175,218 characters). Rules: addendum.md, SHA-256 0bbb0227df0e2b64f8dcc6e97d91eaeacb7d30609126f7e50f2cd8149d365c3d,
  file time 07:56:09, unchanged, in every one of the 260 records.

**Beside every number.** Every start is ONE DRAW of its simulated set (coordinator's note of 11:22; passed on, not
verified here): a difference between two simulated starts is one draw of each and ranks nothing; the size of 'start
minus scratch' may hang on the draw. Designed after two experiments had been seen, on the same validation images,
draws and starts: a third look, not a replication. Validation parts only; no picture or label of a test part was
opened, read, listed or scored. OCTA-500's validation part is clean for the project's pictures; those of ROSE-1 and
Giarratano are not (double dagger). Three draws; 10, 5 and 9 validation images; one network of 118,305 parameters;
two rates (0.002, 0.0003).

**F1. What ran.** 243 of 270 planned trainings and 17 readings before any label; 180.2 minutes of jobs (budget 180);
first job 07:57, last 14:25 UTC, in turns with three other queues; 0 failed, 0 gave way, no two side by side.
OCTA-500 whole: scratch and nine saved networks (two trainings each of random curves, the earlier simulator,
g1lumen_units_inner and g1_units_inner; one of the stroke-label form) at both rates, k = 1, 5, 20, three draws: 180
trainings. ROSE-1 superficial and Giarratano at k = 5: scratch and the first test's four starts at both rates, 30
each. ROSE-1 superficial at k = 1: training from scratch at 0.0003 (3). CUT by the budget rule of the addendum:
training from scratch at 0.0003 at k = 1 on Giarratano (3) and the four starts at 0.0003 at k = 1 on both tests
(24). No pre-training was made: every set had a second saved network (seed 1); nothing was written into eval/weights.

**F2. The copy gives the first test's numbers.** 75 of 75 cells that the first test also holds (OCTA-500 45, ROSE-1
superficial 15, Giarratano 15) are its records again, field for field. Two computations with separate code agree
with the tables: fe_check.py 5,131 values, 0 differ, 0 faults in its audit of the records; fe_second.py (mine) 1,116
values of the tables of ROSE-1 and Giarratano that set three experiments side by side, 0 differ.

**F3. THE READING, by the rule fixed beforehand (OCTA-500; Dice; training 1 ; training 2).**
- The rate by itself: scratch at 0.002 minus scratch at 0.0003 = +0.0166, +0.0112, +0.0102 at k = 1, 5, 20; each
  reads up, the last two THIN. So the first test's unequal differences hold a rate effect of that size.
- k = 1: every set HELPS (both rates, both trainings). g1lumen_units_inner +0.0277 ; +0.0305 at 0.002 and +0.0416 ;
  +0.0430 at 0.0003. g1_units_inner +0.0228 ; +0.0244 and +0.0309 ; +0.0325. Earlier simulator +0.0259 ; +0.0265 and
  +0.0342 ; +0.0330 (stroke-label form, one training: +0.0265, +0.0326). Random curves +0.0200 ; +0.0258 and
  +0.0195 ; +0.0235. The first test's one-label gains hold at equal rates.
- k = 5: the two sets of the project and the earlier simulator HELP (g1lumen +0.0215 ; +0.0221 and +0.0275 ;
  +0.0282; g1_units_inner +0.0148 ; +0.0174 and +0.0177 ; +0.0181; earlier simulator +0.0209 ; +0.0224 and +0.0237 ;
  +0.0229; stroke +0.0208, +0.0209). Random curves: 'it depends on the training' (up at 0.002; at 0.0003 one
  training nothing, NEAR THE FLOOR, one up).
- k = 20: no set helps. g1lumen and the earlier simulator: 'it depends on the rate' (nothing at 0.002: +0.0068 ;
  +0.0080 and +0.0083 ; +0.0084; up at 0.0003: +0.0116 ; +0.0143 and +0.0131 ; +0.0120; chosen on the k images:
  nothing). g1_units_inner, random curves, stroke: no difference shown.
- Over k: 'helps' is carried for both sets of the project, the earlier simulator and its stroke-label form; for
  random curves at one k only. By rule 7 no more than a saving of training time can be read.
- Between two starts (one draw of each set): no statement is carried. Project sets against the earlier simulator:
  no difference shown, but for g1lumen at k = 1 ('it depends on the training': one pairing of eight reads up, THIN).
  g1lumen against random curves: 'it depends on the training' at k = 1 and 20, 'it depends on the rate' at k = 5;
  the readings at 0.0003 alone are carried (up in all four pairings at k = 1 and 5), those at 0.002 are not:
  'carried at 0.0003 only', never 'a better start'. g1_units_inner against random curves: 'it depends on the
  training' at k = 1, nothing at 5 and 20. Stroke-label form against the authors' labels: no difference at any k.
- The k training images choose 0.002 in 90 of 90 arm-draws.
- Two trainings of one set lie 0.1 to 0.3 points apart before any label (random curves 1.7) and 0.00 to 0.58 after
  the labels (random curves 0.24 to 0.58; the three simulators 0.00 to 0.28).

**F4. The reading on ROSE-1 superficial and Giarratano at k = 5 (double dagger; one training per set).** ROSE-1
superficial: no difference shown for any of the four starts (-0.0001 to +0.0078 at 0.002; -0.0076 to +0.0097 at
0.0003); the rate by itself reads (+0.0123 up), so the first test's -0.0198 for g1s_units_svc holds a rate effect of
that size (parts: -0.0076 and -0.0123). Giarratano: nothing reads at 0.002; at 0.0003 g1_sprouts_svc reads up
(+0.0392) and random curves up, THIN (+0.0136): 'it depends on the rate' for these two, no difference shown for the
earlier simulator and g1_units_svc (one draw of three has the other sign); no rate effect reads; the k images
choose 0.002 throughout, and with the rate chosen on them nothing reads.

**F5. A DESCRIPTION, beyond the rule (marked as such in the answer, section 6).** (1) Most of what a pre-trained
start was worth over scratch at 0.002 was also had from random curves (2.3 of 2.9 points at k = 1, 2.0 of 2.2 at
k = 5; one draw of each set); at 0.0003 about half. (2) 0.002 ended higher than 0.0003 for every arm on OCTA-500 (89
of 90 arm-draws): the low rate protected nothing there. (3) The from-scratch arm at 0.0003 is not trained out (end
loss 0.80, 0.76, 0.57 against 0.25, 0.25, 0.20 at 0.002; a ceiling of the output in one run of three at every k):
'both at 0.0003' compares a start with an unfinished from-scratch arm, which stands beside every 'up at 0.0003
only'. (4) At k = 20 and 0.002 all nine saved networks end 0.3 to 0.9 points above scratch in 27 of 27 draws, random
curves as much as the project's sets: under the floor. (5) Where the lumen-label set stands apart is before any
label (0.874, 0.876; earlier simulator 0.787, 0.790; scratch after one label 0.867, after five 0.878); one real
label closes most of every gap. (6) On Giarratano at k = 5 the gain at 0.0003 sits in two draws of three, in which
all four starts end lower at 0.002 than at 0.0003: the 'protection' of the low rate, seen again, not read by the
rule; and the training images choose the rate with the lower validation score for the starts in 8 of 12.
(7) ROSE-1 superficial at k = 1 (dagger: this experiment's scratch at 0.0003, 0.7343, beside the earlier
experiments' records): the picture of k = 5 and 20; the first test's -0.0190 for g1s_units_svc is half rate.

**F6. For the owner.** With one and with five real labels on OCTA-500 a network pre-trained on the project's
simulated eyes is a better start than training from scratch at the same rate: at both rates, for both sets and both
pre-trainings (2.3 to 4.3 points with one label, 1.5 to 2.8 with five). With twenty it is not shown: for the
lumen-label set it depends on the rate (0.7 to 0.8 points at 0.002, not read; 1.2 to 1.4 at 0.0003, read), for the
picture-label set nothing. It is NOT shown to be a better start than the earlier simulator at any number of labels,
nor than random curves by the rule (at 0.0003 only, for the lumen-label set); random curves themselves help with
one label. By the rule no more than a saving of training time can be read.

**F7. Changed after numbers were seen** (answer.md, section 8, has the list of both builders): words of the answer,
display of the tables, forms of words added to the generated reading for outcomes that had none, a second
computation of my own; no number, no reading, no rule of the addendum, no training. **A slip of mine**: three
records of the harness's earlier runs that hold test-part scores were opened by a script that printed their
training time only (14:07; entry above).

**F8. Not done.** The 27 trainings that the budget rule cut (k = 1 on Giarratano; the four starts at 0.0003 at k = 1
on both tests); no second draw of a simulated set (the addendum allows no added training; cost for the coordinator:
about 18 minutes of queue per draw of one set with one training); no rate between or above the two, no longer run
at 0.0003, no other network; the planted tests were not run again and no record was trained again by me; no test
part.

**Files.** build/addendum.md; build/answer.md; build/results.md and results.json (code/fe_tables.py);
build/check.json (code/fe_check.py); build/second.json (code/fe_second.py); build/return_rows.json
(code/fe_return.py); build/summary_rows.json (code/fe_rows.py); build/runs/ (260 records); build/logs/ (the queue's
logs, the diffs of the copied code, the first builder's files as they were before I changed anything);
build/tests_out/ (the first builder's planted tests). No network, array or picture was written; no process of this
stage is left on the machine.

## 14:34 UTC: the end of this stage

- Clock: 14:34:25 UTC. Read again before returning: no note of the coordinator newer than 13:57; addendum.md unchanged
  (SHA-256 0bbb0227..., file time 07:56:09); answer.md as generated at 14:31:38 (SHA-256 d6f386166629eba4...); nothing in
  eval/weights is newer than the addendum; no file STOP or PAUSE lies in the folder; no process of this stage runs
  (the training that the process list shows belongs to eval/draws/build).
- Returned: the summary the workflow asks for (the 23 rows of return_rows.json, the reading by the rule, the
  description marked as one, the paragraph for the owner, what was changed after numbers were seen, what was not
  done), with answer.md and this log as its paths. No separate report file was written.
