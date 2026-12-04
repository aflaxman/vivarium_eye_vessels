# The few-label test in its development form: tables

Written 2026-12-04 02:28:15 UTC by `code/fd_tables.py` from the records in `runs/` that carry the SHA-256 of the addendum (`80d890c5ff539046fa33e98ac226d373ac1075ef2072e37c2c43c1945dc17590`): 14 of 14 jobs of the plan have a record.

Development form: k real labelled images of the real TRAINING part, scored on the real VALIDATION part alone. No test image was opened. A table per test; there is no number across tests. How a cell is read is fixed in `addendum.md` and computed here, not chosen: **up / down** = the three per-draw differences have one sign, their mean is above their spread and not under the floor, and all of that holds with the wider threshold grid too; **nothing** = anything less. With three draws a cell passes the first two conditions by chance about once in 5 cells when there is no difference at all (addendum), so a single cell is weak: read what is CARRIED over two or more k. A gain over scratch of a point or two at equal steps is partly a saving of training time (protocol, end of section 7).

## Giarratano: every visible vessel (Dice)

Scored on the 9 validation images (22 to 30); Dice, mean over those images. Three draws of the k training images (k = 1); the same draw and the same seed for every start. Marks: * n = the threshold sits at an end of the grid in n draws; ^c n = n runs of the cell have a network with a ceiling; ^0 n = n runs mark nothing on a validation picture.

The validation part of this set is NOT clean for the PICTURES of the project's own sets (marked ‡): the renderer's AngioVue numbers were fitted on all 30 scans of the ROSE-1 train folder and the stroke of its `all` label was set on Giarratano regions 1 to 30, training and validation parts alike (round2/judging/transfer/verify.md, section 6, point 4; passed on unverified). Every validation number of a ‡ start on this set stands under that.

**1. Dice of every start** (mean ± SD over the draws; in brackets draw 0 / 1 / 2; * a threshold at an end of the harness's grid in that many draws)

| start | before any real label (its threshold) | k = 1 |
|---|---|---|
| from scratch | - | 0.602 ± 0.175 (0.400 / 0.717 / 0.688) |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 0.823 (0.5) | 0.831 ± 0.006 (0.838 / 0.830 / 0.825) |

**2. Pre-trained minus from scratch, on the same draw** (Dice; floor 0.010)

| a minus b | k = 1: mean ± SD (draw 0 / 1 / 2) → reading | over k |
|---|---|---|
| earlier simulator `kreitner` (Kreitner et al. 2024) minus from scratch | +0.229 ± 0.181 (+0.437 / +0.113 / +0.137) → **up** | at one k only |

Better use of labels, or a saving of training time (protocol, end of section 7; the rule of the addendum):

- earlier simulator `kreitner` (Kreitner et al. 2024): speaks for better use of labels: the gain remains at k = 1 and the gain is well above a point or two at k = [1]

**4. The same with the wider threshold grid** (0.002 to 0.998, the threshold still from the k images; Dice; mean ± SD over the draws)

| | k = 1 |
|---|---|
| from scratch | 0.602 ± 0.175 |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 0.831 ± 0.006 |
| earlier simulator `kreitner` (Kreitner et al. 2024) minus from scratch | +0.229 ± 0.181 (+0.437 / +0.113 / +0.137) |

**5. Beside the score** (means over the draws; thresholds per draw; the output check: highest output of the network on the validation pictures and the share of pixels that have it)

| start | k | thresholds (harness grid; wider grid) | clDice | cl-F1@1 | marked | labelled | highest output per draw | share of pixels at it | after k labels minus before any |
|---|---|---|---|---|---|---|---|---|---|
| from scratch | 1 | 0.45 / 0.45 / 0.5; 0.45 / 0.45 / 0.5 | 0.631 | 0.647 | 0.411 | 0.371 | 0.5680 / 0.6909 / 0.8382 | 1.3e-05 / 1.3e-05 / 1.3e-05 | - |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 0 | 0.5 | 0.851 | 0.907 | 0.384 | 0.371 | 1.0000 | 1.3e-05 | |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 1 | 0.25 / 0.4 / 0.5; 0.25 / 0.4 / 0.5 | 0.857 | 0.909 | 0.404 | 0.371 | 1.0000 / 1.0000 / 1.0000 | 1.3e-05 / 1.3e-05 / 1.3e-05 | +0.008 |

## ROSE-1 deep: centre lines around the avascular zone (cl-F1 within 3 px)

Scored on the 5 validation images (train_26 to train_30); cl-F1@3, mean over those images. Three draws of the k training images (k = 5); the same draw and the same seed for every start. Marks: * n = the threshold sits at an end of the grid in n draws; ^c n = n runs of the cell have a network with a ceiling; ^0 n = n runs mark nothing on a validation picture.

The validation part of this set is NOT clean for the PICTURES of the project's own sets (marked ‡): the renderer's AngioVue numbers were fitted on all 30 scans of the ROSE-1 train folder and the stroke of its `all` label was set on Giarratano regions 1 to 30, training and validation parts alike (round2/judging/transfer/verify.md, section 6, point 4; passed on unverified). Every validation number of a ‡ start on this set stands under that.

**1. cl-F1@3 of every start** (mean ± SD over the draws; in brackets draw 0 / 1 / 2; * a threshold at an end of the harness's grid in that many draws)

| start | before any real label (its threshold) | k = 5 |
|---|---|---|
| from scratch | - | 0.138 ± 0.013 (0.125 / 0.151 / 0.138) |
| `g1_units_dvc` ‡ | 0.582 (0.85) | 0.555 ± 0.047 (0.590 / 0.502 / 0.573) |

**2. Pre-trained minus from scratch, on the same draw** (cl-F1@3; floor 0.030)

| a minus b | k = 5: mean ± SD (draw 0 / 1 / 2) → reading | over k |
|---|---|---|
| `g1_units_dvc` ‡ minus from scratch | +0.417 ± 0.059 (+0.465 / +0.351 / +0.435) → **up** | at one k only |

Better use of labels, or a saving of training time (protocol, end of section 7; the rule of the addendum):

- `g1_units_dvc` ‡: not read on this test: the from-scratch runs are not a sound yardstick here (addendum)

**4. The same with the wider threshold grid** (0.002 to 0.998, the threshold still from the k images; cl-F1@3; mean ± SD over the draws)

| | k = 5 |
|---|---|
| from scratch | 0.138 ± 0.013 |
| `g1_units_dvc` ‡ | 0.555 ± 0.047 |
| `g1_units_dvc` ‡ minus from scratch | +0.417 ± 0.059 (+0.465 / +0.351 / +0.435) |

**5. Beside the score** (means over the draws; thresholds per draw; the output check: highest output of the network on the validation pictures and the share of pixels that have it)

| start | k | thresholds (harness grid; wider grid) | cl-rec@3 | cl-prec@3 | cl-F1@3 in zone | cl-rec@1 | marked in zone | marked | labelled | highest output per draw | share of pixels at it | after k labels minus before any |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| from scratch | 5 | 0.15 / 0.15 / 0.25; 0.15 / 0.15 / 0.25 | 0.420 | 0.084 | 0.346 | 0.170 | 0.961 | 0.992 | 0.031 | 0.5143 / 0.4453 / 0.4730 | 2.2e-06 / 2.2e-06 / 2.2e-06 | - |
| `g1_units_dvc` ‡ | 0 | 0.85 | 0.728 | 0.493 | 0.748 | 0.594 | 0.207 | 0.039 | 0.031 | 0.9841 | 2.2e-06 | |
| `g1_units_dvc` ‡ | 5 | 0.85 / 0.9 / 0.85; 0.85 / 0.9 / 0.85 | 0.677 | 0.493 | 0.716 | 0.516 | 0.174 | 0.034 | 0.031 | 0.9835 / 0.9871 / 0.9855 | 2.2e-06 / 2.2e-06 / 2.2e-06 | -0.027 |

