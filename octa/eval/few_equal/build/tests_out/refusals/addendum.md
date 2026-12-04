# Third addendum to the protocol: the few-label test with both arms at the same rate

Fixed on 04 December 2026, 07:56 UTC, before the first training of this experiment. The SHA-256 of this file is taken by the queue when it starts and written into every record; a record made under another text is refused, not pooled. Above this text stand `eval/protocol.md`, the first addendum `eval/few_dev/addendum.md` (SHA-256 `83fdcc91976573661a42b2820d7e011448468e20cfe5a6aaf0f288628fb4c20b`) and the second addendum `eval/few_rate/build/addendum.md` (SHA-256 `0df52a6dc423f4b83f8d86eceacc6ae8dd3231bbbc20908c554cf5177daf6794`); where this text differs from them it is said here. Code: `eval/few_equal/build/code/` (`fd_*.py` are copies of the second experiment's copies of the first test's modules, `fe_*.py` are new; they import the harness in `eval/code/` and change no file of it or of the two earlier experiments). Records: `eval/few_equal/build/runs/`. Tables: `eval/few_equal/build/results.md`. Log: `eval/few_equal/build/log.md`.

## 1. What is asked, and what had been seen when this was written

The first few-label test (`eval/few_dev/`, 196 records) and the second experiment on its difference of rates (`eval/few_rate/build/`, 83 records) stand as they are, with their tables. THIS IS A THIRD EXPERIMENT with rules of its own. Its records are never pooled with theirs, and its tables stand beside them.

**It was designed after the numbers of both were seen.** What was seen, by whom and when:

- By the coordinator, before 07:40 UTC on 4 December: both experiments and both independent checks. From them the task of this experiment: the first test continued a pre-trained network at a learning rate of 0.0003 and trained from scratch at 0.002, for the same steps; the second experiment found that this difference of rates is by itself worth about one point of Dice at twenty labels (training from scratch at 0.0003 against 0.002: -0.0098 on ROSE-1 superficial and on Giarratano) and several points on Giarratano with one label in the other direction (+5.8 and +5.9 points for the project's sets at 0.0003 became +1.8 and +1.1 with both arms at 0.002); and the few-label gains of the first test on OCTA-500 (2.5 and 1.6 points with one and five labels for the project's set `g1lumen_units_inner`, 1.8 and 1.2 for the earlier simulator) are differences between a start at 0.0003 and training from scratch at 0.002 that have never been measured with both arms at the same rate.
- By the builder of this experiment, between 07:40 and 07:56 UTC: the two addenda, the second builder's answer and the second check's closing entry (F0 to F11) in full; the 49 OCTA-500 records of the first test (the per-draw Dice of every arm); the development records of the eleven saved networks on OCTA-500 (their Dice on the validation part before any label, both trainings: the last column of the table in section 2.3). In the first test's records, start at 0.0003 minus scratch at 0.002 on OCTA-500 (mean of three draws, k = 1 / 5 / 20): `g1lumen_units_inner` +0.025 / +0.016 / +0.001; `g1_units_inner` +0.014 / +0.007 / -0.005; `kreitner` +0.018 / +0.013 / +0.003; `nullcurves` +0.003 / -0.002 / -0.010.

So the question, the arms, the cells and the reading rule of this experiment were chosen knowing where the first test read a gain and where the second experiment found the rate to matter. The validation images, the draws and the starts are the first test's: what this experiment finds is a third look at the same images with the arms completed, not an independent replication.

**The question.** With one, five and twenty real labelled images, what is a pre-trained start worth WHEN BOTH ARMS ARE TRAINED AT THE SAME RATE: first of all on OCTA-500 (3 mm, large vessels), the one test whose validation part is clean for the project's pictures? Is a network pre-trained on the project's simulated eyes a better start than training from scratch at the same rate, and a better start than the earlier simulator (Kreitner et al. 2024) or than random curves?

## 2. What is drawn, trained and scored

### 2.1 Unchanged from the first test

The tests, the scored images and the score: OCTA-500 3 mm (`octa500_3m`; the 10 validation eyes 10441 to 10450; Dice against the large-vessel strokes), ROSE-1 superficial (`rose1_svc`; 5 validation images `train_26` to `train_30`; Dice) and Giarratano (`giarratano`; 9 validation regions 22 to 30; Dice): the validation parts alone and all of them. The TEST parts (Giarratano regions 31 to 55, the ROSE-1 test folders, OCTA-500 eyes 10451 to 10500) are not opened, read, listed or scored by anything here; the guards are the first test's file `fd_guards.py`, unchanged (same SHA-256). The k images are the first test's draws 0, 1 and 2 (`datasets.few_label_draw`; the identifiers are in the plan block), the seed of a training is 100 + draw, so every arm of a draw sees the same windows and the same augmentation. The small U-Net of the harness (118,305 parameters), 500 / 600 / 1,000 steps for k = 1 / 5 / 20, batch 4, windows of 64 px, one thread; augmentation, loss, optimiser (AdamW, weight decay 1e-4), warm-up (5 %) and cosine decay to 1 % as protocol section 4; a fixed number of steps, the last weights, no early stopping, no model selection. The threshold of a run comes from its k training images on the harness's grid (0.05 to 0.95; `train.choose_threshold`); every record also holds the reading with the wider grid (0.002 to 0.998), the check of the network's output for a ceiling, and the loss of every step. The networks that are trained are never written to disk. Nothing about the size of the network belongs to this experiment.

### 2.2 Start crossed with rate

A run from a saved network and a run from scratch differ in their starting weights and in ONE number, the peak learning rate (second addendum, section 2; its check, F4). Here that number is crossed with the start:

| variant | training from scratch | from a saved network | what it is |
|---|---|---|---|
| `fast` | 0.002 | 0.002 | every arm at the harness's rate of training from scratch |
| `slow` | 0.0003 | 0.0003 | every arm at the harness's rate of training further |

For every cell (test, k, draw): training from scratch at 0.002 and at 0.0003; every start at 0.002 and at 0.0003. The first test's own arms are two of these (scratch `fast`; a start's first training `slow`): they are made again under this addendum, so that every difference that is read is formed between two records of this experiment, and to show that this copy of the code gives the first test's numbers (section 4.9).

### 2.3 The starts on OCTA-500 and their two trainings

A start is a simulated set; a saved network is ONE TRAINING of it. The first test started from the network of pre-training seed 0 of each set (`init_weights.pretraining_seed` = 0 in its 40 pre-trained OCTA-500 records). For each of its four sets a second saved network exists, made by the harness's own pre-training with seed 1 on the same simulated pictures (`experiments.simulated`, 2,000 steps at 0.002) by the stages that made the first; it is the second training here (the next seed after the first test's). No network is pre-trained by this experiment.

| start (name in the plan) | what it is | training | SHA-256 of the saved network | threshold of its own record | Dice on the validation part before any label (known before this text was fixed) |
|---|---|---|---|---|---|
| `nullcurves` | the NULL SET of the harness: random bright curves on noise, no anatomy | 1 (seed 0) | `c9d013eb79b65d70d31870cdb7c5375c695b4b60908d500490a11e5379acf951` | 0.45 | 0.604 |
| `nullcurves_t2` | the NULL SET of the harness: random bright curves on noise, no anatomy | 2 (seed 1) | `7a794b8c4a77cb64ca06eb80c1d55187fc339eb4b5f62d7a63c92deee373e627` | 0.45 | 0.587 |
| `kreitner` | the earlier simulator: the 500 public images of Kreitner et al. 2024 with its authors' label cuts | 1 (seed 0) | `bbee08153cc599e06f2f4fb481c07502943495d827d9b9eb1dd9e6102deda779` | 0.55 | 0.787 |
| `kreitner_t2` | the earlier simulator: the 500 public images of Kreitner et al. 2024 with its authors' label cuts | 2 (seed 1) | `c7a8f0d2349a744220be66290e90862da156dab6ca1ea8659e5ac613722e1436` | 0.55 | 0.790 |
| `g1lumen_units_inner` | project set, pattern 'units', slab of both complexes; large vessels cut by lumen | 1 (seed 0) | `075030e3ea086faded46c62d74ad0e72cfe029015bd4bd6b59525c6f10e1b814` | 0.5 | 0.874 |
| `g1lumen_units_inner_t2` | project set, pattern 'units', slab of both complexes; large vessels cut by lumen | 2 (seed 1) | `5b044dc86a345d789efd2b8405a373933dbaae16f277b26361614ead960fee8f` | 0.5 | 0.876 |
| `g1_units_inner` | the same pictures; large vessels read from the picture (the new rule) | 1 (seed 0) | `dc58d48f3b786beef650c939a9df424261545feaf345c0d361c1e46ef6105a3d` | 0.15 | 0.833 |
| `g1_units_inner_t2` | the same pictures; large vessels read from the picture (the new rule) | 2 (seed 1) | `db79eebef87f65fa327aeec54194088e0fcce016f7f54a39abacffe33c291e78` | 0.15 | 0.832 |
| `kreitnerstroke` | the earlier simulator's pictures with labels drawn as strokes (protocol, section 9.3); ONE training exists | 1 (seed 0) | `c7ec57af93e576cc35b84cc0501ae565e586cc5977e0e4922ee75388050bda99` | 0.5 | 0.825 |

`kreitnerstroke` is a further arm on OCTA-500 (group c below): the first test's check asked for it, because the earlier simulator starts with its authors' label cuts and a lead of a project set over `kreitner` on OCTA-500 is partly a lead of the label rule. It has ONE training, and that is said wherever it is read.

### 2.4 ROSE-1 superficial and Giarratano (group d)

The cells that the second experiment left out and that make its tables whole at equal rates: k = 5 on both tests (scratch and the first test's four starts, both rates), training from scratch at 0.0003 at k = 1 on both tests, and the first test's four starts at 0.0003 at k = 1 made again here (so that the slow-rate differences at k = 1 are formed inside this experiment). The starts are the first test's saved networks (seed 0), ONE training each; no second training is run on these two tests (the stricter-label set `g1s_units_svc` has none). ‡ marks a set of the project there: the validation parts of ROSE-1 and Giarratano are NOT clean for the project's pictures (the renderer's AngioVue numbers were fitted on all 30 scans of the ROSE-1 training folder and the stroke of its `all` label on Giarratano regions 1 to 30; first addendum, section 5; passed on, not checked by me). The validation part of OCTA-500 is clean for the project's pictures.

| test | start | SHA-256 of the saved network (the first test's file) | threshold of its own record | score on the validation part before any label (known) |
|---|---|---|---|---|
| rose1_svc | `nullcurves` | `5d0798d5749d31e9707bef1ea1d2c696d33a962583c74ded3cfc99c8afc49b91` | 0.45 | 0.499 |
| rose1_svc | `kreitner` | `f33a3cf0aa28520fe8afc4ba429f474794912e4b4f967da2c945cd454c3f2ef2` | 0.5 | 0.668 |
| rose1_svc | `g1s_units_svc` ‡ | `b9ca6fc28041ce341e81eb0bfdf67d715aa314aecfa09ac4f38439472b2812ae` | 0.25 | 0.673 |
| rose1_svc | `r2_units_all_svc` ‡ | `83f86562702f69a99995f6619bdf5fb017f498dec7250d76038540b2f7ae1192` | 0.45 | 0.652 |
| giarratano | `nullcurves` | `3347c19bf25df8e19be9925b69cdfc51fa686811d0a0f2b6b74a03b419c83096` | 0.5 | 0.826 |
| giarratano | `kreitner` | `3154280e8766be76cae61d7d133584790a1486187f0af1337b28ced65c5755e6` | 0.5 | 0.823 |
| giarratano | `g1_units_svc` ‡ | `4bea00e1f81602d764bdc48ad7ef83883ad8bd5240cd6cc1b9bc0048d25dee1b` | 0.2 | 0.843 |
| giarratano | `g1_sprouts_svc` ‡ | `c476b58c25dafd36c19dae5cca79eb09007c0eb4503b0d930e3735efabd5f771` | 0.3 | 0.842 |

## 3. The blocks, their order, the budget and the cut

The queue runs the blocks below in this order; within a block of trainings draw by draw, the cells of one draw together (a cut never leaves a draw with half its cells). The order is the order of what is kept: (a) OCTA-500, k = 1, then 5, then 20, scratch and the first training of the four starts at both rates; (b) the second training of each of the four starts in the same cells; (c) the stroke-label arm; (d) the cells on ROSE-1 superficial and Giarratano.

| block | trainings | readings without training | planned minutes | running sum |
|---|---|---|---|---|
| planted | 3 | 0 | 1.4 | 1.4 |
| z: OCTA-500, readings before any label | 0 | 9 | 0.3 | 1.8 |
| a1: OCTA-500 k=1, scratch and the first training of four starts, both rates | 28 | 0 | 12.6 | 14.4 |
| a5: OCTA-500 k=5, scratch and the first training of four starts, both rates | 29 | 0 | 15.5 | 29.8 |
| a20: OCTA-500 k=20, scratch and the first training of four starts, both rates | 30 | 0 | 26.0 | 55.8 |
| b1: OCTA-500 k=1, the second training of four starts, both rates | 24 | 0 | 10.8 | 66.6 |
| b5: OCTA-500 k=5, the second training of four starts, both rates | 24 | 0 | 12.8 | 79.4 |
| b20: OCTA-500 k=20, the second training of four starts, both rates | 24 | 0 | 20.8 | 100.2 |
| c1: OCTA-500 k=1, the stroke-label arm, both rates | 6 | 0 | 2.7 | 102.9 |
| c5: OCTA-500 k=5, the stroke-label arm, both rates | 6 | 0 | 3.2 | 106.1 |
| c20: OCTA-500 k=20, the stroke-label arm, both rates | 6 | 0 | 5.2 | 111.3 |
| dz rose1_svc: readings before any label | 0 | 4 | 0.3 | 111.7 |
| d5 rose1_svc: k=5, scratch and four starts, both rates | 30 | 0 | 16.0 | 127.7 |
| dz giarratano: readings before any label | 0 | 4 | 0.3 | 128.0 |
| d5 giarratano: k=5, scratch and four starts, both rates | 30 | 0 | 16.0 | 144.0 |
| d1s rose1_svc: k=1, scratch at 0.0003 | 3 | 0 | 1.4 | 145.3 |
| d1s giarratano: k=1, scratch at 0.0003 | 3 | 0 | 1.4 | 146.7 |
| d1p rose1_svc: k=1, four starts at 0.0003 | 12 | 0 | 5.4 | 152.1 |
| d1p giarratano: k=1, four starts at 0.0003 | 12 | 0 | 5.4 | 157.5 |

The planned seconds of a job are the first test's measured ones on this machine (27 / 32 / 52 s for k = 1 / 5 / 20, whole process; 20 s for a block of readings). Before the block `planted` the queue runs its planted tests that load PyTorch (one process, no training), and after it the comparison of the three planted cells with the first test's records; if either does not hold the queue ends.

**The budget and the cut, fixed here.** The queue may spend 180 minutes of jobs (the wall seconds of every process of it that had PyTorch loaded, whatever its end). Before the first job of a block the queue adds the planned minutes of that block to the minutes spent so far; if the sum is over the budget the queue ends there, and that block and all blocks after it are NOT RUN. Nothing is run in another order to mend a cut, and no block is added. A cell with fewer than three draws gets no reading. Nothing is said by this experiment about what was not run. The queue starts a training only when no other process on the machine has PyTorch loaded and gives another queue the turn after each of its jobs, so the clock runs longer than the budget.

## 4. How a result is read

Fixed here and computed by `code/fe_tables.py`; the tables print the reading of every cell, nobody chooses it afterwards. A point is 0.01 of a score. No composite score: a table per test and k, no number is formed across tests.

### 4.1 One cell: the first test's rule, unchanged

Rules 1 to 5 of the first addendum (section 4), computed by the first test's own functions (`fd_tables.py` in this folder is an unchanged copy; `read_cell` and `one_grid` are imported from it):

1. The number is a paired difference on the same draw (same k images, same seed, same windows): d for each of the three draws, m their mean, s their standard deviation (n - 1).
2. A cell reads **up** or **down** only if the three d have one sign, |m| > s, and |m| is not under the floor; otherwise **nothing**.
3. The floor is 0.010 of Dice on all three tests.
4. A cell keeps its reading only if the wider threshold grid gives the same.
5. A network with a ceiling, and a run that marks nothing on a validation picture, are named and their scores stand as measured.

With three draws and no true difference a cell passes "one sign, mean above spread" in 21 of 100 cases: a single cell is weak evidence.

### 4.2 The differences that are read

Every one is formed between two records of THIS experiment, on the same test, k and draw:

- **A start against scratch at each equal rate**: (one training of a start at 0.002) minus (scratch at 0.002), and (the same training at 0.0003) minus (scratch at 0.0003).
- **A start against another start at the same rate** (section 4.5).
- **The rate by itself**: scratch at 0.0003 minus scratch at 0.002 (the yardstick of what the rate does to a network that starts from nothing), and for every training of a start its run at 0.002 minus its run at 0.0003.
- **The first test's unequal difference**, made again: (the first training of a start at 0.0003) minus (scratch at 0.002). It stands beside the two equal-rate differences in every table and is NOT a reading of this experiment about a start: it is there to show what the first test read. Per draw it is exactly the sum of (start minus scratch, both at 0.0003) and (scratch at 0.0003 minus scratch at 0.002); the tables print the two parts (a description).

### 4.3 Two trainings of a start

On OCTA-500 every difference that involves one of the four sets is formed and read ONCE FOR EACH of its two trainings, by rule 4.1. The reading of a SET against scratch at one rate and one k is

- **up** (or **down**) if both trainings read up (or both down),
- **nothing** if both read nothing,
- **the two trainings differ** otherwise, with both numbers.

Beside it stands what the two trainings lie apart: the paired difference (training 1 minus training 2) at that rate and k, per draw, mean and spread, and the same before any label (one number). A set with one training (`kreitnerstroke`; every start on ROSE-1 superficial and Giarratano) has the reading of that training, marked **one training**.

### 4.4 Both rates: what is said of a set against scratch at a k

| reading at 0.002 | reading at 0.0003 | statement |
|---|---|---|
| up | up | the set **helps** at this k |
| down | down | the set **costs** at this k |
| nothing | nothing | **no difference shown** at this k |
| two of up, down, nothing that are not the same | | **it depends on the rate**, with both numbers |
| "the two trainings differ" at one rate or at both | | **it depends on the training**, with the numbers of both trainings at both rates |

A set "helps" or "costs" at a k only where both equal-rate readings say so. Nothing else is called a gain or a cost of a start, in the reading or in the paragraph for the owner.

### 4.5 A set against another set at the same rate

The pairs of the plan block (`set_pairs`): each set of the project against the earlier simulator and against random curves; the two sets of the project against each other; the earlier simulator against random curves (a yardstick); on OCTA-500 also the stroke-label arm against the earlier simulator with its authors' labels, and each set of the project against the stroke-label arm. For two sets with two trainings each there are four pairings of trainings (a's i minus b's j, same rate, k and draw), each read by rule 4.1. The reading of the pair at a rate and k is up (down) if ALL its pairings read up (down), nothing if all read nothing, otherwise "the trainings differ" with the means of all pairings. The statement over the two rates is that of section 4.4, word for word ("a better start than b", "a worse start than b", "no difference shown", "it depends on the rate", "it depends on the training").

### 4.6 Over k

Rule 6 of the first addendum, on the statements of 4.4 and 4.5: a statement is CARRIED on a test when it is "helps" (or "a better start") at two or more of the three k and "costs" (or "a worse start") at none, and likewise the other way. A statement at one k only is said as such. Per rate the same is given for the readings of 4.3 (a reading can be carried at one rate and not at the other; that is then "carried at 0.0003 only", never "helps").

### 4.7 What stands beside every reading

- the three per-draw values of both arms and of the difference, on both threshold grids;
- **the range when one validation image is left out**: the mean difference on the harness's grid computed n times, each time without one of the n validation images (the threshold of a run comes from its k training images and does not move). A reading up or down for which one of these n means is under the floor or has the other sign is marked **THIN**. A reading nothing whose three draws have one sign and whose mean is above their spread but under the floor is marked **NEAR THE FLOOR** when one of the n means reaches the floor. The marks decide nothing; a mark of either training goes with the reading of its set, and they are said wherever the reading is said (with five to ten validation images a floor of 0.010 cannot tell 0.0098 from 0.0103: second check, F6.4);
- **what the two trainings of the set lie apart** (section 4.3);
- the thresholds (and when one sits at an end of a grid), the marked share, the score on the k training images and the end loss of both arms.

### 4.8 If the better rate differs by k, and the one thing a rate may be chosen by

For every arm (scratch; each training of a start) and k the tables give the mean score at both rates and the paired difference 0.002 minus 0.0003 with its reading by rule 4.1 (the rate effect). The second experiment suggests that the better rate differs by k. **No rate is chosen by a validation score, for any arm, at any k**: no statement of the form "at its best rate" is made from the validation scores. If the rate effect of an arm reads up at one k and down at another, or reads at one k and nothing at another, the answer says "for this arm the better rate differs by k" with the numbers, and every statement about a start stays a statement per rate (section 4.4).

The score on the k training images is the only thing a rate may be chosen by, and it IS used, for one further column that is fixed here: **CHOSEN ON THE k IMAGES**. For every arm and draw the chosen rate is the one of the two whose run scores higher on its own k training images (`select_score`: the Dice on the k images at the threshold chosen on them; for the wider grid the wider grid's `select_score`); on an exact tie 0.0003. The difference (a training of a start at its chosen rate) minus (scratch at its chosen rate) is formed per draw and read by rule 4.1, and two trainings by 4.3. This column is not an equal-rate comparison (the two arms may end at different rates): it never makes or unmakes "helps" or "costs". It is what the answer adds where the statement is "it depends on the rate" or where the better rate differs by k: what a user gets who has the k labelled images and nothing else to choose a rate by. How often each rate is chosen, and how often the chosen rate is the one with the higher validation score, are counted beside it as descriptions (the count uses validation scores to judge the choice, never to make it).

### 4.9 The first test's cells made again

Every `fast` run from scratch and every `slow` run from the first training of a start is a cell of the first test. Each must be the first test's record again: the same threshold, the same score on the trained images, the same scores of every validation image on both grids, the same first and last loss, the same output check. The tables say for every such cell whether it is. If one is NOT, the differences are still printed, and the answer says that this copy of the code does not give the first test's numbers, where and by how much. The same for the readings before any label against the first test's (the first trainings) and against the networks' own development records (all).

### 4.10 Rules of the first addendum that hold here unchanged

- **Use of labels, or a saving of training time** (rule 7): the runs from scratch are not converged at these step counts. A set that "helps" speaks for better use of labels only if it helps at k = 20, or helps at some k with a mean above 0.040 at both rates; everything else that helps is written as "no more than a saving of training time can be read".
- **Nothing is mended after the fact** (rule 10): a run that fails is run again from its start and gives the same record (same draw, same seed); no run is repeated with another seed, no start exchanged, no k, draw, rate, arm or cell added, no threshold rule changed once the first training has been made. A change is a new addendum, and its records are never pooled with these.
- **The row before any label** (rule 12) is one number per saved network, not paired with a draw; "after k labels minus before any" stands beside it as a description.
- **The labels are their graders' policy**; the score is agreement with it.

### 4.11 ROSE-1 superficial and Giarratano (group d)

At k = 5, and at k = 1 for the slow rate, the differences are formed inside this experiment and read by 4.1 to 4.4 (one training per set). At k = 1 for the fast rate and at k = 20 for both rates the numbers of the two earlier experiments stand beside them in the tables, named by their source; nothing of this experiment is pooled with them. A number formed between a record of this experiment and a record of an earlier one is marked † and is a description. If the block `d1p` is cut, the slow-rate differences at k = 1 are formed against the first test's records of the starts and are † descriptions. Every number of a ‡ set on these two tests stands under "not clean for the project's pictures".

## 5. What is decided by which outcome

For a set S of the project on OCTA-500 (`g1lumen_units_inner`, `g1_units_inner`) at a k, by the statement of section 4.4:

| statement | what is said |
|---|---|
| **helps** | With k labels a network pre-trained on S is a better start than training from scratch at the same rate, at both rates and for both trainings. By rule 7 it speaks for better use of labels only at k = 20 or with a mean above 0.040 at both rates; otherwise no more than a saving of training time can be read. |
| **no difference shown** | With k labels no gain over training from scratch at the same rate is shown. If the first test's unequal difference, made again here, reads up at this k: the gain that the first test read at this k is not found at equal rates. |
| **it depends on the rate** | Both numbers are given, the rate at which the set is above scratch is named, and the column CHOSEN ON THE k IMAGES is given beside them. Not "helps". |
| **it depends on the training** | Not settled: two trainings of the same set read differently; both numbers. |
| **costs** | With k labels S is a worse start than training from scratch at the same rate. |

- **The first test's few-label gains on OCTA-500** (k = 1 and k = 5) are said to HOLD AT EQUAL RATES for a set at a k only where the set helps at that k; to hold "at one rate only" where it depends on the rate; and otherwise not to be found at equal rates. The same for the earlier simulator, the yardstick.
- **Is a set of the project a better start than the earlier simulator, or than random curves?** By the statement of section 4.5 for the pair, per k, and carried or not over k. "Not shown" where nothing reads. A lead over `kreitner` that is not also a lead over `kreitnerstroke` (if group c was run) is said to be no more than a lead of the label rule.
- **The yardsticks** stand beside every answer: random curves against scratch, the earlier simulator against scratch, and what the rate does to scratch by itself.
- **The rate.** If scratch at 0.0003 minus scratch at 0.002 reads down at a k, the first test's unequal difference at that k is said to hold a rate effect of that size (the two parts of section 4.2 are printed).
- **Group d** answers, for ROSE-1 superficial and Giarratano at k = 5 and (slow rate) at k = 1, whether what the second experiment's check wrote from two experiments ("at equal rates no start differs from scratch by a point at twenty labels"; "on Giarratano with one label the low rate protects what a pre-trained network knows") has a counterpart at five labels and with scratch at the low rate; by the same statements, each marked one training, and ‡ where it applies.

## 6. What this experiment cannot show

- **Three draws.** They show a direction, not a size. At k = 20 the draws share images (20 of 25 on ROSE-1, 20 of 21 regions on Giarratano; on OCTA-500 20 of 140, with a few shared), and all are scored on the same validation images.
- **Ten validation images** on OCTA-500 (five on ROSE-1, nine regions on Giarratano). The range without one image is given; what other images would do is not known.
- **One small network** (118,305 parameters), for which pre-training may have little to give; a larger network is another experiment.
- **Designed after two experiments were seen**, on the same validation images, draws and starts: a third look, not a replication. The starts were chosen from zero-label tables of the development parts, which contain the validation parts; the rate 0.0003 was chosen on the validation parts of Giarratano and OCTA-500 with the earlier simulator's network (draw 0, k = 1 and 5: on those cells the earlier simulator has the rate that suited it).
- **Two rates, 0.0003 and 0.002.** No rate between them, no rate tuned per arm, no layer-wise rates, no other number of steps. "At equal rates" means at these two.
- **Two trainings of a set, not more**: what they lie apart is one difference per set, rate and k. On ROSE-1 superficial and Giarratano one training per set.
- **One null set, one earlier simulator** (with its authors' labels, and once with stroke labels, one training).
- **The validation parts of ROSE-1 and Giarratano are not clean for the project's pictures** (‡; section 2.4). OCTA-500's is; its copy is provisional and about a fifth of its eyes are diseased (protocol, section 11).
- **Not the test parts.** Whatever this shows is to be confirmed once, on the test parts, with rules fixed first.

## 7. What was known, and what was run, before this text was fixed

- Known: everything in section 1; the last columns of the tables in sections 2.3 and 2.4 (from the development records of the saved networks and the first test's plan block).
- Run by this stage before the text was fixed: nothing that loads PyTorch. NO TRAINING of any kind, no timing run, no pilot, no reading of a network. Scripts without PyTorch: a listing of the first test's OCTA-500 records and of the development records (numbers named in section 1), the patches that make this folder's copies of the code, this file's generator, and `fe_tests.py guards` (the guards against planted paths and planted samples; no picture of a test part is opened by it).
- Run after the text was fixed and before the blocks: `fe_tests.py guards plan` again under the fixed text; then, by the queue, the planted tests that load PyTorch (`fe_tests_torch.py`: refusals before any training; the saved networks of the second trainings load and are not the first), the three planted cells (trainings with the first test's constants, which are cells of blocks a1 and a5) and their comparison with the first test's records.

## 8. The plan block

The queue (`code/fd_queue.py`), the function that runs a cell (`code/fd_core.py`) and the table maker (`code/fe_tables.py`) take the jobs, their order and every number below from this block and from nowhere else. Start of the queue:

    cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_equal/build
    setsid nohup /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python -I -B code/fd_queue.py >> logs/queue.out 2>&1 < /dev/null &

(`--dry-run` lists the jobs; a file `STOP` in the folder ends the queue after its running job, `PAUSE` holds it; started again it goes on from its records.)

<!-- PLAN-JSON-BEGIN -->
```json
{
 "first_addendum_sha256": "83fdcc91976573661a42b2820d7e011448468e20cfe5a6aaf0f288628fb4c20b",
 "second_addendum_sha256": "0df52a6dc423f4b83f8d86eceacc6ae8dd3231bbbc20908c554cf5177daf6794",
 "tests": [
  "octa500_3m",
  "rose1_svc",
  "giarratano"
 ],
 "inits": {
  "octa500_3m": [
   "scratch",
   "nullcurves",
   "nullcurves_t2",
   "kreitner",
   "kreitner_t2",
   "g1lumen_units_inner",
   "g1lumen_units_inner_t2",
   "g1_units_inner",
   "g1_units_inner_t2",
   "kreitnerstroke"
  ],
  "rose1_svc": [
   "scratch",
   "nullcurves",
   "kreitner",
   "g1s_units_svc",
   "r2_units_all_svc"
  ],
  "giarratano": [
   "scratch",
   "nullcurves",
   "kreitner",
   "g1_units_svc",
   "g1_sprouts_svc"
  ]
 },
 "starts": {
  "octa500_3m": {
   "nullcurves": {
    "tag": "nullcurves",
    "seed": 0,
    "training": 1,
    "set": "nullcurves",
    "sha256": "c9d013eb79b65d70d31870cdb7c5375c695b4b60908d500490a11e5379acf951",
    "zero_threshold": 0.45
   },
   "nullcurves_t2": {
    "tag": "nullcurves",
    "seed": 1,
    "training": 2,
    "set": "nullcurves",
    "sha256": "7a794b8c4a77cb64ca06eb80c1d55187fc339eb4b5f62d7a63c92deee373e627",
    "zero_threshold": 0.45
   },
   "kreitner": {
    "tag": "kreitner",
    "seed": 0,
    "training": 1,
    "set": "kreitner",
    "sha256": "bbee08153cc599e06f2f4fb481c07502943495d827d9b9eb1dd9e6102deda779",
    "zero_threshold": 0.55
   },
   "kreitner_t2": {
    "tag": "kreitner",
    "seed": 1,
    "training": 2,
    "set": "kreitner",
    "sha256": "c7a8f0d2349a744220be66290e90862da156dab6ca1ea8659e5ac613722e1436",
    "zero_threshold": 0.55
   },
   "g1lumen_units_inner": {
    "tag": "g1lumen_units_inner",
    "seed": 0,
    "training": 1,
    "set": "g1lumen_units_inner",
    "sha256": "075030e3ea086faded46c62d74ad0e72cfe029015bd4bd6b59525c6f10e1b814",
    "zero_threshold": 0.5
   },
   "g1lumen_units_inner_t2": {
    "tag": "g1lumen_units_inner",
    "seed": 1,
    "training": 2,
    "set": "g1lumen_units_inner",
    "sha256": "5b044dc86a345d789efd2b8405a373933dbaae16f277b26361614ead960fee8f",
    "zero_threshold": 0.5
   },
   "g1_units_inner": {
    "tag": "g1_units_inner",
    "seed": 0,
    "training": 1,
    "set": "g1_units_inner",
    "sha256": "dc58d48f3b786beef650c939a9df424261545feaf345c0d361c1e46ef6105a3d",
    "zero_threshold": 0.15
   },
   "g1_units_inner_t2": {
    "tag": "g1_units_inner",
    "seed": 1,
    "training": 2,
    "set": "g1_units_inner",
    "sha256": "db79eebef87f65fa327aeec54194088e0fcce016f7f54a39abacffe33c291e78",
    "zero_threshold": 0.15
   },
   "kreitnerstroke": {
    "tag": "kreitnerstroke",
    "seed": 0,
    "training": 1,
    "set": "kreitnerstroke",
    "sha256": "c7ec57af93e576cc35b84cc0501ae565e586cc5977e0e4922ee75388050bda99",
    "zero_threshold": 0.5
   }
  },
  "rose1_svc": {
   "nullcurves": {
    "tag": "nullcurves",
    "seed": 0,
    "training": 1,
    "set": "nullcurves",
    "sha256": "5d0798d5749d31e9707bef1ea1d2c696d33a962583c74ded3cfc99c8afc49b91",
    "zero_threshold": 0.45
   },
   "kreitner": {
    "tag": "kreitner",
    "seed": 0,
    "training": 1,
    "set": "kreitner",
    "sha256": "f33a3cf0aa28520fe8afc4ba429f474794912e4b4f967da2c945cd454c3f2ef2",
    "zero_threshold": 0.5
   },
   "g1s_units_svc": {
    "tag": "g1s_units_svc",
    "seed": 0,
    "training": 1,
    "set": "g1s_units_svc",
    "sha256": "b9ca6fc28041ce341e81eb0bfdf67d715aa314aecfa09ac4f38439472b2812ae",
    "zero_threshold": 0.25
   },
   "r2_units_all_svc": {
    "tag": "r2_units_all_svc",
    "seed": 0,
    "training": 1,
    "set": "r2_units_all_svc",
    "sha256": "83f86562702f69a99995f6619bdf5fb017f498dec7250d76038540b2f7ae1192",
    "zero_threshold": 0.45
   }
  },
  "giarratano": {
   "nullcurves": {
    "tag": "nullcurves",
    "seed": 0,
    "training": 1,
    "set": "nullcurves",
    "sha256": "3347c19bf25df8e19be9925b69cdfc51fa686811d0a0f2b6b74a03b419c83096",
    "zero_threshold": 0.5
   },
   "kreitner": {
    "tag": "kreitner",
    "seed": 0,
    "training": 1,
    "set": "kreitner",
    "sha256": "3154280e8766be76cae61d7d133584790a1486187f0af1337b28ced65c5755e6",
    "zero_threshold": 0.5
   },
   "g1_units_svc": {
    "tag": "g1_units_svc",
    "seed": 0,
    "training": 1,
    "set": "g1_units_svc",
    "sha256": "4bea00e1f81602d764bdc48ad7ef83883ad8bd5240cd6cc1b9bc0048d25dee1b",
    "zero_threshold": 0.2
   },
   "g1_sprouts_svc": {
    "tag": "g1_sprouts_svc",
    "seed": 0,
    "training": 1,
    "set": "g1_sprouts_svc",
    "sha256": "c476b58c25dafd36c19dae5cca79eb09007c0eb4503b0d930e3735efabd5f771",
    "zero_threshold": 0.3
   }
  }
 },
 "sets": {
  "octa500_3m": {
   "nullcurves": [
    "nullcurves",
    "nullcurves_t2"
   ],
   "kreitner": [
    "kreitner",
    "kreitner_t2"
   ],
   "g1lumen_units_inner": [
    "g1lumen_units_inner",
    "g1lumen_units_inner_t2"
   ],
   "g1_units_inner": [
    "g1_units_inner",
    "g1_units_inner_t2"
   ],
   "kreitnerstroke": [
    "kreitnerstroke"
   ]
  },
  "rose1_svc": {
   "nullcurves": [
    "nullcurves"
   ],
   "kreitner": [
    "kreitner"
   ],
   "g1s_units_svc": [
    "g1s_units_svc"
   ],
   "r2_units_all_svc": [
    "r2_units_all_svc"
   ]
  },
  "giarratano": {
   "nullcurves": [
    "nullcurves"
   ],
   "kreitner": [
    "kreitner"
   ],
   "g1_units_svc": [
    "g1_units_svc"
   ],
   "g1_sprouts_svc": [
    "g1_sprouts_svc"
   ]
  }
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
 "variants": {
  "fast": {
   "what": "every arm at 0.002, the harness's rate of training from scratch",
   "steps_factor": 1,
   "lr_scratch": 0.002,
   "lr_pretrained": 0.002
  },
  "slow": {
   "what": "every arm at 0.0003, the harness's rate of training further",
   "steps_factor": 1,
   "lr_scratch": 0.0003,
   "lr_pretrained": 0.0003
  }
 },
 "blocks": [
  {
   "name": "z: OCTA-500, readings before any label",
   "group": "a",
   "kind": "zero",
   "test": "octa500_3m",
   "inits": [
    "nullcurves",
    "nullcurves_t2",
    "kreitner",
    "kreitner_t2",
    "g1lumen_units_inner",
    "g1lumen_units_inner_t2",
    "g1_units_inner",
    "g1_units_inner_t2",
    "kreitnerstroke"
   ]
  },
  {
   "name": "a1: OCTA-500 k=1, scratch and the first training of four starts, both rates",
   "group": "a",
   "test": "octa500_3m",
   "k": 1,
   "cells": [
    [
     "fast",
     "scratch"
    ],
    [
     "slow",
     "scratch"
    ],
    [
     "fast",
     "nullcurves"
    ],
    [
     "slow",
     "nullcurves"
    ],
    [
     "fast",
     "kreitner"
    ],
    [
     "slow",
     "kreitner"
    ],
    [
     "fast",
     "g1lumen_units_inner"
    ],
    [
     "slow",
     "g1lumen_units_inner"
    ],
    [
     "fast",
     "g1_units_inner"
    ],
    [
     "slow",
     "g1_units_inner"
    ]
   ]
  },
  {
   "name": "a5: OCTA-500 k=5, scratch and the first training of four starts, both rates",
   "group": "a",
   "test": "octa500_3m",
   "k": 5,
   "cells": [
    [
     "fast",
     "scratch"
    ],
    [
     "slow",
     "scratch"
    ],
    [
     "fast",
     "nullcurves"
    ],
    [
     "slow",
     "nullcurves"
    ],
    [
     "fast",
     "kreitner"
    ],
    [
     "slow",
     "kreitner"
    ],
    [
     "fast",
     "g1lumen_units_inner"
    ],
    [
     "slow",
     "g1lumen_units_inner"
    ],
    [
     "fast",
     "g1_units_inner"
    ],
    [
     "slow",
     "g1_units_inner"
    ]
   ]
  },
  {
   "name": "a20: OCTA-500 k=20, scratch and the first training of four starts, both rates",
   "group": "a",
   "test": "octa500_3m",
   "k": 20,
   "cells": [
    [
     "fast",
     "scratch"
    ],
    [
     "slow",
     "scratch"
    ],
    [
     "fast",
     "nullcurves"
    ],
    [
     "slow",
     "nullcurves"
    ],
    [
     "fast",
     "kreitner"
    ],
    [
     "slow",
     "kreitner"
    ],
    [
     "fast",
     "g1lumen_units_inner"
    ],
    [
     "slow",
     "g1lumen_units_inner"
    ],
    [
     "fast",
     "g1_units_inner"
    ],
    [
     "slow",
     "g1_units_inner"
    ]
   ]
  },
  {
   "name": "b1: OCTA-500 k=1, the second training of four starts, both rates",
   "group": "b",
   "test": "octa500_3m",
   "k": 1,
   "cells": [
    [
     "fast",
     "nullcurves_t2"
    ],
    [
     "slow",
     "nullcurves_t2"
    ],
    [
     "fast",
     "kreitner_t2"
    ],
    [
     "slow",
     "kreitner_t2"
    ],
    [
     "fast",
     "g1lumen_units_inner_t2"
    ],
    [
     "slow",
     "g1lumen_units_inner_t2"
    ],
    [
     "fast",
     "g1_units_inner_t2"
    ],
    [
     "slow",
     "g1_units_inner_t2"
    ]
   ]
  },
  {
   "name": "b5: OCTA-500 k=5, the second training of four starts, both rates",
   "group": "b",
   "test": "octa500_3m",
   "k": 5,
   "cells": [
    [
     "fast",
     "nullcurves_t2"
    ],
    [
     "slow",
     "nullcurves_t2"
    ],
    [
     "fast",
     "kreitner_t2"
    ],
    [
     "slow",
     "kreitner_t2"
    ],
    [
     "fast",
     "g1lumen_units_inner_t2"
    ],
    [
     "slow",
     "g1lumen_units_inner_t2"
    ],
    [
     "fast",
     "g1_units_inner_t2"
    ],
    [
     "slow",
     "g1_units_inner_t2"
    ]
   ]
  },
  {
   "name": "b20: OCTA-500 k=20, the second training of four starts, both rates",
   "group": "b",
   "test": "octa500_3m",
   "k": 20,
   "cells": [
    [
     "fast",
     "nullcurves_t2"
    ],
    [
     "slow",
     "nullcurves_t2"
    ],
    [
     "fast",
     "kreitner_t2"
    ],
    [
     "slow",
     "kreitner_t2"
    ],
    [
     "fast",
     "g1lumen_units_inner_t2"
    ],
    [
     "slow",
     "g1lumen_units_inner_t2"
    ],
    [
     "fast",
     "g1_units_inner_t2"
    ],
    [
     "slow",
     "g1_units_inner_t2"
    ]
   ]
  },
  {
   "name": "c1: OCTA-500 k=1, the stroke-label arm, both rates",
   "group": "c",
   "test": "octa500_3m",
   "k": 1,
   "cells": [
    [
     "fast",
     "kreitnerstroke"
    ],
    [
     "slow",
     "kreitnerstroke"
    ]
   ]
  },
  {
   "name": "c5: OCTA-500 k=5, the stroke-label arm, both rates",
   "group": "c",
   "test": "octa500_3m",
   "k": 5,
   "cells": [
    [
     "fast",
     "kreitnerstroke"
    ],
    [
     "slow",
     "kreitnerstroke"
    ]
   ]
  },
  {
   "name": "c20: OCTA-500 k=20, the stroke-label arm, both rates",
   "group": "c",
   "test": "octa500_3m",
   "k": 20,
   "cells": [
    [
     "fast",
     "kreitnerstroke"
    ],
    [
     "slow",
     "kreitnerstroke"
    ]
   ]
  },
  {
   "name": "dz rose1_svc: readings before any label",
   "group": "d",
   "kind": "zero",
   "test": "rose1_svc",
   "inits": [
    "nullcurves",
    "kreitner",
    "g1s_units_svc",
    "r2_units_all_svc"
   ]
  },
  {
   "name": "d5 rose1_svc: k=5, scratch and four starts, both rates",
   "group": "d",
   "test": "rose1_svc",
   "k": 5,
   "cells": [
    [
     "fast",
     "scratch"
    ],
    [
     "slow",
     "scratch"
    ],
    [
     "fast",
     "nullcurves"
    ],
    [
     "slow",
     "nullcurves"
    ],
    [
     "fast",
     "kreitner"
    ],
    [
     "slow",
     "kreitner"
    ],
    [
     "fast",
     "g1s_units_svc"
    ],
    [
     "slow",
     "g1s_units_svc"
    ],
    [
     "fast",
     "r2_units_all_svc"
    ],
    [
     "slow",
     "r2_units_all_svc"
    ]
   ]
  },
  {
   "name": "dz giarratano: readings before any label",
   "group": "d",
   "kind": "zero",
   "test": "giarratano",
   "inits": [
    "nullcurves",
    "kreitner",
    "g1_units_svc",
    "g1_sprouts_svc"
   ]
  },
  {
   "name": "d5 giarratano: k=5, scratch and four starts, both rates",
   "group": "d",
   "test": "giarratano",
   "k": 5,
   "cells": [
    [
     "fast",
     "scratch"
    ],
    [
     "slow",
     "scratch"
    ],
    [
     "fast",
     "nullcurves"
    ],
    [
     "slow",
     "nullcurves"
    ],
    [
     "fast",
     "kreitner"
    ],
    [
     "slow",
     "kreitner"
    ],
    [
     "fast",
     "g1_units_svc"
    ],
    [
     "slow",
     "g1_units_svc"
    ],
    [
     "fast",
     "g1_sprouts_svc"
    ],
    [
     "slow",
     "g1_sprouts_svc"
    ]
   ]
  },
  {
   "name": "d1s rose1_svc: k=1, scratch at 0.0003",
   "group": "d",
   "test": "rose1_svc",
   "k": 1,
   "cells": [
    [
     "slow",
     "scratch"
    ]
   ]
  },
  {
   "name": "d1s giarratano: k=1, scratch at 0.0003",
   "group": "d",
   "test": "giarratano",
   "k": 1,
   "cells": [
    [
     "slow",
     "scratch"
    ]
   ]
  },
  {
   "name": "d1p rose1_svc: k=1, four starts at 0.0003",
   "group": "d",
   "test": "rose1_svc",
   "k": 1,
   "cells": [
    [
     "slow",
     "nullcurves"
    ],
    [
     "slow",
     "kreitner"
    ],
    [
     "slow",
     "g1s_units_svc"
    ],
    [
     "slow",
     "r2_units_all_svc"
    ]
   ]
  },
  {
   "name": "d1p giarratano: k=1, four starts at 0.0003",
   "group": "d",
   "test": "giarratano",
   "k": 1,
   "cells": [
    [
     "slow",
     "nullcurves"
    ],
    [
     "slow",
     "kreitner"
    ],
    [
     "slow",
     "g1_units_svc"
    ],
    [
     "slow",
     "g1_sprouts_svc"
    ]
   ]
  }
 ],
 "planted": [
  [
   "fast",
   "octa500_3m",
   1,
   0,
   "scratch"
  ],
  [
   "slow",
   "octa500_3m",
   1,
   0,
   "g1lumen_units_inner"
  ],
  [
   "slow",
   "octa500_3m",
   5,
   1,
   "kreitner"
  ]
 ],
 "primary": {
  "octa500_3m": "dice",
  "rose1_svc": "dice",
  "giarratano": "dice"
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
  "rose1_svc": [
   "train_26",
   "train_27",
   "train_28",
   "train_29",
   "train_30"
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
  ]
 },
 "draw_ids": {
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
  }
 },
 "floors": {
  "octa500_3m": 0.01,
  "rose1_svc": 0.01,
  "giarratano": 0.01
 },
 "pair_floors": {},
 "well_above": {
  "octa500_3m": 0.04,
  "rose1_svc": 0.04,
  "giarratano": 0.04
 },
 "chance_of_a_cell": 0.211,
 "budget_minutes": 180,
 "planned_seconds": {
  "0": 20,
  "1": 27,
  "5": 32,
  "20": 52
 },
 "project_sets": {
  "octa500_3m": [
   "g1lumen_units_inner",
   "g1_units_inner"
  ],
  "rose1_svc": [
   "g1s_units_svc",
   "r2_units_all_svc"
  ],
  "giarratano": [
   "g1_units_svc",
   "g1_sprouts_svc"
  ]
 },
 "yardsticks": [
  "nullcurves",
  "kreitner"
 ],
 "not_clean_for_the_projects_pictures": [
  "rose1_svc",
  "giarratano"
 ],
 "set_pairs": {
  "octa500_3m": [
   [
    "g1lumen_units_inner",
    "kreitner"
   ],
   [
    "g1_units_inner",
    "kreitner"
   ],
   [
    "g1lumen_units_inner",
    "nullcurves"
   ],
   [
    "g1_units_inner",
    "nullcurves"
   ],
   [
    "g1lumen_units_inner",
    "g1_units_inner"
   ],
   [
    "kreitner",
    "nullcurves"
   ],
   [
    "kreitnerstroke",
    "kreitner"
   ],
   [
    "g1lumen_units_inner",
    "kreitnerstroke"
   ],
   [
    "g1_units_inner",
    "kreitnerstroke"
   ]
  ],
  "rose1_svc": [
   [
    "g1s_units_svc",
    "kreitner"
   ],
   [
    "r2_units_all_svc",
    "kreitner"
   ],
   [
    "g1s_units_svc",
    "nullcurves"
   ],
   [
    "r2_units_all_svc",
    "nullcurves"
   ],
   [
    "g1s_units_svc",
    "r2_units_all_svc"
   ],
   [
    "kreitner",
    "nullcurves"
   ]
  ],
  "giarratano": [
   [
    "g1_units_svc",
    "kreitner"
   ],
   [
    "g1_sprouts_svc",
    "kreitner"
   ],
   [
    "g1_units_svc",
    "nullcurves"
   ],
   [
    "g1_sprouts_svc",
    "nullcurves"
   ],
   [
    "g1_units_svc",
    "g1_sprouts_svc"
   ],
   [
    "kreitner",
    "nullcurves"
   ]
  ]
 }
}
```
<!-- PLAN-JSON-END -->
