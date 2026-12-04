# The second few-label experiment: how much of "pre-training does not help at twenty labels" is a slower fine-tuning?

Folder `eval/few_rate/build/`. Rules: `addendum.md`, fixed 4 December 2026, 04:50:02 UTC, SHA-256 `0df52a6dc423f4b83f8d86eceacc6ae8dd3231bbbc20908c554cf5177daf6794`, in every record. Records: `runs/` (83). Full tables: `results.md`, `results.json` (by `code/fr_tables.py`). Diagnosis: `diagnosis.md`. Second computation and audit: `check.json` (by `code/fr_check.py`). Log: `log.md`. Every table below is set in by code from those files (`code/fr_answer.py`); a point is 0.01 of a score.

Three things stand beside every number here. (1) **This experiment was designed after the first test's numbers were seen**, on the very cells in which the suspicion was found, and it is scored on the same validation images: it is a second look with one thing changed, not an independent replication. (2) **Validation parts only**: nothing was confirmed on a test part, and no test part was opened, read, listed or scored. (3) ‡ marks a set of this project on ROSE-1 or Giarratano: **the validation parts of these two sets are not clean for the project's PICTURES** (the renderer's AngioVue reference was fitted on all 30 scans of the ROSE-1 training folder and on Giarratano regions 1 to 30, training and validation parts alike; the first test's verifier has since read this at its source, `round2/judging/render/real_reference.py`; I did not check it myself).

## 0. In short

- **The suspicion holds in the first test's records, exactly where the first test read a cost.** On ROSE-1 superficial at k = 20 all four pre-trained starts end at a higher training loss and score lower on their own 20 training images than the run from scratch, in every draw; the deficit on the trained images is 0.7 to 1.0 of the deficit on the validation part (section 2).
- **This copy of the code gives the first test's numbers**: all 14 cells that were made again with the first test's constants are its records again, number for number (section 4.0).
- **RATE (a saved network continued at 0.002, the rate of training from scratch): at twenty labels no start reads against scratch any more, on either test.** ROSE-1 superficial: +0.002, +0.004, -0.001, +0.002 (null set, earlier simulator, `g1s_units_svc` ‡, `r2_units_all_svc` ‡), where the first test had -0.012 (down), -0.006, -0.018 (down), -0.008. Giarratano: -0.000, -0.001, -0.004, -0.002 where it had -0.006, -0.006, -0.009, -0.004. Against its own run at 0.0003 every start moves up, in 24 of 24 draws (†). The two signs of the diagnosis are gone: every start now ends at a LOWER loss than scratch in every draw, and six of eight fit their training images better (the two that do not are the project's `g1s_units_svc` and `g1_units_svc`, by 0.1 and 0.5 points).
- **LONG (the first test's rates for four times the steps) does not take the handicap out, and its own table says so.** Every run gains 1.4 to 2.1 points, training from scratch among them (+0.014), and the saved networks at 0.0003 stay behind the run from scratch at 0.002 by the first test's amounts: -0.010 (down), -0.005, -0.011 (down), -0.008, still with a higher end loss and a lower score on their training images in every draw. By the rule RATE and LONG agree for two starts (no difference shown: the earlier simulator, `r2_units_all_svc` ‡) and do not agree for two (the null set, `g1s_units_svc` ‡: "it depends on how the handicap is taken out").
- **SLOW (from scratch at 0.0003): the rate alone costs a network that starts from nothing one point, on both tests** (-0.0098 ± 0.0018 and -0.0098 ± 0.0026; negative in 6 of 6 draws). That is 0.0002 under the floor of the rule, so it reads **nothing**, and by the letter of the verdict that I fixed beforehand "the handicap was real" is NOT said: the rule gives "the higher rate mends the starts, but the control does not show what the rate costs by itself". I leave the rule as it was fixed.
- **One label.** On ROSE-1 superficial the higher rate lifts every start too (+1.0 to +1.9 points, 12 of 12 draws) and the cost that the first test read for `g1s_units_svc` ‡ (-0.019) is not read (-0.000). On Giarratano it does the opposite: the three simulators lose 4.0 to 5.7 points against their own run at 0.0003 (down): there the low rate is a protection, and the first test's reading at k = 1 is the one to keep.
- **What remains of pre-training once the rates are equal: at twenty labels, nothing that the rule reads, in either direction.** No start helps, no start hurts; every start stands within 0.4 points of scratch. "Pre-training does not help at twenty labels" stands; "it hurts on ROSE-1 superficial" was the slower fine-tuning, at k = 20 and at k = 1 (k = 5 was not run). For `g1s_units_svc` ‡, the start that the first test read two points down, the rate accounts for 1.0 to 1.7 of its 1.8 points at k = 20, depending on whether the rates are made equal at 0.0003 or at 0.002; what is left is under the floor of the rule (section 8).

## 1. The question

The first few-label test (`eval/few_dev/`, 196 records) trained from scratch at a learning rate of 0.002 and continued a pre-trained network at 0.0003, for the same number of steps (500 / 600 / 1,000 for k = 1 / 5 / 20). It found that with twenty real labelled images no pre-trained start is above training from scratch on the three tests with mask labels, and that on ROSE-1 superficial every pre-trained start is below it at every k (the project's set `g1s_units_svc` by 1.8 to 2.0 points). The coordinator read from its records at 04:22 UTC on 4 December that on ROSE-1 superficial at k = 20 the pre-trained runs end at a higher training loss and score lower on the very images they trained on; nobody had checked it. The first test's verifier came to the same table independently at 05:18 and left the question open ("a worse start cannot be told from a training at the slower rate that is not finished").

**The question: how much of "pre-training does not help once twenty real labels are there, and hurts on ROSE-1 superficial" is the slower fine-tuning of the protocol, and what remains when it is taken out?**

## 2. The diagnosis, from the records of the first test alone (no training; written down before anything was designed)

In how many of the four pre-trained starts does each part of the suspicion hold in EVERY draw? The difference is to the run from scratch on the same draw (same images, same seed, same windows).

| test | k | end loss HIGHER than from scratch | score on the trained images LOWER | validation score LOWER | all three | validation score HIGHER |
|---|---|---|---|---|---|---|
| Giarratano | 1 | 4 of 4 | 1 of 4 | 0 of 4 | 0 of 4 | 3 of 4 |
| Giarratano | 5 | 3 of 4 | 4 of 4 | 0 of 4 | 0 of 4 | 0 of 4 |
| Giarratano | 20 | 1 of 4 | 4 of 4 | 4 of 4 | 1 of 4 | 0 of 4 |
| OCTA-500 3 mm | 1 | 0 of 4 | 1 of 4 | 0 of 4 | 0 of 4 | 3 of 4 |
| OCTA-500 3 mm | 5 | 0 of 4 | 0 of 4 | 0 of 4 | 0 of 4 | 3 of 4 |
| OCTA-500 3 mm | 20 | 1 of 4 | 2 of 4 | 2 of 4 | 1 of 4 | 1 of 4 |
| ROSE-1 superficial | 1 | 1 of 4 | 4 of 4 | 3 of 4 | 1 of 4 | 0 of 4 |
| ROSE-1 superficial | 5 | 3 of 4 | 4 of 4 | 4 of 4 | 3 of 4 | 0 of 4 |
| ROSE-1 superficial | 20 | 4 of 4 | 4 of 4 | 4 of 4 | 4 of 4 | 0 of 4 |
| ROSE-1 deep | 1 | 0 of 4 | 0 of 4 | 0 of 4 | 0 of 4 | 2 of 4 |
| ROSE-1 deep | 5 | 0 of 4 | 0 of 4 | 0 of 4 | 0 of 4 | 3 of 4 |
| ROSE-1 deep | 20 | 0 of 4 | 0 of 4 | 0 of 4 | 0 of 4 | 4 of 4 |

- **It holds in full on ROSE-1 superficial at k = 20**: four starts of four, three draws of three. End loss higher than from scratch by +0.005 (earlier simulator), +0.011 (`r2_units_all_svc` ‡), +0.016 (null set), +0.026 (`g1s_units_svc` ‡); score on the 20 trained images lower by 0.004, 0.008, 0.009, 0.016; validation score lower by 0.006, 0.008, 0.012, 0.018. In every draw the order of the five runs on their training images IS their order on the validation part. The deficit on the trained images is 0.7 to 1.0 of the deficit on the validation part: the pre-trained runs do not generalise worse, they FIT worse (trained minus validation is 0.021 to 0.026 for every start, scratch included). At k = 5 it holds for three starts of four, at k = 1 in the scores but not in the end loss.
- **Weakly on Giarratano at k = 20**: all four starts are lower on their trained regions and on the validation part in every draw, by 0.1 to 0.9 points (every one under the floor of the rule), with a level end loss for three of them. **On OCTA-500 at k = 20 for the null set only.**
- **Not elsewhere, and the other way round at k = 1**: on Giarratano with one labelled region the pre-trained runs end at a HIGHER loss in every draw, and the three simulators among them score 4 to 6 points HIGHER on the validation part (the null set 0.6): there the slow rate protects what the start knows (the protocol chose 0.0003 on such cells: at 0.001 the earlier simulator's network fell from 0.787 to 0.715). On ROSE-1 deep it is training from scratch that fails (it marks 5 to 19 % of the pixels where 3 % are labelled), and the suspicion does not apply.
- **The loss curve is not in the first test's records** (`curve` is empty in all 180). From the schedule alone: over the last fifth of the steps the rate falls from 11 % of its peak to 1 %, and that fifth holds 1.8 % of the summed rate of a run, so every run is flat at its end, finished or not. The records of this experiment keep the loss of every step; the three planted cells (the first test's constants, made again) are flat over their last two fifths, as expected, and show where the gap opens: on ROSE-1 superficial at k = 20 (draw 0) training from scratch at 0.002 has caught up with the saved network `g1s_units_svc` ‡ after about 250 of the 1,000 steps and is ahead from step 400 on (section 4.6).
- **What differs between the two kinds of run**: the starting weights and ONE number, the peak learning rate. Optimiser, weight decay (1e-4), warm-up (5 %), cosine decay to 1 %, steps, batch, windows of 64 px, augmentation and the generator of the windows (seed 100 + draw) are the same call; the network has group normalisation and no dropout. Two things follow from the rate and are not settings of their own: the decoupled weight decay of a step (rate x 1e-4 x weight; negligible for both) and the summed rate of a run (6.7 times smaller for a pre-trained run). Nothing else was varied, because nothing else is set differently.
- A signature is not a cause: a start that sits where a rate of 0.0003 cannot leave it would give the same table. Hence the variants.

## 3. The rules (addendum.md; fixed before the first training of this experiment)

- **Unchanged from the first test**: the tests, the scored images (the validation parts alone: ROSE-1 `train_26` to `train_30`, Giarratano regions 22 to 30), the starts (the saved network of seed 0 of each set, by SHA-256), the draws 0 to 2 (the same images), the seed (100 + draw), the network (118,305 parameters), windows, batch, augmentation, loss, optimiser, the shape of the schedule, the threshold from the k images, the wider grid, the check for a ceiling. The guards are the first test's file, byte for byte. No trained network is written to disk.
- **The variants.** `base`: the first test's constants, made again under this addendum (the runs from scratch that RATE and SLOW are held against, and three planted cells); each must be the first test's record again. **RATE**: a saved network continued at **0.002**, the rate of training from scratch, same steps. **LONG**: the first test's rates (scratch 0.002, saved network 0.0003) for **four times the steps**, both kinds of run. **SLOW** (a control): from scratch at **0.0003**, same steps: what the rate does by itself.
- **The cells.** The whole plan that the task names (four tests, k = 1, 5, 20, RATE and LONG whole) would be 396 trainings and about 560 minutes of queue; the coordinator's cut (k = 1 and 20; ROSE-1 superficial and Giarratano whole) still 132 trainings and about 199 minutes, 150 of them LONG. Cut further by a rule fixed in the addendum: LONG only where the claim was read (ROSE-1 superficial, k = 20, from scratch and all four starts); SLOW at k = 20 on both tests; RATE and the `base` run from scratch on both tests at k = 1 and k = 20. 83 trainings: `base` 14, RATE 48, LONG 15, SLOW 6.
- **The reading** is the first test's rule with its floor, unchanged and computed by the first test's own functions: a paired difference on the same draw reads **up** or **down** only if the three draws have one sign, the mean is above their spread and not under 0.010 of Dice, and the wider threshold grid gives the same; otherwise **nothing**. A difference that is read is formed between two records of this experiment (or two of the first test); a number formed between the two experiments is marked † and is a description. Beside every difference stand the two signs of the diagnosis: the end loss and the score on the trained images, against scratch under the same variant.
- **What decides what** (addendum 5.4): a start that reads up under a variant "helps at twenty labels"; one that reads nothing shows "no difference", and if the first test read it down, "the cost that the first test read is not read"; one that reads down is "still below, the handicap not taken out" if it still fits its training images worse in every draw, and "a worse start" if it does not. On ROSE-1 superficial a statement is made only where RATE and LONG agree. "The handicap was real" on a test needs (a) SLOW reading down against `base` from scratch and (b) at least three of four starts mended under RATE. k = 1 is not "the handicap taken out": 0.0003 was chosen for one and five labels; RATE at k = 1 says what the higher rate does to a start that has one label.

## 4. The tables

### 4.0 The first test's cells made again: does this copy of the code give the first test's numbers?

| test | k | start | draw | made again here | the first test's record |
|---|---|---|---|---|---|
| ROSE-1 superficial | 20 | `g1s_units_svc` ‡ | 0 | 0.743321 | IDENTICAL in every number |
| ROSE-1 superficial | 20 | from scratch | 0 | 0.761413 | IDENTICAL in every number |
| ROSE-1 superficial | 20 | from scratch | 1 | 0.762095 | IDENTICAL in every number |
| ROSE-1 superficial | 20 | from scratch | 2 | 0.760997 | IDENTICAL in every number |
| ROSE-1 superficial | 1 | from scratch | 0 | 0.746358 | IDENTICAL in every number |
| ROSE-1 superficial | 1 | from scratch | 1 | 0.740728 | IDENTICAL in every number |
| ROSE-1 superficial | 1 | from scratch | 2 | 0.744268 | IDENTICAL in every number |
| Giarratano | 20 | from scratch | 0 | 0.882369 | IDENTICAL in every number |
| Giarratano | 20 | from scratch | 1 | 0.885894 | IDENTICAL in every number |
| Giarratano | 20 | from scratch | 2 | 0.885199 | IDENTICAL in every number |
| Giarratano | 1 | earlier simulator (Kreitner et al. 2024) | 0 | 0.786599 | IDENTICAL in every number |
| Giarratano | 1 | from scratch | 0 | 0.693444 | IDENTICAL in every number |
| Giarratano | 1 | from scratch | 1 | 0.820914 | IDENTICAL in every number |
| Giarratano | 1 | from scratch | 2 | 0.806349 | IDENTICAL in every number |

Identical means: the same threshold, the same score on the trained images, the same scores of every validation image on both grids, the same first and last loss, the same output check. So a difference to "scratch (base)" below is a difference to the first test's own run from scratch.

### 4.1 Overview: start minus from scratch under the same variant (mean ± SD over the three draws → reading)

| test | k | start | FIRST TEST (start 0.0003) | RATE (start 0.002) | LONG (4 x steps) | share of the first test's deficit gone: RATE / LONG |
|---|---|---|---|---|---|---|
| ROSE-1 superficial | 20 | null set (random curves) | -0.012 ± 0.001 → **down** | +0.002 ± 0.000 → **nothing** | -0.010 ± 0.001 → **down** | 119% / 13% |
| ROSE-1 superficial | 20 | earlier simulator (Kreitner et al. 2024) | -0.006 ± 0.001 → **nothing** | +0.004 ± 0.001 → **nothing** | -0.005 ± 0.001 → **nothing** | 173% / 19% |
| ROSE-1 superficial | 20 | `g1s_units_svc` ‡ | -0.018 ± 0.000 → **down** | -0.001 ± 0.001 → **nothing** | -0.011 ± 0.001 → **down** | 94% / 38% |
| ROSE-1 superficial | 20 | `r2_units_all_svc` ‡ | -0.008 ± 0.001 → **nothing** | +0.002 ± 0.001 → **nothing** | -0.008 ± 0.000 → **nothing** | 124% / -1% |
| ROSE-1 superficial | 1 | null set (random curves) | -0.009 ± 0.002 → **nothing** | +0.006 ± 0.003 → **nothing** | not run | 166% / - |
| ROSE-1 superficial | 1 | earlier simulator (Kreitner et al. 2024) | -0.001 ± 0.002 → **nothing** | +0.009 ± 0.002 → **nothing** | not run | - / - |
| ROSE-1 superficial | 1 | `g1s_units_svc` ‡ | -0.019 ± 0.002 → **down** | -0.000 ± 0.002 → **nothing** | not run | 99% / - |
| ROSE-1 superficial | 1 | `r2_units_all_svc` ‡ | -0.005 ± 0.004 → **nothing** | +0.006 ± 0.002 → **nothing** | not run | 223% / - |
| Giarratano | 20 | null set (random curves) | -0.006 ± 0.002 → **nothing** | -0.000 ± 0.001 → **nothing** | not run | 92% / - |
| Giarratano | 20 | earlier simulator (Kreitner et al. 2024) | -0.006 ± 0.002 → **nothing** | -0.001 ± 0.001 → **nothing** | not run | 88% / - |
| Giarratano | 20 | `g1_units_svc` ‡ | -0.009 ± 0.002 → **nothing** | -0.004 ± 0.003 → **nothing** | not run | 54% / - |
| Giarratano | 20 | `g1_sprouts_svc` ‡ | -0.004 ± 0.002 → **nothing** | -0.002 ± 0.002 → **nothing** | not run | 51% / - |
| Giarratano | 1 | null set (random curves) | +0.006 ± 0.012 → **nothing** | +0.001 ± 0.017 → **nothing** | not run | - / - |
| Giarratano | 1 | earlier simulator (Kreitner et al. 2024) | +0.044 ± 0.043 → **up** | -0.013 ± 0.007 → **nothing** | not run | - / - |
| Giarratano | 1 | `g1_units_svc` ‡ | +0.058 ± 0.049 → **up** | +0.018 ± 0.017 → **up** | not run | - / - |
| Giarratano | 1 | `g1_sprouts_svc` ‡ | +0.059 ± 0.035 → **up** | +0.011 ± 0.024 → **nothing** | not run | - / - |

The share is 1 minus (the variant's mean difference) over (the first test's), formed only where the first test's three differences are all negative. Above 100 % means that the start stands above scratch under the variant. It is a description: three draws show a direction, not a size, and on Giarratano it is a share of differences that were under the floor to begin with.

### 4.2 ROSE-1 superficial, k = 20 (Dice on 5 validation images; ‡ not clean for the project's pictures)

| start | FIRST TEST: score | minus scratch | RATE: score | minus scratch | LONG: score | minus scratch | † first test's start minus SLOW scratch |
|---|---|---|---|---|---|---|---|
| from scratch | 0.762 ± 0.001 (0.002) | | 0.762 ± 0.001 (0.002; made again) | | 0.776 ± 0.001 | | SLOW scratch (0.0003): 0.752 ± 0.002 |
| null set (random curves) | 0.750 ± 0.000 | -0.012 ± 0.001 → **down** | 0.764 ± 0.001 | +0.002 ± 0.000 → **nothing** | 0.766 ± 0.000 | -0.010 ± 0.001 → **down** | -0.002 ± 0.001 → **nothing** † |
| earlier simulator (Kreitner et al. 2024) | 0.756 ± 0.001 | -0.006 ± 0.001 → **nothing** | 0.766 ± 0.000 | +0.004 ± 0.001 → **nothing** | 0.771 ± 0.000 | -0.005 ± 0.001 → **nothing** | +0.004 ± 0.001 → **nothing** † |
| `g1s_units_svc` ‡ | 0.743 ± 0.000 | -0.018 ± 0.000 → **down** | 0.760 ± 0.001 | -0.001 ± 0.001 → **nothing** | 0.765 ± 0.000 | -0.011 ± 0.001 → **down** | -0.008 ± 0.002 → **nothing** † |
| `r2_units_all_svc` ‡ | 0.753 ± 0.000 | -0.008 ± 0.001 → **nothing** | 0.763 ± 0.002 | +0.002 ± 0.001 → **nothing** | 0.768 ± 0.001 | -0.008 ± 0.000 → **nothing** | +0.002 ± 0.002 → **nothing** † |

Is the handicap gone? End loss and score on the 20 trained images, each minus scratch under the same variant on the same draw:

| start | FIRST TEST: end loss minus scratch | on its training images minus scratch | higher loss / lower on training images in every draw | RATE: end loss minus scratch | on its training images minus scratch | higher loss / lower on training images in every draw | LONG: end loss minus scratch | on its training images minus scratch | higher loss / lower on training images in every draw |
|---|---|---|---|---|---|---|---|---|---|
| null set (random curves) | +0.016 | -0.009 | YES / YES | -0.008 | +0.003 | no / no | +0.015 | -0.008 | YES / YES |
| earlier simulator (Kreitner et al. 2024) | +0.005 | -0.004 | YES / YES | -0.011 | +0.005 | no / no | +0.008 | -0.005 | YES / YES |
| `g1s_units_svc` ‡ | +0.026 | -0.016 | YES / YES | -0.004 | -0.001 | no / YES | +0.015 | -0.010 | YES / YES |
| `r2_units_all_svc` ‡ | +0.011 | -0.008 | YES / YES | -0.007 | +0.002 | no / no | +0.013 | -0.008 | YES / YES |

What a variant does to a run (same draw):

| run | variant | minus | validation score: difference → reading | on its training images | end loss |
|---|---|---|---|---|---|
| from scratch | LONG | base (made again here) | +0.014 ± 0.001 → **up** | +0.012 | -0.029 |
| from scratch | SLOW | base (made again here) | -0.010 ± 0.002 → **nothing** | -0.009 | +0.076 |
| null set (random curves) | RATE | the first test's run of the same start | +0.014 ± 0.001 → **up** † | +0.012 | -0.024 |
| null set (random curves) | LONG | the first test's run of the same start | +0.016 ± 0.000 → **up** † | +0.013 | -0.031 |
| earlier simulator (Kreitner et al. 2024) | RATE | the first test's run of the same start | +0.010 ± 0.001 → **up** † | +0.009 | -0.016 |
| earlier simulator (Kreitner et al. 2024) | LONG | the first test's run of the same start | +0.015 ± 0.000 → **up** † | +0.012 | -0.025 |
| `g1s_units_svc` ‡ | RATE | the first test's run of the same start | +0.017 ± 0.001 → **up** † | +0.016 | -0.030 |
| `g1s_units_svc` ‡ | LONG | the first test's run of the same start | +0.021 ± 0.000 → **up** † | +0.018 | -0.040 |
| `r2_units_all_svc` ‡ | RATE | the first test's run of the same start | +0.010 ± 0.002 → **up** † | +0.010 | -0.019 |
| `r2_units_all_svc` ‡ | LONG | the first test's run of the same start | +0.014 ± 0.001 → **up** † | +0.013 | -0.027 |

One pre-trained start minus another:

| a minus b | FIRST TEST | RATE | LONG |
|---|---|---|---|
| earlier simulator (Kreitner et al. 2024) minus null set (random curves) | +0.006 ± 0.001 → **nothing** | +0.002 ± 0.001 → **nothing** | +0.006 ± 0.001 → **nothing** |
| `g1s_units_svc` ‡ minus null set (random curves) | -0.006 ± 0.000 → **nothing** | -0.003 ± 0.001 → **nothing** | -0.001 ± 0.000 → **nothing** |
| `r2_units_all_svc` ‡ minus null set (random curves) | +0.004 ± 0.000 → **nothing** | -0.000 ± 0.001 → **nothing** | +0.002 ± 0.000 → **nothing** |
| `g1s_units_svc` ‡ minus earlier simulator (Kreitner et al. 2024) | -0.012 ± 0.001 → **down** | -0.005 ± 0.001 → **nothing** | -0.007 ± 0.000 → **nothing** |
| `r2_units_all_svc` ‡ minus earlier simulator (Kreitner et al. 2024) | -0.002 ± 0.000 → **nothing** | -0.002 ± 0.002 → **nothing** | -0.003 ± 0.001 → **nothing** |
| `r2_units_all_svc` ‡ minus `g1s_units_svc` ‡ | +0.010 ± 0.001 → **up** | +0.003 ± 0.001 → **nothing** | +0.003 ± 0.001 → **nothing** |

The statements of the addendum, as the table maker computed them:

- null set (random curves): RATE: no difference to training from scratch is shown; the cost that the first test read is not read under this variant. LONG: STILL BELOW training from scratch, and still lower on its own training images in every draw: this variant has not taken the handicap out. THE TWO VARIANTS DO NOT AGREE.
- earlier simulator (Kreitner et al. 2024): RATE: no difference to training from scratch is shown. LONG: no difference to training from scratch is shown. The two variants agree.
- `g1s_units_svc` ‡: RATE: no difference to training from scratch is shown; the cost that the first test read is not read under this variant. LONG: STILL BELOW training from scratch, and still lower on its own training images in every draw: this variant has not taken the handicap out. THE TWO VARIANTS DO NOT AGREE.
- `r2_units_all_svc` ‡: RATE: no difference to training from scratch is shown. LONG: no difference to training from scratch is shown. The two variants agree.
- Was the handicap real here (addendum 5.4)? **the higher rate mends the starts, but the control does not show what the rate costs by itself.** (a) SLOW minus base from scratch reads nothing (-0.010); (b) 4 of 4 starts are mended under RATE.

### 4.3 Giarratano, k = 20 (Dice on 9 validation regions; ‡ not clean for the project's pictures; RATE only)

| start | FIRST TEST: score | minus scratch | RATE: score | minus scratch | † first test's start minus SLOW scratch |
|---|---|---|---|---|---|
| from scratch | 0.884 ± 0.002 (0.002) | | 0.884 ± 0.002 (0.002; made again) | | SLOW scratch (0.0003): 0.875 ± 0.004 |
| null set (random curves) | 0.878 ± 0.000 | -0.006 ± 0.002 → **nothing** | 0.884 ± 0.001 | -0.000 ± 0.001 → **nothing** | +0.004 ± 0.004 → **nothing** † |
| earlier simulator (Kreitner et al. 2024) | 0.879 ± 0.001 | -0.006 ± 0.002 → **nothing** | 0.884 ± 0.001 | -0.001 ± 0.001 → **nothing** | +0.004 ± 0.003 → **nothing** † |
| `g1_units_svc` ‡ | 0.876 ± 0.001 | -0.009 ± 0.002 → **nothing** | 0.881 ± 0.002 | -0.004 ± 0.003 → **nothing** | +0.001 ± 0.003 → **nothing** † |
| `g1_sprouts_svc` ‡ | 0.881 ± 0.001 | -0.004 ± 0.002 → **nothing** | 0.883 ± 0.001 | -0.002 ± 0.002 → **nothing** | +0.006 ± 0.003 → **nothing** † |

| start | FIRST TEST: end loss minus scratch | on its training images minus scratch | higher loss / lower on training images in every draw | RATE: end loss minus scratch | on its training images minus scratch | higher loss / lower on training images in every draw |
|---|---|---|---|---|---|---|
| null set (random curves) | +0.009 | -0.004 | YES / YES | -0.011 | +0.002 | no / no |
| earlier simulator (Kreitner et al. 2024) | -0.000 | -0.002 | no / YES | -0.013 | +0.003 | no / no |
| `g1_units_svc` ‡ | -0.000 | -0.009 | no / YES | -0.013 | -0.005 | no / YES |
| `g1_sprouts_svc` ‡ | -0.001 | -0.001 | no / YES | -0.014 | +0.003 | no / no |

| run | variant | minus | validation score: difference → reading | on its training images | end loss |
|---|---|---|---|---|---|
| from scratch | SLOW | base (made again here) | -0.010 ± 0.003 → **nothing** | -0.005 | +0.068 |
| null set (random curves) | RATE | the first test's run of the same start | +0.006 ± 0.001 → **nothing** † | +0.007 | -0.021 |
| earlier simulator (Kreitner et al. 2024) | RATE | the first test's run of the same start | +0.005 ± 0.001 → **nothing** † | +0.006 | -0.013 |
| `g1_units_svc` ‡ | RATE | the first test's run of the same start | +0.005 ± 0.001 → **nothing** † | +0.005 | -0.013 |
| `g1_sprouts_svc` ‡ | RATE | the first test's run of the same start | +0.002 ± 0.000 → **nothing** † | +0.004 | -0.013 |

| a minus b | FIRST TEST | RATE |
|---|---|---|
| earlier simulator (Kreitner et al. 2024) minus null set (random curves) | +0.000 ± 0.001 → **nothing** | -0.000 ± 0.000 → **nothing** |
| `g1_units_svc` ‡ minus null set (random curves) | -0.003 ± 0.001 → **nothing** | -0.003 ± 0.002 → **nothing** |
| `g1_sprouts_svc` ‡ minus null set (random curves) | +0.002 ± 0.001 → **nothing** | -0.001 ± 0.001 → **nothing** |
| `g1_units_svc` ‡ minus earlier simulator (Kreitner et al. 2024) | -0.003 ± 0.001 → **nothing** | -0.003 ± 0.003 → **nothing** |
| `g1_sprouts_svc` ‡ minus earlier simulator (Kreitner et al. 2024) | +0.002 ± 0.000 → **nothing** | -0.001 ± 0.001 → **nothing** |
| `g1_sprouts_svc` ‡ minus `g1_units_svc` ‡ | +0.005 ± 0.001 → **nothing** | +0.002 ± 0.002 → **nothing** |

- null set (random curves): RATE: no difference to training from scratch is shown. 
- earlier simulator (Kreitner et al. 2024): RATE: no difference to training from scratch is shown. 
- `g1_units_svc` ‡: RATE: no difference to training from scratch is shown. 
- `g1_sprouts_svc` ‡: RATE: no difference to training from scratch is shown. 
- Was the handicap real here (addendum 5.4)? **the higher rate mends the starts, but the control does not show what the rate costs by itself.** (a) SLOW minus base from scratch reads nothing (-0.010); (b) 4 of 4 starts are mended under RATE.

### 4.4 ROSE-1 superficial, k = 1 (RATE only; ‡ not clean for the project's pictures)

| start | FIRST TEST: score | minus scratch | RATE: score | minus scratch |
|---|---|---|---|---|
| from scratch | 0.744 ± 0.003 (0.002) | | 0.744 ± 0.003 (0.002; made again) | |
| null set (random curves) | 0.735 ± 0.002 | -0.009 ± 0.002 → **nothing** | 0.750 ± 0.003 | +0.006 ± 0.003 → **nothing** |
| earlier simulator (Kreitner et al. 2024) | 0.743 ± 0.004 | -0.001 ± 0.002 → **nothing** | 0.753 ± 0.003 | +0.009 ± 0.002 → **nothing** |
| `g1s_units_svc` ‡ | 0.725 ± 0.004 | -0.019 ± 0.002 → **down** | 0.744 ± 0.004 | -0.000 ± 0.002 → **nothing** |
| `r2_units_all_svc` ‡ | 0.739 ± 0.002 | -0.005 ± 0.004 → **nothing** | 0.750 ± 0.003 | +0.006 ± 0.002 → **nothing** |

| start | FIRST TEST: end loss minus scratch | on its training images minus scratch | higher loss / lower on training images in every draw | RATE: end loss minus scratch | on its training images minus scratch | higher loss / lower on training images in every draw |
|---|---|---|---|---|---|---|
| null set (random curves) | +0.009 | -0.009 | no / YES | -0.026 | +0.008 | no / no |
| earlier simulator (Kreitner et al. 2024) | -0.007 | -0.002 | no / YES | -0.036 | +0.012 | no / no |
| `g1s_units_svc` ‡ | +0.024 | -0.020 | YES / YES | -0.018 | +0.002 | no / no |
| `r2_units_all_svc` ‡ | +0.004 | -0.009 | no / YES | -0.029 | +0.007 | no / no |

| run | variant | minus | validation score: difference → reading | on its training images | end loss |
|---|---|---|---|---|---|
| null set (random curves) | RATE | the first test's run of the same start | +0.015 ± 0.002 → **up** † | +0.017 | -0.035 |
| earlier simulator (Kreitner et al. 2024) | RATE | the first test's run of the same start | +0.010 ± 0.000 → **up** † | +0.014 | -0.029 |
| `g1s_units_svc` ‡ | RATE | the first test's run of the same start | +0.019 ± 0.001 → **up** † | +0.022 | -0.042 |
| `r2_units_all_svc` ‡ | RATE | the first test's run of the same start | +0.011 ± 0.003 → **up** † | +0.016 | -0.033 |

| a minus b | FIRST TEST | RATE |
|---|---|---|
| earlier simulator (Kreitner et al. 2024) minus null set (random curves) | +0.008 ± 0.002 → **nothing** | +0.003 ± 0.001 → **nothing** |
| `g1s_units_svc` ‡ minus null set (random curves) | -0.010 ± 0.003 → **down** | -0.006 ± 0.001 → **nothing** |
| `r2_units_all_svc` ‡ minus null set (random curves) | +0.004 ± 0.002 → **nothing** | +0.000 ± 0.001 → **nothing** |
| `g1s_units_svc` ‡ minus earlier simulator (Kreitner et al. 2024) | -0.018 ± 0.001 → **down** | -0.009 ± 0.000 → **nothing** |
| `r2_units_all_svc` ‡ minus earlier simulator (Kreitner et al. 2024) | -0.004 ± 0.003 → **nothing** | -0.003 ± 0.001 → **nothing** |
| `r2_units_all_svc` ‡ minus `g1s_units_svc` ‡ | +0.014 ± 0.005 → **up** | +0.006 ± 0.001 → **nothing** |

### 4.5 Giarratano, k = 1 (RATE only; ‡ not clean for the project's pictures)

| start | FIRST TEST: score | minus scratch | RATE: score | minus scratch |
|---|---|---|---|---|
| from scratch | 0.774 ± 0.070 (0.002) | | 0.774 ± 0.070 (0.002; made again) | |
| null set (random curves) | 0.780 ± 0.060 | +0.006 ± 0.012 → **nothing** | 0.774 ± 0.055 | +0.001 ± 0.017 → **nothing** |
| earlier simulator (Kreitner et al. 2024) | 0.817 ± 0.028 | +0.044 ± 0.043 → **up** | 0.761 ± 0.076 | -0.013 ± 0.007 → **nothing** |
| `g1_units_svc` ‡ | 0.832 ± 0.024 | +0.058 ± 0.049 → **up** | 0.792 ± 0.055 | +0.018 ± 0.017 → **up** |
| `g1_sprouts_svc` ‡ | 0.832 ± 0.036 | +0.059 ± 0.035 → **up** | 0.784 ± 0.048 | +0.011 ± 0.024 → **nothing** |

| start | FIRST TEST: end loss minus scratch | on its training images minus scratch | higher loss / lower on training images in every draw | RATE: end loss minus scratch | on its training images minus scratch | higher loss / lower on training images in every draw |
|---|---|---|---|---|---|---|
| null set (random curves) | +0.031 | -0.010 | YES / no | -0.061 | +0.020 | no / no |
| earlier simulator (Kreitner et al. 2024) | +0.044 | -0.012 | YES / YES | -0.047 | +0.007 | no / no |
| `g1_units_svc` ‡ | +0.066 | -0.010 | YES / no | +0.003 | +0.001 | no / no |
| `g1_sprouts_svc` ‡ | +0.062 | -0.012 | YES / no | +0.006 | -0.005 | no / no |

| run | variant | minus | validation score: difference → reading | on its training images | end loss |
|---|---|---|---|---|---|
| null set (random curves) | RATE | the first test's run of the same start | -0.005 ± 0.005 → **nothing** † | +0.029 | -0.092 |
| earlier simulator (Kreitner et al. 2024) | RATE | the first test's run of the same start | -0.057 ± 0.048 → **down** † | +0.019 | -0.090 |
| `g1_units_svc` ‡ | RATE | the first test's run of the same start | -0.040 ± 0.033 → **down** † | +0.011 | -0.063 |
| `g1_sprouts_svc` ‡ | RATE | the first test's run of the same start | -0.048 ± 0.011 → **down** † | +0.007 | -0.056 |

| a minus b | FIRST TEST | RATE |
|---|---|---|
| earlier simulator (Kreitner et al. 2024) minus null set (random curves) | +0.038 ± 0.034 → **up** | -0.013 ± 0.024 → **nothing** |
| `g1_units_svc` ‡ minus null set (random curves) | +0.052 ± 0.041 → **up** | +0.018 ± 0.016 → **up** |
| `g1_sprouts_svc` ‡ minus null set (random curves) | +0.053 ± 0.027 → **up** | +0.010 ± 0.018 → **nothing** |
| `g1_units_svc` ‡ minus earlier simulator (Kreitner et al. 2024) | +0.014 ± 0.007 → **up** | +0.031 ± 0.021 → **nothing** |
| `g1_sprouts_svc` ‡ minus earlier simulator (Kreitner et al. 2024) | +0.015 ± 0.008 → **up** | +0.024 ± 0.029 → **nothing** |
| `g1_sprouts_svc` ‡ minus `g1_units_svc` ‡ | +0.000 ± 0.014 → **nothing** | -0.008 ± 0.008 → **nothing** |

### 4.6 Over k under RATE, and the loss over the run

| test | variant | a minus b | k = 1 | k = 20 | over k |
|---|---|---|---|---|---|
| ROSE-1 superficial | RATE | null set (random curves) minus from scratch | nothing | nothing | nothing |
| ROSE-1 superficial | RATE | earlier simulator (Kreitner et al. 2024) minus from scratch | nothing | nothing | nothing |
| ROSE-1 superficial | RATE | `g1s_units_svc` ‡ minus from scratch | nothing | nothing | nothing |
| ROSE-1 superficial | RATE | `r2_units_all_svc` ‡ minus from scratch | nothing | nothing | nothing |
| ROSE-1 superficial | RATE | earlier simulator (Kreitner et al. 2024) minus null set (random curves) | nothing | nothing | nothing |
| ROSE-1 superficial | RATE | `g1s_units_svc` ‡ minus null set (random curves) | nothing | nothing | nothing |
| ROSE-1 superficial | RATE | `r2_units_all_svc` ‡ minus null set (random curves) | nothing | nothing | nothing |
| ROSE-1 superficial | RATE | `g1s_units_svc` ‡ minus earlier simulator (Kreitner et al. 2024) | nothing | nothing | nothing |
| ROSE-1 superficial | RATE | `r2_units_all_svc` ‡ minus earlier simulator (Kreitner et al. 2024) | nothing | nothing | nothing |
| ROSE-1 superficial | RATE | `r2_units_all_svc` ‡ minus `g1s_units_svc` ‡ | nothing | nothing | nothing |
| Giarratano | RATE | null set (random curves) minus from scratch | nothing | nothing | nothing |
| Giarratano | RATE | earlier simulator (Kreitner et al. 2024) minus from scratch | nothing | nothing | nothing |
| Giarratano | RATE | `g1_units_svc` ‡ minus from scratch | up | nothing | at one k only |
| Giarratano | RATE | `g1_sprouts_svc` ‡ minus from scratch | nothing | nothing | nothing |
| Giarratano | RATE | earlier simulator (Kreitner et al. 2024) minus null set (random curves) | nothing | nothing | nothing |
| Giarratano | RATE | `g1_units_svc` ‡ minus null set (random curves) | up | nothing | at one k only |
| Giarratano | RATE | `g1_sprouts_svc` ‡ minus null set (random curves) | nothing | nothing | nothing |
| Giarratano | RATE | `g1_units_svc` ‡ minus earlier simulator (Kreitner et al. 2024) | nothing | nothing | nothing |
| Giarratano | RATE | `g1_sprouts_svc` ‡ minus earlier simulator (Kreitner et al. 2024) | nothing | nothing | nothing |
| Giarratano | RATE | `g1_sprouts_svc` ‡ minus `g1_units_svc` ‡ | nothing | nothing | nothing |

The mean loss in each fifth of the steps (mean over the draws; the first test's records hold no curve, so its constants appear only where a `base` cell was made again):

| test, k | run | steps | rate | mean loss in the 1st | 2nd | 3rd | 4th | 5th fifth of the steps | 19th twentieth | 20th twentieth |
|---|---|---|---|---|---|---|---|---|---|---|
| ROSE-1 superficial, 20 | first test's constants (base), from scratch | 1000 | 0.002 | 0.747 | 0.573 | 0.551 | 0.532 | 0.527 | 0.529 | 0.524 |
| ROSE-1 superficial, 20 | LONG, from scratch | 4000 | 0.002 | 0.635 | 0.533 | 0.521 | 0.507 | 0.499 | 0.498 | 0.497 |
| ROSE-1 superficial, 20 | SLOW, from scratch | 1000 | 0.0003 | 0.940 | 0.719 | 0.647 | 0.612 | 0.603 | 0.604 | 0.600 |
| ROSE-1 superficial, 20 | RATE, null set (random curves) | 1000 | 0.002 | 0.606 | 0.551 | 0.537 | 0.522 | 0.519 | 0.521 | 0.516 |
| ROSE-1 superficial, 20 | LONG, null set (random curves) | 4000 | 0.0003 | 0.595 | 0.533 | 0.525 | 0.517 | 0.513 | 0.512 | 0.512 |
| ROSE-1 superficial, 20 | RATE, earlier simulator (Kreitner et al. 2024) | 1000 | 0.002 | 0.571 | 0.543 | 0.533 | 0.518 | 0.516 | 0.518 | 0.512 |
| ROSE-1 superficial, 20 | LONG, earlier simulator (Kreitner et al. 2024) | 4000 | 0.0003 | 0.560 | 0.525 | 0.518 | 0.510 | 0.507 | 0.506 | 0.506 |
| ROSE-1 superficial, 20 | first test's constants (base), `g1s_units_svc` ‡ (1 draw) | 1000 | 0.0003 | 0.636 | 0.581 | 0.566 | 0.553 | 0.557 | 0.565 | 0.557 |
| ROSE-1 superficial, 20 | RATE, `g1s_units_svc` ‡ | 1000 | 0.002 | 0.606 | 0.560 | 0.543 | 0.527 | 0.524 | 0.527 | 0.520 |
| ROSE-1 superficial, 20 | LONG, `g1s_units_svc` ‡ | 4000 | 0.0003 | 0.595 | 0.539 | 0.528 | 0.518 | 0.514 | 0.513 | 0.513 |
| ROSE-1 superficial, 20 | RATE, `r2_units_all_svc` ‡ | 1000 | 0.002 | 0.593 | 0.554 | 0.539 | 0.523 | 0.520 | 0.522 | 0.516 |
| ROSE-1 superficial, 20 | LONG, `r2_units_all_svc` ‡ | 4000 | 0.0003 | 0.579 | 0.531 | 0.523 | 0.515 | 0.511 | 0.510 | 0.510 |
| ROSE-1 superficial, 1 | first test's constants (base), from scratch | 500 | 0.002 | 0.874 | 0.675 | 0.631 | 0.583 | 0.564 | 0.569 | 0.555 |
| ROSE-1 superficial, 1 | RATE, null set (random curves) | 500 | 0.002 | 0.642 | 0.569 | 0.553 | 0.545 | 0.537 | 0.543 | 0.529 |
| ROSE-1 superficial, 1 | RATE, earlier simulator (Kreitner et al. 2024) | 500 | 0.002 | 0.598 | 0.556 | 0.542 | 0.535 | 0.527 | 0.533 | 0.520 |
| ROSE-1 superficial, 1 | RATE, `g1s_units_svc` ‡ | 500 | 0.002 | 0.643 | 0.580 | 0.563 | 0.554 | 0.546 | 0.551 | 0.539 |
| ROSE-1 superficial, 1 | RATE, `r2_units_all_svc` ‡ | 500 | 0.002 | 0.628 | 0.571 | 0.552 | 0.543 | 0.535 | 0.540 | 0.527 |
| Giarratano, 20 | first test's constants (base), from scratch | 1000 | 0.002 | 0.694 | 0.460 | 0.416 | 0.402 | 0.395 | 0.385 | 0.396 |
| Giarratano, 20 | SLOW, from scratch | 1000 | 0.0003 | 0.863 | 0.582 | 0.506 | 0.476 | 0.465 | 0.458 | 0.465 |
| Giarratano, 20 | RATE, null set (random curves) | 1000 | 0.002 | 0.483 | 0.409 | 0.397 | 0.390 | 0.384 | 0.374 | 0.385 |
| Giarratano, 20 | RATE, earlier simulator (Kreitner et al. 2024) | 1000 | 0.002 | 0.447 | 0.422 | 0.396 | 0.388 | 0.382 | 0.372 | 0.384 |
| Giarratano, 20 | RATE, `g1_units_svc` ‡ | 1000 | 0.002 | 0.428 | 0.399 | 0.393 | 0.388 | 0.382 | 0.373 | 0.383 |
| Giarratano, 20 | RATE, `g1_sprouts_svc` ‡ | 1000 | 0.002 | 0.439 | 0.403 | 0.392 | 0.387 | 0.381 | 0.371 | 0.382 |
| Giarratano, 1 | first test's constants (base), from scratch | 500 | 0.002 | 0.682 | 0.387 | 0.335 | 0.304 | 0.288 | 0.286 | 0.286 |
| Giarratano, 1 | RATE, null set (random curves) | 500 | 0.002 | 0.398 | 0.326 | 0.277 | 0.243 | 0.228 | 0.226 | 0.224 |
| Giarratano, 1 | first test's constants (base), earlier simulator (Kreitner et al. 2024) (1 draw) | 500 | 0.0003 | 0.347 | 0.267 | 0.250 | 0.239 | 0.240 | 0.241 | 0.238 |
| Giarratano, 1 | RATE, earlier simulator (Kreitner et al. 2024) | 500 | 0.002 | 0.387 | 0.327 | 0.286 | 0.255 | 0.242 | 0.240 | 0.238 |
| Giarratano, 1 | RATE, `g1_units_svc` ‡ | 500 | 0.002 | 0.395 | 0.341 | 0.317 | 0.300 | 0.291 | 0.290 | 0.288 |
| Giarratano, 1 | RATE, `g1_sprouts_svc` ‡ | 500 | 0.002 | 0.400 | 0.340 | 0.317 | 0.301 | 0.294 | 0.292 | 0.292 |

What the curves add (descriptions; nothing is read from them by rule). Every run is flat over its last fifth, as the schedule makes it. The saved networks start far lower than training from scratch and are overtaken: on ROSE-1 superficial at k = 20 the null set at 0.0003 is ahead of training from scratch at 0.002 in the first fifth of the 4,000 LONG steps (0.595 against 0.635), level in the second (0.533) and behind from the third on (0.525 against 0.521, 0.513 against 0.499 at the end); at 1,000 steps and 0.002 the same start is ahead of scratch in every fifth. From scratch at 0.0003 (SLOW) the loss is still 0.07 above that of scratch at 0.002 when the schedule closes the run.

## 5. What the tables say by the rule

**The copy.** 14 of 14 `base` cells are the first test's records again (12 runs from scratch, 2 from a saved network). The runs from scratch that RATE and SLOW are held against are therefore the first test's own.

**Twenty labels, ROSE-1 superficial (‡ not clean for the project's pictures).**

- RATE: all four starts read **nothing** against scratch. For the null set and `g1s_units_svc` ‡, which the first test read down: *the cost that the first test read is not read under RATE*. The share of the first test's deficit that is gone: 119 %, 173 %, 94 %, 124 %.
- LONG: the null set and `g1s_units_svc` ‡ read **down** and still fit their own training images worse than scratch in every draw: by addendum 5.4 *still below scratch, and LONG has not taken the handicap out; not decided between a slow training and a worse start*. The earlier simulator and `r2_units_all_svc` ‡ read **nothing**. Share gone: 13 %, 19 %, 38 %, -1 %.
- Two variants, one answer: for the earlier simulator and `r2_units_all_svc` ‡ the variants agree: **no difference to training from scratch is shown at twenty labels**. For the null set and `g1s_units_svc` ‡ they do not agree, and by the rule the answer is **"it depends on how the handicap is taken out"**. The tables say which variant took it out: under RATE the end loss of every start is below that of scratch in every draw; under LONG every start is behind in end loss and on its training images in every draw, as in the first test.
- The verdict of 5.4: (b) holds, 4 of 4 starts are mended under RATE; (a) does not, SLOW minus `base` from scratch is -0.0098 where the floor is 0.0100. **By the rule: "the higher rate mends the starts, but the control does not show what the rate costs by itself."**
- Between two starts nothing reads under RATE or under LONG. The first test's two readings between starts at k = 20 are gone under both: "the old label above the stricter label" (+0.010, up) is +0.003 and +0.003; "the stricter label below the earlier simulator" (-0.012, down) is -0.005 and -0.007.
- Rule 7 of the first addendum: no gain reads, so nothing speaks for better use of labels.

**Twenty labels, Giarratano (‡ not clean; RATE only, so every statement here rests on one variant).** Nothing reads against scratch, as nothing did in the first test; the four starts move up against their own run at 0.0003 in 12 of 12 draws, by 0.2 to 0.6 points (†, each under the floor), and stand 0.0 to 0.4 points under scratch. The verdict is the same as on ROSE-1: (b) 4 of 4, (a) -0.0098 against a floor of 0.0100.

**One label (RATE only).**

- ROSE-1 superficial: every start RISES against its own run at 0.0003 (†: +0.015, +0.010, +0.019, +0.011; each reads up). So the low rate is no protection there. Against scratch nothing reads (+0.006, +0.009, -0.000, +0.006); the cost that the first test read for `g1s_units_svc` ‡ is not read. Between two starts nothing reads either: the first test's three readings between starts at k = 1 (the stricter label below the null set, -0.010, and below the earlier simulator, -0.018; the old label above it, +0.014) are -0.006, -0.009 and +0.006 under RATE.
- Giarratano: the three simulators FALL against their own run at 0.0003 (†: -0.057, -0.040, -0.048; each reads down; the null set -0.006, nothing). By addendum 5.4 *the low rate is a protection there, not a handicap, and the first test's reading at k = 1 is the one to keep* (the earlier simulator and both sets of the project above scratch by 4.4 to 5.9 points at 0.0003). Under RATE itself `g1_units_svc` ‡ still reads **up** against scratch (+0.018 ± 0.017) and against the null set (+0.018); the other starts read nothing.

**Over k under RATE (k = 1 and 20).** Nothing is carried, in either direction, on either test. At one k only: `g1_units_svc` ‡ above scratch and above the null set on Giarratano at k = 1; by rule 7 that gain is "no more than a saving of training time" (it is not there at k = 20 and is under 0.040).

**The owner's four questions (rule 9 of the first addendum), with the rates equal.** Does starting from a set of the project beat starting from nothing? Not carried on either test; at one k only for `g1_units_svc` ‡ on Giarratano. Does it teach more than random curves? Not carried; the same one cell. Is it the better start than the earlier simulator? Nothing reads. Which of the project's two sets is the better start? Nothing reads on either test.

## 6. What they cannot say

- **Three draws**, which at k = 20 share most of their images (20 of 25 on ROSE-1, 20 of 21 regions on Giarratano): their spread is mostly the seed's, which is why differences of a tenth of a point come out with one sign. They show a direction, not a size.
- **Five and nine validation images** of one instrument each.
- **One small network** (118,305 parameters), for which pre-training may have little to give. On ROSE-1 superficial even 4,000 steps from scratch leave the network at a Dice of 0.80 on the very 20 images it trained on (0.78 after 1,000): what is short there is the network, not the labels, and a start can then matter only through how fast it is trained. A larger network could read differently in either direction.
- **The constants were chosen after the first test was seen**, on the cells where the suspicion was found, and the scores are of the same validation images. That the first test's deficits vanish here is no independent confirmation; it is what the same pictures say when one number is changed.
- **Two ways of taking the handicap out, not the best rate for each start.** No rate was tuned. A rate between 0.0003 and 0.002, a rate by k, or layer-wise rates could do better than either variant, at k = 1 above all.
- **What was not run**: OCTA-500 (the only test whose validation part is clean for the project's pictures) and ROSE-1 deep; k = 5; LONG on Giarratano and at k = 1; SLOW at k = 1.
- **One training per start** (seed 0); `g1s_units_svc` has no second training. The floor of a point stands in for what a second training would move; the first test's verifier measured two trainings of one set 0.1 to 1.7 points apart on these validation parts before any label.
- **Not clean for the project's pictures** (ROSE-1 and Giarratano; see the top), which would favour the project's sets; and the rate 0.0003 was itself chosen on the validation part of Giarratano.
- **Not the test parts.** Whatever this shows is to be confirmed once, on the test parts, with rules fixed first.

## 7. What I changed after seeing a number of this experiment

- **Nothing that decides a number or a reading.** `addendum.md` is the file that was fixed at 04:50:02 (same SHA-256); the six files whose SHA-256 every record carries were last changed between 04:32 and 04:36 and one version of them is among the 83 records; the table maker `fr_tables.py` was last changed at 04:43, before the addendum was fixed; the second computation `fr_check.py` at 04:54, before I had read any number of a variant (the first table was written at 05:15, and I read it at 05:16).
- **No cell was added, repeated or left out**, no start exchanged, no rule changed. The verdict of addendum 5.4 misses its condition (a) by 0.0002 on both tests; I did not move the floor or reword the rule.
- **Written after the first numbers were seen**, and deciding nothing: `code/fr_rows.py` (05:41; the rows of the summary that is handed on), `code/fr_peek.py` (06:28; prints one block of `results.json` for the log), and the text of this answer (sections 0, 5, 7, 8, 10 after the last block). `code/fr_answer.py` (written 04:55) sets the tables into the text; at 06:37 I changed it to print the table maker's sentences with "training from scratch" where they say "from scratch" (wording only; `results.md` keeps the table maker's own words).
- **In the log**: two headings carried a time one or two minutes ahead of the clock and were set right (05:31, 05:42).
- **My expectations, written at 04:50 before the first training, and what came**: the three planted cells would give the first test's records again (they did); SLOW would lie 2 to 6 points under scratch on ROSE-1 and 1 to 4 on Giarratano (WRONG: 1.0 point on both); RATE at k = 20 would bring every start within half a point of scratch, nothing down, nothing up (held); LONG would lift everything, leave the slow runs 0.3 to 1.0 points behind and disagree with RATE for `g1s_units_svc` and the null set (held; scratch gained 1.4 points where I had guessed one); at k = 1 the Giarratano gains would shrink to about nothing (held but for `g1_units_svc`, which keeps 1.8 points) and on ROSE-1 little would change (WRONG: every start moved up by a point or two).

## 8. My reading for the owner

**With many labels (twenty): no help, and no harm.** When a network that was pre-trained on simulated pictures is trained on at the same rate as a network that starts from nothing, it ends within a few tenths of a point of it, on both kinds of label that were run: thick vessels as pixels with capillaries as lines (ROSE-1 superficial) and every visible vessel (Giarratano). That is true of the project's sets, of the earlier simulator and of random curves alike. The two points that `g1s_units_svc` cost on ROSE-1 superficial in the first test, and the one point of the null set, were costs of the protocol's slow rate, not of the pictures: a network from scratch loses the same point when it is slowed in the same way, and four times the steps do not buy it back for the slow runs. So the first test's sentence "with twenty labels pre-training does not help" stands, and its sentence "on ROSE-1 superficial it hurts" does not: that was the schedule.

How I weigh the two variants, which the rule alone leaves at "it depends" for two starts. Four comparisons exist on ROSE-1 superficial at k = 20 (section 4.2). Where the two rates are UNEQUAL, every start is behind scratch, whether the runs have 1,000 steps (the first test: -1.2, -0.6, -1.8, -0.8 points) or 4,000 (LONG: -1.0, -0.5, -1.1, -0.8). Where the rates are EQUAL, three starts of four are level with scratch or a few tenths above it, whether both run at 0.002 (RATE: +0.2, +0.4, -0.1, +0.2) or both at 0.0003 (the first test's start against SLOW scratch, †: -0.2, +0.4, -0.8, +0.2). The gap follows the rate, not the start. LONG keeps the rates 6.7 to 1 apart and therefore keeps the gap; it is no evidence for a worse start. What it does show is worth having: with this network, how long and how fast it is trained decides more than where it starts. Four times the steps are worth 1.4 points from scratch; the start is worth at most 0.4 either way.

**With few labels (one): it depends on the label, and the rate that is right at twenty is wrong at one on Giarratano.**

- Giarratano (every visible vessel, regions of 0.9 mm): pre-training on the project's sets helps with one labelled region, and it needs the SLOW rate to do so: 5.8 and 5.9 points above scratch at 0.0003 (the first test), 1.8 and 1.1 at 0.002, of which only the first still reads. The first test's verifier adds a limit that I pass on: these networks score more before the one label than after it, and half of the gain is one foveal draw.
- ROSE-1 superficial (capillaries as lines): no help that the rule reads at either rate. At the slow rate every start is below scratch; at the fast rate three of four stand 0.6 to 0.9 points above it in every draw, under the floor, and the project's `r2_units_all_svc` (+0.6) is no further ahead than random curves (+0.6) or the earlier simulator (+0.9).
- OCTA-500 (large vessels) and ROSE-1 deep were not run here. For them the first test's reading stands: on OCTA-500, the one test whose validation part is clean for the project's pictures, the lumen-label set is above scratch at k = 1 and 5 and level at 20, and its records show the handicap's signature at k = 20 for the null set only.

**Where does it still hurt?** Nowhere, by the rule, once the rates are equal. Two things lean the same way and are too small to read: `g1s_units_svc`, the stricter new label, is the last of the four starts on ROSE-1 superficial in every comparison (behind the earlier simulator by 0.5 points at k = 20 and 0.9 at k = 1 in every draw; behind scratch at the equal low rate by 0.8); and it and `g1_units_svc` are the only two starts of eight that still fit their own training images worse than scratch at the equal rate. Counted for `g1s_units_svc` at k = 20: 1.8 points under scratch in the first test, 0.8 when both run at 0.0003 (†), 0.1 when both run at 0.002. All of these leftovers are less than what two trainings of one set lie apart, and each start is one training. And one thing does hurt, which is not a set: with one labelled Giarratano region the fast rate wipes out 4 to 6 points of what a pre-trained network knew.

**What I would take from this** (proposals; the choice is the owner's, and it belongs in a new addendum before any test part is opened):

1. Do not read a difference to scratch at k = 20 from an arm that was trained at 0.0003. For the final comparison, hold a pre-trained arm at the rate of training from scratch beside the 0.0003 arm (the first test's verifier asks for the same in its point 6), or fix one rate per k on training-side data; and keep SLOW beside them as the yardstick of what the rate does alone.
2. The first test's sentences that `g1s_units_svc` is "a worse start than scratch" and that the null set "costs a point" on ROSE-1 superficial need the words "at the protocol's rate for training further"; with the rates equal neither is read. Its readings at k = 1 on Giarratano and everything on OCTA-500 and ROSE-1 deep are untouched by this experiment.
3. The claim that the simulated eyes are worth something for pre-training rests, after this, where it rested before: on few labels (Giarratano at k = 1, OCTA-500 at k = 1 and 5) and on the score before any label. At twenty labels this small network (118,305 parameters; it cannot fit its own 20 ROSE-1 training images beyond a Dice of 0.80 after 4,000 steps) has no use for a start. Whether a larger network has is a question this harness cannot answer as it stands.

All of it under the limits of section 6: three draws, five and nine validation images, one training per start, validation parts that are not clean for the project's pictures, constants chosen after the first test was seen, nothing confirmed on a test part.

## 9. How it ran, and what was checked

- Records: 83 of 83 cells of the plan have a sound record (83 files; missing: 0; not sound: 0); 1 version of the code among them. Each was checked for the addendum's SHA-256, the scored images (exactly the validation part), the trained images (the draw, of the training part), steps, rate, seed, threads, window and batch by its variant, the saved network, the losses of every step, and that no network was kept.
- `base` cells: 14 of 14 are the first test's record again, field by field (25 fields, the per-image scores of both grids among them).
- Second computation (`code/fr_check.py`, which shares no code with the table maker and writes the rule out again): 49 of 49 score rows, 121 of 121 paired differences and 121 of 121 readings agree with `results.json`.
- The queue: 80 of 80 jobs ended in order, 0 failed, 3 gave way to another queue in their first seconds, 0 found the machine busy; 93.2 minutes of jobs; jobs beside which another process with PyTorch was seen: 0.
- Files under this folder that could hold a network or a picture (.pt, .pth, .npy, .npz, .png, .tif, .bmp): 0.

- The planted tests before the queue: 137 of 137 checks in six sections (`tests_out/results.json`): the guards (the first test's file, byte for byte) refuse a test part through both doors of the harness, 24 paths before a file is touched, a validation image and a test image among the trained; the real function refuses, before any training, a record under another addendum, a cell, variant, test, start or draw that the plan does not have, a validation image and a test identifier planted as draws, a scored picture trained on under another name, a saved network that is not the addendum's; the queue refuses to start without an addendum and beside a record of another addendum; the table maker gives numbers worked out by hand on hand-made records; and three cells with the first test's constants gave its records again to the last digit (ROSE-1 superficial k = 20 draw 0 from scratch 0.761413 and from `g1s_units_svc` ‡ 0.743321; Giarratano k = 1 draw 0 from the earlier simulator 0.786599).
- A slip of mine in a planted test, disclosed in the addendum (section 7) and the log (04:49): its first run called the harness's own `few_labels()` for a cell that has a record in `eval/runs`, and the harness handed that record (the protocol's run on the TEST part of Giarratano, k = 1, draw 0, from scratch) back to the test process, which dropped it unprinted. No test image was opened, read, listed or scored. The test was mended before the addendum was fixed.
- The queue ran once, from 04:53:11 to 06:33:10 UTC: 80 trainings in 100.0 minutes (93.2 minutes of jobs; the plan's estimate for these 80 was about 95), none failed. It waited 6.2 minutes in all for the trainings of the first test's verifier and three times ended a job of its own in its first seconds because the verifier's had started in the same second (05:07:35, 05:10:54, 05:12:19; each was run again from its start and has its record). Beyond those seconds no training of mine ran beside another one, by my log and by the verifier's. Every job stayed under 465 MB.
- The columns FIRST TEST of my tables are computed from the first test's records by the first test's rule: all 40 rows of them (16 against scratch, 24 between starts) agree with the first test's own `results.json` in every per-draw value, mean and reading.
- The first test's verifier reported at 05:18 (`eval/few_dev/verify/few_verify.md`); I read it in full at 05:29; at 06:35, before writing this, the file was unchanged (written 05:18:58). It finds no fault in the code that I copied (no leak; all 196 records sound; every table computed again; eight trainings made again to the last digit), so nothing in my copy was mended. Its statement 4 ("with twenty labelled images nothing is gained on the three tests with mask labels") stands and it leaves open "whether the costs are the starts' or the slower rate's": that is what this experiment answers for ROSE-1 superficial and Giarratano.
- Notes from the coordinator: one, of 05:15 (a process of another stage killed by the kernel at 05:06:14). No job of mine died; the one that was running then ended in order with its record.
- ROSE: numbers only. No picture, label, array or network of any set was written by this stage, into this folder or into `restricted/`.

## 10. Not done

- Not run, by the cut that the addendum fixed: OCTA-500 and ROSE-1 deep; k = 5; LONG on Giarratano and at k = 1; SLOW at k = 1. Nothing is said here about them.
- Not confirmed on any test part; no test part was opened, read, listed or scored.
- No rate was tuned and none between 0.0003 and 0.002 was tried; no second training of any start; no other network.
- No significance test: the readings are the fixed rule on three per-draw differences (a cell without any difference passes "one sign, mean above spread" in 21 of 100 cases).
- I did not check for myself where the renderer's reference was fitted (passed on; the first test's verifier read it at the source), nor the first test's records beyond the 14 cells that I made again (of its tables I computed again the 40 rows that stand beside mine).
- The first test's `results.md` is not touched; the two sentences of it that this experiment bears on are named in section 8, point 2.
- No chart was made.
