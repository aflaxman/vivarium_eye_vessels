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

| node table, 3 x 3 mm at the fovea (mean of the 24 eyes; SD between eyes) | U | S | B\* | S minus U, eye by eye | B\* minus U, eye by eye |
|---|---|---|---|---|---|
| drawn length in the field, mm/mm2 | 7.22 (0.53) | 6.44 (0.46) | 6.45 (0.41) | -0.77 (0.30); lower in 23 of 24 eyes | -0.77 (0.23); lower in 24 of 24 eyes |
| of it with a lumen of 9 um and more | 7.22 (0.53) | 6.44 (0.46) | 6.45 (0.41) | -0.77 (0.30); lower in 23 of 24 eyes | -0.77 (0.23); lower in 24 of 24 eyes |
| 15 um and more | 3.86 (0.43) | 3.24 (0.47) | 3.60 (0.37) | -0.61 (0.21); lower in 24 of 24 eyes | -0.25 (0.15); lower in 23 of 24 eyes |
| 18.2 um and more (the cut of the large-vessel label) | 2.87 (0.39) | 2.51 (0.37) | 2.86 (0.33) | -0.36 (0.18); lower in 24 of 24 eyes | -0.01 (0.11); lower in 10 of 24 eyes |
| 30 um and more | 0.66 (0.27) | 0.98 (0.25) | 0.77 (0.26) | +0.31 (0.11); lower in 0 of 24 eyes | +0.10 (0.05); lower in 0 of 24 eyes |
| widest lumen within 0.6 mm of the fovea, um | 26.8 (4.8) | 32.2 (7.7) | 27.7 (4.9) | +5.4 (5.4); lower in 4 of 24 eyes | +1.0 (1.4); lower in 5 of 24 eyes |
| rows of the node table of the whole eye | 60828 (491) | 60358 (481) | 60420 (477) | -470 (67); lower in 24 of 24 eyes | -408 (66); lower in 24 of 24 eyes |

### 2.3 The twelve sets

| set (tag) | trees | test | pictures | label | label fraction (mean over the 96 pictures) | passes the harness's checks |
|---|---|---|---|---|---|---|
| `tbt_U_g1lumen_units_inner` | U | OCTA-500 3 mm, large vessels | 96 | large: large vessels cut by lumen (18.2 um) from the truth | 0.0784 (SD between pictures 0.0163) | yes |
| `tbt_S_g1lumen_units_inner` | S | OCTA-500 3 mm, large vessels | 96 | large: large vessels cut by lumen (18.2 um) from the truth | 0.0737 (SD between pictures 0.0157) | yes |
| `tbt_Bs_g1lumen_units_inner` | B* | OCTA-500 3 mm, large vessels | 96 | large: large vessels cut by lumen (18.2 um) from the truth | 0.0800 (SD between pictures 0.0159) | yes |
| `tbt_U_g1_units_svc` | U | Giarratano, every visible vessel | 96 | all: grader model's fitted rule (grey of 64 or more) | 0.4543 (SD between pictures 0.0308) | yes |
| `tbt_S_g1_units_svc` | S | Giarratano, every visible vessel | 96 | all: grader model's fitted rule (grey of 64 or more) | 0.4462 (SD between pictures 0.0321) | yes |
| `tbt_Bs_g1_units_svc` | B* | Giarratano, every visible vessel | 96 | all: grader model's fitted rule (grey of 64 or more) | 0.4494 (SD between pictures 0.0302) | yes |
| `tbt_U_g1s_units_svc` | U | ROSE-1 superficial | 96 | thick and thin: grader model's stricter rule | 0.1897 (SD between pictures 0.0053) | yes |
| `tbt_S_g1s_units_svc` | S | ROSE-1 superficial | 96 | thick and thin: grader model's stricter rule | 0.1791 (SD between pictures 0.0057) | yes |
| `tbt_Bs_g1s_units_svc` | B* | ROSE-1 superficial | 96 | thick and thin: grader model's stricter rule | 0.1878 (SD between pictures 0.0053) | yes |
| `tbt_U_g1_units_dvc` | U | ROSE-1 deep | 96 | thin (deep): grader model's fitted rule; grown by a pixel for training | 0.0408 (SD between pictures 0.0052) | yes |
| `tbt_S_g1_units_dvc` | S | ROSE-1 deep | 96 | thin (deep): grader model's fitted rule; grown by a pixel for training | 0.0403 (SD between pictures 0.0058) | yes |
| `tbt_Bs_g1_units_dvc` | B* | ROSE-1 deep | 96 | thin (deep): grader model's fitted rule; grown by a pixel for training | 0.0412 (SD between pictures 0.0057) | yes |

"Passes the harness's checks": the harness's own functions in the order of its command without PyTorch (`code/tt_harness_check.py`, a copy of the grader stage's `harness_check.py` with four marked lines changed: where the octa folder is found, no `OCTA_EVAL_ROOT`, the key of a set includes its root, where the result is written) AND the harness's real command `evaluate_simulated.py --check-only` (`logs/harness_check_full.log`), both with no warning of slab, device or pixel size for the test the set is meant for. The grader stage's own `check_sets.main()`, unchanged, on the four sets of each root: 0 faults in 12 sets (every picture is its source file byte for byte; every label holds 0 and 255 and has its picture's size; every label fits its own picture better than the mirrored one in 96 of 96 pictures; no marked pixel of `all` and no marked line pixel off the truth).

What the labels hold, beside the copied sets:

| recipe | quantity (mean over the 96 pictures; SD between pictures) | U | S | B\* | the copied set (eyes 6301 to 6324) |
|---|---|---|---|---|---|
| `g1lumen_units_inner` | large: marked fraction | 0.0784 (0.0163) | 0.0737 (0.0157) | 0.0800 (0.0159) | 0.0818 (0.0111) |
| `g1lumen_units_inner` | large: skeleton, mm/mm2 | 3.12 (0.58) | 2.75 (0.51) | 3.14 (0.54) | 3.22 (0.40) |
| `g1lumen_units_inner` | large: stroke (area over skeleton), px | 2.54 (0.08) | 2.71 (0.10) | 2.57 (0.09) | 2.57 (0.07) |
| `g1_units_svc` | all: marked fraction | 0.454 (0.031) | 0.446 (0.032) | 0.449 (0.030) | 0.448 (0.017) |
| `g1_units_svc` | all: skeleton, mm/mm2 | 25.40 (1.27) | 25.18 (1.36) | 25.28 (1.29) | 24.87 (1.02) |
| `g1s_units_svc` | thick: marked fraction | 0.147 (0.006) | 0.138 (0.005) | 0.147 (0.006) | 0.150 (0.005) |
| `g1s_units_svc` | thin: lines, mm/mm2 | 9.09 (0.57) | 8.57 (0.68) | 8.85 (0.55) | 8.75 (0.48) |
| `g1s_units_svc` | thick or thin (what is trained): marked fraction | 0.190 (0.005) | 0.179 (0.006) | 0.188 (0.005) | 0.189 (0.005) |
| `g1_units_dvc` | thin: lines, mm/mm2 | 1.24 (0.17) | 1.23 (0.19) | 1.26 (0.19) | 1.31 (0.20) |
| `g1_units_dvc` | thin grown by a pixel (what is trained): marked fraction | 0.041 (0.005) | 0.040 (0.006) | 0.041 (0.006) | 0.043 (0.006) |
| `g1lumen_units_inner` | per eye: true length of vessel of 18.2 um and more in the label, mm/mm2 (SD between the 24 eyes) | 3.02 (0.60) | 2.64 (0.52) | 3.03 (0.57) | - |
| `g1lumen_units_inner` | per eye: mean stroke, px | 2.57 (0.09) | 2.76 (0.11) | 2.60 (0.09) | - |
| `g1lumen_units_inner` | per eye: capillary pieces of 18.2 um and more in the label | 0.3 (1.4) | 0.5 (1.7) | 0.2 (1.2) | - |

The sets are fixed by fingerprint (the harness's `simset.fingerprint`) in the plan block of the addendum; a training refuses a set with another fingerprint, and the planted test showed that it does.

### 2.4 Do the three sets of a test differ by the trees and by nothing else?

**By what goes in: yes** (`code/tt_check_sets.py same`, `work/same_but_for_trees.json`):

- holds: the noise seed of every picture is 10 x seed + acquisition in every root (96 pictures per root and slab)
- holds: the same samples, mirroring (even seeds), device and form in every root
- holds: the renderer's own record of every picture (device, form, seed, mode, plateau gain, white, floor, tails, removal, loss) is the same in every root (24 different settings of the first acquisition over all eyes and roots but for the seed)
- holds: one checksum of every file of the code in every record of every eye and root (renderer and round 2's code: 1 version; label code and rule files: 1; bed prototype: 1)
- holds: the bed prototype's files are those of the copied sets' record
- holds: the renderer is the file of the copied sets by checksum
- holds: one call of the bed generator in every root, every eye read from this experiment's cache (('assemble.make(SEED, (0.0, 0.0), 3.0, 0.6, prefix=...)', 0.6, 3.0, True))
- holds: one lumen rule and one set of grader parameters in every root
- holds: every eye of a root was closed under the parameters of that root's variant file
- holds: in every root an eye has the tissue sites, the steps of development and the caliber trait of the U eye (one development, three closings)
- holds: the pictures of S and of B* are other pictures than U's in every eye (S: large-vessel label Dice with U 0.448 (0.378 to 0.560); Bs: large-vessel label Dice with U 0.694 (0.580 to 0.790))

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

Written by `code/tt_tables.py` from the records in `runs/` on 2026-12-04 09:43:24 UTC. Addendum SHA-256 `8553805c0bfaf732efc46b0c9d70fe611b4aa35208bbe5167c84b187461880a3`. 36 of 36 trainings have a record; 7 reference readings; 1 version(s) of the code among the records.

U: the engine as it is. S: the studied closing stage. B\*: the bound with a slack of 0.3, stopped at 40 rounds (under the slack the eye depends on the round at which the stage is stopped). Every network was trained on simulated pictures only, with no real label. Scored: the real VALIDATION parts alone. Reading 1: the threshold as the harness chooses it (on the simulated validation pictures, grid 0.05 to 0.95). Reading 2: the threshold with the best score on the real TRAINING part, on the wider grid. A star marks a threshold at the end of its grid. No number is formed across tests. A judgement is made by the rule of the addendum and by nothing else.

### Summary

| test | score, floor | U | S | B\* | S minus U | B\* minus U | reads | existing set of the same recipe |
|---|---|---|---|---|---|---|---|---|
| OCTA-500 3 mm, large vessels | Dice, 0.01 | 0.8675 (0.8663 / 0.8664 / 0.8697); reading 2: 0.8701 (0.8712 / 0.8680 / 0.8713) | 0.8766 (0.8754 / 0.8775 / 0.8768); reading 2: 0.8762 (0.8750 / 0.8769 / 0.8768) | 0.8758 (0.8753 / 0.8769 / 0.8752); reading 2: 0.8765 (0.8764 / 0.8770 / 0.8760) | +0.0091 (sd 0.0020; +0.0091 / +0.0111 / +0.0071); reading 2: +0.0061 (sd 0.0026; +0.0038 / +0.0090 / +0.0055): **nothing** | +0.0083 (sd 0.0026; +0.0090 / +0.0104 / +0.0054); reading 2: +0.0063 (sd 0.0024; +0.0052 / +0.0091 / +0.0047): **nothing** | nothing | `g1lumen_units_inner`: 0.8737 / 0.8764; reading 2: 0.8737 / 0.8764 |
| Giarratano, every visible vessel | Dice, 0.01 | 0.8470 (0.8498 / 0.8474 / 0.8436); reading 2: 0.8536 (0.8537 / 0.8551 / 0.8520) | 0.8479 (0.8468 / 0.8484 / 0.8483); reading 2: 0.8487 (0.8493 / 0.8484 / 0.8483) | 0.8461 (0.8451 / 0.8473 / 0.8458); reading 2: 0.8494 (0.8487 / 0.8519 / 0.8475) | +0.0009 (sd 0.0039; -0.0030 / +0.0010 / +0.0047); reading 2: -0.0049 (sd 0.0016; -0.0044 / -0.0067 / -0.0037): **nothing** | -0.0009 (sd 0.0036; -0.0048 / -0.0001 / +0.0022); reading 2: -0.0042 (sd 0.0009; -0.0050 / -0.0032 / -0.0045): **nothing** | nothing | `g1_units_svc`: 0.8434 / 0.8419; reading 2: 0.8448 / 0.8457 |
| ROSE-1 superficial | Dice, 0.01 | 0.6642 (0.6663 / 0.6644 / 0.6620); reading 2: 0.6740 (0.6744 / 0.6735 / 0.6740) | 0.6677 (0.6674 / 0.6700 / 0.6658); reading 2: 0.6754 (0.6753 / 0.6767 / 0.6742) | 0.6659 (0.6657 / 0.6670 / 0.6649); reading 2: 0.6741 (0.6748 / 0.6749 / 0.6726) | +0.0035 (sd 0.0023; +0.0011 / +0.0056 / +0.0038); reading 2: +0.0015 (sd 0.0015; +0.0009 / +0.0032 / +0.0003): **nothing** | +0.0016 (sd 0.0019; -0.0006 / +0.0026 / +0.0029); reading 2: +0.0001 (sd 0.0014; +0.0004 / +0.0014 / -0.0014): **nothing** | nothing | `g1s_units_svc`: 0.6725; reading 2: 0.6743 |
| ROSE-1 deep | cl-F1 within 3 px, 0.066 | 0.5045 (0.3774 / 0.5663\* / 0.5698\*); reading 2: 0.5073 (0.3774 / 0.5628 / 0.5819) | 0.6008 (0.4762 / 0.6781\* / 0.6480\*); reading 2: 0.6052 (0.4762 / 0.6781 / 0.6612) | 0.5668 (0.3980 / 0.6482\* / 0.6541\*); reading 2: 0.5700 (0.3980 / 0.6533 / 0.6587) | +0.0963 (sd 0.0169; +0.0988 / +0.1118 / +0.0782); reading 2: +0.0978 (sd 0.0180; +0.0988 / +0.1153 / +0.0793): **better** | +0.0622 (sd 0.0361; +0.0206 / +0.0819 / +0.0843); reading 2: +0.0626 (sd 0.0371; +0.0206 / +0.0905 / +0.0768): **nothing** | S better | `g1_units_dvc`: 0.5817 / 0.6624\*; reading 2: 0.5817 / 0.6573 |

In a cell of a kind of trees: the mean of the training seeds (seed 0 / seed 1 / seed 2) in reading 1, then the same in reading 2. In a difference: the mean of the three per-seed differences (their standard deviation; the three), reading 1, then reading 2, then what the pair reads by the rule. In the last column: the trainings of the existing set that the grader stage's queue made (seeds 0 and 1 where there are two), scored on the same validation part.

EVERY number of Giarratano and of ROSE-1, in this table and in the tables below, is of a validation part that is NOT clean for this project's pictures (the renderer's numbers were fitted on all 30 scans of the ROSE-1 training folder; the stroke of an 'all' label on Giarratano's regions 1 to 30). These parts are clean for THIS comparison, because the three sets of a test share one renderer and one label rule. No number here is of a test part.

### OCTA-500 3 mm, large vessels (Dice, 10 validation eyes 10441 to 10450)

Set recipe: `g1lumen_units_inner`. Floor of the rule: 0.01. The validation eyes of OCTA-500 were not used to fit the renderer or a label rule of these sets.

#### Reading 1: threshold as the harness chooses it (simulated validation pictures)

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.0623) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1lumen_units_inner` | 0.8675 | 0.8663 | 0.8664 | 0.8697 | 0.0020 | 0.1 / 0.1 / 0.15 | 0.0661 / 0.0644 / 0.0643 |
| S | `tbt_S_g1lumen_units_inner` | 0.8766 | 0.8754 | 0.8775 | 0.8768 | 0.0011 | 0.35 / 0.35 / 0.35 | 0.0616 / 0.0613 / 0.0618 |
| B\* | `tbt_Bs_g1lumen_units_inner` | 0.8758 | 0.8753 | 0.8769 | 0.8752 | 0.0010 | 0.25 / 0.25 / 0.25 | 0.0635 / 0.0634 / 0.0641 |
| existing set (trees of the engine, eyes 6301 to 6324) | `g1lumen_units_inner` | 0.8750 | 0.8737 | 0.8764 | none | - | 0.5 / 0.5 | - |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| S minus U | +0.0091 | +0.0111 | +0.0071 | +0.0091 | 0.0020 | yes | yes | no | nothing |
| B\* minus U | +0.0090 | +0.0104 | +0.0054 | +0.0083 | 0.0026 | yes | yes | no | nothing |

#### Reading 2: threshold from the real training part, wider grid

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.0623) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1lumen_units_inner` | 0.8701 | 0.8712 | 0.8680 | 0.8713 | 0.0019 | 0.4 / 0.3 / 0.45 | 0.0594 / 0.0593 / 0.0587 |
| S | `tbt_S_g1lumen_units_inner` | 0.8762 | 0.8750 | 0.8769 | 0.8768 | 0.0011 | 0.5 / 0.45 / 0.5 | 0.0595 / 0.0599 / 0.0598 |
| B\* | `tbt_Bs_g1lumen_units_inner` | 0.8765 | 0.8764 | 0.8770 | 0.8760 | 0.0005 | 0.5 / 0.5 / 0.5 | 0.0597 / 0.0595 / 0.0601 |
| existing set (trees of the engine, eyes 6301 to 6324) | `g1lumen_units_inner` | 0.8750 | 0.8737 | 0.8764 | none | - | 0.5 / 0.5 | - |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| S minus U | +0.0038 | +0.0090 | +0.0055 | +0.0061 | 0.0026 | yes | yes | no | nothing |
| B\* minus U | +0.0052 | +0.0091 | +0.0047 | +0.0063 | 0.0024 | yes | yes | no | nothing |

By the rule (both readings, one direction): S minus U: **nothing**; B\* minus U: **nothing**.

Label fraction of the training pictures of the set (the target the network is trained on): U 0.0768, S 0.0727, B\* 0.0788.
Networks whose output has a ceiling on the validation pictures: none. Networks that mark nothing on a validation picture at the harness's threshold: none.
U beside the existing set: U minus the existing set -0.0076 in reading 1 and -0.0049 in reading 2; near means within 2 floors (0.02) in reading 1: **near**.

### Giarratano, every visible vessel (Dice, 9 validation regions 22 to 30)

Set recipe: `g1_units_svc`. Floor of the rule: 0.01. The validation part of Giarratano is NOT clean for this project's pictures (the stroke of an 'all' label was fitted on regions 1 to 30); it is clean for THIS comparison, because the three sets share one renderer and one label rule.

#### Reading 1: threshold as the harness chooses it (simulated validation pictures)

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.3713) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1_units_svc` | 0.8470 | 0.8498 | 0.8474 | 0.8436 | 0.0031 | 0.2 / 0.1 / 0.1 | 0.4389 / 0.4471 / 0.4531 |
| S | `tbt_S_g1_units_svc` | 0.8479 | 0.8468 | 0.8484 | 0.8483 | 0.0009 | 0.15 / 0.25 / 0.25 | 0.4317 / 0.4146 / 0.4227 |
| B\* | `tbt_Bs_g1_units_svc` | 0.8461 | 0.8451 | 0.8473 | 0.8458 | 0.0011 | 0.15 / 0.1 / 0.2 | 0.4414 / 0.4404 / 0.4307 |
| existing set (trees of the engine, eyes 6301 to 6324) | `g1_units_svc` | 0.8426 | 0.8434 | 0.8419 | none | - | 0.2 / 0.15 | - |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| S minus U | -0.0030 | +0.0010 | +0.0047 | +0.0009 | 0.0039 | no | no | no | nothing |
| B\* minus U | -0.0048 | -0.0001 | +0.0022 | -0.0009 | 0.0036 | no | no | no | nothing |

#### Reading 2: threshold from the real training part, wider grid

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.3713) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1_units_svc` | 0.8536 | 0.8537 | 0.8551 | 0.8520 | 0.0015 | 0.35 / 0.3 / 0.25 | 0.4187 / 0.4121 / 0.4214 |
| S | `tbt_S_g1_units_svc` | 0.8487 | 0.8493 | 0.8484 | 0.8483 | 0.0005 | 0.2 / 0.25 / 0.25 | 0.4223 / 0.4146 / 0.4227 |
| B\* | `tbt_Bs_g1_units_svc` | 0.8494 | 0.8487 | 0.8519 | 0.8475 | 0.0023 | 0.25 / 0.2 / 0.25 | 0.4246 / 0.4192 / 0.4226 |
| existing set (trees of the engine, eyes 6301 to 6324) | `g1_units_svc` | 0.8452 | 0.8448 | 0.8457 | none | - | 0.25 / 0.25 | - |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| S minus U | -0.0044 | -0.0067 | -0.0037 | -0.0049 | 0.0016 | yes | yes | no | nothing |
| B\* minus U | -0.0050 | -0.0032 | -0.0045 | -0.0042 | 0.0009 | yes | yes | no | nothing |

By the rule (both readings, one direction): S minus U: **nothing**; B\* minus U: **nothing**.

Label fraction of the training pictures of the set (the target the network is trained on): U 0.4522, S 0.4445, B\* 0.4476.
Networks whose output has a ceiling on the validation pictures: none. Networks that mark nothing on a validation picture at the harness's threshold: none.
U beside the existing set: U minus the existing set +0.0043 in reading 1 and +0.0084 in reading 2; near means within 2 floors (0.02) in reading 1: **near**.

### ROSE-1 superficial, thick vessels and thin lines (Dice, 5 validation images train_26 to train_30)

Set recipe: `g1s_units_svc`. Floor of the rule: 0.01. The validation part of ROSE-1 is NOT clean for this project's pictures (the renderer's numbers were fitted on all 30 scans of the training folder); it is clean for THIS comparison, because the three sets share one renderer and one label rule.

#### Reading 1: threshold as the harness chooses it (simulated validation pictures)

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.1899) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1s_units_svc` | 0.6642 | 0.6663 | 0.6644 | 0.6620 | 0.0022 | 0.5 / 0.5 / 0.5 | 0.1452 / 0.1427 / 0.1409 |
| S | `tbt_S_g1s_units_svc` | 0.6677 | 0.6674 | 0.6700 | 0.6658 | 0.0021 | 0.5 / 0.5 / 0.5 | 0.1462 / 0.1470 / 0.1450 |
| B\* | `tbt_Bs_g1s_units_svc` | 0.6659 | 0.6657 | 0.6670 | 0.6649 | 0.0010 | 0.5 / 0.5 / 0.5 | 0.1457 / 0.1452 / 0.1445 |
| existing set (trees of the engine, eyes 6301 to 6324) | `g1s_units_svc` | 0.6725 | 0.6725 | none | none | - | 0.25 | - |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| S minus U | +0.0011 | +0.0056 | +0.0038 | +0.0035 | 0.0023 | yes | yes | no | nothing |
| B\* minus U | -0.0006 | +0.0026 | +0.0029 | +0.0016 | 0.0019 | no | no | no | nothing |

#### Reading 2: threshold from the real training part, wider grid

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.1899) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1s_units_svc` | 0.6740 | 0.6744 | 0.6735 | 0.6740 | 0.0004 | 0.25 / 0.25 / 0.2 | 0.1709 / 0.1695 / 0.1752 |
| S | `tbt_S_g1s_units_svc` | 0.6754 | 0.6753 | 0.6767 | 0.6742 | 0.0013 | 0.25 / 0.3 / 0.25 | 0.1729 / 0.1673 / 0.1712 |
| B\* | `tbt_Bs_g1s_units_svc` | 0.6741 | 0.6748 | 0.6749 | 0.6726 | 0.0013 | 0.25 / 0.25 / 0.25 | 0.1720 / 0.1725 / 0.1698 |
| existing set (trees of the engine, eyes 6301 to 6324) | `g1s_units_svc` | 0.6743 | 0.6743 | none | none | - | 0.2 | - |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| S minus U | +0.0009 | +0.0032 | +0.0003 | +0.0015 | 0.0015 | yes | no | no | nothing |
| B\* minus U | +0.0004 | +0.0014 | -0.0014 | +0.0001 | 0.0014 | no | no | no | nothing |

By the rule (both readings, one direction): S minus U: **nothing**; B\* minus U: **nothing**.

Label fraction of the training pictures of the set (the target the network is trained on): U 0.1898, S 0.1789, B\* 0.1878.
Networks whose output has a ceiling on the validation pictures: none. Networks that mark nothing on a validation picture at the harness's threshold: none.
U beside the existing set: U minus the existing set -0.0083 in reading 1 and -0.0003 in reading 2; near means within 2 floors (0.02) in reading 1: **near**.

### ROSE-1 deep, centre lines about the zone (cl-F1 within 3 px, 5 validation images train_26 to train_30)

Set recipe: `g1_units_dvc`. Floor of the rule: 0.066. The validation part of ROSE-1 is NOT clean for this project's pictures (the renderer's numbers were fitted on all 30 scans of the training folder); it is clean for THIS comparison, because the three sets share one renderer and one label rule.

#### Reading 1: threshold as the harness chooses it (simulated validation pictures)

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.0305) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1_units_dvc` | 0.5045 | 0.3774 | 0.5663 | 0.5698 | 0.1101 | 0.75 / 0.95\* / 0.95\* | 0.0679 / 0.0258 / 0.0279 |
| S | `tbt_S_g1_units_dvc` | 0.6008 | 0.4762 | 0.6781 | 0.6480 | 0.1089 | 0.75 / 0.95\* / 0.95\* | 0.0588 / 0.0279 / 0.0324 |
| B\* | `tbt_Bs_g1_units_dvc` | 0.5668 | 0.3980 | 0.6482 | 0.6541 | 0.1462 | 0.75 / 0.95\* / 0.95\* | 0.0745 / 0.0306 / 0.0290 |
| existing set (trees of the engine, eyes 6301 to 6324) | `g1_units_dvc` | 0.6221 | 0.5817 | 0.6624 | none | - | 0.85 / 0.95\* | - |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| S minus U | +0.0988 | +0.1118 | +0.0782 | +0.0963 | 0.0169 | yes | yes | yes | better |
| B\* minus U | +0.0206 | +0.0819 | +0.0843 | +0.0622 | 0.0361 | yes | yes | no | nothing |

#### Reading 2: threshold from the real training part, wider grid

| trees | tag | mean | seed 0 | seed 1 | seed 2 | SD between seeds | thresholds | marked fraction (real label: 0.0305) |
|---|---|---|---|---|---|---|---|---|
| U | `tbt_U_g1_units_dvc` | 0.5073 | 0.3774 | 0.5628 | 0.5819 | 0.1129 | 0.75 / 0.98 / 0.98 | 0.0679 / 0.0173 / 0.0176 |
| S | `tbt_S_g1_units_dvc` | 0.6052 | 0.4762 | 0.6781 | 0.6612 | 0.1120 | 0.75 / 0.95 / 0.98 | 0.0588 / 0.0279 / 0.0227 |
| B\* | `tbt_Bs_g1_units_dvc` | 0.5700 | 0.3980 | 0.6533 | 0.6587 | 0.1490 | 0.75 / 0.98 / 0.98 | 0.0745 / 0.0215 / 0.0207 |
| existing set (trees of the engine, eyes 6301 to 6324) | `g1_units_dvc` | 0.6195 | 0.5817 | 0.6573 | none | - | 0.85 / 0.96 | - |

| pair | seed 0 | seed 1 | seed 2 | mean | SD (n - 1) | one sign | mean above SD | not under the floor | this reading alone |
|---|---|---|---|---|---|---|---|---|---|
| S minus U | +0.0988 | +0.1153 | +0.0793 | +0.0978 | 0.0180 | yes | yes | yes | better |
| B\* minus U | +0.0206 | +0.0905 | +0.0768 | +0.0626 | 0.0371 | yes | yes | no | nothing |

By the rule (both readings, one direction): S minus U: **better**; B\* minus U: **nothing**.

Label fraction of the training pictures of the set (the target the network is trained on): U 0.0410, S 0.0403, B\* 0.0413.
Networks whose output has a ceiling on the validation pictures: U seed 0, S seed 0, B\* seed 0. Networks that mark nothing on a validation picture at the harness's threshold: none.
U beside the existing set: U minus the existing set -0.1175 in reading 1 and -0.1121 in reading 2; near means within 2 floors (0.132) in reading 1: **near**.

### The pictures of the three sets beside real pictures (no training)

One superficial picture per eye and kind of trees (the first acquisition as it lies in the sets), 24 eyes, measured by `measure_picture` of the macula harness (`octa/macula/harness/mh_pictures.py`, unchanged). In a cell: mean +- SD between eyes. In a difference: mean +- SD of the 24 differences eye by eye. Real: the harness's own reference of ROSE-1 (the 30 scans of the training folder, which hold this project's training and validation parts and no test image; numbers only). These pictures are the sets' own (renderer of round 2, form 'all'), not the harness's instrument: the counts of bright lines hang on how bright a renderer shows a thin vessel, and neither renderer is fitted for that.

| quantity | real | U | S | B\* | S minus U, eye by eye | B\* minus U, eye by eye |
|---|---|---|---|---|---|---|
| bright lines at or above 0.50 of the plateau across the circle of 1.2 mm | 20.0 +- 4.1 (mean and SD of 30 scans) | 42.5 +- 5.5 (24 eyes) | 31.8 +- 5.8 (24 eyes) | 38.7 +- 5.6 (24 eyes) | -10.7 +- 5.2; lower in 22 of 24 eyes, higher in 1 | -3.8 +- 4.5; lower in 17 of 24 eyes, higher in 4 |
| the same across the circle of 0.8 mm | 15.2 +- 3.5 (mean and SD of 30 scans) | 23.1 +- 3.8 (24 eyes) | 18.1 +- 3.7 (24 eyes) | 21.6 +- 4.7 (24 eyes) | -5.0 +- 3.9; lower in 21 of 24 eyes, higher in 0 | -1.5 +- 4.6; lower in 17 of 24 eyes, higher in 7 |
| bright lines at or above 0.60 of the plateau across the circle of 1.2 mm | 14.9 +- 2.8 (mean and SD of 30 scans) | 30.2 +- 4.3 (24 eyes) | 21.0 +- 3.2 (24 eyes) | 27.1 +- 3.9 (24 eyes) | -9.2 +- 3.5; lower in 24 of 24 eyes, higher in 0 | -3.2 +- 2.8; lower in 21 of 24 eyes, higher in 2 |
| spokes among all crossings of the circle of 1.2 mm (the thin-twigs counter: straight over 200 um, within 20 degrees of the radius) | 4.0 +- 2.0 (mean and SD of 30 scans) | 12.4 +- 3.8 (24 eyes) | 7.6 +- 2.3 (24 eyes) | 11.1 +- 2.8 (24 eyes) | -4.8 +- 3.4; lower in 21 of 24 eyes, higher in 1 | -1.2 +- 3.2; lower in 14 of 24 eyes, higher in 6 |
| the same on the circle of 0.8 mm | 1.7 +- 1.3 (mean and SD of 30 scans) | 6.4 +- 2.6 (24 eyes) | 3.8 +- 2.1 (24 eyes) | 5.7 +- 2.8 (24 eyes) | -2.6 +- 2.6; lower in 19 of 24 eyes, higher in 4 | -0.8 +- 2.5; lower in 14 of 24 eyes, higher in 9 |
| straight radial lines among all crossings of the circle of 1.2 mm (the verification's counter: 3 um rms from a line over 150 um); a row the addendum does not name | 2.1 +- 1.6 (mean and SD of 30 scans) | 8.8 +- 2.8 (24 eyes) | 5.7 +- 2.0 (24 eyes) | 8.0 +- 2.9 (24 eyes) | -3.1 +- 2.8; lower in 19 of 24 eyes, higher in 2 | -0.8 +- 2.0; lower in 14 of 24 eyes, higher in 5 |
| vessels that stand out from the local bed on the circle of 1.2 mm (the thin-twigs counter) | 13.7 +- 2.9 (mean and SD of 30 scans) | 24.0 +- 5.5 (24 eyes) | 23.5 +- 4.5 (24 eyes) | 27.4 +- 3.9 (24 eyes) | -0.5 +- 7.5; lower in 10 of 24 eyes, higher in 13 | +3.4 +- 5.7; lower in 5 of 24 eyes, higher in 18 |
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (median; SD 0.035; 30 scans) | 0.414 +- 0.034 (24 eyes) | 0.415 +- 0.036 (24 eyes) | 0.411 +- 0.031 (24 eyes) | +0.001 +- 0.052; lower in 13 of 24 eyes, higher in 11 | -0.003 +- 0.029; lower in 14 of 24 eyes, higher in 10 |
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.008 (median; SD 0.006; 30 scans) | 0.348 +- 0.090 (24 eyes) | 0.279 +- 0.096 (24 eyes) | 0.318 +- 0.096 (24 eyes) | -0.070 +- 0.045; lower in 23 of 24 eyes, higher in 1 | -0.030 +- 0.037; lower in 20 of 24 eyes, higher in 4 |
| share of the line in links at 14 mm/mm2 | 0.312 (median; SD 0.026; 25 scans) | 0.492 +- 0.032 (24 eyes) | 0.453 +- 0.028 (24 eyes) | 0.478 +- 0.028 (24 eyes) | -0.040 +- 0.034; lower in 20 of 24 eyes, higher in 4 | -0.014 +- 0.024; lower in 17 of 24 eyes, higher in 7 |
| length of line at 0.5 W (mm/mm2) | 7.6 (median; SD 1.3; 30 scans) | 9.4 +- 1.0 (24 eyes) | 8.3 +- 1.0 (24 eyes) | 9.1 +- 0.9 (24 eyes) | -1.1 +- 0.5; lower in 24 of 24 eyes, higher in 0 | -0.4 +- 0.3; lower in 20 of 24 eyes, higher in 4 |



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

| test | floor | S minus U: reading 1; reading 2 | S reads | B\* minus U: reading 1; reading 2 | B\* reads | the test's word |
|---|---|---|---|---|---|---|
| OCTA-500 3 mm, large vessels (Dice) | 0.01 | +0.0091 (SD 0.0020): nothing (under the floor); reading 2: +0.0061 (SD 0.0026): nothing (under the floor) | **nothing** | +0.0083 (SD 0.0026): nothing (under the floor); reading 2: +0.0063 (SD 0.0024): nothing (under the floor) | **nothing** | nothing |
| Giarratano (Dice) | 0.01 | +0.0009 (SD 0.0039): nothing (two signs, mean not above the spread, under the floor); reading 2: -0.0049 (SD 0.0016): nothing (under the floor) | **nothing** | -0.0009 (SD 0.0036): nothing (two signs, mean not above the spread, under the floor); reading 2: -0.0042 (SD 0.0009): nothing (under the floor) | **nothing** | nothing |
| ROSE-1 superficial (Dice) | 0.01 | +0.0035 (SD 0.0023): nothing (under the floor); reading 2: +0.0015 (SD 0.0015): nothing (mean not above the spread, under the floor) | **nothing** | +0.0016 (SD 0.0019): nothing (two signs, mean not above the spread, under the floor); reading 2: +0.0001 (SD 0.0014): nothing (two signs, mean not above the spread, under the floor) | **nothing** | nothing |
| ROSE-1 deep (cl-F1 within 3 px) | 0.066 | +0.0963 (SD 0.0169): better; reading 2: +0.0978 (SD 0.0180): better | **better** | +0.0622 (SD 0.0361): nothing (under the floor); reading 2: +0.0626 (SD 0.0371): nothing (under the floor) | **nothing** | S better |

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

#### octa500_3m: the harness's other scores of the same networks, reading 1 (mean over the validation images; seed 0 / seed 1 / seed 2)

| trees | dice | pred_fraction |
|---|---|---|
| U | 0.8663 / 0.8664 / 0.8697 | 0.0661 / 0.0644 / 0.0643 |
| S | 0.8754 / 0.8775 / 0.8768 | 0.0616 / 0.0613 / 0.0618 |
| B\* | 0.8753 / 0.8769 / 0.8752 | 0.0635 / 0.0634 / 0.0641 |

Image by image and seed by seed, dice of the changed trees minus U: above zero in 29 of 30 (S, reading 1), 28 of 30 (S, reading 2), 29 of 30 (B\*, reading 1), 29 of 30 (B\*, reading 2).

#### giarratano: the harness's other scores of the same networks, reading 1 (mean over the validation images; seed 0 / seed 1 / seed 2)

| trees | dice | pred_fraction |
|---|---|---|
| U | 0.8498 / 0.8474 / 0.8436 | 0.4389 / 0.4471 / 0.4531 |
| S | 0.8468 / 0.8484 / 0.8483 | 0.4317 / 0.4146 / 0.4227 |
| B\* | 0.8451 / 0.8473 / 0.8458 | 0.4414 / 0.4404 / 0.4307 |

Image by image and seed by seed, dice of the changed trees minus U: above zero in 13 of 27 (S, reading 1), 10 of 27 (S, reading 2), 14 of 27 (B\*, reading 1), 8 of 27 (B\*, reading 2).

#### rose1_svc: the harness's other scores of the same networks, reading 1 (mean over the validation images; seed 0 / seed 1 / seed 2)

| trees | dice | pred_fraction |
|---|---|---|
| U | 0.6663 / 0.6644 / 0.6620 | 0.1452 / 0.1427 / 0.1409 |
| S | 0.6674 / 0.6700 / 0.6658 | 0.1462 / 0.1470 / 0.1450 |
| B\* | 0.6657 / 0.6670 / 0.6649 | 0.1457 / 0.1452 / 0.1445 |

Image by image and seed by seed, dice of the changed trees minus U: above zero in 13 of 15 (S, reading 1), 11 of 15 (S, reading 2), 11 of 15 (B\*, reading 1), 7 of 15 (B\*, reading 2).

#### rose1_dvc: the harness's other scores of the same networks, reading 1 (mean over the validation images; seed 0 / seed 1 / seed 2)

| trees | cl_f1 | cl_precision | cl_recall | zone_cl_f1 | zone_cl_precision | pred_fraction |
|---|---|---|---|---|---|---|
| U | 0.3774 / 0.5663 / 0.5698 | 0.2632 / 0.5461 / 0.5276 | 0.6819 / 0.6089 / 0.6403 | 0.7089 / 0.6749 / 0.6933 | 0.7600 / 0.7914 / 0.7748 | 0.0679 / 0.0258 / 0.0279 |
| S | 0.4762 / 0.6781 / 0.6480 | 0.3523 / 0.6627 / 0.6076 | 0.7506 / 0.7195 / 0.7176 | 0.7661 / 0.7536 / 0.7490 | 0.7886 / 0.7997 / 0.7913 | 0.0588 / 0.0279 / 0.0324 |
| B\* | 0.3980 / 0.6482 / 0.6541 | 0.2702 / 0.6121 / 0.6357 | 0.7628 / 0.7095 / 0.7036 | 0.7687 / 0.7392 / 0.7372 | 0.7810 / 0.7795 / 0.7864 | 0.0745 / 0.0306 / 0.0290 |

Image by image and seed by seed, cl_f1 of the changed trees minus U: above zero in 15 of 15 (S, reading 1), 14 of 15 (S, reading 2), 11 of 15 (B\*, reading 1), 11 of 15 (B\*, reading 2).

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

`octa/macula/transfer_by_trees/build/`: 311 MB (under the 600 MB that were allowed). Everything was written under `octa/macula/transfer_by_trees/`; no file of the harness, of another stage, of the engine copies, of the specifications or of the repository was edited. What had to differ from another stage's file was copied and the changed lines marked (`code/tt_harness_check.py`: four lines of the grader stage's `harness_check.py`).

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
