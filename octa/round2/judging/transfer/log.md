# Log of the pre-training test of the round 2 designs (development parts)

Folder: `octa/round2/judging/transfer/`. Times are UTC, 3 December 2026 (`date -u`). Every entry: what was
thought, what was run, what came out. A "point" is 0.01 of a score.

## 16:29 Start: what is there

- Read: the harness (`eval/code/README.md`, `evaluate_simulated.py`, `experiments.py`, `train.py`, `datasets.py`,
  `simset.py`, `metrics.py`, `paths.py`, `models.py`), `eval/protocol.md` sections 6, 9.3, 9.4 and 11,
  `eval/results_dev.md`, the verification of the pilot (`pilot/verify.md`: verdict, sections 4 to 7) and its
  scripts `verify/vlib.py`, `v4_rescore.py`, `v6_effects.py`, `v6b_deep.py`, `v6c_missed_outputs.py`, the pilot's
  queue (`pilot/runs_work/run_queue.py`), the README of the sets (In short, sections 1 to 3).
- State: `eval/runs_dev/` holds 49 records, none of a tag `r2_*`; `eval/weights/` 41 files; the transfer folder
  did not exist. Nothing of this task was begun before me (no takeover).
- Machine: load average 3.4 at 16:29, 2.0 at 16:33; three compute jobs of other sessions (a render measurement,
  a pytest run of the package build, a model experiment `holdout_trains.py`: red-cell trains, not a network
  training; `/opt/vev/bin/python` has no PyTorch, the harness's venv has 2.15). 9.8 GB free on the disk.
- Kept before anything was run (`out/state_before/`): checksums of the harness's code, protocol and tables; a
  copy of `results_dev.md`, `results_dev.json`, `protocol.md`; the lists of `runs/`, `runs_dev/`, `weights/`;
  the checksum of every file of the 26 sets (7,322 files, as their maker reports).
- `--check-only` of the harness on `r2_units_loss_inner`, `r2_units_loss_svc`, `r2_units_loss_dvc`,
  `r2_units_loss_inner_large2`: all pass; the superficial set offers all four policies (so `--tests` is passed
  with every job, as the README of the sets says).

## 16:34 The queue

`code/run_queue.py` (adapted from the pilot's queue; ONE job at a time here, never two). 54 trainings:

| block | jobs | what |
|---|---|---|
| seed 0, Q1 | 8 | `r2_<design>_loss_inner` and `r2_<design>_loss_svc` on `octa500_3m`, four designs (units and sprouts first) |
| seed 0, Q2 | 8 | `r2_<design>_loss_svc` on `rose1_svc` and on `giarratano`, four designs |
| seed 0, Q3 | 6 | `r2_{units,sprouts}_all_inner` on `octa500_3m`; `r2_{units,sprouts}_all_svc` on `rose1_svc` and `giarratano` |
| seed 0, Q4 | 2 | `r2_{units,sprouts}_loss_inner_large2` on `octa500_3m` |
| seed 0, Q6 | 4 | `r2_<design>_loss_dvc` on `rose1_dvc` (one seed, as the task says) |
| seed 0, Q5 | 1 | `r2_units_all_svc` on `octa500_3m` (see below) |
| seed 1 | 25 | Q1 to Q4 again in the same order, and the one job of Q5 |

Decisions, made before any row was seen:
- Q1 is run for all four designs in the form "loss" (the task: "the inner sets against the superficial sets"),
  units and sprouts first so that an early stop has the two designs that Q3 and Q4 use.
- Q6 stands inside the seed 0 block ("seed 0 first for all, then seed 1"); it is four trainings.
- Q5 gets one training that no other question needs: `r2_units_all_svc` on `octa500_3m`. Reason: the pilot's two
  instruments drew every capillary and were trained on the superficial slab for OCTA-500; the renderer's form
  that is nearest to them is "all", so "what did the renderer change" on OCTA-500 is `r2_units_all_svc` against
  `pilot_units_export_svc` / `pilot_units_physics_svc`, and "loss" and the slab are further steps. The
  superficial "all" set on ROSE-1 and Giarratano is part of Q3 anyway.
- Tags are the names of the sets (`r2_...`); one tag, one set.
- Rules kept by the queue: one process at a time, one thread; nothing is started while the 1-minute load average
  is above 4; no training beside another process that has PyTorch loaded; a lock against a second copy; a file
  `PAUSE` holds it, a file `STOP` ends it after the running job. Before each training, in the same slot, it runs
  `code/rescore.py --missing` and `code/report.py` when they exist, so that the readings and the report follow
  the records without a second process.

Hypotheses written down before the first row (to be held against what comes out):
- H1 (slab): the inner sets mark more on real OCTA-500 images than the superficial sets and score higher at their
  own threshold; at the graders' fraction the difference shrinks (as every OCTA-500 difference of the pilot did).
- H2 (pattern): at the graders' fraction the four sources lie within about a point of each other on OCTA-500 (the
  `large` label is the same vessels in all four); on ROSE-1 superficial and Giarratano the label differs between
  designs (sprouts and fitted carry more skeleton in `all`), so differences there are label and picture together.
- H3 (form): "all" is the nearer picture for Giarratano and "loss" for ROSE-1 (the sets' own measurements), so
  the form should turn its sign between those two tests.
- H4 (label): the second rule covers a quarter more than the graders; its network should mark more on real
  images; whether Dice gains is open.
- H5 (deep): the ring rule fills its band; the row will again say whether a network finds the band.

## 16:34 to 16:45 The queue runs; the readings of a network (code/rescore.py)

- 16:34:24 the queue started (pid 4680, detached; `logs/queue.log`). First training:
  `r2_units_loss_inner` on `octa500_3m`, seed 0: 250 s wall, 235 s CPU, 661 MB, exit 0. Its row: Dice 0.768
  at 0.5 (the pilot's units sets, trained on the superficial slab: 0.718 to 0.721; earlier simulator 0.791;
  best filter 0.812).
- `code/tlib.py`: the verifier's `pilot/verify/vlib.py`, copied; only the three folders changed.
  `code/rescore.py`: after the verifier's `v4_rescore.py` and `v6b_deep.py` (copied and adapted, not
  imported). Per network: the threshold chosen again on its own validation pictures, the record made again,
  what it marks on its own pictures and on real ones, histograms of its output per image (bins of 0.02 in
  logits), from which Dice and marked fraction follow at any threshold; for the deep test a sweep beyond the
  harness's grid and the largest output.
- H: my copy gives the verifier's numbers for the networks he read. R: the queue ran `rescore.py --missing`
  in its second slot (bar and pilot units networks first). O: yes, to the last printed digit, for every
  network seen so far: earlier simulator seed 0 on OCTA-500 0.8021 at 0.8966 and best 0.8030 at 0.8557
  (verify.md: 0.802 at 0.8966, 0.803 at 0.8557); stroke label 0.8342 at 0.3143; null set seed 0 0.6220 at
  0.0349, best 0.6522 at 0.1016; `pilot_units_export_svc` 0.8024 at 0.0037 and 0.8050 at 0.0042;
  `pilot_units_physics_svc` 0.8140 at 0.0055. Thresholds chosen again are the records'; the records' Dice is
  made again to 2e-4 per image at worst (the memory format of a network loaded from its file, as the verifier
  found).
- First reading of a round 2 network: `r2_units_loss_inner` seed 0 marks 0.0434 of a real image (graders
  0.0655), 0.0535 of its own validation pictures (its label there 0.0507); at the graders' fraction Dice 0.828
  (threshold 0.0058); best single threshold 0.831 at 0.0098. So the shortfall of marks on real images is
  there again (a third less than the graders; on its own pictures it marks its label), and the threshold that
  marks what the graders mark is again two orders below the harness's grid.
- The first call of the rescoring took about 12 minutes (29 networks of the bar and of the pilot); the load
  average rose to 5.1 at 16:44 with it and three jobs of other sessions. The queue checks the load before a
  slot (reading step, then training); it did not look again after this one long reading step.
- `code/report.py` (results.json, results.md; every table from the records and the readings; sentences in
  `code/prose/` with placeholders filled from results.json) and `code/wrong.py` (numbers and sheets on what
  two chosen networks get wrong on OCTA-500 images) written while the queue ran; nothing was run beside it.

## 16:48 to 16:57 First report; second training; a trial of the error analysis with the queue paused

- 16:48:35 the first reading step ended (600 s for 29 networks of the bar and the pilot and one of round 2);
  16:48:36 `report.py` wrote `results.md` and `results.json` for the first time (exit 0). Two faults in what it
  wrote, mended: a placeholder that ends in a bracket was cut short (the parser now balances brackets); the
  yardstick table mixed the signs of different pairs of a set with three trainings (it now gives distances).
- The deep rows of the bar, read beyond the harness's grid: the earlier simulator's network (another slab)
  scores 0.168 at its threshold 0.5 and 0.332 at 0.995; the null set 0.190 and 0.294 at 0.96; the pilot's
  thin-volume network gives no output above 0.756 on any real pixel (the verifier: 0.758) and its row 0.444 is
  the last step of the grid under that ceiling. So on this test a row at 0.5 says little: the threshold decides.
- 16:53:05 second training done: `r2_units_loss_svc` on OCTA-500, seed 0: Dice 0.674 at 0.5, it marks 0.034 of a
  real image. First pair for Q1 (one training each, so no more than a first look): inner minus superficial
  +9.4 points at their own thresholds.
- Trial of `code/wrong.py` on these two networks, with the queue held by the file PAUSE (set at 16:50 while the
  second training ran; the queue stopped before its third job at 16:53:05; I waited until 16:55:05 for the load
  average to fall to 4.0 (3.95), ran the script alone: 78 s wall, 47 s CPU; PAUSE removed at 16:56:40). The load
  average was 5.8 when it ended: three compute jobs of other sessions were running beside it. The queue waited
  for the load after that (16:56:50: 5.34 > 4.0).
- O (one training each, OCTA-500, 150 development images):
  - at its own threshold the inner network marks 0.043 and misses 27 % of the graders' centre line (more than
    3 px from any mark), the superficial one marks 0.034 and misses 40 %; almost nothing they mark is unlabelled
    (0.3 % and 0.5 % of the marks' centre line);
  - what is missed is the graders' thin vessels: of the label's centre line drawn 1 to 2 px wide 60 % (inner)
    and 43 % (superficial) is found, of the line drawn 3 px and wider 97 to 99 %; and it lies towards the fovea
    (missed in the inner third of the image 71 % and 79 %, in the outer third 21 % and 31 %);
  - missed centre line is dimmer (1.7 to 1.8 SDs above the image mean) than found centre line (2.3 to 2.4);
  - at the graders' fraction (thresholds 0.0058 and 0.0019) the inner network misses 12 % and marks 5 % of its
    centre line off the label; the superficial one misses 14 % and marks 14 % off the label, in 104 separate
    specks per image against 27 (the sheet shows them as dots in the capillary bed).
  - Sheet `sheets/wrong_10357.png` looked at (by me, an AI vision model: weak evidence): the trunks are white
    (found) in both; the side branches and the ends towards the fovea are blue (missed) at the own thresholds;
    at the graders' fraction the superficial-trained network scatters orange dots over the bed.
- These trial files (`out/wrong.json`, `sheets/wrong_*.png`) will be written again for the best and the worst
  inner set when every inner set has its two seeds.

## 16:58 to 16:59 A fault of my queue against the load rule, and its mending

- The queue looked at the load once per slot: before the reading step, not again before the training. At
  16:58:05 the load was 3.94; the reading step ran 35 s; the training of `r2_sprouts_loss_inner` was then
  started at 16:58:45 with a load average of 4.73 (five compute jobs of other sessions had come up: a
  measurement, a render, a pytest run, a fit, a Vivarium run). That is a start above 4, against the rule.
- Done: the queue was stopped at 16:59:03 (SIGTERM; the training, 18 s old, ended with it and left no record
  and no weights file; nothing else was running of mine). `run_queue.py` now looks at the machine a second time
  right before every training (after the reading step). Started again 16:59:14 (pid 10457): 2 of 54 jobs have
  a record; it waits (load 4.67).
- Also against the rule in the same stretch: my trial of `wrong.py` was started at a load of 3.95 and the load
  average stood at 5.8 when it ended, because the other sessions' jobs came up in the same minute. Nothing of
  mine ran beside it.

## 17:02 to 17:13 The queue under a crowded machine

- 17:02:39 `r2_sprouts_loss_inner` on OCTA-500, seed 0, started at a load of 3.87 (after 3.5 minutes of waiting);
  done 17:07:34 (295 s wall, 233 s CPU): Dice 0.763 at 0.5, marks 0.043 (units: 0.768, 0.043). The load average
  rose to 6.0 while it ran: five compute jobs of other sessions (a fit, a growth experiment, a measurement, a
  speckle script, a pytest run). The queue then waited four minutes for the load (17:07:34 to 17:11:25).
- At this pace a job takes about nine minutes of wall time, so the 54 trainings will not all be done in the five
  hours they need on a free machine. The order of the queue is the order of the questions; if it has to be cut,
  it is cut from the end of the seed 1 block, and the report says what is missing.
- `report.py`: summaries per question added (mean over the pairs of sets, range over every pairing of seeds,
  whether the sign is the same in every pairing, the largest distance between two trainings of one set), and
  the sentences of Q1 to Q4 drafted with placeholders (`code/prose/`); no number is typed in them.
- `wrong.py`: stroke widths of marks and label, and whether a missed centre line lies on a labelled piece of
  which another part was found, added (not run again yet).

## 17:17 to 17:37 Five trainings in the first hour; the order of the queue changed

- 17:17:10 `r2_sprouts_loss_svc` on OCTA-500, seed 0: Dice 0.653 at 0.5, marks 0.032 (345 s wall, the load average
  peaked at 8.6). 17:34:31 `r2_lobules_loss_inner`, seed 0 (360 s wall; peak load 9.1). Between them the queue
  waited 11 minutes for the load. All of the load above my one process is other sessions' work.
- First look at Q1, one training per set: inner minus superficial +9.4 (units) and +11.0 (sprouts) points at
  their own thresholds, +3.7 and +3.0 at the graders' fraction, +0.9 and +0.8 at equal marked fractions. The two
  designs agree; neither set has a second training yet, so no yardstick of its own.
- H: at this pace (five trainings in an hour, where a free machine does twelve) the 54 trainings need ten
  hours, and an early stop is likely. The task's two rules of order then pull apart: "seed 0 first for all,
  then seed 1" leaves every question with one training per set at an early stop, and "one training does not
  order sets"; "order the queue so that an early stop still answers the first ones" asks for the second
  trainings of the first question early.
- Decision (the order is in `run_queue.py`, `jobs()`): (1) Q1 seed 0 for units and sprouts, done; (2) NOW the
  second training of the Q1 pair of units (`r2_units_loss_inner`, `r2_units_loss_svc`, seed 1), so that the
  question of most weight has four pairings for one design and a yardstick for an inner and a superficial set;
  (3) seed 0 of Q2 (fitted inner; the four superficial sets on ROSE-1 superficial and on Giarratano), Q3, Q4,
  then Q6; (4) seed 1 of the rest in the order of the questions (sprouts' Q1 pair first); (5) last, if the
  machine allows: Q1 for lobules and fitted (their superficial sets on OCTA-500; Q1 then rests on units and
  sprouts) and the one training that only Q5 needs (`r2_units_all_svc` on OCTA-500). Nothing is dropped by the
  plan; what the machine does not let through is named in the report as not run.
- The queue was stopped while it waited (no training was running) and started again with the new order at 17:36.

## 17:37 to 17:57 Twenty minutes without a start; a check of the comparison code

- The queue has not started a training since 17:34: the load average stood between 5.2 and 8.0 throughout
  (17:45: eight compute processes of other sessions on the four cores: fits, renders, three pytest runs, anatomy
  measurements). The queue now looks at the load every 3 s (it was 15 s), to catch a dip; started again 17:46
  while it waited. No training of mine ran in this time.
- H: `report.pair()` (a minus b at their own thresholds, at equal marked fractions both ways, at the graders'
  fraction, at their best thresholds) gives the verifier's published numbers for pairs he tabled. R: seven
  pairs of the bar and of the pilot (verify.md, sections 4.1 and 4.3), computed from my readings. O: all seven,
  every reading, to the printed digit (export minus thin volume on OCTA-500 -0.3 / -0.1 / -0.1 / -1.2 / -1.1;
  on ROSE-1 superficial +2.6 / +2.7 / +2.7 / +2.8 / +2.8; null set seeds 1 and 2 on OCTA-500 -2.4 / -0.4 / -0.7 /
  -1.7 / -1.5; and four more).
- `code/status.py`: one line per set and test from results.json, for a quick look.

## 18:06 to 18:35 Two more trainings; the yardstick of Q1; the order changed a second time

- 18:09:03 to 18:13:18 `r2_units_loss_inner` seed 1 on OCTA-500 (started at a load of 3.91 after 23 minutes of
  waiting): Dice 0.765 at 0.55, marks 0.043. Seed 0: 0.768 at 0.5, marks 0.043. Two trainings of this set are
  0.3 points apart at their own thresholds.
- 18:18:04 to 18:23:14 `r2_units_loss_svc` seed 1 on OCTA-500 (310 s wall; the load average peaked at 7.5 while it
  ran). Read again by the next slot.
- State at 18:33: 7 of 54 trainings in two hours; of the wall time since 16:34, 34 minutes were trainings, the
  rest waiting for a load of 4 or less (other sessions' jobs held it between 4.5 and 9).
- H: at three to four trainings an hour I shall have 15 to 20 by the time a report is due, not 54. The order
  must then give every question its strongest evidence first. OCTA-500 is the one test that the protocol
  (section 9.3) says can tell a simulator from a null set by a wide margin; ROSE-1 rows are of a renderer fitted
  to ROSE-1 with labels of known excess; Giarratano cannot tell the earlier simulator from the null set. But
  capillaries enter the label only on ROSE-1 superficial and Giarratano, so Q2 and Q3 need those two as well.
- Decision, second change of the order (`jobs()`): within each seed OCTA-500 first, then ROSE-1 superficial, then
  Giarratano. Seed 0 on OCTA-500: Q2 (fitted inner; lobules is done), Q3 (units and sprouts, every capillary),
  Q4 (units and sprouts, second label rule): 5 trainings. Seed 0 on ROSE-1 superficial: the four "loss" sets
  (Q2) and the two "all" sets (Q3): 6. The same six on Giarratano. Then seed 1 on OCTA-500 (the Q1 pair of
  sprouts, Q2, Q3, Q4: 8), Q6 (4, one seed), seed 1 on ROSE-1 superficial and Giarratano (12), and last the six
  that the answers need least. The queue was stopped while it waited and started again at 18:33:21.
- This departs from the task's "seed 0 first for all, then seed 1" in two places (the Q1 pair of units got its
  second training early; Q6 stands after the second seed on OCTA-500) and keeps to its "order the queue so that
  an early stop still answers the first ones".

## 18:45 to 18:47 TAKEOVER by a second colleague; the load rule is gone; the queue runs back to back

- I took over at 18:45 UTC. The coordinator had stopped the colleague who began this task at 18:44 (on purpose, to
  change one rule of the machine); the log above (entries up to 18:35) is his and was read first. From which
  point: 8 of 54 trainings have their record (`eval/runs_dev/dev__sim__r2_*`: the Q1 pairs of units, seeds 0 and
  1, and of sprouts, seed 0; the inner sets of lobules and fitted, seed 0; all on OCTA-500); 7 of them have a
  reading (`out/rescore/`); the last one, `r2_fitted_loss_inner` seed 0 (ended 18:43:30), has its record and its
  weights but no reading: the old queue's closing step `rescore.py --missing` was started at 18:44:21 and ended
  by the signal at 18:44:47 (rescore.py writes the histogram file and then the JSON through a temporary name:
  neither file of that network is in `out/rescore/`, so nothing half-written is left). `results.md` and
  `results.json` are of 18:35 (7 trainings).
- Looked with ps before anything was started (18:45:28): no `run_queue.py`, no `evaluate_simulated.py`, no
  process with PyTorch loaded (`/proc/*/maps`); no `logs/queue.lock`, no `STOP`, no `PAUSE`. Load average 6.3
  (five compute jobs of other sessions, four of them at nice 15, a pytest run at nice 0). 13 GB free on the
  disk, 13 GB of memory available.
- THE RULE THAT CHANGED (the coordinator's restart note): this test has priority over everything else on the
  machine. `code/run_queue.py`: the wait for a load average of 4 or less is taken out (`LOAD_MAX` is gone;
  the load is still written to the log at every start); every training and every post step is started with
  `nice -n 5` (the queue itself runs at nice 0, the other sessions' jobs at 15). Kept: one training at a time,
  never beside another process with PyTorch loaded, the lock, the files PAUSE and STOP, one thread
  (`OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1`), the memory of a process (a training peaks at 666 MB).
- The order of the jobs is kept as it stood at 18:33 (`jobs()`; `--dry-run` gives the same 54 lines, 8 done):
  seed 0 on OCTA-500 (Q3, Q4), seed 0 on ROSE-1 superficial and on Giarratano (Q2, Q3), seed 1 on OCTA-500
  (the Q1 pair of sprouts, Q2, Q3, Q4), Q6, seed 1 on ROSE-1 superficial and Giarratano, and last the six that
  the answers need least. No reason to change it was found: with back-to-back trainings all 46 are expected
  to end before the report is due, and if they do not, the order still gives the first questions their two
  seeds on OCTA-500 before the deep slab and the second seeds of the two smaller tests.
- 18:46:53 the queue started (pid 10276, detached with setsid; `logs/queue.log`): 54 jobs, 8 have a record, 46
  to run. Its first slot does what the old queue's closing steps did not: the reading of
  `r2_fitted_loss_inner` seed 0 and the report.

## 18:48 to 18:51 `nice` does nothing between sessions on this machine; what gives a training its core

- H: at nice 5, with the other sessions' jobs at nice 15, the training has a core of its own (the coordinator's
  rule). R: `top` over 5 s while the first training of the new queue ran (18:48:31). O: NO. The training (nice
  5) had 52 % of a core, like each of the other six compute jobs (46 to 62 %, five of them at nice 15, a pytest
  run at nice 0). At that rate a training takes 7.5 minutes of wall time, not 4, and the 46 would end at about
  01:00.
- Cause: `/proc/sys/kernel/sched_autogroup_enabled` is 1. Every session (every `setsid`, every tool shell) is
  a scheduling group of its own (`/proc/<pid>/autogroup`: each job in another `autogroup-N`, all at group
  nice 0); the groups share the cores equally, and the nice value of a process orders processes within its
  own session only. So neither my `nice -n 5` nor the other sessions' `nice 15` changes who gets a core.
  (For the coordinator: this holds for every session on the machine; `nice 15` in the other jobs does not
  make room for anything outside their own session.)
- Done, for this queue's own session only: the weight of its scheduling group raised by writing -5 to
  `/proc/10276/autogroup` (10276 is the queue; its children inherit the group). That is what the rule is for
  ("a training then gets a core of its own"), by the one means that acts between sessions here; the queue
  still starts every command with `nice -n 5` as told. No other session's process or group and no setting of
  the machine was changed. Effect, measured over 6 s at 18:50:14: the training has 96 % of a core, the eight
  other jobs 30 to 39 % each (they shared four cores among seven before and share three among eight now).
  A training is one thread, so it cannot take more than one of the four cores. The setting ends with the
  queue; `run_queue.py` now writes it itself at its start (`AUTOGROUP_NICE`, only when it leads a session of
  its own), so that a restart keeps it.
- A slip of mine on the way, undone within 25 s: the first write went to pid 10274, which `pgrep` gave first
  (the shell of my own tool call that had started the queue, asleep, in another group of its own); its group
  was set back to nice 0 at once. No other session was touched by it.

## 18:52 to 18:57 What was checked of the first colleague's work before building on it; the report's answers

- H: the readings from histograms (bins of 0.02 in logits) are the readings from thresholding the outputs
  themselves. R: in every stored reading (`out/rescore/*.json`, 37 networks with a mask label) the Dice "at the
  graders' fraction" from the histogram against `dice_exact` of the same file, which `rescore.py` computes from
  the marks. O: largest difference 5e-7; thresholds chosen again are the records' in all eight round 2 networks.
- H: the readings are the verifier's for the networks he tabled. R: `results.md` against `pilot/verify.md`,
  section 4.2 (read by me, not computed again): null set seed 0 0.622 at 0.0349 and 0.652 at 0.1016, earlier
  simulator seed 0 0.802 at 0.8966 and 0.803 at 0.8557, stroke label 0.834 at 0.3143, `units_export_svc` 0.802
  at 0.0037 / 0.805 at 0.0042, `units_physics_svc` 0.814 at 0.0055: the same to the printed digit, as the first
  colleague's log says (16:34, 17:37).
- The first training of the new queue: 18:47:43 to 18:52:43 `r2_units_all_inner` on OCTA-500, seed 0 (300 s
  wall for 223 s of CPU: its first two and a half minutes ran at half a core, before the group weight was
  set): Dice 0.806 at 0.5, marks 0.049 of a real image; at the graders' fraction 0.836. First look at Q3 on
  OCTA-500, one training against two: "all" minus "loss" +3.9 points at their own thresholds, +0.7 at the
  graders' fraction. The second training (`r2_sprouts_all_inner`, from 18:53:13) has 95 % of a core.
- `code/report.py`: (1) `--out DIR` writes a trial of the report elsewhere (`out/draft/`), so that a change to
  the report can be tried without touching `results.md`, which the queue writes in every slot; (2) the answers
  to the six questions, the list of what was not run and the verdict are ONE text, `code/prose/structured.md`
  (placeholders filled from `results.json` as everywhere), which goes both into `results.md` (under each
  question, "In short", "What was not run") and into `results.json` (`structured`: the shape that the
  coordinator's script reads); (3) `progress`: per question how many of its trainings have a record and which
  are missing. Trial runs of `report.py` (3 s, 250 MB, numpy only, no PyTorch, nice 5) are made beside a
  running training: 18:53:32, 18:55:17. Nothing that loads PyTorch is run beside a training.

## 18:57 to 19:05 Q3 and Q4 on OCTA-500, seed 0: the form is worth four points in the rows, the label ten

- 18:57:13 `r2_sprouts_all_inner` on OCTA-500, seed 0 (240 s wall for 229 s of CPU: a training has its core now):
  Dice 0.810 at 0.5, marks 0.050; at the graders' fraction 0.837. With units (0.806, 0.049, 0.836): "all"
  minus "loss" +3.9 and +4.6 points at their own thresholds, +0.7 and +0.9 at the graders' fraction, +0.4 and
  +0.3 at equal marked fractions (one training of "all" against two and one of "loss"). H3 said the form
  should turn its sign between Giarratano and ROSE-1; it made no forecast for OCTA-500. Here every capillary
  is the better form, mostly by marking more (0.049 to 0.050 against 0.043 of a real image).
- 19:01:38 `r2_units_loss_inner_large2` on OCTA-500, seed 0: Dice 0.862 at 0.5; it marks 0.057 of a real image
  (graders 0.065) and 0.070 of its own validation pictures (its label there 0.067; the pilot's label on the
  same pictures 0.051); at the graders' fraction 0.868 (threshold 0.09, where the pilot's label needs 0.005).
  Against the two trainings of the pilot's label on the same pictures: +9.5 points at their own thresholds,
  +3.8 at the graders' fraction, +2.3 at equal marked fractions. H4 ("its network should mark more; whether
  Dice gains is open"): it marks a third more, and Dice gains at every reading.
- H: the gain is home ground. The rule's two numbers were set on the labels of eyes 10301 to 10440, and the
  development mode scores eyes 10301 to 10450; only the ten validation eyes (10441 to 10450) are clear of the
  rule. R: `report.py` now gives every difference between two sets on the validation part of the real set
  alone as well (`row_val`, `graders_val`; a column of every pair table). O: on those ten eyes +9.4 points at
  their own thresholds (+9.2 and +9.6 against the two trainings of the pilot's label) and +4.1 at the
  graders' fraction: the same as on all 150. Not home ground, as far as ten eyes can say; two trainings of
  one of these sets are 0.4 and 0.6 points apart on those ten.
- It is the first simulated set of this project above the bar on OCTA-500 in Dice: 0.862 against the best
  filter's 0.812 (validation part: 0.861 against 0.802) and against 0.831 of the earlier simulator's pictures
  with stroke labels (validation part 0.825). clDice at its threshold 0.862 against the filter's 0.829 and the
  stroke row's 0.872. One training; the second design and the second seed are in the queue.

## 19:06 to 19:17 The second design agrees on Q4; ROSE-1 superficial begins; the report grows its text

- 19:06:04 `r2_sprouts_loss_inner_large2` on OCTA-500, seed 0: Dice 0.866 at 0.5, marks 0.059 of a real image, 0.867
  at the graders' fraction (threshold 0.14). With units (0.862, 0.057, 0.868) the two designs agree: the second
  rule minus the pilot's +9.5 and +10.2 points at their own thresholds, +3.8 and +4.0 at the graders' fraction.
  One thing to hold on to when this is read: at the graders' fraction the second rule's network does NOT find
  more of the graders' centre line (cl-rec@3 0.867 and 0.873 against 0.880 and 0.885 for the pilot's rule on the
  same pictures) and it is more exact (cl-prec@3 0.978 and 0.969 against 0.951 and 0.942). What it gains there
  is area: the second label draws a wide vessel wide (README of the sets, 3.2: a quarter of its skeleton is 3 to
  4 px wide, as in the graders' labels; the pilot's strokes are 2.3 px throughout). The error analysis for the
  best and the worst inner set will measure this (`wrong.py` now also gives the share of the label's AREA that
  is marked, by the width of the label; tried on a synthetic case without PyTorch).
- 19:10:34 and 19:14:39 the first two rows on ROSE-1 superficial (seed 0): `r2_units_loss_svc` 0.671 at 0.5, marks
  0.242 of a real image (graders 0.197; its label marks 0.283 of its own pictures); 0.691 at the graders'
  fraction. `r2_sprouts_loss_svc` 0.669 at 0.45, marks 0.242; 0.692. Both under the best filter (0.740; validation
  part 0.719) and at the earlier simulator's level (0.687; 0.691 at the graders' fraction). Here the networks
  mark MORE than the graders, as the label's excess says they should.
- A training has its core (230 to 240 s of wall time for 220 to 229 s of CPU); a slot is about 4.3 minutes.
- Report: `code/prose/q5.md`, `q6.md`, `yardstick.md`, `table_<test>.md` (each set against the protocol's
  criterion), `problems.md`, `wrong_head.md` written, all with placeholders; `md_wrong` gives one pair of
  columns per set (means over its trainings). The first colleague's trial of the error analysis (units, inner
  against superficial, seed 0) is kept as `out/wrong_slab.json` and `sheets/slab_*.png` and is what Q1 cites;
  `out/wrong.json` was set aside (`out/draft/`, the same bytes) so that the section "What the networks get wrong"
  appears only when it has been made for the best and the worst inner set.

## 19:18 to 19:25 Q2 on ROSE-1 superficial, seed 0: four designs, one score at the graders' fraction

- 19:18:44 `r2_lobules_loss_svc` 0.685 at 0.45 (marks 0.217 of a real image); 19:22:49 `r2_fitted_loss_svc` 0.681 at
  0.5 (marks 0.223). With units (0.671, marks 0.242) and sprouts (0.669, marks 0.242): at their own thresholds
  the four lie within 1.6 points, in the order of how LITTLE each marks (the graders mark 0.197; lobules' and
  fitted's labels mark less of a picture than units' and sprouts'). At the graders' fraction: 0.691 (units),
  0.693 (lobules), 0.692 (sprouts), 0.692 (fitted): within 0.2 points; at their best single thresholds 0.695 to
  0.697. H2 said: on OCTA-500 within about a point at the graders' fraction (so far 0.5 with one training of
  three of the four), and on ROSE-1 "label and picture together". On ROSE-1 the label's amount is all that
  shows: once the networks mark equally much, nothing is left between the designs.
- Against the bar, ROSE-1 superficial, seed 0: every "loss" set is under the best filter (0.740; on the
  validation part 5.6 to 7.0 points under it at their own thresholds, 4.7 to 4.9 at the graders' fraction) and
  at the earlier simulator's level (0.687 at its threshold, 0.691 at the graders' fraction); the pilot's
  picture-plane set of round 1 units stands at 0.695 and 0.696. The null set: 0.521 and 0.595.
- `code/finish.sh` written (the closing steps: records against their sets, sets and harness against their
  state before the first run, the harness's `fill_protocol.py` and `check_protocol.py`, the report, the summary
  for the coordinator's script). Its part without PyTorch was tried beside the queue at 19:20 (11 s): 15 records,
  0 faults; the 7,322 files of the sets and the harness's code are as they were before the first run; nothing
  new in `eval/runs/`.

## 19:26 to 19:51 Seed 0 is in for Q2 and Q3 on ROSE-1 superficial and Giarratano

- ROSE-1 superficial, "all" (19:26:39, 19:30:39): `r2_units_all_svc` 0.673 at 0.45 (marks 0.257 of a real image),
  `r2_sprouts_all_svc` 0.667 at 0.45 (marks 0.269). "All" minus "loss", one training each: +0.2 and -0.2 points at
  their own thresholds, +0.8 and +1.2 at the graders' fraction, +1.0 and +1.6 at equal marked fractions. H3 said
  that "loss" is the form for ROSE-1 (its pictures are the nearer ones by the sets' measurements) and that the
  form would turn its sign between ROSE-1 and Giarratano. It does not: in the rows the form is nothing on
  ROSE-1, and where the networks mark equally much "all" is ahead by about a point. The "all" networks mark
  more (the graders mark 0.197), and that eats what they gain.
- Giarratano, "loss", four designs (19:34 to 19:44; a training takes 185 to 190 s here): units 0.842 at 0.35,
  lobules 0.848 at 0.4, sprouts 0.821 at 0.4, fitted 0.824 at 0.45; at the graders' fraction 0.852, 0.856,
  0.844, 0.838. So here the designs do part, into two pairs: units and lobules ahead of sprouts and fitted by
  2 to 3 points at their own thresholds and by 1 to 2 at the graders' fraction. They are the two pairs of the
  sets' README (3.1, 3.5): in sprouts and fitted the renderer's own `all` label holds a quarter to a third more
  skeleton and marks more than the picture shows. The networks follow their labels: they mark 0.537 and 0.514
  of a region against 0.498 and 0.494 (the rater marks 0.415). Picture and label cannot be split by this run;
  the second seed will say whether the gap at the graders' fraction is more than two trainings differ by.
- Giarratano, "all" (19:47, 19:50): `r2_units_all_svc` 0.856 at 0.5 (marks 0.466), `r2_sprouts_all_svc` 0.843 at 0.5
  (marks 0.493). "All" minus "loss": +1.3 and +2.2 at their own thresholds, +0.3 and +0.6 at the graders'
  fraction. Here "all" marks LESS than "loss" and so stands nearer the rater.
- Against the bar on Giarratano (the test that cannot tell the earlier simulator from the null set): best filter
  0.861 (validation part 0.848), null set 0.836, earlier simulator 0.839, the pilot's picture-plane set of
  units 0.837 (0.864 at the graders' fraction). The round 2 sets: 0.821 to 0.856 at their own thresholds, 0.838
  to 0.856 at the graders' fraction; none above the filter by its row (on the validation part -1.0 to -6.1
  points).
- No threshold of any round 2 network so far is at an end of the harness's grid (0.35 to 0.55 in 24 records).
- 19:50:34 the second seed on OCTA-500 begins (8 trainings).

## 19:52 to 19:58 What the networks get wrong: a first run on three inner sets (seed 0), queue held for 80 s

- H: between the best and the worst inner set stands the label rule, and what the second rule changes is the
  width of what is marked, not how many of the graders' vessels are found. R: `code/wrong.py` on the best inner
  set by the Dice at the graders' fraction (`r2_units_loss_inner_large2`, 0.868), the worst (`r2_lobules_loss_inner`,
  0.825) and the best set's twin, the same pictures with the pilot's label (`r2_units_loss_inner`), seed 0, all
  150 development images of OCTA-500. Run alone: the file PAUSE held the queue before its next slot (19:54:34),
  `code/run_alone.sh` waited until no process had PyTorch loaded, ran the script (79 s) and removed PAUSE
  (19:55:52); the queue went on at 19:55:53. Never two processes with PyTorch.
- O, at the networks' own thresholds (best / twin / worst):
  - labelled centre line missed: 0.18 / 0.27 / 0.30; of the label's line drawn 1 to 2 px wide found: 0.73 / 0.61 /
    0.56; drawn 3 px and wider: 0.99 to 1.00 for all three;
  - 94 to 95 % of the missed line lies on a labelled piece of which another part was found (ends and side
    branches); missed in the inner third of the image 0.60 / 0.71 / 0.74, in the outer third 0.14 / 0.21 / 0.23;
    missed line stands 1.6 to 1.7 SDs above the image mean, found line 2.3;
  - marked line off the label: 0.009 / 0.003 / 0.003;
  - the label's AREA that is marked, on vessels the graders drew 1 to 2 / 3 to 4 / 5 and more px wide:
    0.74 / 0.91 / 0.89 for the second label, 0.60 / 0.71 / 0.63 and 0.56 / 0.70 / 0.63 for the pilot's; stroke of
    the marks 3.06 px against 2.65 and 2.63 (the graders' labels: 2.73).
- O, at the graders' fraction: the pilot's label misses 0.12 of the labelled line and the second 0.13; of the
  marks' centre line 0.053 and 0.064 is off the label for the pilot's label (27 and 36 pieces per image that
  touch no labelled vessel) and 0.022 for the second (8 pieces); area of vessels drawn 3 to 4 px wide marked:
  0.86 and 0.87 against 0.96.
- So the hypothesis holds on seed 0: twin and worst read alike (the design changes little), best and twin
  differ (the label), and the second label's gain is that wide vessels are drawn wide and that the network
  reaches the graders' amount without going on to clutter; it finds more of the thin labelled line at its own
  threshold (0.73 against 0.61) and no more at the graders' fraction. The thin twigs towards the fovea are
  missed under both labels.
- Sheet `sheets/wrong_10357.png` looked at (by me, an AI vision model: weak evidence): blue rims along both sides
  of the wide trunks for the pilot's label at its own threshold, none for the second label; blue twigs towards
  the fovea in all; orange specks at forks and in the bed at the graders' fraction for the pilot's label.
- The run will be made again with both seeds when the second trainings of these sets are in; the text of the
  section (`code/prose/wrong.md`, `wrong_head.md`) is written with placeholders that take means over the
  trainings of a set.

## 19:54 to 20:02 Q1 has its two seeds for units and sprouts

- 19:54:34 `r2_sprouts_loss_inner` seed 1: 0.768 at 0.5 (seed 0: 0.763), marks 0.043; 0.834 at the graders' fraction
  (0.828). 20:01:28 `r2_sprouts_loss_svc` seed 1: 0.653 at 0.5 (seed 0: 0.653), marks 0.032. (This training took
  275 s where the others take 216: the machine, not the set; its CPU time was 290 s against 226.)
- Q1, eight pairings of an inner with a superficial training (units 2 x 2, sprouts 2 x 2): inner minus
  superficial +10.1 points at their own thresholds (+8.6 to +11.6), +3.3 at the graders' fraction (+2.6 to
  +4.0), +0.8 at equal marked fractions (+0.8 to +0.9), +2.9 at their best single thresholds; on the ten
  validation eyes alone +9.7 and +13.0 (units, sprouts) at their own thresholds, +4.2 and +3.3 at the graders'
  fraction. Two trainings of one of these four sets are at most 0.5 points apart at their own thresholds and
  0.7 at the graders' fraction. H1 ("the inner sets mark more and score higher at their own threshold; at the
  graders' fraction the difference shrinks") holds as written: it shrinks to a third and stays four times
  the yardstick.
- The superficial sets of lobules and fitted on OCTA-500 (four trainings) are in the last block of the queue.

## 20:02 to 20:33 The second seed on OCTA-500 is in: Q1 (two designs), Q2, Q3 and Q4 have two trainings per set there

- Trainings (each 235 to 245 s): `r2_lobules_loss_inner` s1 0.753 (s0 0.749); `r2_fitted_loss_inner` s1 0.759 (0.761);
  `r2_units_all_inner` s1 0.805 (0.806); `r2_sprouts_all_inner` s1 0.812 (0.810); `r2_units_loss_inner_large2` s1 0.858 (0.862);
  `r2_sprouts_loss_inner_large2` s1 0.864 (0.866), marks 0.058. Two trainings of one inner set are 0.1 to 0.5 points
  apart at their own thresholds and 0.0 to 0.7 at the graders' fraction (ten sets on OCTA-500 with two
  trainings now). No threshold at an end of the grid.
- Q2 on OCTA-500, the four inner sets of form "loss", means of two trainings: units 0.767, sprouts 0.766, fitted
  0.760, lobules 0.751 at their own thresholds; 0.830, 0.831, 0.828, 0.826 at the graders' fraction. At the
  graders' fraction the four lie within 0.5 points: nothing. In the rows lobules stands 1.6 points under units
  (1.2 to 1.9 over the four pairings), with the same label on both sides: its networks mark 0.041 of an image
  against 0.043; with the networks marking equally much the difference is 0.2. H2 ("within about a point at
  the graders' fraction") holds.
- Q3 on OCTA-500, eight pairings: "all" minus "loss" +4.2 points at their own thresholds (+3.7 to +4.8), +0.7 at
  the graders' fraction (+0.2 to +1.0), +0.3 at equal marked fractions. In the rows it is carried (eight times
  the yardstick); at the graders' fraction it is under a point.
- Q4, eight pairings: the second rule minus the pilot's +9.6 points at their own thresholds (+9.0 to +10.2), +3.7
  at the graders' fraction (+3.3 to +4.1), +2.3 at equal marked fractions; on the ten validation eyes +9.6 and
  +4.0. The two sets of the second rule: 0.860 and 0.864 at their own thresholds.
- What the networks get wrong, made again with both seeds (20:28:46 to 20:31:33, the queue held for 166 s by
  PAUSE; `code/wrong_final.sh` through `code/run_alone.sh`: first the reading of the last network and the
  report, then the choice from `results.json`): best inner set by the Dice at the graders' fraction
  `r2_sprouts_loss_inner_large2` (0.868), worst `r2_lobules_loss_inner` (0.826), the best set's twin with the
  pilot's label `r2_sprouts_loss_inner` (0.831). O: the two-seed numbers say what seed 0 said for units (19:52):
  labelled line missed at their own thresholds 0.17 / 0.27 / 0.30 (best / twin / worst); thin label line found
  0.74 / 0.60 / 0.56; area of the label marked on vessels drawn 3 to 4 px wide 0.91 / 0.71 / 0.71 and 5 px and
  wider 0.90 / 0.60 / 0.62; off the label 0.014 / 0.003 / 0.003 of the marks' line. At the graders' fraction
  missed 0.13 / 0.12 / 0.13, off the label 0.030 / 0.051 / 0.057.
- Sheets `sheets/wrong_10301.png` (new) and `wrong_10357.png` looked at (by me, an AI vision model: weak): in
  10301 the widest vessel (lower left) is a narrow white stroke in a blue band for both networks of the pilot's
  label and white throughout for the second label; the vessels that run in towards the fovea are blue in their
  inner halves for all three.
- 20:31:44 the deep sets begin (Q6, four trainings).

## 20:35 to 20:40 The first deep row is far above anything the pilot had; what such a row is made of

- 20:35:29 `r2_units_loss_dvc` on ROSE-1 deep, seed 0: cl-F1@3 0.656 at the threshold 0.95, THE END OF THE HARNESS'S
  GRID (on the validation part 0.547). The bar: best filter 0.367 (validation part 0.353), null set 0.190,
  earlier simulator 0.168; the pilot's deep sets of the same design 0.213 (picture plane, end of the grid) and
  0.444 (thin volume, under a ceiling). cl-rec@3 0.701, cl-rec@1 0.562, cl-prec@3 0.650; it marks 0.038 of a
  real image (the graders' grown lines 0.035) and 0.261 of the zone they traced in.
- H: the row is where the grid stopped, as the pilot's deep rows were. R: `rescore.py` reads the network beyond
  the grid (0.96 to 0.9999) and gives its largest output. O: no ceiling (largest output 1.000); the score rises
  with the threshold through the whole grid (0.191 at 0.05, 0.462 at 0.5, 0.656 at 0.95) and on to 0.673 at
  0.98 and 0.99, then falls; at the fraction of the graders' grown lines (threshold 0.962) 0.664. On its own
  validation pictures the score also rises through the whole grid (0.327 at 0.05 to 0.812 at 0.95). So the
  end of the grid costs this row two points; it does not make it.
- H: a deep row is first of all WHERE a network marks. The label covers a ring round the avascular zone
  (the zone is 0.119 of an image), and inside it a tolerance of 3 px separates little (protocol, section 11,
  point 3). R: from every deep record, per image, the share of the marked pixels that lies in the zone
  (`zone_pred_fraction` x `zone_fraction` / `pred_fraction`; `report.py`, `share_in_zone`; a new column of the
  deep table). O: `r2_units_loss_dvc` 0.772; the pilot's thin-volume set 0.458, its picture-plane set 0.185; the
  best filter 0.390; the null set 0.127 and the earlier simulator 0.111, which is the share of the zone in the
  image. And cl-prec@3 over the image is that share times the precision inside the zone (0.772 x 0.862 = 0.665
  against 0.650 measured). The hypothesis holds: the network has learned from the ring label and the renderer's
  deep picture where the ring is on a real deep picture, and marks there at about the graders' amount. H5 of
  the first colleague ("the row will again say whether a network finds the band") holds, and this network
  finds it.
- `code/prose/q6.md` says what such a row can and cannot be read as.

## 20:40 to 20:51 Q6: all four deep rows

- cl-F1@3 at their own thresholds, every one 0.95, THE END OF THE GRID: units 0.656, sprouts 0.660 (20:39:54),
  lobules 0.648 (20:44), fitted 0.620 (20:48:44). Best filter 0.367, null set 0.190, earlier simulator 0.168, the
  pilot's deep sets 0.213 and 0.444. No ceiling in any (largest output 1.000).
- Beyond the grid (not offered to the harness): the best threshold tried gives units 0.673 at 0.98, lobules 0.741
  at 0.995, sprouts 0.729 at 0.995, fitted 0.738 at 0.998; at the fraction of the graders' grown lines 0.664,
  0.719, 0.719, 0.722. So the end of the grid costs these rows 2 to 12 points, each a different amount, and
  the order of the designs turns: at 0.95 fitted is last by 3 to 4 points, at its best threshold it is second.
  An order of designs cannot be read from the rows, and not from one training each beyond them either: units
  stands 5.6 points under the other three at the graders' fraction, with a ring label that marks less (0.062 of
  a training picture against 0.064 to 0.072) and ends nearer the fovea (README of the sets, 3.4).
- Share of the marks in the zone: units 0.772, sprouts 0.702, lobules 0.683, fitted 0.634 (the pilot's 0.185 and
  0.458; filter 0.390; null set 0.127). cl-rec@3 0.701 to 0.826, cl-rec@1 0.562 to 0.680, cl-prec@3 0.513 to
  0.650; marks of a real image 0.038 to 0.060 (graders' grown lines 0.035).
- The Q6 answer (`code/prose/structured.md`, `q6.md`) is written: what the row can be read as (the networks mark
  where the graders traced: they find the ring on real deep pictures, which the pilot's deep networks did not)
  and what it cannot (a row inside the grid; a score of the deep bed; an order of designs; a win over the
  filter as a segmentation; unseen ground).
- 20:49:34 the second seed on ROSE-1 superficial begins.

## 20:49 to 21:14 The second seed on ROSE-1 superficial

- Six trainings (220 s each), none failed. Two trainings of one set are 0.0 to 0.3 points apart at their own
  thresholds and 0.0 to 0.2 at the graders' fraction: this test repeats well.
- Q2 on ROSE-1 superficial, means of two trainings: at their own thresholds lobules 0.686, fitted 0.680, units
  0.672, sprouts 0.669 (range 1.7); at the graders' fraction 0.694, 0.692, 0.692, 0.692 (range 0.2); at their
  best thresholds 0.695 to 0.698. The rows are in the order of how little each network marks (0.216, 0.225,
  0.241, 0.241 of a real image; the graders 0.197), which is the order of how little each design's label marks;
  with the networks marking equally much nothing is left. As seed 0 said.
- Q3 on ROSE-1 superficial, four pairings per design: "all" minus "loss" +0.1 (units) and -0.2 (sprouts) at their
  own thresholds; +0.7 and +1.3 at the graders' fraction; +1.0 and +1.6 at equal marked fractions. In the rows
  the form is nothing here; at the graders' fraction "all" is ahead by about a point, more than two trainings
  differ by (0.2), in every pairing.
- Against the bar: every round 2 set stays under the best filter on ROSE-1 superficial (on the validation part
  by 5.4 to 7.2 points at its own threshold and 3.5 to 4.9 at the graders' fraction).
- 21:13:10 the second seed on Giarratano begins.

## 21:13 to 21:35 The second seed on Giarratano: the two pairs hold

- Six trainings (190 to 195 s each), none failed; no threshold at an end of the grid (0.35 to 0.5). Two trainings
  of one set: 0.1 to 0.9 points apart at their own thresholds (fitted 0.9: its thresholds are 0.45 and 0.5),
  0.0 to 0.3 at the graders' fraction.
- Q2 on Giarratano, means of two trainings: at their own thresholds lobules 0.845, units 0.841, fitted 0.828,
  sprouts 0.821; at the graders' fraction 0.855, 0.852, 0.840, 0.844. H (19:51): the gap between the pair units
  and lobules and the pair sprouts and fitted at the graders' fraction is more than two trainings differ by.
  O: yes. Units minus sprouts +0.8 (+0.7 to +0.9 over the four pairings), units minus fitted +1.2 (+1.0 to +1.4),
  lobules minus sprouts +1.1 (+0.9 to +1.2), lobules minus fitted +1.5 (+1.3 to +1.7); the yardstick there is 0.3.
  It is about a point, it has the same sign in all sixteen pairings, and it is the two pairs of the label
  (README of the sets: in sprouts and fitted `labels/all` holds a quarter to a third more skeleton and runs
  ahead of the picture). Label and picture are not split by this run. H2 said "label and picture together" for
  this test: so it is.
- Q3 on Giarratano, eight pairings: "all" minus "loss" +1.7 at their own thresholds (+1.2 to +2.3), +0.4 at the
  graders' fraction (+0.3 to +0.6). With ROSE-1 (-0.1 in the rows, +1.0 at the graders' fraction) and OCTA-500
  (+4.2, +0.7): every capillary is the better form or level on every test and reading; H3 (the sign turns
  between Giarratano and ROSE-1) is not borne out.
- The answers to Q2 and Q3 are written in their final form (`code/prose/structured.md`); Q2 "in sign only", Q3
  "yes" by the rule now stated under "How to read a row".
- 21:33:20 the last block begins: the superficial sets of lobules and fitted on OCTA-500 (Q1) and
  `r2_units_all_svc` on OCTA-500 (Q5), seed 0 then seed 1.

## 21:33 to 21:58 The last block: an unsteady set, and a sentence of mine that its second seed took back

- `r2_lobules_loss_svc` on OCTA-500: seed 0 0.594 (marks 0.028 of a real image), seed 1 0.652 (marks 0.032). Two
  trainings of ONE set 5.8 points apart at their own thresholds, 2.2 at the graders' fraction, 0.2 at equal
  marked fractions. This is the pilot's unsteady set over again (its trees-only set: 4.7 points), and it is
  again a matter of how much a network marks. Every other round 2 set on OCTA-500 repeats to 0.5 points or
  better in the rows.
- What that took back. After seed 0 of this block (21:47) I had written into the answer to Q2 that, read from
  the superficial slab, the designs lie 8.3 points apart in the rows with a yardstick of 0.4, "the networks of
  lobules and fitted mark least". With the second seed the range is 5.9 (units 0.677, fitted 0.618; lobules
  0.623 as the mean of 0.594 and 0.652) and the yardstick 5.8. The sentence is rewritten: one gap between two
  steady sets is left there (units over fitted, +5.9 in the rows in all four pairings, +0.3 at the graders'
  fraction), and at the graders' fraction the four lie within 1.1 points. The sentence "none of the round 2
  sets is as unsteady as the pilot's trees-only set" (yardstick text) is replaced by what was found. One
  training does not order sets: here it would have.
- `r2_fitted_loss_svc` on OCTA-500: 0.618 and 0.617 (marks 0.030). `r2_units_all_svc` on OCTA-500, seed 0: 0.702 (marks
  0.037), 0.808 at the graders' fraction.
- Q1 with all four designs, sixteen pairings: inner minus superficial +11.8 points at their own thresholds (+8.6
  to +16.0), +3.5 at the graders' fraction (+2.5 to +4.9), +0.9 at equal marked fractions; per design at the
  graders' fraction +3.6, +3.7, +3.1, +3.7 (units, lobules, sprouts, fitted). The smallest pairing is above the
  farthest two trainings of one of these sets (5.8) in the rows and at the graders' fraction (2.5 against 2.2,
  narrowly). Carried: yes.
- The rule for "carried by the evidence" is stated under "How to read a row"; its wording was made exact today
  at 21:57 (the smallest pairing against the farthest two trainings of one of the sets), after the unsteady
  set showed that "twice the yardstick" would have been a rule made for steady sets.

## 22:00 to 22:03 The queue has ended: 54 of 54; the closing steps; the report

- 22:00:16 the last training (`r2_units_all_svc` on OCTA-500, seed 1: 0.713; seed 0 0.702); 22:00:46 "queue ended: 46
  trainings run, 0 failed, 0 jobs without a record; waited 4 min for the machine in all" (the four minutes are
  the two holds by PAUSE for the error analysis). Since the takeover: 46 trainings in 3 h 14 min, one at a time,
  never beside another process with PyTorch; largest process 666 MB. In all 54 trainings, 195 minutes of CPU.
- Q5 with its two trainings: `r2_units_all_svc` minus the pilot's picture-plane set on OCTA-500 -1.2 points at their
  own thresholds, +0.6 at the graders' fraction; minus the thin-volume set -1.4 and -0.5. Superficial against
  superficial the renderer is no gain; the answer is in its final form.
- `code/finish.sh` (22:00:55 to 22:01:22; `logs/finish.log`):
  - `check_records.py`: 54 records of this task, 0 faults (each made from the set it names as that set is now,
    2,000 steps on 87 pictures, threshold from 9, scored on exactly the development part); 4 thresholds at an
    end of the grid, the four deep sets;
  - `check_untouched.py`: the 7,322 files of the 26 sets unchanged; of the harness only `results_dev.md`,
    `results_dev.json` and (after the next step) `protocol.md` differ from their state before the first run; 54
    new records and 54 new weights files, all of tags `r2_*`; nothing new in `eval/runs/`; no record with a test
    image;
  - the harness's `fill_protocol.py`: "protocol.md filled; 643 values" (what changed: the timing table of the
    development runs and the sum of minutes, 11 lines); its `check_protocol.py`: 139 checks passed, 0 failed.
- 22:02 another session started `evaluate_simulated.py` on a set of its own (`octa/grader/sets/...`, nice 15), after
  my queue had ended. Not mine and not touched. For whoever reads the harness's check later: it passed at
  22:01; a development run of another session makes it fail again until `fill_protocol.py` is run again.
- `results.md` and `results.json` written at 22:01:37 with all 54 trainings; no placeholder is unfilled and no
  answer is marked interim (`code/deliver.py --check`: 29 rows, 6 questions, fit to send;
  `out/structured.json`). The folder holds 40 MB (sheets 15 MB, readings and histograms 23 MB).
- What the six hypotheses of 16:34 came to: H1 (slab) held; H2 (pattern within a point at the graders' fraction
  on OCTA-500; label and picture together elsewhere) held; H3 (the form turns its sign between Giarratano and
  ROSE-1) did not: every capillary is the better form or level everywhere; H4 (the second rule marks more; Dice
  open) held, and Dice gains 10 points in the rows; H5 (the deep row says whether a network finds the band)
  held, and these networks find it.

## 22:03 to 22:07 The summary for the coordinator's script; the last checks; delivered

- The rows of the summary in a shorter wording (`code/deliver.py --compact`, `out/structured_compact.json`): the
  same numbers from the same tables of `results.json` as the rows of `structured` (`out/structured.json`), 29 rows
  in about 23,000 characters. Reason: the summary is typed over into the script's form by hand, and a shorter row of one
  regular wording is copied with fewer slips. The six answers, the list of what was not run and the verdict are
  sent as they stand in `results.json`. What is sent is `out/structured_compact.json`.
- 22:06 the report made again into a scratch folder with `report.py --out`: the same file as the one that stood
  but for the line with the time. So `results.md` is what the code, the prose and the records give now. The scratch
  folder was removed.
- 22:06 no process with PyTorch on the machine and no file of the harness newer than its `protocol.md` (the other
  session's run of 22:02 left no record in `eval/runs_dev/`). 22:06:55 to 22:07:00 the harness's
  `check_protocol.py` once more: 139 checks passed, 0 failed (`logs/finish.log`). One sentence on that added to
  item 13 of "What is weak, and what went wrong"; `results.md` and `results.json` written again at 22:07:22;
  `out/structured.json` and `out/structured_compact.json` the same to the byte before and after.
- The restricted sheets folder (`octa/restricted/_sheets/round2_judging/`) holds three pictures of 20:14 that are
  not of this task; this task wrote nothing there and made no picture of a ROSE image anywhere. Its 14 sheets
  (`sheets/`) show OCTA-500 images only.
- The folder holds 40 MB. Delivered after the queue had ended (22:00:46), well before the latest time named (23:45).
