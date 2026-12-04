# Log of the second few-label experiment: is 'pre-training does not help at twenty labels' a slower fine-tuning?

Folder: `eval/few_rate/build/`. Every time below is read from the clock (`date -u`), UTC, 4 December 2026.
The first test (`eval/few_dev/`) is read and never written to. This experiment has rules of its own
(`addendum.md` in this folder, fixed before its first training); its records are never pooled with the first test's.

## 04:21 Start

- Read the task and the coordinator's notes that are in it (written about 04:22). Looked for
  `eval/few_rate/NOTE_FROM_THE_COORDINATOR_*.md`: none (the folder was empty). Made `eval/few_rate/build/`.
- State of the first test at 04:22: 185 of 196 records; its queue (pid 32540) is training ROSE-1 deep, k = 20
  (11 trainings of about 60 s left: it ends at about 04:34). Its tables (results.md) are of 04:18. No verifier folder
  exists yet (`eval/few_dev/verify*`: nothing).
- Other processes with the machine: a builder growing pictures (macula/transfer_by_trees), one building the
  nerve-fibre bed (round3/nfl2). Load average 2.9 to 3.5.
- Read so far: the first addendum (all of it), fd_core.py, fd_guards.py, fd_plan.py, fd_paths.py, fd_run_one.py,
  fd_machine.py, fd_queue.py; the harness's train.py, models.py, experiments.py, pilot_finetune.py and
  pilot_finetune.json; protocol sections 4 and 7.
- What the code says about the two kinds of run, before any record is read (train.fit, experiments.few_labels,
  fd_core.few_labels_dev): they differ in the starting weights and in ONE number, the peak learning rate (0.002 from
  scratch, 0.0003 from a saved network). Everything else is the same call: AdamW with weight decay 1e-4, 5 % linear
  warm-up, cosine decay to 1 % of the peak, the same number of steps, batch 4, windows of 64 px, the same NumPy
  generator (seed 100 + draw), hence the SAME windows and the same augmentation for every start of a draw; the
  network has group normalisation and no dropout, so nothing else of the random state enters a step. Two things
  follow from the rate and are not separate settings: (a) AdamW's weight decay is decoupled, the shrink per step is
  rate x 1e-4 x weight, so a pre-trained run decays 6.7 times less (both are negligible: about 1e-4 of a weight over
  a whole run from scratch); (b) the schedule is relative, so the sum of the rate over a run is 6.7 times smaller for
  a pre-trained run (about 0.52 x peak x steps for both).
- The records hold `loss_first` (mean of the first 20 steps) and `loss_last` (mean of the last 50 steps) and an
  EMPTY `curve` (the harness fills it only when asked, and the first test did not ask): the shape of the loss over
  the last fifth of the steps is NOT in the records of the first test. To be confirmed on the records.

## 04:27 The diagnosis, first pass (173 training records; ROSE-1 deep k = 20 had one draw of three)

- `code/fr_diagnosis.py` (no PyTorch, no picture read; reads `eval/few_dev/runs/` and writes `diagnosis.md`,
  `diagnosis.json` in this folder). Run at 04:26:36. It is run again when the first test's queue has ended.
- CONFIRMED: `curve` is empty in all records. The shape of the loss over the last fifth of the steps is not in the
  records. From the schedule alone: in the last fifth the rate falls from 11.4 % of its peak to 1 %, and that fifth
  holds 1.8 % of the summed rate of a run; the last 50 steps (what `loss_last` averages) run at 1.2 to 1.9 % of the
  peak. Every run is flat at its end BY THE SCHEDULE, converged or not: "flat" would say nothing. My copy of the
  code keeps the loss of every step, so the planted cells (first test's constants) and every run of this experiment
  will show the curve.
- What the records say (first pass; numbers in diagnosis.md):
  * ROSE-1 superficial, k = 20: the suspicion holds for ALL FOUR pre-trained starts in ALL THREE draws: end loss
    higher than from scratch (+0.005 earlier simulator, +0.011 old label, +0.016 null set, +0.026 g1s_units_svc),
    score on the 20 trained images lower (-0.004, -0.008, -0.009, -0.016), validation score lower (-0.006, -0.008,
    -0.012, -0.018). In every draw the order of the five runs on the trained images IS their order on the validation
    part and the reverse of their order by end loss (rank agreement 1.00). The deficit on the trained images is 0.7
    to 1.0 of the deficit on the validation part: the pre-trained runs do not generalise worse, they FIT worse (the
    gap trained minus validation is 0.021 to 0.026 for every start, scratch included).
  * ROSE-1 superficial, k = 5: three of four starts (all but the earlier simulator, whose end loss is level);
    k = 1: lower on the trained image and on the validation part for all four (g1s -0.020 / -0.019), end loss mixed.
  * Giarratano, k = 20: all four starts score lower on their trained regions in every draw (-0.001 to -0.009) and
    lower on the validation part (-0.004 to -0.009; all under the floor of 0.010), rank agreement 0.93; but the end
    loss is level (+-0.006) for three of four. Weak, small, same direction.
  * OCTA-500, k = 20: only the null set shows it (+0.015 loss, -0.007 trained, -0.010 validation). The earlier
    simulator and the lumen set end at LOWER loss than scratch and score level or a hair higher (+0.003, +0.001);
    g1_units_inner has lower loss, and lower scores on both (-0.002, -0.005) with its threshold still at 0.2.
  * Giarratano and OCTA-500, k = 1 and 5: no. On Giarratano at k = 1 the pre-trained runs end at a HIGHER loss in
    every draw (+0.03 to +0.07) and score HIGHER on the validation part (+0.044 to +0.059 for the three simulators):
    there the slow rate is what protects the start (the protocol chose 0.0003 on exactly such cells).
  * ROSE-1 deep: the opposite at every k: the pre-trained runs end at LOWER loss and score far higher than scratch,
    which marks 5 to 19 % of the pixels where 3 % are labelled (not converged). The suspicion does not apply there.
- So: where the first test read "hurts" (ROSE-1 superficial) the records carry the full signature of a slower
  training at every k, strongest at k = 20; where it read "no help at twenty labels" on Giarratano the same signature
  is there in the scores but small; on OCTA-500 and ROSE-1 deep it is not there. A signature is not a cause: a
  start that sits where 0.0003 cannot leave would look the same. That is what the variants are for.
- Copied the first test's code into `code/` (04:32): fd_paths, fd_machine, fd_guards, fd_plan, fd_core, fd_run_one,
  fd_queue, fd_tables; untouched originals with their SHA-256 in `code/first_test_originals/`.

## 04:36 The diagnosis is final (all 180 training records of the first test)

- The first test's queue ended at 04:33:06 UTC (196 of 196 records, 0 failed). `fr_diagnosis.py` run again at 04:36:11:
  180 training records. `diagnosis.md` is the table that stands before the design. Nothing of the first pass changed;
  ROSE-1 deep, k = 20 is now complete: all four pre-trained starts ABOVE scratch in every draw (+0.23 to +0.27), with
  LOWER or level end loss; scratch marks 17 %, 5 % and 16 % of the pixels where 3 % are labelled.
- In how many of the four pre-trained starts does the full signature hold in every draw (end loss higher, score on
  the trained images lower, validation score lower)? Giarratano k = 1 / 5 / 20: 0 / 0 / 1; OCTA-500: 0 / 0 / 1 (the
  null set); ROSE-1 superficial: 1 / 3 / 4; ROSE-1 deep: 0 / 0 / 0. Lower on the trained images AND on the validation
  part in every draw (two of the three parts): Giarratano k = 20: 4 of 4; ROSE-1 superficial: 3, 4 and 4 of 4.
- No verifier folder of the first test exists yet (04:36). No note from the coordinator in eval/few_rate/.
- What the two kinds of run differ in beside the rate: nothing that is set separately (see 04:21). Not varied:
  the schedule's shape, the warm-up, the weight decay, the augmentation, the windows: they are the same call.

## 04:48 The code, and the first planted tests (no PyTorch, no training)

- Design decisions, before any code (04:36 to 04:40), all in the addendum that is still to be fixed:
  * variants RATE (start at 0.002, same steps), LONG (first test's rates, 4 x steps, scratch too), SLOW (control:
    scratch at 0.0003), and `base` (the first test's constants, made again here: the from-scratch runs that RATE and
    SLOW are held against, so that every difference that is READ is formed inside this experiment, and three planted
    cells). No other variant: the two kinds of run differ in nothing else that is set.
  * cells: the whole plan the task names is 396 trainings, about 560 min; the coordinator's cut (k = 1 and 20,
    ROSE-1 superficial and Giarratano whole) leaves 132 trainings, about 199 min, 150 of them LONG. Cut further by a
    rule of mine: LONG only on ROSE-1 superficial at k = 20 (whole: scratch and four starts, three draws); SLOW at
    k = 20 only; RATE and base scratch on both tests at k = 1 and 20. 83 trainings, about 97 min of queue.
- Files in code/ (diffs against the first test's files are written by the planted tests to logs/diff_*.txt):
  * UNCHANGED copies (same SHA-256 as eval/few_dev/code/): fd_guards.py, fd_tables.py (its rule functions read_cell,
    one_grid, carried are imported by my table maker; nothing else of it is used), fd_machine.py.
  * fd_paths.py: the folder (REAL_ROOT = few_rate/build, EVAL two levels up), FEW_RATE_ROOT in the place of
    FEW_DEV_ROOT, the lock in my logs/, FIRST* = the first test's folder (read only; FEW_RATE_FIRST moves it for
    the planted test of the tables), RESTRICTED_FEW_DEV dropped.
  * fd_plan.py: a job has a variant; jobs() from the plan's blocks and planted cells; record names
    fewrate__<variant>__...; numbers(plan, variant, k, init) = (steps x factor, the variant's rate); the plan block
    must hold variants, blocks, planted and the first addendum's SHA-256; `ks` and `zero_shot_threshold` dropped.
  * fd_core.py: few_labels_dev() -> few_labels_variant(variant, ...): steps and rate from fd_plan.numbers, nothing
    else of the call changed; the cell must be a cell of the plan; in the real folder every variant must be what
    its name says against the harness's constants; train.loss_fn is watched and the loss of every step kept
    (`losses`, `loss_by_twentieth`), refused unless it gives the harness's loss_first and loss_last again exactly;
    zero_shot(), start_check(), blind_timing(), RealSource.zero_reference() left out.
  * fd_run_one.py: --variant; the kinds zero, blind, starts left out. fd_queue.py: --variant in the job's command,
    blocks from the plan, tables by fr_tables.py, blind timing left out, the planted tests it asks for are mine.
  * NEW: fr_diagnosis.py, fr_make_addendum.py (text and plan block; the block is built from the first test's plan
    block), fr_tables.py, fr_tests.py, fr_tests_torch.py.
- Planted tests, sections guards, copies, tables (04:48:14 to 04:48:16; no PyTorch): 78 of 78 checks hold.
  guards: the first test's section on my copy of its file: test parts refused through both doors, 24 paths refused
  before the file is touched, a validation image / a test image among the trained refused, python -O does not
  switch them off; loading the training and validation parts of the two tests opens 150 files, none of a test part.
  copies: three files byte for byte; five changed copies with their diffs; the harness's six files are the ones the
  first test's records were made with. tables: my table maker on 40 hand-made records beside 24 hand-made records
  of a 'first test': differences, readings, shares, statements, verdict, carried, identical / different base cells
  against numbers worked out by hand.
- No training so far. No note from the coordinator (looked 04:43). No verifier folder of the first test yet.

## 04:49 The refusals (PyTorch loaded, no training), and a slip of mine in a planted test

- `fr_tests.py refusals`, first run 04:48:36 to 04:48:39: 27 of 29 checks held. The one that did not was MY TEST, not
  a guard: to show that the harness's own few_labels() cannot reach a test part in a guarded process I called it for
  Giarratano, k = 1, draw 0, from scratch. That cell HAS a record in eval/runs (the protocol's own few-label run on the
  test part), and the harness hands an existing record back without opening anything. So a record of test-part
  scores (the protocol's row for Giarratano, k = 1, draw 0, from scratch; its mean is in protocol section 9.3) was
  read from disk into my test process and dropped: it was not printed, not written and not looked at by me. NO
  TEST IMAGE WAS OPENED, read, listed or scored, and train.fit was replaced for the whole case (0 calls).
- Mended at 04:49: the test now calls the harness's function for draw 7, which is in no plan and has no record (it
  looks first and does not call if one exists); the call is refused at the door of the test part, as it must be.
  Run again 04:49:21 to 04:49:23: 29 of 29 hold. In that section, all before any training: a record under another
  addendum refused by the real function and by the queue; cells, variants, tests, starts and draws that the plan
  does not have refused; a validation image and a test identifier among the trained refused THROUGH THE REAL
  FUNCTION (planted draws in a test addendum); a scored picture trained on under another name refused; a saved
  network that is not the addendum's refused; the queue does not start without an addendum; its dry run lists the
  83 jobs in order. No record and no network was written by any of it.
- The first test's verifier: still no folder (04:49). Machine: nobody had PyTorch loaded (waited 0.0 s).

## 04:50 THE ADDENDUM IS FIXED (04:50:02 UTC)

- `addendum.md`, SHA-256 0df52a6dc423f4b83f8d86eceacc6ae8dd3231bbbc20908c554cf5177daf6794, written once by
  `code/fr_make_addendum.py --fix` (it refuses to write a second time). No training of any kind had been made by this
  stage; runs/ was empty. The slip of 04:48 is disclosed in its section 7.
- The first test's verifier started at 04:47 (eval/few_dev/verify/log.md: what it read, nothing found yet). I look
  again before the queue starts and about every half hour.

## 04:50 What I expect, written before the first training (so that a surprise can be told from a result)

Known beforehand: every number of the first test (section 1 of the addendum). Everything below is a guess.
- E1 the three planted `base` cells give the first test's records again to the last digit (the harness repeats a run
  bit for bit on this machine with one thread; my copy changes nothing that enters a step).
- E2 SLOW (scratch at 0.0003, 1,000 steps, k = 20): clearly below scratch at 0.002 on both tests, by 2 to 6 points on
  ROSE-1 superficial and 1 to 4 on Giarratano, with a much higher end loss. If it is NOT below, the rate is no
  handicap by itself and the suspicion loses its ground.
- E3 RATE, ROSE-1 superficial, k = 20: the four deficits (-0.006 to -0.018) shrink to within half a point of scratch;
  none reads down; the end loss and the score on the trained images come level with scratch. I expect g1s_units_svc
  to stay a few tenths under scratch (its label taught a rule the graders do not follow) and nothing to read UP.
- E4 LONG, ROSE-1 superficial, k = 20: scratch gains about a point from four times the steps; the pre-trained runs
  gain more than scratch does but do not catch up: still 0.3 to 1.0 points under LONG scratch, still lower on their
  training images in every draw (0.0003 for 4,000 steps is 0.6 of the summed rate of the first test's scratch).
  So I expect RATE and LONG to DISAGREE for g1s_units_svc and the null set (nothing under RATE, down under LONG),
  and the answer there to be "it depends on how the handicap is taken out", with LONG's own table saying that it
  did not take it out.
- E5 RATE, Giarratano, k = 20: all four within half a point of scratch, nothing read.
- E6 RATE, k = 1: on Giarratano the gains of the first test (+0.044 to +0.059) shrink to about nothing, as 0.001
  did in the protocol's pilot (the low rate protects with one label); on ROSE-1 superficial little changes
  (deficits of 0 to 1 point), g1s_units_svc closer to scratch than its -0.019.
- What would count against the suspicion: SLOW level with scratch; or RATE leaving the ROSE-1 deficits where they
  were with the fit deficit gone (a worse start, not a slower training).

## 04:53 After the addendum: the plan checks, and the three planted cells give the first test's records again

- `fr_tests.py plan reproduce`, 04:50:19 to 04:52:34: 30 of 30 checks hold. With the sections before: 137 of 137
  checks in 6 sections (guards 34, copies 19, tables 25, refusals 29, plan 10, reproduce 20; tests_out/results.json).
- plan: the block in the addendum is what the generator makes from the first test's block; starts, scored images,
  draws, saved networks (all eight files hashed), floors and base numbers are the first test's; the variants are
  what the text says; 83 jobs (base 14, RATE 48, LONG 15, SLOW 6) in the order of section 4; the first test has all
  60 cells that stand beside them.
- reproduce: the three planted `base` cells were made in the real folder by the job script the queue uses (nice 5,
  one thread; they waited 0 s for the machine) and each IS the first test's record: threshold, score on the trained
  images, every score of every validation image on both grids, first and last loss, the output check; largest
  difference of any score 0.0.
    ROSE-1 superficial, k = 20, draw 0, from scratch:      Dice 0.7614126408683921 (first test: the same)
    ROSE-1 superficial, k = 20, draw 0, g1s_units_svc ‡:   Dice 0.743321018421333  (the same)
    Giarratano, k = 1, draw 0, earlier simulator:          Dice 0.7865994181686389 (the same; also the harness's pilot)
  So the difference explained is: there is none. Each record now also holds the loss of every step. Nothing was
  written into eval/runs, runs_dev, weights, code or into the first test's runs and code; no network or array is on
  disk in this folder.
- These are numbers of the first test, made again; they are no number of a variant. No variant has been trained.
- The first test's verifier (04:51, its log): its part 1, without PyTorch, finds all 196 records sound and 120 of
  120 paired differences and readings of the builder's tables right; nothing so far about the code I copied.

## 04:53 THE QUEUE IS STARTED (04:53:11 UTC), with the command of the addendum

- cd few_rate/build && setsid nohup venv/bin/python -I -B code/fd_queue.py >> logs/queue.out 2>&1 < /dev/null &  (pid 18874)
- Its first lines (logs/queue.log): 83 jobs, 3 have a record (the planted cells), 80 to run; addendum SHA-256 0df52a6d...;
  "the planted tests hold on this code: 137 of 137 checks in 6 sections"; scheduling group of the queue: nice -5.
- Waited for other queues: 0 s; the first job (RATE, ROSE-1 superficial, k = 20, draw 0, null set) began at 04:53:11.
- From here on I do not change addendum.md, the six files whose SHA-256 the records carry, or the plan. The table
  maker (fr_tables.py) is not among those files; if I change it after seeing a number I say so here and in the answer.

## 04:56 The piece of the diagnosis that the first test's records could not give: the loss over the run

From the three planted `base` cells (the first test's constants, made again; each record now holds every step):
```
mean loss in each fifth of the steps                         1st     2nd     3rd     4th     5th
ROSE-1 superficial k = 20, draw 0, from scratch (0.002)     0.734   0.576   0.554   0.534   0.533
ROSE-1 superficial k = 20, draw 0, g1s_units_svc (0.0003)   0.636   0.581   0.567   0.553   0.557
Giarratano k = 1, draw 0, earlier simulator (0.0003)        0.347   0.267   0.250   0.239   0.240
```
- Over the last fifth every one of them is FLAT (the last two tenths differ by 0.002 to 0.007, about one standard
  error of a tenth's mean, 0.003 to 0.007): as the schedule makes it, and as said at 04:27 it says nothing about
  whether the run had finished.
- What the curve of the key cell does show: the saved network starts far lower (0.75 against 1.00 in the first
  twentieth), training from scratch at 0.002 has caught up after about 250 of the 1,000 steps (5th twentieth: 0.593
  and 0.594) and is ahead by 0.012 to 0.02 from the 8th twentieth on. The gap opens in the middle of the run, while
  the rates are high, and is frozen in by the decay. One draw, one start: an illustration, not a count.
- While the queue runs I write: code/fr_check.py (a second computation of every score, difference and reading with
  code that shares nothing with the table maker, an audit of every record, the base cells against the first
  test's records field by field, how the queue ran) and code/fr_answer.py (sets the tables into the answer by code).

## 05:10 The queue shares the machine with the first test's verifier

- 13 of 80 jobs done (block 1, ROSE-1 superficial k = 20). The verifier of the first test trains a few cells of its
  own (verify/code/v_zero.py, v_retrain.py, v_their_cell.py): my queue waited for it four times so far (18 s, 208 s,
  36 s, 36 s) and GAVE WAY once (05:07:35: its job and the verifier's started in the same moment; the queue ended
  its own child in its first seconds, before anything was written, and ran the job again from its start at
  05:08:18). No training of mine ran beside another one after its first seconds. Load average 5 to 7.5.
- 05:09:52 `fr_check.py` tried on the 16 records that exist: 16 of 16 sound; the 5 `base` cells made so far are the
  first test's records again, field by field. No table of this experiment exists yet and I have looked at no
  number of a variant except the one line each job prints into its own log (not read by me so far).
- Looked for notes of the coordinator at 05:10: none. The verifier's log (05:00): its part on the records and the
  starts found no fault; it says of the access times that they cannot tell anything (relatime).

## 05:17 Block 1 has its tables (05:15:01): ROSE-1 superficial, k = 20, RATE and SLOW (20 of 83 jobs)

‡ The validation part of ROSE-1 is not clean for the pictures of the project's sets (addendum, section 6).
```
  rose1_svc, k = 20 (Dice on the 5 validation images; draw 0 / 1 / 2)
    from scratch 0.002 (base, made again)   0.762 +- 0.001 (0.761 / 0.762 / 0.761)   = the first test's records, 3 of 3 identical
    from scratch 0.0003 (SLOW)              0.752 +- 0.002 (0.750 / 0.752 / 0.753)
                         FIRST TEST (0.0003)        RATE (0.002)                  RATE minus scratch                      first test minus scratch
    null set             0.750 (.749/.750/.750)     0.764 (.764/.765/.763)        +0.002 (+0.002/+0.003/+0.002) nothing   -0.012 down
    earlier simulator    0.756 (.756/.755/.756)     0.766 (.765/.766/.766)        +0.004 (+0.004/+0.004/+0.005) nothing   -0.006 nothing
    g1s_units_svc ‡      0.743 (.743/.744/.743)     0.760 (.760/.761/.760)        -0.001 (-0.002/-0.001/-0.001) nothing   -0.018 down
    r2_units_all_svc ‡   0.753 (.754/.753/.753)     0.763 (.764/.765/.762)        +0.002 (+0.002/+0.003/+0.001) nothing   -0.008 nothing
    SLOW minus base, from scratch: -0.0098 +- 0.0018 (-0.011 / -0.010 / -0.008) -> nothing [the mean is under the floor of 0.010]
    † RATE minus the first test's run of the same start: +0.014 / +0.010 / +0.017 / +0.010, positive in 12 of 12 draws
    end loss minus scratch, RATE:      -0.008 / -0.011 / -0.004 / -0.007 (first test: +0.016 / +0.005 / +0.026 / +0.011)
    trained images minus scratch, RATE: +0.003 / +0.005 / -0.001 / +0.002 (first test: -0.009 / -0.004 / -0.016 / -0.008)
```
- Read by the rule: under RATE NO start reads against scratch (all four under the floor: +0.2, +0.4, -0.1, +0.2
  points). The two costs that the first test read (null set, g1s_units_svc) are not read under RATE. The signature
  of the diagnosis is gone for three starts (end loss now LOWER than scratch in every draw, training images
  higher); g1s_units_svc still scores lower on its training images in every draw, by 0.0004 to 0.001, with a
  lower end loss. Between starts nothing reads under RATE: the first test's "old label over the stricter label"
  (+0.010, up) is +0.003, and "stricter label under the earlier simulator" (-0.012, down) is -0.005.
- The verdict of addendum 5.4 for this test, AS THE RULE GIVES IT: (b) holds (4 of 4 starts mended under RATE);
  (a) does NOT: SLOW minus base is -0.0098 +- 0.0018, negative in every draw and five times its spread, but 0.0002
  under the floor of 0.010, so it reads nothing. Verdict by the letter: "the higher rate mends the starts, but the
  control does not show what the rate costs by itself". I leave the rule as I fixed it and say in the answer how
  close the control is to the floor.
- Against my expectations: E3 held (within half a point, nothing down, nothing up; g1s a tenth under). E2 did NOT:
  I expected SLOW 2 to 6 points under scratch; it is 1.0 point. From scratch the low rate costs about what it cost
  the pre-trained runs (0.6 to 1.8 points): at the SAME low rate († first test's start minus SLOW scratch) the
  starts are level with scratch (-0.002, +0.004, +0.002) but for g1s_units_svc (-0.008).
- `fr_check.py` at 05:16:23: 21 of 21 records sound; 6 of 6 base cells identical to the first test's; second
  computation: 28 of 28 score rows, 121 of 121 differences and readings agree with results.json.
- The queue: gave way three times so far to the verifier's trainings, each in a job's first seconds; no job failed.
- Nothing of the code, the plan or the rule was changed after these numbers.

## 05:21 A note from the coordinator (written 05:15, read 05:20): a 12 GB process was killed at 05:06:14

- NOTE_FROM_THE_COORDINATOR_0515.md: the kernel killed a process of another stage at 05:06:14; every job was
  squeezed for some seconds; from now on changed code (mutants) runs under a memory and a time limit, and any
  process stays under about 2 GB.
- For this stage: NO job of mine died. The job that was running at 05:06:14 (SLOW, ROSE-1 superficial, k = 20,
  draw 1; 05:05:35 to 05:06:32) ended with exit 0 and its record (57 s where its neighbours took 51 to 53 s). All 23
  jobs so far ended in order; the largest peak of any job is 463 MB. I run no changed code: the planted tests ended
  at 04:52, and the queue runs the files whose SHA-256 the tests ran on. Nothing to run again.
- The queue so far: 23 of 80 jobs; it waited for the first test's verifier seven times (18 to 208 s) and gave way
  three times in a job's first seconds (05:07:35, 05:10:54, 05:12:19); each of those jobs was run again from its
  start and has its record.

## 05:30 The first test's verifier has reported (few_dev/verify/few_verify.md, written 05:18; read by me 05:29)

- It finds NO FAULT IN THE CODE THAT I COPIED: no leak by methods that would each have found one; all 196 records
  sound; every cell, paired difference and reading of the builder's tables computed again by its own code (120 of
  120); eight trainings made again to the last digit, four of them through fd_core.few_labels_dev() itself under a
  watch on every file it opens (0 test files, no folder listed). So nothing in my copy is mended, the planted tests
  are not run again, and the queue goes on.
- What it says that bears on this experiment: (i) statement 4, "with twenty labelled images nothing is gained on the
  three tests with mask labels", STANDS, and "whether the costs are the starts' or the slower rate's is open";
  (ii) on ROSE-1 superficial "a worse start cannot be told from a training at the slower rate that is not finished
  (the stage eval/few_rate is asking that now)": its own table of fit and end loss per arm (its 3.1 c) is my
  diagnosis, found independently from the same records; (iii) "better use of labels" on Giarratano at k = 1 does
  NOT stand as worded: all three networks score more before the label than after the one labelled region;
  (iv) the three impurities, one of them now read at its source by the verifier: the renderer's AngioVue reference
  is the 30 scans of the ROSE-1 training folders and Giarratano regions 1 to 30, validation parts included
  (render/real_reference.py); I still pass it on beside every number of a project set on these two tests.
- It records the three times my queue and its trainings started in the same second (05:07:31, 05:10:50, 05:12:15):
  my queue ended its job after 4 s each time and ran it again; beyond those 3 x 4 s no two processes had PyTorch
  loaded together, by both logs.

## 05:31 Block 2 has its tables (05:30:00): Giarratano, k = 20, RATE and SLOW (38 of 83 jobs)

‡ The validation part of Giarratano is not clean for the pictures of the project's sets (addendum, section 6).
```
  giarratano, k = 20 (Dice on the 9 validation regions; draw 0 / 1 / 2)
    from scratch 0.002 (base, made again)   0.884 +- 0.002 (0.882 / 0.886 / 0.885)   = the first test's records, 3 of 3 identical
    from scratch 0.0003 (SLOW)              0.875 +- 0.004 (0.872 / 0.879 / 0.873)
                         FIRST TEST (0.0003)   RATE (0.002)            RATE minus scratch                                first test minus scratch
    null set             0.878                 0.884 (.883/.885/.884)  -0.000 (+0.001/-0.001/-0.001) nothing (mixed)     -0.006 nothing
    earlier simulator    0.879                 0.884 (.883/.884/.884)  -0.001 (+0.001/-0.002/-0.001) nothing (mixed)     -0.006 nothing
    g1_units_svc ‡       0.876                 0.881 (.882/.881/.879)  -0.004 (-0.000/-0.005/-0.007) nothing (floor)     -0.009 nothing
    g1_sprouts_svc ‡     0.881                 0.883 (.883/.883/.882)  -0.002 (+0.000/-0.003/-0.003) nothing (mixed)     -0.004 nothing
    SLOW minus base, from scratch: -0.0098 +- 0.0026 (-0.010 / -0.007 / -0.012) -> nothing [the mean is under the floor of 0.010]
    † RATE minus the first test's run of the same start: +0.006 / +0.005 / +0.005 / +0.002, positive in 12 of 12 draws, each under the floor
    end loss minus scratch, RATE:       -0.011 / -0.013 / -0.013 / -0.014 (first test: +0.009 / -0.000 / -0.000 / -0.001)
    trained regions minus scratch, RATE: +0.002 / +0.003 / -0.005 / +0.003 (first test: -0.004 / -0.002 / -0.009 / -0.001)
```
- Read by the rule: nothing reads against scratch under RATE (as nothing did in the first test, where 12 of 12
  differences were negative; now 3 of 12 are positive and the means are -0.0 to -0.4 points). Three starts now fit
  their training regions better than scratch and end at a lower loss; g1_units_svc ends at a lower loss too but still
  scores lower on its training regions in every draw (-0.001 / -0.005 / -0.007) and is the one start that keeps half
  of its small deficit (-0.004). Between starts nothing reads, before or after.
- The verdict of addendum 5.4, as the rule gives it: (b) holds (4 of 4 mended); (a) does not: SLOW minus base is
  -0.0098 +- 0.0026, negative in every draw, 0.0002 under the floor. The same verdict as on ROSE-1 superficial and,
  by chance, the same number.
- Against my expectations: E5 held (all within half a point of scratch, nothing read). E2 again not: the control
  costs one point, not two to four.
- The block ran 05:15:02 to 05:30:00 without a wait. The LONG block (15 trainings of 4,000 steps) began at 05:30:00.
- Nothing of the code, the plan or the rule was changed after these numbers.

## 05:42 While the LONG block runs

- LONG: 3 of 15 done (190 to 192 s each, no wait). At this pace the block ends at about 06:18 and the two k = 1 blocks
  at about 06:32, if no other queue takes the machine in between.
- Written meanwhile, none of it among the files whose SHA-256 the records carry: code/fr_answer.py (sets the tables
  into answer.md from results.json, diagnosis.json and check.json), code/fr_rows.py (the rows of the summary that is
  handed on), answer_prose.md (the answer's text; the sections that wait for LONG and k = 1 are empty).
- Looked for notes at 05:41: only the one of 05:15.

## 05:46 LONG, draw 0 of three (the one line each job prints; no reading before three draws)

- Looked at the job logs of the five LONG cells of draw 0 (ROSE-1 superficial, k = 20, 4,000 steps; ‡ not clean for
  the project's pictures): from scratch 0.775 (1,000 steps: 0.761); null set 0.765; earlier simulator 0.771;
  g1s_units_svc ‡ 0.765; r2_units_all_svc ‡ 0.767. Against LONG scratch: -0.010, -0.004, -0.010, -0.008, each with a
  higher end loss (+0.007 to +0.016) and a lower score on the 20 trained images (-0.004 to -0.009).
- One draw reads nothing by the rule. As a note for myself: it is what I guessed at 04:50 (E4): four times the
  steps lift every run by 1.3 to 2.1 points, training from scratch included, and the saved networks at 0.0003 stay
  behind the run from scratch at 0.002, on their own training images too. Nothing is changed for it.

## 06:20 Block 3 has its tables (06:19:02): ROSE-1 superficial, k = 20, LONG (53 of 83 jobs)

‡ The validation part of ROSE-1 is not clean for the pictures of the project's sets (addendum, section 6).
```
  rose1_svc, k = 20, LONG = the first test's rates for 4,000 steps (Dice; draw 0 / 1 / 2)
    from scratch 0.002     0.776 +- 0.001 (0.775 / 0.777 / 0.776)    LONG minus base (1,000 steps): +0.014 +- 0.001 -> up
                           LONG (0.0003)               minus LONG scratch                      trained images   end loss    first test
    null set               0.766 (.765/.766/.765)      -0.010 (-0.010/-0.011/-0.011) down      -0.008           +0.015      -0.012 down
    earlier simulator      0.771 (.771/.771/.772)      -0.005 (-0.004/-0.006/-0.004) nothing   -0.005           +0.008      -0.006 nothing
    g1s_units_svc ‡        0.765 (.764/.765/.764)      -0.011 (-0.010/-0.012/-0.011) down      -0.010           +0.015      -0.018 down
    r2_units_all_svc ‡     0.768 (.767/.768/.768)      -0.008 (-0.008/-0.008/-0.008) nothing   -0.008           +0.013      -0.008 nothing
    † LONG minus the first test's run of the same start: +0.016 / +0.015 / +0.021 / +0.014, positive in 12 of 12 draws
```
- Read by the rule: under LONG the null set and g1s_units_svc read DOWN against LONG scratch, the earlier simulator
  and r2_units_all_svc read nothing: the first test's four readings again, cell for cell. All four starts STILL score
  lower on their own 20 training images in every draw and STILL end at a higher loss in every draw. By addendum 5.4
  the two that read down are "still below scratch, and LONG has not taken the handicap out: not decided between a
  slow training and a worse start".
- RATE against LONG (addendum 5.4, "two variants, one answer"): they AGREE for the earlier simulator and for
  r2_units_all_svc (nothing under both: no difference to scratch is shown). They DO NOT AGREE for the null set and
  for g1s_units_svc (nothing under RATE, down under LONG): by the rule the answer for these two is "it depends on
  how the handicap is taken out", and the tables say which variant took it out: under RATE the end loss of every
  start is below that of scratch and three of four fit their training images better; under LONG every start is
  behind on both in every draw.
- What four times the steps do: every run gains 1.4 to 2.1 points, training from scratch among them (+0.014, reads
  up). The gap between the slow runs and the fast run stays: the share of the first test's deficit that is gone
  under LONG is 13 %, 19 %, 38 % and -1 % (under RATE: 119 %, 173 %, 94 %, 124 %).
- Against my expectations: E4 held nearly to the number (I wrote 0.3 to 1.0 points under LONG scratch, still lower
  on their training images, RATE and LONG disagreeing for g1s_units_svc and the null set). I had guessed that
  scratch gains "about a point"; it is 1.4.
- The block ran 05:30:00 to 06:19:02 without a wait (190 to 216 s a job). The k = 1 blocks began at 06:19:03.
- Nothing of the code, the plan or the rule was changed after these numbers.

## 06:29 Block 4 has its tables (06:26:02): ROSE-1 superficial, k = 1, RATE (68 of 83 jobs)

‡ The validation part of ROSE-1 is not clean for the pictures of the project's sets (addendum, section 6).
```
  rose1_svc, k = 1 (Dice; draw 0 / 1 / 2); from scratch 0.002 (base, made again, 3 of 3 identical): 0.744 +- 0.003 (0.746 / 0.741 / 0.744)
                         FIRST TEST (0.0003)   RATE (0.002)             RATE minus scratch                               first test minus scratch
    null set             0.735                 0.750 (.753/.748/.747)   +0.006 (+0.007/+0.008/+0.003) nothing (floor)    -0.009 nothing
    earlier simulator    0.743                 0.753 (.757/.750/.752)   +0.009 (+0.011/+0.010/+0.007) nothing (floor)    -0.001 nothing
    g1s_units_svc ‡      0.725                 0.744 (.748/.741/.742)   -0.000 (+0.001/+0.000/-0.002) nothing (mixed)    -0.019 down
    r2_units_all_svc ‡   0.739                 0.750 (.754/.748/.748)   +0.006 (+0.007/+0.007/+0.004) nothing (floor)    -0.005 nothing
    † RATE minus the first test's run of the same start: +0.015 / +0.010 / +0.019 / +0.011, positive in 12 of 12 draws, each reads up
```
- Read by the rule: under RATE no start reads against scratch at k = 1 either. The cost that the first test read
  for g1s_units_svc (-0.019, down) is not read (-0.000). Three starts are now ABOVE scratch in every draw, by 0.6 to
  0.9 points (under the floor; the earlier simulator's +0.0092 by a hair). Every start fits its one training image
  better than scratch does and ends at a lower loss.
- Addendum 5.4, k = 1: "if the start's score falls against the first test's run in every draw, the low rate is a
  protection there". On ROSE-1 superficial it RISES in 12 of 12 draws, by 1.0 to 1.9 points: with one labelled
  ROSE-1 image the low rate was a handicap too, not a protection.
- Over k under RATE on ROSE-1 superficial (k = 1 and 20): every difference to scratch and every difference between
  two starts reads nothing at both k. The first test's "g1s_units_svc carried down against scratch" is gone at both.
- Against my expectation E6 ("on ROSE-1 superficial little changes"): wrong in size; every start moved by a point
  or two, as at k = 20.
- Nothing of the code, the plan or the rule was changed after these numbers.

## 06:34 Block 5 has its tables, and THE QUEUE HAS ENDED (06:33:10): 83 of 83 jobs have a record

‡ The validation part of Giarratano is not clean for the pictures of the project's sets (addendum, section 6).
```
  giarratano, k = 1 (Dice on 9 validation regions; draw 0 / 1 / 2); from scratch (base, 3 of 3 identical): 0.774 +- 0.070 (0.693 / 0.821 / 0.806)
                         FIRST TEST (0.0003)        RATE (0.002)                RATE minus scratch                                first test minus scratch
    null set             0.780 (.710/.814/.815)     0.774 (.710/.803/.809)      +0.001 (+0.017/-0.018/+0.002) nothing (mixed)     +0.006 nothing
    earlier simulator    0.817 (.787/.841/.824)     0.761 (.674/.815/.793)      -0.013 (-0.019/-0.006/-0.014) nothing (wider grid) +0.044 up
    g1_units_svc ‡       0.832 (.808/.856/.831)     0.792 (.730/.836/.810)      +0.018 (+0.037/+0.015/+0.004) up                  +0.058 up
    g1_sprouts_svc ‡     0.832 (.792/.862/.842)     0.784 (.731/.823/.799)      +0.011 (+0.038/+0.002/-0.008) nothing (mixed)     +0.059 up
    † RATE minus the first test's run of the same start: -0.006 nothing / -0.057 down / -0.040 down / -0.048 down
```
- Read by the rule (addendum 5.4, k = 1): the three simulators FALL against their own run at 0.0003 in every draw,
  by 4.0 to 5.7 points, and read down: with one labelled region of Giarratano the low rate is a protection, not a
  handicap, and the first test's reading at k = 1 is the one to keep there. The null set has nothing to protect
  (-0.006, nothing).
- Under RATE itself: g1_units_svc still reads UP against scratch (+0.018 +- 0.017: one sign, mean a hair above its
  spread, above the floor, same on the wider grid): a single cell, at one k only (k = 20 reads nothing), and by
  rule 7 "no more than a saving of training time" (not at k = 20, not above 0.040). g1_sprouts_svc +0.011 (mixed),
  the earlier simulator -0.013 (down on the harness grid, not on the wider one: nothing). Between starts under
  RATE: g1_units_svc minus the null set +0.018, up (one cell).
- One of three draws (draw 0, the foveal region) has its threshold at the end of the grid (0.05) for every start
  and for scratch, as in the first test.
- Against my expectation E6: held (the gains shrink to about nothing at the higher rate), but not wholly: the units
  set keeps 1.8 points and reads.
- THE QUEUE: started 04:53:11, ended 06:33:10; 80 jobs in 100.0 min, 0 failed, every job of the plan has a record;
  it waited 6.2 min for the machine in all (the first test's verifier) and gave way three times in a job's first
  seconds. Blocks 2 to 5 ran without a wait. The other queue (macula/transfer_by_trees) has not trained yet.
- Nothing of the code, the plan or the rule was changed after these numbers.

## 06:38 The check, the answer, and the end of this stage

- `code/fr_check.py` on the final records (06:38:42): 83 of 83 records sound (the addendum's SHA-256, exactly the
  validation part scored, the draw trained on, steps, rate, seed, threads, window and batch by the variant, the
  saved network, the loss of every step, no network kept); 14 of 14 `base` cells are the first test's records again,
  field by field; second computation with code that shares nothing with the table maker: 49 of 49 score rows,
  121 of 121 paired differences and 121 of 121 readings agree with results.json (written 06:33:09).
- The columns FIRST TEST of my tables against the first test's own results.json: 40 of 40 rows agree in every
  per-draw value, mean and reading (16 against scratch, 24 between starts).
- `answer.md` (06:38; assembled by code/fr_answer.py from answer_prose.md, results.json, diagnosis.json and
  check.json), `summary_rows.json` (23 rows, by code/fr_rows.py). One sentence of its section 2 was made exact afterwards (the null set at k = 1 on Giarratano); SHA-256 of answer.md as it stands: ab0da59f79d1d1cad9948737eebe56edc8e75bfd3ba271281a8b7836a283177c
- Read again before writing the answer: the first test's verifier's report is unchanged since 05:18:58; notes of
  the coordinator: only the one of 05:15.
- Changed after seeing numbers of this experiment: nothing that decides a number or a reading (addendum, plan,
  rule, the six files of the records, fr_tables.py, fr_check.py: untouched since before the first table). Written or
  changed afterwards: fr_rows.py (05:41), fr_peek.py (06:28), fr_answer.py (06:37: it prints the table maker's
  sentences with "training from scratch" where they say "from scratch"; wording only), the answer's text, and two
  clock times in this log's headings.
- Left behind: numbers and text only. No picture, array or network under this folder (0 files of .pt, .pth, .npy,
  .npz, .png, .tif, .bmp); nothing written into restricted/, into the harness's folders or into eval/few_dev/. The
  queue's lock is released, no process of this stage runs, and the lock of PyTorch is free for the next queue.
- BY THE RULE: at twenty labels, with the saved network continued at the rate of training from scratch, no start
  reads against scratch on ROSE-1 superficial or Giarratano; the two costs that the first test read on ROSE-1
  superficial are not read; LONG reads them again with the handicap's signs intact; the control misses the floor by
  0.0002 on both tests, so the verdict is "the higher rate mends the starts, but the control does not show what the
  rate costs by itself". At one label the higher rate helps every start on ROSE-1 superficial and costs the
  simulators 4.0 to 5.7 points on Giarratano.
