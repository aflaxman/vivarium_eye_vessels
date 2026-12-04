# Does the sunburst of the macula matter for pre-training? (E33)

Stage `octa/macula/transfer_by_trees`, 4 December 2026. The rules are `build/addendum.md`, fixed at 05:21 UTC before the first training of the experiment (SHA-256 `8553805c0bfaf732efc46b0c9d70fe611b4aa35208bbe5167c84b187461880a3`, written into every record). The tables are `build/tables.md`, made from the records by `code/tt_tables.py`; they are repeated in section 5. The log with its clock times is `build/log.md`. Every judgement of a picture below is that of an AI vision model. Nothing of this is published by me, and no number below is of a test part: the test parts were not opened.

**In short.** Twelve training sets were built (four tests, three kinds of trees, the same 24 eyes) and the harness's network was trained on each three times with no real label: 36 trainings, all with a record. By the rule fixed beforehand **seven of the eight pairs read nothing and one reads better**: S against U on ROSE-1 deep (+0.096 of cl-F1, three seeds of one sign, floor 0.066). B\* against U has the same sign there and stays just under the floor. On the three superficial tests no pair passes: on the large vessels of OCTA-500 both changed kinds lie 0.6 to 0.9 of a point above U in every seed, under the floor of one point and no more than another draw of 24 eyes of the unchanged engine gives; on Giarratano and ROSE-1 superficial the differences are a few tenths of a point. The addendum said before any training that a reading on ROSE-1 deep by itself is weak evidence. **My reading for the owner (section 9): the experiment gives no reason to change the engine near the macula for the sake of pre-training.** It leaves one thing that could be looked at further, the deep test, and it does not say that the sunburst is right. The numbers of ROSE-1 and of Giarratano are of validation parts that are not clean for this project's pictures (the renderer's numbers were fitted on all 30 scans of the ROSE-1 training folder, a stroke on Giarratano's regions 1 to 30); they are clean for this comparison, because the three sets of a test share one renderer and one label rule.

## 1. The question

Near the macula the trees of the growth engine are a sunburst: many straight vessels of middle width aimed at the fovea. A study of the engine built a closing stage that thins it (S); its check found what S costs (a wide vessel at the rim of the avascular zone in about a third of the eyes, photographed vessels that vanish, thin vessels turned round the fovea); a bounded form was built and checked twice (B\*: the bound with a slack of 0.3), and no look at any scale found a changed eye nearer a real macula than the unchanged one. The engine of the package is the one a blind panel judged at fundus scale, and a change of it needs that judgement again. The simulated pictures are meant to PRE-TRAIN networks, so the question of this experiment is one of use:

**Do networks that are trained on eyes with the three kinds of trees, with no real label, differ on real labels?**

- **U**: the engine as it is (`octa/macula/bounded/build/variants/U.json`).
- **S**: the studied closing stage (`variants/S.json`).
- **B\***: the bounded stage with a slack of 0.3 (`variants/Bs.json`), stopped at 40 rounds exactly as the file has it. Under the slack the eye depends on the round at which the stage is stopped (the second check of the bounded stage: it does not come to rest in 120 rounds), so B\* is this stopping point and no other.

Both checks of the bounded stage were in when the sets were built (coordinator's note of 03:55): the variants are what their files say; no fault of the rule or of the patch was found. So no number below carries a caveat of that kind; the one caveat on B\* is its stopping point.

## 2. What was built

### 2.1 The pipeline is the recipe of the four copied sets, shown byte for byte

For each of the four tests the set that the few-label test starts from was taken as the recipe (`octa/grader/sets/`): `g1lumen_units_inner` (OCTA-500 3 mm), `g1_units_svc` (Giarratano), `g1s_units_svc` (ROSE-1 superficial), `g1_units_dvc` (ROSE-1 deep). Nothing of a recipe was written a second time: the functions of the stages that made the copied sets are imported from where they lie, unchanged, and called in their order; my scripts set folders and loop over one eye (`code/tt_eyes.py`, `tt_network.py`, `tt_render.py`).

| step | whose code, unchanged | what it does here |
|---|---|---|
| eye | the bounded stage's `grow.developed` and `grow.closed` (the patched copy of the engine, `octa/macula/bounded/build/src`) | an eye is developed ONCE and closed three times, under `U.json`, `S.json`, `Bs.json` |
| capillary bed | round 2's `build_network.main()` with the design "units" of round 1 (`octa/design/units/proto`, `assemble.make(seed, (0, 0), 3.0, 0.6, prefix)`) | the 3 x 3 mm network at the fovea on the trees of each root |
| pictures | round 2's `render_sets.render_eye` with its renderer in the version of the copied sets (`octa/round3/render_v1/octa_render.py`), device `angiovue_3mm`, form "all" | superficial slab, deep slab, slab of both; four acquisitions per eye (three of eye 6522, five of eye 6524), noise seed 10 x seed + acquisition, even seeds mirrored |
| label, OCTA-500 | round 2's `large2_rule.label_of` with round 2's rule file | large vessels CUT BY LUMEN from the truth: arteries and veins of both slabs from 18.2 um, strokes by round 2's width model less 0.51 px; one label per eye |
| labels, the other three | the grader stage's `make_sets.label_one` with its `out/rules.json` | `all`, `thick`, `thin` from each picture by the fitted rule (`g1_units_svc`) and by the stricter variant `s` (`g1s_units_svc`); the deep `thin` by the fitted rule (`g1_units_dvc`); then the one use of the truth |

Three things had to be found out or decided, and each is a difference from what the task's text says:

1. **The bed generator of the copied sets is not the engine study's `bed_proto`** (the round 3 pattern) but the design "units" of round 1. So the sets are built with "units". It runs on changed trees because it reads growth state and node table of an eye from a cache folder (its `grow.py` is the same file as the study's) and takes its units from the terminals of that table; the cache holds the eye closed under the variant, and `tt_network.py` refuses to run without it (the prototype would otherwise grow the default eye itself and the root would silently be U).
2. **The renderer at the path the task names is not the file the copied sets were made with.** Every `meta.json` of round 2's sets names SHA-256 07332c43... (the file "as it stood at 12:09" on 3 December); `octa/round2/judging/render/octa_render.py` is now a second version (475243b0..., written 21:24 on 3 December). The first version is kept unchanged at `octa/round3/render_v1/`. The sets are rendered by the file of the copied sets BY CHECKSUM; `tt_render.py` refuses another file. Whether the second version would give the same pictures in the form "all" I did not try.
3. **The lumen label is given the weights of the form "loss"**, as the copied set's label was (a capillary of 18.2 um and more counts if that form shows it), although only the form "all" is rendered here: the scene carries both.

**Identity with the copied sets** (`work/identity_with_the_copied_sets.json`). Two eyes of the copied sets, 6301 (odd seed) and 6302 (even seed, stored mirrored), were grown again by the patched copy at its defaults and taken through this pipeline. The checksum of what the renderer reads of each network equals round 2's record, the seven files of the bed prototype have the recorded checksums, and every file is the stored file of the copied sets BYTE FOR BYTE: the pictures of the three slabs and round 2's own labels (72 files) and the four copied sets' pictures and labels (96 files). These two eyes are in no set.

### 2.2 The eyes

Seeds **6501 to 6524**: 24 eyes, the same for U, S and B\*, four pictures each (96 pictures per set, as the copied sets). No rule of a stage was shaped on them: I searched the scratchpad for every four-digit eye seed in logs, code and file names; 6001 to 6032, 6101 to 6104, 6201, 6202, 6301 to 6324, 6401 to 6424, 6701, 6702, 3001 to 3006 and 2001 to 2014 are in use, 65xx nowhere. Not 6001 to 6008 (S's numbers and the slack of B\* were chosen on them) and not 6301 to 6324 either (the lumen cut of 18.2 um and the width model of the large-vessel label were calibrated on the stored pictures of those eyes).

**The U eyes are the pinned engine's** (`work/digests/pin_against_U.json`): whole runs of the pinned engine (124 parameters) of eyes 6501, 6508, 6516 and 6524 in fresh processes: every leaf of the pinned growth state (530 to 540 arrays and numbers) and all 49 of the node table are equal in the U eye of this experiment; the three leaves that differ are lists of keys, which are longer in the patched copy.

**How long an eye takes**: 6.0 s of processor time for its development, 13.3 s with the three closings, their node tables and digests; then per root 2.6 to 3.9 s for the network and 40 to 65 s for the scene, twelve pictures and all labels (peak memory 0.67 GB). 145 to 213 s an eye for the three roots at a load of 3 to 5.6; the 72 eye-and-root builds took 67 minutes, one process at a time.

What the three kinds of trees are in these 24 eyes (the node tables, before any capillary):

{{TREES}}

### 2.3 The twelve sets

{{SETS}}

"Passes the harness's checks": the harness's own functions in the order of its command without PyTorch (`code/tt_harness_check.py`, a copy of the grader stage's `harness_check.py` with four marked lines changed: where the octa folder is found, no `OCTA_EVAL_ROOT`, the key of a set includes its root, where the result is written) AND the harness's real command `evaluate_simulated.py --check-only` (`logs/harness_check_full.log`), both with no warning of slab, device or pixel size for the test the set is meant for. The grader stage's own `check_sets.main()`, unchanged, on the four sets of each root: 0 faults in 12 sets (every picture is its source file byte for byte; every label holds 0 and 255 and has its picture's size; every label fits its own picture better than the mirrored one in 96 of 96 pictures; no marked pixel of `all` and no marked line pixel off the truth).

What the labels hold, beside the copied sets:

{{LABELS}}

The sets are fixed by fingerprint (the harness's `simset.fingerprint`) in the plan block of the addendum; a training refuses a set with another fingerprint, and the planted test showed that it does.

### 2.4 Do the three sets of a test differ by the trees and by nothing else?

**By what goes in: yes** (`code/tt_check_sets.py same`, `work/same_but_for_trees.json`):

{{SAME}}

The bed generator makes every random generator from the seed of the eye, the renderer from the noise seed, and the label rules draw nothing (read in their code).

**The pipeline is deterministic**: the WHOLE U set was built a second time (root `U2`, 05:19 to 05:42, after the addendum, which names three eyes) and compared with the first, file by file: for all 24 eyes the checksum of the network is the same and the 2,016 files (the pictures of the three slabs with round 2's labels, and the pictures and labels of the four sets) are the same files byte for byte; 192 comparisons, none differs (`work/built_twice.json`). So where two roots give different files, the cause is the variant and not the run. The second build was deleted after the comparison.

**By what comes out: not only where the trees changed**, and this is a finding of its own (`work/far_find_6501.json`, `work/far_compare_6501.json`). The task proposed to show that the capillary bed is the same where the trees are the same, in a field far from the fovea. It is not:

- The stages act within 2.4 mm of the fovea, but the node tables of S and of B\* are NOWHERE U's table to the last bit. At ten centres 7.5 to 8 mm from the fovea the three tables hold the same segments one for one, and most of them have moved in their last digits (the geometry draws every vessel with regard to others). Nearest to U is the field 8 mm temporal of the fovea: the largest move of a segment end is 0.11 nm under S and 0.002 nm under B\*, lumen and flow of every segment equal.
- In that field of eye 6501 the bed generator "units" builds 68,561 pieces on U's table, 68,603 on S's and 68,551 on B\*'s. Of U's pieces 93.8 % (S) and 95.6 % (B\*) have a piece of the other network within 1 um; 4,260 and 3,050 have none (44 and 31 of 702 mm of vessel), and of the paired pieces 10,546 and 8,246 differ in lumen by more than 1 %.
- So the bed generator of the copied sets is NOT LOCAL: a change of the trees near the fovea changes about a twentieth of the pieces and a sixth of the lumens of a field 8 mm away. Likely ways, read in its code and not traced: one flow factor per eye from the sum over all terminals, the kind of a pathway drawn by the row number of a terminal that has no tissue site, venules asked "in the order of the node table".

What this means for every number below: a difference between two sets of a test is a difference of **the engine variant through this pipeline**: the trees, and everything the bed generator makes of them, also away from where they changed. It cannot be put on the vessels of middle width near the fovea alone. For the question of use that is the right comparison (it is what a change of the engine would do to the training pictures); for the anatomy it is not a clean one.

## 3. The look before the trainings

Sheets: `sheets/<test>.png` (eight eyes, 6501 to 6508: the same eye under U, S and B\*, picture and label), and under `sheets/looking/` the same four eyes at a time and the middle 1.5 mm twice enlarged. Simulated pictures only. I looked at eight of the sixteen files of `sheets/looking/` (both halves of OCTA-500 and both of its middle views, the first half of ROSE-1 superficial, of ROSE-1 deep and of Giarratano, the middle of the second half of Giarratano; my log counts one more than it names, and I count the eight that are named). **I am an AI vision model; nobody else has looked.** What I saw, written down before any training:

1. The three kinds of trees give visibly different pictures and labels of the same eye. The capillary bed between the vessels has the same texture in all three, and the avascular zone the same place and about the same size.
2. **U**: the large-vessel label is the sunburst as described: in every one of the eight eyes a ring of short, nearly straight vessels aimed at the fovea that end short of the zone, with dashes and specks where a vessel's lumen crosses the cut of 18.2 um along its course.
3. **S**: fewer and longer large vessels that gather into trunks and curve; the macula looks emptier of large vessels; in several eyes (6502, 6506, 6507) a wide vessel runs along or at the rim of the avascular zone, which U does not have, and the label is wider-stroked there. This is the cost its check described.
4. **B\***: close to U in kind (the spokes are still there), with some vessels gathered or moved; I could not place it nearer to S or to U in every eye. In the middle 1.5 mm the large-vessel labels of U and of B\* are nearly the same strokes in five of the eight eyes (6501, 6504, 6505, 6506, 6508), while S differs from U in every one of the eight.
5. Superficial sets: thick and thin labels follow the pictures in all three roots; nothing looks misregistered, mirrored eyes included. The `all` label (grey of 64 or more) is dense everywhere and alike in kind in the three roots.
6. Deep sets: the picture is a capillary mesh; of the trees it shows only dark tracks where the renderer's removal of projections takes a wide superficial vessel out (clear under S: 6502, 6504). The label is a ring of lines about the zone in all three; under S the ring of 6502 has a gap where the wide vessel passes.

Expectation written into the log at 04:30, before any training: if a difference shows anywhere it should be on OCTA-500, where the label is cut from the trees; the deep test should show nothing but its own scatter.

The pictures measured (no training; the row that the addendum fixed in its section 2.7) are the last table of section 5.

## 4. The trainings

### 4.1 What a training is

The harness's own training of a simulated set, unchanged (`octa/eval/code`, imported from where it lies): the small U-Net (118,305 parameters), 2,000 steps of batch 4 with windows of 96 px (88 px for Giarratano), learning rate 0.002, the first 87 pictures of a set (eyes 6501 to 6522) for training and the last 9 (eyes 6523 and 6524) for the harness's threshold, the last weights, one thread, nice 5. Three training seeds per set (0, 1 and 2): 4 tests x 3 kinds of trees x 3 seeds = 36 trainings. No real label is used in any training.

Every network is read twice (addendum, section 2.4): at the harness's threshold (chosen on the nine simulated validation pictures of its set, grid 0.05 to 0.95) and at the threshold with the best score on the real TRAINING part of the test, on the grid that the few-label test widened at both ends. No validation image has a say in either threshold. Scored: the real validation parts, all of each and nothing else.

My runner (`code/tt_core.py`; one process per training, `code/tt_run_one.py`) calls the harness's `train.run_and_score` with the arguments of `experiments.simulated`, inside the guards of the few-label test (`octa/eval/few_dev/code/fd_guards.py`, imported unchanged): a white list of files that holds no file of a test part, a loader that refuses a test part, and a check that the scored images are exactly the validation part. A training refuses a set whose fingerprint is not the one in the plan block of the addendum. A record holds the scores of the validation images in both readings, the thresholds, whether a threshold is at the end of its grid, the check of the network's outputs for a ceiling, the SHA-256 of the addendum and the checksums of seventeen code files (five of mine, five of the few-label stage, seven of the harness).

### 4.2 The planted tests of my own code

`code/tt_tests.py`; results in `tests_out/results.json`. The queue starts only if all five sections hold on exactly the code that trains (by the checksums above).

| section | checks that hold | what was planted |
|---|---|---|
| the rule (`tt_rule.py`) | 14 of 14 | three differences of one sign above spread and floor read better, below zero worse; two up and one down, a mean under the spread, a mean under the floor, three zeros read nothing; two seeds give no reading; just above the floor passes and just under it does not; the floor of ROSE-1 deep stops a difference of five points; a pair that passes in one reading only reads nothing; the word of a test from its two pairs; the chance of a pair by simulation (0.211; either pair of a test 0.360; one of eight 0.832) |
| the guards | 26 of 26 | the harness's loader and `load_part` refuse the TEST part of each of the four tests; the white list refuses a ROSE-1 test image and test label, Giarratano regions 31 and 55, OCTA-500 eye 10451 (also under the name of the validation folder), ROSE-2 and the 6 mm set, and lets a validation image of each test and a simulated picture through; scored images that hold a test image, that are a part of the validation part, or that hold a training image are refused; PyTorch was not loaded by any of it |
| the queue and the tables | 13 of 13 | a root of 18 jobs with a stand-in for the training: seed 0 of every set first, within a seed test by test and U, S, B\*; a job that fails is logged and the queue goes on; started again it makes the missing record and nothing else; the tables give planted differences their words (better, nothing in one reading only, worse, nothing under the floor); records made under another addendum are refused by the queue and by the table maker |
| equivalence with the harness | 7 of 7 | ONE full training of an EXISTING set (`g1_units_svc`, seed 0, Giarratano) through my runner and my queue: the harness's own record of that set comes out again: the same threshold (0.2) and score on the simulated validation pictures (0.985247), every score of the nine validation images equal (largest difference 0), the same loss at the start and at the end; nothing was written into the harness's folders. Its numbers are that record's and no result of this experiment |
| planted trainings | 7 of 7 | after the addendum and before the queue: nine trainings of 300 steps through the real runner and queue, in a root of their own, on the U set of OCTA-500, on a copy of it under a second name and on a copy whose labels are shifted 3 px to the right. The copy gives U's record again, image by image, in both readings, for the three seeds, and the pair reads **nothing** (three differences of exactly 0). The shifted labels read **worse**: -0.330 (SD 0.025) in reading 1 and -0.260 (SD 0.048) in reading 2. Three trainings on a set that was changed by one pixel after its fingerprint was written down were REFUSED and have no record. The three seeds of one set end at three different losses. No network of a test was kept. These scores are of networks after 300 steps and are no result |

Sixty-seven checks in the five sections, all hold. The test parts were refused wherever something asked for them; nothing here opened one.

### 4.3 How the queue went

The queue started at 06:45:30, when the queue of the few-label stage that it waited for had ended (06:33), the planted trainings held (06:45) and the harness's own check had passed the twelve sets. It ended at 09:30:36: 43 jobs in 165 minutes. Seven readings of the saved networks of the existing sets (3 to 15 s each; each gave its record's scores again) and 36 trainings of 181 to 261 s of wall time (176 to 242 s of training itself; 666 MB at the most; one thread; nice 5). None failed, none was repeated, every job has its record; one version of the code and one addendum among the 43 records. The order was that of the addendum: the readings of the existing sets, then seed 0 of every set, then seed 1, then seed 2; nothing was cut.

Twenty-nine of the 165 minutes were waiting, one training at a time on the machine. Four times a short process of another stage with PyTorch started in the same seconds as a job of mine: the queue ended its own job in its first seconds, as its rule says, and began it again from its start when the machine was free. From 08:15 on the queue took turns, job by job, with the next experiment of the few-label stage (`octa/eval/few_equal`), as the coordinator had arranged (note of 08:14). Nine of the 29 minutes were a mistake of mine (section 8, point 7).

Kept: `runs/` (43 records), `weights/` (36 networks of 0.49 MB each, trained on simulated pictures only), `logs/` (the queue's log and a log per job).

## 5. The tables

Written by `code/tt_tables.py` from the records; nothing in them is typed. The same text is `build/tables.md`; the numbers are in `build/tables.json`.

{{TABLES}}

## 6. What the tables say, by the rule of the addendum

Every number of Giarratano and of ROSE-1 in this section, as in the tables, is of a validation part that is not clean for this project's pictures (the renderer's numbers were fitted on all 30 scans of the ROSE-1 training folder, the stroke of an `all` label on Giarratano's regions 1 to 30). These parts are clean for this comparison, because the three sets of a test share one renderer and one label rule. No number is of a test part.

### 6.1 First: U beside the existing sets

The existing sets of the four recipes have the trees of the engine as it is, on other eyes (6301 to 6324), so U should lie near them. Mean of U's three seeds minus the mean of the existing set's trainings, reading 1 (reading 2):

| test | U minus the existing set | near means within | |
|---|---|---|---|
| OCTA-500 3 mm | -0.0076 (-0.0049) | 0.020 | near |
| Giarratano | +0.0043 (+0.0084) | 0.020 | near |
| ROSE-1 superficial | -0.0083 (-0.0003) | 0.020 | near |
| ROSE-1 deep | -0.1175 (-0.1121) | 0.132 | near, only just |

On the deep test U is near by the letter of the rule and no more, so I looked for the reason before reading a pair, as the addendum asks:

- **Seed 0 ended in a network with a ceiling, for all three kinds of trees.** The highest output of the three deep networks of seed 0 is 0.777 (U), 0.785 (S) and 0.789 (B\*), and up to 5 to 7 % of the pixels of a validation picture have exactly that output. They end at a higher loss (0.66 to 0.68; seeds 1 and 2: 0.59 to 0.62), fit their own simulated validation pictures worse (cl-F1 0.65 to 0.71; seeds 1 and 2: 0.79 to 0.83) and score 0.38, 0.48 and 0.40 on the real validation part. Seeds 1 and 2 have no ceiling; U scores 0.566 and 0.570 there, beside the existing set's 0.582 and 0.662.
- **It is not my runner.** The existing deep set, seed 0, trained through my runner after the queue had ended, gives the harness's own record again to the last digit (0.5817 at threshold 0.85, losses 1.327307 and 0.620901, no ceiling; `tests_out/equiv_rose1_dvc.json`, 6 of 6 checks). The same code and the same first weights end without a ceiling on the pictures of eyes 6301 to 6322 and with one on the pictures of eyes 6501 to 6522, whichever kind of trees they carry.
- **The three kinds fall together** because a seed gives them the same first weights and the same windows of nearly the same deep pictures. The per-seed difference of the rule is made for that. The few-label stage's addendum says that two deep networks of the grader stage had such ceilings before (passed on; not checked by me). By rule 5 of the addendum a ceiling is reported and its score stands.

So U is where a set of the engine's own trees should be on the three superficial tests. On the deep test it is there in two seeds of three, and the third is a training that went wrong in the same way for all three kinds.

### 6.2 The eight pairs, by the rule

A pair reads better or worse only if its three per-seed differences have one sign, their mean is above their spread and not under the floor, in reading 1 AND in reading 2. From `tables.json`:

{{RECAP}}

- **Seven of the eight pairs read nothing.** On the three superficial tests no pair passes in either reading.
- **One pair reads better: S against U on ROSE-1 deep**, +0.096 of cl-F1 in reading 1 and +0.098 in reading 2 (the three differences +0.099, +0.112, +0.078). B\* against U has the same sign in all three seeds there (+0.021, +0.082, +0.084) and stays under the floor of 0.066 by 0.004.
- **OCTA-500**, where the label is cut from the trees and where I expected a difference if anywhere: both changed kinds lie above U in all three seeds and in both readings (twelve differences of twelve), by 0.8 to 0.9 of a point in reading 1 and 0.6 in reading 2. The floor of one point was fixed before any training, and by it this is nothing. Two things stand beside it. The existing set of the same recipe (the engine's own trees on other eyes) lies 0.5 to 0.8 of a point above U as well: another draw of 24 eyes moves this score as much as the kind of trees does. And S, which thins the sunburst most, and B\*, which keeps most of it, have the same edge.
- **Giarratano**: in reading 2 all six differences are below zero (means -0.5 and -0.4 of a point, under the floor), in reading 1 the signs are mixed: nothing.
- No word is formed across the tests.

### 6.3 What the one 'better' is worth

The addendum said it before any training (rule 8): on ROSE-1 deep the floor of 0.066 is about one standard deviation between two trainings of one set, a pair passes such a floor by chance in about one case of eight (12.6 of 100, by the addendum's model of independent trainings), and "a reading on ROSE-1 deep by itself is weak evidence and is said to be". What the records add, as description:

- The three differences of S lie close together (SD 0.017), much closer than the trainings of one set lie between seeds (U: 0.377, 0.566, 0.570). The trainings of one seed are NOT independent across the kinds of trees (the ceiling of seed 0 hit all three), so the model's one-in-eight is not the right chance for these paired differences; what the right one is cannot be had from three seeds. Without the pairing the ranges of the two sets overlap (U 0.38 to 0.57, S 0.48 to 0.68).
- Two trainings of the existing set lie 0.081 apart, and that set, with the engine's own trees, lies between U and S (0.582 and 0.662; U's seeds 1 and 2: 0.566 and 0.570; S's: 0.678 and 0.648).
- Five validation images; the harness's threshold is at the end of its grid for every network of seeds 1 and 2.
- One 'better' among eight pairs, on the test with the widest scatter, is what an experiment of this size gives fairly often with no true difference; three seeds of one sign with a small spread, and the same sign for B\*, are also what a true difference would give. Three seeds do not tell the two apart.
- My own expectation, written down before any training (section 3), was the other way round: a difference on OCTA-500 if anywhere, and nothing but scatter on the deep test. The one reading that passes is the one I did not expect and have no mechanism for.

By rule 7 of the addendum a 'better' is "a reason to look further (more seeds, the few-label form, one confirmation on a test part), not a licence to change the engine".

### 6.4 Ends of a grid and ceilings (rule 5)

- **Ceiling**: the three deep networks of seed 0 (section 6.1). No other network has one.
- **Threshold at the end of the harness's grid** (0.95): every deep network of seeds 1 and 2, and the existing deep set's seed 1. Reading 2, on the wider grid, puts them at 0.95 to 0.98 and gives the same reading of both pairs.
- **No network marks nothing** on a validation picture.
- **OCTA-500**: U's own simulated validation pictures put the harness's threshold at 0.1 to 0.15 (S: 0.35; B\*: 0.25; the existing set: 0.5); the real training part puts it at 0.3 to 0.45 (S: 0.45 to 0.5; B\*: 0.5). Reading 2 takes that difference of operating point out, and about 0.6 of the 0.8 to 0.9 points remain.

### 6.5 A description beside the rule

Written after the tables had been seen (`code/tt_describe.py`, from the same 36 records; numbers only). No reading is made of it and it changes none.

{{DESCRIBE}}

What I take from it, as description:

- On OCTA-500 the edge of both changed kinds is there in 28 or 29 of the 30 cells of image and seed: a steady difference of under a point, not scatter between images.
- On ROSE-1 deep S is above U in 15 of 15 cells in reading 1 (14 of 15 in reading 2), with more precision and more recall in every seed, also when precision is counted only inside the zone that the graders drew in (the harness's `zone_cl_f1`: 0.71, 0.67, 0.69 for U and 0.77, 0.75, 0.75 for S); B\* is above U in 11 of 15.
- What the two stages share in the node tables (section 2.2): less drawn vessel in the 3 mm field (7.22 mm/mm2 under U, 6.44 under S, 6.45 under B\*) and fewer vessels just under the lumen cut of the large-vessel label (lumen of 15 to 18.2 um: 0.99, 0.73 and 0.74 mm/mm2, by subtraction in that table). What they do not share is the thinning of the sunburst in the picture: bright lines across the 1.2 mm circle fall by 10.7 an eye under S and by 3.8 under B\* (last table of section 5). So the size of the edge on OCTA-500 does not follow how much of the sunburst a stage takes away; it could come from the vessels that a label rule cut at 18.2 um leaves just outside the label. That is a guess from two numbers and was not tested.
- The grey levels of the pictures do not differ between the three kinds of trees (deep pictures: mean grey 78.4, 78.3 and 78.6, the copied set 77.6; `work/picture_grey.json`). Whatever makes the deep sets differ is in the structure of the pictures; what it is I did not find out. The deep picture shows the trees only as dark tracks under wide vessels, of which S has more near the fovea (lumen of 30 um and more: 0.66 mm/mm2 under U, 0.98 under S, 0.77 under B\*), and the bed generator answers a change of the trees everywhere (section 2.4).

## 7. What the tables cannot say

- **Before any real label only.** These are the harness's rows "simulated set only", a stand-in for pre-training. Whether the trees matter once real labels are added (the few-label form) was not asked. 'nothing' here does not answer that.
- **Small validation parts**: 10 eyes, 9 regions (of 4 scans), 5 images, 5 images. A score is a mean over that few pictures.
- **Three training seeds.** They show a direction, not a size. With no true difference a pair passes the first two conditions of the rule in 21 of 100 cases, and at least one of the eight pairs in about 83 of 100; the floor is what stands against that. A true difference of 1 / 2 / 3 / 5 standard deviations between trainings is read in 41 / 74 / 94 / 99.9 of 100 cases: 'nothing' means 'not shown', and a difference under the floor was not looked for at all.
- **One network, one schedule**: a small U-Net, 2,000 steps.
- **24 eyes, one bed generator, one renderer, one form, one device.** The capillary design is round 1's "units", the renderer its first version in the form "all" (every capillary at full signal); both have since been replaced in the project's plans. A difference between trees, or the lack of one, could depend on either.
- **Not the trees alone** (section 2.4): the bed generator answers a change of the trees everywhere in the eye. The sets differ by the engine variant through this pipeline, not by the vessels of middle width near the fovea alone.
- **The label rule of OCTA-500 was calibrated on trees of the engine as it is** (the lumen cut of 18.2 um and the width model were set on rendered pictures of eyes 6301 to 6324). S and B\* are labelled by that same rule; a rule calibrated on their own pictures might cut elsewhere.
- **B\* is one stopping point** (40 rounds, as `Bs.json` has it) of a stage that does not come to rest.
- **The validation parts of ROSE-1 and of Giarratano are not clean for this project's pictures** (the renderer's numbers were fitted on all 30 scans of the ROSE-1 training folder; the stroke of an `all` label on Giarratano's regions 1 to 30; both passed on from the transfer stage's check, not checked by me). They are clean for THIS comparison, because the three sets share one renderer and one label rule. The copied recipes were chosen from tables of the development parts, which contain the validation parts; that choice is the same for the three kinds of trees.
- **Not the test parts.** Whatever these tables show would have to be confirmed once on the test parts, by the protocol as it stands. I did not open them.
- **The labels are their graders' policy.** Each test scores agreement with it, not vessels as such. No network here is asked what a macula looks like.
- **No composite.** Each test stands by itself; no word is formed across tests.
- **The picture row** is of the sets' own pictures, not of the macula harness's instrument; its counts of bright lines hang on how bright a renderer shows a thin vessel, and neither renderer is fitted for that. Its real values are of ROSE-1 (numbers only, from the harness's reference file).

## 8. Everything that was changed after a number was seen

No rule of the addendum, no floor, no threshold rule, no step count, no seed and no set was changed after the addendum was fixed, and nothing after the first training. The queue ran the plan as it was fixed: 36 trainings, none repeated with another seed, none added, one version of the code and one addendum among the records. The files whose checksums a record holds were not touched after their planted tests.

What was changed after a number of any kind had been seen, in the order of the clock (`log.md` has each with its time):

1. **The comparison of the far field** (`code/tt_far.py`; before the addendum). Its first form paired the segments of two node tables by their sorted order and reported a largest difference of "2.8 mm, 32 um": an artefact, because rows change places when a last digit differs. I replaced it by pairing every segment, and every piece of a bed, with the nearest of the other network, and took as the centre of the field the one of ten at which the node tables are nearest to each other (8 mm temporal of the fovea). The finding of section 2.4 (the bed generator is not local) is of the second form; the first form's numbers are in the log and nowhere else.
2. **Two files of mine that the gate of the queue does not compare by checksum** (`code/tt_queue.py`, `code/tt_tables.py`; 04:37, before the addendum, after the equivalence training had given the existing set's known score again): a failed reading of a saved network no longer counts towards the three failures in a row that end the queue; the pattern by which the queue knows a queue with priority; the reference value for "near" falls back on the values of the plan block when a reading is missing. The section of the planted tests that covers these two files was run again on them at 06:11, before the queue: 13 of 13 hold.
3. **The table of the picture row** (`code/tt_pictures.py table`; 05:26, after the addendum, before any training). The first table had the verification counter's "straight radial lines" (real 2.1 +- 1.6) under the name of the thin-twigs counter's "spokes among all crossings" (real 4.0 +- 2.0), which is the row the addendum names; I saw it because the real value did not fit. The table now takes the spokes from the counter that the macula harness takes them from, and gives the straight radial lines as a row of their own, marked as one the addendum does not name. The measured values of the 72 pictures were not touched.
4. **The second build of U** (after the addendum): the addendum names three eyes built twice; all 24 were built twice. More of the same check.
5. **A fact of the addendum that turned out otherwise, not a rule**: its section 3 says that the other queue of the few-label stage would end "about an hour" after 04:53. That queue held jobs of 190 s as well as of 50 s and ended at 06:33. My queue waited for it as the addendum says; the wait moved the start of the trainings and nothing else.
6. **A check of the runner on the deep test, added after the first table** (decided at 07:36, when seed 0 of every set had its record and U's deep training lay 0.24 under the existing set; run at 09:31 to 09:35, after the queue; `code/tt_equiv_more.py`). One training of the EXISTING set `g1_units_dvc`, seed 0, through my runner in a root of its own: it gives the harness's record again (section 6.1). It is a check of code on an existing set, no record of the experiment, and no rule hangs on it; but it is a training that the addendum does not list.
7. **MY QUEUE WAS HELD BY MY OWN WAITING COMMANDS** (found by the coordinator, note of 08:14). The queue takes for a queue with priority every process whose command line holds the name of the few-label stage's queue script, or that stage's folder together with the word "queue". A shell command of mine that sleeps and then looks at logs carries its whole text in its command line, and two kinds of them held those words. Cost: 4 minutes at 06:33 to 06:37 and 9 minutes at 08:05 to 08:15 in which the queue started nothing although the machine was free. No record is touched by it. `tt_queue.py` was not changed; from 08:16 on I watched through a script that names only files of this stage (`code/look.sh`).
8. **Viewers written while the queue ran**: `work/peek.py` (one line per record: scores, thresholds, ceiling) from 07:01 on. I saw every record as it came; nothing was decided from them but point 6.
9. **The description of section 6.5** (`code/tt_describe.py`: the harness's other scores of the same networks, the count of image-and-seed cells above zero; the grey levels of the simulated pictures) was written after the final tables had been seen. No reading is made of it.
10. **The recap table of section 6.2** is made by code from `tables.json` (`code/tt_build_answer.py`), written after the tables; it holds no number that the tables do not hold.
11. **One sentence added to the table maker after the tables were seen** (`code/tt_tables.py`, 09:42): under the summary table it now says that every number of Giarratano and of ROSE-1 is of a validation part that is not clean for this project's pictures and clean for this comparison (the per-test tables said so already, the summary did not). The planted section of the queue and the tables was run again on the changed file (13 of 13) and the tables were written again from the same 43 records: `tables.json` is the same as the queue wrote it but for the time of writing (`work/tables_as_the_queue_wrote_them.json`).

Not changed although a number invited it: the floor of 0.010 on OCTA-500, under which both changed kinds stay by 0.1 to 0.2 of a point in reading 1; the floor of 0.066 on ROSE-1 deep, under which B\* stays by 0.004; the seed whose three deep networks have a ceiling, which is in every mean and every difference as it was measured.

## 9. My reading for the owner

**Does the experiment give a reason to change the engine near the macula for the sake of pre-training? No.**

In plain words:

1. **On the three tests of the superficial vessels it makes no difference that a rule fixed beforehand can read.** Networks pre-trained on eyes with the sunburst, with the thinned sunburst (S) and with the bounded stage (B\*) score the same on real labels to within a point. Where there is an edge at all (the large vessels of OCTA-500: 0.6 to 0.9 of a point for both changed kinds, in every seed) it is under the floor, it is no larger than what another draw of 24 eyes of the unchanged engine gives, and it is as large for B\*, which keeps most of the sunburst, as for S. On Giarratano the changed kinds are, if anything, a few tenths lower.
2. **On the deep test S reads better by the rule** (9.6 points of cl-F1; all three seeds; B\* 6.2 points with the same sign, just under the floor). This is the one test of the four that I called weak before any training: five images, a score that moves 8 points between two trainings of one unchanged set, a training that ended in a damaged network for all three kinds in one seed of three. If it is real it is not small (8 to 11 points in each of the three seeds; S above U in 15 of the 15 cells of image and seed in reading 1 and in 14 in reading 2). I do not know what it is about S's deep pictures that would help: the deep picture hardly shows the trees. I would not act on it and I would not dismiss it.
3. **So the trees near the macula are not what limits transfer on these tests.** For the sake of pre-training the engine can stay as it is, and the sunburst can be written down as a known difference from real eyes. That is the outcome the addendum names for "nothing", and the one 'better' does not change it: by the addendum it is a reason to look further at that test, not a licence to change the engine.
4. **If they want the one positive reading followed up**, the cheap step is more seeds of the three deep sets that exist (a training takes about four minutes; the sets and the queue are in this folder), under a new addendum; then the few-label form; then one confirmation on the test part. One thing speaks for asking it elsewhere first: the deep pictures of these sets come from a bed generator and a renderer that the project is replacing, and whatever a change of the trees does to a deep picture goes through both. The same three kinds of trees on the pipeline that will be used would say more than more seeds on this one. If it held, it would be an argument about what S does to deep pictures, to be weighed against what S costs (its check found a wide vessel at the rim of the avascular zone in about a third of the eyes; I saw it in three of the eight eyes I looked at) and against the judgement at fundus scale that any change of the engine needs again.
5. **What the experiment does not say: that the sunburst is right.** The pictures of the three kinds differ to the eye (an AI vision model's) and by measure, and none is at the real value: bright lines across the 1.2 mm circle 20.0 in real scans, 42.5 under U, 38.7 under B\*, 31.8 under S. No network here was asked what a macula looks like, and a test that scored the macula itself was not among the four.

One thing found on the way that the owner may want to know apart from the question: the capillary design "units", with which the copied sets were made, is not local. A change of the trees near the fovea changes about a twentieth of the capillary pieces of a field 8 mm away (section 2.4). Sets that are meant to differ "only near the fovea" cannot be made with it.

## 10. Not done

- **Nothing of the plan was cut**: four tests, three kinds of trees, three seeds, both readings. ROSE-1 deep was not cut.
- **The few-label form** (the pre-trained networks continued with k real labels) on the three kinds of trees: not asked here, not run. The 36 networks are kept for it.
- **The test parts**: not opened, not read, not listed, not scored.
- **More than three seeds; another network; another schedule**: not run. The one 'better' was not followed up: that is a new addendum.
- **The mechanism of the deep difference**: not found. What the deep pictures of S have that those of U lack was not measured (the picture row of the addendum is of superficial pictures only), and no training was made that could separate the vessels near the fovea from what the bed generator changes elsewhere.
- **Why the bed generator "units" is not local**: three likely ways read in its code, none traced.
- **The round 3 bed pattern** (`bed_proto`) and **the renderer's second version or later forms**: not used; the sets are made as the copied sets were (design "units", renderer of round 2 in its first version, form "all"). Whether the second version of the renderer gives the same pictures in the form "all" I did not try.
- **A large-vessel label rule calibrated on S's or B\*'s own pictures**: not made; all three are labelled by the rule calibrated on the engine's trees.
- **B\* at another stopping point**: not built (the coordinator's note of 03:55: 40 rounds exactly as the file has it).
- **The picture row by the macula harness's own instrument** (its chain of the continuity experiment): not made; the sets' own pictures were measured by the harness's measures.
- **Eight of the sixteen looking sheets** were not looked at (the second halves of ROSE-1 superficial, ROSE-1 deep and Giarratano at full size, the four middle views of the two ROSE-1 sets and the middle view of the first half of Giarratano). Nobody but me, an AI vision model, has looked at any.
- **No real picture and no output of a network on a real picture was looked at.** The tables are numbers only; ROSE pictures and per-pixel arrays were read from the restricted folder by the harness's loader inside the trainings and nothing of them was written anywhere.
- **What colleagues found and I did not check** is passed on as such: that the validation parts of ROSE-1 and Giarratano are not clean for this project's pictures; that two deep networks of the grader stage had ceilings; what the engine study and the checks of the bounded stage found about S and B\*.

## 11. What the folder holds

`octa/macula/transfer_by_trees/build/`: {{FOLDER-MB}} MB (under the 600 MB that were allowed). Everything was written under `octa/macula/transfer_by_trees/`; no file of the harness, of another stage, of the engine copies, of the specifications or of the repository was edited. What had to differ from another stage's file was copied and the changed lines marked (`code/tt_harness_check.py`: four lines of the grader stage's `harness_check.py`).

| what | MB | |
|---|---|---|
| `addendum.md`, `answer.md` (from `answer_src.md`), `tables.md`, `tables.json`, `log.md` | under 1 | the rules, this answer, the tables, the log |
| `code/` | under 1 | `tt_*.py` and seven shell scripts; the files whose checksums are in every record are `tt_core.py`, `tt_plan.py`, `tt_paths.py`, `tt_run_one.py`, `tt_rule.py` |
| `sets/U`, `sets/S`, `sets/Bs` | 111 | the twelve sets (four recipes each; 96 pictures and their labels; `meta.json`) |
| `runs/` | under 1 | 36 records of trainings and 7 of readings of saved networks |
| `weights/` | 17 | the 36 networks, trained on simulated pictures only |
| `sheets/` | 18 | the four sheets of eight eyes, and under `looking/` sixteen files of four eyes or of the middle 1.5 mm (simulated pictures only) |
| `work/r2`, `work/kept` | 156 | what the sets were made from: the pictures of the three slabs with round 2's labels, and the arrays the label rules read, per root |
| `work/records`, `work/digests`, `work/pictures`, `work/*.json`, `work/logs` | 9 | the record of every eye and root (checksums of code and inputs), digests of the trees, the picture measures, the checks |
| `tests_out/` | under 1 | the planted tests: results, and the records and tables of their roots (their sets were deleted) |
| `logs/` | under 1 | the queue's log, a log per job, the harness's check of the sets |

Deleted when they had served: the grown eyes and capillary networks of every eye (they are made again by `code/tt_build_queue.sh`), the second build of U, the two check eyes of the copied sets, the far field, the sets of the planted root. No ROSE image and no per-pixel array of one is in this folder: the records hold scores per image, and the sheets hold simulated pictures only.
