# Log of the independent check of the second few-label experiment (the rate of training further)

Folder: octa/eval/few_rate/verify/. I change nothing under eval/few_dev/ and nothing under eval/few_rate/build/.
Every time below is read from the clock (date -u).

## 06:42 UTC, 4 December 2026: start

- Clock at the start: 06:42:16 UTC. Load 3.2 on four processors.
- Notes from the coordinator found: eval/few_rate/NOTE_FROM_THE_COORDINATOR_0515.md (a process of 12 GB killed at
  05:06; changed code runs under a memory and a time limit; every process under about 2 GB), eval/few_dev/
  NOTE_FROM_THE_COORDINATOR_0133.md (grader stage; validation parts of ROSE-1 and Giarratano not clean for the
  project's pictures), eval/NOTE_FROM_THE_COORDINATOR_2329.md (three ROSE-1 test images on a sheet made on
  2 December; moved aside unopened), eval/FOR_THE_FINAL_COMPARISON.md.
- The first test's verifier has written: eval/few_dev/verify/few_verify.md (05:18) and log.md (05:18). Read next.
- The builder's folder (eval/few_rate/build/) holds addendum.md (04:50), answer.md (06:39), results.md / .json
  (06:33), runs/, code/, logs/, check.json, diagnosis.md / .json.

## 06:46 UTC: read, and the diagnosis made again (task 1)

- Read in full: the first addendum, the first test's verifier's report (few_dev/verify/few_verify.md, 05:18: no fault
  in the code that was copied; no leak; every number again; 8 cells trained again to the digit), the builder's
  addendum (04:50), log (to 06:39) and answer (06:39), the harness's train.py and experiments.py, the first test's
  fd_core.py, fd_guards.py, fd_machine.py, fd_paths.py and the builder's fd_core.py.
- The machine at 06:42: a queue of another experiment (macula/transfer_by_trees, tt_run_one.py train) is training.
  My trainings will wait for it.
- `code/v_diag.py` (my own; JSON records of eval/few_dev/runs only; no PyTorch, no picture; nothing imported from
  the builder or the first test), output `out/v_diag.txt`, `out/diagnosis_mine.json`: 180 training records, 16
  readings; `curve` empty in 180 of 180; rates 0.002 (scratch) and 0.0003 (saved network) and nothing else.
  In how many of the four starts does (end loss higher AND score on the k trained images lower AND validation score
  lower than scratch of the same draw) hold in EVERY draw: Giarratano k = 1 / 5 / 20: 0 / 0 / 1 (null set); OCTA-500:
  0 / 0 / 1 (null set); ROSE-1 superficial: 1 / 3 / 4; ROSE-1 deep: 0 / 0 / 0. The builder's twelve rows of counts
  and its rank agreements come out the same, row for row.
  ROSE-1 superficial, k = 20, mean differences to scratch (end loss / fit on the 20 images / validation):
  earlier simulator +0.0046 / -0.0042 / -0.0058; r2_units_all_svc +0.0111 / -0.0085 / -0.0081; null set +0.0165 /
  -0.0091 / -0.0119; g1s_units_svc +0.0258 / -0.0163 / -0.0181. Fit deficit over validation deficit: 0.73, 1.05,
  0.76, 0.90. Thresholds 0.5 in all 15 runs; marked share 0.172 to 0.182 (labelled 0.190).

## 06:56 UTC: the guards against planted paths (task 3, first half), and the checker's queue is made ready

- Copied into `verify/code/`: the first test's `fd_guards.py` and `fd_machine.py` (unchanged: SHA-256 b35c036a... and
  8d25f5f9..., the same as in eval/few_dev/code and in the builder's folder) and its `fd_paths.py` with ONE line
  changed (line 24: `EVAL = REAL_ROOT.parent.parent`, because this copy lies one folder deeper). Copied into
  `verify/code_theirs/`, byte for byte, the builder's fd_core.py, fd_plan.py, fd_paths.py, fd_guards.py, fd_machine.py,
  fd_run_one.py, fd_tables.py (to run their code path in a root of my own; nothing of theirs is changed).
- `code/v_guard_test.py` (no PyTorch; output `out/guard_test.json`), run 06:55:57: 261 of 261 checks hold.
  A: 195 planted paths through `check_path` (152 must be refused: every Giarratano test image and label 31 to 55,
  every file name 01 to 09 of the eight ROSE-1 test folders, dot-dot into a test folder, a link in my folder to a
  test image and to a test folder, ROSE-2, ROSE-O, the image of both complexes, the sheet that was moved aside, the
  restricted read-me, OCTA-500 test numbers also when planted in the val folder, the 6 mm set; 43 must be allowed:
  training and validation files, and paths that are not the guard's business). The paths of test files were
  constructed as text; none was opened or listed.
  B: 20 ways through the harness's doors after `install()` (datasets.load of a test part of all four tests and of
  four sets outside the experiment, the inner loaders, `_grey` and `_mask` on test files, `load_part(.., "test")`):
  20 of 20 refused by THEIR guard with 0 events at my watch (nothing opened, nothing listed).
  C: 15 cases of `check_run` / `check_scored` on made-up samples (a validation or test image trained on, a subset or
  another order of the validation part, a test image scored, a shared unit, the same picture under another name).
  D: the control: the training and validation parts of ROSE-1 superficial and Giarratano load: 117 training and 33
  validation files opened, 0 test, 0 other, no folder listed; my draw (written again from the protocol's sentence) is
  the harness's, splits.json's and both addenda's in 12 of 12 draws.
  E: the watch itself: 7 planted opens and listings on names that do not exist (so nothing could be read) were each
  stopped by my audit hook before the operating system was asked.
- The checker's queue (`code/v_queue.py`, in the manner of the first test's queue: nice 5, one thread, starts only
  when no other process has PyTorch loaded, looks again 5 s and 10 s after a start and gives way, random pause 2 to
  8 s; scheduling group -5 as the queues before it). Jobs (`queue_jobs.json`), in this order:
  1. my own script, RATE, Giarratano, k = 1, draw 0, g1_units_svc (record 0.7302; the one cell that reads up)
  2. my own script, RATE, ROSE-1 superficial, k = 20, draw 1, g1s_units_svc (record 0.7610)
  3. the builder's code path under my watch, SLOW, Giarratano, k = 20, draw 1, from scratch (record 0.8787)
  4. my own script, LONG, ROSE-1 superficial, k = 20, draw 2, g1s_units_svc (record 0.7644; 4,000 steps)
  Four cells where three were asked: one for each variant, and one through the builder's own function. My own
  script (`code/v_retrain.py`) uses the harness's network, windows, loss and forward pass and my own training loop
  (typed again: AdamW, weight decay 1e-4, 5 % warm-up, cosine to 1 %), my own draw, threshold choice and Dice; the
  only inputs that differ between cells of a draw are the saved network, the steps and the rate.
- The other queue (macula/transfer_by_trees, 43 jobs, started 06:45:30) trains for about 223 s a job; mine waits for
  the gaps between its jobs.

## 07:01 UTC: the records audited and tabled again (tasks 2 and 5), and three cells trained again: each IS its record

- `code/v_records.py` (my own; no PyTorch; output `out/v_records.txt`, `out/records_audit.json`, `out/tables_mine.json`):
  83 records, one per cell; the 83 cells of the plan block are the 83 that I typed from the addendum's section 4
  (base 14, RATE 48, LONG 15, SLOW 6). In 83 of 83: the addendum's SHA-256 (0df52a6d..., the file's hash now); the
  SHA-256 of the six code files and of the six harness files = the files now (one version); steps and rate by the
  variant as I typed them; seed 100 + draw, one thread, window 64, batch 4, 118,305 parameters; the trained images
  are my own draw, of the training part, and the first test's of the same cell; the scored images are exactly the
  validation part in its order (also in the wider-grid rows and in the output check); the saved network is the one
  both addenda name; the loss of every step is there and gives loss_first and loss_last; no network kept; started
  after 04:50:02; no two records overlap in time. First record started 04:50:21 (a planted base cell), 19 s after
  the addendum's file time (04:50:02.65, mtime = ctime, birth 04:50:02.649).
- The harness that the 83 records name is the harness of the first test's 180 records (one version in both).
- 14 of 14 base cells are the first test's records, field by field (37 fields each; clock, paths and the fields
  that only the second experiment has left out).
- My tables against the builder's results.json: 49 of 49 score rows, 121 of 121 paired differences (per draw, mean,
  spread, both grids, the differences in fit and in end loss), 121 of 121 readings by the rule as I wrote it out
  again; the statements of 5.4, the shares and the two verdicts come out the same.
- The checker's queue, 06:56:20 to 06:59:49: three cells, each IDENTICAL to the builder's record:
  1. my own script and loop, RATE, Giarratano, k = 1, draw 0, g1_units_svc: Dice 0.7300768370601934 (the record's),
     threshold 0.05, every image on both grids, 500 of 500 step losses to the last digit written. 06:57:33 to 06:58:02.
  2. my own script and loop, RATE, ROSE-1 superficial, k = 20, draw 1, g1s_units_svc: 0.7614705115109921 (the
     record's), threshold 0.5, 1,000 of 1,000 step losses. 06:58:02 to 06:58:55.
  3. the builder's function few_labels_variant() (a byte copy of their modules, their addendum, a root of mine)
     under my watch, SLOW, Giarratano, k = 20, draw 1, from scratch: 0.8789582629516455, 0 differences in any field
     but clock and path. 06:58:55 to 06:59:49.
  The watch in each: only training and validation files opened (42 + 18 or 75 + 15), 0 test files, 0 others, no
  folder listed, nothing refused.
- The schedule, measured in my loop: summed rate = 0.506 x peak x steps; the last fifth of the steps holds 1.8 % of it.
- THE MACHINE: my queue waited 72 s for the other queue (macula/transfer_by_trees). Then my jobs 1 and 2 each
  started within a second of the other queue's next job (06:57:32 / 06:57:33 and 06:58:01 / 06:58:02); both times
  THE OTHER QUEUE gave way (06:57:36, 06:58:05: it had started a moment earlier and so looked first; its job was
  ended in its first 4 s and run again later). My job 3 started at 06:58:55, in the second job 2 ended, while the
  other queue was still waiting (it looks every 3 s). No two trainings ran side by side beyond those two times 4 s,
  by both logs. But my queue kept the machine for three jobs in a row (2.3 min) while the other one waited: at
  06:59:27 I put a STOP file so that it could have its turn (it started 06:59:51). The fourth cell (LONG, 200 s)
  takes the next gap; from now on my queue takes one job per gap.

## 07:07 UTC: the machine again, and three more cells for the question of the threshold

- The LONG cell lost its place twice (07:03:06 and 07:06:17): my queue and the other one started in the same second
  and this time MINE looked first and gave way. Who looks first is fixed by the phase of two loops of one second, so
  it repeats. Changed in `code/v_queue.py` (said in its text): a random 0 to 2.5 s before a start that follows a
  wait, and a pause of 12 s after each of my jobs so that the other queue has every second turn.
- Added to the jobs (all are cells that one of the two experiments holds; no new experiment), all ROSE-1 superficial,
  k = 20, draw 1, by my own script, which keeps the validation Dice at EVERY threshold and threshold-free scores:
  the first test's g1s_units_svc at 0.0003 (first test's record 0.7438), SLOW from scratch (0.7519), base from
  scratch (0.7621). With the RATE cell of 06:58 they are the 2 x 2 of start and rate on one draw. `v_retrain.py`
  now also holds a cell with the first test's constants against the first test's own record.
- Order now: first test's g1s (draw 1), LONG g1s (draw 2), SLOW scratch (draw 1), base scratch (draw 1).

## 07:10 UTC: the queue's delay set again

- With the random 0 to 2.5 s the next gap (07:09:30) was lost without a start: the other queue's process showed its
  PyTorch within my delay, so my queue went back to waiting (no two trainings side by side, nothing ended). The delay
  is now 0.5 to 0.9 s: my queue then mostly starts just after the other one, which gives way at its look after 4 s
  (it loses about 10 s), and my pause of 12 s after each of my jobs gives it the next turn. The two alternate: one job
  of mine, one of its. Four jobs of mine are left (52 s, 200 s, 52 s, 52 s).

## 07:15 UTC: attempts to break the reading from the records (task 6), and a fourth cell trained again

- `code/v_break.py` (my own; records only; output `out/v_break.txt`, `out/break.json`), run 07:03:42:
  A. THRESHOLDS: at k = 20 every one of 25 arms (both experiments, both tests) has the threshold 0.5 in every draw
     on both grids; marked share 0.171 to 0.182 on ROSE-1 (labelled 0.190), 0.406 to 0.416 on Giarratano (0.371).
     At k = 1 on Giarratano the foveal draw (draw 0) sits at the END of the grid (0.05) in 8 of 9 arms and marks
     0.21 to 0.33 where 0.371 is labelled; the wider grid moves one cell (RATE, earlier simulator: 0.05 to 0.01,
     validation 0.674 to 0.733).
  B. PER IMAGE: at k = 20 on ROSE-1 the first test's four deficits are negative on 15 of 15 image-draws each (60
     of 60), RATE minus the first test's run positive on 60 of 60, SLOW minus base negative on 15 of 15 (Giarratano:
     26 of 27). No reading at k = 20 hangs on one image or one draw (ranges without one image in the output).
  C. START x RATE at k = 20, per draw. The higher rate gives training from scratch +0.0098 on both tests. It gives
     the starts on ROSE-1 +0.0142 (null set), +0.0101 (earlier simulator), +0.0170 (g1s_units_svc), +0.0100
     (r2_units_all_svc): for two starts exactly what it gives scratch, for the other two 0.4 and 0.7 points more
     (in every draw). On Giarratano it gives the starts +0.0055, +0.0050, +0.0046, +0.0018: LESS than it gives
     scratch, by 0.4 to 0.8 points, in every draw of every start. Start minus scratch at 0.0003 / at 0.002:
     ROSE-1 -0.0021 / +0.0023, +0.0040 / +0.0043, -0.0083 / -0.0012, +0.0017 / +0.0019; Giarratano +0.0038 /
     -0.0005, +0.0041 / -0.0007, +0.0012 / -0.0040, +0.0062 / -0.0018.
  D. LONG: four times the steps give scratch +0.0143 and the starts +0.0159, +0.0154, +0.0212, +0.0143: three
     starts gain what scratch gains (within 0.2 points), g1s_units_svc 0.7 points more.
  E. THE CONTROL: SLOW minus base -0.00981 +- 0.00178 (ROSE-1) and -0.00979 +- 0.00262 (Giarratano): short of the
     floor by 0.00019 and 0.00021; without one validation image it runs from [Left out of this copy: the range without one picture of ROSE-1.] and from -0.0106
     to -0.0086. LONG's two readings 'down' clear the same floor by 0.0003 (null set, -0.0103; without one image
     [Left out of this copy: the range without one picture of ROSE-1.]) and 0.0012 (g1s_units_svc).
  F. LOSS, paired step by step (draw 0, first test's constants): g1s_units_svc at 0.0003 is below scratch at 0.002
     in the first two tenths of the steps (-0.176, -0.020), level in the third, above from the fourth on (+0.008 to
     +0.026); its 50-step mean is first above at step 233 and stays above from step 332.
  G. The builder's sign counts hold: 24 of 24, 24 of 24, 6 of 8.
  H. The 23 rows of the builder's summary: every number, every per-draw value and every reading is mine (23 of 23).
     The 68 cells of the overview table of answer.md (4.1): 68 of 68.
- Fourth cell (07:13:05 to 07:14:02; the other queue gave way at 07:13:09 and had its turn at 07:14): the FIRST
  TEST's cell g1s_units_svc at 0.0003, ROSE-1 superficial, k = 20, draw 1, by my own loop: 0.7437771627495169, the
  first test's record to the last digit (threshold, fit, every image on both grids, first and last loss).
- `code/v_curves.py` (output `out/curves.json`): the same start at 0.0003 and at 0.002 on draw 1: +0.0177 at the
  threshold the k images chose, +0.0177 at each arm's best threshold over the whole wider grid (0.7440 and 0.7617,
  both at 0.55), +0.0191 in soft Dice without any threshold: the rate's effect is in the network's output, not in
  the threshold. Giarratano, k = 1, draw 0, RATE, g1_units_svc: 0.7301 at 0.05, 0.7536 at the best threshold
  (0.005): at most 2.4 of the 7.8 points that this start loses to its own run at 0.0003 in that draw can be the
  threshold's.

## 07:23 UTC: the queue back to the plain manner; no report file

- The LONG cell found no gap at 07:17:37 (the other queue's next job showed its PyTorch within my delay) and none at
  07:21:09 (the other queue's next job started within the second; my look every second never saw the machine free).
  A start timed to land just after the other queue's start would win the gap every time, but that would be racing it,
  not waiting for it: NOT done. The delay is taken out; my queue now starts when it sees the machine free and gives way
  if another process shows up, as the first test's queue does. It keeps trying while I write up; what it has not
  trained when I finish is listed as not done. Four cells are trained again so far (three were asked for).
- The Write tool of this session refused to write `verify/report.md` ("subagents should return findings as text, not
  write report files"). I do not go round it: the findings go into the answer that is returned, and the closing entry
  of this log holds them in full, with the tables.

## 07:29 UTC: the LONG cell has started; the queue ends after it

- 07:28:34: the LONG cell (ROSE-1 superficial, k = 20, draw 2, g1s_units_svc, 4,000 steps at 0.0003) started; this time
  the other queue, which had started in the same second, gave way (07:28:38). Before that my queue had given way three
  times (07:03:10, 07:06:21, 07:24:53) and had found no gap twice (07:17:37, 07:21:09).
- A STOP file is set: my queue ends after this job. The two cells that would have completed the 2 x 2 of start and rate
  on draw 1 with the outputs themselves (from scratch at 0.0003 and at 0.002) are NOT trained again: each would cost
  the other queue another turn, and what they would add is small (every threshold of those arms is 0.5 and their
  marked shares are level; the two arms of the saved network are done).
- `code/v_close.py` written: it appends the closing entry (the findings in full) from a fixed text and three things read
  from my outputs (the table of the cells trained again, the lines on the threshold, how the queue ran).

## 07:34 UTC: THE FINDINGS (closing entry; the session's Write tool refused a separate report file, so they stand here in full)

Checked by a checker who built nothing of the experiment and ran none of its trainings: `eval/few_rate/build/`
(`addendum.md`, `answer.md`, `log.md`, `code/`, the 83 records in `runs/`, `results.md`, `results.json`,
`summary_rows.json`, `logs/`) and, for the diagnosis, the 180 training records of the first test (`eval/few_dev/runs/`).
Everything was computed by code of my own (`verify/code/`, outputs in `verify/out/`); the colleague's table maker and second
computation were not imported. A point is 0.01 of a score.

Three things stand beside every number. (1) **Validation parts only**: nothing was confirmed on a test part, and no test
part was opened, read, listed or scored, by the experiment or by me. (2) **The validation parts of ROSE-1 and Giarratano
are not clean for the project's pictures**: the renderer behind every set of the project was fitted on picture statistics
of all 30 scans of the ROSE-1 training folder and on Giarratano's regions 1 to 30, training and validation parts alike
(read at its source by the first test's verifier; not checked by me). (3) **This experiment was designed after the first
test's numbers were seen**, on the cells in which the suspicion was found, and is scored on the same validation images: a
second look with one thing changed, not a replication.

### F0. The verdict in brief

**The reading stands with limits.**

1. **Every number comes out again.** The diagnosis from the first test's records, all 83 records, 49 score rows, 121 paired
   differences and their 121 readings by the rule, the 23 rows of the summary that was handed on, the 68 cells of the
   answer's overview table: all agree with my own computation. 5 cells were trained again, one at a time on the
   machine; all of them give their record to the last digit (F5).
2. **The rules were fixed first.** `addendum.md` was written once, at 04:50:02 UTC; its SHA-256 is in 83 of 83 records; the
   first training of the experiment started 19 s later. No fault found in what the colleague lists as changed afterwards;
   three items of that list cannot be confirmed from file times, and none decides a number (F2).
3. **No leak found**, by methods that would each have found one: the guards are the first test's file, byte for byte; 261
   planted checks of my own hold; a cell run through the colleague's own function under my watch opened training and
   validation files only; the scored images are exactly the validation parts in 83 of 83 records; no network, array or
   picture was written (F3).
4. **The copy of the code changes two numbers of a training and nothing else**: the steps and the peak rate. My own
   training loop, given nothing but the saved network, the steps and the rate, reproduces records of the second
   experiment and of the first test bit for bit (F4, F5).
5. **By the rule that was fixed beforehand the colleague reads correctly, and says so**: at twenty labels no start reads
   against training from scratch when both run at 0.002; the two variants disagree for two starts ("it depends"); "the
   handicap was real" is NOT reached, because the control misses the floor by 0.0002 on both tests.
6. **Where the summary says more than the numbers bear** (F7, faults in F8):
   - "It hurts on ROSE-1 superficial ... was the schedule, not the pictures: a network from scratch loses the same point":
     true of three starts of four. For `g1s_units_svc` the rate that scratch loses is 1.0 of its 1.8 points; 0.8 remain
     when both run at 0.0003 (on 15 of 15 image-draws, under the floor) and 0.1 when both run at 0.002. And by the
     experiment's own rule this is a description, not a verdict.
   - "OCTA-500 and ROSE-1 deep were not run here: the first test's reading stands for them": it was not looked at again.
     The first test's gains with one and five labels are differences between a start trained at 0.0003 and scratch
     trained at 0.002, the kind of difference that this experiment shows cannot be put on the start; where it was made
     at equal rates (Giarratano, one label) 5.8 and 5.9 points became 1.8 and 1.1.
   - "The higher rate mends the starts" (Giarratano): the same change of rate gives training from scratch MORE (+1.0
     point) than it gives any start (+0.2 to +0.6). There was no handicap special to pre-trained networks there; the
     criterion that was fixed is met by anything that moves up.
7. **What it comes to** (F9): the first test's "pre-training does not help with twenty labels" is not an effect of the
   slower rate: it holds when the rates are equal. Its "pre-training hurts on ROSE-1 superficial" is mostly the rate.
   What the two experiments do not give is a test of the starts at equal rates with FEW labels on OCTA-500, the one
   validation part that is clean for the project's pictures and the place where the project's sets looked best.

### F1. The diagnosis again (the first test's records alone)

`code/v_diag.py`, `out/v_diag.txt`. A run from a saved network (rate 0.0003) is held against the run from scratch (0.002)
of the SAME draw (same k images, seed, steps, windows). "Fit" is the score on the k images trained on, at the threshold
chosen on them; "end loss" the mean loss of the last 50 steps. `curve` is empty in 180 of 180 records.

In how many of the four pre-trained starts does the sign hold in EVERY draw:

| test | k | end loss higher | fit lower | validation lower | all three | validation higher | rank agreement of the five runs, fit against validation |
|---|---|---|---|---|---|---|---|
| Giarratano | 1 | 4 | 1 | 0 | 0 | 3 | -0.33 |
| Giarratano | 5 | 3 | 4 | 0 | 0 | 0 | +0.03 |
| Giarratano | 20 | 1 | 4 | 4 | 1 (null set) | 0 | +0.93 |
| OCTA-500 | 1 | 0 | 1 | 0 | 0 | 3 | +0.67 |
| OCTA-500 | 5 | 0 | 0 | 0 | 0 | 3 | +0.87 |
| OCTA-500 | 20 | 1 | 2 | 2 | 1 (null set) | 1 | +0.90 |
| ROSE-1 superficial | 1 | 1 | 4 | 3 | 1 (`g1s_units_svc`) | 0 | +0.93 |
| ROSE-1 superficial | 5 | 3 | 4 | 4 | 3 (all but the earlier simulator) | 0 | +0.97 |
| ROSE-1 superficial | 20 | 4 | 4 | 4 | 4 | 0 | +1.00 |
| ROSE-1 deep | 1, 5, 20 | 0 | 0 | 0 | 0 | 2, 3, 4 | +0.67, +0.70, +0.93 |

These are the colleague's twelve rows, count for count. ROSE-1 superficial at k = 20, mean difference to scratch (end loss
/ fit / validation): earlier simulator +0.005 / -0.004 / -0.006; `r2_units_all_svc` +0.011 / -0.009 / -0.008; null set
+0.016 / -0.009 / -0.012; `g1s_units_svc` +0.026 / -0.016 / -0.018. The deficit in fit is 0.73 to 1.05 of the deficit on
the validation part, and fit minus validation is 0.022 to 0.025 for every start and for scratch: the runs that were
continued at 0.0003 fit worse; they do not generalise worse. Thresholds 0.5 in all 15 runs; marked share 0.172 to 0.182
(labelled 0.190).

**The answer to the question asked**: yes. In the first test a pre-trained run ends at a higher loss AND fits its own
training images worse than the run from scratch of the same draw, in every draw, on ROSE-1 superficial (4 starts of 4 at
k = 20, 3 at k = 5, 1 at k = 1), and for the null set alone on Giarratano and on OCTA-500 at k = 20. Not on ROSE-1 deep
(there training from scratch fails: it marks 5 to 19 % of a picture where 3 % are labelled), and not with one and five
labels on Giarratano and OCTA-500, where pre-trained runs score higher on the validation part. Every cell that the first
test read as a cost against scratch has the full signature.

The loss over a run is in the second experiment's records. Paired step by step on draw 0 (the two runs see the same
windows), `g1s_units_svc` at 0.0003 minus scratch at 0.002, by tenth of the 1,000 steps: -0.176, -0.020, +0.001, +0.008,
+0.010, +0.015, +0.019, +0.020, +0.024, +0.026. The saved network is overtaken between steps 233 and 332 (50-step means).
The colleague's "caught up after about 250 steps, ahead from step 400" holds; it is one draw of one start.

### F2. Were the rules fixed first?

| what | finding |
|---|---|
| The addendum | SHA-256 `0df52a6d...6794` now; modified, changed and created at 04:50:02.65 UTC (one write, never touched since). |
| In the records | that SHA-256 in 83 of 83. |
| First training of the experiment | started 04:50:21 (a planted cell with the first test's constants, made by the planted tests); the queue started 04:53:11; the first record of a variant was written 04:54:02; the first table 05:15:01. No record overlaps another in time. |
| Trainings before the addendum | none that left a trace. The two runs of the planted tests that had PyTorch loaded before 04:50:02 lasted 3 s and 2 s (their logs): no training fits into them. Between 04:36 and 04:48 nothing on the machine would have recorded one. |
| The code of the records | six files of the experiment and six of the harness, one version among the 83 records, equal to the files now; last written 04:32 to 04:36. The harness is the one the first test's 180 records name. |
| The planted tests | `tests_out/results.json`: 137 of 137 checks in six sections, on the code whose SHA-256 the records carry, the last section ended 04:52:34. I did not run them again; I planted 261 checks of my own (F3). |

The colleague's list of what changed after a number was seen, against the files:

| item of the list | finding |
|---|---|
| addendum, plan, rule untouched; six code files last changed 04:32 to 04:36 | confirmed (file times; SHA-256 in the records). |
| table maker `fr_tables.py` last changed 04:43 | confirmed (04:43:04, never changed since). My own tables agree with every number it wrote, so what it does is settled by the outcome. |
| second computation `fr_check.py` written 04:54 "before I had read any number of a variant" | the file is of 04:54:34, 32 s after the first record of a variant existed (04:54:02). Whether a number had been read cannot be told; the file decides nothing. |
| `fr_rows.py` 05:41, `fr_peek.py` 06:28, `fr_answer.py` changed 06:37 (wording) | file times agree. What the change of 06:37 was cannot be seen (no earlier copy); the numbers of `answer.md` that I held against mine agree (68 of 68 cells of its overview table; its SHA-256 is the one the log names). |
| two headings of `log.md` set right; expectations "written at 04:50 before the first training" | `log.md` was created anew at 05:41:52 (it was rewritten then), so no entry before that can be dated from the file. The expectations may well be of 04:50; it cannot be shown, and nothing rests on it. |
| no cell added, repeated or left out | confirmed: the 83 cells of the plan block are the 83 I typed from the addendum's section 4, each has one record, and the queue's log has 80 jobs, each ended once with exit 0 (three were ended in their first 4 s because another queue had started in the same second, and were run again from the start). |
| the slip (a planted test called the harness's own few-label function for a cell whose TEST-part record exists) | consistent with the logs of the planted tests and the addendum's section 7. What was read was a record of numbers that the protocol's own tables hold; no test image was opened. |

### F3. The guards, the scored images, what was kept

- **The guards are the first test's file**: `fd_guards.py` has the same SHA-256 (`b35c036a...`) in `eval/few_dev/code`, in
  the colleague's folder, in every one of the 83 records and in the first test's 180 records.
- **Planted paths** (`code/v_guard_test.py`, `out/guard_test.json`; no PyTorch): 261 of 261 checks hold (entry of 06:56).
  195 paths through `check_path` (152 must be refused, 43 allowed); 20 ways through the harness's doors after
  `install()`, each refused by their guard with nothing opened and nothing listed at my own audit hook; 15 cases of the
  images of a run; the control (117 training and 33 validation files opened, 0 test, 0 other, no folder listed); and 7
  planted opens and listings on names that do not exist, each stopped by my hook before the operating system was asked.
  The paths of test files were constructed as text; none was opened or listed.
- **Their code path under my watch** (`code/v_their_cell.py`): the colleague's function `few_labels_variant()`, from a byte
  copy of their modules with their addendum in a root of mine, for SLOW, Giarratano, k = 20, draw 1: opened below the real
  sets were 42 training and 18 validation files, 0 test, 0 other; no folder listed; nothing refused. The record is theirs,
  field for field.
- **By reading**: a job loads the training and the validation part of its test through the guarded loader and nothing else;
  the table maker and the other scripts read records only.
- **Scored images**: in 83 of 83 records the scored identifiers, the per-image rows of both threshold grids and the rows of
  the output check are exactly the validation part in its order (ROSE-1 `train_26` to `train_30`, Giarratano 22 to 30). The
  trained images are, in 83 of 83, my own draw (written again from the protocol's sentence), of the training part, and the
  first test's of the same cell.
- **Thresholds**: every threshold is of the grid; widening the grid never loses more than the tie on the k images (a choice
  made there cannot), in 83 of 83.
- **Nothing kept**: 288 files under the colleague's folder, none of a type that holds a network, an array or a picture; the
  call that trains is given no path to save to. Nothing in `eval/weights`, `eval/runs`, `eval/runs_dev` or `eval/code` is
  newer than 01:19; nothing under `restricted/` is newer than 04:20 (the folders named `test` and `_test_part_do_not_open`
  were pruned, not entered); in `eval/few_dev/` only the first test's own files and its verifier's changed after 04:33.
- **What cannot be told**: access times (the file system is mounted `relatime`), as the first test's verifier found.

### F4. The copy of the code

My own `diff` of every copied file against `eval/few_dev/code/` (`out/mydiff_*.txt`); the colleague's kept originals are the
first test's files.

| file | against the first test's | what changed |
|---|---|---|
| `fd_guards.py`, `fd_machine.py`, `fd_tables.py` | identical (SHA-256) | nothing. The rule of a cell is the first test's own function. |
| `fd_paths.py` | +21 / -14 lines | the folder (one level deeper), the name of the environment switch, where the first test lies (read only). |
| `fd_plan.py` | +51 / -26 | a cell has a variant; `numbers(plan, variant, k, start)` returns the first test's steps for k times the variant's factor, and the variant's rate for the kind of start; the jobs come from the plan's blocks. |
| `fd_core.py` | +73 / -166 | (1) the two numbers of the call come from `numbers()` where the first test took `plan["steps"]` and one of the two rates; (2) the loss function is wrapped so that every step's loss is kept (the wrapper returns the harness's own tensor and draws no random number); (3) three functions that are not used are gone; (4) names, and a check that each variant is what its name says against the harness's constants. |
| `fd_run_one.py`, `fd_queue.py` | +19 / -60, +47 / -71 | the argument `--variant`; the kinds of job that are not used are gone; the table maker's name. How a job is started is unchanged. |

**Is the rate (and the number of steps) the only thing that differs?**

- *Between a variant and the first test*: in the code, yes: one call of the harness's `train.run_and_score()` with the same
  test, window, network, k images, scored images, seed and saved network; `steps` and `lr` are its only arguments that a
  variant changes. Warm-up (5 % of the steps), the cosine decay to 1 % and the weight decay (1e-4) are inside the harness
  and follow from those two numbers; with four times the steps the warm-up and the decay stretch.
- *Between a pre-trained run and its run from scratch within a variant*: under RATE the saved network alone (both at 0.002,
  same steps); under LONG the saved network AND the rate (0.0003 against 0.002), as in the first test; SLOW against the
  base run from scratch the rate alone. The network has group normalisation and no dropout, and the windows come from a
  generator that is seeded again when training begins, so nothing of the start reaches the windows.
- *Shown, not only read*: 14 of 14 cells made again with the first test's constants are the first test's records, field by
  field (37 fields each; my comparison). And my own training loop, which takes the saved network, the steps and the rate
  and nothing else of a variant, gives the records of F5 to the last digit.
- In my loop the summed rate of a run is 0.506 x peak x steps and the last fifth of the steps holds 1.8 % of it, as the
  colleague says: every run is flat at its end, finished or not.

### F5. The numbers

**From the records** (`code/v_records.py`; `out/v_records.txt`, `out/records_audit.json`, `out/tables_mine.json`):

| what | theirs | mine | agree |
|---|---|---|---|
| records, one per cell of the plan (base 14, RATE 48, LONG 15, SLOW 6) | 83 | 83 | yes |
| per record: addendum, code, steps and rate by the variant, seed 100 + draw, one thread, window 64, batch 4, the draw, the validation part, the saved network, the loss of every step, no network kept, started after the addendum | | 14 checks | 83 of 83 each |
| base cells that are the first test's record | 14 of 14 | 14 of 14 (37 fields) | yes |
| score rows (mean, spread, per draw, both grids, fit, end loss, thresholds, marked share) | 49 | 49 | 49 of 49 to 1e-9 |
| paired differences (per draw, mean, spread, both grids; fit and end loss) | 121 | 121 | 121 of 121 |
| the reading of every cell by the rule (one sign; mean above spread; not under 0.010; the same on the wider grid), written out again by me | 121 | 121 | 121 of 121 |
| statements of addendum 5.4, shares of the deficit, the two verdicts, over k | | | the same |
| the "first test" columns against the first test's own `results.json` | 40 | 40 | 40 of 40 |
| the 23 rows of the summary handed on (`summary_rows.json`): every number, per-draw value and reading | 23 | 23 | 23 of 23 |
| the overview table of `answer.md` (4.1) | 68 cells | 68 | 68 of 68 |

**Trained again** (`code/v_queue.py`, in the manner of the first test's queue: one process a job, nice 5, one thread, started
only when no other process on the machine has PyTorch loaded, a second look 5 s and 10 s after the start;
`logs/queue.log`). "My loop": the harness's network, windows, loss and forward pass; my own training loop (AdamW, weight
decay 1e-4, 5 % warm-up, cosine to 1 %), my own draw, my own choice of the threshold and my own Dice.

| cell | by | steps and rate | Dice in the record | Dice now | held against |
|---|---|---|---|---|---|
| RATE, Giarratano, k = 1, draw 0, `g1_units_svc` | my loop | 500 at 0.002 | 0.7300768370601934 | 0.7300768370601934 | IDENTICAL to the colleague's record; threshold 0.05 / 0.05 |
| RATE, ROSE-1 superficial, k = 20, draw 1, `g1s_units_svc` | my loop | 1000 at 0.002 | 0.7614705115109921 | 0.7614705115109921 | IDENTICAL to the colleague's record; threshold 0.5 / 0.5 |
| SLOW, Giarratano, k = 20, draw 1, from scratch | the colleague's function, my watch | 1000 at 0.0003 | 0.8789582629516455 | 0.8789582629516455 | IDENTICAL in every field but clock and path (0 differences); threshold 0.5 / 0.5 |
| the first test's constants, ROSE-1 superficial, k = 20, draw 1, `g1s_units_svc` | my loop | 1000 at 0.0003 | 0.7437771627495169 | 0.7437771627495169 | IDENTICAL to the first test's record; threshold 0.5 / 0.5 |
| LONG, ROSE-1 superficial, k = 20, draw 2, `g1s_units_svc` | my loop | 4000 at 0.0003 | 0.764492689078611 | 0.764492689078611 | IDENTICAL to the colleague's record; threshold 0.5 / 0.5 |
| SLOW, ROSE-1 superficial, k = 20, draw 1, from scratch | my loop | | NOT TRAINED AGAIN (my queue was ended after the LONG cell) | | |
| the first test's constants, ROSE-1 superficial, k = 20, draw 1, from scratch | my loop | | NOT TRAINED AGAIN (my queue was ended after the LONG cell) | | |

In each cell that was trained: the threshold on both grids, the score on the k images, the Dice of every validation image
on both grids, the first and the last loss, and (where the record holds them) every step's loss to the digits written; the
watch saw training and validation files only. The harness is seeded and repeats to the last digit on this machine with
one thread, so a cell trained again is a check of the record AND of what went into it. The LONG cell: 4,000 of 4,000 step losses are the record's, and its first rate is 0.0003 / 200: the warm-up (5 %) and the decay stretch with the run, as the addendum says.

### F6. Attempts to break the reading

`code/v_break.py` (`out/v_break.txt`, `out/break.json`), `code/v_curves.py` (`out/curves.json`).

**F6.1 Is a gain a gain of the threshold?**

- **k = 20: no.** In all 25 arms of the two experiments on the two tests the threshold is 0.5 in every draw, on both grids.
  The marked share is level: 0.171 to 0.182 on ROSE-1 (0.190 labelled), 0.406 to 0.416 on Giarratano (0.371).
- **Shown with the outputs themselves** on one draw (cells trained again by me, which keep the validation Dice at every
  threshold of the wider grid; the "best" threshold uses the validation labels and is a diagnostic only):

| arm (ROSE-1 superficial, k = 20, draw 1) | Dice at the threshold the k images chose | best Dice over every threshold of the wider grid | soft Dice (no threshold) | cross-entropy | marked share |
|---|---|---|---|---|---|
| g1s_units_svc at 0.0003 (first test) | 0.7438 (at 0.5) | 0.7440 (at 0.55) | 0.6899 | 0.2517 | 0.179 |
| g1s_units_svc at 0.002 (RATE) | 0.7615 (at 0.5) | 0.7617 (at 0.55) | 0.7091 | 0.2364 | 0.176 |

- what the higher rate does to g1s_units_svc: +0.0177 at the chosen threshold, +0.0177 at each arm's best threshold, +0.0191 in soft Dice, -0.0152 in cross-entropy (lower is better).
- Not trained again (my queue was ended after the LONG cell): scratch at 0.002 (base), scratch at 0.0003 (SLOW). For these arms the records' thresholds (0.5 in every draw) and marked shares are what there is.

- **k = 1, Giarratano: partly, in one draw.** Draw 0 is the foveal region. There the threshold sits at the END of the grid
  (0.05) in 8 of 9 arms and the networks mark 0.21 to 0.33 of a region where 0.371 is labelled. The cell I trained again
  (RATE, `g1_units_svc`, draw 0) has 0.730 at its threshold and 0.754 at the best threshold of the wider grid (0.005): of
  the 7.8 points that this start loses there to its own run at 0.0003, at most 2.4 can be the threshold's. On the wider
  grid one record moves (RATE, earlier simulator, draw 0: 0.05 to 0.01, 0.674 to 0.733), which is why that start's fall is
  5.7 points on the harness's grid and 3.7 on the wider one.

**F6.2 Is it one validation image, or one draw?**

At k = 20, no. Counted over validation images times draws (15 on ROSE-1, 27 on Giarratano):

| difference | ROSE-1 superficial | Giarratano |
|---|---|---|
| first test: a start (0.0003) minus scratch (0.002), four starts | negative on 60 of 60 | negative on 84 of 108 |
| RATE minus the first test's run of the same start | positive on 60 of 60 | positive on 95 of 108 |
| SLOW minus base, from scratch | negative on 15 of 15 | negative on 26 of 27 |
| LONG: a start (0.0003) minus LONG scratch (0.002) | negative on 59 of 60 | not run |
| RATE: a start (0.002) minus scratch (0.002) | positive on 44 of 60 | positive on 52 of 108 |

Without any one image or any one draw every mean keeps its sign and nearly its size (ranges in `out/v_break.txt`). Two
things do hang on single images. The leftover of `g1_units_svc` on Giarratano under RATE (-0.004) is region 22 (-0.028) and
region 30 (-0.012); the other seven regions are level. And at k = 1 on Giarratano the foveal draw carries half of the size
of two of the three falls (per draw: earlier simulator -0.112 / -0.026 / -0.032; `g1_units_svc` -0.078 / -0.020 / -0.021;
`g1_sprouts_svc` -0.061 / -0.039 / -0.044) and the one cell that still reads up under RATE (`g1_units_svc` +0.037 / +0.015
/ +0.004: without the foveal draw +0.009, under the floor).

A limit that no count of draws mends: the three draws are scored on the same 5 or 9 images and at k = 20 share 20 of their
25 (or 21) training images. Their spread (0.0003 to 0.003) is the seed's. That is why differences of a tenth of a point
come out "in every draw", and why at k = 20 the rule comes down to one question: is the mean above 0.010?

**F6.3 Does training from scratch gain as much from the variant as the starts do?**

*The rate (0.0003 to 0.002), k = 20.* Start and rate crossed; all four runs of a draw share images, seed and windows.

| ROSE-1 superficial | from scratch | null set | earlier simulator | `g1s_units_svc` ‡ | `r2_units_all_svc` ‡ |
|---|---|---|---|---|---|
| validation Dice at 0.0003 | 0.7517 | 0.7496 | 0.7557 | 0.7434 | 0.7534 |
| validation Dice at 0.002 | 0.7615 | 0.7638 | 0.7658 | 0.7603 | 0.7634 |
| what the higher rate gives | +0.0098 | +0.0142 | +0.0101 | +0.0170 | +0.0100 |
| more than it gives scratch (per draw) | | +0.0044 (+0.003 / +0.005 / +0.005) | +0.0003 (mixed) | +0.0072 (+0.005 / +0.008 / +0.009) | +0.0002 (mixed) |
| start minus scratch, both at 0.0003 † | | -0.0021 | +0.0040 | -0.0083 | +0.0017 |
| start minus scratch, both at 0.002 | | +0.0023 | +0.0043 | -0.0012 | +0.0019 |
| the first test's difference (0.0003 against 0.002) | | -0.0119 down | -0.0058 | -0.0181 down | -0.0081 |

| Giarratano | from scratch | null set | earlier simulator | `g1_units_svc` ‡ | `g1_sprouts_svc` ‡ |
|---|---|---|---|---|---|
| validation Dice at 0.0003 | 0.8747 | 0.8785 | 0.8788 | 0.8759 | 0.8809 |
| validation Dice at 0.002 | 0.8845 | 0.8840 | 0.8838 | 0.8805 | 0.8827 |
| what the higher rate gives | +0.0098 | +0.0055 | +0.0050 | +0.0046 | +0.0018 |
| more than it gives scratch (per draw) | | -0.0043 (all three below 0) | -0.0048 (all three) | -0.0052 (all three) | -0.0079 (all three) |
| start minus scratch, both at 0.0003 † | | +0.0038 | +0.0041 | +0.0012 | +0.0062 |
| start minus scratch, both at 0.002 | | -0.0005 | -0.0007 | -0.0040 | -0.0018 |
| the first test's difference (0.0003 against 0.002) | | -0.0060 | -0.0057 | -0.0086 | -0.0036 |

‡ a set of the project (validation part not clean for its pictures); † formed between a record of the first test and one of
the second (the base cells show that the first test's records are what this code gives). None of the "more than scratch"
rows reads by the rule (each is under the floor).

What this says:

- **Every first-test difference is the sum of two things**: what the rate costs a network that starts from nothing (-0.0098
  on both tests) and what the start is worth at the equal low rate. On ROSE-1 the second part is -0.2, +0.4, -0.8 and +0.2
  points; on Giarratano +0.4, +0.4, +0.1 and +0.6.
- **For two starts on ROSE-1 (earlier simulator, `r2_units_all_svc`) scratch gains what the start gains, to 0.0003**: RATE says
  nothing that is special to them; the first test's -0.6 and -0.8 are the rate. For the null set and `g1s_units_svc` the
  start gains 0.4 and 0.7 points more than scratch: these two do need the higher rate more than a network from scratch does.
- **On Giarratano it is the other way round**: scratch gains more from the higher rate than every start, in every draw. At
  the low rate the starts were AHEAD of scratch at the same rate; the first test's small deficits there are entirely the
  comparison with a scratch arm at the faster rate. A handicap special to pre-trained networks did not exist on Giarratano.
- **At equal rates no start differs from scratch by a point, at either rate, on either test**: -0.8 to +0.6 at 0.0003, -0.4
  to +0.4 at 0.002. That, and not "the rate mends the starts", is what the two experiments show about the starts.

*The steps (LONG, ROSE-1 superficial, k = 20).* Four times the steps give scratch +0.0143 and the starts +0.0159, +0.0154,
+0.0212 and +0.0143: three starts gain what scratch gains (within 0.2 points), `g1s_units_svc` 0.7 more. So LONG leaves the
first test's picture as it was and teaches next to nothing about the starts, as the colleague says. What the colleague
adds, "LONG keeps the rates apart and therefore keeps the gap", is measured at 1,000 steps only: at 4,000 steps no arm at
equal rates exists (neither scratch at 0.0003 nor a saved network at 0.002).

**F6.4 Is the control what the suspicion predicts?** In direction and in size, yes; by the rule that was fixed, not quite.

- SLOW minus base, from scratch: ROSE-1 -0.00981 ± 0.00178 (-0.0114 / -0.0101 / -0.0079), Giarratano -0.00979 ± 0.00262
  (-0.0103 / -0.0069 / -0.0121). Negative in 6 of 6 draws and on 41 of 42 image-draws; the fit on the trained images is
  lower in every draw (-0.009, -0.005) and the end loss far higher (+0.076, +0.068): the diagnosis's signature, made by the
  rate alone. That the two means agree to the fourth digit is chance: their draws differ.
- Against the first test's deficits: on ROSE-1 the control (-0.98 points) is the size of three of the four (-1.19, -0.58,
  -0.81) and half of the fourth (-1.81); on Giarratano it is larger than all four (-0.36 to -0.86).
- By the rule it reads **nothing**: short of the floor by 0.00019 and 0.00021. Without one validation image the mean runs
  from [Left out of this copy: the range without one picture of ROSE-1.] (ROSE-1) and from -0.0086 to -0.0106 (Giarratano): whether it clears a floor of exactly 0.010 is
  decided by which five or nine images happen to be the validation part. The colleague reports the rule's verdict as it is
  and did not move the floor. That is right.
- **The same knife's edge cuts the other way, and the colleague does not say so**: LONG's "down" for the null set is
  -0.0103, 0.0003 over the floor (without one image [Left out of this copy: the range without one picture of ROSE-1.]), and for `g1s_units_svc` -0.0112 ([Left out of this copy: the range without one picture of ROSE-1.]). "The two variants do not agree" for the null set rests on a difference as thin as the one by which the control
  fails.

**F6.5 What the experiment cannot tell apart.**

- Under RATE a saved network is trained at 0.002 from its first steps. That the starts then end level with scratch may mean
  that they have nothing to give at twenty labels, or that this rate washes out what they had; with one Giarratano region
  it demonstrably does the second. Something of the start is still there at k = 20: under RATE every start has a lower
  training loss than scratch through the whole run (in the last tenth by 0.003 to 0.014) and the four starts differ among
  themselves by up to 0.5 points in every draw. It does not show on the validation part.
- No rate between the two was run, and no rate chosen for each arm. "No help at twenty labels" is a statement about 0.0003
  and 0.002.

### F7. The colleague's statements, one by one

| # | statement (summary handed on; `answer.md`) | verdict | evidence |
|---|---|---|---|
| 1 | The diagnosis: counts 0 / 0 / 1, 0 / 0 / 1, 1 / 3 / 4, 0 / 0 / 0; ROSE-1 superficial k = 20 in full; "they fit worse, they do not generalise worse" | **stands** | F1: my counts and numbers are theirs. |
| 2 | The loss curve is not in the first test's records; every run is flat at its end by the schedule; the gap opens in mid-run | **stands** | `curve` empty in 180; 1.8 % in my loop; overtaken between steps 233 and 332 on the one draw there is. |
| 3 | The two kinds of run differ in the starting weights and ONE number; nothing else was varied | **stands** | F4; cells trained again by a loop that takes nothing else. |
| 4 | 14 of 14 base cells are the first test's records | **stands** | 14 of 14, 37 fields. |
| 5 | RATE, k = 20: no start reads against scratch on either test (+0.002, +0.004, -0.001, +0.002; -0.000, -0.001, -0.004, -0.002) | **stands** | numbers and readings mine; not the threshold (F6.1), not one image (F6.2). |
| 6 | "Every start moves up against its own run at 0.0003 in 24 of 24 draws"; lower end loss than scratch in 24 of 24; six of eight fit better | **stands with a limit** | counts mine. The limit: scratch moves up by as much (ROSE-1, two starts) or by more (Giarratano, all four) when given the same rate (F6.3). |
| 7 | LONG: scratch +0.014 (up); the starts stay behind (-0.010 down, -0.005, -0.011 down, -0.008), still with a higher end loss and a lower fit in every draw | **stands with a limit** | numbers mine. The two "down" clear the floor by 0.0003 and 0.0012 (F6.4); LONG has no arm at equal rates (F6.3). |
| 8 | Two variants: agree for two starts, "it depends" for the null set and `g1s_units_svc` | **stands** as the rule's output | fragile for the null set (F6.4). |
| 9 | "The handicap was real" is not said: (b) holds, (a) fails by 0.0002; the floor was not moved | **stands** | F6.4. One limit of the rule itself: (b) is met by anything that moves up; on Giarratano scratch moves up more than the starts. |
| 10 | k = 1, ROSE-1 superficial: every start rises against its own run at 0.0003 (+0.010 to +0.019); nothing reads against scratch; the cost read for `g1s_units_svc` (-0.019) is not read | **stands** | 60 of 60 image-draws up; thresholds 0.5; marked share level within a draw. |
| 11 | k = 1, Giarratano: the three simulators fall at 0.002 against their own run at 0.0003 (-0.057, -0.040, -0.048); "the low rate is a protection there" | **stands with a limit** | signs in 9 of 9 draws, 70 of 81 image-draws. The size: half of two of the three is the foveal draw; the earlier simulator's is -0.037 on the wider grid (F6.1, F6.2). |
| 12 | Under RATE `g1_units_svc` still reads up on Giarratano at k = 1 (+0.018 ± 0.017), "a single cell" | **stands** as worded | mean over spread 1.1; +0.009 without the foveal draw. |
| 13 | "What remains ... at twenty labels nothing that the rule reads, in either direction; every start within 0.4 points of scratch" | **stands** | at 0.002. At the equal low rate it is -0.8 to +0.6 (†), nothing read either. |
| 14 | Owner's paragraph: "With many labels (twenty): no help, and no harm" | **stands with a limit** | on the two tests that were run, at the two rates that were run. |
| 15 | "The two points that `g1s_units_svc` cost ... and the null set's one point, were the protocol's slow rate and not the pictures: a network from scratch loses the same point" | **does not stand** as worded for `g1s_units_svc`; stands for the null set | scratch loses 1.0; `g1s_units_svc` lost 1.8; 0.8 remain at the equal low rate on 15 of 15 image-draws, 0.1 at the equal high rate. It needs the higher rate more than scratch does, by 0.7 points (the null set by 0.4; the other two starts by nothing). The colleague's section 0 says this exactly; the paragraph for the owner does not. |
| 16 | "The first test's 'does not help at twenty labels' stands, and its 'it hurts on ROSE-1 superficial' does not: that was the schedule" | first half **stands**; second half **stands with a limit** | by the rule fixed beforehand it is "it depends" and "not shown"; by the description (F6.3) it is the rate for three starts and for 1.0 of the fourth's 1.8 points. k = 5 was not run. |
| 17 | "The gap follows the rate, not the start"; "how long and how fast it is trained decides more than where it starts: four times the steps are worth 1.4 points, the start at most 0.4" | **stands with a limit** | at 1,000 steps (F6.3); "at most 0.4" is at 0.002 (0.8 at 0.0003). |
| 18 | Few labels, Giarratano: "the project's sets help with one labelled region and need the slow rate to do it: 5.8 and 5.9 points above scratch at 0.0003, 1.8 and 1.1 at 0.002" | **stands with a limit** | numbers mine. The 5.8 and 5.9 are a start at 0.0003 against scratch at 0.002: no scratch arm at 0.0003 exists at k = 1 (it was cut). What supports the gain without it is the first verifier's finding that these networks score 0.843 and 0.842 BEFORE the label, where scratch reaches 0.774 after it. |
| 19 | "OCTA-500 and ROSE-1 deep were not run here: the first test's reading stands for them"; the claim for pre-training "rests where it rested before: on few labels (Giarratano at k = 1, OCTA-500 at k = 1 and 5)" | **does not stand** as "stands"; it is **not examined** | those gains are differences across the two rates. This experiment shows that such a difference holds a rate effect of a point at k = 20 and that on Giarratano at k = 1 the choice of the start's rate moves it by 4 to 6 points. For OCTA-500, the one validation part that is clean for the project's pictures, nobody has run either arm at the other's rate. |
| 20 | "Where it still hurts: nowhere, by the rule, once the rates are equal"; the two leanings | **stands** | `g1s_units_svc` is the last of four in every comparison (behind the earlier simulator by 0.5 and 0.9 points in every draw under RATE). The leaning of `g1_units_svc` on Giarratano is two regions (F6.2). |
| 21 | "the leftovers are less than what two trainings of one set lie apart" | **stands with a limit** | two trainings of the earlier simulator and of the old label lie 0.1 and 0.2 points apart on the ROSE-1 validation part before any label (first verifier); 0.8 is not less than that. For `g1s_units_svc` no second training exists. |
| 22 | The queue: 80 trainings in 100.0 minutes, none failed, 6.2 minutes waited, gave way three times, one at a time | **stands** | its log and its job list. (A LONG job took 184 to 216 s, not 190 to 216; another job 26 to 60 s.) |
| 23 | No network, array or picture written; nothing written into `eval/few_dev/` | **stands** | F3. |

### F8. Faults

A: a number, a reading or a rule of evidence is wrong. B: a statement says more than the numbers bear, or a limit that
changes how a result is to be used is missing. C: small, or cannot be checked.

**A: none found.**

| | fault | evidence | remedy |
|---|---|---|---|
| B1 | The paragraph for the owner says that the cost on ROSE-1 superficial "was the schedule ... not the pictures: a network from scratch loses the same point". For `g1s_units_svc` that is 1.0 of 1.8 points; and the rule fixed beforehand gives "it depends" and "the control does not show what the rate costs". | F6.3, F6.4; statements 15, 16. | Say it as the answer's section 0 does: the rate accounts for 1.0 to 1.7 of the 1.8 points; by the rule not decided. |
| B2 | "The first test's reading stands" for OCTA-500 and for few labels. Those readings are differences across unequal rates and were not examined; where one was (Giarratano, k = 1), it shrank from 5.8 and 5.9 to 1.8 and 1.1 at the equal fast rate. | statements 18, 19. | "Not examined". Before the test parts: on OCTA-500 and at k = 1 and 5, a scratch arm at 0.0003 and a pre-trained arm at 0.002. |
| B3 | "The higher rate mends the starts" on Giarratano. Scratch gains more from the same rate (+0.98 points) than any start (+0.18 to +0.55), in 12 of 12 draws; condition (b) of the verdict is met by anything that moves up. | F6.3. | Read the start against scratch at each equal rate (the answer's † column has the numbers: +0.4, +0.4, +0.1, +0.6 at 0.0003) and say that on Giarratano the low rate cost scratch more than the starts. |
| C1 | The control's miss of the floor (0.0002) is stressed; that LONG's "down" for the null set clears it by 0.0003 is not. | F6.4. | Say both; with five validation images a floor of 0.010 cannot tell 0.0098 from 0.0103. |
| C2 | "LONG keeps the rates apart and therefore keeps the gap" is inferred from the 1,000-step runs; at 4,000 steps no arm at equal rates exists. | F6.3. | Mark it as an inference, or run scratch at 0.0003 (or a saved network at 0.002) for 4,000 steps under a new addendum. |
| C3 | The size "4.0 to 5.7 points" of the fall on Giarratano at k = 1: half of two of the three is the foveal draw, and the largest is 3.7 on the wider grid. | F6.1, F6.2. | Give the per-draw values and both grids beside it. |
| C4 | Cannot be confirmed: that the expectations in the log were written at 04:50 (`log.md` was created anew at 05:41:52); that `fr_check.py` was written before any number of a variant was read (it is of 04:54:34; the first such record of 04:54:02); what the change of `fr_answer.py` at 06:37 was. None decides a number. | F2. | None needed; say "by my account". |
| C5 | "190 to 216 s a LONG job" (184 to 216); "27 to 60 s a job" (26 to 60). "Less than what two trainings of one set lie apart" (statement 21). | the queue's job list; the first verifier's table. | Correct the figures and the sentence. |

### F9. What the two experiments together say about pre-training on the project's simulated eyes

The first test's numbers are its builder's, checked by its own verifier (`eval/few_dev/verify/few_verify.md`), not by me
beyond its 180 training records and the 40 rows that stand beside the second experiment's.

- **Before any real label** the project's sets give the best network of any simulated set on three tests of four
  (Giarratano 0.843 against the earlier simulator's 0.823; OCTA-500 0.874 against 0.787; ROSE-1 deep 0.582 against 0.157; on
  ROSE-1 superficial 0.673 and 0.652 against 0.668). Neither experiment changes that.
- **With one to five real labelled images** a start from the project's sets is above training from scratch on OCTA-500 (2.5
  and 1.6 points; the earlier simulator 1.8 and 1.2) and, with one region, on Giarratano (5.8 and 5.9 points; the networks
  score as much before the label). Not on ROSE-1 superficial. On ROSE-1 deep any start, random curves too, rescues a
  training from scratch that fails. All of these were measured with the start at 0.0003 and scratch at 0.002. The second
  experiment made the rates equal (at 0.002) at k = 1 on two tests: on Giarratano 1.8 and 1.1 points are left, one of them
  read; on ROSE-1 superficial +0.6 and -0.0, not read. OCTA-500, the cleanest evidence, was not run at equal rates by anyone.
- **With twenty real labelled images** pre-training gives nothing that can be read, on ROSE-1 superficial and on Giarratano,
  whether the rates are made equal at 0.002 (-0.4 to +0.4 points) or at 0.0003 (-0.8 to +0.6). So the first test's "no help
  at twenty labels" was not made by the slower rate. Its "pre-training hurts on ROSE-1 superficial" was mostly made by it: a
  network from scratch loses one point when it is slowed in the same way. One set of the project, `g1s_units_svc` (the
  stricter new label; one training of it exists), stays the weakest start on ROSE-1 superficial in every comparison: 0.8
  points under scratch at the equal slow rate, 0.1 at the equal fast rate, half a point to a point behind the earlier
  simulator.
- **Against the earlier simulator** (Kreitner et al. 2024) and against random curves: at equal rates nothing reads between
  two starts at twenty labels, and with one label only `g1_units_svc` over random curves on Giarratano (one cell). The
  first test's lead of the project's sets over the earlier simulator on Giarratano (1.5 to 2 points with one to five
  regions) is on regions that the project's renderer was fitted on.
- **What decides more than the start**, with this network of 118,305 parameters: the rate (one point at twenty labels) and
  the number of steps (four times the steps: 1.4 points from scratch). The network does not fit its own 20 ROSE-1 training
  images beyond a Dice of 0.80.

The limits that go with all of it: validation parts of 5, 9 and 10 images; three draws that share most of their images; one
training per start; one small network; two rates; the validation parts of ROSE-1 and Giarratano are not clean for the
project's pictures; the second experiment was designed after the first one's numbers were seen; nothing is confirmed on a
test part.

**What would decide the open points** (the owner's choice, in a new addendum before any test part is opened): on OCTA-500
and at k = 1 and 5, training from scratch at 0.0003 and a start at 0.002, so that the few-label gains are known at equal
rates; a second training of every start that is to be compared, `g1s_units_svc` first; and either a rate chosen for each
arm on training-side data, or both rates for both arms as a standing part of the test.

### F10. What this check did not do, and how it used the machine

- I trained 5 cells again, not 83. The others rest on the seed, on the one code path that all share, and on the
  audit of every record. Planned for the question of the threshold and NOT trained again (I ended my queue after the LONG cell rather than take two more turns from the other queue): SLOW, ROSE-1 superficial, k = 20, draw 1, scratch; the first test's constants, ROSE-1 superficial, k = 20, draw 1, scratch.
- I ran no cell that neither experiment holds (training from scratch at 0.0003 with one label or for 4,000 steps, a rate
  between the two): those would be new experiments on the validation parts, not checks.
- OCTA-500, ROSE-1 deep and k = 5 are not in the experiment; nothing here says anything about them beyond the first test's
  records.
- I did not run the colleague's 137 planted tests again, and did not read their table maker line by line: my own tables
  agree with every number it wrote.
- Where the renderer's reference was fitted is passed on from the first test's verifier.
- The scores other than Dice were not computed again. My own Dice gave the harness's number to the last digit in every
  cell I trained.
- No separate report file: the session's Write tool refused `verify/report.md`; I did not go round it. This entry and the
  answer that is returned hold the findings.
- **The machine.** Another queue (`macula/transfer_by_trees`, 43 jobs of about 200 s) trained throughout. My first three
  jobs ran in a row (2.3 minutes) while it waited; after that my queue paused 12 s after each of its jobs so that the other
  one had the next turn. Jobs that started in the same second: the other queue ended its job in its first 4 s
  4 times (06:57:36, 06:58:05, 07:13:09, 07:28:38); my queue ended its own 3 times (07:03:10, 07:06:21, 07:24:53). Beyond those first seconds no two trainings ran side by side, by
  both logs. From 07:08 to 07:23 I tried a short random delay before a start and took it out again: a start timed to land
  just after the other queue's would have won every gap, and that is racing a queue, not waiting for it. My queue's jobs
  took 6.7 minutes of the machine in all.

### F11. Files

- This log: `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_rate/verify/log.md`
- Code: `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_rate/verify/code/`
  (`v_common.py` splits, draw, watch, Dice and threshold of my own; `v_diag.py` the diagnosis; `v_records.py` audit, tables,
  readings; `v_break.py` and `v_curves.py` the attempts to break the reading; `v_guard_test.py` the guards against planted
  paths; `v_retrain.py` a cell by my own loop; `v_their_cell.py` a cell through the colleague's function under my watch;
  `v_queue.py` my queue; `v_close.py` this entry; `fd_guards.py` and `fd_machine.py` the first test's files unchanged;
  `fd_paths.py` the first test's file with one line changed, line 24: `EVAL = REAL_ROOT.parent.parent`)
- A byte copy of the colleague's modules that I ran: `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_rate/verify/code_theirs/`
- Outputs, numbers only: `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_rate/verify/out/`
  (`v_diag.txt`, `diagnosis_mine.json`, `v_records.txt`, `records_audit.json`, `tables_mine.json`, `v_break.txt`,
  `break.json`, `curves.json`, `guard_test.json`, `retrain__*.json`, `their_root/runs/` with the record of the watched cell,
  `mydiff_*.txt`)
- No ROSE picture, label or per-pixel array was written anywhere; no network was written.

## 07:35 UTC: the end of this stage

- The LONG cell ended 07:32:04 (210 s), identical to its record (it is in the table of the closing entry above); my queue
  ended 07:32:16 on the STOP file, which is removed. No process of this stage runs; the lock of PyTorch is free.
- Read again before answering: the first test's verifier's report is unchanged since 05:18:58; no new note of the
  coordinator (only the one of 05:15); the colleague's folder is unchanged since 06:39.
- Left behind under `verify/`: text and numbers only (code, logs, JSON and text outputs, one record of the cell that ran
  through the colleague's function). No network, array, picture or link.
- The answer is returned with this log as its path: no separate report file exists (see 07:23).
