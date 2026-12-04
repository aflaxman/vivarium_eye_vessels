# Addendum to the protocol: the few-label test (section 7) in a development form

Fixed on 04 December 2026, 02:09 UTC, before the first training of this experiment. The SHA-256 of this file is taken by the queue when it starts and written into every record; a record made under another text is refused, not pooled. Above this text stands `eval/protocol.md` (sections 1 to 4, 6, 7, 9.3, 9.4, 11); where the two differ it is said here. Code: `eval/few_dev/code/` (`fd_*.py`); it imports the harness in `eval/code/` and changes no file of it. Records: `eval/few_dev/runs/`. Tables: `eval/few_dev/results.md`. Log: `eval/few_dev/log.md`.

## 1. What is asked, and what this form is

The owner asked for simulated pictures that can be used for PRE-TRAINING: does a network that starts from them do better, with few real labels, than one that starts from nothing, from a null set (random curves) or from another group's simulator? The rows "simulated set only" of the harness (no real label) are a stand-in for that question. Section 7 of the protocol is the test that asks it, and the harness allows it on the test parts only.

This experiment is section 7 with ONE difference: a network is scored on the real VALIDATION part of a set, not on its test part. The k labelled images are drawn from the real training part exactly as section 7 draws them (`datasets.few_label_draw`), and they are trained on with the harness's own function (`train.run_and_score`, called unchanged; only the list of scored images is another). The TEST parts (Giarratano regions 31 to 55, the ROSE-1 test folders, OCTA-500 eyes 10451 to 10500) are not opened, read, listed or scored by anything here: they are kept for one final comparison.

The protocol says that the development mode has no few-label runs, "because they train on real training images, the very images it scores on" (section 6). That is true of the development part as the harness scores it (training and validation parts together). Here the validation part ALONE is scored, and the code refuses a run whose scored images are not exactly that part, or share an image, a unit (scan, subject, eye) or a picture with the images trained on.

Two more departures from section 7, both smaller: of its five sizes (k = 1, 2, 5, 10, 20) three are run (1, 5, 20); and every record holds, beside the harness's numbers, a second reading with a wider threshold grid and a check of the network's output for a ceiling (section 2.6). The first reading of every run is the harness's, as section 7 defines it.

## 2. What is drawn, trained and scored

### 2.1 Tests, scored images, score

| test (name in the code) | label of the graders | images scored: the validation part, all of it and nothing else | score of a run |
|---|---|---|---|
| Giarratano (`giarratano`) | every visible vessel, as pixels | 9: 22 to 30 | Dice, mean over the 9 images |
| OCTA-500 3 mm (`octa500_3m`) | large vessels, as strokes | 10: 10441 to 10450 | Dice, mean over the 10 images |
| ROSE-1 superficial (`rose1_svc`) | thick vessels as pixels and thin ones as lines one pixel wide (`gt`) | 5: train_26 to train_30 | Dice, mean over the 5 images |
| ROSE-1 deep (`rose1_dvc`) | hand-drawn centre lines around the avascular zone, grown by one pixel for training | 5: train_26 to train_30 | cl-F1@3 (centre lines within 3 px), mean over the 5 images |

The score is the harness's primary score of the set (the one its threshold is chosen by). Other scores of the harness stand beside it in the tables (clDice, cl-F1@1 and the marked fraction for the mask labels; cl-rec@3, cl-prec@3, the in-zone scores and the marked fraction for ROSE-1 deep); nothing is read from them by rule.

### 2.2 The starts

For every test: from scratch, the null set, the earlier simulator, and two sets of this project that the coordinator chose from the zero-shot tables of the transfer stage and of the grader stage (development parts). A start is the saved network of SEED 0 of its tag (`experiments.weights_path(tag, test, "unet", 0)`), the network that the harness's own `few_labels()` continues. The plan block (section 7) names each file by its SHA-256, and a run refuses any other file. No network is trained by this experiment to fill a gap: all 16 exist.

| test | start (tag) | what it is | threshold of its own record | its score on the validation part before any real label (known before this text was fixed) | a second training of the set exists |
|---|---|---|---|---|---|
| Giarratano | `nullcurves` | the NULL SET of the harness: random bright curves on noise, no anatomy (protocol, section 6) | 0.5 | 0.826 | yes |
| Giarratano | `kreitner` | the earlier simulator: the 500 public images of Kreitner et al. 2024 with its authors' label cuts (protocol, section 5) | 0.5 | 0.823 | yes |
| Giarratano | `g1_units_svc` | project set, pattern 'units', superficial slab; label by the new rule (read from the picture) | 0.2 | 0.843 | yes |
| Giarratano | `g1_sprouts_svc` | project set, pattern 'sprouts', superficial slab; label by the new rule | 0.3 | 0.842 | yes |
| OCTA-500 3 mm | `nullcurves` | the NULL SET of the harness: random bright curves on noise, no anatomy (protocol, section 6) | 0.45 | 0.604 | yes |
| OCTA-500 3 mm | `kreitner` | the earlier simulator: the 500 public images of Kreitner et al. 2024 with its authors' label cuts (protocol, section 5) | 0.55 | 0.787 | yes |
| OCTA-500 3 mm | `g1lumen_units_inner` | project set, pattern 'units', slab of both complexes; large vessels cut by lumen | 0.5 | 0.874 | yes |
| OCTA-500 3 mm | `g1_units_inner` | the same pictures; large vessels read from the picture (the new rule) | 0.15 | 0.833 | yes |
| ROSE-1 superficial | `nullcurves` | the NULL SET of the harness: random bright curves on noise, no anatomy (protocol, section 6) | 0.45 | 0.499 | yes |
| ROSE-1 superficial | `kreitner` | the earlier simulator: the 500 public images of Kreitner et al. 2024 with its authors' label cuts (protocol, section 5) | 0.5 | 0.668 | yes |
| ROSE-1 superficial | `g1s_units_svc` | project set, pattern 'units', superficial slab; the stricter variant of the new rule. ONE training of it exists | 0.25 | 0.673 | NO |
| ROSE-1 superficial | `r2_units_all_svc` | project set of round 2, pattern 'units', superficial slab, every capillary drawn; the old label | 0.45 | 0.652 | yes |
| ROSE-1 deep | `nullcurves` | the NULL SET of the harness: random bright curves on noise, no anatomy (protocol, section 6) | 0.5 | 0.177 | no |
| ROSE-1 deep | `kreitner` | the earlier simulator: the 500 public images of Kreitner et al. 2024 with its authors' label cuts (protocol, section 5) | 0.5 | 0.157 | no |
| ROSE-1 deep | `g1_units_dvc` | project set, pattern 'units', deep slab; label by the new rule | 0.85 | 0.582 | yes |
| ROSE-1 deep | `g1old_units_dvc` | the same pictures; the old label | 0.95 (END OF THE GRID) | 0.538 | yes |

Why these sets (coordinator's notes of 01:24 and 01:33 UTC, 4 December; the grader stage's independent check, `grader/verify/verify_answer.md`, found none of the eight project rows wrong as a number). OCTA-500: the best simulated row (large vessels cut by lumen) beside the same pictures with the label read from the picture, a real contrast of four points before any label: does the label rule of the start still matter once real labels are added? Giarratano: the new label rule on two patterns. ROSE-1 superficial: the stricter variant (best row at its own threshold; one training) beside the old label on the same kind of pictures (ahead by 0.3 to 0.5 points once a real number sets the threshold). ROSE-1 deep: the new rule beside the old label on the same pictures; before any label these two carry no difference between them (section 4, rule 8). Which training each deep start is: for `g1_units_dvc` the network of seed 0 is the LOWER of its two trainings before any label (cl-F1@3 0.669 against 0.734 on the development part, at their own thresholds), for `g1old_units_dvc` the higher (0.615 against 0.593, both at the end of the grid).

### 2.3 The k images

k = 1, 5 and 20 real labelled images of the training part; three draws for each k (draws 0, 1, 2 of `datasets.few_label_draw(test, k, draw)`, the draws of `eval/splits.json`, the same for every start). For Giarratano an image is one region of 0.9 mm (a ninth of the area of the others), and k = 20 is 20 of its 21 training regions. The identifiers of every draw are in the plan block; a run whose images are not those is refused.

### 2.4 The training

The small U-Net of the harness (118,305 parameters), trained on the k images for 500 / 600 / 1000 steps (k = 1 / 5 / 20) of batch 4 with windows of 64 px, once from scratch (learning rate 0.002) and once from each start (0.0003); seed 100 + draw for every start of a draw; one thread; augmentation, loss, optimiser and schedule as protocol section 4; a fixed number of steps, the last weights, no early stopping, no model selection. These are the harness's constants (`experiments.STEPS_FEW`, `FEW_CROP`, `LR_SCRATCH`, `LR_FINETUNE`); a run is refused if the plan block and the harness disagree on one of them. The networks that are trained further are never written to disk, for any test.

### 2.5 The threshold, and the row before any label

The probability threshold of a run comes from its k training images: the one of the harness's grid (0.05 to 0.95 in steps of 0.05) with the best mean score on them, the one nearest 0.5 where several are within 0.002 of the best (`train.choose_threshold`). No validation image has a say. Every table starts from a row "before any real label": the saved network of a start on the same validation images with the threshold of its own record, which was taken from its simulated validation pictures. That reading must give the scores of the validation images in the network's development record again, or nothing is written.

### 2.6 Three things beside the harness's numbers (coordinator's note of 01:33)

- **End of the grid.** A record says when its threshold is the lowest or the highest of the grid, and the tables mark it.
- **Wider grid.** A second reading of the same network: the harness's own choice of the threshold on the k images and its own scoring, with the grid widened at both ends by 0.002, 0.005, 0.01, 0.02, 0.03, 0.04 and 0.96, 0.97, 0.98, 0.99, 0.995, 0.998. It is used by rule 4 of section 4 and for nothing else.
- **Ceiling.** For every network, the highest output on the scored pictures and the share of pixels that have it (to 1e-6). A network is said to have a CEILING when more than 0.001 of the pixels of a picture have its highest output and that output is below 0.999999: it cannot mark fewer pixels than those at its ceiling, and with a threshold above the ceiling it marks nothing. (Two deep networks of the grader stage had 3.7 % and 6.3 % of the pixels at outputs of 0.80 and 0.75; a sound one has about 4e-7.) The 16 starts were checked on real TRAINING pictures before this text was fixed, with no label read and no score computed (`logs/starts_check.json`): none has a ceiling (largest share of pixels at the highest output: 1.9e-04).

## 3. The plan, its order and its cost

4 tests x 5 starts x 3 sizes x 3 draws = 180 trainings, and 16 readings of saved networks without training. Order of the queue (coordinator's note 5): Giarratano, OCTA-500, ROSE-1 superficial, ROSE-1 deep; within a test the zero-shot readings, then k = 5, k = 1, k = 20; within a k draw by draw, the five starts of a draw together (so a cut never leaves a draw with half its starts). The tables are written again after every block.

Cost, measured on this machine before the text was fixed (`logs/timing/blind.jsonl`: the code path of a cell on a draw of no plan, draw 7 with seed 107, from scratch; nothing but seconds was kept; load average 3.7 to 5.6 on four processors; one thread; nice 5; the queue's scheduling group at -5 as the two queues before it set theirs):

| test | one training, whole process: k = 1 / 5 / 20 | 15 trainings of each k (5 starts x 3 draws) |
|---|---|---|
| Giarratano | 26 s / 31 s / 54 s | 28 min |
| OCTA-500 3 mm | 26 s / 33 s / 52 s | 28 min |
| ROSE-1 superficial | 27 s / 32 s / 52 s | 28 min |
| ROSE-1 deep | 28 s / 36 s / 63 s | 32 min |

Together 115 minutes of trainings, and a few minutes for the 16 readings and the tables: about two hours of the three that were given. NOTHING WAS CUT: all four tests with k = 1, 5 and 20. ROSE-1 deep, the test that was to be cut first if time had been short, costs 32 minutes. The hour that is left is margin for a busier machine (a load of 6 to 9 was announced; the transfer stage measured that a training keeps 96 % of a core with the group weight and gets 52 % without it), and for the waits: the queue starts a job only when no other process on the machine has PyTorch loaded. If the queue is stopped early all the same, what is missing is what comes last in the order above; a cell with fewer than three draws gets no reading, and nothing is run in another order to mend it.

## 4. How a result is read

Fixed here and computed by `code/fd_tables.py`; the tables print the reading of every cell, nobody chooses it afterwards. A point is 0.01 of a score.

1. **The number is a paired difference on the same draw.** For a test, a k and two starts a and b: d = score of a minus score of b on the same k images with the same seed, for each of the three draws; m is the mean of the three d and s their standard deviation (n - 1). b is scratch (does the start help at all?), or another pre-trained start. Means of single starts are in the tables for orientation; no difference between two starts is read off two means.
2. **One cell.** A cell reads **up** (or **down**) only if (i) the three d have one sign, (ii) |m| > s: no difference under the spread over the draws is read as anything, and (iii) |m| is not under the floor of rule 3. Otherwise it reads **nothing**.
3. **Floors.** 0.010 for Dice and 0.030 for cl-F1@3: what the protocol says two trainings of one simulated set and a change of the step count move a row by (section 11, point 7). Every start here is ONE training of its set; a difference between two starts that is smaller than what two trainings of one set differ by cannot be put on the sets. On ROSE-1 deep the two trainings of `g1_units_dvc` lie 6.6 points apart before any label, so every difference that involves that start has a floor of 0.066.
4. **Both grids.** A cell keeps its reading only if rule 2 gives the same reading with the wider grid of section 2.6. A difference that lives at the end of a threshold grid is read as nothing.
5. **Ceiling.** A ceiling is reported, not excused and not hidden. Every run whose network has one is named above its table with its highest output and the share of pixels at it, and its cells are marked. Its score stands as measured: such a network has one operating point at or below its ceiling, the threshold from the k images finds it (a threshold above the ceiling marks nothing on the k images and is never the best), and no reading in this experiment moves a threshold past a ceiling, which is what made a reading of the grader stage fail. The planted tests showed what to expect: networks trained from scratch for 30 steps had ceilings (4 % of the pixels at an output of 0.55). So a ceiling is first of all a sign of a network that has not finished training, and what it costs is in the score. A run that marks NOTHING on a validation picture is named in the same place.
6. **Over k.** A difference is CARRIED on a test when its cells read the same direction at two or more of the three k and the other direction at none. A single cell is weak evidence: with three draws and no true difference a cell passes (i) and (ii) by chance in 21 of 100 cases (one sign alone in 25; `logs/rule/chance.json`, independent normal differences), and a difference is carried by chance in about 6 of 100. The plan has 48 cells against scratch and 69 cells between pre-trained starts that are read: about a fifth of them would read up or down with no difference anywhere, were it not for rules 3 and 4. So single cells are reported and not built on; what is built on is what is carried.
7. **Use of labels, or a saving of training time.** The from-scratch runs are not converged at these step counts (protocol, end of section 7: still gaining two points per doubling of the steps with one image, one with five). So a gain over scratch of a point or two at equal steps is partly a saving of training time. A gain over scratch speaks for better use of labels only if it reads up at k = 20, or reads up at some k with m above 0.040 (twice the two points). Everything else that reads up against scratch is written as "no more than a saving of training time can be read".
8. **ROSE-1 deep** is read as a simulated start against scratch, against the null set and against the earlier simulator. The pair of the project's two deep starts (`g1_units_dvc` minus `g1old_units_dvc`) is NOT read, whatever it shows: the two carry no difference between them before any label (with the threshold free the new label minus the old one is +0.6 points, -3.5 to +4.6 over the pairings of trainings; coordinator's note of 01:33). And no gain over scratch is read as better use of labels there: 8 of the 15 from-scratch runs of the protocol on this set had not converged at these step counts, so a difference to scratch measures the reliability of training on few sparse labels (protocol, section 9.3). The label marks a ring around the avascular zone only, and the validation part is five pictures.
9. **What the owner's question gets for an answer**, per test and per set S of the project: S minus scratch (does starting from S beat starting from nothing?), S minus the null set (does S teach more than random curves do?), S minus the earlier simulator (is S the better start than another group's simulator?), and the two sets of the project against each other (which label rule or pattern is the better start; not on ROSE-1 deep). Each is answered "yes, up" or "yes, down" only where the difference is carried (rule 6); "at one k only" is said as such; everything else is "this test shows no difference". The null set minus scratch and the earlier simulator minus scratch are the yardsticks beside every answer. Where a start gains little before any real label, the question is still open and this test is what answers it: how fast k real labels move it to what the graders mark.
10. **Nothing is mended after the fact.** A run that fails is run again from its start and gives the same record (same draw, same seed); three failures in a row end the queue. No run is repeated with another seed, no start is exchanged, no k or draw is added, no threshold rule is changed once the first training has been made. A change is a new addendum with a new SHA-256, and its records are never pooled with these. The tables say how many versions of the code are among the records; records of two versions are pooled only if the change is shown not to touch a number.
11. **No composite score.** A table per test; no number is formed across tests.
12. **The row before any label** is one number per start, not paired with a draw. The tables give "after k labels minus before any" beside it as a description (the protocol found that one labelled region of Giarratano can leave a pre-trained network worse on the validation part than no label, section 7); no reading is made of it by rule.

## 5. What this test cannot show

- **Small validation parts**: 9 regions (of 4 scans), 5 images, 5 images, 10 eyes. A run's score is a mean over that few pictures; the spread over the three draws does not show what other validation pictures would do. Only the paired differences are read, and those only by the rule above.
- **Three draws.** They show a direction, not a size (protocol, section 9.3: "with three draws the size of the difference is uncertain by nearly its own amount"). A true difference as large as the spread of the per-draw differences is read up in only 55 of 100 cells, one twice as large in 92: "nothing" means "not shown", not "absent". At k = 20 the three draws share most of their images (20 of 21 regions of Giarratano, 20 of 25 images of ROSE-1), so their spread is mostly the seed's.
- **One training per start.** The network of seed 0 of each set; what a second training of the same set would do as a start was not measured (the floors of rule 3 stand in for it). `g1s_units_svc` has no second training at all.
- **One architecture, one schedule.** A small U-Net, 500 to 1,000 steps, one learning rate for training further (3e-4), which was chosen on the validation parts of Giarratano and OCTA-500 with the earlier simulator's network, draw 0, k = 1 and 5 (protocol, section 7): on those cells the earlier simulator has the rate that suited it. The size of a gain is tied to these choices; with the first rate tried (1e-3) the earlier simulator's gain on Giarratano was absent.
- **The labels are their graders' policy.** Each test scores agreement with what its graders chose to mark (one rater for Giarratano; strokes for OCTA-500; thick pixels and thin lines for ROSE-1; a ring of centre lines for ROSE-1 deep), not vessels as such. A start whose label follows another policy has to unlearn it, and this test counts that against it.
- **One null set, and one earlier simulator with its authors' labels.** "More than random curves teach" means more than THESE random curves: a null set is one of a family, and on ROSE-1 superficial another one stood 7 points higher before any label (protocol, section 9.3). And the earlier simulator starts with its authors' label cuts: on OCTA-500 its pictures with stroke labels stood 4.6 points higher before any label (protocol, section 9.3; the saved network `kreitnerstroke` is not a start of this plan), so a lead of a project set over `kreitner` there is partly a lead of the label rule, not of the pictures.
- **The validation parts are not untouched.** (a) The validation parts of ROSE-1 and Giarratano are not clean for the PICTURES of the project's sets: the renderer's AngioVue numbers were fitted on all 30 scans of the ROSE-1 train folder, and the stroke of its `all` label was set on Giarratano regions 1 to 30, training and validation parts alike (`round2/judging/transfer/verify.md`, section 6, point 4; passed on unverified). This stands beside every validation number of a project set on these two tests; OCTA-500's validation eyes were not used that way. (b) The sets were chosen from zero-shot tables of the development parts, which contain the validation parts: the chosen starts' rows before any label are slightly favoured by that choice. (c) The learning rate (above) and the thresholds of the networks trained on all labels were chosen on these validation parts.
- **Not the test parts.** This is the development form. Whatever it shows is to be confirmed once, on the test parts, with section 7 as it stands; ROSE-1's final comparison has to give its score with and without the test images 01, 05 and 08 (note of the coordinator, 3 December 23:29).
- **Data.** Giarratano is split by scan, not by subject; the OCTA-500 copy is provisional and about a fifth of its eyes are diseased; ROSE-1 deep is a weak test (protocol, section 11, points 1, 3 and 9).

## 6. What was known, and what was run, before this text was fixed

- Known: the zero-shot scores of every start on the development parts and on the validation parts (the tables of the transfer and grader stages; the column of section 2.2), and the harness's pilot for the learning rate (protocol, section 7), which is this development form for one start: the earlier simulator's network, draw 0, k = 1 and 5, on Giarratano (0.787, 0.830) and OCTA-500 (0.885, 0.892). No other few-label number on a validation part existed.
- Run by this stage before the text was fixed: (1) the blind timing of section 3 (13 trainings on draw 7, which is in no plan: one by hand and 12 through the queue; seconds only, no score printed or kept); (2) the check of the 16 starts for a ceiling on real training pictures (no label, no score); (3) the planted tests (`code/fd_tests.py`): guards, the table maker on hand-made records, the queue with a stand-in child, a leak planted on SYNTHETIC pictures, and tiny runs of 3 and 4 steps on real training pictures whose records were compared with each other and with the harness's own call for equality (their scores, of networks after 3 or 4 steps, were not printed and say nothing of a start). Their records lie under `tests_out/`, never in `runs/`.
- Run after the text was fixed and before the queue: the planted tests that need it (`fd_tests.py real_plan zero pilot`): the plan block against the harness's files; the 16 zero-shot readings in a root of their own; and four cells with the plan's own sizes that must give the harness's pilot records again per image (the earlier simulator, draw 0, k = 1 and 5: the numbers named above). The queue makes all of them again in `runs/`.

## 7. The plan block

The queue (`code/fd_queue.py`), the function that runs a cell (`code/fd_core.py`) and the table maker (`code/fd_tables.py`) take the jobs, their order and every number below from this block and from nowhere else. Start of the queue, by the next stage:

    cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_dev
    setsid nohup /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python -I -B code/fd_queue.py >> logs/queue.out 2>&1 < /dev/null &

(`--dry-run` lists the jobs; a file `STOP` in the folder ends the queue after its running job, `PAUSE` holds it; started again it goes on from its records.)

<!-- PLAN-JSON-BEGIN -->
```json
{
 "tests": [
  "giarratano",
  "octa500_3m",
  "rose1_svc",
  "rose1_dvc"
 ],
 "inits": {
  "giarratano": [
   "scratch",
   "nullcurves",
   "kreitner",
   "g1_units_svc",
   "g1_sprouts_svc"
  ],
  "octa500_3m": [
   "scratch",
   "nullcurves",
   "kreitner",
   "g1lumen_units_inner",
   "g1_units_inner"
  ],
  "rose1_svc": [
   "scratch",
   "nullcurves",
   "kreitner",
   "g1s_units_svc",
   "r2_units_all_svc"
  ],
  "rose1_dvc": [
   "scratch",
   "nullcurves",
   "kreitner",
   "g1_units_dvc",
   "g1old_units_dvc"
  ]
 },
 "ks": {
  "giarratano": [
   5,
   1,
   20
  ],
  "octa500_3m": [
   5,
   1,
   20
  ],
  "rose1_svc": [
   5,
   1,
   20
  ],
  "rose1_dvc": [
   5,
   1,
   20
  ]
 },
 "draws": [
  0,
  1,
  2
 ],
 "net": "unet",
 "steps": {
  "1": 500,
  "5": 600,
  "20": 1000
 },
 "window_px": 64,
 "batch": 4,
 "lr_scratch": 0.002,
 "lr_finetune": 0.0003,
 "seed_base": 100,
 "threads": 1,
 "pretraining_seed": 0,
 "primary": {
  "giarratano": "dice",
  "octa500_3m": "dice",
  "rose1_svc": "dice",
  "rose1_dvc": "cl_f1"
 },
 "scored_ids": {
  "giarratano": [
   "22",
   "23",
   "24",
   "25",
   "26",
   "27",
   "28",
   "29",
   "30"
  ],
  "octa500_3m": [
   "10441",
   "10442",
   "10443",
   "10444",
   "10445",
   "10446",
   "10447",
   "10448",
   "10449",
   "10450"
  ],
  "rose1_svc": [
   "train_26",
   "train_27",
   "train_28",
   "train_29",
   "train_30"
  ],
  "rose1_dvc": [
   "train_26",
   "train_27",
   "train_28",
   "train_29",
   "train_30"
  ]
 },
 "draw_ids": {
  "giarratano": {
   "5": [
    [
     "15",
     "16",
     "19",
     "4",
     "8"
    ],
    [
     "1",
     "3",
     "5",
     "6",
     "7"
    ],
    [
     "10",
     "11",
     "12",
     "4",
     "9"
    ]
   ],
   "1": [
    [
     "1"
    ],
    [
     "11"
    ],
    [
     "9"
    ]
   ],
   "20": [
    [
     "1",
     "10",
     "11",
     "12",
     "13",
     "15",
     "16",
     "17",
     "18",
     "19",
     "2",
     "20",
     "21",
     "3",
     "4",
     "5",
     "6",
     "7",
     "8",
     "9"
    ],
    [
     "1",
     "10",
     "11",
     "12",
     "13",
     "14",
     "15",
     "16",
     "17",
     "18",
     "19",
     "20",
     "21",
     "3",
     "4",
     "5",
     "6",
     "7",
     "8",
     "9"
    ],
    [
     "1",
     "10",
     "11",
     "12",
     "13",
     "14",
     "15",
     "17",
     "18",
     "19",
     "2",
     "20",
     "21",
     "3",
     "4",
     "5",
     "6",
     "7",
     "8",
     "9"
    ]
   ]
  },
  "octa500_3m": {
   "5": [
    [
     "10304",
     "10314",
     "10360",
     "10375",
     "10405"
    ],
    [
     "10301",
     "10313",
     "10357",
     "10395",
     "10435"
    ],
    [
     "10348",
     "10353",
     "10370",
     "10390",
     "10405"
    ]
   ],
   "1": [
    [
     "10374"
    ],
    [
     "10377"
    ],
    [
     "10375"
    ]
   ],
   "20": [
    [
     "10301",
     "10309",
     "10320",
     "10328",
     "10332",
     "10338",
     "10341",
     "10346",
     "10347",
     "10358",
     "10366",
     "10367",
     "10380",
     "10386",
     "10390",
     "10398",
     "10403",
     "10404",
     "10407",
     "10419"
    ],
    [
     "10308",
     "10312",
     "10316",
     "10317",
     "10323",
     "10340",
     "10356",
     "10374",
     "10379",
     "10380",
     "10390",
     "10412",
     "10419",
     "10421",
     "10422",
     "10425",
     "10429",
     "10430",
     "10432",
     "10435"
    ],
    [
     "10313",
     "10319",
     "10322",
     "10335",
     "10340",
     "10354",
     "10360",
     "10361",
     "10364",
     "10369",
     "10371",
     "10375",
     "10378",
     "10387",
     "10388",
     "10390",
     "10394",
     "10400",
     "10401",
     "10404"
    ]
   ]
  },
  "rose1_svc": {
   "5": [
    [
     "01",
     "03",
     "15",
     "16",
     "20"
    ],
    [
     "06",
     "08",
     "15",
     "18",
     "24"
    ],
    [
     "02",
     "07",
     "10",
     "11",
     "25"
    ]
   ],
   "1": [
    [
     "07"
    ],
    [
     "13"
    ],
    [
     "25"
    ]
   ],
   "20": [
    [
     "02",
     "04",
     "05",
     "07",
     "08",
     "09",
     "10",
     "11",
     "12",
     "13",
     "14",
     "15",
     "16",
     "17",
     "20",
     "21",
     "22",
     "23",
     "24",
     "25"
    ],
    [
     "01",
     "02",
     "03",
     "04",
     "05",
     "06",
     "07",
     "08",
     "10",
     "11",
     "12",
     "13",
     "15",
     "16",
     "17",
     "18",
     "19",
     "20",
     "21",
     "23"
    ],
    [
     "01",
     "03",
     "04",
     "05",
     "08",
     "09",
     "10",
     "11",
     "12",
     "13",
     "14",
     "15",
     "16",
     "18",
     "19",
     "21",
     "22",
     "23",
     "24",
     "25"
    ]
   ]
  },
  "rose1_dvc": {
   "5": [
    [
     "01",
     "09",
     "14",
     "22",
     "24"
    ],
    [
     "02",
     "03",
     "04",
     "20",
     "25"
    ],
    [
     "08",
     "09",
     "13",
     "14",
     "25"
    ]
   ],
   "1": [
    [
     "01"
    ],
    [
     "03"
    ],
    [
     "16"
    ]
   ],
   "20": [
    [
     "01",
     "02",
     "03",
     "04",
     "05",
     "06",
     "07",
     "09",
     "11",
     "12",
     "13",
     "14",
     "15",
     "18",
     "19",
     "20",
     "21",
     "22",
     "23",
     "25"
    ],
    [
     "01",
     "02",
     "03",
     "04",
     "05",
     "06",
     "07",
     "09",
     "11",
     "12",
     "13",
     "15",
     "16",
     "18",
     "20",
     "21",
     "22",
     "23",
     "24",
     "25"
    ],
    [
     "01",
     "02",
     "03",
     "05",
     "07",
     "08",
     "09",
     "10",
     "11",
     "12",
     "13",
     "14",
     "15",
     "16",
     "17",
     "18",
     "19",
     "22",
     "23",
     "25"
    ]
   ]
  }
 },
 "weights_sha256": {
  "giarratano": {
   "nullcurves": "3347c19bf25df8e19be9925b69cdfc51fa686811d0a0f2b6b74a03b419c83096",
   "kreitner": "3154280e8766be76cae61d7d133584790a1486187f0af1337b28ced65c5755e6",
   "g1_units_svc": "4bea00e1f81602d764bdc48ad7ef83883ad8bd5240cd6cc1b9bc0048d25dee1b",
   "g1_sprouts_svc": "c476b58c25dafd36c19dae5cca79eb09007c0eb4503b0d930e3735efabd5f771"
  },
  "octa500_3m": {
   "nullcurves": "c9d013eb79b65d70d31870cdb7c5375c695b4b60908d500490a11e5379acf951",
   "kreitner": "bbee08153cc599e06f2f4fb481c07502943495d827d9b9eb1dd9e6102deda779",
   "g1lumen_units_inner": "075030e3ea086faded46c62d74ad0e72cfe029015bd4bd6b59525c6f10e1b814",
   "g1_units_inner": "dc58d48f3b786beef650c939a9df424261545feaf345c0d361c1e46ef6105a3d"
  },
  "rose1_svc": {
   "nullcurves": "5d0798d5749d31e9707bef1ea1d2c696d33a962583c74ded3cfc99c8afc49b91",
   "kreitner": "f33a3cf0aa28520fe8afc4ba429f474794912e4b4f967da2c945cd454c3f2ef2",
   "g1s_units_svc": "b9ca6fc28041ce341e81eb0bfdf67d715aa314aecfa09ac4f38439472b2812ae",
   "r2_units_all_svc": "83f86562702f69a99995f6619bdf5fb017f498dec7250d76038540b2f7ae1192"
  },
  "rose1_dvc": {
   "nullcurves": "ec683aa82eca41b63beeeda9d58da164d2069419139ec7a1c512b682704714fa",
   "kreitner": "36151b88cdb60ef0a50b3f50a07027e5bd33a4aefdb96b13630552ed7617db39",
   "g1_units_dvc": "3c30f6622f0896d2853017aef312c500ef2e740ad40d63ec57cdc1d9dd1bdfc6",
   "g1old_units_dvc": "92d4a34d668cb82d51ba492aabce5467a22256820cee41b875edd531619b6c67"
  }
 },
 "zero_shot_threshold": {
  "giarratano": {
   "nullcurves": 0.5,
   "kreitner": 0.5,
   "g1_units_svc": 0.2,
   "g1_sprouts_svc": 0.3
  },
  "octa500_3m": {
   "nullcurves": 0.45,
   "kreitner": 0.55,
   "g1lumen_units_inner": 0.5,
   "g1_units_inner": 0.15
  },
  "rose1_svc": {
   "nullcurves": 0.45,
   "kreitner": 0.5,
   "g1s_units_svc": 0.25,
   "r2_units_all_svc": 0.45
  },
  "rose1_dvc": {
   "nullcurves": 0.5,
   "kreitner": 0.5,
   "g1_units_dvc": 0.85,
   "g1old_units_dvc": 0.95
  }
 },
 "floors": {
  "giarratano": 0.01,
  "octa500_3m": 0.01,
  "rose1_svc": 0.01,
  "rose1_dvc": 0.03
 },
 "pair_floors": {
  "rose1_dvc|g1_units_dvc|g1old_units_dvc": null,
  "rose1_dvc|g1_units_dvc|scratch": 0.066,
  "rose1_dvc|g1_units_dvc|nullcurves": 0.066,
  "rose1_dvc|g1_units_dvc|kreitner": 0.066
 },
 "well_above": {
  "giarratano": 0.04,
  "octa500_3m": 0.04,
  "rose1_svc": 0.04,
  "rose1_dvc": null
 },
 "chance_of_a_cell": 0.211
}
```
<!-- PLAN-JSON-END -->

