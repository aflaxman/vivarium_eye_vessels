# Verification of the pilot's report (`pilot/results.md`)

Made on 3 December 2026 (10:21 to 11:17 UTC) by a second person, on the report, its log and the harness's
records as the colleague left them at 10:19. Scripts: `pilot/verify/` (section 9 lists them); their outputs:
`pilot/verify/out/`; logs: `pilot/verify/logs/`; the trail of the work, with every hypothesis and what came of
it, is appended to `pilot/runs_log.md` below a marked line (the colleague's part of that file is unchanged).
Every number below was computed by those scripts on this machine; the tables and the numbers in the sentences
are written from their outputs by `verify/v9_write_report.py`, not typed. The colleague's summary was used for
orientation only. Development parts only: no script of this verification has a path to a test part.

Names as in the report: `physics` is the thin-volume instrument, `export` the picture-plane instrument; a
"point" is 0.01 of a score.

## Verdict

**The numbers stand, the run kept its rules, and several of the report's readings go further than its
numbers.** Accept the report as the shake-down of the path and as the "before" measurement, with the
corrections of section 7. Draw no conclusion from it on a capillary design, on an instrument, on the thin
twigs, or on why the OCTA-500 rows are low.

1. **Numbers.** Of 1,165 cells of the report's tables (2,038 numbers), made again with code of my
   own from the run records and from the saved weights, 1,164 agree; the one that differs is a reading
   that is not defined for its network (section 1). The 16 rows of the colleague's summary and
   75 sentences that carry numbers of their own agree as well.
2. **Rules.** Every one of the 20 records was trained on the pilot set it names (fingerprint of the files as
   they are now), took its threshold from that set's 12 validation pictures (chosen again from the weights:
   the same in 20 of 20) and scored exactly the real training and validation parts. No test image
   is scored, no real label entered a training on simulated pictures, no few-label run and no test-mode run
   exist, no ROSE file is opened by the reverse test, no weights of a network that saw ROSE exist (sections
   2 and 5).
3. **A run trained again.** Two, from scratch: both seeds of `trees_export_svc` on OCTA-500, the pair behind
   the report's "4.7 points between seeds". Both come out bit for bit: 150 of 150 images identical in every
   score, and the weight files hold the same numbers. The two networks of the reverse test, trained again on
   the open labels alone, are bit for bit the colleague's as well (section 3).
4. **Effects.** None of the four is established in its size; what stands and what does not is in section
   4.4. On OCTA-500, where every set carries the same label, the differences between sets are differences
   of how much each network marks on real images: with the two networks of a pair marking equally much, three
   of the seven differences change their sign, three shrink to about a point or less, and the seventh is nil
   before and after. The report's yardstick (the 4.7 points between the two trainings of one set) is itself
   that quantity: at equal marked fractions those two trainings are 0.2 and 0.0 points apart.
5. **What the evidence does not carry** (section 6.2): that the `large` label is the likeliest cause of the
   low OCTA-500 rows; that the sign of the capillaries' effect is "safe"; that the design effect is "likely";
   that the twigs change "about a point" if anything; counts "better on N of M images" as support for a
   difference between sets (two trainings of ONE set give 150 of 150); the size of the margin over the null
   set on ROSE-1 superficial.
6. **Found on the way** (sections 4.5 and 2): the thin-volume deep network never gives a pixel an output
   above 0.758, and its row (0.444 at the threshold 0.70) would read 0.010 one step of the
   grid higher; and a network loaded from its weights file is not, to the last digit, the network that was
   scored after training, because of its memory format, which matters to the harness's test mode.

## 1. The tables, made again (task 1)

Own code throughout. The run records are read as JSON; nothing of the harness or of `pilot/runs_work` is
imported and `pilot/results.json` is not read (`v1_tables_from_records.py`). For the tables that come from
saved weights the networks were applied again with my own readers of the real development parts and of the
sets, my own standardisation and my own scores, written from the definitions of the protocol (the centre-line
tolerance by dilation with a disc where the harness uses distance transforms); of the harness only the
definition of the network is imported (`vlib.py`, `v4_rescore.py`, `v5_reverse_apply.py`). The report's tables
are parsed from the markdown, each cell is taken apart into its numbers, and each number is held against mine:
at its printed precision for the tables from records, within 1.5 units of its last printed digit for the
tables from weights (a network loaded from its file can put a pixel at the threshold on the other side:
section 2; the largest deviation found in a cell that agrees is half a unit).

| tables of the report | made again from | cells | numbers in them | agree |
|---|---|---|---|---|
| 3.1 to 3.4: the rows of the four tests and their differences to the bar on the same images | the run records | 395 | 734 | 395 |
| 4: spread between seeds | the run records | 30 | 44 | 30 |
| 5: the factors (one set minus another) | the run records | 80 | 186 | 80 |
| 9.1: the short table of the answer | the run records | 16 | 25 | 16 |
| 12: the jobs | the job log of the queue | 22 | 176 | 22 |
| 6: how much a network marks (four tables) | the weights of the 20 networks of the pilot and of the bar's 9 U-Nets of seed 0 | 261 | 319 | 260 |
| 8: what is marked and missed (four tables) | the same weights | 216 | 327 | 216 |
| 7.1, 7.2: the reverse test | the two weight files of the reverse test | 145 | 227 | 145 |
| all tables | | 1165 | 2038 | 1164 |
| the 16 rows of the colleague's structured summary (five strings each) | the run records | 80 strings | 604 | 80 |
| sentences of the text that carry numbers of their own (ranges, margins, shares) | records and weights | 75 fragments | | 75 found as computed |

- The one cell that differs: section 6, ROSE-1 deep, `units_physics_dvc`, "Dice when it marks as many pixels
  as the label": 0.310 printed, 0.320 mine. This network's output has a flat top
  (section 4.5), so "its most probable pixels" is a draw among equals; the colleague's own log found the
  reading to move by 0.015 in an image under another order. The reading is not defined for this network; the
  report says of the column that it "says little on this test". Not an error of arithmetic.
- Definitions used, as the report states them: best filter = the one whose search reached the higher score on
  the training images; a row with several seeds = the mean of the seeds' means; a difference on the same
  images takes a row with several seeds as its mean over the seeds, image by image; "a / b" of section 5 is
  over the common seeds.
- Negative control of the comparison: three errors planted in a copy of the report (the score of one seed, a
  count "better on", a range between seeds) are found, and nothing else is flagged.
- The sentences: 75 fragments of the text (the ranges and margins of sections 2 to 8) were written
  again with my numbers in the report's own wording and looked up in the text (`v7_prose.py`):
  75 are found as computed. The 16 rows of the structured summary
  (`runs_work/logs/structured_rows.json`): 80 strings, 604 numbers, all agree
  (`v7_summary_rows.py`).

## 2. Every record: what was trained on, where the threshold came from, what was scored (task 2)

By the records' own statements and by content (`v2_records_audit.py`, `v4_rescore.py`,
`v4b_memory_format.py`). 20 checks per record; all hold for 20 of 20
records.

| set | test | seed | stage of the queue | threshold: record / chosen again from the 12 simulated validation pictures | its score there: record / mine | development images scored (no test identifier) | largest difference to the record in any score of any image, network loaded from its file: as it is / in channels last | images identical in every score (channels last) |
|---|---|---|---|---|---|---|---|---|
| mesh_physics_svc | OCTA-500 | 0 | i | 0.5 / 0.5 | 0.8334 / 0.8334 | 150 | 2.2e-03 / 0.0e+00 | 150 of 150 |
| mesh_physics_svc | ROSE-1 superficial | 0 | i | 0.4 / 0.4 | 0.7847 / 0.7847 | 30 | 1.7e-04 / 0.0e+00 | 30 of 30 |
| meshnotwigs_physics_svc | OCTA-500 | 0 | i | 0.5 / 0.5 | 0.8303 / 0.8303 | 150 | 9.6e-04 / 0.0e+00 | 150 of 150 |
| meshnotwigs_physics_svc | ROSE-1 superficial | 0 | i | 0.45 / 0.45 | 0.7827 / 0.7827 | 30 | 9.0e-05 / 0.0e+00 | 30 of 30 |
| trees_export_svc | Giarratano | 0 | ii | 0.5 / 0.5 | 0.9613 / 0.9613 | 30 | 0.0e+00 / 0.0e+00 | 30 of 30 |
| trees_export_svc | OCTA-500 | 0 | i | 0.5 / 0.5 | 0.8580 / 0.8580 | 150 | 9.2e-04 / 0.0e+00 | 150 of 150 |
| trees_export_svc | OCTA-500 | 1 | iv | 0.5 / 0.5 | 0.8596 / 0.8596 | 150 | 4.4e-04 / 0.0e+00 | 150 of 150 |
| trees_export_svc | ROSE-1 superficial | 0 | i | 0.5 / 0.5 | 0.9331 / 0.9331 | 30 | 2.2e-04 / 0.0e+00 | 30 of 30 |
| trees_export_svc | ROSE-1 superficial | 1 | iv | 0.5 / 0.5 | 0.9337 / 0.9337 | 30 | 6.8e-04 / 0.0e+00 | 30 of 30 |
| trees_physics_svc | OCTA-500 | 0 | i | 0.5 / 0.5 | 0.8446 / 0.8446 | 150 | 8.2e-04 / 0.0e+00 | 150 of 150 |
| trees_physics_svc | ROSE-1 superficial | 0 | i | 0.5 / 0.5 | 0.8853 / 0.8853 | 30 | 2.2e-04 / 0.0e+00 | 30 of 30 |
| units_export_dvc | ROSE-1 deep | 0 | iii | 0.95 / 0.95 | 0.7005 / 0.7005 | 30 | 1.6e-03 / 0.0e+00 | 30 of 30 |
| units_export_svc | Giarratano | 0 | ii | 0.5 / 0.5 | 0.9621 / 0.9621 | 30 | 0.0e+00 / 0.0e+00 | 30 of 30 |
| units_export_svc | OCTA-500 | 0 | i | 0.5 / 0.5 | 0.8325 / 0.8325 | 150 | 1.5e-04 / 0.0e+00 | 150 of 150 |
| units_export_svc | OCTA-500 | 1 | iv | 0.5 / 0.5 | 0.8388 / 0.8388 | 150 | 9.3e-04 / 0.0e+00 | 150 of 150 |
| units_export_svc | ROSE-1 superficial | 0 | i | 0.45 / 0.45 | 0.8089 / 0.8089 | 30 | 1.5e-04 / 0.0e+00 | 30 of 30 |
| units_export_svc | ROSE-1 superficial | 1 | iv | 0.5 / 0.5 | 0.8106 / 0.8106 | 30 | 2.3e-04 / 0.0e+00 | 30 of 30 |
| units_physics_dvc | ROSE-1 deep | 0 | iii | 0.7 / 0.7 | 0.4518 / 0.4518 | 30 | 1.8e-04 / 0.0e+00 | 30 of 30 |
| units_physics_svc | OCTA-500 | 0 | i | 0.45 / 0.45 | 0.8070 / 0.8070 | 150 | 5.9e-04 / 0.0e+00 | 150 of 150 |
| units_physics_svc | ROSE-1 superficial | 0 | i | 0.4 / 0.4 | 0.7885 / 0.7885 | 30 | 8.9e-05 / 0.0e+00 | 30 of 30 |

- **Trained on.** Each record names its pilot set and the stage `simulated_dev`; the fingerprint it carries is
  the fingerprint of that folder made again now by my own recipe (name and bytes of every picture and of every
  label file of its policy); all 8,082 files of the sets are the files of the check's list of after
  its mend. 116 pictures trained on, 12 for the threshold (the eyes 6030 to 6032), 2,000 steps, batch 4, one
  thread, the U-Net; trained in the call that wrote the record (no saved network was loaded). The share of
  pixels of each set's training target, read by my own reader, is the record's (difference 4e-16): the label
  policies are the ones stated (thick or thin for ROSE-1 superficial, the lines grown by a pixel for the deep
  slab).
- **No real label in a training.** By the code that ran (the harness's 35 code files are, by
  checksum, those of the harness's verification; the 20 job logs each show one call in DEVELOPMENT mode with
  exit 0) and by the two trainings made again from the set alone, which give the records and the weights bit
  for bit (section 3). The other 18 were not trained again; what holds for them is the same command, the
  same code, and a threshold and scores that their weights give again.
- **Threshold.** Chosen again from each network's weights on the 12 simulated validation pictures by the
  protocol's rule: the record's threshold in 20 of 20, its score there to 6.9e-06. In
  2 of the 20 records the threshold is also the best of the grid on the real labels (the two
  deep ones, where the simulated pictures give that threshold as well); in the 18 others it is not, as it
  would be had a real label chosen it.
- **Scored.** Each record lists exactly the training and validation identifiers of my own split table (typed
  from section 2 of the protocol), in order, and no test identifier; the labelled fraction of every image of
  every record is that of the real development image of that name, read by my own reader (difference 0.0).
  Every score of every image was made again from the weights: to 2.2e-03 at most with the network
  loaded as it is (Dice, marked fraction and primary score to 5.6e-04), and to the last digit
  (difference 0; 1,560 images) for 20 of 20 records with the loaded network
  put into the memory format in which the harness scored it (next point). So the images named are the images
  scored, and the weights files are the networks of the records.
- **Why not to the last digit from the file as it is.** The harness scores a network straight after training,
  when `train.fit` has converted it to PyTorch's "channels last"; a network loaded from its weights file is
  in the default format, and its convolutions round differently in the last bits, so that a pixel at the
  threshold can fall on the other side. The report (section 10, point 12) has the effect ("to 0.0006 or
  better in every score of every image"; that figure holds for Dice, marked fraction and primary score, the
  centre-line scores move by up to 0.002) and not the cause. For the harness: its test mode scores saved
  networks from their files, so a test-mode row will not continue its development row to the last digit,
  and its own test of a saved network (same threshold, score within 1e-4) can in principle refuse a network
  over one pixel. It would not have here (largest difference of that score: 6.9e-06).
- **Test mode, few labels.** `eval/runs` holds 186 files, the newest of 06:53 (before the
  pilot began); none names a pilot set. The 19 files `pilot__*` there are the harness's own
  timing runs of 2 December. No record of `eval/runs_dev` has another stage than `simulated_dev` or
  `filter_dev`, and none lists a test identifier.
- **The machine's rules, by the queue's log.** 22 jobs, each one process with one thread, exit 0 and a record
  each; never more than two at a time; a second job was started only at a load average of 2.0 or less (5 of
  the 22) and stopped while the load was above 3.0 (two pauses, 70 s and 100 s; the queue looks every 10 s);
  largest process 713 MB. The 22 rows of the report's table of jobs are the job log's (section 1).
- **Weights and pictures.** Written since the pilot began: the 20 `eval/weights/pilot_*` (simulated pictures
  only), the two of the reverse test (Giarratano, OCTA-500; section 5), none under `restricted/`, none
  elsewhere. Pictures of the runs: seven under `pilot/runs_sheets/` (two looked at: OCTA-500 eyes and
  Giarratano regions, as their names say; the four `reverse_*` sheets are made of simulated pictures by the
  code), three under `restricted/_sheets/pilot/`. Under `eval/` nothing but the 40 new files and the two
  development tables has changed since 08:20.

## 3. Runs trained again from scratch (task 3)

The harness's command of the task, unchanged, with its own switch `OCTA_EVAL_ROOT` pointed at a shadow root
(`verify/shadow`: links to the data and the code, a copy of the bar's records, no pilot record, no weights),
so that the network is trained from nothing and nothing under `eval/` is written; fresh tags that name the
set (`vfy_trees_export_svc`); one thread, one training at a time.

| trained again from scratch | on | steps | wall / CPU time | compared with | images identical in every score | largest difference of a score | threshold, score on the validation side, first and last loss | largest difference of a weight (118,305 values) |
|---|---|---|---|---|---|---|---|---|
| `trees_export_svc`, OCTA-500, seed 1 (the harness's command, shadow root) | 116 simulated pictures | 2,000 | 265 s / 242 s | `dev__sim__pilot_trees_export_svc__octa500_3m__unet__s1` | 150 of 150 | 0 | identical | 0 |
| `trees_export_svc`, OCTA-500, seed 0 (the harness's command, shadow root) | 116 simulated pictures | 2,000 | 285 s / 242 s | `dev__sim__pilot_trees_export_svc__octa500_3m__unet__s0` | 150 of 150 | 0 | identical | 0 |
| the reverse test's U-Net on Giarratano (own driver, the harness's training function) | 21 real training regions of Giarratano | 1,000 | 182 s / not measured | `pilot/runs_work/reverse/weights/real_giarratano__unet__s0.pt` and its record | 9 of 9 validation images | 0 | identical (0.55, 0.8836106882) | 0 |
| the reverse test's U-Net on OCTA-500 (own driver, the harness's training function) | 140 real training eyes of OCTA-500 | 2,000 | 364 s / not measured | `pilot/runs_work/reverse/weights/real_octa500_3m__unet__s0.pt` and its record | 10 of 10 validation images | 0 | identical (0.3, 0.9094788989) | 0 |

- The choice: `trees_export_svc` on OCTA-500 with both seeds, because the report reads every effect against
  the distance between these two trainings (0.705 and 0.657). Both are what the set, the seed and the code
  give; the low row of seed 1 is no accident of the load, of a paused job or of two jobs at a time.
- The two networks of the reverse test were trained again with a driver of my own that records every call of
  the harness's loader and stops on a test part or a ROSE set: it was asked for `giarratano train`,
  `giarratano val`, and for `octa500_3m train`, `octa500_3m val`. The weights are the colleague's files to
  the last bit (32 of 32 tensors). They are not kept a second time.

## 4. The effects (task 4)

### 4.1 The yardstick: what two trainings of one set differ by

The report measures every difference between two single trainings against "the largest distance between two
seeds seen" (4.7 points on OCTA-500, 1.6 on ROSE-1 superficial; both from `trees_export_svc`). Three things
about that yardstick. (The columns to the right of the row are explained in sections 4.2 and 4.3.)

| two trainings of ONE set | test | seeds | marked fraction on the real images | row: difference in points (first seed better on) | one moved to the other's marked fraction, both ways | both at the graders' mean fraction | each at its best single threshold |
|---|---|---|---|---|---|---|---|
| `units_export_svc` | OCTA-500 | 0, 1 | 0.0382 / 0.0383 | -0.2 (64 of 150) | -0.1 / -0.1 | -0.3 | -0.1 |
| `trees_export_svc` | OCTA-500 | 0, 1 | 0.0375 / 0.0330 | +4.7 (150 of 150) | +0.2 / -0.0 | +2.4 | +2.3 |
| null set | OCTA-500 | 0, 1 | 0.0325 / 0.0313 | +1.7 (143 of 150) | +0.9 / +0.8 | +1.4 | +1.6 |
| null set | OCTA-500 | 0, 2 | 0.0325 / 0.0342 | -0.7 (38 of 150) | +0.3 / +0.4 | -0.3 | +0.1 |
| null set | OCTA-500 | 1, 2 | 0.0313 / 0.0342 | -2.4 (3 of 150) | -0.4 / -0.7 | -1.7 | -1.5 |
| earlier simulator | OCTA-500 | 0, 1 | 0.0806 / 0.0826 | -0.3 (46 of 150) | -0.7 / -0.7 | -0.2 | -0.4 |
| earlier simulator | OCTA-500 | 0, 2 | 0.0806 / 0.0821 | -0.4 (44 of 150) | -0.8 / -0.8 | -0.5 | -0.6 |
| earlier simulator | OCTA-500 | 1, 2 | 0.0826 / 0.0821 | -0.1 (73 of 150) | -0.0 / -0.0 | -0.3 | -0.2 |
| `units_export_svc` | ROSE-1 superficial | 0, 1 | 0.2068 / 0.1985 | -0.2 (8 of 30) | -0.0 / +0.0 | +0.0 | -0.0 |
| `trees_export_svc` | ROSE-1 superficial | 0, 1 | 0.2249 / 0.2539 | +1.6 (30 of 30) | +1.4 / +0.8 | +2.1 | +1.6 |
| null set | ROSE-1 superficial | 0, 1 | 0.0835 / 0.1017 | -2.3 (1 of 30) | +0.8 / +1.3 | +1.5 | +1.4 |
| earlier simulator | ROSE-1 superficial | 0, 1 | 0.2194 / 0.2238 | -0.1 (11 of 30) | -0.2 / -0.2 | -0.2 | -0.2 |
| null set | Giarratano | 0, 1 | 0.4538 / 0.4334 | +0.8 (24 of 30) | +0.8 / +0.8 | +0.7 | +0.8 |
| null set | Giarratano | 0, 2 | 0.4538 / 0.4463 | +0.8 (23 of 30) | +0.8 / +0.8 | +0.6 | +0.7 |
| null set | Giarratano | 1, 2 | 0.4334 / 0.4463 | -0.0 (13 of 30) | -0.1 / -0.0 | -0.2 | -0.1 |
| earlier simulator | Giarratano | 0, 1 | 0.4022 / 0.4006 | -0.2 (9 of 30) | -0.2 / -0.2 | -0.2 | -0.2 |
| earlier simulator | Giarratano | 0, 2 | 0.4022 / 0.4050 | -0.4 (6 of 30) | -0.3 / -0.3 | -0.3 | -0.4 |
| earlier simulator | Giarratano | 1, 2 | 0.4006 / 0.4050 | -0.2 (10 of 30) | -0.1 / -0.1 | -0.1 | -0.1 |

- **It is one pair.** Two trainings of each of two prototype sets were made; one set repeats to 0.2 points,
  the other to 4.7. The range of two draws is not a bound: a difference between two single trainings has a
  spread of its own (that of one training times the root of two), and two draws fix it within a factor of
  several. The differences that the report calls "above the largest distance seen" are 1.4 to 1.9 times that
  one range (design +6.6 and +3.0; mesh against trees -8.0 and -2.9). Which kind of set the four thin-volume
  sets are was not measured.
- **On OCTA-500 it is how much a network marks.** The two trainings of `trees_export_svc` mark
  0.0375 and 0.0330 of the real pixels. Move either to the marked fraction of the other and they are
  0.2 and 0.0 points apart instead of 4.7; with both at the graders' mean fraction,
  2.4. On ROSE-1 superficial that is not so: 1.6 becomes
  1.4 and 0.8, and 2.1 at the graders' fraction. The report (section 4, third point) says "the difference is
  again the operating point" of both tests; it holds for OCTA-500 only, and the report's own table of
  section 6 has 0.676 and 0.655 for the two trainings on ROSE-1.
- **"Better on N of M images" says nothing about sets.** Seed 0 of `trees_export_svc` is better than seed 1
  of the same set on 150 of 150 eyes of OCTA-500 and on 30 of 30 images of ROSE-1 superficial;
  one training of the null set is better than another on 147 of 150 eyes. A network that marks less marks
  less in every image. So "better on 150 of 150 eyes" (units against mesh), "131 of 150" (twigs) and "30 of 30"
  (instrument on ROSE-1) in section 5 of the report and in its summary carry no weight for a difference
  between sets: they count images of one pair of networks.

### 4.2 How much a network marks, on its own pictures and on real ones

Per network, from histograms of its output over the pixels of each development image (`v4_rescore.py`,
`v6_effects.py`; they give the records' mean Dice to 3e-5): the Dice and the marked fraction at any threshold.
"At the graders' mean fraction" is ONE threshold per network for all images, set so that the network marks on
average what the graders marked; the report's reading 3 lets every image have its own count of pixels.

OCTA-500 (every set carries the same `large` rule):

| trained on | seed | its label marks (training pictures) | the network marks on its own 12 validation pictures (its label there) | it marks on the real images | the graders mark | Dice: its row | at the graders' mean fraction, one threshold (that threshold) | best single threshold (that threshold) | the report's reading 3 (per image) |
|---|---|---|---|---|---|---|---|---|---|
| null set | 0 | 0.067 | 0.079 (0.071) | 0.033 | 0.065 | 0.615 (at 0.45) | 0.622 (at 0.0349) | 0.652 (at 0.1016) | 0.625 |
| earlier simulator | 0 | 0.091 | 0.097 (0.091) | 0.081 | 0.065 | 0.788 (at 0.55) | 0.802 (at 0.8966) | 0.803 (at 0.8557) | 0.804 |
| earlier simulator's pictures, stroke label | 0 | 0.067 | 0.072 (0.067) | 0.060 | 0.065 | 0.831 (at 0.5) | 0.834 (at 0.3143) | 0.834 (at 0.3363) | 0.837 |
| **units_export_svc** | 0 | 0.058 | 0.055 (0.056) | 0.038 | 0.065 | 0.718 (at 0.5) | 0.802 (at 0.0037) | 0.806 (at 0.0058) | 0.805 |
| **units_export_svc** | 1 | 0.058 | 0.054 (0.056) | 0.038 | 0.065 | 0.721 (at 0.5) | 0.805 (at 0.0042) | 0.807 (at 0.0063) | 0.808 |
| **trees_export_svc** | 0 | 0.057 | 0.056 (0.054) | 0.037 | 0.065 | 0.705 (at 0.5) | 0.783 (at 0.0035) | 0.791 (at 0.0085) | 0.783 |
| **trees_export_svc** | 1 | 0.057 | 0.055 (0.054) | 0.033 | 0.065 | 0.657 (at 0.5) | 0.759 (at 0.0028) | 0.768 (at 0.0053) | 0.763 |
| **units_physics_svc** | 0 | 0.058 | 0.051 (0.056) | 0.038 | 0.065 | 0.721 (at 0.45) | 0.814 (at 0.0055) | 0.817 (at 0.0082) | 0.817 |
| **trees_physics_svc** | 0 | 0.057 | 0.054 (0.054) | 0.046 | 0.065 | 0.736 (at 0.5) | 0.756 (at 0.0356) | 0.761 (at 0.0704) | 0.763 |
| **mesh_physics_svc** | 0 | 0.057 | 0.052 (0.054) | 0.033 | 0.065 | 0.656 (at 0.5) | 0.797 (at 0.0030) | 0.802 (at 0.0046) | 0.800 |
| **meshnotwigs_physics_svc** | 0 | 0.057 | 0.052 (0.054) | 0.032 | 0.065 | 0.644 (at 0.5) | 0.789 (at 0.0035) | 0.795 (at 0.0055) | 0.792 |

- On their own validation pictures the eight networks mark what their label marks (0.051 to 0.056 against
  0.054 to 0.056, Dice 0.81 to 0.86). On the real images they mark 0.032 to 0.046: 15 to 40 % less
  than on their own pictures (the earlier simulator's two networks: 17 and 16 % less; the null set's:
  59 % less). The shortfall arises in the step from simulated to real pictures; it is not a network
  that marks cautiously because its label is hard to learn.
- To mark what the graders mark, a pilot network's threshold has to go down to 0.0028 to 0.0055
  (`trees_physics_svc`: 0.036); the lowest of the harness's grid is 0.05. "Operating point" is a
  mild word for it: of the label's pixels that a pilot network leaves unmarked, 48 to 65 % get an
  output under 0.01 (the earlier simulator's networks: 12 to 16 %; `v6c_missed_outputs.py`).
- The report's reading 3 holds without its oracle per image: with one threshold per network the four sets with
  capillaries score 0.789 to 0.814 (reading 3: 0.792 to 0.817), the earlier simulator 0.802 (0.804), the
  null set 0.622, the three trees-only networks 0.783, 0.759 and 0.756. The two readings differ by 0.6
  points at most for any network of this table.

ROSE-1 superficial (ROSE-1 rows: the instruments' presets were fitted on statistics of all 39 ROSE-1 pictures of
the slab, the 9 test pictures among them, and the prototypes' label constants on all 39 labels):

| trained on | seed | its label marks (training pictures) | the network marks on its own 12 validation pictures (its label there) | it marks on the real images | the graders mark | Dice: its row | at the graders' mean fraction, one threshold (that threshold) | best single threshold (that threshold) | the report's reading 3 (per image) |
|---|---|---|---|---|---|---|---|---|---|
| null set | 0 | 0.193 | 0.205 (0.202) | 0.083 | 0.197 | 0.509 (at 0.45) | 0.603 (at 0.0731) | 0.603 (at 0.0679) | 0.608 |
| earlier simulator | 0 | 0.227 | 0.229 (0.226) | 0.219 | 0.197 | 0.687 (at 0.5) | 0.690 (at 0.6318) | 0.691 (at 0.6637) | 0.696 |
| **units_export_svc** | 0 | 0.309 | 0.311 (0.303) | 0.207 | 0.197 | 0.694 (at 0.45) | 0.696 (at 0.5100) | 0.697 (at 0.6035) | 0.700 |
| **units_export_svc** | 1 | 0.309 | 0.305 (0.303) | 0.198 | 0.197 | 0.696 (at 0.5) | 0.696 (at 0.5100) | 0.697 (at 0.5939) | 0.700 |
| **trees_export_svc** | 0 | 0.192 | 0.182 (0.180) | 0.225 | 0.197 | 0.673 (at 0.5) | 0.674 (at 0.7191) | 0.675 (at 0.6411) | 0.676 |
| **trees_export_svc** | 1 | 0.192 | 0.182 (0.180) | 0.254 | 0.197 | 0.657 (at 0.5) | 0.653 (at 0.8947) | 0.659 (at 0.6985) | 0.655 |
| **units_physics_svc** | 0 | 0.207 | 0.203 (0.206) | 0.200 | 0.197 | 0.668 (at 0.4) | 0.669 (at 0.4207) | 0.669 (at 0.5100) | 0.674 |
| **trees_physics_svc** | 0 | 0.131 | 0.131 (0.126) | 0.171 | 0.197 | 0.668 (at 0.5) | 0.670 (at 0.2535) | 0.670 (at 0.2244) | 0.674 |
| **mesh_physics_svc** | 0 | 0.202 | 0.204 (0.202) | 0.197 | 0.197 | 0.638 (at 0.4) | 0.638 (at 0.4013) | 0.638 (at 0.4502) | 0.644 |
| **meshnotwigs_physics_svc** | 0 | 0.197 | 0.191 (0.196) | 0.184 | 0.197 | 0.642 (at 0.45) | 0.643 (at 0.3682) | 0.643 (at 0.3635) | 0.648 |

- Here the threshold hardly matters to any set (row, graders' fraction and best threshold within half a
  point), but for the null set, whose network marks 0.083 of a real image and 0.205
  of its own pictures.
- The marked fraction on real images agrees with the graders' for different reasons in different sets:
  `units_export_svc` marks 0.311 of its own pictures and 0.207 of the real ones, the two
  trees-only sets mark more on real images than on their own, the thin-volume sets with capillaries the same.

Giarratano:

| trained on | seed | its label marks (training pictures) | the network marks on its own 12 validation pictures (its label there) | it marks on the real images | the graders mark | Dice: its row | at the graders' mean fraction, one threshold (that threshold) | best single threshold (that threshold) | the report's reading 3 (per image) |
|---|---|---|---|---|---|---|---|---|---|
| null set | 0 | 0.436 | 0.443 (0.438) | 0.454 | 0.415 | 0.842 (at 0.5) | 0.839 (at 0.6900) | 0.842 (at 0.5646) | 0.844 |
| earlier simulator | 0 | 0.416 | 0.434 (0.415) | 0.402 | 0.415 | 0.837 (at 0.5) | 0.839 (at 0.4551) | 0.840 (at 0.3965) | 0.850 |
| **units_export_svc** | 0 | 0.572 | 0.564 (0.576) | 0.540 | 0.415 | 0.837 (at 0.5) | 0.864 (at 0.9498) | 0.866 (at 0.9168) | 0.867 |
| **trees_export_svc** | 0 | 0.186 | 0.173 (0.173) | 0.179 | 0.415 | 0.573 (at 0.5) | 0.736 (at 0.0008) | 0.737 (at 0.0006) | 0.775 |

- With one threshold at the rater's mean fraction `units_export_svc` scores 0.864 (row 0.837),
  the null set 0.839, the earlier simulator 0.839: the report's "direction to look in" holds
  without the oracle per image; it is one training on 30 regions.

### 4.3 Each difference with the two networks marking equally much

"b moved to a's marked fraction": the threshold of b is moved until b marks, on average over the development
images, what a marks at its own threshold; no label is used for that. In brackets: the number of images on
which a is the better one (section 4.1 says what that count is worth).

OCTA-500 (the labels of the two sets mark the same share; the networks do not):

| difference | a minus b | seeds a, b | the sets' own labels mark: a / b | the networks mark on real images: a / b | row: points (a better on) | b moved to a's marked fraction | a moved to b's | both at the graders' mean fraction | each at its best single threshold | the report's reading 3 (per image) |
|---|---|---|---|---|---|---|---|---|---|---|
| capillaries against trees only, picture plane | units_export_svc minus trees_export_svc | 0, 0 | 0.058 / 0.057 | 0.038 / 0.037 | +1.4 (123 of 150) | +0.7 (99) | +0.7 (98) | +1.9 (142) | +1.5 | +2.2 |
| capillaries against trees only, picture plane | units_export_svc minus trees_export_svc | 0, 1 | 0.058 / 0.057 | 0.038 / 0.033 | +6.1 (150 of 150) | +1.0 (112) | +0.6 (94) | +4.4 (150) | +3.8 | +4.2 |
| capillaries against trees only, picture plane | units_export_svc minus trees_export_svc | 1, 0 | 0.058 / 0.057 | 0.038 / 0.037 | +1.6 (126 of 150) | +0.8 (103) | +0.8 (99) | +2.2 (145) | +1.7 | +2.4 |
| capillaries against trees only, picture plane | units_export_svc minus trees_export_svc | 1, 1 | 0.058 / 0.057 | 0.038 / 0.033 | +6.3 (149 of 150) | +1.1 (111) | +0.5 (89) | +4.6 (150) | +4.0 | +4.5 |
| capillaries against trees only, thin volume (units) | units_physics_svc minus trees_physics_svc | 0, 0 | 0.058 / 0.057 | 0.038 / 0.046 | -1.4 (33 of 150) | +2.8 (133) | +4.1 (149) | +5.8 (150) | +5.6 | +5.5 |
| capillaries against trees only, thin volume (mesh) | mesh_physics_svc minus trees_physics_svc | 0, 0 | 0.057 / 0.057 | 0.033 / 0.046 | -8.0 (1 of 150) | +1.4 (97) | +3.4 (143) | +4.0 (150) | +4.1 | +3.8 |
| thin twigs (mesh against mesh without twigs), thin volume | mesh_physics_svc minus meshnotwigs_physics_svc | 0, 0 | 0.057 / 0.057 | 0.033 / 0.032 | +1.2 (131 of 150) | +0.2 (100) | +0.3 (98) | +0.8 (139) | +0.7 | +0.8 |
| capillary design (units against mesh), thin volume | units_physics_svc minus mesh_physics_svc | 0, 0 | 0.058 / 0.057 | 0.038 / 0.033 | +6.6 (150 of 150) | +0.5 (95) | +0.3 (78) | +1.7 (148) | +1.5 | +1.7 |
| instrument (picture plane against thin volume), units | units_export_svc minus units_physics_svc | 0, 0 | 0.058 / 0.058 | 0.038 / 0.038 | -0.3 (70 of 150) | -0.1 (79) | -0.1 (79) | -1.2 (24) | -1.1 | -1.3 |
| instrument (picture plane against thin volume), units | units_export_svc minus units_physics_svc | 1, 0 | 0.058 / 0.058 | 0.038 / 0.038 | -0.1 (82 of 150) | -0.0 (83) | -0.0 (85) | -0.9 (30) | -1.0 | -1.0 |
| instrument (picture plane against thin volume), trees only | trees_export_svc minus trees_physics_svc | 0, 0 | 0.057 / 0.057 | 0.037 / 0.046 | -3.1 (9 of 150) | +1.9 (131) | +2.8 (146) | +2.7 (140) | +3.0 | +2.0 |
| instrument (picture plane against thin volume), trees only | trees_export_svc minus trees_physics_svc | 1, 0 | 0.057 / 0.057 | 0.033 / 0.046 | -7.8 (3 of 150) | +1.2 (108) | +1.5 (127) | +0.2 (83) | +0.7 | +0.0 |

ROSE-1 superficial (ROSE-1 rows: presets fitted on statistics of all 39 ROSE-1 pictures, the 9 test pictures
among them; label constants on all 39 labels. Here the labels of the two sets differ in what they hold and in
their share of pixels):

| difference | a minus b | seeds a, b | the sets' own labels mark: a / b | the networks mark on real images: a / b | row: points (a better on) | b moved to a's marked fraction | a moved to b's | both at the graders' mean fraction | each at its best single threshold | the report's reading 3 (per image) |
|---|---|---|---|---|---|---|---|---|---|---|
| capillaries against trees only, picture plane | units_export_svc minus trees_export_svc | 0, 0 | 0.309 / 0.192 | 0.207 / 0.225 | +2.1 (30 of 30) | +1.9 (30) | +1.6 (30) | +2.2 (30) | +2.3 | +2.4 |
| capillaries against trees only, picture plane | units_export_svc minus trees_export_svc | 0, 1 | 0.309 / 0.192 | 0.207 / 0.254 | +3.7 (30 of 30) | +3.8 (30) | +1.8 (30) | +4.3 (30) | +3.8 | +4.6 |
| capillaries against trees only, picture plane | units_export_svc minus trees_export_svc | 1, 0 | 0.309 / 0.192 | 0.198 / 0.225 | +2.3 (29 of 30) | +2.2 (30) | +1.6 (30) | +2.2 (30) | +2.3 | +2.4 |
| capillaries against trees only, picture plane | units_export_svc minus trees_export_svc | 1, 1 | 0.309 / 0.192 | 0.198 / 0.254 | +3.9 (30 of 30) | +4.2 (30) | +1.9 (30) | +4.3 (30) | +3.8 | +4.6 |
| capillaries against trees only, thin volume (units) | units_physics_svc minus trees_physics_svc | 0, 0 | 0.207 / 0.131 | 0.200 / 0.171 | +0.1 (17 of 30) | -0.2 (14) | +0.1 (15) | -0.1 (14) | -0.1 | -0.0 |
| capillaries against trees only, thin volume (mesh) | mesh_physics_svc minus trees_physics_svc | 0, 0 | 0.202 / 0.131 | 0.197 / 0.171 | -2.9 (0 of 30) | -3.2 (0) | -3.2 (0) | -3.2 (0) | -3.2 | -3.1 |
| thin twigs (mesh against mesh without twigs), thin volume | mesh_physics_svc minus meshnotwigs_physics_svc | 0, 0 | 0.202 / 0.197 | 0.197 / 0.184 | -0.4 (6 of 30) | -0.5 (0) | -0.4 (0) | -0.5 (0) | -0.4 | -0.5 |
| capillary design (units against mesh), thin volume | units_physics_svc minus mesh_physics_svc | 0, 0 | 0.207 / 0.202 | 0.200 / 0.197 | +3.0 (30 of 30) | +3.0 (30) | +3.1 (30) | +3.1 (30) | +3.1 | +3.0 |
| instrument (picture plane against thin volume), units | units_export_svc minus units_physics_svc | 0, 0 | 0.309 / 0.207 | 0.207 / 0.200 | +2.6 (30 of 30) | +2.7 (30) | +2.7 (30) | +2.8 (30) | +2.8 | +2.7 |
| instrument (picture plane against thin volume), units | units_export_svc minus units_physics_svc | 1, 0 | 0.309 / 0.207 | 0.198 / 0.200 | +2.8 (30 of 30) | +2.7 (30) | +2.7 (30) | +2.7 (30) | +2.8 | +2.7 |
| instrument (picture plane against thin volume), trees only | trees_export_svc minus trees_physics_svc | 0, 0 | 0.192 / 0.131 | 0.225 / 0.171 | +0.6 (21 of 30) | +0.6 (24) | -0.1 (14) | +0.4 (20) | +0.5 | +0.2 |
| instrument (picture plane against thin volume), trees only | trees_export_svc minus trees_physics_svc | 1, 0 | 0.192 / 0.131 | 0.254 / 0.171 | -1.0 (10 of 30) | -0.2 (12) | -2.8 (0) | -1.7 (1) | -1.1 | -1.9 |

Giarratano:

| difference | a minus b | seeds a, b | the sets' own labels mark: a / b | the networks mark on real images: a / b | row: points (a better on) | b moved to a's marked fraction | a moved to b's | both at the graders' mean fraction | each at its best single threshold | the report's reading 3 (per image) |
|---|---|---|---|---|---|---|---|---|---|---|
| capillaries against trees only, picture plane | units_export_svc minus trees_export_svc | 0, 0 | 0.572 / 0.186 | 0.540 / 0.179 | +26.4 (26 of 30) | +11.2 (30) | +2.6 (22) | +12.8 (30) | +12.9 | +9.2 |

Read together:

- **OCTA-500: the rows order the networks by how much they mark.** At equal marked fractions three of the
  seven differences change sign (capillaries with the thin-volume instrument, twice; instrument for trees
  only), three shrink to about a point or less (the picture-plane pair, the twigs, the design), and the
  seventh (instrument, with capillaries) is nil before and after. The labels are not the cause (they mark
  0.057 to 0.058 in every set); the marked fraction on real images is, and it is the quantity that differs
  between two trainings of one set (section 4.1). With both networks at the graders' mean fraction, far down
  their outputs, the set with capillaries is ahead of its trees-only partner in all three pairs
  (+1.9 to +5.8 points); two trainings of one set are up to 2.4 points apart there.
- **ROSE-1 superficial: the marked fraction explains nothing.** Every difference is within half a point of
  its row at equal marked fractions (the pairs with the unsteady `trees_export_svc` within about two). Where
  the labels of the two sets differ in their share of pixels (0.309 against 0.192 or 0.207; 0.202 or 0.207
  against 0.131), that share is not what makes the difference; what the labels hold (which vessels count as
  thick, how many lines are traced) and the pictures are not separated by this or by anything else in the
  run.
- **Giarratano:** of the +26.4 points between the set with capillaries and the trees-only set (labels
  0.572 against 0.186 of a picture), +11.2 and +2.6 remain at equal marked fractions. The report says rightly that
  the row "measures the label".

### 4.4 Effect by effect

| effect | trainings | size against the spread between trainings | across the tests | across the instruments | picture or label, by the marked fractions | stands? |
|---|---|---|---|---|---|---|
| **Capillaries against trees only**, picture plane (`units_export_svc` minus `trees_export_svc`) | two per set | OCTA-500 +1.4 to +6.3 over the four pairings of the seeds, against 4.7 between the two trainings of the trees-only set; ROSE-1 superficial +2.1 to +3.9, against 1.6 | the same sign on both (Giarratano: +26.4, the label) | the opposite sign in the rows of the other instrument | OCTA-500: +0.5 to +1.1 at equal marked fractions, +1.9 to +4.6 at the graders'; ROSE-1: +1.6 to +4.2 | the sign, in all four pairings on both tests; no size. On ROSE-1 it is label and picture together |
| **Capillaries against trees only**, thin volume (units; mesh) | one per set | OCTA-500 -1.4 and -8.0; ROSE-1 +0.1 and -2.9; the larger two are 1.7 and 1.8 times the one range measured | units: none on either; mesh: negative on both | see above | OCTA-500: the sign turns at equal marked fractions (units +2.8 and +4.1; mesh +1.4 and +3.4): the negative rows are that the trees-only network marks more (0.046); ROSE-1: units -0.2 and +0.1; mesh -3.2 and -3.2 | no. "Capillaries cost with the thin-volume instrument" is not carried on OCTA-500; on ROSE-1 the mesh pair is one training against one |
| **Thin twigs** (mesh minus mesh without twigs), thin volume | one per set | +1.2 and -0.4: inside every spread measured | opposite signs | one instrument only | OCTA-500 +0.2 and +0.3 at equal fractions (the two sets' `large` labels are the same files); ROSE-1 -0.5 and -0.4 | "nothing that this run can see": yes. "If anything, about a point": no bound follows from one training each |
| **Capillary design** (units minus mesh), thin volume | one per set | +6.6 and +3.0: 1.4 and 1.9 times the one range measured | the same sign on both | one instrument only (`mesh_export_svc` is outside the scope) | OCTA-500: +0.5 and +0.3 at equal marked fractions, +1.7 at the graders' (the networks mark 0.038 against 0.033); ROSE-1: +3.0 and +3.1 | not as "likely". On OCTA-500 it is the marked fraction; on ROSE-1 it is 3 points from one training against one, with labels that hold different vessels |
| **Instrument**, units (picture plane minus thin volume) | two against one | OCTA-500 -0.3; ROSE-1 +2.6 (+2.8 with the other seed) | level on the test with one label rule, +2.6 where each instrument brings its own | - | OCTA-500 -0.1 and -0.1 (-1.2 at the graders'); ROSE-1 +2.7 and +2.7: not the marked fraction, with labels of 0.309 against 0.207 of a picture | level on OCTA-500: yes. On ROSE-1 a difference of label policy and picture together, as the report says |
| **Instrument**, trees only | two against one | OCTA-500 -3.1 (-7.8 with the other seed); ROSE-1 +0.6 (-1.0) | no common sign | - | OCTA-500: the sign turns at equal marked fractions (+1.9 and +2.8; with the other seed +1.2 and +1.5) | no |
| **Instrument**, deep slab | one per set | -23.1 of cl-F1@3 | one test, a weak one | - | not the marked fraction (23.5 and 25.8 points at equal fractions); the ring rule and a ceiling (section 4.5) | not as an effect of the instrument; the report says so |

### 4.5 The deep row

| network | threshold | cl-F1@3 on the 30 real development images | cl-prec@3 | cl-rec@3 | cl-rec@1 | marks of the image | marks of the zone |
|---|---|---|---|---|---|---|---|
| thin volume (`units_physics_dvc`) | 0.5 | 0.347 | 0.237 | 0.781 | 0.536 | 0.145 | 0.401 |
| thin volume (`units_physics_dvc`) | 0.6 | 0.392 | 0.284 | 0.768 | 0.544 | 0.116 | 0.358 |
| thin volume (`units_physics_dvc`) | 0.65 | 0.417 | 0.314 | 0.759 | 0.546 | 0.102 | 0.334 |
| thin volume (`units_physics_dvc`) | 0.7 (its record) | 0.444 | 0.353 | 0.742 | 0.544 | 0.086 | 0.304 |
| thin volume (`units_physics_dvc`) | 0.75 | 0.010 | 0.293 | 0.005 | 0.001 | 0.000 | 0.000 |
| thin volume (`units_physics_dvc`) | 0.8 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| picture plane (`units_export_dvc`) | 0.5 | 0.187 | 0.115 | 0.569 | 0.429 | 0.156 | 0.223 |
| picture plane (`units_export_dvc`) | 0.7 | 0.194 | 0.122 | 0.530 | 0.402 | 0.129 | 0.197 |
| picture plane (`units_export_dvc`) | 0.9 | 0.207 | 0.140 | 0.472 | 0.358 | 0.091 | 0.158 |
| picture plane (`units_export_dvc`) | 0.95 (its record) | 0.213 | 0.153 | 0.431 | 0.326 | 0.071 | 0.134 |
| picture plane (`units_export_dvc`) | 0.98 | 0.219 | 0.178 | 0.371 | 0.277 | 0.047 | 0.101 |
| picture plane (`units_export_dvc`) | 0.99 | 0.215 | 0.198 | 0.314 | 0.231 | 0.031 | 0.076 |
| picture plane (`units_export_dvc`) | 0.999 | 0.142 | 0.214 | 0.129 | 0.077 | 0.005 | 0.017 |

(ROSE-1 row: presets fitted on statistics of all 39 ROSE-1 pictures, the 9 test pictures among them.)

- The thin-volume network has a ceiling: no pixel of any of the 30 real development images gets an output
  above 0.758. Its score rises with the threshold up to 0.70 (0.444) and is 0.010 at 0.75; on
  its own simulated validation pictures 0.452 at 0.70 and 0.007 at 0.75. The threshold
  that the harness chose is the last step of its grid under the ceiling. One step higher and the row reads
  0.01; a part of a step higher (0.732) it reads 0.471.
- The ceiling is where the check of the sets puts the share of its ring that the grown label fills (0.75 for
  the design units): what a network gives that has learned the band and the base rate of its label there,
  and not the lines. That is direct support for the report's reading ("it learned the band round the zone"),
  from evidence that the report does not have; and it makes the row 0.444 a matter of where a grid step
  falls, which the report does not say.
- The picture-plane network is not held down by the top of the grid: beyond it the best is 0.219 at
  0.98, against 0.213 at 0.95.

## 5. The reverse test (task 5)

- **ROSE.** Not used. `runs_work/reverse_test.py` can only be given `giarratano` or `octa500_3m` and loads
  their training and validation parts; the queue's log shows these two calls; and the two weight files are,
  bit for bit, what a training on the open training parts alone gives (section 3). No test part was loaded.
- **The networks.** The OCTA-500 network is the harness's row "all real labels" to the last digit (threshold
  0.3, validation Dice 0.9094788989, the losses). The Giarratano network has the harness's threshold (0.55)
  and 0.8836 on the validation part where the harness's record has 0.8844; the colleague's explanation is
  right and can be made firm: the check of the harness reproduced that record bit for bit with two threads
  (`eval/check/worklog.md`, 01:46), and this network was trained with one.
- **The numbers.** Both weight files applied again with my own readers and scores (`v5_reverse_apply.py`):
  the thresholds chosen again on the real validation parts are 0.3 and 0.55; all 145 cells of the
  two tables of section 7 agree (227 numbers), and so do the sentences of that section
  (section 1).
- **What it carries.** As the report says, both disagreements are with the sets' labels at least as much as
  with their pictures, and the test cannot see what the pictures lack. One reading goes further than the
  test: that the real-trained OCTA-500 network marks 1.0 to 2.0 times the `large` label is given as support
  for "the label stops at a lumen that the pictures do not show"; it supports as well "the pictures draw
  vessels under the cut as boldly as the graders' large vessels" (section 6.2, first point).

## 6. Do the answers follow from the tables? (task 6)

### 6.1 The three questions, and what follows

- **Does a network trained on these pictures alone do better than the filter, the null set, the earlier
  simulator?** The report's answer follows from its tables as numbers: below the best filter on every
  superficial test, on the whole development part and on the clean validation parts; below the earlier
  simulator on OCTA-500 and around it on ROSE-1 superficial; level with the null set on Giarratano; above the
  null set on OCTA-500 and on ROSE-1 superficial. On OCTA-500 that last one holds at any operating point
  (+2.9 to +12.1 in the rows, +13.4 to +19.2 at the graders' marked fraction, against seed 0 of the
  null set); on ROSE-1 superficial its size does not (section 6.2, point 6).
- **Which combination does best?** The report declines to choose, and that follows, more strongly than it
  says: on OCTA-500 the order of the rows is an order of marked fractions (section 4.3). The one margin over
  the earlier simulator, `units_export_svc` on ROSE-1 superficial (+0.7 and +0.9 points with its two
  seeds against seed 0 of the earlier simulator, +0.5 and +0.5 at equal marked fractions), holds in
  every pairing and is under the point that the protocol reads as nothing.
- **How much do the capillaries matter?** That the set with capillaries is ahead with the picture-plane
  instrument follows, as a sign. No size follows. "Nothing or less with the thin-volume instrument" does not
  follow for OCTA-500 (section 6.2, point 9).
- **OCTA-500 is low by how much the networks mark, not by which pixels they put first.** Confirmed by a second
  road (section 4.2): one threshold per network instead of an oracle per image. Against the earlier
  simulator (seed 0 of it; in brackets the number of images on which the set is the better one):

| set minus earlier simulator (seed 0 of it) | seed | row | one moved to the other's marked fraction (mean of both ways) | both at the graders' mean fraction | each at its best single threshold |
|---|---|---|---|---|---|
| mesh_physics_svc | 0 | -13.3 | -0.4 | -0.5 (58 of 150) | -0.1 |
| meshnotwigs_physics_svc | 0 | -14.4 | -0.9 | -1.3 (38 of 150) | -0.8 |
| trees_export_svc | 0 | -8.3 | -1.8 | -1.9 (26 of 150) | -1.2 |
| trees_export_svc | 1 | -13.1 | -2.4 | -4.4 (4 of 150) | -3.5 |
| trees_physics_svc | 0 | -5.3 | -3.4 | -4.6 (8 of 150) | -4.2 |
| units_export_svc | 0 | -7.0 | +0.5 | +0.0 (72 of 150) | +0.3 |
| units_export_svc | 1 | -6.8 | +0.9 | +0.3 (84 of 150) | +0.4 |
| units_physics_svc | 0 | -6.7 | +1.0 | +1.2 (115 of 150) | +1.4 |

- **Twigs:** nothing that this run can see.
- **The deep row is no praise of the thin-volume pictures:** supported, and by more than the report has.
- **What went wrong or was awkward:** the points of section 10 that I tried hold: `check_protocol.py` gives 138
  passed and 1 failed now as then ("protocol.md is the template filled with results.json") and writes
  nothing; `train_time_s` is wall time; `experiments.supervised` keeps no network; a score from a weights
  file differs in the fourth digit (cause: section 2); the best threshold of the grid on real OCTA-500 images
  is its lowest for seven of the eight networks.
- **What the run cannot say** (section 9.6 of the report): all seven points stand, and this verification adds
  to the fourth (an order of the sets): on OCTA-500 the order of the rows is an order of marked fractions.

### 6.2 What the report claims and the evidence does not carry

1. **"The likeliest cause is the `large` label, which cuts by a lumen that the pictures do not show"** (In
   short 3; sections 9.1, 9.4 and 10, point 1; the summary). Three things speak against putting it on the
   label. (a) On their own validation pictures the networks mark what the label marks (0.051 to 0.056
   against 0.054 to 0.056); they are not cautious where the cut is the only difficulty, and the shortfall
   appears on real pictures only. (b) The earlier simulator's pictures with the SAME rule (lumen from 19.8 um,
   strokes of 2.3 px: the row "stroke label") give a network that marks 0.060 of the real pixels and
   scores 0.831. The rule by itself does not make a network mark too little; the pictures that carry it
   do (how wide and how bright a vessel of a given lumen is drawn beside a real one; the slab). (c) The
   reverse test fits both readings (section 5). The report's own section 6 says "both, and this pilot cannot
   split them"; its headline sentences and its first recommendation ("the next sets need a `large` rule that
   follows what a picture shows") decide what the run left open. What the run shows: the networks carry over
   an appearance of "large" that the graders' vessels meet only in part, to the point that the threshold
   would have to be 0.0028 to 0.0055 to mark as much as the graders.
2. **"The sign is safe"** (section 9.2). It held in two trainings per set, in all four pairings. On OCTA-500
   the smaller margins (+1.4, +1.6) are a third of the distance between the two trainings of the trees-only
   set, and at equal marked fractions the pair is +0.5 to +1.1 points apart. "Held in every pairing" is
   what was seen.
3. **The design effect as "likely"** (section 5.3; the summary: "exceed the largest distance between two
   seeds"). On OCTA-500, +6.6 is +0.5 and +0.3 at equal marked fractions: the report says "most of it
   is how much is marked" and still counts it. On ROSE-1 +3.0 stays (+3.0 and +3.1), from one
   training against one and labels that hold different vessels. "The sign is the same on every eye and
   image" adds nothing (section 4.1).
4. **"If they change anything, it is about a point"** (twigs, section 5.2; "at most about a point" in the
   summary). One training each on sets whose spread was not measured gives no bound.
5. **"The difference is again the operating point"** (spread between the trainings of `trees_export_svc`,
   section 4). True on OCTA-500, not on ROSE-1 superficial (section 4.1).
6. **The margin over the null set on ROSE-1 superficial** ("clear of it ... by 11.8 to 17.5 points": In short
   2, section 9.1, the summary). Half to three quarters of it is the null set's own network, which marks
   0.083 where the graders mark 0.197 (against seed 0 of the null set; in brackets the number
   of images on which the set is the better one):

| set minus null set (seed 0 of it) | seed | row | one moved to the other's marked fraction (mean of both ways) | both at the graders' mean fraction | each at its best single threshold |
|---|---|---|---|---|---|
| mesh_physics_svc | 0 | +12.9 | +3.6 | +3.6 (30 of 30) | +3.6 |
| meshnotwigs_physics_svc | 0 | +13.3 | +3.8 | +4.0 (30 of 30) | +4.0 |
| trees_export_svc | 0 | +16.4 | +4.2 | +7.2 (30 of 30) | +7.2 |
| trees_export_svc | 1 | +14.8 | +2.4 | +5.0 (30 of 30) | +5.6 |
| trees_physics_svc | 0 | +15.9 | +5.7 | +6.8 (30 of 30) | +6.7 |
| units_export_svc | 0 | +18.5 | +7.3 | +9.4 (30 of 30) | +9.5 |
| units_export_svc | 1 | +18.7 | +7.3 | +9.4 (30 of 30) | +9.5 |
| units_physics_svc | 0 | +15.9 | +5.8 | +6.6 (30 of 30) | +6.7 |

   At the graders' marked fraction +3.6 to +9.4 points remain; the two seeds of the null set are
   1.5 points apart there. Section 3.2 of the report has the protocol's higher floor (0.606, which
   leaves 3.2 to 8.9); the headline sentences do not.
7. **Counts "better on N of M"** as support for a difference between sets (section 5, the summary): section
   4.1.
8. **The yardstick as a bound** ("until it is [measured], a difference between two single trainings of up to
   about 4.7 points on OCTA-500 and 1.6 on ROSE-1 superficial can be the seed", section 4): larger ones can
   as well (section 4.1).
9. **"Capillaries add nothing or cost" with the thin-volume instrument** (In short 4, section 9.2). True of
   the rows, and the report itself traces the sign on OCTA-500 to how much is marked. It stands here because
   the sentence invites being carried forward as a property of that instrument, which the run does not show:
   at equal marked fractions the sign turns on OCTA-500, and on ROSE-1 it is one training against one.

### 6.3 Smaller slips

- "150 eyes" of OCTA-500: the development part holds 150 images of 149 eyes (10333 and 10388 are one image
  with two labels: protocol, section 11, point 9; confirmed).
- "The protocol reads 3 points of cl-F1@3 as nothing there" (sections 3.4 and 4): the protocol says so of
  the nine test images, not of these 30.
- The sentence that the instruments' presets were fitted on all 39 ROSE-1 pictures stands above every ROSE-1
  table of sections 3, 6 and 8 and under the short table of 9.1; the ROSE-1 rows of the tables of sections 4
  and 5 have it only through section 2.
- "The grid of thresholds ends too early" (section 10, point 7): for the OCTA-500 rows no grid would do; the
  threshold would have to be chosen on other pictures than the simulated ones.
- "Within 2 px of the label" is two things in the report: two steps of the 4-neighbourhood in the table of
  section 7.2, a square of 5 x 5 px in the tables of section 8. By the second, the column of 7.2 (surplus
  marks within 2 px) would read 0.99, 0.77, 0.93, 0.81, 0.95, 0.95 instead of 0.98, 0.74, 0.85, 0.77, 0.91, 0.91.
- Section 5 pairs seed 0 of one set with seed 0 of the other and seed 1 with seed 1. Seeds of two sets have
  nothing in common; all four pairings count (section 4.3: OCTA-500 +1.4, +6.1, +1.6, +6.3; ROSE-1
  superficial +2.1, +3.7, +2.3, +3.9).

## 7. Corrections before the report is quoted

In order of weight. None changes a number of a table.

1. Take the cause of the low OCTA-500 rows back to what section 6 of the report says ("both, and this pilot
   cannot split them"), in the short version, in sections 9.1 and 9.4 and in point 1 of section 10; add the
   two facts of section 6.2, point 1 here (own pictures against real ones; the earlier simulator's row with
   the same rule).
2. Say in section 5 that on OCTA-500 every difference between two pilot sets is a difference of marked
   fractions, with the numbers at equal marked fractions beside the rows; take the counts "better on N of M"
   out as support, or put the count between two trainings of one set beside them.
3. "The sign is safe" -> "held in both trainings, in all four pairings". Design: not "likely". Twigs: no
   "about a point".
4. Section 4, third point: the operating point explains the spread on OCTA-500, not on ROSE-1.
5. The null set on ROSE-1 superficial: give the margin at the graders' marked fraction beside the row.
6. Sections 3.4 and 8: the thin-volume deep row hangs on a step of the grid (ceiling 0.758; 0.444 at
   0.70, 0.010 at 0.75).
7. The slips of section 6.3, and in section 6 the cell 0.310 (not defined for that network).

For the owner of the harness, not for the report: the memory format (section 2), and that
`check_protocol.py` fails after any development run until the protocol is filled again (the report, section
10, point 13: confirmed).

## 8. Limits of this verification

- 2 of the 20 trainings on simulated sets were made again, both of one set on one test. That the other 18
  are what their sets give rests on the same code, the same command and on weights that give their records.
- No further seed was trained. Where section 4.4 says "no" or "not as likely", the effect stays open; what
  would settle it is a second training of the four thin-volume sets on OCTA-500 and ROSE-1 superficial
  (outside the scope that the coordinator set).
- The readings at equal marked fractions are diagnoses of mine, made after the rows were seen. Moving a
  threshold to another network's marked fraction uses no label; "at the graders' fraction" uses the mean
  labelled fraction of the real images. They take rows apart; they are not rows.
- The sets were not checked again beyond their checksums (`pilot/check.md` stands for them), nor the
  prototypes, nor the harness (its own check and verification stand for it). Of the colleague's sheets two
  open ones were looked at; the three restricted ones were not opened.
- No test part was read, so nothing here says how any set would score there.

## 9. Scripts, compute, what was changed

| script (`pilot/verify/`) | what it does | output (`pilot/verify/out/`) |
|---|---|---|
| `v1_tables_from_records.py` | the tables of sections 3, 4, 5, 9.1 and 12 from the run records, against the parsed report | `v1_tables.json` |
| `v2_records_audit.py` | every record by its statements and by content; sets, test mode, weights, pictures, job logs, code | `v2_audit.json` |
| `make_shadow.sh`, `retrain_queue.py`, `v3_compare_retrained.py` | two trainings from scratch in a shadow root; records and weights compared | `v3_retrained.json`; `verify/shadow/` |
| `vlib.py` | own readers (development parts only), own standardisation, own scores | |
| `v4_rescore.py`, `v4b_memory_format.py`, `v4c_compare_tables.py` | every network applied again; the memory format; the tables of sections 6 and 8 | `v4/`, `v4b_memory_format.json`, `v4c_tables.json` |
| `v5_reverse_train.py`, `v5_reverse_apply.py`, `v5b_compare.py` | the reverse test: both networks trained again and compared; applied again; section 7 | `v5_train__*.json`, `v5/`, `v5b_tables.json` |
| `v6_effects.py`, `v6b_deep.py`, `v6c_missed_outputs.py` | each difference at equal marked fractions; the deep row beyond the grid; the outputs on missed label pixels | `v6_effects.json`, `v6b_deep.json`, `v6c_missed.json` |
| `v7_summary_rows.py`, `v7_prose.py` | the summary's rows and the report's sentences against the records and weights | `v7_summary_rows.json`, `v7_prose.json` |
| `v9_tables.py`, `v9_write_report.py`, `report_template.txt` | this file | `pilot/verify.md` |

- Trainings: four, one at a time, one thread each, never beside another training process: two on a
  simulated set (2,000 steps; 8 minutes of CPU together, largest process 707 MB)
  and the two of the reverse test on open real labels (180 s and 361 s of training). The load average was
  2.8 to 7.8 throughout (other sessions' work); everything else was inference at low priority, one or two
  processes.
- Weights: the two of the shadow root (`verify/shadow/eval/weights/`, networks that saw simulated pictures
  only). The two networks trained on open real labels were compared in memory and not kept. No network of
  this verification saw a ROSE image or label in training; no picture was written, so none shows ROSE; the
  outputs hold numbers per image and histograms of network outputs without positions.
- Changed: nothing of the harness (code, records, weights, tables, protocol: checksums before and after),
  no file of the sets, nothing of the repository, none of the colleague's files but `pilot/runs_log.md`, to
  which the log of this verification was appended below a marked line (the 334 lines above it are as they
  were: `verify/out/state_before/runs_log_colleague.md`). New: `pilot/verify/`, `pilot/verify.md`.
