# Addendum to the protocol: does the sunburst of the macula matter for pre-training?

Fixed on 04 December 2026, 05:21 UTC, before the first training of this experiment. The SHA-256 of this file is taken by the queue when it starts and written into every record; a record made under another text is refused, not pooled. Above this text stands `octa/eval/protocol.md` (sections 1 to 4, 6, 9, 11); where the two differ it is said here. After the model of `octa/eval/few_dev/addendum.md`. Code: `octa/macula/transfer_by_trees/build/code/` (`tt_*.py`); it imports the harness in `octa/eval/code/` and the guards of the few-label test in `octa/eval/few_dev/code/` and changes no file of either. Records: `build/runs/`. Tables: `build/tables.md`. Log: `build/log.md`.

## 1. What is asked, and what this experiment is

Near the macula the trees of the growth engine are a sunburst: many straight vessels of middle width aimed at the fovea. A study of the engine built a closing stage that thins it (S), its check found what S costs, a bounded form was built and judged (B\*: the bound with a slack of 0.3), and no look at any scale found a changed eye nearer a real macula than the unchanged one. The decision taken on the two checks of the bounded stage is that nothing of the stages goes into the engine now. The engine of the package is the one a blind panel judged at fundus scale; a change of it changes every eye and needs that judgement again.

So the question here is one of USE: the simulated pictures are to pre-train networks. If networks trained on eyes with the three kinds of trees do not differ on real labels, the engine stays as it is and the sunburst is written down as a known difference. This experiment is one pre-training run on each kind: for each of four tests, three training sets that differ in the trees of the eyes and in nothing else, the harness's network trained on each with no real label, scored on the real VALIDATION parts.

- **U**: the engine as it is (the patched copy `octa/macula/bounded/build/src` with its option off, which its two checks found to be the pinned engine to the last bit; `variants/U.json`).
- **S**: the studied closing stage (`variants/S.json`).
- **B\***: the bounded stage with a slack of 0.3 (`variants/Bs.json`), with `refine_rounds` 40 exactly as the file has it. Under the slack the eye depends on the round at which the stage is stopped (it does not come to rest in 120 rounds; `bounded/verify_counts`), so B\* means this stopping point and no other.

The TEST parts (Giarratano regions 31 to 55, the ROSE-1 test folders, OCTA-500 eyes 10451 to 10500) are not opened, read, listed or scored by anything here.

## 2. What is built, trained and scored

### 2.1 Tests, scored images, score

| test (name in the code) | label of the graders | images scored: the validation part, all of it and nothing else | score of a training |
|---|---|---|---|
| OCTA-500 3 mm (`octa500_3m`) | large vessels, as strokes | 10: eyes 10441 to 10450 | Dice, mean over the 10 images |
| Giarratano (`giarratano`) | every visible vessel, as pixels | 9: regions 22 to 30 | Dice, mean over the 9 images |
| ROSE-1 superficial (`rose1_svc`) | thick vessels as pixels and thin ones as lines one pixel wide (`gt`) | 5: train_26 to train_30 | Dice, mean over the 5 images |
| ROSE-1 deep (`rose1_dvc`) | hand-drawn centre lines around the avascular zone, grown by one pixel for training | 5: train_26 to train_30 | cl-F1 within 3 px (the harness's `cl_f1`), mean over the 5 images |

The score is the harness's primary score of the test (the one its threshold is chosen by). Nothing is read by rule from any other score. The validation parts of ROSE-1 and of Giarratano are NOT clean for this project's pictures: the renderer's numbers were fitted on all 30 scans of the ROSE-1 training folder and the stroke of an `all` label on Giarratano's regions 1 to 30 (`octa/round2/judging/transfer/verify.md`; passed on unverified). They are clean for THIS comparison, because the three sets of a test share one renderer and one label rule. This sentence stands beside every number of these two sets.

### 2.2 The sets

Per test the recipe of the set that the few-label test starts from, made on the three kinds of trees: the same bed generator, renderer, device, form, label rule, number of pictures per eye and file layout as that set.

| test | set whose recipe is copied (`octa/grader/sets/`) | pictures | label |
|---|---|---|---|
| OCTA-500 3 mm | `g1lumen_units_inner` | slab of both complexes | `large`: the large vessels CUT BY LUMEN from the truth (arteries and veins of both slabs from 18.2 um, drawn by round 2's width model less the graders' margin): round 2's `large2_rule.label_of` with round 2's rule file. The trees decide this label, which is the point |
| Giarratano | `g1_units_svc` | superficial slab | `all`: the grader stage's fitted rule of the picture (grey of 64 or more), then its one use of the truth |
| ROSE-1 superficial | `g1s_units_svc` | superficial slab (the same pictures as the set above) | `thick` and `thin`: the grader stage's stricter variant `s` |
| ROSE-1 deep | `g1_units_dvc` | deep slab | `thin`: the grader stage's fitted deep rule |

- **Bed generator**: the capillary design "units" of round 1 (`octa/design/units/proto`, `assemble.make(seed, (0, 0), 3.0, 0.6, prefix)`, default parameters), through round 2's own `build_network.main()`. This is NOT the engine study's `bed_proto` (the round 3 pattern): the copied sets were made with "units", so these are too. It runs on changed trees because it reads growth state and node table of an eye from a cache folder and takes its units from the terminals of that table; the cache holds the eye closed under the variant, and the run refuses to go on without it.
- **Renderer**: round 2's renderer in the version the copied sets were made with, BY CHECKSUM (`octa/round3/render_v1/octa_render.py`, SHA-256 `07332c435e196d844f56576be59e9b77aa7d3f240ebcdabe7640368cc72d0b51`, the checksum in every `meta.json` of round 2's sets). The file at `octa/round2/judging/render/octa_render.py` was replaced by a second version on 3 December at 21:24 and is not used. Device `angiovue_3mm` (304 px at 9.87 um), form "all" (every capillary at full signal), through round 2's own `render_sets.render_eye`.
- **Eyes**: seeds 6501 to 6524, 24 eyes that no stage has used and no rule of a stage was shaped on (not 6001 to 6008, on which S's numbers and the slack of B\* were chosen; not 6301 to 6324, on whose pictures the lumen cut and the width model of the large-vessel label were calibrated). The same 24 eyes for U, S and B\*: an eye is developed once and closed three times (the bounded stage's `grow.developed` and `grow.closed`).
- **Pictures**: 96 per set: four acquisitions per eye, three of eye 6522 and five of eye 6524 (round 2's rule, so that the last nine sorted names, which the harness takes for the threshold, are the last two eyes, whole); noise seed 10 x seed + acquisition, the same in the three roots; eyes with an even seed mirrored.
- **Shown before this text was fixed** (`build/log.md`; `work/identity_with_the_copied_sets.json`): two eyes of the copied sets (6301, 6302) grown again by the patched copy at its defaults and taken through this pipeline give the stored files of the copied sets byte for byte, pictures and every label (168 files), and the network's checksum of round 2's record. Whether the three sets of a test differ by the trees alone is section 2.8.

The twelve sets are fixed by their fingerprints (the harness's `simset.fingerprint`: the name and the bytes of every picture and of every label file a training reads); the plan block holds them in full, and a training refuses a set with another fingerprint.

| test | recipe | U | S | B\* |
|---|---|---|---|---|
| OCTA-500 3 mm | `g1lumen_units_inner` | `c2d8ab1401a3` | `498c1a1accd7` | `95dda29a143e` |
| Giarratano | `g1_units_svc` | `4ca322daba15` | `2a4a08cf06d0` | `1a6c7adb004f` |
| ROSE-1 superficial | `g1s_units_svc` | `81a8d120dd85` | `68db2f840839` | `02e674656945` |
| ROSE-1 deep | `g1_units_dvc` | `9c61d79359c3` | `8293e99a09b8` | `cb230f4c1615` |

What the labels hold (means over the 96 pictures of a set; `work/set_statistics.json`), known when this text was fixed:

| recipe | quantity | U | S | B\* | the copied set (eyes 6301 to 6324, trees of the engine) |
|---|---|---|---|---|---|
| `g1lumen_units_inner` | large: marked fraction | 0.0784 | 0.0737 | 0.0800 | 0.0818 |
| `g1lumen_units_inner` | large: skeleton, mm/mm2 | 3.12 | 2.75 | 3.14 | 3.22 |
| `g1lumen_units_inner` | large: stroke, px | 2.54 | 2.71 | 2.57 | 2.57 |
| `g1_units_svc` | all: marked fraction | 0.454 | 0.446 | 0.449 | 0.448 |
| `g1s_units_svc` | thick: marked fraction | 0.147 | 0.138 | 0.147 | 0.150 |
| `g1s_units_svc` | thin: lines, mm/mm2 | 9.09 | 8.57 | 8.85 | 8.75 |
| `g1s_units_svc` | thick or thin: marked fraction | 0.190 | 0.179 | 0.188 | 0.189 |
| `g1_units_dvc` | thin: lines, mm/mm2 | 1.24 | 1.23 | 1.26 | 1.31 |
| `g1_units_dvc` | thin grown by a pixel: marked fraction | 0.041 | 0.040 | 0.041 | 0.043 |

### 2.3 The trainings

The harness's own training of a simulated set, unchanged: what `experiments.simulated(folder, tag, test, "unet", seed, part="dev")` does, call for call: the small U-Net (118,305 parameters), 2000 steps of batch 4 with windows of 96 px (88 px for Giarratano), learning rate 0.002, the first 87 pictures of a set (eyes 6501 to 6522) for training and the last 9 (eyes 6523 and 6524) for the threshold, augmentation, loss, optimiser and schedule of protocol section 4, a fixed number of steps, the last weights, one thread. These are the harness's constants of the transfer rows (`experiments.STEPS_SIM`, `LR_SCRATCH`, `train.BATCH`, the window of each test); a run is refused if the plan block and the harness disagree on one of them. THREE training seeds per set: 0, 1 and 2. 4 tests x 3 kinds of trees x 3 seeds = 36 trainings. No real label is used in any training.

What differs from the harness's development mode is only what is KEPT: the record goes to `build/runs/` and the network to `build/weights/` (trained on simulated pictures only; never `eval/runs`, `eval/runs_dev` or `eval/weights`), and of the scores only those of the real validation part are kept (the harness's development mode scores the training and the validation part together).

### 2.4 Two readings of every network

- **Reading 1, the harness's**: the threshold of its grid (0.05 to 0.95 in steps of 0.05) with the best score on the 9 simulated validation pictures of the set, the one nearest 0.5 where several are within 0.002 of the best (`train.choose_threshold`).
- **Reading 2**: the threshold with the best score on the real TRAINING part of the test (Giarratano 1 to 21, ROSE-1 train_01 to train_25, OCTA-500 10301 to 10440), by the harness's own `choose_threshold` on the grid widened at both ends as the few-label test widened it (0.002, 0.005, 0.01, 0.02, 0.03, 0.04 and 0.96, 0.97, 0.98, 0.99, 0.995, 0.998; `fd_core.wider_grid`, called unchanged). A threshold moves rows without real labels by points, and a set whose labels hold another amount than the graders' is read at the wrong operating point by reading 1; reading 2 takes that away with one number from real training images.

No validation image has a say in either threshold. Both readings are of the same outputs of the same network. For reading 2 the network's outputs on the real training part are needed, so the harness's function is handed its development part; the scores of the training images at the harness's threshold are dropped before a record is written, and nothing but the choice of one threshold is made of that part.

### 2.5 Beside the harness's numbers

As in the few-label test (coordinator's note of 01:33 UTC, 4 December, there): a record says when a threshold is the lowest or the highest of its grid, and the tables mark it; and for every network the highest output on the scored pictures and the share of pixels that have it (`fd_core.output_check`, unchanged): a network is said to have a CEILING when more than 0.001 of the pixels of a picture have its highest output and that output is below 0.999999. A deep training can end in such a network. A ceiling is reported, not excused and not hidden; its score stands as measured.

### 2.6 The rows of the existing sets, for reference

The copied sets were trained by the grader stage's queue with the same harness (seeds 0 and 1; one training of `g1s_units_svc`). Their trees are the engine's too, on other eyes (6301 to 6324), so U should lie near them. Their saved networks (`eval/weights`) are read by this experiment's code on the same validation parts in the same two readings, with no training; a reading must give the record's own scores of the validation images again or nothing is written. Known when this text was fixed (from `eval/runs_dev`, reading 1):

| test | existing set | validation part, seed 0 / seed 1 | threshold | development part (training and validation part together) |
|---|---|---|---|---|
| OCTA-500 3 mm | `g1lumen_units_inner` | 0.8737 / 0.8764 | 0.5 / 0.5 | 0.8778 / 0.8789 |
| Giarratano | `g1_units_svc` | 0.8434 / 0.8419 | 0.2 / 0.15 | 0.8646 / 0.8638 |
| ROSE-1 superficial | `g1s_units_svc` | 0.6725 | 0.25 | 0.6919 |
| ROSE-1 deep | `g1_units_dvc` | 0.5817 / 0.6624 | 0.85 / 0.95 | 0.6686 / 0.7342 |

**Near**: U lies near the existing set when the mean of its three seeds is within two floors (section 4, rule 3) of the mean of the existing set's trainings, in reading 1. If it does not, I find out why before anything is read, and say what I found.

### 2.7 One more row that needs no training

Fixed now: the superficial picture of the first acquisition of each of the 24 eyes of each kind of trees (as it lies in the sets `g1_units_svc`; an even seed turned back), measured by `mh_pictures.measure_picture(picture, "angiovue_3mm")` of the macula harness (`octa/macula/harness`, unchanged): bright lines at or above 0.50 and 0.60 of the plateau across the circles of 1.2 mm and 0.8 mm about the fovea, spokes among all crossings of those circles, vessels that stand out on the 1.2 mm circle, the closed share at the cut that leaves 15 mm/mm2 of line (closed share at equal length), the rater's closed share, the share of the line in links at 14 mm/mm2, the length of line at 0.5 W. Beside them the harness's own real reference (ROSE-1, the 30 scans of the training folder; numbers only). Given as mean and SD between the 24 eyes and as the 24 differences eye by eye (mean, SD, in how many eyes lower and higher). No rule reads this row: it shows whether the sets differ in the picture at all. These are the sets' own pictures (form "all" of round 2's renderer), not the harness's instrument, and the count of bright lines hangs on an instrument number that is fitted in neither.

### 2.8 Do the three sets of a test differ by the trees alone?

By what goes IN, yes, and it is checked (`tt_check_sets.py same`, `work/same_but_for_trees.json`): the noise seed of every picture, the checksum of every file of the code, the rule files and the settings of the renderer are the same in the three roots; the bed generator makes every random generator from the seed of the eye, the renderer from the noise seed, and the label rules draw nothing. The pipeline is deterministic: three eyes of the U set are built a second time and compared byte for byte (`work/built_twice.json`).

By what comes OUT, not only where the trees changed, and this was found before this text was fixed (`work/far_compare_6501.json`): the bed generator of the copied sets is not local. In a 3 mm field 8 mm temporal of the fovea of eye 6501, where the drawn vessels of the three node tables are the same to a tenth of a nanometre with the same lumen and flow (they are nowhere the same to the last bit: the geometry moves every vessel a little when any vessel changes), the bed built on S's table has no piece within 1 um for 6 % of the pieces of the bed built on U's (B\*: 4 %), and of the pieces that are paired a sixth have another lumen by more than 1 % (B\*: an eighth). So a difference between two sets of a test is a difference of the engine variant THROUGH THIS PIPELINE: the trees, and everything the bed generator makes of them, also away from where they changed. It cannot be put on the vessels of middle width near the fovea alone. For the question of use that is the right comparison (it is what a change of the engine would do to the pictures); for the anatomy it is not a clean one.

## 3. The plan, its order and its cost

Order of the queue: first the 7 readings of the saved networks of the existing sets (no training); then seed 0 of every set (OCTA-500, Giarratano, ROSE-1 superficial, ROSE-1 deep; within a test U, S, B\*), then seed 1, then seed 2, so that a first table exists after twelve trainings. The tables are written again after the reference rows, after every seed and at the end.

Cost: a training of 2,000 steps took 176 to 212 s in the grader stage's queue and its scoring of the development part 1 to 16 s; with the second reading and the start of a process about 4.5 minutes each, 36 of them about 2.7 hours when no other training runs. That is under the five hours at which ROSE-1 deep was to be cut, so NOTHING IS CUT. ROSE-1 deep stands last within every seed: if the queue is stopped early, what is missing is what comes last in the order above. A pair with fewer than three seeds gets no reading, and nothing is run in another order to mend it.

One training at a time on the whole machine: the queue starts nothing while a queue of the few-label stage runs at all (not even in a gap between two of its jobs), and nothing while any other process has PyTorch loaded; one thread; nice 5; the queue's scheduling group at -5 as the queues before it set theirs. A job that has its record is not run again. When this text was fixed a second queue of the few-label stage was running (`octa/eval/few_rate`, 83 short trainings of about 50 s, started at 04:53): mine waits until it has ended, about an hour by its own log. With that wait the plan still ends well inside five hours, so the wait cuts nothing either.

## 4. How a result is read

Fixed here and computed by `code/tt_rule.py` (the rule) and `code/tt_tables.py` (the layout); the tables print the reading of every pair, nobody chooses it afterwards. A point is 0.01 of a score.

1. **The number is a per-seed difference.** For a test and a pair of kinds of trees (S minus U, B\* minus U): d = score of the changed trees' training of seed i minus score of U's training of seed i, for i = 0, 1, 2; m is the mean of the three d and s their standard deviation (n - 1). A seed fixes the first weights of a network and the order of its windows and augmentations, not its pictures, so the pairing by seed takes little of the scatter between trainings away; s is the yardstick for it. Means of single sets are in the tables for orientation.
2. **One reading of a pair** reads **better** (m above 0) or **worse** (m below 0) only if (i) the three d have one sign, (ii) |m| is above s, and (iii) |m| is not under the floor of rule 3. Otherwise it reads **nothing**.
3. **Floors.** 0.010 for Dice (OCTA-500, Giarratano, ROSE-1 superficial): what the protocol says two trainings of one simulated set and a change of the step count move a row by (section 11, point 7). For cl-F1 the protocol's floor is 0.030; for ROSE-1 deep I take the few-label test's larger floor, **0.066**, because the sets of this test are made by the recipe of the one start that needed it there: two trainings of `g1_units_dvc` lie 6.6 points apart on the development part before any label (0.669 and 0.734). On the validation part alone, which is what is scored here, the same two trainings lie 8.1 points apart (section 2.6), so this floor is not a generous one, and rule 8 says what a reading on that test is worth.
4. **Both readings.** A pair reads better or worse only if rule 2 gives that same word in reading 1 AND in reading 2 (section 2.4). Otherwise the pair reads **nothing**. A difference that lives in the choice of a threshold is read as nothing.
5. **End of a grid, ceiling.** Marked in the tables and named above them; a network that marks nothing on a validation picture is named in the same place. Nothing is excused by either.
6. **U beside the existing set** (section 2.6) is looked at before any pair is read.
7. **What the experiment decides, and what not.**
   - 'nothing' in all four tests (all eight pairs): the trees near the macula are not what limits transfer today. The engine stays as it is for the sake of pre-training, and the sunburst is written down as a known difference from real eyes. It does NOT mean that the sunburst is right: no network here is asked what a macula looks like.
   - 'better' for S or for B\* on a test: a reason to look further (more seeds, the few-label form, one confirmation on a test part), not a licence to change the engine: that needs the judgement at fundus scale again, and the costs of S that its check found stand whatever a score says.
   - 'worse': the changed trees cost transfer on that test; a reason not to take that stage for pre-training pictures.
   - No word is formed across tests. A row "the trees matter" does not exist.
8. **How often a pair passes by chance.** With three seeds and no true difference a pair passes (i) and (ii) in 21 of 100 cases (one sign alone: 25); S and B\* share U's trainings, so at least one of the two pairs of a test passes in 36 of 100, and at least one of the eight pairs of the four tests in about 83 of 100 (`tests_out/rule_chance.json`: independent normal trainings; the second reading, which is of the same networks, lowers these by an unknown amount). The floor is what stands against that: with a floor of 1 / 1.5 / 2 / 3 standard deviations between trainings of one set a pair passes by chance in 12.6 / 5.0 / 1.3 / 0.02 of 100. What is known of that standard deviation before any training of mine: two trainings of the existing sets lie 0.0026 (OCTA-500), 0.0015 (Giarratano) and 0.0807 (ROSE-1 deep) apart on the validation part; ROSE-1 superficial has one training. So on OCTA-500 and Giarratano the floor of 0.010 is several such standard deviations and a pair that passes is unlikely to be chance; on ROSE-1 deep the floor of 0.066 is about one, and about one pair in ten passes there with no difference at all: a reading on ROSE-1 deep by itself is weak evidence and is said to be. In the other direction: a true difference of 1 / 2 / 3 / 5 standard deviations between trainings is read by (i) and (ii) in 41 / 74 / 94 / 99.9 of 100 cases, so 'nothing' means 'not shown', and a difference under the floor is not looked for at all.
9. **Nothing is mended after the fact.** A training that fails is run again from its start and gives the same record (same set, same seed, one thread); three failures in a row end the queue. No training is repeated with another seed, no seed is added, no set is rebuilt, no threshold rule, floor or step count is changed once the first training has been made. A change is a new addendum with a new SHA-256, and its records are never pooled with these. The tables say how many versions of the code are among the records.
10. **No composite score.** A table per test; no number is formed across tests.

## 5. What this experiment cannot show

- **Before any real label only.** These are the rows "simulated set only" of the harness: a stand-in for pre-training. Whether the trees matter once k real labels are added (the few-label test) is not asked here; 'nothing' here does not answer it.
- **Small validation parts**: 10 eyes, 9 regions (of 4 scans), 5 images, 5 images. A score is a mean over that few pictures.
- **Three seeds.** They show a direction, not a size; rule 8 gives the chances.
- **One network, one schedule**: a small U-Net, 2,000 steps. Three times the steps moved a row of the protocol by about a point.
- **24 eyes, one bed generator, one renderer, one form, one device.** The capillary design is round 1's "units", the renderer its first version in the form "all"; both have since been replaced in the project's plans. A difference between trees could depend on either.
- **Not the trees alone** (section 2.8): the bed generator answers a change of the trees everywhere in the eye, so the sets differ by the engine variant through this pipeline, not by the vessels near the fovea alone.
- **The label rule of OCTA-500 was calibrated on trees of the engine as it is**: the lumen cut of 18.2 um and the width model were set on rendered pictures of eyes 6301 to 6324 (form "loss"). S and B\* are labelled by that same rule; whether a rule calibrated on their own pictures would cut elsewhere was not asked.
- **B\* is one stopping point** of a stage that does not come to rest.
- **The validation parts** of ROSE-1 and Giarratano are not clean for this project's pictures (section 2.1). The copied recipes were chosen from tables of the development parts, which contain the validation parts; that choice is the same for the three kinds of trees.
- **Not the test parts.** Whatever this shows would have to be confirmed once on the test parts, by the protocol as it stands.
- **The labels are their graders' policy**, and each test scores agreement with it, not vessels as such.
- **Every judgement of a picture in this experiment is an AI vision model's.**

## 6. What was known, and what was run, before this text was fixed

- Known: the rows of the existing sets (section 2.6); what the engine study, the bounded stage and their checks found about the trees (the counts on node tables and on pictures rendered by the macula harness's instrument: bright lines on the 1.2 mm circle 38.5 for U, 26.8 for S, 28.8 for B\* on four eyes by the builder, 32.3 to 28.5 for U to B\* on four fresh eyes by its check; real 20.0 +- 4.1); no training on a changed kind of trees existed.
- Run by this stage before the text was fixed (`build/log.md`): the pipeline and its identity with the copied sets (section 2.2); all 72 eye-and-root builds and the twelve sets; their label statistics (section 2.2); the grader stage's and the harness's checks of the sets; the checks of section 2.8 (seeds and code across roots, the field far from the fovea, three eyes built twice); sheets of eight eyes, looked at by me (an AI vision model): the three kinds of trees give visibly different pictures and large-vessel labels of the same eye, with the same capillary texture between the vessels; one picture of U measured by the macula harness's code for its seconds (eye 6501: the numbers were printed); the planted tests that need no training (rule, guards, queue: 53 checks); and ONE full training of an EXISTING set through this stage's runner (`tt_tests.py equiv`: `g1_units_svc`, seed 0, Giarratano), which must give the harness's own record of that set again: its numbers are that record's.
- Run after the text was fixed and before the queue: `tt_tests.py planted` (nine trainings of 300 steps in a root of its own on the U set of OCTA-500, a copy of it and a copy with labels shifted by 3 px; their scores are of networks after 300 steps and are no result), and the harness's own `evaluate_simulated.py --check-only` on the twelve sets.

## 7. The plan block

The queue (`code/tt_queue.py`), the function that runs a training (`code/tt_core.py`) and the table maker (`code/tt_tables.py`) take the jobs, their order and every number below from this block and from nowhere else. Start of the queue:

    cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/build
    setsid nohup /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python -I -B code/tt_queue.py >> logs/queue.out 2>&1 < /dev/null &

(`--dry-run` lists the jobs; a file `STOP` in the folder ends the queue after its running job, `PAUSE` holds it; started again it goes on from its records.)

<!-- PLAN-JSON-BEGIN -->
```json
{
 "tests": [
  "octa500_3m",
  "giarratano",
  "rose1_svc",
  "rose1_dvc"
 ],
 "roots": [
  "U",
  "S",
  "Bs"
 ],
 "set_of_test": {
  "octa500_3m": "g1lumen_units_inner",
  "giarratano": "g1_units_svc",
  "rose1_svc": "g1s_units_svc",
  "rose1_dvc": "g1_units_dvc"
 },
 "policy": {
  "octa500_3m": "large",
  "giarratano": "all",
  "rose1_svc": "thick_thin",
  "rose1_dvc": "thin"
 },
 "seeds": [
  0,
  1,
  2
 ],
 "net": "unet",
 "steps": 2000,
 "batch": 4,
 "lr": 0.002,
 "threads": 1,
 "window_px": {
  "octa500_3m": 96,
  "giarratano": 88,
  "rose1_svc": 96,
  "rose1_dvc": 96
 },
 "primary": {
  "octa500_3m": "dice",
  "giarratano": "dice",
  "rose1_svc": "dice",
  "rose1_dvc": "cl_f1"
 },
 "scored_ids": {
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
 "threshold_ids": {
  "octa500_3m": [
   "10301",
   "10302",
   "10303",
   "10304",
   "10305",
   "10306",
   "10307",
   "10308",
   "10309",
   "10310",
   "10311",
   "10312",
   "10313",
   "10314",
   "10315",
   "10316",
   "10317",
   "10318",
   "10319",
   "10320",
   "10321",
   "10322",
   "10323",
   "10324",
   "10325",
   "10326",
   "10327",
   "10328",
   "10329",
   "10330",
   "10331",
   "10332",
   "10333",
   "10334",
   "10335",
   "10336",
   "10337",
   "10338",
   "10339",
   "10340",
   "10341",
   "10342",
   "10343",
   "10344",
   "10345",
   "10346",
   "10347",
   "10348",
   "10349",
   "10350",
   "10351",
   "10352",
   "10353",
   "10354",
   "10355",
   "10356",
   "10357",
   "10358",
   "10359",
   "10360",
   "10361",
   "10362",
   "10363",
   "10364",
   "10365",
   "10366",
   "10367",
   "10368",
   "10369",
   "10370",
   "10371",
   "10372",
   "10373",
   "10374",
   "10375",
   "10376",
   "10377",
   "10378",
   "10379",
   "10380",
   "10381",
   "10382",
   "10383",
   "10384",
   "10385",
   "10386",
   "10387",
   "10388",
   "10389",
   "10390",
   "10391",
   "10392",
   "10393",
   "10394",
   "10395",
   "10396",
   "10397",
   "10398",
   "10399",
   "10400",
   "10401",
   "10402",
   "10403",
   "10404",
   "10405",
   "10406",
   "10407",
   "10408",
   "10409",
   "10410",
   "10411",
   "10412",
   "10413",
   "10414",
   "10415",
   "10416",
   "10417",
   "10418",
   "10419",
   "10420",
   "10421",
   "10422",
   "10423",
   "10424",
   "10425",
   "10426",
   "10427",
   "10428",
   "10429",
   "10430",
   "10431",
   "10432",
   "10433",
   "10434",
   "10435",
   "10436",
   "10437",
   "10438",
   "10439",
   "10440"
  ],
  "giarratano": [
   "1",
   "2",
   "3",
   "4",
   "5",
   "6",
   "7",
   "8",
   "9",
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
   "21"
  ],
  "rose1_svc": [
   "train_01",
   "train_02",
   "train_03",
   "train_04",
   "train_05",
   "train_06",
   "train_07",
   "train_08",
   "train_09",
   "train_10",
   "train_11",
   "train_12",
   "train_13",
   "train_14",
   "train_15",
   "train_16",
   "train_17",
   "train_18",
   "train_19",
   "train_20",
   "train_21",
   "train_22",
   "train_23",
   "train_24",
   "train_25"
  ],
  "rose1_dvc": [
   "train_01",
   "train_02",
   "train_03",
   "train_04",
   "train_05",
   "train_06",
   "train_07",
   "train_08",
   "train_09",
   "train_10",
   "train_11",
   "train_12",
   "train_13",
   "train_14",
   "train_15",
   "train_16",
   "train_17",
   "train_18",
   "train_19",
   "train_20",
   "train_21",
   "train_22",
   "train_23",
   "train_24",
   "train_25"
  ]
 },
 "extra_thresholds": [
  0.002,
  0.005,
  0.01,
  0.02,
  0.03,
  0.04,
  0.96,
  0.97,
  0.98,
  0.99,
  0.995,
  0.998
 ],
 "eyes": [
  6501,
  6502,
  6503,
  6504,
  6505,
  6506,
  6507,
  6508,
  6509,
  6510,
  6511,
  6512,
  6513,
  6514,
  6515,
  6516,
  6517,
  6518,
  6519,
  6520,
  6521,
  6522,
  6523,
  6524
 ],
 "pictures_per_set": 96,
 "fingerprints": {
  "U": {
   "g1lumen_units_inner": "c2d8ab1401a39b90cbe8a239f6cc761a",
   "g1_units_svc": "4ca322daba15996b307229ad9cb0f56e",
   "g1s_units_svc": "81a8d120dd85e1fd57447bbb51a1c0b2",
   "g1_units_dvc": "9c61d79359c33ad4ca469a98d577c2ae"
  },
  "S": {
   "g1lumen_units_inner": "498c1a1accd75470a1e43971e8093b28",
   "g1_units_svc": "2a4a08cf06d041891755cc1f42a6bba1",
   "g1s_units_svc": "68db2f8408396c794c770bd6434b4272",
   "g1_units_dvc": "8293e99a09b8424c74f3f317096f3cb7"
  },
  "Bs": {
   "g1lumen_units_inner": "95dda29a143efc78c2d4b32516be106f",
   "g1_units_svc": "1a6c7adb004fa2b5c84c5cbbd3dc61c6",
   "g1s_units_svc": "02e674656945a03d03793ff58e52298f",
   "g1_units_dvc": "cb230f4c161530a723d18008abfbc437"
  }
 },
 "variant_files_sha256": {
  "U": "91371c3ad59ff3dbea486d5ffe4f593a822c317d3db8bc24bb88197916a56867",
  "S": "53f94a9485b873b2c39efe853b2b6cf9164a0a931fbfb7363eb7f81d3a82c160",
  "Bs": "ea1d643e298c3b48fb70767f35323c24d529386aeeb7995410277760c5e97c71"
 },
 "renderer_sha256": "07332c435e196d844f56576be59e9b77aa7d3f240ebcdabe7640368cc72d0b51",
 "floors": {
  "octa500_3m": 0.01,
  "giarratano": 0.01,
  "rose1_svc": 0.01,
  "rose1_dvc": 0.066
 },
 "pairs": [
  [
   "S",
   "U"
  ],
  [
   "Bs",
   "U"
  ]
 ],
 "sets_dir": "sets",
 "keep_weights": true,
 "near_reference_floors": 2.0,
 "reference": {
  "octa500_3m": {
   "tag": "g1lumen_units_inner",
   "seeds": [
    0,
    1
   ],
   "validation_scores_reading_1": [
    0.873729,
    0.876362
   ],
   "thresholds": [
    0.5,
    0.5
   ],
   "development_part_scores": [
    0.877777,
    0.878944
   ]
  },
  "giarratano": {
   "tag": "g1_units_svc",
   "seeds": [
    0,
    1
   ],
   "validation_scores_reading_1": [
    0.843359,
    0.841885
   ],
   "thresholds": [
    0.2,
    0.15
   ],
   "development_part_scores": [
    0.864609,
    0.863751
   ]
  },
  "rose1_svc": {
   "tag": "g1s_units_svc",
   "seeds": [
    0
   ],
   "validation_scores_reading_1": [
    0.672512
   ],
   "thresholds": [
    0.25
   ],
   "development_part_scores": [
    0.691943
   ]
  },
  "rose1_dvc": {
   "tag": "g1_units_dvc",
   "seeds": [
    0,
    1
   ],
   "validation_scores_reading_1": [
    0.581731,
    0.662397
   ],
   "thresholds": [
    0.85,
    0.95
   ],
   "development_part_scores": [
    0.668585,
    0.734192
   ]
  }
 },
 "chance_of_a_pair_no_floor": 0.211
}
```
<!-- PLAN-JSON-END -->
