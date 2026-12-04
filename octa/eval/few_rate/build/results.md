# The second few-label experiment (is 'no help at twenty labels' a slower fine-tuning?): tables

Written 2026-12-04 06:33:09 UTC by `code/fr_tables.py` from the records in `runs/` that carry the SHA-256 of this experiment's addendum (`0df52a6dc423f4b83f8d86eceacc6ae8dd3231bbbc20908c554cf5177daf6794`): 83 of 83 jobs of the plan have a record. Beside them: 60 records of the first test (`eval/few_dev/runs/`, addendum `83fdcc919765...`), read and not changed.

This experiment was designed AFTER the first test's numbers were seen (addendum, section 1). Its records are never pooled with the first test's: a difference that is read by the rule is formed between two records of this experiment (RATE, LONG, SLOW, base) or between two records of the first test (column FIRST TEST). † marks a number formed between a record of this experiment and one of the first test (same draw, same seed, one thing changed): a description, with the reading the same criteria would give. Validation parts only; no test image was opened. A table per test and k; no number across tests.

Variants: **RATE** = a pre-trained start continued at 0.002 (the rate of training from scratch) for the first test's steps; its run from scratch is the first test's own cell, made again here (`base`). **LONG** = the first test's rates (scratch 0.002, start 0.0003) for four times the steps, both kinds of run. **SLOW** = from scratch at 0.0003 for the first test's steps (what the rate does by itself). The reading of a cell is the first test's rule, unchanged: **up / down** = the three per-draw differences have one sign, their mean is above their spread and not under the floor, and the same holds with the wider threshold grid; **nothing** = anything less. With three draws a cell passes the first two conditions by chance about once in five cells when there is no difference at all, so a single cell is weak. Marks: * n = the threshold sits at an end of the grid in n draws; ^c n = n runs have a network with a ceiling; ^0 n = n runs mark nothing on a validation picture.

## Overview: start minus from scratch under the same variant (mean of three draws → reading)

| test | k | start | FIRST TEST | RATE | LONG | share of the first test's deficit that is gone: RATE / LONG | the variants agree |
|---|---|---|---|---|---|---|---|
| ROSE-1 superficial | 20 | NULL SET `nullcurves` | -0.012 → down | +0.002 → nothing | -0.010 → down | 119% / 13% | NO |
| ROSE-1 superficial | 20 | earlier simulator `kreitner` | -0.006 → nothing | +0.004 → nothing | -0.005 → nothing | 173% / 19% | yes |
| ROSE-1 superficial | 20 | `g1s_units_svc` ‡ | -0.018 → down | -0.001 → nothing | -0.011 → down | 94% / 38% | NO |
| ROSE-1 superficial | 20 | `r2_units_all_svc` ‡ | -0.008 → nothing | +0.002 → nothing | -0.008 → nothing | 124% / -1% | yes |
| ROSE-1 superficial | 1 | NULL SET `nullcurves` | -0.009 → nothing | +0.006 → nothing | not run | 166% / - | - |
| ROSE-1 superficial | 1 | earlier simulator `kreitner` | -0.001 → nothing | +0.009 → nothing | not run | - / - | - |
| ROSE-1 superficial | 1 | `g1s_units_svc` ‡ | -0.019 → down | -0.000 → nothing | not run | 99% / - | - |
| ROSE-1 superficial | 1 | `r2_units_all_svc` ‡ | -0.005 → nothing | +0.006 → nothing | not run | 223% / - | - |
| Giarratano | 20 | NULL SET `nullcurves` | -0.006 → nothing | -0.000 → nothing | not run | 92% / - | - |
| Giarratano | 20 | earlier simulator `kreitner` | -0.006 → nothing | -0.001 → nothing | not run | 88% / - | - |
| Giarratano | 20 | `g1_units_svc` ‡ | -0.009 → nothing | -0.004 → nothing | not run | 54% / - | - |
| Giarratano | 20 | `g1_sprouts_svc` ‡ | -0.004 → nothing | -0.002 → nothing | not run | 51% / - | - |
| Giarratano | 1 | NULL SET `nullcurves` | +0.006 → nothing | +0.001 → nothing | not run | - / - | - |
| Giarratano | 1 | earlier simulator `kreitner` | +0.044 → up | -0.013 → nothing | not run | - / - | - |
| Giarratano | 1 | `g1_units_svc` ‡ | +0.058 → up | +0.018 → up | not run | - / - | - |
| Giarratano | 1 | `g1_sprouts_svc` ‡ | +0.059 → up | +0.011 → nothing | not run | - / - | - |

The share is formed only where the first test's three differences to scratch are all negative: 1 minus (the variant's mean difference) / (the first test's). Above 100 % means the start is ahead of scratch under the variant; it is a description, and where the first test's difference was under the floor it is a share of very little.

## Over k (carried = the same direction at both k that the variant has on the test)

| test | variant | a minus b | readings by k | over k |
|---|---|---|---|---|
| ROSE-1 superficial | RATE | NULL SET `nullcurves` minus from scratch | k = 1: nothing, k = 20: nothing | nothing |
| ROSE-1 superficial | RATE | earlier simulator `kreitner` minus from scratch | k = 1: nothing, k = 20: nothing | nothing |
| ROSE-1 superficial | RATE | `g1s_units_svc` ‡ minus from scratch | k = 1: nothing, k = 20: nothing | nothing |
| ROSE-1 superficial | RATE | `r2_units_all_svc` ‡ minus from scratch | k = 1: nothing, k = 20: nothing | nothing |
| ROSE-1 superficial | RATE | earlier simulator `kreitner` minus NULL SET `nullcurves` | k = 1: nothing, k = 20: nothing | nothing |
| ROSE-1 superficial | RATE | `g1s_units_svc` ‡ minus NULL SET `nullcurves` | k = 1: nothing, k = 20: nothing | nothing |
| ROSE-1 superficial | RATE | `r2_units_all_svc` ‡ minus NULL SET `nullcurves` | k = 1: nothing, k = 20: nothing | nothing |
| ROSE-1 superficial | RATE | `g1s_units_svc` ‡ minus earlier simulator `kreitner` | k = 1: nothing, k = 20: nothing | nothing |
| ROSE-1 superficial | RATE | `r2_units_all_svc` ‡ minus earlier simulator `kreitner` | k = 1: nothing, k = 20: nothing | nothing |
| ROSE-1 superficial | RATE | `r2_units_all_svc` ‡ minus `g1s_units_svc` ‡ | k = 1: nothing, k = 20: nothing | nothing |
| Giarratano | RATE | NULL SET `nullcurves` minus from scratch | k = 1: nothing, k = 20: nothing | nothing |
| Giarratano | RATE | earlier simulator `kreitner` minus from scratch | k = 1: nothing, k = 20: nothing | nothing |
| Giarratano | RATE | `g1_units_svc` ‡ minus from scratch | k = 1: up, k = 20: nothing | at one k only |
| Giarratano | RATE | `g1_sprouts_svc` ‡ minus from scratch | k = 1: nothing, k = 20: nothing | nothing |
| Giarratano | RATE | earlier simulator `kreitner` minus NULL SET `nullcurves` | k = 1: nothing, k = 20: nothing | nothing |
| Giarratano | RATE | `g1_units_svc` ‡ minus NULL SET `nullcurves` | k = 1: up, k = 20: nothing | at one k only |
| Giarratano | RATE | `g1_sprouts_svc` ‡ minus NULL SET `nullcurves` | k = 1: nothing, k = 20: nothing | nothing |
| Giarratano | RATE | `g1_units_svc` ‡ minus earlier simulator `kreitner` | k = 1: nothing, k = 20: nothing | nothing |
| Giarratano | RATE | `g1_sprouts_svc` ‡ minus earlier simulator `kreitner` | k = 1: nothing, k = 20: nothing | nothing |
| Giarratano | RATE | `g1_sprouts_svc` ‡ minus `g1_units_svc` ‡ | k = 1: nothing, k = 20: nothing | nothing |

## Better use of labels, or a saving of training time (rule 7 of the first addendum, applied to each variant)

- ROSE-1 superficial, RATE, NULL SET `nullcurves`: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- ROSE-1 superficial, RATE, earlier simulator `kreitner`: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- ROSE-1 superficial, RATE, `g1s_units_svc` ‡: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- ROSE-1 superficial, RATE, `r2_units_all_svc` ‡: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- ROSE-1 superficial, LONG, NULL SET `nullcurves`: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- ROSE-1 superficial, LONG, earlier simulator `kreitner`: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- ROSE-1 superficial, LONG, `g1s_units_svc` ‡: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- ROSE-1 superficial, LONG, `r2_units_all_svc` ‡: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- Giarratano, RATE, NULL SET `nullcurves`: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- Giarratano, RATE, earlier simulator `kreitner`: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- Giarratano, RATE, `g1_units_svc` ‡: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- Giarratano, RATE, `g1_sprouts_svc` ‡: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)

## ROSE-1 superficial: thick vessels as pixels and thin ones as lines (Dice), k = 20

Scored on the 5 validation images (train_26 to train_30); Dice, mean over those images; three draws of the k training images, the first test's (same images, same seed). Variants run here: RATE, LONG, SLOW. Floor 0.010.

The validation part of this set is NOT clean for the PICTURES of the project's own sets (marked ‡): the renderer's AngioVue numbers were fitted on all 30 scans of the ROSE-1 train folder and the stroke of its `all` label was set on Giarratano regions 1 to 30, training and validation parts alike (round2/judging/transfer/verify.md, section 6, point 4; passed on unverified). Every validation number of a ‡ start on this set stands under that.

**0. The first test's cells made again here (`base`)**: 4 of 4 made; 4 of 4 identical to the first test's record (threshold, score on the trained images, every score of every validation image on both grids, first and last loss, the output check).

- `g1s_units_svc` ‡, draw 0: IDENTICAL (Dice 0.743321)
- from scratch, draw 0: IDENTICAL (Dice 0.761413)
- from scratch, draw 1: IDENTICAL (Dice 0.762095)
- from scratch, draw 2: IDENTICAL (Dice 0.760997)

**1. Dice on the validation part** (mean ± SD over the draws; in brackets draw 0 / 1 / 2)

| start | FIRST TEST (scratch 0.002; start 0.0003) | RATE (start 0.002; scratch = base, made again here) | LONG (4 x steps) | SLOW (scratch 0.0003) |
|---|---|---|---|---|
| from scratch | 0.762 ± 0.001 (0.761 / 0.762 / 0.761) | 0.762 ± 0.001 (0.761 / 0.762 / 0.761) | 0.776 ± 0.001 (0.775 / 0.777 / 0.776) | 0.752 ± 0.002 (0.750 / 0.752 / 0.753) |
| NULL SET `nullcurves` | 0.750 ± 0.000 (0.749 / 0.750 / 0.750) | 0.764 ± 0.001 (0.764 / 0.765 / 0.763) | 0.766 ± 0.000 (0.765 / 0.766 / 0.765) | - |
| earlier simulator `kreitner` | 0.756 ± 0.001 (0.756 / 0.755 / 0.756) | 0.766 ± 0.000 (0.765 / 0.766 / 0.766) | 0.771 ± 0.000 (0.771 / 0.771 / 0.772) | - |
| `g1s_units_svc` ‡ | 0.743 ± 0.000 (0.743 / 0.744 / 0.743) | 0.760 ± 0.001 (0.760 / 0.761 / 0.760) | 0.765 ± 0.000 (0.764 / 0.765 / 0.764) | - |
| `r2_units_all_svc` ‡ | 0.753 ± 0.000 (0.754 / 0.753 / 0.753) | 0.763 ± 0.002 (0.764 / 0.765 / 0.762) | 0.768 ± 0.001 (0.767 / 0.768 / 0.768) | - |

**2. Start minus from scratch under the same variant, on the same draw** (mean ± SD (draw 0 / 1 / 2) → reading)

| start | FIRST TEST: start (0.0003) minus scratch (0.002) | RATE: start (0.002) minus scratch (0.002) | LONG: start minus scratch, both 4 x steps | † the first test's start (0.0003) minus SLOW scratch (0.0003): the same low rate |
|---|---|---|---|---|
| NULL SET `nullcurves` | -0.012 ± 0.001 (-0.012 / -0.012 / -0.011) → **down** | +0.002 ± 0.000 (+0.002 / +0.003 / +0.002) → **nothing** (the mean is under the floor of 0.010) | -0.010 ± 0.001 (-0.010 / -0.011 / -0.011) → **down** | -0.002 ± 0.001 (-0.001 / -0.002 / -0.003) → **nothing** (the mean is under the floor of 0.010) † |
| earlier simulator `kreitner` | -0.006 ± 0.001 (-0.006 / -0.007 / -0.005) → **nothing** (the mean is under the floor of 0.010) | +0.004 ± 0.001 (+0.004 / +0.004 / +0.005) → **nothing** (the mean is under the floor of 0.010) | -0.005 ± 0.001 (-0.004 / -0.006 / -0.004) → **nothing** (the mean is under the floor of 0.010) | +0.004 ± 0.001 (+0.006 / +0.003 / +0.003) → **nothing** (the mean is under the floor of 0.010) † |
| `g1s_units_svc` ‡ | -0.018 ± 0.000 (-0.018 / -0.018 / -0.018) → **down** | -0.001 ± 0.001 (-0.002 / -0.001 / -0.001) → **nothing** (the mean is under the floor of 0.010) | -0.011 ± 0.001 (-0.010 / -0.012 / -0.011) → **down** | -0.008 ± 0.002 (-0.007 / -0.008 / -0.010) → **nothing** (the mean is under the floor of 0.010) † |
| `r2_units_all_svc` ‡ | -0.008 ± 0.001 (-0.008 / -0.009 / -0.008) → **nothing** (the mean is under the floor of 0.010) | +0.002 ± 0.001 (+0.002 / +0.003 / +0.001) → **nothing** (the mean is under the floor of 0.010) | -0.008 ± 0.000 (-0.008 / -0.008 / -0.008) → **nothing** (the mean is under the floor of 0.010) | +0.002 ± 0.002 (+0.004 / +0.001 / +0.000) → **nothing** (the mean is under the floor of 0.010) † |

**3. What a variant does to a run, on the same draw** (variant minus the same run with the first test's constants)

| run | variant | minus | difference → reading |
|---|---|---|---|
| from scratch | LONG | from scratch with the first test's constants, made again here (base) | +0.014 ± 0.001 (+0.013 / +0.015 / +0.015) → **up** |
| from scratch | SLOW | from scratch with the first test's constants, made again here (base) | -0.010 ± 0.002 (-0.011 / -0.010 / -0.008) → **nothing** (the mean is under the floor of 0.010) |
| NULL SET `nullcurves` | RATE | the first test's run of the same start | +0.014 ± 0.001 (+0.015 / +0.015 / +0.013) → **up** † |
| NULL SET `nullcurves` | LONG | the first test's run of the same start | +0.016 ± 0.000 (+0.016 / +0.016 / +0.016) → **up** † |
| earlier simulator `kreitner` | RATE | the first test's run of the same start | +0.010 ± 0.001 (+0.010 / +0.011 / +0.010) → **up** † |
| earlier simulator `kreitner` | LONG | the first test's run of the same start | +0.015 ± 0.000 (+0.015 / +0.016 / +0.015) → **up** † |
| `g1s_units_svc` ‡ | RATE | the first test's run of the same start | +0.017 ± 0.001 (+0.016 / +0.018 / +0.017) → **up** † |
| `g1s_units_svc` ‡ | LONG | the first test's run of the same start | +0.021 ± 0.000 (+0.021 / +0.021 / +0.021) → **up** † |
| `r2_units_all_svc` ‡ | RATE | the first test's run of the same start | +0.010 ± 0.002 (+0.010 / +0.012 / +0.008) → **up** † |
| `r2_units_all_svc` ‡ | LONG | the first test's run of the same start | +0.014 ± 0.001 (+0.013 / +0.015 / +0.014) → **up** † |

**4. Is the handicap gone?** The training loss at the end (mean of the last 50 steps) and the score on the k images trained on, each against the run from scratch under the same variant on the same draw (same seed and same number of steps, hence the same windows). In the first test's records of ROSE-1 superficial a pre-trained run ended at a HIGHER loss and scored LOWER on its own training images in every draw.

| start | variant | end loss (draws) | minus scratch (mean; draws) | higher in every draw | score on the trained images (draws) | minus scratch (mean; draws) | lower in every draw | trained minus validation |
|---|---|---|---|---|---|---|---|---|
| from scratch | FIRST TEST | 0.533 / 0.529 / 0.510 |  |  | 0.783 / 0.781 / 0.788 |  |  | +0.022 |
| from scratch | BASE | 0.533 / 0.529 / 0.510 |  |  | 0.783 / 0.781 / 0.788 |  |  | +0.022 |
| from scratch | LONG | 0.494 / 0.498 / 0.493 |  |  | 0.795 / 0.792 / 0.801 |  |  | +0.020 |
| from scratch | SLOW | 0.601 / 0.588 / 0.609 |  |  | 0.774 / 0.772 / 0.779 |  |  | +0.023 |
| NULL SET `nullcurves` | FIRST TEST | 0.548 / 0.544 / 0.529 | +0.016 (+0.015 / +0.015 / +0.019) | YES | 0.775 / 0.771 / 0.779 | -0.009 (-0.009 / -0.010 / -0.009) | YES | +0.025 |
| NULL SET `nullcurves` | RATE | 0.524 / 0.520 / 0.505 | -0.008 (-0.008 / -0.009 / -0.005) | no | 0.786 / 0.783 / 0.790 | +0.003 (+0.003 / +0.002 / +0.003) | no | +0.023 |
| NULL SET `nullcurves` | LONG | 0.508 / 0.511 / 0.510 | +0.015 (+0.014 / +0.014 / +0.017) | YES | 0.788 / 0.784 / 0.792 | -0.008 (-0.007 / -0.008 / -0.009) | YES | +0.023 |
| earlier simulator `kreitner` | FIRST TEST | 0.535 / 0.533 / 0.518 | +0.005 (+0.003 / +0.004 / +0.007) | YES | 0.780 / 0.776 / 0.784 | -0.004 (-0.004 / -0.005 / -0.004) | YES | +0.024 |
| earlier simulator `kreitner` | RATE | 0.520 / 0.517 / 0.501 | -0.011 (-0.013 / -0.012 / -0.010) | no | 0.788 / 0.785 / 0.792 | +0.005 (+0.005 / +0.004 / +0.005) | no | +0.023 |
| earlier simulator `kreitner` | LONG | 0.501 / 0.506 / 0.503 | +0.008 (+0.007 / +0.008 / +0.010) | YES | 0.791 / 0.787 / 0.795 | -0.005 (-0.004 / -0.005 / -0.006) | YES | +0.020 |
| `g1s_units_svc` ‡ | FIRST TEST | 0.557 / 0.553 / 0.539 | +0.026 (+0.025 / +0.025 / +0.028) | YES | 0.768 / 0.764 / 0.771 | -0.016 (-0.016 / -0.017 / -0.016) | YES | +0.024 |
| `g1s_units_svc` ‡ | BASE | 0.557 |  |  | 0.768 |  |  | +0.024 |
| `g1s_units_svc` ‡ | RATE | 0.529 / 0.523 / 0.509 | -0.004 (-0.004 / -0.005 / -0.002) | no | 0.783 / 0.780 / 0.787 | -0.001 (-0.000 / -0.001 / -0.001) | YES | +0.023 |
| `g1s_units_svc` ‡ | LONG | 0.510 / 0.511 / 0.509 | +0.015 (+0.016 / +0.013 / +0.016) | YES | 0.786 / 0.782 / 0.790 | -0.010 (-0.009 / -0.010 / -0.011) | YES | +0.021 |
| `r2_units_all_svc` ‡ | FIRST TEST | 0.542 / 0.539 / 0.524 | +0.011 (+0.009 / +0.011 / +0.013) | YES | 0.775 / 0.771 / 0.779 | -0.008 (-0.008 / -0.009 / -0.008) | YES | +0.022 |
| `r2_units_all_svc` ‡ | RATE | 0.523 / 0.520 / 0.506 | -0.007 (-0.009 / -0.008 / -0.005) | no | 0.786 / 0.782 / 0.789 | +0.002 (+0.002 / +0.001 / +0.001) | no | +0.022 |
| `r2_units_all_svc` ‡ | LONG | 0.506 / 0.510 / 0.507 | +0.013 (+0.012 / +0.012 / +0.014) | YES | 0.788 / 0.785 / 0.793 | -0.008 (-0.007 / -0.008 / -0.008) | YES | +0.021 |

**5. One pre-trained start minus another, on the same draw, under each variant** (a minus b)

| a minus b | FIRST TEST | RATE | LONG |
|---|---|---|---|
| earlier simulator `kreitner` minus NULL SET `nullcurves` | +0.006 ± 0.001 (+0.006 / +0.005 / +0.006) → **nothing** (the mean is under the floor of 0.010) | +0.002 ± 0.001 (+0.002 / +0.001 / +0.003) → **nothing** (the mean is under the floor of 0.010) | +0.006 ± 0.001 (+0.006 / +0.005 / +0.006) → **nothing** (the mean is under the floor of 0.010) |
| `g1s_units_svc` ‡ minus NULL SET `nullcurves` | -0.006 ± 0.000 (-0.006 / -0.006 / -0.007) → **nothing** (the mean is under the floor of 0.010) | -0.003 ± 0.001 (-0.004 / -0.003 / -0.003) → **nothing** (the mean is under the floor of 0.010) | -0.001 ± 0.000 (-0.001 / -0.001 / -0.001) → **nothing** (the mean is under the floor of 0.010) |
| `r2_units_all_svc` ‡ minus NULL SET `nullcurves` | +0.004 ± 0.000 (+0.004 / +0.003 / +0.004) → **nothing** (the mean is under the floor of 0.010) | -0.000 ± 0.001 (-0.000 / +0.000 / -0.001) → **nothing** (the draws do not agree in sign) | +0.002 ± 0.000 (+0.002 / +0.002 / +0.002) → **nothing** (the mean is under the floor of 0.010) |
| `g1s_units_svc` ‡ minus earlier simulator `kreitner` | -0.012 ± 0.001 (-0.012 / -0.011 / -0.013) → **down** | -0.005 ± 0.001 (-0.006 / -0.004 / -0.006) → **nothing** (the mean is under the floor of 0.010) | -0.007 ± 0.000 (-0.006 / -0.006 / -0.007) → **nothing** (the mean is under the floor of 0.010) |
| `r2_units_all_svc` ‡ minus earlier simulator `kreitner` | -0.002 ± 0.000 (-0.002 / -0.002 / -0.003) → **nothing** (the mean is under the floor of 0.010) | -0.002 ± 0.002 (-0.002 / -0.001 / -0.004) → **nothing** (the mean is under the floor of 0.010) | -0.003 ± 0.001 (-0.004 / -0.003 / -0.004) → **nothing** (the mean is under the floor of 0.010) |
| `r2_units_all_svc` ‡ minus `g1s_units_svc` ‡ | +0.010 ± 0.001 (+0.010 / +0.009 / +0.010) → **up** | +0.003 ± 0.001 (+0.004 / +0.003 / +0.002) → **nothing** (the mean is under the floor of 0.010) | +0.003 ± 0.001 (+0.002 / +0.004 / +0.003) → **nothing** (the mean is under the floor of 0.010) |

**6. Beside the score**

| start | variant | steps | rate | thresholds (harness grid; wider grid) | marked on validation (draws; labelled) | highest output per draw | same score, wider grid | training time, s |
|---|---|---|---|---|---|---|---|---|
| from scratch | FIRST TEST | 1000 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.176 / 0.176 / 0.180 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.762 ± 0.001 | 49 |
| from scratch | BASE | 1000 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.176 / 0.176 / 0.180 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.762 ± 0.001 | 47 |
| from scratch | LONG | 4000 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.175 / 0.170 / 0.172 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.776 ± 0.001 | 192 |
| from scratch | SLOW | 1000 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.182 / 0.182 / 0.183 (0.190) | 0.9931 / 0.9962 / 0.9901 | 0.752 ± 0.002 | 46 |
| NULL SET `nullcurves` | FIRST TEST | 1000 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.178 / 0.179 / 0.179 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.750 ± 0.000 | 49 |
| NULL SET `nullcurves` | RATE | 1000 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.174 / 0.175 / 0.180 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.764 ± 0.001 | 48 |
| NULL SET `nullcurves` | LONG | 4000 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.176 / 0.175 / 0.176 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.766 ± 0.000 | 196 |
| earlier simulator `kreitner` | FIRST TEST | 1000 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.179 / 0.182 / 0.179 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.756 ± 0.001 | 50 |
| earlier simulator `kreitner` | RATE | 1000 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.174 / 0.176 / 0.177 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.766 ± 0.000 | 47 |
| earlier simulator `kreitner` | LONG | 4000 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.172 / 0.172 / 0.171 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.771 ± 0.000 | 191 |
| `g1s_units_svc` ‡ | FIRST TEST | 1000 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.177 / 0.179 / 0.178 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.743 ± 0.000 | 48 |
| `g1s_units_svc` ‡ | BASE | 1000 | 0.0003 | 0.5; 0.5 | 0.177 (0.190) | 1.0000 | 0.743 ± 0.000 | 49 |
| `g1s_units_svc` ‡ | RATE | 1000 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.176 / 0.176 / 0.179 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.760 ± 0.001 | 47 |
| `g1s_units_svc` ‡ | LONG | 4000 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.175 / 0.173 / 0.175 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.765 ± 0.000 | 185 |
| `r2_units_all_svc` ‡ | FIRST TEST | 1000 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.174 / 0.175 / 0.172 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.753 ± 0.000 | 48 |
| `r2_units_all_svc` ‡ | RATE | 1000 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.174 / 0.174 / 0.179 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.763 ± 0.002 | 47 |
| `r2_units_all_svc` ‡ | LONG | 4000 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.174 / 0.171 / 0.172 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.768 ± 0.001 | 185 |

**7. The loss over the run** (this experiment's records keep the loss of every step; mean over the draws of the mean loss in a twentieth of the steps; the first test's records hold no curve). 'Fall over the last fifth' = the mean of the 17th and 18th twentieth minus the mean of the 19th and 20th: by the schedule the rate there is 11 % to 1 % of its peak, so every run is nearly flat at its end whether or not it has converged.

| start | variant | 1st | 5th | 10th | 15th | 17th | 18th | 19th | 20th twentieth | fall over the last fifth | fall from the 10th to the 20th |
|---|---|---|---|---|---|---|---|---|---|---|---|
| from scratch | BASE | 1.028 | 0.586 | 0.554 | 0.519 | 0.523 | 0.533 | 0.529 | 0.524 | +0.002 | +0.030 |
| from scratch | LONG | 0.849 | 0.541 | 0.520 | 0.503 | 0.500 | 0.501 | 0.498 | 0.497 | +0.003 | +0.023 |
| from scratch | SLOW | 1.189 | 0.763 | 0.651 | 0.600 | 0.601 | 0.608 | 0.604 | 0.600 | +0.003 | +0.051 |
| NULL SET `nullcurves` | RATE | 0.701 | 0.557 | 0.540 | 0.508 | 0.514 | 0.526 | 0.521 | 0.516 | +0.001 | +0.024 |
| NULL SET `nullcurves` | LONG | 0.709 | 0.540 | 0.523 | 0.514 | 0.513 | 0.515 | 0.512 | 0.512 | +0.002 | +0.011 |
| earlier simulator `kreitner` | RATE | 0.606 | 0.548 | 0.535 | 0.504 | 0.510 | 0.522 | 0.518 | 0.512 | +0.001 | +0.023 |
| earlier simulator `kreitner` | LONG | 0.611 | 0.530 | 0.517 | 0.507 | 0.507 | 0.508 | 0.506 | 0.506 | +0.002 | +0.011 |
| `g1s_units_svc` ‡ | BASE | 0.747 | 0.594 | 0.570 | 0.537 | 0.552 | 0.556 | 0.565 | 0.557 | -0.007 | +0.013 |
| `g1s_units_svc` ‡ | RATE | 0.673 | 0.568 | 0.545 | 0.513 | 0.520 | 0.530 | 0.527 | 0.520 | +0.001 | +0.025 |
| `g1s_units_svc` ‡ | LONG | 0.676 | 0.548 | 0.527 | 0.515 | 0.514 | 0.515 | 0.513 | 0.513 | +0.002 | +0.014 |
| `r2_units_all_svc` ‡ | RATE | 0.648 | 0.559 | 0.541 | 0.509 | 0.515 | 0.526 | 0.522 | 0.516 | +0.001 | +0.025 |
| `r2_units_all_svc` ‡ | LONG | 0.652 | 0.538 | 0.522 | 0.512 | 0.511 | 0.512 | 0.510 | 0.510 | +0.001 | +0.012 |

**8. The statements of the addendum (section 5), computed**

- NULL SET `nullcurves`: first test -0.012 (down). RATE: +0.002 ± 0.000 (nothing): no difference to from scratch is shown; the cost that the first test read is not read under this variant; on its training images +0.003 against scratch, end loss -0.008; 119% of the first test's deficit is gone. LONG: -0.010 ± 0.001 (down): STILL BELOW from scratch, and still lower on its own training images in every draw: this variant has not taken the handicap out; on its training images -0.008 against scratch, end loss +0.015; 13% of the first test's deficit is gone. THE TWO VARIANTS DO NOT AGREE: the answer depends on how the handicap is taken out.
- earlier simulator `kreitner`: first test -0.006 (nothing). RATE: +0.004 ± 0.001 (nothing): no difference to from scratch is shown; on its training images +0.005 against scratch, end loss -0.011; 173% of the first test's deficit is gone. LONG: -0.005 ± 0.001 (nothing): no difference to from scratch is shown; on its training images -0.005 against scratch, end loss +0.008; 19% of the first test's deficit is gone. The two variants agree.
- `g1s_units_svc` ‡: first test -0.018 (down). RATE: -0.001 ± 0.001 (nothing): no difference to from scratch is shown; the cost that the first test read is not read under this variant; on its training images -0.001 against scratch, end loss -0.004; 94% of the first test's deficit is gone. LONG: -0.011 ± 0.001 (down): STILL BELOW from scratch, and still lower on its own training images in every draw: this variant has not taken the handicap out; on its training images -0.010 against scratch, end loss +0.015; 38% of the first test's deficit is gone. THE TWO VARIANTS DO NOT AGREE: the answer depends on how the handicap is taken out.
- `r2_units_all_svc` ‡: first test -0.008 (nothing). RATE: +0.002 ± 0.001 (nothing): no difference to from scratch is shown; on its training images +0.002 against scratch, end loss -0.007; 124% of the first test's deficit is gone. LONG: -0.008 ± 0.000 (nothing): no difference to from scratch is shown; on its training images -0.008 against scratch, end loss +0.013; -1% of the first test's deficit is gone. The two variants agree.

**9. Was the handicap real here?** (addendum 5.4) the higher rate mends the starts, but the control does not show what the rate costs by itself. (a) SLOW minus base, from scratch: -0.010, reads nothing. (b) under RATE 4 of 4 starts are mended: NULL SET `nullcurves`: not lower on its training images in every draw, difference to scratch moved up in every draw (+0.015 / +0.015 / +0.013) †; earlier simulator `kreitner`: not lower on its training images in every draw, difference to scratch moved up in every draw (+0.010 / +0.011 / +0.010) †; `g1s_units_svc` ‡: still lower on its training images in every draw, difference to scratch moved up in every draw (+0.016 / +0.018 / +0.017) †; `r2_units_all_svc` ‡: not lower on its training images in every draw, difference to scratch moved up in every draw (+0.010 / +0.012 / +0.008) †.

## ROSE-1 superficial: thick vessels as pixels and thin ones as lines (Dice), k = 1

Scored on the 5 validation images (train_26 to train_30); Dice, mean over those images; three draws of the k training images, the first test's (same images, same seed). Variants run here: RATE. Floor 0.010.

The validation part of this set is NOT clean for the PICTURES of the project's own sets (marked ‡): the renderer's AngioVue numbers were fitted on all 30 scans of the ROSE-1 train folder and the stroke of its `all` label was set on Giarratano regions 1 to 30, training and validation parts alike (round2/judging/transfer/verify.md, section 6, point 4; passed on unverified). Every validation number of a ‡ start on this set stands under that.

**0. The first test's cells made again here (`base`)**: 3 of 3 made; 3 of 3 identical to the first test's record (threshold, score on the trained images, every score of every validation image on both grids, first and last loss, the output check).

- from scratch, draw 0: IDENTICAL (Dice 0.746358)
- from scratch, draw 1: IDENTICAL (Dice 0.740728)
- from scratch, draw 2: IDENTICAL (Dice 0.744268)

**1. Dice on the validation part** (mean ± SD over the draws; in brackets draw 0 / 1 / 2)

| start | FIRST TEST (scratch 0.002; start 0.0003) | RATE (start 0.002; scratch = base, made again here) |
|---|---|---|
| from scratch | 0.744 ± 0.003 (0.746 / 0.741 / 0.744) | 0.744 ± 0.003 (0.746 / 0.741 / 0.744) |
| NULL SET `nullcurves` | 0.735 ± 0.002 (0.737 / 0.734 / 0.734) | 0.750 ± 0.003 (0.753 / 0.748 / 0.747) |
| earlier simulator `kreitner` | 0.743 ± 0.004 (0.747 / 0.740 / 0.741) | 0.753 ± 0.003 (0.757 / 0.750 / 0.752) |
| `g1s_units_svc` ‡ | 0.725 ± 0.004 (0.729 / 0.721 / 0.725) | 0.744 ± 0.004 (0.748 / 0.741 / 0.742) |
| `r2_units_all_svc` ‡ | 0.739 ± 0.002 (0.740 / 0.740 / 0.736) | 0.750 ± 0.003 (0.754 / 0.748 / 0.748) |

**2. Start minus from scratch under the same variant, on the same draw** (mean ± SD (draw 0 / 1 / 2) → reading)

| start | FIRST TEST: start (0.0003) minus scratch (0.002) | RATE: start (0.002) minus scratch (0.002) |
|---|---|---|
| NULL SET `nullcurves` | -0.009 ± 0.002 (-0.009 / -0.007 / -0.010) → **nothing** (the mean is under the floor of 0.010) | +0.006 ± 0.003 (+0.007 / +0.008 / +0.003) → **nothing** (the mean is under the floor of 0.010) |
| earlier simulator `kreitner` | -0.001 ± 0.002 (+0.001 / -0.001 / -0.003) → **nothing** (the draws do not agree in sign) | +0.009 ± 0.002 (+0.011 / +0.010 / +0.007) → **nothing** (the mean is under the floor of 0.010) |
| `g1s_units_svc` ‡ | -0.019 ± 0.002 (-0.017 / -0.020 / -0.020) → **down** | -0.000 ± 0.002 (+0.001 / +0.000 / -0.002) → **nothing** (the draws do not agree in sign) |
| `r2_units_all_svc` ‡ | -0.005 ± 0.004 (-0.006 / -0.001 / -0.008) → **nothing** (the mean is under the floor of 0.010) | +0.006 ± 0.002 (+0.007 / +0.007 / +0.004) → **nothing** (the mean is under the floor of 0.010) |

**3. What a variant does to a run, on the same draw** (variant minus the same run with the first test's constants)

| run | variant | minus | difference → reading |
|---|---|---|---|
| NULL SET `nullcurves` | RATE | the first test's run of the same start | +0.015 ± 0.002 (+0.016 / +0.015 / +0.013) → **up** † |
| earlier simulator `kreitner` | RATE | the first test's run of the same start | +0.010 ± 0.000 (+0.010 / +0.010 / +0.011) → **up** † |
| `g1s_units_svc` ‡ | RATE | the first test's run of the same start | +0.019 ± 0.001 (+0.018 / +0.020 / +0.018) → **up** † |
| `r2_units_all_svc` ‡ | RATE | the first test's run of the same start | +0.011 ± 0.003 (+0.014 / +0.008 / +0.012) → **up** † |

**4. Is the handicap gone?** The training loss at the end (mean of the last 50 steps) and the score on the k images trained on, each against the run from scratch under the same variant on the same draw (same seed and same number of steps, hence the same windows). In the first test's records of ROSE-1 superficial a pre-trained run ended at a HIGHER loss and scored LOWER on its own training images in every draw.

| start | variant | end loss (draws) | minus scratch (mean; draws) | higher in every draw | score on the trained images (draws) | minus scratch (mean; draws) | lower in every draw | trained minus validation |
|---|---|---|---|---|---|---|---|---|
| from scratch | FIRST TEST | 0.543 / 0.537 / 0.607 |  |  | 0.764 / 0.775 / 0.740 |  |  | +0.016 |
| from scratch | BASE | 0.543 / 0.537 / 0.607 |  |  | 0.764 / 0.775 / 0.740 |  |  | +0.016 |
| NULL SET `nullcurves` | FIRST TEST | 0.536 / 0.557 / 0.621 | +0.009 (-0.007 / +0.020 / +0.014) | no | 0.752 / 0.765 / 0.734 | -0.009 (-0.011 / -0.010 / -0.006) | YES | +0.015 |
| NULL SET `nullcurves` | RATE | 0.499 / 0.521 / 0.588 | -0.026 (-0.044 / -0.016 / -0.019) | no | 0.773 / 0.781 / 0.748 | +0.008 (+0.010 / +0.006 / +0.007) | no | +0.018 |
| earlier simulator `kreitner` | FIRST TEST | 0.521 / 0.538 / 0.607 | -0.007 (-0.022 / +0.001 / +0.001) | no | 0.761 / 0.774 / 0.738 | -0.002 (-0.003 / -0.001 / -0.002) | YES | +0.015 |
| earlier simulator `kreitner` | RATE | 0.490 / 0.510 / 0.579 | -0.036 (-0.053 / -0.026 / -0.028) | no | 0.778 / 0.786 / 0.751 | +0.012 (+0.014 / +0.011 / +0.011) | no | +0.019 |
| `g1s_units_svc` ‡ | FIRST TEST | 0.548 / 0.576 / 0.635 | +0.024 (+0.005 / +0.039 / +0.028) | YES | 0.745 / 0.753 / 0.722 | -0.020 (-0.019 / -0.022 / -0.019) | YES | +0.015 |
| `g1s_units_svc` ‡ | RATE | 0.509 / 0.531 / 0.595 | -0.018 (-0.035 / -0.006 / -0.012) | no | 0.767 / 0.776 / 0.743 | +0.002 (+0.003 / +0.001 / +0.003) | no | +0.018 |
| `r2_units_all_svc` ‡ | FIRST TEST | 0.534 / 0.549 / 0.617 | +0.004 (-0.009 / +0.012 / +0.010) | no | 0.755 / 0.766 / 0.731 | -0.009 (-0.009 / -0.009 / -0.010) | YES | +0.012 |
| `r2_units_all_svc` ‡ | RATE | 0.500 / 0.515 / 0.586 | -0.029 (-0.043 / -0.022 / -0.021) | no | 0.773 / 0.783 / 0.743 | +0.007 (+0.009 / +0.008 / +0.002) | no | +0.016 |

**5. One pre-trained start minus another, on the same draw, under each variant** (a minus b)

| a minus b | FIRST TEST | RATE |
|---|---|---|
| earlier simulator `kreitner` minus NULL SET `nullcurves` | +0.008 ± 0.002 (+0.010 / +0.006 / +0.007) → **nothing** (the mean is under the floor of 0.010) | +0.003 ± 0.001 (+0.004 / +0.002 / +0.005) → **nothing** (the mean is under the floor of 0.010) |
| `g1s_units_svc` ‡ minus NULL SET `nullcurves` | -0.010 ± 0.003 (-0.008 / -0.013 / -0.010) → **down** | -0.006 ± 0.001 (-0.006 / -0.007 / -0.005) → **nothing** (the mean is under the floor of 0.010) |
| `r2_units_all_svc` ‡ minus NULL SET `nullcurves` | +0.004 ± 0.002 (+0.003 / +0.006 / +0.002) → **nothing** (the mean is under the floor of 0.010) | +0.000 ± 0.001 (+0.001 / -0.000 / +0.001) → **nothing** (the draws do not agree in sign) |
| `g1s_units_svc` ‡ minus earlier simulator `kreitner` | -0.018 ± 0.001 (-0.018 / -0.019 / -0.017) → **down** | -0.009 ± 0.000 (-0.009 / -0.009 / -0.009) → **nothing** (the mean is under the floor of 0.010) |
| `r2_units_all_svc` ‡ minus earlier simulator `kreitner` | -0.004 ± 0.003 (-0.007 / -0.000 / -0.005) → **nothing** (the mean is under the floor of 0.010) | -0.003 ± 0.001 (-0.003 / -0.002 / -0.003) → **nothing** (the mean is under the floor of 0.010) |
| `r2_units_all_svc` ‡ minus `g1s_units_svc` ‡ | +0.014 ± 0.005 (+0.011 / +0.019 / +0.012) → **up** | +0.006 ± 0.001 (+0.006 / +0.007 / +0.006) → **nothing** (the mean is under the floor of 0.010) |

**6. Beside the score**

| start | variant | steps | rate | thresholds (harness grid; wider grid) | marked on validation (draws; labelled) | highest output per draw | same score, wider grid | training time, s |
|---|---|---|---|---|---|---|---|---|
| from scratch | FIRST TEST | 500 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.156 / 0.193 / 0.171 (0.190) | 0.9944 / 1.0000 / 1.0000 | 0.744 ± 0.003 | 25 |
| from scratch | BASE | 500 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.156 / 0.193 / 0.171 (0.190) | 0.9944 / 1.0000 / 1.0000 | 0.744 ± 0.003 | 23 |
| NULL SET `nullcurves` | FIRST TEST | 500 | 0.0003 | 0.5 / 0.5 / 0.45; 0.5 / 0.5 / 0.45 | 0.147 / 0.192 / 0.172 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.735 ± 0.002 | 25 |
| NULL SET `nullcurves` | RATE | 500 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.154 / 0.185 / 0.166 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.750 ± 0.003 | 24 |
| earlier simulator `kreitner` | FIRST TEST | 500 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.159 / 0.193 / 0.170 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.743 ± 0.004 | 24 |
| earlier simulator `kreitner` | RATE | 500 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.158 / 0.183 / 0.167 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.753 ± 0.003 | 23 |
| `g1s_units_svc` ‡ | FIRST TEST | 500 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.156 / 0.199 / 0.169 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.725 ± 0.004 | 24 |
| `g1s_units_svc` ‡ | RATE | 500 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.158 / 0.190 / 0.168 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.744 ± 0.004 | 23 |
| `r2_units_all_svc` ‡ | FIRST TEST | 500 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.157 / 0.183 / 0.165 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.739 ± 0.002 | 25 |
| `r2_units_all_svc` ‡ | RATE | 500 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.157 / 0.182 / 0.168 (0.190) | 1.0000 / 1.0000 / 1.0000 | 0.750 ± 0.003 | 23 |

**7. The loss over the run** (this experiment's records keep the loss of every step; mean over the draws of the mean loss in a twentieth of the steps; the first test's records hold no curve). 'Fall over the last fifth' = the mean of the 17th and 18th twentieth minus the mean of the 19th and 20th: by the schedule the rate there is 11 % to 1 % of its peak, so every run is nearly flat at its end whether or not it has converged.

| start | variant | 1st | 5th | 10th | 15th | 17th | 18th | 19th | 20th twentieth | fall over the last fifth | fall from the 10th to the 20th |
|---|---|---|---|---|---|---|---|---|---|---|---|
| from scratch | BASE | 1.115 | 0.699 | 0.627 | 0.579 | 0.566 | 0.565 | 0.569 | 0.555 | +0.003 | +0.072 |
| NULL SET `nullcurves` | RATE | 0.760 | 0.576 | 0.549 | 0.547 | 0.538 | 0.538 | 0.543 | 0.529 | +0.002 | +0.019 |
| earlier simulator `kreitner` | RATE | 0.644 | 0.563 | 0.538 | 0.537 | 0.527 | 0.527 | 0.533 | 0.520 | +0.001 | +0.018 |
| `g1s_units_svc` ‡ | RATE | 0.733 | 0.588 | 0.559 | 0.555 | 0.547 | 0.546 | 0.551 | 0.539 | +0.002 | +0.020 |
| `r2_units_all_svc` ‡ | RATE | 0.709 | 0.582 | 0.548 | 0.545 | 0.536 | 0.536 | 0.540 | 0.527 | +0.002 | +0.021 |

**8. The statements of the addendum (section 5), computed**

- NULL SET `nullcurves`: first test -0.009 (nothing). RATE: +0.006 ± 0.003 (nothing): no difference to from scratch is shown; on its training images +0.008 against scratch, end loss -0.026; 166% of the first test's deficit is gone. (One variant: this statement rests on one way of taking the handicap out.)
- earlier simulator `kreitner`: first test -0.001 (nothing). RATE: +0.009 ± 0.002 (nothing): no difference to from scratch is shown; on its training images +0.012 against scratch, end loss -0.036. (One variant: this statement rests on one way of taking the handicap out.)
- `g1s_units_svc` ‡: first test -0.019 (down). RATE: -0.000 ± 0.002 (nothing): no difference to from scratch is shown; the cost that the first test read is not read under this variant; on its training images +0.002 against scratch, end loss -0.018; 99% of the first test's deficit is gone. (One variant: this statement rests on one way of taking the handicap out.)
- `r2_units_all_svc` ‡: first test -0.005 (nothing). RATE: +0.006 ± 0.002 (nothing): no difference to from scratch is shown; on its training images +0.007 against scratch, end loss -0.029; 223% of the first test's deficit is gone. (One variant: this statement rests on one way of taking the handicap out.)

## Giarratano: every visible vessel (Dice), k = 20

Scored on the 9 validation images (22 to 30); Dice, mean over those images; three draws of the k training images, the first test's (same images, same seed). Variants run here: RATE, SLOW. Floor 0.010.

The validation part of this set is NOT clean for the PICTURES of the project's own sets (marked ‡): the renderer's AngioVue numbers were fitted on all 30 scans of the ROSE-1 train folder and the stroke of its `all` label was set on Giarratano regions 1 to 30, training and validation parts alike (round2/judging/transfer/verify.md, section 6, point 4; passed on unverified). Every validation number of a ‡ start on this set stands under that.

**0. The first test's cells made again here (`base`)**: 3 of 3 made; 3 of 3 identical to the first test's record (threshold, score on the trained images, every score of every validation image on both grids, first and last loss, the output check).

- from scratch, draw 0: IDENTICAL (Dice 0.882369)
- from scratch, draw 1: IDENTICAL (Dice 0.885894)
- from scratch, draw 2: IDENTICAL (Dice 0.885199)

**1. Dice on the validation part** (mean ± SD over the draws; in brackets draw 0 / 1 / 2)

| start | FIRST TEST (scratch 0.002; start 0.0003) | RATE (start 0.002; scratch = base, made again here) | SLOW (scratch 0.0003) |
|---|---|---|---|
| from scratch | 0.884 ± 0.002 (0.882 / 0.886 / 0.885) | 0.884 ± 0.002 (0.882 / 0.886 / 0.885) | 0.875 ± 0.004 (0.872 / 0.879 / 0.873) |
| NULL SET `nullcurves` | 0.878 ± 0.000 (0.879 / 0.879 / 0.878) | 0.884 ± 0.001 (0.883 / 0.885 / 0.884) | - |
| earlier simulator `kreitner` | 0.879 ± 0.001 (0.878 / 0.880 / 0.878) | 0.884 ± 0.001 (0.883 / 0.884 / 0.884) | - |
| `g1_units_svc` ‡ | 0.876 ± 0.001 (0.876 / 0.877 / 0.875) | 0.881 ± 0.002 (0.882 / 0.881 / 0.879) | - |
| `g1_sprouts_svc` ‡ | 0.881 ± 0.001 (0.880 / 0.882 / 0.880) | 0.883 ± 0.001 (0.883 / 0.883 / 0.882) | - |

**2. Start minus from scratch under the same variant, on the same draw** (mean ± SD (draw 0 / 1 / 2) → reading)

| start | FIRST TEST: start (0.0003) minus scratch (0.002) | RATE: start (0.002) minus scratch (0.002) | † the first test's start (0.0003) minus SLOW scratch (0.0003): the same low rate |
|---|---|---|---|
| NULL SET `nullcurves` | -0.006 ± 0.002 (-0.004 / -0.007 / -0.007) → **nothing** (the mean is under the floor of 0.010) | -0.000 ± 0.001 (+0.001 / -0.001 / -0.001) → **nothing** (the draws do not agree in sign) | +0.004 ± 0.004 (+0.007 / -0.000 / +0.005) → **nothing** (the draws do not agree in sign) † |
| earlier simulator `kreitner` | -0.006 ± 0.002 (-0.004 / -0.006 / -0.007) → **nothing** (the mean is under the floor of 0.010) | -0.001 ± 0.001 (+0.001 / -0.002 / -0.001) → **nothing** (the draws do not agree in sign) | +0.004 ± 0.003 (+0.006 / +0.001 / +0.005) → **nothing** (the mean is under the floor of 0.010) † |
| `g1_units_svc` ‡ | -0.009 ± 0.002 (-0.006 / -0.009 / -0.010) → **nothing** (the mean is under the floor of 0.010) | -0.004 ± 0.003 (-0.000 / -0.005 / -0.007) → **nothing** (the mean is under the floor of 0.010) | +0.001 ± 0.003 (+0.004 / -0.002 / +0.002) → **nothing** (the draws do not agree in sign) † |
| `g1_sprouts_svc` ‡ | -0.004 ± 0.002 (-0.002 / -0.004 / -0.005) → **nothing** (the mean is under the floor of 0.010) | -0.002 ± 0.002 (+0.000 / -0.003 / -0.003) → **nothing** (the draws do not agree in sign) | +0.006 ± 0.003 (+0.008 / +0.003 / +0.007) → **nothing** (the mean is under the floor of 0.010) † |

**3. What a variant does to a run, on the same draw** (variant minus the same run with the first test's constants)

| run | variant | minus | difference → reading |
|---|---|---|---|
| from scratch | SLOW | from scratch with the first test's constants, made again here (base) | -0.010 ± 0.003 (-0.010 / -0.007 / -0.012) → **nothing** (the mean is under the floor of 0.010) |
| NULL SET `nullcurves` | RATE | the first test's run of the same start | +0.006 ± 0.001 (+0.005 / +0.006 / +0.006) → **nothing** (the mean is under the floor of 0.010) † |
| earlier simulator `kreitner` | RATE | the first test's run of the same start | +0.005 ± 0.001 (+0.005 / +0.004 / +0.006) → **nothing** (the mean is under the floor of 0.010) † |
| `g1_units_svc` ‡ | RATE | the first test's run of the same start | +0.005 ± 0.001 (+0.006 / +0.004 / +0.004) → **nothing** (the mean is under the floor of 0.010) † |
| `g1_sprouts_svc` ‡ | RATE | the first test's run of the same start | +0.002 ± 0.000 (+0.002 / +0.001 / +0.002) → **nothing** (the mean is under the floor of 0.010) † |

**4. Is the handicap gone?** The training loss at the end (mean of the last 50 steps) and the score on the k images trained on, each against the run from scratch under the same variant on the same draw (same seed and same number of steps, hence the same windows). In the first test's records of ROSE-1 superficial a pre-trained run ended at a HIGHER loss and scored LOWER on its own training images in every draw.

| start | variant | end loss (draws) | minus scratch (mean; draws) | higher in every draw | score on the trained images (draws) | minus scratch (mean; draws) | lower in every draw | trained minus validation |
|---|---|---|---|---|---|---|---|---|
| from scratch | FIRST TEST | 0.389 / 0.394 / 0.406 |  |  | 0.894 / 0.895 / 0.894 |  |  | +0.010 |
| from scratch | BASE | 0.389 / 0.394 / 0.406 |  |  | 0.894 / 0.895 / 0.894 |  |  | +0.010 |
| from scratch | SLOW | 0.464 / 0.463 / 0.467 |  |  | 0.889 / 0.891 / 0.890 |  |  | +0.015 |
| NULL SET `nullcurves` | FIRST TEST | 0.400 / 0.407 / 0.411 | +0.009 (+0.010 / +0.013 / +0.005) | YES | 0.890 / 0.890 / 0.889 | -0.004 (-0.004 / -0.004 / -0.005) | YES | +0.012 |
| NULL SET `nullcurves` | RATE | 0.381 / 0.384 / 0.391 | -0.011 (-0.009 / -0.010 / -0.015) | no | 0.896 / 0.899 / 0.896 | +0.002 (+0.002 / +0.004 / +0.001) | no | +0.013 |
| earlier simulator `kreitner` | FIRST TEST | 0.390 / 0.399 / 0.401 | -0.000 (+0.001 / +0.005 / -0.006) | no | 0.892 / 0.893 / 0.892 | -0.002 (-0.002 / -0.002 / -0.003) | YES | +0.013 |
| earlier simulator `kreitner` | RATE | 0.376 / 0.389 / 0.387 | -0.013 (-0.013 / -0.005 / -0.019) | no | 0.899 / 0.896 / 0.899 | +0.003 (+0.004 / +0.001 / +0.005) | no | +0.014 |
| `g1_units_svc` ‡ | FIRST TEST | 0.390 / 0.400 / 0.400 | -0.000 (+0.000 / +0.006 / -0.006) | no | 0.886 / 0.887 / 0.884 | -0.009 (-0.008 / -0.008 / -0.011) | YES | +0.010 |
| `g1_units_svc` ‡ | RATE | 0.377 / 0.385 / 0.388 | -0.013 (-0.013 / -0.009 / -0.019) | no | 0.893 / 0.890 / 0.887 | -0.005 (-0.001 / -0.005 / -0.007) | YES | +0.009 |
| `g1_sprouts_svc` ‡ | FIRST TEST | 0.389 / 0.397 / 0.400 | -0.001 (+0.000 / +0.003 / -0.006) | no | 0.893 / 0.893 / 0.893 | -0.001 (-0.001 / -0.002 / -0.002) | YES | +0.012 |
| `g1_sprouts_svc` ‡ | RATE | 0.376 / 0.384 / 0.387 | -0.014 (-0.014 / -0.010 / -0.019) | no | 0.897 / 0.897 / 0.898 | +0.003 (+0.003 / +0.002 / +0.003) | no | +0.014 |

**5. One pre-trained start minus another, on the same draw, under each variant** (a minus b)

| a minus b | FIRST TEST | RATE |
|---|---|---|
| earlier simulator `kreitner` minus NULL SET `nullcurves` | +0.000 ± 0.001 (-0.000 / +0.002 / -0.000) → **nothing** (the draws do not agree in sign) | -0.000 ± 0.000 (-0.000 / -0.001 / +0.000) → **nothing** (the draws do not agree in sign) |
| `g1_units_svc` ‡ minus NULL SET `nullcurves` | -0.003 ± 0.001 (-0.002 / -0.002 / -0.003) → **nothing** (the mean is under the floor of 0.010) | -0.003 ± 0.002 (-0.001 / -0.004 / -0.005) → **nothing** (the mean is under the floor of 0.010) |
| `g1_sprouts_svc` ‡ minus NULL SET `nullcurves` | +0.002 ± 0.001 (+0.002 / +0.004 / +0.002) → **nothing** (the mean is under the floor of 0.010) | -0.001 ± 0.001 (-0.001 / -0.001 / -0.002) → **nothing** (the mean is under the floor of 0.010) |
| `g1_units_svc` ‡ minus earlier simulator `kreitner` | -0.003 ± 0.001 (-0.002 / -0.003 / -0.003) → **nothing** (the mean is under the floor of 0.010) | -0.003 ± 0.003 (-0.001 / -0.003 / -0.006) → **nothing** (the mean is under the floor of 0.010) |
| `g1_sprouts_svc` ‡ minus earlier simulator `kreitner` | +0.002 ± 0.000 (+0.002 / +0.002 / +0.002) → **nothing** (the mean is under the floor of 0.010) | -0.001 ± 0.001 (-0.000 / -0.001 / -0.002) → **nothing** (the mean is under the floor of 0.010) |
| `g1_sprouts_svc` ‡ minus `g1_units_svc` ‡ | +0.005 ± 0.001 (+0.004 / +0.005 / +0.005) → **nothing** (the mean is under the floor of 0.010) | +0.002 ± 0.002 (+0.000 / +0.003 / +0.004) → **nothing** (the mean is under the floor of 0.010) |

**6. Beside the score**

| start | variant | steps | rate | thresholds (harness grid; wider grid) | marked on validation (draws; labelled) | highest output per draw | same score, wider grid | training time, s |
|---|---|---|---|---|---|---|---|---|
| from scratch | FIRST TEST | 1000 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.416 / 0.404 / 0.412 (0.371) | 0.9999 / 0.9999 / 0.9999 | 0.884 ± 0.002 | 50 |
| from scratch | BASE | 1000 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.416 / 0.404 / 0.412 (0.371) | 0.9999 / 0.9999 / 0.9999 | 0.884 ± 0.002 | 46 |
| from scratch | SLOW | 1000 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.422 / 0.410 / 0.415 (0.371) | 0.9871 / 0.9942 / 0.9938 | 0.875 ± 0.004 | 46 |
| NULL SET `nullcurves` | FIRST TEST | 1000 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.417 / 0.414 / 0.418 (0.371) | 1.0000 / 1.0000 / 1.0000 | 0.878 ± 0.000 | 48 |
| NULL SET `nullcurves` | RATE | 1000 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.413 / 0.413 / 0.413 (0.371) | 1.0000 / 1.0000 / 1.0000 | 0.884 ± 0.001 | 45 |
| earlier simulator `kreitner` | FIRST TEST | 1000 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.416 / 0.410 / 0.416 (0.371) | 1.0000 / 1.0000 / 1.0000 | 0.879 ± 0.001 | 52 |
| earlier simulator `kreitner` | RATE | 1000 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.418 / 0.408 / 0.415 (0.371) | 1.0000 / 1.0000 / 1.0000 | 0.884 ± 0.001 | 45 |
| `g1_units_svc` ‡ | FIRST TEST | 1000 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.408 / 0.404 / 0.407 (0.371) | 1.0000 / 1.0000 / 1.0000 | 0.876 ± 0.001 | 52 |
| `g1_units_svc` ‡ | RATE | 1000 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.411 / 0.405 / 0.408 (0.371) | 1.0000 / 1.0000 / 1.0000 | 0.881 ± 0.002 | 46 |
| `g1_sprouts_svc` ‡ | FIRST TEST | 1000 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.415 / 0.409 / 0.415 (0.371) | 1.0000 / 1.0000 / 1.0000 | 0.881 ± 0.001 | 50 |
| `g1_sprouts_svc` ‡ | RATE | 1000 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.417 / 0.412 / 0.418 (0.371) | 1.0000 / 1.0000 / 1.0000 | 0.883 ± 0.001 | 48 |

**7. The loss over the run** (this experiment's records keep the loss of every step; mean over the draws of the mean loss in a twentieth of the steps; the first test's records hold no curve). 'Fall over the last fifth' = the mean of the 17th and 18th twentieth minus the mean of the 19th and 20th: by the schedule the rate there is 11 % to 1 % of its peak, so every run is nearly flat at its end whether or not it has converged.

| start | variant | 1st | 5th | 10th | 15th | 17th | 18th | 19th | 20th twentieth | fall over the last fifth | fall from the 10th to the 20th |
|---|---|---|---|---|---|---|---|---|---|---|---|
| from scratch | BASE | 0.991 | 0.495 | 0.412 | 0.400 | 0.399 | 0.400 | 0.385 | 0.396 | +0.009 | +0.016 |
| from scratch | SLOW | 1.149 | 0.630 | 0.511 | 0.472 | 0.468 | 0.468 | 0.458 | 0.465 | +0.007 | +0.046 |
| NULL SET `nullcurves` | RATE | 0.508 | 0.422 | 0.395 | 0.388 | 0.388 | 0.389 | 0.374 | 0.385 | +0.009 | +0.009 |
| earlier simulator `kreitner` | RATE | 0.467 | 0.463 | 0.393 | 0.386 | 0.386 | 0.387 | 0.372 | 0.384 | +0.009 | +0.009 |
| `g1_units_svc` ‡ | RATE | 0.490 | 0.403 | 0.391 | 0.386 | 0.387 | 0.387 | 0.373 | 0.383 | +0.009 | +0.007 |
| `g1_sprouts_svc` ‡ | RATE | 0.516 | 0.414 | 0.389 | 0.385 | 0.385 | 0.386 | 0.371 | 0.382 | +0.009 | +0.006 |

**8. The statements of the addendum (section 5), computed**

- NULL SET `nullcurves`: first test -0.006 (nothing). RATE: -0.000 ± 0.001 (nothing): no difference to from scratch is shown; on its training images +0.002 against scratch, end loss -0.011; 92% of the first test's deficit is gone. (One variant: this statement rests on one way of taking the handicap out.)
- earlier simulator `kreitner`: first test -0.006 (nothing). RATE: -0.001 ± 0.001 (nothing): no difference to from scratch is shown; on its training images +0.003 against scratch, end loss -0.013; 88% of the first test's deficit is gone. (One variant: this statement rests on one way of taking the handicap out.)
- `g1_units_svc` ‡: first test -0.009 (nothing). RATE: -0.004 ± 0.003 (nothing): no difference to from scratch is shown; on its training images -0.005 against scratch, end loss -0.013; 54% of the first test's deficit is gone. (One variant: this statement rests on one way of taking the handicap out.)
- `g1_sprouts_svc` ‡: first test -0.004 (nothing). RATE: -0.002 ± 0.002 (nothing): no difference to from scratch is shown; on its training images +0.003 against scratch, end loss -0.014; 51% of the first test's deficit is gone. (One variant: this statement rests on one way of taking the handicap out.)

**9. Was the handicap real here?** (addendum 5.4) the higher rate mends the starts, but the control does not show what the rate costs by itself. (a) SLOW minus base, from scratch: -0.010, reads nothing. (b) under RATE 4 of 4 starts are mended: NULL SET `nullcurves`: not lower on its training images in every draw, difference to scratch moved up in every draw (+0.005 / +0.006 / +0.006) †; earlier simulator `kreitner`: not lower on its training images in every draw, difference to scratch moved up in every draw (+0.005 / +0.004 / +0.006) †; `g1_units_svc` ‡: still lower on its training images in every draw, difference to scratch moved up in every draw (+0.006 / +0.004 / +0.004) †; `g1_sprouts_svc` ‡: not lower on its training images in every draw, difference to scratch moved up in every draw (+0.002 / +0.001 / +0.002) †.

## Giarratano: every visible vessel (Dice), k = 1

Scored on the 9 validation images (22 to 30); Dice, mean over those images; three draws of the k training images, the first test's (same images, same seed). Variants run here: RATE. Floor 0.010.

The validation part of this set is NOT clean for the PICTURES of the project's own sets (marked ‡): the renderer's AngioVue numbers were fitted on all 30 scans of the ROSE-1 train folder and the stroke of its `all` label was set on Giarratano regions 1 to 30, training and validation parts alike (round2/judging/transfer/verify.md, section 6, point 4; passed on unverified). Every validation number of a ‡ start on this set stands under that.

**0. The first test's cells made again here (`base`)**: 4 of 4 made; 4 of 4 identical to the first test's record (threshold, score on the trained images, every score of every validation image on both grids, first and last loss, the output check).

- earlier simulator `kreitner`, draw 0: IDENTICAL (Dice 0.786599)
- from scratch, draw 0: IDENTICAL (Dice 0.693444)
- from scratch, draw 1: IDENTICAL (Dice 0.820914)
- from scratch, draw 2: IDENTICAL (Dice 0.806349)

**1. Dice on the validation part** (mean ± SD over the draws; in brackets draw 0 / 1 / 2)

| start | FIRST TEST (scratch 0.002; start 0.0003) | RATE (start 0.002; scratch = base, made again here) |
|---|---|---|
| from scratch | 0.774 ± 0.070 (0.693 / 0.821 / 0.806) *1 | 0.774 ± 0.070 (0.693 / 0.821 / 0.806) *1 |
| NULL SET `nullcurves` | 0.780 ± 0.060 (0.710 / 0.814 / 0.815) | 0.774 ± 0.055 (0.710 / 0.803 / 0.809) *1 |
| earlier simulator `kreitner` | 0.817 ± 0.028 (0.787 / 0.841 / 0.824) *1 | 0.761 ± 0.076 (0.674 / 0.815 / 0.793) *1 |
| `g1_units_svc` ‡ | 0.832 ± 0.024 (0.808 / 0.856 / 0.831) *1 | 0.792 ± 0.055 (0.730 / 0.836 / 0.810) *1 |
| `g1_sprouts_svc` ‡ | 0.832 ± 0.036 (0.792 / 0.862 / 0.842) *1 | 0.784 ± 0.048 (0.731 / 0.823 / 0.799) *1 |

**2. Start minus from scratch under the same variant, on the same draw** (mean ± SD (draw 0 / 1 / 2) → reading)

| start | FIRST TEST: start (0.0003) minus scratch (0.002) | RATE: start (0.002) minus scratch (0.002) |
|---|---|---|
| NULL SET `nullcurves` | +0.006 ± 0.012 (+0.017 / -0.007 / +0.008) → **nothing** (the draws do not agree in sign) | +0.001 ± 0.017 (+0.017 / -0.018 / +0.002) → **nothing** (the draws do not agree in sign) |
| earlier simulator `kreitner` | +0.044 ± 0.043 (+0.093 / +0.020 / +0.018) → **up** | -0.013 ± 0.007 (-0.019 / -0.006 / -0.014) → **nothing** (it does not hold with the wider grid) |
| `g1_units_svc` ‡ | +0.058 ± 0.049 (+0.114 / +0.035 / +0.025) → **up** | +0.018 ± 0.017 (+0.037 / +0.015 / +0.004) → **up** |
| `g1_sprouts_svc` ‡ | +0.059 ± 0.035 (+0.098 / +0.041 / +0.036) → **up** | +0.011 ± 0.024 (+0.038 / +0.002 / -0.008) → **nothing** (the draws do not agree in sign) |

**3. What a variant does to a run, on the same draw** (variant minus the same run with the first test's constants)

| run | variant | minus | difference → reading |
|---|---|---|---|
| NULL SET `nullcurves` | RATE | the first test's run of the same start | -0.005 ± 0.005 (-0.000 / -0.010 / -0.006) → **nothing** (the mean is under the floor of 0.010) † |
| earlier simulator `kreitner` | RATE | the first test's run of the same start | -0.057 ± 0.048 (-0.112 / -0.026 / -0.032) → **down** † |
| `g1_units_svc` ‡ | RATE | the first test's run of the same start | -0.040 ± 0.033 (-0.078 / -0.020 / -0.021) → **down** † |
| `g1_sprouts_svc` ‡ | RATE | the first test's run of the same start | -0.048 ± 0.011 (-0.061 / -0.039 / -0.044) → **down** † |

**4. Is the handicap gone?** The training loss at the end (mean of the last 50 steps) and the score on the k images trained on, each against the run from scratch under the same variant on the same draw (same seed and same number of steps, hence the same windows). In the first test's records of ROSE-1 superficial a pre-trained run ended at a HIGHER loss and scored LOWER on its own training images in every draw.

| start | variant | end loss (draws) | minus scratch (mean; draws) | higher in every draw | score on the trained images (draws) | minus scratch (mean; draws) | lower in every draw | trained minus validation |
|---|---|---|---|---|---|---|---|---|
| from scratch | FIRST TEST | 0.210 / 0.342 / 0.305 |  |  | 0.876 / 0.909 / 0.921 |  |  | +0.128 |
| from scratch | BASE | 0.210 / 0.342 / 0.305 |  |  | 0.876 / 0.909 / 0.921 |  |  | +0.128 |
| NULL SET `nullcurves` | FIRST TEST | 0.239 / 0.362 / 0.349 | +0.031 (+0.029 / +0.019 / +0.044) | YES | 0.880 / 0.897 / 0.900 | -0.010 (+0.003 / -0.012 / -0.020) | no | +0.113 |
| NULL SET `nullcurves` | RATE | 0.178 / 0.253 / 0.243 | -0.061 (-0.032 / -0.089 / -0.062) | no | 0.898 / 0.932 / 0.934 | +0.020 (+0.022 / +0.023 / +0.014) | no | +0.147 |
| earlier simulator `kreitner` | FIRST TEST | 0.239 / 0.385 / 0.364 | +0.044 (+0.030 / +0.042 / +0.059) | YES | 0.875 / 0.892 / 0.901 | -0.012 (-0.001 / -0.016 / -0.020) | YES | +0.072 |
| earlier simulator `kreitner` | BASE | 0.239 |  |  | 0.875 |  |  | +0.089 |
| earlier simulator `kreitner` | RATE | 0.175 / 0.275 / 0.267 | -0.047 (-0.035 / -0.067 / -0.039) | no | 0.872 / 0.926 / 0.928 | +0.007 (-0.004 / +0.017 / +0.007) | no | +0.148 |
| `g1_units_svc` ‡ | FIRST TEST | 0.249 / 0.412 / 0.394 | +0.066 (+0.039 / +0.069 / +0.089) | YES | 0.890 / 0.890 / 0.896 | -0.010 (+0.013 / -0.018 / -0.024) | no | +0.060 |
| `g1_units_svc` ‡ | RATE | 0.203 / 0.334 / 0.329 | +0.003 (-0.007 / -0.008 / +0.024) | no | 0.888 / 0.907 / 0.914 | +0.001 (+0.011 / -0.001 / -0.007) | no | +0.111 |
| `g1_sprouts_svc` ‡ | FIRST TEST | 0.246 / 0.413 / 0.386 | +0.062 (+0.036 / +0.071 / +0.080) | YES | 0.885 / 0.889 / 0.898 | -0.012 (+0.008 / -0.020 / -0.023) | no | +0.058 |
| `g1_sprouts_svc` ‡ | RATE | 0.209 / 0.342 / 0.325 | +0.006 (-0.001 / +0.000 / +0.020) | no | 0.869 / 0.909 / 0.914 | -0.005 (-0.008 / +0.001 / -0.007) | no | +0.113 |

**5. One pre-trained start minus another, on the same draw, under each variant** (a minus b)

| a minus b | FIRST TEST | RATE |
|---|---|---|
| earlier simulator `kreitner` minus NULL SET `nullcurves` | +0.038 ± 0.034 (+0.076 / +0.027 / +0.010) → **up** | -0.013 ± 0.024 (-0.036 / +0.012 / -0.016) → **nothing** (the draws do not agree in sign) |
| `g1_units_svc` ‡ minus NULL SET `nullcurves` | +0.052 ± 0.041 (+0.097 / +0.043 / +0.017) → **up** | +0.018 ± 0.016 (+0.020 / +0.033 / +0.001) → **up** |
| `g1_sprouts_svc` ‡ minus NULL SET `nullcurves` | +0.053 ± 0.027 (+0.081 / +0.049 / +0.028) → **up** | +0.010 ± 0.018 (+0.021 / +0.020 / -0.010) → **nothing** (the draws do not agree in sign) |
| `g1_units_svc` ‡ minus earlier simulator `kreitner` | +0.014 ± 0.007 (+0.021 / +0.016 / +0.007) → **up** | +0.031 ± 0.021 (+0.056 / +0.021 / +0.017) → **nothing** (it does not hold with the wider grid) |
| `g1_sprouts_svc` ‡ minus earlier simulator `kreitner` | +0.015 ± 0.008 (+0.005 / +0.021 / +0.018) → **up** | +0.024 ± 0.029 (+0.057 / +0.008 / +0.006) → **nothing** (the mean is not above the spread over the draws) |
| `g1_sprouts_svc` ‡ minus `g1_units_svc` ‡ | +0.000 ± 0.014 (-0.016 / +0.006 / +0.011) → **nothing** (the draws do not agree in sign) | -0.008 ± 0.008 (+0.001 / -0.013 / -0.011) → **nothing** (the draws do not agree in sign) |

**6. Beside the score**

| start | variant | steps | rate | thresholds (harness grid; wider grid) | marked on validation (draws; labelled) | highest output per draw | same score, wider grid | training time, s |
|---|---|---|---|---|---|---|---|---|
| from scratch | FIRST TEST | 500 | 0.002 | 0.05 / 0.5 / 0.5; 0.05 / 0.5 / 0.5 | 0.238 / 0.411 / 0.451 (0.371) | 0.9985 / 1.0000 / 1.0000 | 0.774 ± 0.070 | 24 |
| from scratch | BASE | 500 | 0.002 | 0.05 / 0.5 / 0.5; 0.05 / 0.5 / 0.5 | 0.238 / 0.411 / 0.451 (0.371) | 0.9985 / 1.0000 / 1.0000 | 0.774 ± 0.070 | 25 |
| NULL SET `nullcurves` | FIRST TEST | 500 | 0.0003 | 0.25 / 0.4 / 0.5; 0.25 / 0.4 / 0.5 | 0.236 / 0.441 / 0.449 (0.371) | 1.0000 / 1.0000 / 1.0000 | 0.780 ± 0.060 | 24 |
| NULL SET `nullcurves` | RATE | 500 | 0.002 | 0.05 / 0.45 / 0.55; 0.05 / 0.45 / 0.55 | 0.248 / 0.421 / 0.440 (0.371) | 1.0000 / 1.0000 / 1.0000 | 0.774 ± 0.055 | 24 |
| earlier simulator `kreitner` | FIRST TEST | 500 | 0.0003 | 0.05 / 0.35 / 0.55; 0.05 / 0.35 / 0.55 | 0.314 / 0.419 / 0.424 (0.371) | 1.0000 / 1.0000 / 1.0000 | 0.817 ± 0.028 | 23 |
| earlier simulator `kreitner` | BASE | 500 | 0.0003 | 0.05; 0.05 | 0.314 (0.371) | 1.0000 | 0.787 ± 0.000 | 25 |
| earlier simulator `kreitner` | RATE | 500 | 0.002 | 0.05 / 0.5 / 0.5; 0.01 / 0.5 / 0.5 | 0.215 / 0.395 / 0.457 (0.371) | 1.0000 / 1.0000 / 1.0000 | 0.780 ± 0.042 | 24 |
| `g1_units_svc` ‡ | FIRST TEST | 500 | 0.0003 | 0.05 / 0.5 / 0.5; 0.05 / 0.5 / 0.5 | 0.331 / 0.390 / 0.443 (0.371) | 1.0000 / 1.0000 / 1.0000 | 0.832 ± 0.024 | 24 |
| `g1_units_svc` ‡ | RATE | 500 | 0.002 | 0.05 / 0.5 / 0.5; 0.05 / 0.5 / 0.5 | 0.249 / 0.395 / 0.460 (0.371) | 0.9999 / 1.0000 / 1.0000 | 0.792 ± 0.055 | 25 |
| `g1_sprouts_svc` ‡ | FIRST TEST | 500 | 0.0003 | 0.05 / 0.45 / 0.45; 0.05 / 0.45 / 0.45 | 0.319 / 0.392 / 0.434 (0.371) | 0.9999 / 1.0000 / 1.0000 | 0.832 ± 0.036 | 24 |
| `g1_sprouts_svc` ‡ | RATE | 500 | 0.002 | 0.05 / 0.4 / 0.5; 0.05 / 0.4 / 0.5 | 0.261 / 0.425 / 0.469 (0.371) | 0.9999 / 1.0000 / 1.0000 | 0.784 ± 0.048 | 24 |

**7. The loss over the run** (this experiment's records keep the loss of every step; mean over the draws of the mean loss in a twentieth of the steps; the first test's records hold no curve). 'Fall over the last fifth' = the mean of the 17th and 18th twentieth minus the mean of the 19th and 20th: by the schedule the rate there is 11 % to 1 % of its peak, so every run is nearly flat at its end whether or not it has converged.

| start | variant | 1st | 5th | 10th | 15th | 17th | 18th | 19th | 20th twentieth | fall over the last fifth | fall from the 10th to the 20th |
|---|---|---|---|---|---|---|---|---|---|---|---|
| from scratch | BASE | 1.017 | 0.418 | 0.338 | 0.300 | 0.295 | 0.287 | 0.286 | 0.286 | +0.005 | +0.052 |
| NULL SET `nullcurves` | RATE | 0.472 | 0.341 | 0.282 | 0.239 | 0.236 | 0.226 | 0.226 | 0.224 | +0.006 | +0.059 |
| earlier simulator `kreitner` | BASE | 0.463 | 0.278 | 0.249 | 0.237 | 0.240 | 0.242 | 0.241 | 0.238 | +0.002 | +0.011 |
| earlier simulator `kreitner` | RATE | 0.455 | 0.340 | 0.289 | 0.252 | 0.249 | 0.240 | 0.240 | 0.238 | +0.006 | +0.051 |
| `g1_units_svc` ‡ | RATE | 0.473 | 0.349 | 0.319 | 0.298 | 0.296 | 0.289 | 0.290 | 0.288 | +0.004 | +0.031 |
| `g1_sprouts_svc` ‡ | RATE | 0.495 | 0.349 | 0.319 | 0.299 | 0.300 | 0.292 | 0.292 | 0.292 | +0.004 | +0.027 |

**8. The statements of the addendum (section 5), computed**

- NULL SET `nullcurves`: first test +0.006 (nothing). RATE: +0.001 ± 0.017 (nothing): no difference to from scratch is shown; on its training images +0.020 against scratch, end loss -0.061. (One variant: this statement rests on one way of taking the handicap out.)
- earlier simulator `kreitner`: first test +0.044 (up). RATE: -0.013 ± 0.007 (nothing): no difference to from scratch is shown; on its training images +0.007 against scratch, end loss -0.047. (One variant: this statement rests on one way of taking the handicap out.)
- `g1_units_svc` ‡: first test +0.058 (up). RATE: +0.018 ± 0.017 (up): HELPS: above from scratch under this variant; on its training images +0.001 against scratch, end loss +0.003. (One variant: this statement rests on one way of taking the handicap out.)
- `g1_sprouts_svc` ‡: first test +0.059 (up). RATE: +0.011 ± 0.024 (nothing): no difference to from scratch is shown; on its training images -0.005 against scratch, end loss +0.006. (One variant: this statement rests on one way of taking the handicap out.)

