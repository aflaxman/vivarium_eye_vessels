# Running log: finishing the evaluation harness after the restart

Kept by the session that took the work over after the machine restarted (3 December 2026, from 00:27 UTC).
Newest entries are at the bottom. Each entry says what was looked at or run, what was expected
(the hypothesis), and what came out. Times are UTC of this machine.

## Where things stand (written last, 01:30)

- Nothing was started over and no run with a record was repeated. All 162 records, the weights and
  the simulated sets had survived the restart.
- Experiments run by this session: the self-test (38 of 38 passed); a timing of one thread
  against two under the present load (one thread is 3.5 to 4.5 times faster); the queue that the
  restart had cut off, with its own budget of 0.6 h: two of its six runs fitted, the
  full-resolution network on OCTA-500 on all labels (Dice 0.909; U-Net 0.906) and on the earlier
  simulator's set (0.795; U-Net 0.785; better filter 0.800). The four runs on ROSE-1 stay "not run".
- Hypotheses and what became of them: H1 one placeholder left, `FRNET-RAN.` (true; now a sentence
  computed from the records); H2 the few-label table of the deep complex agrees with results.json
  (true since 00:21); H3 hand-typed numbers can be stale (true: eight statements corrected, two
  omissions filled, listed below at 00:47, 00:52 and in problem 12 of the protocol); H4 no
  half-written file after the restart (true); H5 one thread beats two under load (true); "the two
  networks agree" on OCTA-500 (true on all labels; on the simulated set the full-resolution
  network is a point higher and level with the filter, where the U-Net is below it).
- The two findings that change how the baselines are read: the gain from pre-training on
  Giarratano with one to five regions depends on the learning rate for training further (there at
  3e-4, absent at 1e-3, and the rate was chosen again after test scores had been seen); and some
  pilot runs had been scored on OCTA-500 test eyes before the run sizes were fixed.
- `protocol.md`, `results.md`, `results.json` agree with the records: `code/check_protocol.py
  --data`, 102 checks, all passed (`logs/check_protocol_final.log`).

## 00:27 Taking stock (nothing run yet)

State found on disk (the task text described an earlier state: protocol.md of 00:07, results.md of 00:11):

- `protocol.md`, `results.md`, `results.json` all carry the time 00:21: the earlier session ran
  `code/report.py` and `code/fill_protocol.py` once more after its two extra deep-complex runs.
- `runs/` holds 162 records; the newest are `extra__sup__rose1_dvc__unet__steps3000` (00:19) and
  `extra__sup_pretrained__rose1_dvc__unet` (00:20), both written by `code/extra_dvc.py`
  (`logs/extra_dvc.log`).
- `logs/run_all.log` has one line: "00:20:35 147 runs queued; budget 0.6 h; threads 2". The queue was
  started a fifth time, presumably for the remaining runs of the full-resolution network, and the
  restart (about 00:22) cut it off before it wrote a record.
- The machine is idle now (load 0.5, 15 GB free).

Hypotheses to check before touching anything:

- H1. The line `ROSE-DVC-FEW-READING` named in the task is already replaced in the 00:21 protocol.md
  (section 9.3 has a paragraph "ROSE-1 deep"), but another placeholder is left: section 8 reads
  "... on all four test sets. FRNET-RAN. It was never run with few labels."
- H2. The few-label table of the deep complex in protocol.md now agrees with results.md (first look:
  0.521 / 0.682 / +0.161 in both), because fill_protocol.py reads results.json. To be verified
  number by number, with a script, for the whole protocol, not by eye.
- H3. Sentences written by hand in `code/protocol_parts/*.md` may quote numbers that are not read from
  results.json (counts such as "8 of the 15 runs", ranges such as "0.20 to 0.35"); those can be stale.

## 00:31 Is what is on disk consistent? (three checks, nothing written)

- Check 1: `report.build()` run in memory on the 162 records gives exactly the `results.json` on
  disk (all but the time stamp), and `results.md` is exactly `markdown(results.json)`.
  Result: both files are current. No record is missing from them.
- Check 2: the template `code/protocol_template.md` filled in memory with the present
  `results.json` gives exactly the `protocol.md` on disk. Result: H2 holds. Every number of the
  protocol that comes through a placeholder (376 values) agrees with results.json, the few-label
  table of the deep complex included; the disagreement named in the task belonged to the 00:07
  version and was gone at 00:21.
- Check 3: search for unfilled placeholders. Result: H1 holds. One is left, `FRNET-RAN.` in
  section 8 ("What was cut for time"). `ROSE-DVC-FEW-READING` is gone (the paragraph "ROSE-1 deep"
  of section 9.3 stands in its place).
- H4 (the restart left no half-written file): 215 JSON records in runs/, runs_superseded/ and
  runs_smoke/ parse; no `.tmp` file is left; the six weight files load into their networks; both
  simulated sets pass the layout check (500 images each). Holds.
- The saved weights are the six trained on the earlier simulator's images only; nothing trained
  on ROSE is on disk.

## 00:33 Self-test (run once)

`venv/bin/python -I code/selftest.py`: all 38 checks passed, 1.5 s, peak memory 71 MB.
Output kept in `logs/selftest_after_restart.log`. (A first attempt did not start: the wrapper
`/usr/bin/time` does not exist on this machine; the self-test itself ran once.)

Load average rose to 5.4 at 00:32: the other jobs on the machine are back.

## 00:35 Next: the numbers written by hand

H3: sentences in the template and in `code/protocol_parts/` carry numbers typed by hand (counts,
ranges, pilot values, facts about the data). They are checked one by one against the records and
the data; findings follow.

## 00:36 Experiment: one thread or two under the present load? (`code/bench_threads.py`, 25 steps each)

Hypothesis H5: with the other jobs back (load 5 to 7 on four cores) one thread is again faster
than two, as the earlier session found at 22:03 (0.13 s against 0.33 s per U-Net step).

| threads | load | U-Net, s per step (median) | full-resolution net, s per step |
|---|---|---|---|
| 1 | 5.0 | 0.130 | 0.351 |
| 2 | 7.0 | 0.479 | 1.379 |
| 1 | 6.5 | 0.128 | 0.450 |
| 2 | 6.8 | 0.605 | 1.604 |

Result: H5 holds, more strongly than before: two threads are 3.5 to 4.5 times slower than one,
because each waits for a core that another job holds. Any run made now uses one thread.

## 00:40 What the earlier session left unfinished, and the plan

1. The queue of 00:20:35 (stage 7 of `code/run_all.py`: the full-resolution network on OCTA-500,
   ROSE-1 superficial and ROSE-1 deep, on all real labels and on the earlier simulator's set; six
   runs; budget 0.6 h) wrote no record before the restart. The sentence `FRNET-RAN.` in section 8
   was waiting for it.
2. Decision: run that queue once more as it was planned, with the same budget of 0.6 h (no run is
   started after 36 minutes), with one thread (H5), as the only training process, with a guard
   that stops it above 2 GB. At 0.35 to 0.45 s per step the six runs would need about 75 minutes,
   so the budget will most likely admit three: OCTA-500 on all labels, OCTA-500 on the earlier
   simulator's set, ROSE-1 superficial on all labels. The others stay "not run" and are named in
   `runs/_not_run.json`.
   Expected (written down before the runs): on Giarratano the two networks agreed within 0.005
   Dice (0.904 / 0.899 on all labels, 0.848 / 0.846 on the simulated set). If that holds on
   OCTA-500, the full-resolution network should land near 0.906 on all labels (published for a
   network of this kind: 0.9115) and near 0.785 on the earlier simulator's set.
3. While it runs: fix the hand-written numbers (H3) and make `FRNET-RAN.` a sentence computed from
   results.json, so that the protocol is whole even if the machine restarts again.

## 00:40 Queue started (the six runs of the full-resolution network; one thread; budget 0.6 h)

`code/run_all.py --only sup_frnet,sim_frnet --budget-hours 0.6`, log `logs/run_all.log`, memory
and load every 30 s in `logs/queue_memory.log`. The process holds 0.75 GB and one thread.
Load went up to 9 at 00:46 (other jobs), so the runs are slower than measured at 00:36.

## 00:47 Result of H3: the hand-written numbers (checked against records and data while the queue runs)

Recomputed and found right (no change): the data facts of section 2 (icon of 360 pixels, rows
273-296, columns 7-21; `gt` = `thick_gt` or `thin_gt` in 39 of 39; 47 % of `thin_gt` inside
`thick_gt`; deep label 225 to 1,582 pixels, mean 828; 34 shared lines, 46 files in 12 scans); the
label fractions of section 5 (0.434, 0.066, 0.197, 0.036 real; 0.416, 0.091, 0.227, 0.382
simulated; 64 % and 37 % for the other covers); 0.082 and 0.216 centre-line pixels per pixel; the
zone of 10.6 %; the pilot values of sections 7 and 8; the two deep-complex trainings 0.600 and
0.627; "8 of the 15" from-scratch runs on the deep complex with their ranges; "23 of the 25
regions" and "all 9 images"; the thresholds at 0.05 for the foveal region; 81 to 167 grey values;
the commits of the two repositories; the parameter counts.

Found wrong or loose, and corrected in `code/protocol_template.md` and `code/protocol_parts/`:

| sentence of the 00:21 text | what the records say | now |
|---|---|---|
| ROSE-1 superficial: pre-training costs Dice "in every draw" | negative in 13 of the 15 pairs; two draws at k = 1 and 2 are +0.0005 and +0.0018 | "13 of the 15 pairs, every draw from k = 5 on"; and clDice / cl-F1@3 do not lose (+0.000 to +0.003, +0.002 to +0.007) |
| "4.5 of the 12 points" (stroke label, OCTA-500) | 0.8302 - 0.7845 = 4.6 points | filled in from results.json |
| training further makes the network worse "with one or two labelled regions" | the pilot measured k = 1 and k = 5 only; at k = 2 the test table shows a gain | "with one labelled region" |
| one image brings the U-Net "within one to three Dice points" of all labels | 1.2 (Giarratano, ten regions), 2.4 (ROSE-1), 3.4 (OCTA-500) | "1.2 to 3.4", filled in |
| pre-training "adds nothing" from one image on | OCTA-500: +0.014, +0.009, +0.010 up to k = 5 | "a point at most (OCTA-500) or nothing" |
| "about four fifths of the ring's pixels lie within three pixels of a labelled line" | 0.53 of the labelled zone as the score defines it; 0.79 once the line-free centre is taken out | says which |

Found missing, and added (these change how the few-label baseline is to be read):

1. The learning rate for training further was changed after test scores had been seen. The queue
   began with 1e-3; nine pre-trained few-label runs on Giarratano (draws 0 and 1) were scored on
   the test regions with it, then stopped and moved to `runs_superseded/finetune_lr1e-3/`.
   Against the from-scratch runs of the same draws they gave -0.007, -0.007, +0.003, -0.015 Dice
   at k = 1, 2, 5, 10: no gain. The rate was then chosen on validation parts (3e-4), which is
   clean in itself, and with 3e-4 the same two draws give +0.060, +0.022, +0.010, 0.000. So the
   gain from pre-training on Giarratano at one to five regions (+0.049, +0.038, +0.022 over three
   draws) exists at 3e-4 and not at 1e-3. The 00:21 text said only that the rate was chosen on
   validation parts. Now in section 7, in section 9.3 and in problem 8.
2. Seven pilot runs on OCTA-500 were scored on the 50 test eyes before the sizes of the runs
   were fixed (the 3,000-step run; six few-label runs of `code/pilot_few.py`). The sizes were not
   tuned to them (they are below the pilots' best), but the test eyes were looked at. Now in
   section 7 and in problem 11, with the other places where test images were seen before a
   setting was fixed.

Also made the sentences about which runs exist (the full-resolution network; the last queue)
computed from results.json in `code/fill_protocol.py`, so they cannot go stale. `protocol.md` was
written out again at 00:47: no placeholder is left; a copy of the 00:21 version is
`logs/protocol_0021_before_second_session.md`.

## 00:52 A check that can be run again: `code/check_protocol.py`

Hypothesis behind it: checking the text once by eye is not enough, because a later run changes the
records and a later edit changes a sentence. The script tests three things and exits with status 1
when one fails:

1. `results.json` is what `report.py` builds from the records now; `results.md` is its rendering.
2. `protocol.md` is the template filled with `results.json` now (395 values), no placeholder left.
3. The numbers typed by hand: each is recomputed from the run records, the small JSON files and
   the logs, written into its sentence, and the sentence is looked up in `protocol.md`. With
   `--data` the facts about the data sets are recomputed from the files as well.

First run: 88 passed, 2 failed, both real slips of the 00:21 text:

- the pilot of the step counts gave 0.8795 and 0.8925 Dice with five images; the text had rounded
  the four-digit print a second time (0.880, 0.893). Exact values 0.87949 and 0.89246: now 0.879
  and 0.892.
- "47 % of the pixels of `thin_gt` lie inside `thick_gt`": it is 47.51 % pooled over the 39
  images. Now 48 %.

After the two corrections: 90 passed, 0 failed (with `--data`).

Also checked that the one command still works after the restart: `evaluate_simulated.py
--check-only` accepts both simulated sets and names the slab mismatch of the earlier simulator's
set; its closing table prints from the stored records.

Added to section 6 what an evaluation of a simulated set costs (from the records of the earlier
simulator's set), and to `code/README.md` the order report.py, fill_protocol.py, check_protocol.py.

## 00:55 Are the splits on disk the splits that were used?

Question: `splits.json` was written at 20:54, `code/datasets.py` last changed at 21:29. Hypothesis:
the written splits are still the ones every run used.

- The file differed from what the code writes now in one entry only: the code has a seventh set,
  `rose1_svc_thick` (the same images as `rose1_svc`, for the extra run against `thick_gt`), added
  after the file was written. The six other sets are identical.
- All 120 few-label records used exactly the draws written in the file, with seed 100 + draw; all
  143 records of the tables and the extra runs were scored on exactly the written test parts; all
  runs on all labels and on simulated sets used seed 0.

Result: the hypothesis holds. `splits.json` was written again so that it carries the seventh set
(old copy: `logs/splits_2054_before_second_session.json`), and the three tests are now part of
`code/check_protocol.py` (76 checks without `--data`).

Queue: the first run (U-Net's counterpart on all OCTA-500 labels, 2,000 steps) is still training
after 16 minutes; the process gets about half a core (load 9 to 10).

## 01:04 First run of the queue: full-resolution network on all OCTA-500 labels

`sup__octa500_3m__frnet__s0`: Dice 0.9095 +- 0.0217 over the 50 test eyes, clDice 0.929,
cl-F1@3 0.962, predicted / labelled fraction 0.064 / 0.068, threshold 0.45 from the validation
part; 2,000 steps in 1,409 s (0.70 s per step: the process had half a core at load 9 to 11),
scoring 42 s.

Against the expectation written at 00:40 ("near 0.906; published for a network of this kind
0.9115"): 0.9095 is 0.003 above the U-Net of this code (0.9063) and 0.002 below the published
value. The expectation held; the two networks agree on all labels on OCTA-500 as they did on
Giarratano.

The run took 24 of the 36 minutes of the budget. The second run (the same network on the earlier
simulator's set) started at 01:04 and will need about as long; after it the budget is used up, so
the queue will end with two of its six runs: ROSE-1 superficial and ROSE-1 deep stay "not run" for
the full-resolution network. `results.json`, `results.md` and `protocol.md` were written again
with the new row; the check passes.

## 01:26 Second run, and the end of the queue

`sim__kreitner__octa500_3m__frnet__s0` (full-resolution network trained on the earlier
simulator's 450 images only, no real label): Dice 0.7948 +- 0.0247 on the 50 OCTA-500 test eyes,
clDice 0.868, cl-F1@3 0.911, predicted / labelled fraction 0.082 / 0.068, threshold 0.55 from the
simulated validation images; 2,000 steps in 1,224 s, scoring 63 s.

Against the expectation of 00:40 ("near 0.785", the U-Net's value, as on Giarratano where the two
networks were 0.001 apart): 0.795, a point higher. Half right: the order of the methods is the
same for both networks (earlier simulator < better filter < all labels), but the margin to the
filter is not. Per test eye, earlier simulator minus adaptive threshold:

| network | Dice difference (mean +- sd over 50 eyes) | eyes on which the network is better |
|---|---|---|
| U-Net | -0.016 +- 0.028 | 13 |
| full-resolution | -0.005 +- 0.027 | 19 |

So "the earlier simulator is below the best filter on OCTA-500" holds for the U-Net and is a tie
for the full-resolution network (a second training moves a row by about 0.01). The text of
section 9.3 now says so, with the numbers filled in from results.json; the 00:21 sentence "the
two networks agree where both were run, so the U-Net suffices" was too short.

The queue ended by its own rule at 01:25:57: "done in 45.8 min; not run: 4". The two OCTA-500 runs
used up the budget of 36 minutes (0.70 and 0.61 s per step at load 4 to 12, about twice the
0.35 s measured at 00:36), so the four runs on ROSE-1 were not started; they are listed in
`runs/_not_run.json` and under "Not run" in `results.md`. Peak memory of the process 1.36 GB
(`logs/queue_memory.log`), one thread, no failure. The weights of the second run
(`weights/kreitner__octa500_3m__frnet__s0.pt`) come from simulated images only; no weights of
the first run (trained on real OCTA-500 labels) were saved.

## 01:28 Closing state

- `code/report.py`, `code/fill_protocol.py` run again: `results.json` / `results.md` hold 164
  records' worth of rows (two more than at 00:21: the full-resolution network on OCTA-500); no
  earlier row changed, since the earlier records are untouched. `protocol.md` has 401 filled
  values and no placeholder.
- `code/check_protocol.py --data`: 102 checks passed, 0 failed (`logs/check_protocol_final.log`).
  One more slip of my own was caught by it on the way: I had typed "load 4 to 11", the log says 12.
- Not run, and why: the full-resolution network on ROSE-1 superficial and deep (budget); it
  was never planned with few labels.
- Open, and the experiment that would settle each:
  1. Is the gain from pre-training on the deep complex (+0.16 to +0.31 in cl-F1@3) more than
     under-training of the from-scratch runs? Run the 15 from-scratch few-label runs with 3,000
     steps (about 3 minutes each with one thread under load). Prediction from the two extra runs
     on all labels (0.744 from scratch with 3,000 steps, 0.752 pre-trained): most of the gain
     goes.
  2. How much of the Giarratano gain at one to five regions is the learning rate? It is there at
     3e-4 and absent at 1e-3 on two draws. Ten draws at both rates (half a minute a run) would
     say.
  3. The full-resolution network on ROSE-1 (four runs, about 20 minutes each under tonight's
     load, 4 to 5 on an idle machine).

## 01:31 Last check before reporting

`code/check_protocol.py --data` once more after the last edits of the text: 102 passed, 0 failed.
No process of this session is left running. Files of the harness that the self-test covers
(`metrics.py`, `datasets.py`, `filters.py`, `simset.py`) and the training code (`train.py`,
`models.py`, `experiments.py`, `run_all.py`, `report.py`, `evaluate_simulated.py`) were not
changed by this session; changed or new are `fill_protocol.py`, `check_protocol.py`,
`answer_rows.py`, `README.md`, the protocol template and its parts.


# Third session: the changes that the check of the harness calls for (3 December 2026, from 03:32 UTC)

Kept by the session that took the harness up after its check (`check/verdict_of_the_check.json`: "ready
with caveats"). Same form as above: what was looked at or run, what was expected, what came out. Newest
entries at the bottom; the summary of this session is its LAST entry ("Where things stand"). Scripts of this
session that are not part of the harness are in `revise/`; logs in `logs/` (`run_all_third_session.log`,
`queue_memory_third_session.log`). The code, the tables and the protocol as found are copied in
`logs/before_revision_0335/`.

## 03:32 Reading; state found

Read in full: the verdict (both halves), the checker's log and its scripts for caveats 1 to 5
(`filters_joint_search.py`, `filters_joint_paired.py`, `make_fake_set.py`, `dev_split_proxy.py`,
`sim_seed_and_steps.py`), `code/README.md`, `protocol.md`, every module a run passes through, the template
and the parts of the protocol, `fill_protocol.py`, `check_protocol.py`, this log, `pilot/sets.md` (read only).

State: 164 records in `runs/`, 7 weight files, both sets of the earlier simulator, the checker's five
corrections in place. Machine: three other jobs hold three of the four cores (load 3 to 5), 12 GB free. So:
one process of mine at a time, one thread, everything through one queue that skips what has a record.

Plan, in the order of the compute it needs: (1) joint filter search and the eight filter rows again;
(2) the null set, made once and evaluated once; (3) the development mode and its bar; (4) seeds, steps,
paired few-label differences in the tables; (5) the protocol. Nothing in training, metrics or splits is to
change; `train.py` gets one changed function, `record_path`, which sends records named `dev__...` to their
own folder.

## 03:38 Caveat 1: the filter search made joint

H: the two-step search of `filters._search` misses combinations that gain more from the removal of small
components (the checker's finding), and a joint search on the same grid and the same training images gives
the checker's numbers.

Change: `filters._search` now compares every combination of parameters, cut and smallest component. So that
this costs little more than before, the scores of the six component sizes come from one labelling
(`_primary_by_min_size`): for mask labels the three counts of Dice are sums over the kept components; for
centre-line labels one skeleton serves all sizes, because thinning looks at the eight neighbours of a pixel
only, so the skeleton of a mask without some components is the skeleton of the mask without them.
- Tested before use (`revise/probe_skeleton_components.py`): 1,500 random masks of four sizes, with and
  without an invalid box: the skeleton of the mask with its small components removed is identical, pixel for
  pixel, to the whole skeleton restricted to the kept components (0 differ).
- In `selftest.py` (4 new checks): the fast scores equal the plain ones exactly on 40 random cases for both
  label kinds (largest difference 0.0); on a toy problem the joint search scores higher on its search images
  than the two-step search (0.992 against 0.984), and the score it reports is the score of its winner.
- On Giarratano (`revise/probe_joint_giarratano.py`) it gives the checker's joint result to six digits:
  vesselness scales 0.5 and 1 px, beta 1, c 0.25, cut 0.15, smallest component 10; training Dice 0.867333,
  test Dice 0.867413 (two-step row: 0.865894 and 0.868425). The adaptive threshold is unchanged.
The two-step search is kept in the file as `_search_two_step`, for the tests only.

Also changed in `run_all.py`: `runs/_not_run.json` is now written as "every run of the whole plan that has no
record". Before, a call with `--only` wrote down its own stages alone; my call for the filters would have
emptied the list of the four runs of the full-resolution network that were never made.

The eight old filter records were MOVED, byte for byte, to `runs_superseded/filter_search_two_step/` under
the names `filter_twostep__<test>__<method>.json` (md5 sums: `logs/before_revision_0335/
md5_filter_records_two_step.txt`). The checker's scripts that read `runs/filter__*.json` now read the new
rows. Queue started 03:43 (`run_all.py --only filters`, one thread).

## 03:44 Caveat 2: the null set, designed before anything was scored

`code/make_null_set.py` writes `simsets/null_curves`: 300 pictures of 304 x 304 px at 9.87 um, random walks
of four width classes on noise, the four label folders, `"role": "null"` in meta.json. Decisions, all taken
before a single score existed, and none to be revisited after:
- The checker's quick set (11 training pictures of 128 px, two classes of curves) is not copied but scaled up
  to what the task asks: a few hundred pictures of the size of the real ones.
- Four classes instead of two, so that each label policy marks a subset of its own (all; traced centre lines;
  thick; large). With two classes the centre-line label holds every curve and the ROSE-1 policy cannot be
  met at the same time as the Giarratano policy.
- The four numbers of curves per picture are set so that the labels mark the share of pixels that the real
  TRAINING labels mark (measured with the harness's loaders on the training parts only,
  `revise/measure_training_labels.py` -> `revise/training_label_statistics.json`: all 0.434, large 0.066,
  thick_gt 0.156, thin_gt 0.082). Reason: a null set with arbitrary densities can be beaten by any set that
  merely has sensible label fractions; with matched fractions the row says what a test gives for curves of
  the right width and density and no anatomy at all, which is the harder floor. Widths, lengths, turns,
  brightness, blur and noise were written down once and fitted to nothing.
- Calibration (`make_null_set.py --calibrate`, 4 min): what one curve of each class adds to each label,
  four equations, three corrections on 150 whole pictures each. Result 165.8 / 40.6 / 19.7 / 26.7 curves per
  picture (fine / traced / thick / large). My first version corrected on 40 pictures twice and came out 1 to
  7 % short of the targets on other pictures (thick 0.145 for 0.156); with 150 pictures and three rounds the
  check sample gives 0.435, 0.066, 0.158, 0.081. The set itself (other pictures again): 0.4365, 0.0673,
  0.1605, 0.083.
- `make_null_set.py --check` makes the first five pictures again and finds them identical to the files;
  `evaluate_simulated.py --check-only` accepts the set and warns of device (generic) and slab.
A picture of two images and the four labels of the first: `sheets/null_set_first_look.png` (nothing of ROSE).

## 03:50 Caveat 3: the development mode, tried in a shadow copy before the real folder

Code: `experiments.simulated(..., part="dev")` scores on the real training and validation parts;
`experiments.filter_dev` applies a filter's stored parameters there; records are named `dev__...` and
`train.record_path` puts every such name into `runs_dev/`; a network that one mode trained is scored by the
other from its saved weights after the weights are shown to be that network (same threshold and same score
on the simulated validation images, or nothing is written). `evaluate_simulated.py --dev`, `--seeds`.
`report_dev.py` writes `results_dev.md` and `results_dev.json`.

E (`revise/test_dev_path.py`, with OCTA_EVAL_ROOT on a copy, `revise/shadow`, so that nothing real is
touched; trainings of 40 steps):
1. H: the earlier simulator's saved U-Net scored on the Giarratano development part gives what the checker
   measured with his own lines (Dice 0.837 +- 0.033, clDice 0.869, n = 30). O: 0.8369 +- 0.0325, 0.8687,
   n = 30, no training, record in `runs_dev/`, images exactly files 1-30.
2. H: a set first seen by the development mode and later asked for in test mode gives, from its saved
   weights, exactly what a run trained for the test part gives. O: 25 of 25 per-image Dice values and the
   threshold identical (largest difference 0.0).
3. H: two seeds are pooled as mean and SD over seeds. O: 0.5574 and 0.6467 -> 0.602 +- 0.063, with the mean
   spread over images in brackets; the test tables are not touched by the second seed.
First look at the two parts: on Giarratano the validation part (9 regions) is harder and noisier than the
training part for every method (earlier simulator 0.823 +- 0.056 against 0.843 +- 0.012), so the tables give
the primary score on the whole development part and on each part.

## 04:06 The eight filter rows of the joint search

Queue `run_all.py --only filters`, one thread, 22.9 minutes at load 3 to 5 (12 of them for the vesselness row
of the deep complex: 1,170 combinations x 13 cuts x 10 images, one skeleton each).

| set | filter | training score, two steps -> joint | test score, two steps -> joint | smallest component |
|---|---|---|---|---|
| Giarratano (Dice) | adaptive threshold | 0.8598 -> 0.8598 | 0.8403 -> 0.8403 | 3 px, same parameters |
| Giarratano | vesselness | 0.8659 -> 0.8673 | 0.8684 -> 0.8674 | 10 px |
| ROSE-1 superficial (Dice) | adaptive threshold | 0.7094 -> 0.7132 | 0.7029 -> 0.7100 | 40 px |
| ROSE-1 superficial | vesselness | 0.7375 -> 0.7440 | 0.7227 -> 0.7346 | 20 px |
| ROSE-1 deep (cl-F1@3) | adaptive threshold | 0.2335 -> 0.3629 | 0.2549 -> 0.3644 | 40 px |
| ROSE-1 deep | vesselness | 0.2906 -> 0.3800 | 0.2910 -> 0.3784 | 40 px |
| OCTA-500 (Dice) | adaptive threshold | 0.7942 -> 0.8142 | 0.8003 -> 0.8133 | 40 px |
| OCTA-500 | vesselness | 0.7901 -> 0.8104 | 0.7939 -> 0.8105 | 20 px |

- H held: the six rows that the checker searched jointly come out with his parameters, training scores and
  test Dice to four digits (`check/out/filters_joint_search.json`).
- New, not searched by the checker: the deep complex. Both rows gain 9 to 11 points of cl-F1@3 (better on 9
  and 8 of the 9 test images): removing components under 40 px clears the specks outside the labelled ring,
  which the two-step search never tried together with other cuts.
- The best filter of each set, chosen by the score on the TRAINING images (no test image decides):
  vesselness on Giarratano, ROSE-1 superficial and ROSE-1 deep, adaptive threshold on OCTA-500. By test score
  the same four would be picked.
- Four rows end at the largest component size of the grid (40 px). E (`revise/probe_dvc_min_size.py`,
  training images only, parameters and cut kept, sizes up to 640 px): ROSE-1 superficial peaks inside the
  grid (adaptive 0.713 at 40 px, 0.695 at 80); deep complex, vesselness: 0.380 at 40 px, 0.360 at 80; deep
  complex, adaptive threshold: 0.363 at 40 px, 0.397 at 80, 0.297 at 160. So on the deep complex a longer
  grid would probably lift the best filter by about two points. NOT done: the task asks for the joint search
  on the grid as it is, and lengthening it is a further choice made with test rows in view. Written into
  the protocol (section 11, point 13) and into what is left open.

## 04:21 The null set without real labels: the four rows

Queue `run_all.py --only sim_null,few_null,dev_bar` from 04:06, one thread; four U-Net runs of 2,000 steps
on the 270 training pictures of the null set, 198 to 216 s each, peak memory 0.9 GB.

Expected before the runs (the checker's quick null set as the yardstick: 0.714 Giarratano, 0.606 ROSE-1
superficial, 0.388 OCTA-500, 0.150 cl-F1@3 ROSE-1 deep): higher than the quick set on Giarratano and
OCTA-500, because the labels have the density of the real ones (the quick set's `all` label marks 14 % of
the pixels, the real one 43 %), and below the earlier simulator everywhere.

| test | NULL SET | earlier simulator (seed 0) | earlier simulator minus null set, per test image | checker's quick null set |
|---|---|---|---|---|
| Giarratano, Dice / clDice / cl-F1@1 | 0.852 / 0.889 / 0.942 | 0.846 / 0.879 / 0.933 | Dice -0.005 +- 0.015 (better on 10 of 25); clDice -0.010 (3 of 25) | 0.714 / 0.749 |
| ROSE-1 superficial, Dice / clDice / cl-F1@3 | 0.536 / 0.414 / 0.554 | 0.671 / 0.589 / 0.838 | Dice +0.136 +- 0.061 (9 of 9) | 0.606 / 0.522 / 0.842 |
| OCTA-500, Dice / clDice | 0.613 / 0.610 | 0.785 / 0.862 | Dice +0.172 +- 0.062 (50 of 50) | 0.388 / 0.430 |
| ROSE-1 deep, cl-F1@3 | 0.181 | 0.155 | -0.026 +- 0.018 (1 of 9) | 0.150 |

Outcome against the expectation:
- Giarratano: NOT as expected. The null set is not below the earlier simulator; it is level with it in Dice
  (half a point higher, within what seeds do) and ahead in clDice and cl-F1@1 on 22 and 23 of the 25
  regions. Both are below the vesselness filter (0.867). So the label-free row on Giarratano cannot credit a
  simulator's anatomy: bright ridges of capillary width at the right density are all it takes. This is the
  finding of this session that changes how the bar is read.
- OCTA-500: as expected, and it is the test that separates: 17 points, every eye. The null network finds half
  of the labelled vessels (cl-rec@3 0.51) with a precision of 0.92 and marks 0.033 of the pixels for 0.068.
- ROSE-1 superficial: the null set is 13.5 points below the earlier simulator, but LOWER than the checker's
  quick set (0.536 against 0.606; cl-F1@3 0.554 against 0.842). Reason, read from the fractions: here only a
  third of the curves is traced, the fine class is not, and the network leaves most real capillaries out
  (predicted 0.086, labelled 0.185, cl-rec@3 0.41); in the quick set every curve is traced. The floor of
  this test depends on the null set's label rule, and the higher floor is the checker's.
- ROSE-1 deep: null set above the earlier simulator; the test says nothing, as known.

Decision kept: the null set is NOT changed and no second null set is added to the tables. The design was
fixed before any score; making it again until it scores higher on ROSE-1 superficial would fit the floor to
the test. The protocol gives the checker's numbers beside the row and says to hold a simulator against the
higher of the two floors there.

## 04:29 The null set with few labels (Giarratano, 15 runs); the pair on the same draws

The stored from-scratch runs were found and not repeated; 15 runs were trained further from the null set's
network on exactly their draws (24 to 46 s each). Dice, mean over the three draws:

| k | from scratch | after the null set (to scratch) | after the earlier simulator (to scratch) | earlier simulator minus null set, same draws (per draw) |
|---|---|---|---|---|
| 1 | 0.794 | 0.802 (+0.009 +- 0.009) | 0.843 (+0.049 +- 0.034) | +0.041 +- 0.031 (+0.075, +0.033, +0.013) |
| 2 | 0.823 | 0.834 (+0.011 +- 0.009) | 0.860 (+0.038 +- 0.028) | +0.026 +- 0.021 (+0.020, +0.009, +0.050) |
| 5 | 0.854 | 0.865 (+0.011 +- 0.014) | 0.876 (+0.022 +- 0.029) | +0.011 +- 0.015 (+0.015, -0.005, +0.024) |
| 10 | 0.887 | 0.887 (+0.000 +- 0.008) | 0.883 (-0.004 +- 0.007) | -0.004 +- 0.009 |
| 20 | 0.894 | 0.891 (-0.002 +- 0.002) | 0.890 (-0.004 +- 0.002) | -0.001 +- 0.001 |

Expected (from the checker's quick null set: -0.3 to -2 points against scratch at every k; earlier simulator
minus quick null set +0.052 +- 0.019 at k = 1): a loss against scratch and a clear distance to the earlier
simulator. Outcome: half as expected.
- This null set does not lose to scratch; it gains about a point at k = 1, 2, 5. So part of the earlier
  simulator's gain there is not anatomy. A null set's pre-training is not worth the same whatever its labels.
- The earlier simulator stays ahead of it with one and two regions in every draw (+4.1 and +2.6 points), in
  two of three draws with five (+1.1), and not from ten on. With few labels Giarratano tells the two apart,
  which it cannot do without labels; three draws leave the size uncertain by nearly its own amount.
- The paired difference does not have a smaller spread than the differences to scratch here (0.031 at k = 1
  against 0.009 and 0.034); the checker's 0.02 against 0.03 was for his quick set. The protocol therefore
  says only what the pairing removes (what a draw's images do to every network), not that it is sharper.
- The null set's network is worse after one labelled region (0.802) than before any (0.852): training
  further on one region undoes what it knew, more clearly than for the earlier simulator (0.843, 0.846).

## 04:33 The bar of the development mode (19 records, no training); first full rebuild and check

`run_all.py --only dev_bar` (part of the queue that ended 04:32, 25.9 minutes for its 38 runs, no failure):
the eight filters with their stored parameters, the seven saved networks of the earlier simulator (U-Net on
four tests, full-resolution network on two, stroke label on OCTA-500) and the four of the null set, scored
on the real training and validation parts: 3 to 52 s per network, 3 minutes in all. Every network was first
shown to be the one of its test-part record (same threshold and same score on the simulated validation
images); none was refused.

H: the saved networks score on the development parts what the checker measured with his own lines
(`check/out/dev_split_proxy.log`). O: the same to three digits in all six cases he ran (Giarratano U-Net
0.837, full-resolution 0.838; OCTA-500 0.788, 0.798, stroke label 0.831; ROSE-1 superficial 0.687).

Primary score, whole development part / validation part (test part in brackets):

| set | best filter (by training score) | NULL SET, U-Net | earlier simulator, U-Net | all labels, U-Net, validation part |
|---|---|---|---|---|
| Giarratano, Dice | 0.861 / 0.848 (0.867) | 0.842 / 0.826 (0.852) | 0.837 / 0.823 (0.846) | 0.884 |
| OCTA-500, Dice | 0.812 / 0.802 (0.813) | 0.615 / 0.604 (0.613) | 0.788 / 0.787 (0.785) | 0.909 |
| ROSE-1 superficial, Dice | 0.740 / 0.719 (0.735) | 0.509 / 0.499 (0.536) | 0.687 / 0.668 (0.671) | 0.772 |
| ROSE-1 deep, cl-F1@3 | 0.367 / 0.353 (0.378) | 0.190 / 0.177 (0.181) | 0.168 / 0.157 (0.155) | 0.591 |

- The development parts give the picture of the test parts: over the 15 rows of the bar the two differ by
  -0.027 to +0.016, by 0.008 or less for half of them, and filter, null set and earlier simulator stand in
  the same order on both wherever two are more than a point apart (11 pairs; now a check).
- Giarratano on the development part repeats the finding of the test part: null set 0.842, earlier simulator
  0.837 (per region +0.005 +- 0.014, null set better on 17 of 30).
- The filter is optimistic on the training part, as said in the tables: Giarratano 0.867 there against 0.848
  on the validation part; but the validation part is harder for every method on that set (earlier simulator
  0.843 against 0.823), so the filter's optimism cannot be read off that difference.
- "All real labels" has no development score. What exists is the score that chose its threshold on the
  validation part (`select_score` of its record); it is in the tables as "validation part only".

Then, for the first time in the real folder: `report.py --pair kreitner nullcurves`, `report_dev.py`,
`fill_protocol.py`, `check_protocol.py --data`: 148 checks, all passed (with the checks added today; the
count will rise with the last ones). `results.md`, `results.json`, `protocol.md` are consistent with the
records again from 04:33 (they were stale from 03:43, when the filter records were replaced, until then).
The pair is remembered in `runs/_few_label_pairs.json`, so every later `report.py` gives the same tables.

Queue now: `run_all.py --only dev_seeds` with a budget of 33 minutes (no run is started after that): the
U-Net of the earlier simulator and of the null set with seeds 1 and 2, development parts only, Giarratano
and OCTA-500 first. This stage is not part of the plan (never listed as "not run"); what it does not reach
can be run later with the same command.

## 04:40 Checks made while the seed runs train

- Nothing old was changed. Against the checker's own copy of the folder (01:57): of the 165 files of `runs/`
  that it holds, 157 are identical byte for byte and 8 differ, the eight filter records; those eight lie
  byte for byte in `runs_superseded/filter_search_two_step/`. The seven weight files of the earlier
  simulator are identical. `splits.json`, `metrics.py`, `datasets.py`, `models.py` are identical to the
  copies of 03:35; `train.py` differs in `record_path` alone.
- H: a weights file that is not the network of its record is refused by the development mode.
  E (`revise/test_refusal.py`, shadow copy): the record's score on the simulated validation images changed by
  0.01, as if the set had changed under its tag. O: refused with a sentence that says so; no record written.
- The command itself in development mode, in the shadow copy, for the earlier simulator (all records exist,
  nothing is trained): it prints the set beside the bar and writes the tables. Refused before anything is
  read or trained, each with a sentence: `--dev --few-labels`; `--few-labels` without seed 0; `--few-labels`
  without the U-Net; a seed that is not a whole number; the tags `scratch` and `a__b`.
- `selftest.py`: 59 of 59 (`logs/selftest_third_session.log`; 38 before; the 21 new ones test the joint
  search, the null set, where records go, the seeds of the command, the pooling of seeds, the naming of a
  null set and the pairing of two sets on the same draws).
- Made `report.py` write the development tables as well, so that the three steps of the README
  (`report.py`, `fill_protocol.py`, `check_protocol.py`) stay the whole sequence after any run; and made the
  sentence of section 4 on seeds in the test tables follow the records, so that a later run with
  `--seeds` in test mode does not make the check fail on a sentence that was true today.
- A table "every set on one line" in `results_dev.md`, for the choice among many sets.

## 05:07 Seeds of the bar on the development parts (10 runs); final rebuild

`run_all.py --only dev_seeds`, budget 33 minutes: 10 of its 16 runs were made (34.4 minutes, no failure, peak
memory 1.3 GB), in the order planned: Giarratano and OCTA-500 with seeds 1 and 2, then ROSE-1 superficial with
seed 1, for the earlier simulator and for the null set. Not reached: ROSE-1 superficial seed 2, ROSE-1 deep
seeds 1 and 2 (6 runs; the same command makes them). These runs score the development parts only; no test
image was read, and the test tables keep one seed per row.

Primary score on the whole development part, per seed:

| set | earlier simulator, seeds 0 / 1 / 2 | SD | null set, seeds 0 / 1 / 2 | SD |
|---|---|---|---|---|
| Giarratano | 0.837 / 0.839 / 0.841 | 0.002 | 0.842 / 0.834 / 0.834 | 0.004 |
| OCTA-500 | 0.788 / 0.791 / 0.793 | 0.002 | 0.615 / 0.598 / 0.622 | 0.012 |
| ROSE-1 superficial | 0.687 / 0.688 | 0.001 | 0.509 / 0.532 | 0.016 |

- H (from the checker's three seeds on the test parts: SD 0.002 to 0.003): the same on the development
  parts. O: yes for the earlier simulator (0.001 to 0.002). NOT for the null set: its trainings differ by
  0.004 to 0.016, up to 2.4 points between two seeds. A set of random curves pins the network down less. So
  the null row is a floor known to a point or so; said in the protocol (9.4, 11.7), the tables and the README.
- Giarratano with three seeds each: null set 0.836 +- 0.004, earlier simulator 0.839 +- 0.002. Level, as on
  the test part with one seed (0.852 and 0.846); with seed 0 alone the null set is ahead, with seeds 1 and 2
  behind.

Final sequence in the real folder: `selftest.py` 59 of 59; `report.py` (writes the test tables and the
development tables); `fill_protocol.py` (643 values, no placeholder left); `check_protocol.py --data`: 159
passed, 0 failed, exit 0 (`logs/check_protocol_third_session.log`; 102 before this session). The command once
more in the real folder, `evaluate_simulated.py --set simsets/null_curves --tag nullcurves --nets unet --dev
--seeds 0,1 --tests giarratano,octa500_3m`: every record exists, nothing trained, tables written, the check
still passes.

## Where things stand (third session, written last, 05:10)

Done, in the harness itself:
1. Best filter. `filters.py` searches parameters, cut and smallest component jointly; the eight filter rows
   were made again; the old records are kept as `runs_superseded/filter_search_two_step/filter_twostep__*`.
   Best filter by training score, two steps -> joint: Giarratano vesselness 0.868 -> 0.867; ROSE-1
   superficial vesselness 0.723 -> 0.735; OCTA-500 adaptive threshold 0.800 -> 0.813; ROSE-1 deep
   vesselness 0.291 -> 0.378 (cl-F1@3). On OCTA-500 the earlier simulator is 2.9 points (U-Net) and 1.8
   points (full-resolution network) below the filter; "level with it" is gone from the protocol.
2. Null set. `code/make_null_set.py` -> `simsets/null_curves` (300 pictures, four label policies, label
   fractions of the real training parts, `"role": "null"`); rows named NULL SET in every table. Test parts,
   U-Net: Giarratano 0.852, ROSE-1 superficial 0.536, OCTA-500 0.613, ROSE-1 deep 0.181 (cl-F1@3). Level
   with the earlier simulator on Giarratano; 17 points below it on OCTA-500. Few labels on Giarratano:
   about a point above scratch at k = 1, 2, 5; the earlier simulator is +0.041, +0.026, +0.011 above it on
   the same draws.
3. Development mode. `evaluate_simulated.py --dev`: real training and validation parts, records
   `runs_dev/dev__*.json`, tables `results_dev.md` / `.json`, no few-label runs, no test image. Its bar
   (whole development part): best filter 0.861 / 0.740 / 0.812 / 0.367 (optimistic on the training part;
   validation part 0.848 / 0.719 / 0.802 / 0.353), null set 0.836 / 0.521 / 0.611 / 0.190, earlier
   simulator 0.839 / 0.687 / 0.791 / 0.168 (Giarratano / ROSE-1 superficial / OCTA-500 / ROSE-1 deep).
4. Seeds and steps. `--seeds`; one record per seed; the tables pool the seeds of a set at one number of
   steps and give mean and SD over seeds; every row of every table states its steps (2,000 for a simulated
   set, unchanged).
5. Few labels. `report.py --pair A B`: the difference between two sets on the same draws, remembered for
   later rebuilds.
6. Protocol. The sentence on the deep-complex label is exact now; section 6 says that label rules come
   from training parts only; sections 1, 4, 5, 6, 7, 8, 9.1, 9.3, 9.4 (new) and 11 (points 7, 9, 11, 13)
   say what holds now.

Findings that the pilot should know before it reads a number:
- Without labels, Giarratano cannot tell the earlier simulator from a set without anatomy. OCTA-500 can.
  On ROSE-1 superficial the floor depends on the null set's label rule (0.536 here, 0.606 for the
  checker's quick set, which also reaches the earlier simulator in cl-F1@3).
- A null row moves by a point or so between seeds; the earlier simulator's by 0.002.
- The filter's development score is optimistic on the training part; read it on the validation part.

Not done (also in the report of this session):
- The grid of the smallest component was not lengthened. Both filter rows of ROSE-1 deep end at its largest
  size (40 px); on training images 80 px would lift the adaptive threshold from 0.363 to 0.397.
- No second null set. The checker's rule (every curve traced) gives the higher floor on ROSE-1 superficial.
- Seeds of the bar: ROSE-1 superficial seed 2 and ROSE-1 deep seeds 1 and 2 on the development parts
  (`run_all.py --only dev_seeds` makes them); no further seed on any test part, on purpose.
- `--few-labels` continues the network of seed 0 only.
- No option for the number of steps: every set is trained for 2,000.
- No pilot set was evaluated; `pilot/` was only read.
- As before this session: the full-resolution network on ROSE-1, ten draws on Giarratano, the checks of the
  OCTA-500 copy against the official files.

No process of this session is left running. Nothing of ROSE was written but numbers; the one picture made
(`sheets/null_set_first_look.png`) shows the null set only; the weights saved today (4 of the null set, 10
of the seed runs) come from simulated images alone.

Note on `revise/`: the shadow copy that `test_dev_path.py` and `test_refusal.py` ran in (a folder with links
to `data`, `restricted` and `research`, a link to `eval/code` and copies of `runs/`, `runs_dev/` and
`weights/`, named by OCTA_EVAL_ROOT) was removed at the end; the two scripts refuse to run without one.

# Fourth session: verification of the third session's changes (3 December 2026, 05:11 to 06:55 UTC)

Kept by the session that verified the changes above before the pilot is scored. Its full log, with every hypothesis,
run and outcome, is `verify/worklog.md` (summary in its last entry); scripts in `verify/`, outputs in `verify/out/`.
Nothing of the third session's records, weights, sets or splits was changed (checksums before and after:
`verify/out/md5_before_my_corrections.txt`, `verify/out/md5_after_my_corrections.txt`).

What was found, in one paragraph. The numbers hold: the eight filter rows come out of a joint search written from
scratch, and out of `filters.py` as it stands; the null set is what its script makes, file for file, and its Giarratano
row trains again to the last digit; all 29 development records hold the scores of training and validation images and
of no test image; the development mode run on the earlier simulator's set under a new tag gives the bar, with
identical weights; the described sequence rebuilds the five files from a clean start. The faults were in what happens
around the numbers, and were corrected in `code/` (ten files; every changed line in `verify/out/corrections.diff`):
- a tag whose records came from another set, or from the same folder before it was changed, returned the old rows
  without a word, and a further seed would have been pooled with them (now refused before anything is trained: new
  records carry `sim_fingerprint`, and every record of a tag is compared with the folder given);
- an unknown network and an oversized seed were not refused before training;
- the sentence of section 8 on the bar's records counted every development record, so the first new set made it false;
- three sentences on the seed-0 network quoted the pooled row, and the README promised a warning that does not come
  when a seed is added to a baseline in test mode;
- `report.py --forget-pairs` made `check_protocol.py` crash;
- a second set with `"role": "null"` and an earlier tag took the null set's place in the summaries and the protocol.
After the corrections: `selftest.py` 68 of 68, `check_protocol.py --data` 164 passed, 0 failed; the tables are
unchanged in content, the protocol differs in one paragraph of section 6.
