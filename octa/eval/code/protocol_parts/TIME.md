Time of one run, measured first on an idle machine (`code/bench_speed.py`, two threads): one training
step of batch 4 x 96 x 96 px takes 0.047 s with the U-Net and 0.15 s with the full-resolution network;
one 304 x 304 image is predicted in 0.08 and 0.11 s. A first full run (U-Net on all OCTA-500 labels,
3,000 steps) gave Dice 0.9087 and, at the validation images, 0.891 / 0.896 / 0.905 / 0.911 / 0.910 /
0.912 after 500 to 3,000 steps. On that basis the plan was: U-Net 1,000 to 2,000 steps on all labels,
2,000 on a simulated set, 500 to 1,000 with few labels; the same for the full-resolution network
without the few-label runs; about 1.5 hours of training on the idle machine, 3 hours allowed.

The machine was not idle. Other jobs kept all four cores busy for the whole evening (load average 5 to
10), and with two threads a step took 0.2 to 0.4 s instead of 0.047 s. From 22:03 the queue ran with
one thread, which was 2.5 times faster than two under that load (0.13 s against 0.33 s per U-Net step,
`code/bench_threads.py`); runs before that used two. The times below are therefore times on a crowded
machine and say little about the cost of the methods; the step counts do.

{TIMING_TABLE}

The queue was stopped and started again four times (new threshold rule and wider filter grids at
21:40; new order at 22:00; one thread at 22:03; learning rate for training further at 22:50); runs made
under a superseded rule were moved to `eval/runs_superseded/` and are not in the tables.

The restart. At 00:20 on 3 December the queue was started a fifth time, with a budget of 0.6 hours, for
what was left of the plan: the full-resolution network on OCTA-500, ROSE-1 superficial and ROSE-1 deep
(six runs). At about 00:22 the machine restarted and that queue was lost before it had written a
record. A second session took the work over at 00:27. It found every run record, the saved weights and
both simulated sets intact, ran the self-test once (all 38 checks passed; `logs/selftest_after_restart.log`),
and started the same queue again at 00:40 with the same budget, as the only training process, with one
thread: the other jobs were back (load 5 to 7), and one thread was again the faster setting (0.13 s
against 0.48 to 0.60 s per U-Net step, 0.35 to 0.45 s against 1.4 to 1.6 s for the full-resolution
network). {LAST_QUEUE} QUEUE-END-PLACEHOLDER That session also checked this text against the records
(`code/check_protocol.py`) and corrected it where a sentence written by hand did not hold; its log is
`eval/worklog.md`.

The third session (3 December, from 03:32) made the changes that the check of the harness called for
(section 11, point 13). Three other jobs held three of the four cores, so everything went through one
queue with one thread again, one process at a time (`logs/run_all_third_session.log`): the eight
filter rows with the joint search ({FILTER_SEARCH_MIN} minutes of search and scoring, most of it for the two
rows of the deep complex); the null set, made in three minutes, with its four U-Net runs without real
labels ({NULL_SIM_MIN} minutes) and its 15 few-label runs on Giarratano ({NULL_FEW_MIN} minutes); the bar of the
development mode ({DEV_BAR_RECORDS} records, {DEV_BAR_MIN} minutes of scoring, no training); and {DEV_SEED_RUNS} further trainings of
the bar's U-Nets with seeds 1 and 2, scored on the development parts only ({DEV_SEED_MIN} minutes). No run
failed. {THIRD_MEMORY} Its log is the last part of `eval/worklog.md`.

What was cut for time:

- The full-resolution network was planned for all labels and for the earlier simulator's set on all
  four test sets. {FRNET_RAN} It was never run with few labels.
- Training lengths: 1,000 to 2,000 steps on all labels (the first run of 3,000 steps on OCTA-500 was
  0.002 better: 0.9087 against {OCTA500_3M_SUP_UNET_DICE}), 2,000 steps on a simulated set (not checked
  for convergence), 500 to 1,000 steps with few labels (from scratch not converged: section 7).
- Windows of 64 px instead of 96 px in the few-label runs.
- One training per row for all labels and for simulated sets in the test tables (the bar of the
  development mode has more for some rows: section 9.4); three draws, not five or more, with few
  labels.
- One fixed split of Giarratano (25 test regions) instead of cross-validation over the scans, which
  would test all 55.
- Two classical filters; no optimally oriented flux, Gabor or COSFIRE filter. The parameter search for
  ROSE-1 deep used 10 training images, not 25.
- The earlier simulator only as its published images (after the authors' GAN) at native resolution;
  not its hand-made noise model, not training at four times the resolution.
- No run on the ROSE-1 image of both complexes, on ROSE-2 or on OCTA-500 6 mm (loaders only); the
  avascular-zone test on OCTAGON is described, not run (section 10).
- No test-time augmentation, no ensembles, no post-processing of network outputs.
