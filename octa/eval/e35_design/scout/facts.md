# E35 (a larger network in the few-label test): the facts a design needs

Scout stage, 4 December 2026, 16:45 UTC onwards. Folder: `octa/eval/e35_design/scout`. This file designs nothing. A point is
0.01 of a score. Paths are under `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/`
unless they start with a slash.

**What was and was not opened.** No file of a test part was opened or listed, `eval/runs` and `eval/results*.{json,md}` were
not opened, `check_protocol.py` was not run. Every number of section 3 comes from the four experiments' own folders
(validation-part records, answers and check findings). One thing to know: `eval/protocol.md`, section 7, which the task names
as a source, states in its prose a few test-part scores of the harness's earliest pilot and baseline runs (six from-scratch
pilot runs on the OCTA-500 test eyes, the earlier simulator on Giarratano's test regions), and the first test's check quotes
the pilot numbers (`eval/few_dev/verify/few_verify.md`, 3.1 b). I read those lines; none of those numbers is used or passed on
here. Sections 8 to 11 of the protocol (which hold the baselines' test-part tables) were not read. The development records in
`eval/runs_dev` (scored on real training and validation parts, never on a test part) were read for their training-side fields
only (set folder, pictures, steps, seed, training time), to list the saved networks.

Scripts of this stage (all in the scout folder): `probe.py` (timing and probe; simulated pictures only, guard installed),
`drive.sh` (the order of the measurements), `spreads.py` (section 3 from the experiments' records; output `spreads.txt`,
`spreads.json`), `m_*.json` (one file of numbers per measurement), `driver.log`, `machine_before.txt`.

## 1. The harness

### 1.1 The network, and what makes it larger

`eval/code/models.py`. The network of every few-label experiment is `SmallUNet(channels=(16, 32, 64))`, name `"unet"`:
one grey channel in, one logit per pixel out; three levels with two 2 x 2 max-poolings; at each level two 3 x 3
convolutions without bias, each followed by group normalisation (4 groups) and ReLU; bilinear up-sampling, the encoder's
features joined on, a 1 x 1 convolution at the end; no dropout. Its stride is 4; `forward_padded` pads any picture to the
stride by reflection and cuts the result back (so 91 px regions and 304 px pictures go through the same code).
With widths (c, 2c, 4c) it has 459 c^2 + 50 c + 1 parameters: **118,305 at c = 16**.

- **Width** is the one thing the class takes as a number: `models.SmallUNet(channels=(c0, c1, c2))`. Every width must be a
  multiple of 4 (the 4 groups of the normalisation). c = 32: 471,617 parameters (3.99 times); c = 48: 1,059,937 (8.96);
  c = 52: 1,243,737 (10.51); c = 80: 2,941,601 (24.86). No width gives exactly ten times with whole groups: 50 is not a
  multiple of 4.
- **Depth** is not a number of the class: the two poolings are written out in `forward`. One more pooling is a new class
  of some fifteen lines with the same blocks (the scout's `probe.py` holds one, `DeeperUNet`, stride 8, used for a timing
  only). With widths (16, 32, 64, 128) it has 487,713 parameters (4.12 times), most of them at an eighth of the
  resolution. The windows (64, 96, 88 px) and the 304 px pictures are multiples of 8; Giarratano's 91 px regions would be
  padded to 96 instead of 92.
- `models.build(name)` takes no number (`NETWORKS[name]()`). A wider network therefore needs a name of its own in
  `models.NETWORKS`, which the experiment's own code can add in its process without touching the harness's file
  (`models.NETWORKS["unet_w32"] = lambda: models.SmallUNet((32, 64, 128))`); `train.run_and_score(name, info, net, ...)` then
  builds it by that name and writes `net` and `parameters` into the record.
- In the experiments' copy of the cell three places hold the small network: `fd_plan.NET = "unet"`, the check
  `net == plan["net"]` and, in the real folder, `net == fd_plan.NET` (`fd_core._check_numbers`), and the record names
  (`...__unet__k5__d0__...`).
- **Every saved network on the machine is the small one** (118,305 parameters). `load_state_dict` refuses another shape, so
  a larger network has no start: each (size, simulated set, test, seed) needs a pre-training of its own.
- The harness's other network, `frnet` (no down-sampling, six residual blocks of 32 channels, about 0.11 million parameters),
  is another architecture and costs about four times the U-Net per pixel (its own docstring; its two pre-trainings took
  521 s and 1,224 s where the U-Net took about 210 s).

### 1.2 One fine-tuning cell

`eval/draws/build/code/fd_core.py: few_labels_draws(variant, test, k, draw, init)` (the cell of E27d; line for line the cell
of E27c, which has it from the first test). It calls the harness's own `train.run_and_score` with the validation part where
the harness's `few_labels` passes the test part, and keeps the record in memory instead of letting the harness write it into
`eval/runs`.

| | |
|---|---|
| labelled images | k images of the real training part, `datasets.few_label_draw(test, k, draw)`: fixed by the name, k and the draw number (a CRC of the text `name|k=..|draw=..`), written out for draws 0 to 2 and k = 1, 2, 5, 10, 20 in `eval/splits.json`. The function gives a draw for any draw number; the cell's guard allows 0 to 2 only (`set(plan["draws"]) <= set(range(ex.DRAWS))`, `DRAWS = 3`). |
| windows | 64 px (`FEW_CROP`), drawn at random from the k images, batch 4; flips and quarter turns; gamma, blur, noise, gain and offset on the grey values. Standardised with the statistics of the whole image (OCTA-500, ROSE-1) or of the window itself (Giarratano). |
| steps | 500 / 600 / 1,000 for k = 1 / 5 / 20 (the harness also has 500 for k = 2 and 800 for k = 10); no early stopping. |
| rate | AdamW, weight decay 1e-4, warm-up over the first 5 % of the steps, then a cosine down to 1 % of the peak. Peak: variant `fast` 0.002 for every arm, variant `slow` 0.0003 for every arm (E27c, E27d). In the first test: from scratch 0.002, a saved network 0.0003. E27b also had four times the steps (`long`). |
| loss | cross-entropy plus soft Dice over the valid pixels. |
| seed | 100 + draw, one number for Python, NumPy and PyTorch. `run_and_score` sets it before the network is built and `fit` sets it again: within a draw every arm sees the same windows, and the from-scratch arm has ONE initialisation per draw, the same at every k and at both rates. The cell has no argument for another seed and the record name has no place for one. |
| threads | one (`OCTA_EVAL_THREADS=1`; the plan is checked against `torch.get_num_threads()`, and the real folder demands 1). `train.py` itself allows at most two and takes two when the variable is not set. |
| threshold rule | after the training, on the k trained images themselves: of the thresholds 0.05, 0.10, ..., 0.95 the one with the best mean primary score (Dice; centre-line F1 at 3 px for ROSE-1 deep); of those within 0.002 of the best the one nearest 0.5 (the higher on a tie). |
| grids | the harness's 19 thresholds, and as a second reading the same rule on a wider grid (12 more: 0.002 to 0.04 and 0.96 to 0.998), `wider_grid` in the record. |
| scored | the validation part, exactly and in its order, each whole picture as one window. |
| before any label | `zero_shot(test, init)`: the saved network at the threshold of its own pre-training record (chosen on the simulated threshold pictures of its set: the last tenth of the sorted file names), with the demand that it gives that record's validation scores again. |
| process | one process per cell (`fd_run_one.py`), started by a queue (`dr_queue.py`) at nice 5, one at a time, only while no other process on the machine has PyTorch loaded; at most 6 GB of address space and 600 s per job; a budget in minutes that cuts whole blocks. |

Time of a cell with the small network (E27d, `draws/build/answer.md`, section 3): 38 s (k = 1), 44 s (k = 5), 69 s (k = 20) per
job, medians; of that the training itself 22 to 35 s, 26 to 41 s and 43 to 75 s (`train_time_s` of the from-scratch records
of E27 to E27d: 0.043 to 0.075 s per step; the shortest in the night runs of E27 and E27b, the longest in E27d while two
queues took turns).

### 1.3 What a record holds

Every field of the harness's record (`name, test_set, table, net, parameters, n_train, n_select, n_test, steps, batch, crop, lr,
seed, threshold, select_score, primary, eval_time_s, load_average, threads, train_time_s, loss_first` (mean of the first 20
steps)`, loss_last` (mean of the last 50)`, curve, summary` (mean, SD and n over the scored images for every score)`,
per_image` (per validation image: Dice, marked share, labelled share, clDice and its two parts, centre-line precision,
recall and F1 at 3 px and at 1 px, and for labels with centre lines the ROSE score)) and, added by the cell: `stage, variant,
steps_factor, k, draw, init, train_ids, trained_on, scored_ids, addendum_sha256, init_weights` (file, SHA-256, seed of the
pre-training, which training, set, start)`, fine_tuned_weights_kept: false, code_sha256` (six files of the stage, six of the
harness)`, losses` (the loss of every step)`, loss_by_twentieth, threshold_at_end_of_grid, output_check` (highest output and,
per picture, the share of pixels at it: the test for a ceiling)`, wider_grid` (threshold, score on the trained images, summary
and per-image rows on the wider grid)`, started_utc, ended_utc, wall_s`.

**Not in a record:** the scores at every threshold (or the outputs), which items 13 and 16 of `FOR_THE_FINAL_COMPARISON.md`
ask for; a seed other than 100 + draw; the hash of the table maker. No network that saw a real label is written anywhere:
`run_and_score` is called without `save_weights`.

### 1.4 How a start is handed in

- The plan is one JSON block in the addendum (between `PLAN-JSON-BEGIN` and `PLAN-JSON-END`); the SHA-256 of the addendum is
  in every record. Under `starts[test][name]` it gives for each saved network: `set`, `seed`, `training` (1, 2 or 3), `file`
  (the state dict), `sha256`, `record` (the record of the pre-training), `record_kind` (`tree_builder`, `tree_check` or
  `harness_dev`), `zero_threshold`. A file whose SHA-256 is not the plan's is refused. (E27 to E27c gave a tag instead of
  a file: `eval/weights/<tag>__<test>__unet__s<seed>.pt`.)
- The file reaches the training as `run_and_score(..., init_weights=path)`:
  `model.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))` after `models.build(net)`.
- A pre-training is the harness's recipe: `STEPS_SIM = 2000` steps, peak rate 0.002, batch 4, windows of `info.crop`
  (96 px; 88 px for Giarratano), seed = the seed of the pre-training, the first 90 % of the set's pictures for training and
  the last 10 % for the threshold, `save_weights=path`. Three callers exist: `experiments.simulated(folder, tag, test, net,
  seed, part="dev")` (the harness's development mode; record in `eval/runs_dev`, network in `eval/weights`),
  the tree builder's `macula/transfer_by_trees/build/code/tt_core.py` (through `train.run_and_score`) and the tree check's
  `verify/code/v_train.py` (direct calls of `set_seed, build, make_items, fit`). E27d's check made one network again
  through another caller and got the saved file bit for bit.
- To know when writing a pre-training: `train.run_and_score` always scores a list of real images and ends by writing its
  record with `train.save_record`, which puts every name without the prefix `dev__` into `eval/runs` (the folder of the
  test-part records). The experiments' cells replace `train.save_record` for the time of the call; a pre-training of a
  design has to do the same or use the development mode.
- Also to know: `experiments.simulated` first looks at every record of its tag in `eval/runs` and `eval/runs_dev`
  (`check_tag` opens them to compare the set's fingerprint). For a tag that the harness's earlier runs used (`kreitner`,
  `nullcurves`, `kreitnerstroke` and others) those are records with test-part scores. A new tag has none there; the tree
  builder's and the tree check's routes do not look at all.
- A label policy belongs to a test (`large` for OCTA-500, `all` for Giarratano, `thick_thin` for ROSE-1 superficial, `thin`
  for ROSE-1 deep), so a start serves one test.
- A file of an UNTRAINED network can be handed in the same way (it has seen no picture). That is the only way the code as it
  stands gives the from-scratch arm another initialisation while the windows (seed 100 + draw) stay the same; a new seed of
  the cell would change the initialisation and the windows together. No experiment has done either.

### 1.5 What the guard refuses

`fd_guards.py` (the first test's file, byte for byte the same in all four experiments; it raises `GuardError`, nothing is
trained, scored or written):
1. `datasets.load` for anything but the four tests (`giarratano, octa500_3m, rose1_svc, rose1_dvc`) and the parts `train` and
   `val`; the loaders of ROSE-2 and of ROSE-O are replaced by a refusal.
2. `datasets._grey` (the one function of the harness that opens a file of a real set): inside the folders of the real sets
   only the files of the training and validation parts are on a white list (ROSE-1: train folder, 01 to 30, the picture
   folder and the three label folders of the superficial and of the deep complex; Giarratano: regions 1 to 30; OCTA-500 3 mm: 10301 to 10450 in their
   folders); everything else there is refused, links followed first: test folders and numbers, ROSE-2, ROSE-O, the 6 mm set.
3. A run whose trained images are not all of the training part, or hold a validation or test image; a run whose scored
   images are not exactly the validation part in its order; a scored image that shares a unit (scan, subject, eye) or is
   pixel for pixel a trained image.
4. A start-up with `OCTA_EVAL_ROOT` set, or with splits that differ between the guard's own table, `datasets.SPLITS` and
   `eval/splits.json`.

The cell adds (`fd_core`): a cell that the plan block does not list; a number of the plan that is not the harness's (window,
batch, rates, seed base 100, steps per k, one thread, the U-Net, draws 0 to 2); a record made under another addendum; a
record in the harness's own runs folders; a start whose file is not the plan's by SHA-256.

What it does not cover: the guard wraps the harness's two doors. Code that opens a picture by another route (the imaging
library directly) is not stopped by it; the readers of simulated sets (`simset._grey`) are outside it by design.
ROSE-1 superficial and deep stay inside the guard's white list, so a design that uses them keeps every array of them in
memory or under `restricted/`.

## 2. The simulated sets and the saved networks

All sets have the layout of `eval/code/simset.py` (`meta.json`, `images/`, `labels/<policy>/`). All saved networks are the
small U-Net, pre-trained 2,000 steps at 0.002 with windows of 96 px (88 px for Giarratano), one thread. `s0, s1, s2` are
the seeds of the pre-training. "Pictures" is training + threshold pictures.

### 2.1 Sets that the four experiments used

| name in the tables | kind | where | pictures | label rule (of the test it serves) | saved networks | a second draw? |
|---|---|---|---|---|---|---|
| **U** (`tbt_U_g1lumen_units_inner`) | this project: engine as it is, bed design `units`, renderer of round 2 (first version), eyes 6501 to 6524 | `macula/transfer_by_trees/build/sets/U/g1lumen_units_inner` | 96 of 24 eyes (87 + 9) | `large`: cut BY LUMEN from the truth (arteries and veins with a lumen of 18.2 um or more, drawn by a width formula); not a rule of the picture | OCTA-500: s0, s1, s2 in `macula/transfer_by_trees/build/weights/tbt__tbt_U_g1lumen_units_inner__octa500_3m__unet__s{0,1,2}.pt` | **yes: the null set** (next row) |
| **null** (`null2_U_g1lumen_units_inner`) | the same eyes and trees as U, the capillary bed and the noise drawn again (also the traits the bed generator adds to an eye, and the nine threshold pictures); large-vessel label agrees with U's by a Dice of 0.966 | `macula/transfer_by_trees/verify/work/null2/sets/U/g1lumen_units_inner` | 96 (eyes numbered 7501 to 7524) | as U | OCTA-500: s0, s1, s2 in `macula/transfer_by_trees/verify/work/trainings/null2_octa500_3m_s{0,1,2}.pt` | it IS the second draw of U. A third (`verify/code/v_null3.sh`, numbers 8501 to 8524) is written as a script; no folder of it exists |
| **earlier** (`g1lumen_units_inner`) | this project, the same recipe on other eyes (6301 to 6324), by the grader stage | `grader/sets/g1lumen_units_inner` | 96 of 24 eyes | as U (label fraction 0.0833 against 0.0768) | OCTA-500: s0, s1 in `eval/weights/g1lumen_units_inner__octa500_3m__unet__s{0,1}.pt` | no re-draw of these eyes. U and null are the same recipe on other eyes |
| `g1_units_inner` | this project, the same pictures as `r2_units_all_inner`, label made from the PICTURE by the grader model's rule | `grader/sets/g1_units_inner` | 96 | `large`: ridges of the picture 1.61 SD above its mean, drawn at their apparent width | OCTA-500: s0, s1 in `eval/weights/` | **none** |
| `g1_units_svc`, `g1_sprouts_svc` | this project, superficial slab, bed designs `units` and `sprouts`, grader labels | `grader/sets/<name>` | 96 each | `all`: grey 64 or more of 255, pruned where no true vessel is near; `thick`, `thin` by the grader model | Giarratano and ROSE-1 superficial: s0, s1 each | **none** of these eyes (for `g1_units_svc` see U and null in 2.2) |
| `g1s_units_svc` | the stricter label (grey 70 or more) on the same pictures | `grader/sets/g1s_units_svc` | 96 | as above, stricter | Giarratano s0; ROSE-1 superficial s0 (ONE training) | **none** of these eyes |
| `g1_units_dvc`, `g1old_units_dvc` (= `r2_units_all_dvc`) | this project, deep slab; grader rule and round 2 rule | `grader/sets/g1_units_dvc`, `round2/judging/sets/r2_units_all_dvc` | 96 each | `thin`: centre lines near the avascular zone | ROSE-1 deep: s0, s1 each | **none** of these eyes |
| `r2_units_all_svc` | this project, round 2, the renderer's own labels | `round2/judging/sets/r2_units_all_svc` | 96 | `all`, `thick`, `thin`, `large` by the renderer's and the pilot's rules | Giarratano, ROSE-1 superficial, OCTA-500: s0, s1 each | **none** |
| `kreitner` (`kreitner2024`) | the earlier simulator of another group (Kreitner et al. 2024), pictures as shipped (after the authors' GAN) | `eval/simsets/kreitner2024` | 500 (450 + 50): every shipped picture | `large`: vessels of radius above 9.9 um, own raster; `all`, `thick`, `thin` by radius cuts | OCTA-500 and Giarratano: s0, s1, s2; ROSE-1 superficial: s0, s1; ROSE-1 deep: s0 (all `eval/weights/kreitner__...`); also `frnet` s0 for two tests | **none, and none can be drawn**: see 2.3 |
| `kreitnerstroke` (`kreitner2024_strokes`) | the same 500 pictures, large vessels as strokes 2.3 px wide | `eval/simsets/kreitner2024_strokes` | 500 | `large` only | OCTA-500: s0 | as `kreitner` |
| `nullcurves` (`null_curves`) | random bright curves on noise, no anatomy; seed 20261203 | `eval/simsets/null_curves` | 300 (270 + 30) | all four policies from the curves' classes; `large`: centre lines of the class `large` 2.3 px wide | OCTA-500 and Giarratano: s0, s1, s2; ROSE-1 superficial: s0, s1; ROSE-1 deep: s0 | **none; one can be made in minutes**: see 2.3 |

### 2.2 Sets that lie ready and were in no few-label table

| what | where | pictures | saved networks | a second draw? |
|---|---|---|---|---|
| the other label kinds of U: `g1_units_svc` (Giarratano), `g1s_units_svc` (ROSE-1 superficial), `g1_units_dvc` (ROSE-1 deep) | `macula/transfer_by_trees/build/sets/U/<name>` | 96 each | s0, s1, s2 for each test, `macula/transfer_by_trees/build/weights/tbt__tbt_U_<name>__<test>__unet__s{0,1,2}.pt` | **yes**: the same three folders of the null set, `macula/transfer_by_trees/verify/work/null2/sets/U/<name>`. Networks on the null set exist for ROSE-1 deep only (`null2_rose1_dvc_s{0,1,2}.pt`); for Giarratano and ROSE-1 superficial the null pictures have no network |
| S and Bs: the same 24 eyes with two other closing stages of the trees (the tree experiment's kinds) | `macula/transfer_by_trees/build/sets/{S,Bs}/<four names>` | 96 each | s0, s1, s2 for each of the four tests | none |
| the other sets of the grader stage (`g1_sprouts_inner`, `g1lumen_sprouts_inner`, `g1_sprouts_dvc`, `g1l_*`, `g1w_units_svc`, `g1s_units_dvc`) | `grader/sets/` | 96 each | s0 and s1, or s0 alone | none |
| round 2 sets (`r2_{units,sprouts,lobules,fitted}_{all,loss}_{svc,inner,dvc}`, two `..._inner_large2`) | `round2/judging/sets/` | 96 each | s0, s1 (deep: s0) | none |
| pilot sets (`pilot_*`) | `pilot/sets/` | 128 each (116 + 12) | s0, some s1 | none |

No set of this project has a picture-label (`g1_units_inner`) form on the U eyes or on the null eyes: the tree experiment
built the lumen label for OCTA-500 only.

### 2.3 Where no second draw exists: can one be made, and at what cost

- **This project's sets on the U eyes (any of the four label kinds):** a further null draw is the tree check's script with
  another block of numbers (`macula/transfer_by_trees/verify/code/v_null2.sh`; `v_null3.sh` is that for 8501 to 8524). It
  grows each of the 24 eyes again, builds the bed under the new number, renders and labels, with copies of the builder's
  scripts (`verify/code/bnull2/`), the engine's patched copy (`macula/bounded/build/py.sh`) and `/opt/vev/bin/python`.
  Measured cost of the one that was made (`verify/work/null2.log`): 24 eyes in 30.5 minutes (10:12:00 to 10:42:32 UTC),
  56 to 112 s per eye, one process at nice 15 on a machine with a load of 3.5 to 6. It writes all four label kinds at once.
  It re-draws more than the capillaries (see the row of the null set). Not tried by me.
- **The earlier set and the other sets on eyes 6301 to 6324:** the same route on those eyes would need their grown eyes
  under the bed generator's cache with new numbers; nobody has done it for these eyes. U and its null set are the same
  recipe; whether a re-draw of the 6301 eyes is needed beside them is the design's question.
- **The picture-label set (`g1_units_inner`):** its label is a rule applied to a picture, so labels for the U and null
  pictures of the inner slab could be made from the pictures that exist, by the grader stage's rule code (`grader/`), without
  rendering. I did not look for the command or time it.
- **Random curves:** `eval/code/make_null_set.py`. Picture i depends on the seed and on i alone. The command line has
  `--out` and `--n` but no option for the seed; the function has (`make(out, n, seed)`), so a second draw is one call from a
  script of the design's own with another seed and another folder. Cost, timed here on four pictures made in memory with
  another seed and thrown away (`scout/curve_time.txt`; one process at nice 15 on a machine with a load of 3.4): 0.43 to
  0.61 s per picture, so about two and a half minutes for 300 pictures, plus the writing of the files. No set was written.
- **The earlier simulator:** the harness's set is all 500 shipped pictures with their graphs
  (`data/kreitner_synthetic/raw/OCTA-seg/datasets`: 500 images, 500 labels, 500 graphs). `prepare_kreitner.py` only brings
  the shipped labels to 304 px; it cannot draw a picture. New pictures would mean running the authors' own generator and
  GAN (their repository lies beside the data; the harness reads it as data and runs none of its code, and no stage has run
  it), so a second draw of this kind cannot be made with what the harness has. What can be made from the 500 without a new
  picture: two halves of 250 pictures that share no picture (each still more pictures than this project's 96). That is two
  samples of other eyes of one simulator, which is more than a re-draw of one set's noise, and each half is a smaller set
  than the one used so far.

## 3. The spreads measured so far

All on validation parts, the small network, one thread. Sources: E27 = `eval/few_dev` (results.md, verify/few_verify.md),
E27b = `eval/few_rate/build` (answer.md) and `eval/few_rate/verify/log.md` (closing entry), E27c = `eval/few_equal/build`
(answer.md, results.md) and `eval/few_equal/verify_result_from_journal.json`, E27d = `eval/draws/build` (answer.md, tables 1
to 5) and `eval/draws/verify_result_from_journal.json`. Where a number is not printed in those files in this form I computed
it from the experiments' records (`<experiment>/runs/*.json`) with `scout/spreads.py`; those are marked (records) and the
full lists are in `scout/spreads.txt`. `fast` = every arm at 0.002, `slow` = every arm at 0.0003.

### 3.0 Two things that hold for every number

- **(a) A training made again is the same training.** The checks trained 5 (E27b), 21 (E27c) and 39 (E27d) cells again and
  the first test's check four: each gave its record to the last digit, the loss of every step included. On this machine with
  one thread a cell has no scatter of its own. What a second SEED of the further training does, with the labelled images
  held, has not been measured by anyone: the seed is tied to the draw (100 + draw).
- **The from-scratch arm is three trainings**, one initialisation per draw of the labelled images, the same at k = 1, 5, 20
  and at both rates (`few_equal/verify_result_from_journal.json`, fault 1). Its spread over the draws mixes the images and
  the initialisation; its spread over initialisations alone is not measured.

### 3.1 OCTA-500 3 mm (Dice, 10 validation eyes): the only test with all four spreads

| | k = 1 | k = 5 | k = 20 | where |
|---|---|---|---|---|
| **from scratch at 0.002**, the three draws | 0.8787, 0.8606, 0.8627: mean 0.8673, SD 0.0099 | 0.8864, 0.8780, 0.8686: 0.8777, SD 0.0089 | 0.8982, 0.8927, 0.8949: 0.8953, SD 0.0028 | (records) of E27, E27c, E27d: the same runs in all three; means in `draws/build/answer.md` table 4 |
| **from scratch at 0.0003** | 0.8535, 0.8412, 0.8574: 0.8507, SD 0.0084 | 0.8637, 0.8699, 0.8660: 0.8665, SD 0.0032 | 0.8847, 0.8839, 0.8867: 0.8851, SD 0.0014 | (records) of E27c, E27d |
| from scratch: loss at the end, 0.002 / 0.0003 | 0.21 to 0.29 / 0.69 to 0.92 | 0.23 to 0.27 / 0.64 to 0.83 | 0.19 to 0.22 / 0.47 to 0.65 | (records); `FOR_THE_FINAL_COMPARISON.md` items 13, 16: at 0.0003 the arm is not trained out; draw 0 at 0.0003 has a ceiling in its output at every k |
| **(c) draws of the labelled images**, a pre-trained arm: SD of its score over the three draws (smallest to largest over the starts) | fast 0.0009 to 0.0064; slow 0.0006 to 0.0077 | fast 0.0010 to 0.0047; slow 0.0013 to 0.0058 | fast 0.0007 to 0.0036; slow 0.0004 to 0.0035 | (records) of E27c (9 starts) and E27d (8 starts) |
| (c) the same for 'start minus scratch of the same draw': SD over the three draws | fast 0.009 to 0.013; slow 0.001 to 0.010 | fast 0.005 to 0.009; slow 0.002 to 0.006 | fast 0.001 to 0.002; slow 0.001 to 0.003 | (records) of E27c, E27d |
| mean gain 'start minus scratch' for the project's lumen-label sets (U, null, earlier; all trainings) | fast +0.028 to +0.032; slow +0.042 to +0.047 | fast +0.020 to +0.023; slow +0.026 to +0.030 | fast +0.006 to +0.010; slow +0.012 to +0.016 | (records) of E27d; `draws/build/answer.md` table 4 |
| **(b) two seeds of one pre-training**, same labelled images: difference of the means over the draws, all pairs of U, null, earlier | fast 0.0004 to 0.0037; slow 0.0010 to 0.0051 | fast 0.0001 to 0.0032; slow 0.0007 to 0.0037 | fast 0.0003 to 0.0038; slow 0.0005 to 0.0035 | `draws/build/answer.md` table 3 (W is the largest) |
| (b) the largest single difference (one draw of the labelled images) | fast 0.0068; slow 0.0061 | fast 0.0053; slow 0.0086 | fast 0.0069; slow 0.0058 | (records) of E27d |
| (b) root mean square of the single differences within a draw of a set | fast 0.0022; slow 0.0029 | fast 0.0016; slow 0.0025 | fast 0.0021; slow 0.0026 | `draws/verify_result_from_journal.json`, fault 4 (means over the draws of the labelled images) |
| (b) for the other kinds of set (E27c, two trainings each): difference of the means | `kreitner` 0.0006, 0.0013; lumen label 0.0028, 0.0015; picture label 0.0017, 0.0016; **random curves 0.0058, 0.0040** | 0.0015, 0.0008; 0.0005, 0.0007; 0.0025, 0.0004; **0.0050, 0.0051** | 0.0000, 0.0011; 0.0012, 0.0028; 0.0027, 0.0001; **0.0024, 0.0050** | (records) of E27c (fast, slow); the check gives the range as '0.00 to 0.58 points' |
| **(d) two draws of one set**: null minus U, means of three trainings each | fast -0.0010; slow -0.0016 | fast +0.0005; slow -0.0004 | fast -0.0002; slow +0.0002 | `draws/build/answer.md` table 1 |
| (d) per draw of the labelled images | -0.0007, -0.0034, +0.0011; -0.0018, -0.0033, +0.0002 | +0.0008, +0.0002, +0.0005; +0.0002, -0.0001, -0.0013 | +0.0002, -0.0009, +0.0001; +0.0011, -0.0004, -0.0002 | the same table |
| (d) single training against single training of the other draw: root mean square | 0.0020; 0.0029 | 0.0014; 0.0021 | 0.0017; 0.0021 | `draws/verify_result_from_journal.json`, fault 4 |

- **Resolution of (d):** SD between trainings of one draw 0.0012 to 0.0021; standard error of the difference 0.0010 to
  0.0017; 95 % half width 0.0026 to 0.0047 (0.0036 to 0.0052 by Welch); 'about 0.4 of a point'. A difference of 0.010 is
  excluded, one of the size seen with no label is not (`draws/verify_result_from_journal.json`, fault 1). One pair of
  draws, of one kind of set.
- **With no label** (the saved networks as they are): null minus U +0.0041 at each network's own threshold, +0.0034 at a
  threshold from the 140 real training images; two seeds of one draw at most 0.0034 apart; the earlier set +0.0076 above U
  (`draws/build/answer.md` tables 1, 3, 5; the check, fault 3). Seeds before any label for the other kinds
  (`few_dev/verify/few_verify.md`, 3.1 a): random curves 0.604 / 0.587 / 0.608 (2.1 points apart), the earlier simulator
  0.787 / 0.790 / 0.791, lumen label 0.874 / 0.876, picture label 0.833 / 0.832.
- **The seed of the pre-training is not only scatter:** the training of seed 0 ended below that of seed 1 after labels in 18
  cases of 18 over U, null and earlier; before any label a new seed changes what a network marks more than a new draw does
  (agreement of the masks 0.954 to 0.957 between seeds of one draw, 0.966 between draws at one seed)
  (`draws/verify_result_from_journal.json`; `FOR_THE_FINAL_COMPARISON.md` item 16).
- **What each arm loses to the threshold rule** (only the checks kept scores at every threshold, for a few cells):
  pre-trained runs, k = 5 at 0.002: 0.0002 to 0.0073 each, mean 0.0032, the same for U's and the null set's 18 runs (the best
  thresholds on the validation images lie at 0.11 to 0.38, the rule takes 0.30 to 0.50); pre-trained runs, k = 1 at 0.0003:
  at most 0.0010 (`draws/verify_result_from_journal.json`, last fault). From scratch, k = 1: 0.0001 / 0.0021 / 0.0007 at 0.002
  and 0.0001 / 0.0172 / 0.0015 at 0.0003 for the three draws; with that the rate effect of scratch at k = 1 is +0.0166 at the
  chosen thresholds and +0.0114 at each run's best; lumen-label start minus scratch at k = 1, draw 1, both at 0.002: +0.0341
  at the chosen thresholds, +0.0331 at each arm's best; at k = 20 and 0.0003 over the three draws +0.0116 and +0.0148
  (`few_equal/verify_result_from_journal.json`, stands 10 and 11, fault 5). Not measured: k = 20 for the pre-trained arms,
  k = 5 from scratch, any other test but for one Giarratano draw (below). The thresholds the rule chose: from scratch 0.45 to
  0.60, almost always 0.50; pre-trained 0.15 to 0.60 (records). The wider grid changed no threshold on this test.
- **The rate by itself** (scratch at 0.002 minus scratch at 0.0003): +0.0166, +0.0112, +0.0102 for k = 1, 5, 20
  (`few_equal/build/answer_section0.md`).

### 3.2 Giarratano (Dice, 9 validation regions; the validation part is not clean for the project's pictures)

| | k = 1 | k = 5 | k = 20 | where |
|---|---|---|---|---|
| from scratch at 0.002, the three draws | 0.6934, 0.8209, 0.8063: mean 0.7736, **SD 0.0698** | 0.8124, 0.8721, 0.8221: 0.8356, SD 0.0320 | 0.8824, 0.8859, 0.8852: 0.8845, SD 0.0019 | (records) of E27, E27b, E27c |
| from scratch at 0.0003 | not run (cut by the budget of E27c) | 0.8022, 0.8649, 0.8127: 0.8266, SD 0.0336 | 0.8720, 0.8790, 0.8731: 0.8747, SD 0.0037 | (records) of E27c, E27b |
| (c) pre-trained arms: SD of the score over the draws | 0.024 to 0.060 (at 0.0003); 0.048 to 0.076 (at 0.002) | 0.010 to 0.027 (slow); 0.026 to 0.031 (fast) | 0.0003 to 0.0018 | (records) of E27, E27b, E27c |
| (c) 'start minus scratch': SD over the draws | 0.012 to 0.049 (unequal rates); 0.007 to 0.024 (both 0.002) | 0.003 to 0.007 (fast); 0.010 to 0.032 (slow) | 0.001 to 0.003 | (records) |
| (b) two seeds of a pre-training after labels | not measured (one training per set) | not measured | not measured | |
| (d) two draws of a set | not measured (the null pictures exist, 2.2) | | | |

- Before any label, seeds of one set: random curves 0.826 / 0.819 / 0.817, the earlier simulator 0.823 / 0.825 / 0.829,
  `g1_units_svc` 0.843 / 0.842, `g1_sprouts_svc` 0.842 / 0.832 (`few_dev/verify/few_verify.md`, 3.1 a).
- The draws differ in how much vessel their regions hold: labelled share 0.434 in the 21 training regions, 0.371 in the 9
  validation regions; the k = 5 draws hold 0.475, 0.407, 0.455; within a draw the Dice of the arms follows the share they
  mark (correlation -0.98, -0.79, -0.95). Threshold: in draw 2 at k = 5, `g1_sprouts_svc` minus scratch at 0.0003 is +0.0615
  at the chosen thresholds and +0.0500 at each arm's best (`few_equal/verify_result_from_journal.json`, fault 3). At k = 1 the
  threshold of draw 0 sits at the end of the grid (0.05) for scratch and for several starts (records).
- One labelled 'image' is one region of 91 px, a ninth of the area of a 304 px picture.

### 3.3 ROSE-1 superficial (Dice, 5 validation images; not clean for the project's pictures)

| | k = 1 | k = 5 | k = 20 | where |
|---|---|---|---|---|
| from scratch at 0.002 | 0.7464, 0.7407, 0.7443: mean 0.7438, SD 0.0028 | 0.7517, 0.7544, 0.7544: 0.7535, SD 0.0015 | 0.7614, 0.7621, 0.7610: 0.7615, SD 0.0006 | (records) of E27, E27b, E27c |
| from scratch at 0.0003 | 0.7333, 0.7325, 0.7370: 0.7343, SD 0.0024 | 0.7388, 0.7411, 0.7439: 0.7413, SD 0.0026 | 0.7500, 0.7519, 0.7531: 0.7517, SD 0.0016 | (records) of E27c, E27b |
| from scratch at 0.002, four times the steps | | | 0.7748, 0.7768, 0.7759: 0.7758 (+0.0143 over 1,000 steps) | (records) of E27b |
| (c) pre-trained arms: SD of the score over the draws | 0.002 to 0.004 | 0.0002 to 0.0010 | 0.0002 to 0.0015 | (records) |
| (c) 'start minus scratch': SD over the draws | 0.002 to 0.004 | 0.001 to 0.004 | 0.0002 to 0.0011 | (records) |
| (b), (d) after labels | not measured: one training per set, one draw per set | | | |

- Before any label, seeds of one set: random curves 0.499 / 0.517 (1.7 points), the earlier simulator 0.668 / 0.669,
  `r2_units_all_svc` 0.652 / 0.650; `g1s_units_svc` has one training (`few_dev/verify/few_verify.md`, 3.1 a).
- The draws scatter least here, and the differences that were read are all near the floor of 0.010 (rate by itself +0.0123
  at k = 5; `g1s_units_svc` -0.0076 against scratch at 0.0003): 'with five images a floor of 0.010 cannot tell 0.0098 from
  0.0103' (`FOR_THE_FINAL_COMPARISON.md`, item 7). Nearly every threshold the rule chose was 0.50 (a few 0.45 or 0.55;
  records).

### 3.4 ROSE-1 deep (centre-line F1 at 3 px, 5 validation images; first test only)

- From scratch at 0.002 does not train: 0.5772, 0.3237, 0.6341 (k = 1; SD 0.165), 0.6389, 0.4859, 0.2050 (k = 5; SD 0.220),
  0.3451, 0.5936, 0.3442 (k = 20; SD 0.144); loss at the end 0.70 to 0.91; the records' own test marks a ceiling of the
  output in six of the nine runs, and the first test's check finds that eight of the nine 'top out at an output of 0.48 to
  0.59' (`few_dev/verify/few_verify.md`, 3.2, row 11). 'Start minus scratch' has an SD over the draws of 0.13 to 0.23 for
  every start, random curves too (records).
- Pre-trained arms (at 0.0003): SD over the draws 0.025 to 0.052 (k = 1), 0.020 to 0.033 (k = 5), 0.003 to 0.008 (k = 20)
  (records).
- Before any label the two trainings of `g1_units_dvc` lie 8.1 points apart (0.582 / 0.662), those of `g1old_units_dvc` 0.7
  (`few_dev/verify/few_verify.md`, 3.1 a); the re-draw (null against U) moved the score with no label by 0.076 to 0.082
  where trainings of one set scatter by 0.024 (`FOR_THE_FINAL_COMPARISON.md`, item 9). The floor of the first test was 0.030
  here. Nothing after labels is measured for (b) or (d).

## 4. What a larger network costs here

### 4.1 How each network was made

All with the harness's own class and nothing else changed (same blocks, same normalisation in 4 groups, PyTorch's own
initialisation under the seed); `scout/probe.py`.

| | made by | parameters |
|---|---|---|
| as it is | `models.SmallUNet((16, 32, 64))` | 118,305 |
| about 4 times | `models.SmallUNet((32, 64, 128))`: every width doubled | 471,617 (3.99 times) |
| about 10 times | `models.SmallUNet((48, 96, 192))`: every width tripled | 1,059,937 (8.96 times) |
| (nearer to 10, timed only) | `models.SmallUNet((52, 104, 208))` | 1,243,737 (10.51 times) |
| about 25 times | `models.SmallUNet((80, 160, 320))`: every width times five | 2,941,601 (24.86 times) |
| (depth instead of width, timed only) | one more pooling, widths 16, 32, 64, 128 (`DeeperUNet` in `probe.py`; not a class of the harness) | 487,713 (4.12 times) |

### 4.2 How it was measured

One process per run, one thread (`OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `OCTA_EVAL_THREADS=1`, `torch.set_num_threads(1)`),
`nice -n 5`, under `( ulimit -v 6000000; timeout 300 ... )`, one at a time (`drive.sh`, `drive2.sh`, `drive3.sh`, `drive4.sh`;
`driver.log` has every start and end with the load averages). Pictures: the 87 training pictures of the simulated set U with
its `large` label, read with the harness's `simset.load`. No real picture was loaded; the guard was installed in every
process. Windows, augmentation, loss, optimiser and schedule are the harness's own functions in the order of `train.fit`:
the loop is `fit` line for line with a stop, batch 4, peak rate 0.002, the schedule of a run of 2,000 steps (warm-up of
100 steps), seed 0. That it is the recipe: the small network's mean loss of the first 20 steps is 1.3323130071163178, the
number in the record of the saved network U_s0, to the last digit. A step is timed from the drawing of its four windows
to the end of the optimiser's step, as `fit` counts its time; the first five steps of a process are left out. Peak
memory is the largest resident size of the process; it holds the 87 pictures (384 to 387 MB before the first step).
The runs `p96_*` are the probes of 4.4 and give the time at 96 px as well. Every run ended with exit status 0; none came
near the limit of memory.

### 4.3 Seconds per step and peak memory

| run | network | parameters | window px | threads | steps timed | s per step: mean | median | SD | 10th to 90th percentile | fastest to slowest | peak MB | load average before to after | ended UTC |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `p96_w16` | as it is, widths 16, 32, 64 | 118,305 (1.00 x) | 96 | 1 | 295 | **0.107** | 0.104 | 0.014 | 0.092 to 0.126 | 0.087 to 0.156 | 557 | 1.77 to 1.89 | 16:49:23 |
| `p96_w32` | widths 32, 64, 128 | 471,617 (3.99 x) | 96 | 1 | 295 | **0.285** | 0.276 | 0.030 | 0.257 to 0.324 | 0.246 to 0.448 | 622 | 1.82 to 2.94 | 16:50:52 |
| `p96_w48` | widths 48, 96, 192 | 1,059,937 (8.96 x) | 96 | 1 | 295 | **0.579** | 0.562 | 0.065 | 0.516 to 0.661 | 0.497 to 0.901 | 701 | 2.94 to 2.15 | 16:53:50 |
| `p96_w80` | widths 80, 160, 320 | 2,941,601 (24.86 x) | 96 | 1 | 148 | **1.575** | 1.469 | 0.285 | 1.320 to 2.049 | 1.267 to 2.474 | 844 | 2.15 to 2.37 | 16:57:55 |
| `t64_w16` | as it is, widths 16, 32, 64 | 118,305 (1.00 x) | 64 | 1 | 40 | **0.082** | 0.083 | 0.010 | 0.065 to 0.094 | 0.058 to 0.097 | 516 | 2.34 to 2.39 | 16:58:04 |
| `t64_w16_long` | as it is, widths 16, 32, 64 | 118,305 (1.00 x) | 64 | 1 | 295 | **0.055** | 0.050 | 0.012 | 0.045 to 0.077 | 0.043 to 0.088 | 517 | 3.69 to 3.49 | 17:03:09 |
| `t64_w32` | widths 32, 64, 128 | 471,617 (3.99 x) | 64 | 1 | 40 | **0.164** | 0.152 | 0.032 | 0.130 to 0.218 | 0.126 to 0.234 | 548 | 2.52 to 2.60 | 16:58:17 |
| `t64_w32_long` | widths 32, 64, 128 | 471,617 (3.99 x) | 64 | 1 | 145 | **0.150** | 0.140 | 0.024 | 0.126 to 0.187 | 0.119 to 0.229 | 550 | 3.45 to 3.30 | 17:03:37 |
| `t64_w48` | widths 48, 96, 192 | 1,059,937 (8.96 x) | 64 | 1 | 40 | **0.347** | 0.358 | 0.046 | 0.263 to 0.396 | 0.235 to 0.411 | 581 | 2.63 to 2.71 | 16:58:38 |
| `t64_w48_long` | widths 48, 96, 192 | 1,059,937 (8.96 x) | 64 | 1 | 145 | **0.287** | 0.274 | 0.049 | 0.236 to 0.361 | 0.227 to 0.436 | 586 | 3.41 to 3.31 | 17:06:14 |
| `t64_w80` | widths 80, 160, 320 | 2,941,601 (24.86 x) | 64 | 1 | 30 | **0.756** | 0.763 | 0.111 | 0.621 to 0.885 | 0.594 to 1.014 | 668 | 2.66 to 2.65 | 16:59:09 |
| `t64_w80_long` | widths 80, 160, 320 | 2,941,601 (24.86 x) | 64 | 1 | 95 | **0.689** | 0.660 | 0.098 | 0.589 to 0.846 | 0.573 to 0.952 | 671 | 3.36 to 3.51 | 17:07:28 |
| `t96_w48_1thr_b` | widths 48, 96, 192 | 1,059,937 (8.96 x) | 96 | 1 | 40 | **0.691** | 0.623 | 0.152 | 0.549 to 0.949 | 0.534 to 1.018 | 695 | 3.55 to 3.71 | 17:01:46 |
| `t96_w48_2thr_b` | widths 48, 96, 192 | 1,059,937 (8.96 x) | 96 | 2 | 40 | **0.502** | 0.461 | 0.278 | 0.399 to 0.523 | 0.380 to 2.181 | 693 | 3.71 to 3.87 | 17:02:14 |
| `t64_w48_1thr_b` | widths 48, 96, 192 | 1,059,937 (8.96 x) | 64 | 1 | 40 | **0.326** | 0.325 | 0.066 | 0.245 to 0.418 | 0.240 to 0.461 | 579 | 3.80 to 3.69 | 17:02:33 |
| `t64_w48_2thr_b` | widths 48, 96, 192 | 1,059,937 (8.96 x) | 64 | 2 | 40 | **0.201** | 0.198 | 0.033 | 0.162 to 0.240 | 0.138 to 0.270 | 587 | 3.64 to 3.69 | 17:02:47 |
| `t96_w48_2thr` | widths 48, 96, 192 | 1,059,937 (8.96 x) | 96 | 2 | 40 | **0.481** | 0.497 | 0.068 | 0.386 to 0.554 | 0.311 to 0.593 | 685 | 2.69 to 3.08 | 16:59:53 |
| `t64_w48_2thr` | widths 48, 96, 192 | 1,059,937 (8.96 x) | 64 | 2 | 40 | **0.189** | 0.196 | 0.032 | 0.139 to 0.226 | 0.129 to 0.233 | 591 | 2.68 to 2.69 | 16:59:25 |
| `t96_w48_c` | widths 48, 96, 192 | 1,059,937 (8.96 x) | 96 | 1 | 25 | **0.617** | 0.599 | 0.078 | 0.529 to 0.731 | 0.519 to 0.771 | 694 | 3.27 to 3.20 | 17:04:01 |
| `t96_w52_c` | widths 52, 104, 208 | 1,243,737 (10.51 x) | 96 | 1 | 25 | **0.823** | 0.823 | 0.106 | 0.690 to 0.969 | 0.674 to 1.043 | 705 | 3.20 to 3.20 | 17:04:30 |
| `t96_w48_d` | widths 48, 96, 192 | 1,059,937 (8.96 x) | 96 | 1 | 25 | **0.555** | 0.542 | 0.047 | 0.518 to 0.577 | 0.513 to 0.734 | 690 | 3.18 to 3.13 | 17:04:53 |
| `t96_w52_d` | widths 52, 104, 208 | 1,243,737 (10.51 x) | 96 | 1 | 25 | **0.833** | 0.815 | 0.120 | 0.705 to 0.987 | 0.677 to 1.175 | 696 | 3.44 to 3.53 | 17:05:22 |
| `t96_w52` | widths 52, 104, 208 | 1,243,737 (10.51 x) | 96 | 1 | 25 | **1.006** | 0.997 | 0.158 | 0.807 to 1.235 | 0.749 to 1.314 | 706 | 3.08 to 3.11 | 17:00:27 |
| `t64_w52` | widths 52, 104, 208 | 1,243,737 (10.51 x) | 64 | 1 | 25 | **0.437** | 0.451 | 0.069 | 0.348 to 0.517 | 0.307 to 0.542 | 591 | 3.18 to 3.36 | 17:00:46 |
| `t96_d16` | one more level: 16, 32, 64, 128 | 487,713 (4.12 x) | 96 | 1 | 40 | **0.174** | 0.158 | 0.040 | 0.136 to 0.242 | 0.125 to 0.260 | 565 | 3.36 to 3.61 | 17:00:59 |
| `t64_d16` | one more level: 16, 32, 64, 128 | 487,713 (4.12 x) | 64 | 1 | 40 | **0.102** | 0.100 | 0.013 | 0.090 to 0.121 | 0.066 to 0.129 | 522 | 3.56 to 3.59 | 17:01:08 |

To read it:
- **The machine was shared the whole time** (4.6), and the time of one step moves with it: within one run the ninetieth
  percentile lies 11 to 71 % above the tenth (26 to 55 % in the four probes). The same network cost more when more other work ran (width 48 at 96 px,
  one thread: 0.579, 0.691, 0.617, 0.555 s in four runs).
- **Short runs read high.** The small network at 64 px: 0.082 s over 40 steps, 0.055 s over 295 steps (the experiments'
  own records: 0.043 to 0.075 s, section 1.2). The rows `*_long` are the ones to use at 64 px. At 96 px the small network's
  0.107 s is what its saved pre-trainings took (198 to 255 s for 2,000 steps: 0.099 to 0.128 s).
- **Width 52 against width 48**, back to back at 96 px: 0.823 and 0.833 s against 0.617 and 0.555 s: 1.3 to 1.5 times the
  time for 1.17 times the parameters. (A likely reason, not verified: the library computes in blocks of 16 channels, and
  48, 96 and 192 are whole blocks.) Width 48 is the cheaper 'about ten times'.
- **One more level instead of double width** (both about 4 times the parameters): 0.174 s at 96 px and 0.102 s at 64 px
  under a load of 3.4 to 3.6, against 0.285 s and 0.150 s for width 32.
- **Memory is no limit:** 0.52 to 0.85 GB at the peak, of which 0.38 GB is PyTorch and the 87 pictures. A set of 450
  pictures (the earlier simulator's) holds about 0.5 GB more in the harness's lists (an estimate from the size of a
  picture; not measured).

What the means make of the recipe (products, not measurements; one thread, this shared machine):

| network | one pre-training: 2,000 steps at 96 px | a cell at 64 px, training alone: k = 1 (500 steps) | k = 5 (600) | k = 20 (1,000) |
|---|---|---|---|---|
| as it is | 3.6 min (2000 x 0.107) | 28 s (x 0.055) | 33 s | 55 s |
| widths 32, 64, 128 (4 times) | 9.5 min (x 0.285) | 75 s (x 0.150) | 90 s | 150 s |
| widths 48, 96, 192 (9 times) | 19.3 min (x 0.579) | 143 s (x 0.287) | 172 s | 287 s |
| widths 80, 160, 320 (25 times) | 52.5 min (x 1.575) | 344 s (x 0.689) | 413 s | 689 s |

Beside the training a cell's job has a start and a scoring (the k trained images at 19 thresholds and the validation
part, each whole picture through the network): 6 to 8 s for the small network (38, 44, 69 s per job against 22 to 35, 26 to
41 and 43 to 75 s of training). For a larger network the scoring was not measured. The queues of the experiments end a job
after 600 s; the largest network's cell at k = 20 would pass that. A pre-training is needed for every size, set, test and
seed (section 1.1); the Giarratano pre-training uses windows of 88 px.

### 4.4 The probes: the first steps of the pre-training recipe

One probe per network: the recipe as the experiments used it (2,000 steps planned at 0.002, so the rate climbs to its peak
over the first 100 steps), stopped after 300 steps or 4 minutes. Every network sees the same pictures, windows and
augmentations in the same order (they come from the seed, not from the network). Mean loss per block of 20 steps:

| network | steps run | mean loss of steps 1-20 | 21-40 | 41-60 | 61-80 | 81-100 | 101-120 | 121-140 | 141-160 | 161-180 | 181-200 | 201-220 | 221-240 | 241-260 | 261-280 | 281-300 | largest gradient norm | not finite |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| as it is, widths 16, 32, 64 | 300 | 1.332 | 1.179 | 1.102 | 1.010 | 0.931 | 0.802 | 0.705 | 0.626 | 0.576 | 0.500 | 0.448 | 0.449 | 0.403 | 0.415 | 0.414 | 5.8 | 0 |
| widths 32, 64, 128 | 300 | 1.396 | 1.140 | 0.968 | 0.811 | 0.697 | 0.592 | 0.548 | 0.530 | 0.515 | 0.473 | 0.450 | 0.460 | 0.418 | 0.444 | 0.465 | 16.2 | 0 |
| widths 48, 96, 192 | 300 | 1.244 | 0.923 | 0.792 | 0.657 | 0.579 | 0.514 | 0.487 | 0.512 | 0.487 | 0.426 | 0.411 | 0.436 | 0.401 | 0.411 | 0.413 | 12.7 | 0 |
| widths 80, 160, 320 | 153 | 0.963 | 0.707 | 0.624 | 0.543 | 0.499 | 0.470 | 0.463 | 0.526 (13 steps) |  |  |  |  |  |  |  | 16.4 | 0 |

- **The loss falls for every size, and faster at the start the wider the network.** Over steps 121 to 140: 0.705 (as it
  is), 0.548, 0.487, 0.463. The three networks that reached 300 steps are level there (steps 241 to 300: 0.40 to 0.42 as it
  is, 0.42 to 0.47 for width 32, 0.40 to 0.41 for width 48).
- **Nothing unstable was seen:** no loss that is not finite; the largest rise from one block of 20 steps to the next is
  0.012, 0.026 and 0.026 for the first three and none for the largest; the mean gradient norm of a block is largest in the
  first block (2.3 to 4.3) and 0.7 to 1.6 from step 100 on; the largest of a single step is 5.8 to 16.4.
- **The largest network got 153 steps into its 4 minutes**: 53 steps at the full rate. Its last 13 steps (141 to 153) have
  a mean loss of 0.526 after 0.463; that rise is the windows of those steps, which every size shows: over the same 13 steps
  the small network has 0.652, width 32 has 0.546 and width 48 has 0.538. Over steps 101 to 153 the four have 0.729, 0.564,
  0.510 and 0.481.
- **What a probe of this length cannot say:** where each size ends after 2,000 steps, how it scores, whether 2,000 steps
  on 87 pictures is too few or too many for a network of 1 to 3 million parameters, and anything about training further on
  real images (only simulated pictures were used here). The loss of the last steps is on training windows, not on held-out
  pictures.
- A second process with the same seed gave the same losses to the last digit for width 48 too (first 20 steps
  1.2438913851976394 in `p96_w48` and in `t96_w48_1thr_b`).

### 4.5 Two threads (width 48)

| window | one thread | two threads | factor | when |
|---|---|---|---|---|
| 96 px | 0.691 s | 0.502 s | 1.38 | back to back, 17:01 to 17:02, load 3.6 to 3.9 |
| 96 px | 0.579 s (the probe) | 0.481 s | 1.20 | six minutes apart, load 2.2 to 3.1 |
| 64 px | 0.326 s | 0.201 s | 1.62 | back to back, 17:02, load 3.6 to 3.8 |
| 64 px | 0.347 s | 0.189 s | 1.83 | one minute apart, load 2.6 to 2.7 |

- The second thread bought 1.2 to 1.8 times, not 2, while two or three other processes were busy on the four processors;
  on a free machine it was not measured. One step of the back-to-back run at 96 px took 2.2 s; nine in ten took 0.40 to
  0.52 s.
- **Two threads give other numbers than one**: the mean loss of the first 20 steps is 1.2438981 against 1.2438914 at 96 px
  and 1.2460527 against 1.2460538 at 64 px. A two-thread training is not the one-thread training of the same seed, and
  every record and every saved network so far is one-thread. `train.py` allows at most two threads; the cell demands that
  the plan's number is the process's and, in the real folder, that it is 1.
- Peak memory is the same (0.59 and 0.69 GB).

### 4.6 What the machine was doing

Four processors (one thread per core), 15.7 GB, no swap. Load average 1.5 to 1.9 before the first run (16:45 to 16:48 UTC),
1.8 to 2.9 during the four probes (16:48 to 16:58), 2.3 to 3.9 during the timing runs (16:58 to 17:07), 3.5 at the end
(`machine_before.txt`, `machine_after.txt`, `driver.log`). The other work was another stage's test runs of the package
(`pytest`, one or two processes at nice 0 and nice 15, each about a full processor) and for a time a third process of that
stage; whether any of them has PyTorch loaded I did not look. No queue of trainings was on the machine at my looks (16:52,
17:02). My own processes had PyTorch loaded from 16:48:47 to 17:07:29 with gaps of a second between runs, so a queue that
waits for a machine without PyTorch would have waited that long; none was seen. Memory was never short (13 to 14 GB available).

## 5. The tests

From `eval/splits.json`, `eval/code/datasets.py` and `eval/protocol.md`, section 2. No test part was opened.

| test (name in the code) | training / validation / test part | picture | what the label is | primary score | used by |
|---|---|---|---|---|---|
| **OCTA-500 3 mm** (`octa500_3m`) | 140 eyes (10301 to 10440) / 10 (10441 to 10450) / 50 (10451 to 10500): the split of the data set's paper | 304 x 304 px, 9.87 um, maximum projection ILM to OPL | LARGE vessels as hand-drawn strokes (about 2.3 px wide), a pixel mask; labelled share 0.062 on the validation part | Dice | E27, E27c, E27d |
| **Giarratano** (`giarratano`) | 21 regions (files 1 to 21) / 9 (22 to 30) / 25 (31 to 55), cut between scans (7 scans / 4 / 8) | regions of 91 x 91 px from 3 mm scans, superficial slab | EVERY visible vessel as pixels, one rater; labelled share 0.434 (training) and 0.371 (validation) | Dice | E27, E27b, E27c (k = 5 only) |
| **ROSE-1 superficial** (`rose1_svc`), restricted | 25 images (train folder 01 to 25) / 5 (26 to 30) / 9 (the test folder), one eye per subject | 304 x 304 px, superficial complex; the instrument's icon (0.48 % of the picture) is left out | wide vessels as pixels plus hand-drawn centre lines of all labelled vessels; labelled share 0.190 | Dice | E27, E27b, E27c (k = 5; scratch at k = 1) |
| **ROSE-1 deep** (`rose1_dvc`), restricted | the same subjects and split | 304 x 304 px, deep complex | centre lines, one pixel wide, ONLY around the avascular zone (0.9 % of the picture); trained on the lines grown by a pixel (0.031) | centre-line F1 at 3 px | E27 |

Loaders exist for four more and none was used in a run: ROSE-1 on the picture of both complexes (`rose1_svc_dvc`, the
split of ROSE-1), ROSE-1 superficial against the wide vessels alone (`rose1_svc_thick`), ROSE-2 (`rose2`: Heidelberg,
512 px, centre lines; training 80, validation 10, the test folder) and OCTA-500 6 mm (`octa500_6m`: 180 / 20 / 100, 400 px
at 15 um). The guard refuses ROSE-2, ROSE-O and the 6 mm set as they are, and the splits file has few-label draws for the
four tests of the table only.

**Which validation parts a few-label experiment can use, and with what limits.**
- **OCTA-500 3 mm** is the only validation part that is clean for the project's pictures (the renderer behind every set of
  the project was fitted on picture statistics of all 30 scans of the ROSE-1 training folder and on Giarratano's regions 1
  to 30, training and validation parts alike). It has the most labelled images to draw from (140) and the most validation
  images (10). Its copy is provisional (taken from a public repository of another group; the official download needs the
  authors' password) and about a fifth of its eyes are diseased. All of E27c's and E27d's readings are here; the label is of
  LARGE vessels only, so nothing on this test asks a network for capillaries.
- **Giarratano** has 21 regions to draw from (k = 20 is nearly all of them), 9 validation regions, and the largest spread
  between draws (section 3.2); the checks ask for ten draws and for the labelled and marked shares beside every number.
  Not clean for the project's pictures. E27d left it out (one test, the clean one); E27c ran k = 5 there and its budget cut
  k = 1 at the slow rate.
- **ROSE-1 superficial** has 5 validation images and differences near the floor; not clean; restricted (arrays stay in
  memory or under `restricted/`, no fine-tuned network on disk, which holds for every test anyway).
- **ROSE-1 deep** has 5 validation images, a label that covers a ring of the picture, a from-scratch arm that does not
  train in 500 to 1,000 steps (section 3.4), a floor of 0.030 and the largest effect of a re-draw before labels. E27b left it
  out by the coordinator's cut (training from scratch is what fails there), E27c and E27d did not take it up.
- For scale, the small U-Net trained on ALL real training labels reaches on the validation parts 0.884 (Giarratano), 0.909
  (OCTA-500), 0.772 (ROSE-1 superficial), 0.591 (ROSE-1 deep), and the best classical filter 0.848, 0.802, 0.719, 0.353
  (`few_dev/verify/few_verify.md`, 3.1 d, from the protocol's development mode). Beside that, from scratch with 20 labels
  at 0.002 the same network has 0.895 on OCTA-500, 0.8845 on Giarratano (20 of its 21 regions), 0.7615 on ROSE-1
  superficial and 0.43 on ROSE-1 deep (section 3). What a larger network reaches on all real labels has not been measured.
