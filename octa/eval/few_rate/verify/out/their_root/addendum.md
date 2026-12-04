# Second addendum to the protocol: the few-label test with the slower fine-tuning taken out

Fixed on 04 December 2026, 04:50 UTC, before the first training of this experiment. The SHA-256 of this file is taken by the queue when it starts and written into every record; a record made under another text is refused, not pooled. Above this text stand `eval/protocol.md` and the first addendum, `eval/few_dev/addendum.md` (SHA-256 `83fdcc91976573661a42b2820d7e011448468e20cfe5a6aaf0f288628fb4c20b`); where this text differs from them it is said here. Code: `eval/few_rate/build/code/` (`fd_*.py` are copies of the first test's modules, `fr_*.py` are new; they import the harness in `eval/code/` and change no file of it or of the first test). Records: `eval/few_rate/build/runs/`. Tables: `eval/few_rate/build/results.md`. Log: `eval/few_rate/build/log.md`.

## 1. What is asked, and what had been seen when this was written

The first few-label test (`eval/few_dev/`, 196 records, ended 04:33 UTC on 4 December) stands as it is, with its tables. THIS IS A SECOND EXPERIMENT with rules of its own. Its records are never pooled with the first test's, and its tables stand beside them.

**It was designed after the first test's numbers were seen.** What was seen, by whom and when:

- By the coordinator, at about 04:22 UTC on 4 December: the first test's tables (of 04:10 to 04:18, 166 to 184 of 196 records) and the records of ROSE-1 superficial at k = 20. From them the SUSPICION that this experiment tests: the protocol trains from scratch at a learning rate of 0.002 and continues a pre-trained network at 0.0003 for the same number of steps; at k = 20 on ROSE-1 superficial the pre-trained runs end at a higher training loss than the runs from scratch (0.52 to 0.56 against 0.51 to 0.53) and score lower on the very images they trained on (0.764 to 0.784 against 0.781 to 0.788), in the order in which they score on the validation part. Nobody had checked it.
- By the builder of this experiment, between 04:22 and 04:45 UTC: the first addendum, the first test's log and code, ALL its records (196 of 196 from 04:33) and its final tables (written 04:39). Everything in section 2 was computed from those records before anything here was designed.
- Known from the protocol (section 7): the rate 0.0003 was chosen on validation parts with the earlier simulator's network, draw 0, k = 1 and 5: on Giarratano at k = 1 a rate of 0.001 lost what 0.0003 kept (0.715 against 0.787; 0.817 at 0.0001), on OCTA-500 it won (0.890 against 0.885). No rate was ever tried at k = 20.

So the question, the variants, the cells and the cut of this experiment were chosen knowing in which cells the first test's pre-trained runs ended below scratch, and that they fit their own training images worse there. The validation images, the draws and the starts are the first test's: what this experiment finds is a second look at the same images with one thing changed, not an independent replication.

**The question.** How much of "pre-training does not help once twenty real labels are there, and hurts on ROSE-1 superficial" is the slower fine-tuning of the protocol, and what remains when it is taken out?

## 2. The diagnosis, from the records of the first test alone

`diagnosis.md` (written by `code/fr_diagnosis.py` from the 180 training records; no training, no picture read). In short:

In how many of the four pre-trained starts does each part of the suspicion hold in EVERY draw (the difference to the run from scratch on the same draw: same images, same seed, same windows)?

| test | k | end loss HIGHER than from scratch | score on the trained images LOWER | validation score LOWER | all three | validation score HIGHER | rank agreement of the five runs of a draw, trained images against validation part |
|---|---|---|---|---|---|---|---|
| Giarratano | 1 | 4 of 4 | 1 of 4 | 0 of 4 | 0 of 4 | 3 of 4 | -0.33 |
| Giarratano | 5 | 3 of 4 | 4 of 4 | 0 of 4 | 0 of 4 | 0 of 4 | +0.03 |
| Giarratano | 20 | 1 of 4 | 4 of 4 | 4 of 4 | 1 of 4 | 0 of 4 | +0.93 |
| OCTA-500 3 mm | 1 | 0 of 4 | 1 of 4 | 0 of 4 | 0 of 4 | 3 of 4 | +0.67 |
| OCTA-500 3 mm | 5 | 0 of 4 | 0 of 4 | 0 of 4 | 0 of 4 | 3 of 4 | +0.87 |
| OCTA-500 3 mm | 20 | 1 of 4 | 2 of 4 | 2 of 4 | 1 of 4 | 1 of 4 | +0.90 |
| ROSE-1 superficial | 1 | 1 of 4 | 4 of 4 | 3 of 4 | 1 of 4 | 0 of 4 | +0.93 |
| ROSE-1 superficial | 5 | 3 of 4 | 4 of 4 | 4 of 4 | 3 of 4 | 0 of 4 | +0.97 |
| ROSE-1 superficial | 20 | 4 of 4 | 4 of 4 | 4 of 4 | 4 of 4 | 0 of 4 | +1.00 |
| ROSE-1 deep | 1 | 0 of 4 | 0 of 4 | 0 of 4 | 0 of 4 | 2 of 4 | +0.67 |
| ROSE-1 deep | 5 | 0 of 4 | 0 of 4 | 0 of 4 | 0 of 4 | 3 of 4 | +0.70 |
| ROSE-1 deep | 20 | 0 of 4 | 0 of 4 | 0 of 4 | 0 of 4 | 4 of 4 | +0.93 |

ROSE-1 superficial, k = 20 (Dice; draw 0 / 1 / 2; the last three columns are the mean differences to scratch):

| start | rate | loss at the end (mean of the last 50 steps) | score on the 20 trained images | validation score | loss | trained | validation |
|---|---|---|---|---|---|---|---|
| from scratch | 0.002 | 0.533 / 0.529 / 0.510 | 0.783 / 0.781 / 0.788 | 0.761 / 0.762 / 0.761 |  | | |
| `nullcurves` | 0.0003 | 0.548 / 0.544 / 0.529 | 0.775 / 0.771 / 0.779 | 0.749 / 0.750 / 0.750 | +0.016 | -0.009 | -0.012 |
| `kreitner` | 0.0003 | 0.535 / 0.533 / 0.518 | 0.780 / 0.776 / 0.784 | 0.756 / 0.755 / 0.756 | +0.005 | -0.004 | -0.006 |
| `g1s_units_svc` ‡ | 0.0003 | 0.557 / 0.553 / 0.539 | 0.768 / 0.764 / 0.771 | 0.743 / 0.744 / 0.743 | +0.026 | -0.016 | -0.018 |
| `r2_units_all_svc` ‡ | 0.0003 | 0.542 / 0.539 / 0.524 | 0.775 / 0.771 / 0.779 | 0.754 / 0.753 / 0.753 | +0.011 | -0.008 | -0.008 |

Giarratano, k = 20:

| start | rate | loss at the end | score on the 20 trained regions | validation score | loss | trained | validation |
|---|---|---|---|---|---|---|---|
| from scratch | 0.002 | 0.389 / 0.394 / 0.406 | 0.894 / 0.895 / 0.894 | 0.882 / 0.886 / 0.885 |  | | |
| `nullcurves` | 0.0003 | 0.400 / 0.407 / 0.411 | 0.890 / 0.890 / 0.889 | 0.879 / 0.879 / 0.878 | +0.009 | -0.004 | -0.006 |
| `kreitner` | 0.0003 | 0.390 / 0.399 / 0.401 | 0.892 / 0.893 / 0.892 | 0.878 / 0.880 / 0.878 | -0.000 | -0.002 | -0.006 |
| `g1_units_svc` ‡ | 0.0003 | 0.390 / 0.400 / 0.400 | 0.886 / 0.887 / 0.884 | 0.876 / 0.877 / 0.875 | -0.000 | -0.009 | -0.009 |
| `g1_sprouts_svc` ‡ | 0.0003 | 0.389 / 0.397 / 0.400 | 0.893 / 0.893 / 0.893 | 0.880 / 0.882 / 0.880 | -0.001 | -0.001 | -0.004 |

- **Where the suspicion holds.** On ROSE-1 superficial at k = 20 in all four starts and all three draws, with the order of the five runs on their training images equal to their order on the validation part in every draw; the deficit on the trained images is 0.7 to 1.0 of the deficit on the validation part (the pre-trained runs do not generalise worse, they FIT worse). At k = 5 in three of four starts, at k = 1 in the scores (all four lower on the trained image, three lower on the validation part) but not in the end loss. On Giarratano at k = 20 weakly: all four starts are lower on their trained regions and on the validation part in every draw, by 0.1 to 0.9 points, with a level end loss for three of four. On OCTA-500 at k = 20 for the null set only.
- **Where it does not.** On Giarratano and OCTA-500 at k = 1 and 5 the pre-trained runs score HIGHER on the validation part (on Giarratano at k = 1 with a HIGHER end loss in every draw: there the slow rate protects what the start knows; the protocol chose 0.0003 on such cells). On ROSE-1 deep the runs from scratch are the ones that fail (they mark 5 to 19 % of the pixels where 3 % are labelled) and every pre-trained start ends at a lower or level loss.
- **The loss curve.** The records of the first test hold no curve (`curve` is empty in all of them): whether the loss was still falling over the last fifth of the steps cannot be read from them. From the schedule: in the last fifth the rate falls from 11.4% of its peak to 1 %, and that fifth holds 1.8% of the summed rate of a run. Every run is flat at its end by the schedule, converged or not. The records of THIS experiment keep the loss of every step.
- **A signature is not a cause.** A start that sits where a rate of 0.0003 cannot leave it would give the same table. That is what the variants are for.

**What differs between the two kinds of run.** In the code (`train.fit`, `experiments.few_labels`, `fd_core.few_labels_dev`) a run from a saved network and a run from scratch differ in their starting weights and in ONE number, the peak learning rate. Everything else is the same call: AdamW with weight decay 1e-4, 5 % linear warm-up, cosine decay to 1 % of the peak, the same number of steps, batch 4, windows of 64 px, and the same NumPy generator (seed 100 + draw), so the SAME windows and the same augmentation for every start of a draw. The network has group normalisation and no dropout: no running statistics come with a saved network and nothing else of the random state enters a step. Two things follow from the rate and are not settings of their own: AdamW's weight decay is decoupled (the shrink of a step is rate x 1e-4 x weight: 6.7 times less for a pre-trained run, and negligible for both), and the schedule is relative (the summed rate of a run is 0.506 x peak x steps for both kinds, so 6.7 times smaller for a pre-trained run). No schedule, warm-up, weight decay or augmentation is varied here, because none is set differently between the two kinds of run.

## 3. What is drawn, trained and scored

### 3.1 Unchanged from the first test

Tests, scored images and score: ROSE-1 superficial (5 validation images, train_26 to train_30, Dice) and Giarratano (9 validation regions, 22 to 30, Dice), the validation parts alone and all of them. The TEST parts (Giarratano regions 31 to 55, the ROSE-1 test folders, OCTA-500 eyes 10451 to 10500) are not opened, read, listed or scored by anything here; the guards are the first test's file `fd_guards.py`, unchanged (same SHA-256). The starts are the first test's: from scratch, the null set `nullcurves`, the earlier simulator `kreitner` (Kreitner et al. 2024), and the two sets of the project per test (`g1s_units_svc` and `r2_units_all_svc` on ROSE-1 superficial; `g1_units_svc` and `g1_sprouts_svc` on Giarratano); each is the saved network of seed 0 of its tag, named below by its SHA-256, and a run refuses any other file:

| test | start | SHA-256 of the saved network |
|---|---|---|
| ROSE-1 superficial | `nullcurves` | `5d0798d5749d31e9707bef1ea1d2c696d33a962583c74ded3cfc99c8afc49b91` |
| ROSE-1 superficial | `kreitner` | `f33a3cf0aa28520fe8afc4ba429f474794912e4b4f967da2c945cd454c3f2ef2` |
| ROSE-1 superficial | `g1s_units_svc` | `b9ca6fc28041ce341e81eb0bfdf67d715aa314aecfa09ac4f38439472b2812ae` |
| ROSE-1 superficial | `r2_units_all_svc` | `83f86562702f69a99995f6619bdf5fb017f498dec7250d76038540b2f7ae1192` |
| Giarratano | `nullcurves` | `3347c19bf25df8e19be9925b69cdfc51fa686811d0a0f2b6b74a03b419c83096` |
| Giarratano | `kreitner` | `3154280e8766be76cae61d7d133584790a1486187f0af1337b28ced65c5755e6` |
| Giarratano | `g1_units_svc` | `4bea00e1f81602d764bdc48ad7ef83883ad8bd5240cd6cc1b9bc0048d25dee1b` |
| Giarratano | `g1_sprouts_svc` | `c476b58c25dafd36c19dae5cca79eb09007c0eb4503b0d930e3735efabd5f771` |

The k images are the first test's draws 0, 1 and 2 (`datasets.few_label_draw`; the identifiers are in the plan block), the seed is 100 + draw. The small U-Net of the harness (118,305 parameters), batch 4, windows of 64 px, one thread; augmentation, loss, optimiser, weight decay and the shape of the schedule as protocol section 4; a fixed number of steps, the last weights, no early stopping, no model selection. The threshold of a run comes from its k training images on the harness's grid (0.05 to 0.95); every record also holds the reading with the wider grid (0.002 to 0.998) and the check of the network's output for a ceiling, as in the first test. The networks that are trained are never written to disk.

### 3.2 The variants

| variant | from scratch | from a saved network | steps (k = 1 / 20) | summed rate of the saved network's run, as a share of the first test's run from scratch | what it is for |
|---|---|---|---|---|---|
| `base` | 0.002 | 0.0003 | 500 / 1,000 | 0.15 | The first test's own constants, made again under this addendum: the 12 runs from scratch that RATE and SLOW are held against, and three planted cells. Each must be the first test's record again, number for number (section 5.1). |
| `rate` (RATE) | (the `base` run) | **0.002** | 500 / 1,000 | 1.00 | The rate difference is taken out by raising the start's rate to that of training from scratch; everything else as the first test. |
| `long` (LONG) | 0.002 | 0.0003 | **2,000 / 4,000** | 0.60 | The shortage of steps is taken out and the gentle rate kept: four times the steps for the saved network, AND for training from scratch beside it (else the comparison is unfair the other way). The warm-up (5 %) and the cosine decay stretch with the run. |
| `slow` (SLOW, a control) | **0.0003** | (none) | 500 / 1,000 | (from scratch: 0.15) | What the rate does by itself: the first test's run from scratch at the rate that the first test gave a saved network. |

RATE and LONG are two ways of taking the handicap out, so that the answer does not hang on one choice. Neither is a tuned rate: RATE may overshoot (a high rate can wipe out what the start knew, as 0.001 did on Giarratano at k = 1 in the protocol's pilot), and LONG may fall short (its saved network still moves at 0.0003, with 0.60 of the summed rate of the first test's run from scratch and 0.15 of that of the LONG run from scratch beside it).

## 4. The cells, the cut, the order and the cost

**The whole plan** that the task names (four tests, k = 1, 5 and 20, three draws, four pre-trained starts under RATE and under LONG, from scratch under LONG, SLOW and `base`) is 396 trainings and about 560 minutes of queue on this machine (RATE 93, `base` and SLOW 46, LONG 421; from the first test's records: 48 ms a step whatever k is, and 4 to 12 s per process around the steps). The allowance is about 90 minutes.

**The cut by the coordinator's rule** (keep k = 1 and k = 20; keep ROSE-1 superficial and Giarratano whole) leaves 132 trainings and about 199 minutes: still more than twice the allowance, because a LONG run costs four times any other (150 of those minutes are LONG).

**The further cut, by a rule fixed here:** LONG is kept where the claim to be tested was read and nowhere else: ROSE-1 superficial at k = 20, whole (from scratch and all four starts, three draws). SLOW is kept at k = 20, on both tests. RATE, and the `base` run from scratch beside it, are kept on both tests at k = 1 and k = 20, whole. NOT RUN: OCTA-500 and ROSE-1 deep (the coordinator's cut; in the first test's records only the null set shows the signature on OCTA-500 at k = 20, and on ROSE-1 deep it is training from scratch that fails); k = 5; LONG on Giarratano and at k = 1; SLOW at k = 1. Nothing is said by this experiment about what was not run.

**The plan:** 83 trainings in this order (k = 20 first), about 97 minutes of queue; three of them (block 0) are made by the planted tests before the queue starts.

| | block | trainings | minutes |
|---|---|---|---|
| 0 | planted | 3 | 2.3 |
| 1 | rose1_svc k20: base scratch, RATE, SLOW | 17 | 15.6 |
| 2 | giarratano k20: base scratch, RATE, SLOW | 18 | 16.2 |
| 3 | rose1_svc k20: LONG | 15 | 50.0 |
| 4 | rose1_svc k1: base scratch, RATE | 15 | 6.8 |
| 5 | giarratano k1: base scratch, RATE | 15 | 6.5 |

Within a block the queue goes draw by draw, the cells of one draw together (a cut never leaves a draw with half its cells); the tables are written again after every block. The queue starts a training only when no other process on the machine has PyTorch loaded, so the minutes above are its own and the clock may run longer. If the queue is stopped early, what is missing is what comes last in this order; a cell with fewer than three draws gets no reading, and nothing is run in another order to mend it.

## 5. How a result is read

Fixed here and computed by `code/fr_tables.py`; the tables print the reading of every cell, nobody chooses it afterwards. A point is 0.01 of a score.

### 5.1 The first test's rule, unchanged

The reading of a cell is rule 1 to 5 of the first addendum (section 4), computed by the first test's own functions (`fd_tables.py` in this folder is an unchanged copy; `read_cell`, `one_grid` and `carried` are imported from it):

1. The number is a paired difference on the same draw (same k images, same seed): d for each of the three draws, m their mean, s their standard deviation (n - 1).
2. A cell reads **up** or **down** only if the three d have one sign, |m| > s, and |m| is not under the floor; otherwise **nothing**.
3. The floor is 0.010 of Dice on both tests (what two trainings of one simulated set and a change of the step count move a row by).
4. A cell keeps its reading only if the wider threshold grid gives the same.
5. A network with a ceiling, and a run that marks nothing on a validation picture, are named and their scores stand as measured.

A `base` cell must be the first test's record again: the same threshold, the same score on the trained images, the same scores of every validation image on both grids, the same first and last loss, the same output check. The tables say for every `base` cell whether it is; if a `base` run from scratch is NOT, the differences that are held against it are still printed, and the answer says that this copy of the code does not give the first test's numbers and by how much.

### 5.2 The differences that are read

- **RATE:** a start continued at 0.002 minus the `base` run from scratch (0.002), same draw, same steps. On both tests at k = 1 and k = 20.
- **LONG:** a start continued at 0.0003 for four times the steps minus training from scratch for four times the steps. ROSE-1 superficial, k = 20.
- **One pre-trained start minus another** under RATE and under LONG (the project's sets against the null set, against the earlier simulator and against each other).
- **SLOW minus `base`**, from scratch: what the rate does by itself. **LONG minus `base`**, from scratch: what four times the steps do by themselves.
- **Over k** (rule 6 of the first addendum): a difference is CARRIED under RATE on a test when it reads the same direction at k = 1 and at k = 20. LONG has one k: its cells are single cells, "at one k only" at best. A single cell is weak evidence: with three draws and no true difference a cell passes "one sign, mean above spread" in 21 of 100 cases.

Beside them, as DESCRIPTIONS and marked †, the numbers that are formed between a record of this experiment and a record of the first test on the same draw: what a variant does to a start (RATE or LONG minus the first test's run of the same start), and the first test's start minus the SLOW run from scratch (both at 0.0003). They are printed with the reading the same criteria would give; that the first test's records are what this code gives with the first test's constants is what the `base` cells show.

### 5.3 Is the handicap gone?

Beside every difference to scratch stand the two things the diagnosis found: the training loss at the end (mean of the last 50 steps) and the score on the k images trained on, each as a paired difference to the run from scratch UNDER THE SAME VARIANT on the same draw (same seed and same number of steps, hence the same windows). A start "still fits worse" under a variant when its score on its own training images is lower than that of scratch in every draw; "still ends at a higher loss" likewise. No floor is set on these two: they are the sign pattern of the diagnosis, looked for again.

### 5.4 What is decided by which outcome

For a start S on a test at k = 20, under a variant V (the reading of S minus scratch under V):

| outcome under V | what is said |
|---|---|
| reads **up** | With the handicap taken out this way, starting from S HELPS at twenty labels. (By rule 7 of the first addendum a gain that reads up at k = 20 speaks for better use of labels.) |
| reads **nothing** | No difference to training from scratch is shown. If the first test read S **down**: the cost that the first test read is not read under V. |
| reads **down**, and S still fits its own training images worse than scratch in every draw | S is still below scratch and V has not taken the handicap out: not decided between a slow training and a worse start. |
| reads **down**, and S does not fit worse in every draw | S is still below scratch although it fits as well: a worse start, not a slower training. |

- **How much.** Where the first test's three differences of S to scratch are all negative, the share of that deficit that is gone under V is 1 - m(V) / m(first test). It is a description (three draws show a direction, not a size), and where the first test's difference was under the floor it is a share of very little.
- **Two variants, one answer.** On ROSE-1 superficial at k = 20 a statement about a start is made only where RATE and LONG give the same reading; where they differ, both are given and the answer is "it depends on how the handicap is taken out". On Giarratano at k = 20 only RATE is run, and every statement there is marked as resting on one variant.
- **"The handicap was real"** is said of a test at k = 20 if both hold: (a) SLOW reads **down** against `base` from scratch (the rate alone costs a network that starts from nothing more than the floor), and (b) under RATE at least three of the four starts no longer show what the diagnosis found, that is, they are not lower than scratch on their own training images in every draw, or their difference to scratch on the validation part has moved up in every draw against the first test's (†). If (a) holds and (b) does not, the rate matters from scratch and raising it did not mend the starts. If (b) holds and (a) does not, the higher rate mends the starts but the control does not show what the rate costs by itself. If neither holds, the suspicion is not confirmed.
- **k = 1** is not "the handicap taken out" in the same sense: 0.0003 was chosen FOR one and five labels. RATE at k = 1 says what the rate of training from scratch does to a start that has one labelled image: if the start's score falls against the first test's run of the same start in every draw (†, with the criteria of rule 2 and the floor), the low rate is a protection there, not a handicap, and the first test's reading at k = 1 is the one to keep.
- **The owner's question** (rule 9 of the first addendum, under each variant): S minus scratch, S minus the null set, S minus the earlier simulator, and the two sets of the project against each other; "yes" only where carried (RATE, k = 1 and 20) or, for LONG, "at one k only"; the null set minus scratch and the earlier simulator minus scratch are the yardsticks beside every answer.
- **Nothing is mended after the fact** (rule 10 of the first addendum): a run that fails is run again from its start; no run is repeated with another seed, no start exchanged, no k, draw, variant or cell added, no threshold rule changed once the first training has been made. A change is a new addendum. **No composite score**: a table per test and k, no number across tests.

## 6. What this experiment cannot show

- **Three draws**, which at k = 20 share most of their images (20 of 25 on ROSE-1, 20 of 21 regions of Giarratano): their spread is mostly the seed's. They show a direction, not a size.
- **Five and nine validation images.** A score is a mean over that few pictures of one instrument each.
- **One small network** (118,305 parameters), for which pre-training may have little to give. On ROSE-1 superficial training from scratch reaches a Dice of 0.78 on the very 20 images it trained on: the network does not fit its own training images, so what is short there may be the network, not the labels, and a start can then matter only through how fast it is trained.
- **The constants of this experiment were chosen after the first test was seen**, on the cells in which the suspicion was found, and are scored on the same validation images. That the first test's deficits shrink here would be no independent confirmation.
- **Two ways of taking the handicap out, not the best rate for each start.** No rate was tuned. RATE and LONG are one point each; a rate between them, a rate by k, or a longer run could read differently.
- **What was not run:** OCTA-500 (the only test whose validation part is clean for the project's pictures) and ROSE-1 deep; k = 5; LONG on Giarratano and at k = 1.
- **One training per start** (seed 0 of each set); `g1s_units_svc` has no second training at all. The floor of 0.010 stands in for what a second training would move.
- **The validation parts of ROSE-1 and Giarratano are not clean for the PICTURES of the project's sets**: the renderer's AngioVue numbers were fitted on all 30 scans of the ROSE-1 train folder, and the stroke of its `all` label was set on Giarratano regions 1 to 30, training and validation parts alike (`round2/judging/transfer/verify.md`, section 6, point 4; passed on unverified). This stands beside every validation number of a project set here. The rate 0.0003 was itself chosen on the validation part of Giarratano.
- **Not the test parts.** Whatever this shows is to be confirmed once on the test parts.
- **The labels are their graders' policy**, as the first addendum says (section 5).

## 7. What was known, and what was run, before this text was fixed

- Known: everything in section 1, and section 2 in full (`diagnosis.md`).
- Run by this stage before the text was fixed: `fr_diagnosis.py` (no PyTorch), and the planted tests that need no addendum of the experiment (`fr_tests.py`: the guards; the copies of the first test's files; the table maker on hand-made records; the refusals, in a root of their own, which end before any training). NO TRAINING of any kind was made by this stage before this text was fixed: no timing run, no pilot, no rehearsal. The costs of section 4 are computed from the first test's records.
- A slip, disclosed: in its first run (04:48 UTC) one planted test called the harness's own `few_labels()` for a cell that has a record in `eval/runs` (Giarratano, k = 1, draw 0, from scratch: the protocol's run on the TEST part). The harness handed that record back without opening anything, and the test process dropped it: it was not printed, written or looked at. No test image was opened, read, listed or scored. The test was mended (it now asks for a draw that has no record and is refused at the door of the test part) and run again before this text was fixed.
- Run after the text was fixed and before the queue: the planted tests that need it (`fr_tests.py plan reproduce`): the plan block against the first test's plan and the saved networks, and the three planted `base` cells, which are trainings with the first test's constants whose numbers are the first test's.

## 8. The plan block

The queue (`code/fd_queue.py`), the function that runs a cell (`code/fd_core.py`) and the table maker (`code/fr_tables.py`) take the jobs, their order and every number below from this block and from nowhere else. Start of the queue:

    cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_rate/build
    setsid nohup /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python -I -B code/fd_queue.py >> logs/queue.out 2>&1 < /dev/null &

(`--dry-run` lists the jobs; a file `STOP` in the folder ends the queue after its running job, `PAUSE` holds it; started again it goes on from its records.)

<!-- PLAN-JSON-BEGIN -->
```json
{
 "first_addendum_sha256": "83fdcc91976573661a42b2820d7e011448468e20cfe5a6aaf0f288628fb4c20b",
 "tests": [
  "rose1_svc",
  "giarratano"
 ],
 "inits": {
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
 "draws": [
  0,
  1,
  2
 ],
 "net": "unet",
 "steps": {
  "1": 500,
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
  "base": {
   "what": "the first test's own constants, made again here",
   "steps_factor": 1,
   "lr_scratch": 0.002,
   "lr_pretrained": 0.0003
  },
  "rate": {
   "what": "RATE: a saved network continued at the rate of training from scratch; its run from scratch is the base one",
   "steps_factor": 1,
   "lr_scratch": null,
   "lr_pretrained": 0.002
  },
  "long": {
   "what": "LONG: the first test's rates for four times the steps, from scratch and from a saved network",
   "steps_factor": 4,
   "lr_scratch": 0.002,
   "lr_pretrained": 0.0003
  },
  "slow": {
   "what": "SLOW (control): from scratch at the rate of a saved network, the first test's steps",
   "steps_factor": 1,
   "lr_scratch": 0.0003,
   "lr_pretrained": null
  }
 },
 "blocks": [
  {
   "name": "rose1_svc k20: base scratch, RATE, SLOW",
   "test": "rose1_svc",
   "k": 20,
   "cells": [
    [
     "base",
     "scratch"
    ],
    [
     "rate",
     "nullcurves"
    ],
    [
     "rate",
     "kreitner"
    ],
    [
     "rate",
     "g1s_units_svc"
    ],
    [
     "rate",
     "r2_units_all_svc"
    ],
    [
     "slow",
     "scratch"
    ]
   ]
  },
  {
   "name": "giarratano k20: base scratch, RATE, SLOW",
   "test": "giarratano",
   "k": 20,
   "cells": [
    [
     "base",
     "scratch"
    ],
    [
     "rate",
     "nullcurves"
    ],
    [
     "rate",
     "kreitner"
    ],
    [
     "rate",
     "g1_units_svc"
    ],
    [
     "rate",
     "g1_sprouts_svc"
    ],
    [
     "slow",
     "scratch"
    ]
   ]
  },
  {
   "name": "rose1_svc k20: LONG",
   "test": "rose1_svc",
   "k": 20,
   "cells": [
    [
     "long",
     "scratch"
    ],
    [
     "long",
     "nullcurves"
    ],
    [
     "long",
     "kreitner"
    ],
    [
     "long",
     "g1s_units_svc"
    ],
    [
     "long",
     "r2_units_all_svc"
    ]
   ]
  },
  {
   "name": "rose1_svc k1: base scratch, RATE",
   "test": "rose1_svc",
   "k": 1,
   "cells": [
    [
     "base",
     "scratch"
    ],
    [
     "rate",
     "nullcurves"
    ],
    [
     "rate",
     "kreitner"
    ],
    [
     "rate",
     "g1s_units_svc"
    ],
    [
     "rate",
     "r2_units_all_svc"
    ]
   ]
  },
  {
   "name": "giarratano k1: base scratch, RATE",
   "test": "giarratano",
   "k": 1,
   "cells": [
    [
     "base",
     "scratch"
    ],
    [
     "rate",
     "nullcurves"
    ],
    [
     "rate",
     "kreitner"
    ],
    [
     "rate",
     "g1_units_svc"
    ],
    [
     "rate",
     "g1_sprouts_svc"
    ]
   ]
  }
 ],
 "planted": [
  [
   "base",
   "rose1_svc",
   20,
   0,
   "scratch"
  ],
  [
   "base",
   "rose1_svc",
   20,
   0,
   "g1s_units_svc"
  ],
  [
   "base",
   "giarratano",
   1,
   0,
   "kreitner"
  ]
 ],
 "primary": {
  "rose1_svc": "dice",
  "giarratano": "dice"
 },
 "scored_ids": {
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
  "rose1_svc": {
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
 "weights_sha256": {
  "rose1_svc": {
   "nullcurves": "5d0798d5749d31e9707bef1ea1d2c696d33a962583c74ded3cfc99c8afc49b91",
   "kreitner": "f33a3cf0aa28520fe8afc4ba429f474794912e4b4f967da2c945cd454c3f2ef2",
   "g1s_units_svc": "b9ca6fc28041ce341e81eb0bfdf67d715aa314aecfa09ac4f38439472b2812ae",
   "r2_units_all_svc": "83f86562702f69a99995f6619bdf5fb017f498dec7250d76038540b2f7ae1192"
  },
  "giarratano": {
   "nullcurves": "3347c19bf25df8e19be9925b69cdfc51fa686811d0a0f2b6b74a03b419c83096",
   "kreitner": "3154280e8766be76cae61d7d133584790a1486187f0af1337b28ced65c5755e6",
   "g1_units_svc": "4bea00e1f81602d764bdc48ad7ef83883ad8bd5240cd6cc1b9bc0048d25dee1b",
   "g1_sprouts_svc": "c476b58c25dafd36c19dae5cca79eb09007c0eb4503b0d930e3735efabd5f771"
  }
 },
 "floors": {
  "rose1_svc": 0.01,
  "giarratano": 0.01
 },
 "pair_floors": {},
 "well_above": {
  "rose1_svc": 0.04,
  "giarratano": 0.04
 },
 "chance_of_a_cell": 0.211
}
```
<!-- PLAN-JSON-END -->
