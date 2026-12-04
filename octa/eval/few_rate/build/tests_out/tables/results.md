# The second few-label experiment (is 'no help at twenty labels' a slower fine-tuning?): tables

Written 2026-12-04 04:48:16 UTC by `code/fr_tables.py` from the records in `runs/` that carry the SHA-256 of this experiment's addendum (`f9402eaead09d1a07cd1efedb259499f420849112d0714060e58c672f6ac0bfe`): 40 of 40 jobs of the plan have a record. Beside them: 24 records of the first test (`eval/few_dev/runs/`, addendum `ffffffffffff...`), read and not changed.

This experiment was designed AFTER the first test's numbers were seen (addendum, section 1). Its records are never pooled with the first test's: a difference that is read by the rule is formed between two records of this experiment (RATE, LONG, SLOW, base) or between two records of the first test (column FIRST TEST). † marks a number formed between a record of this experiment and one of the first test (same draw, same seed, one thing changed): a description, with the reading the same criteria would give. Validation parts only; no test image was opened. A table per test and k; no number across tests.

Variants: **RATE** = a pre-trained start continued at 0.002 (the rate of training from scratch) for the first test's steps; its run from scratch is the first test's own cell, made again here (`base`). **LONG** = the first test's rates (scratch 0.002, start 0.0003) for four times the steps, both kinds of run. **SLOW** = from scratch at 0.0003 for the first test's steps (what the rate does by itself). The reading of a cell is the first test's rule, unchanged: **up / down** = the three per-draw differences have one sign, their mean is above their spread and not under the floor, and the same holds with the wider threshold grid; **nothing** = anything less. With three draws a cell passes the first two conditions by chance about once in five cells when there is no difference at all, so a single cell is weak. Marks: * n = the threshold sits at an end of the grid in n draws; ^c n = n runs have a network with a ceiling; ^0 n = n runs mark nothing on a validation picture.

Records in `runs/` that are NOT used:

- fewrate__foreign.json: made under another addendum (eeeeeeeeeeee)

## Overview: start minus from scratch under the same variant (mean of three draws → reading)

| test | k | start | FIRST TEST | RATE | LONG | share of the first test's deficit that is gone: RATE / LONG | the variants agree |
|---|---|---|---|---|---|---|---|
| Giarratano | 20 | NULL SET `nullcurves` | -0.012 → down | +0.002 → nothing | -0.012 → down | 117% / -3% | NO |
| Giarratano | 20 | earlier simulator `kreitner` | -0.005 → nothing | +0.015 → up | +0.000 → nothing | 387% / 100% | NO |
| Giarratano | 20 | `g1_units_svc` ‡ | -0.011 → down | +0.015 → nothing | -0.030 → down | 239% / -173% | NO |
| Giarratano | 1 | NULL SET `nullcurves` | +0.045 → up | -0.015 → down | not run | - / - | - |
| Giarratano | 1 | earlier simulator `kreitner` | +0.010 → up | +0.020 → up | not run | - / - | - |
| Giarratano | 1 | `g1_units_svc` ‡ | +0.000 → nothing | +0.001 → nothing | not run | - / - | - |

The share is formed only where the first test's three differences to scratch are all negative: 1 minus (the variant's mean difference) / (the first test's). Above 100 % means the start is ahead of scratch under the variant; it is a description, and where the first test's difference was under the floor it is a share of very little.

## Over k (carried = the same direction at both k that the variant has on the test)

| test | variant | a minus b | readings by k | over k |
|---|---|---|---|---|
| Giarratano | RATE | NULL SET `nullcurves` minus from scratch | k = 1: down, k = 20: nothing | at one k only |
| Giarratano | RATE | earlier simulator `kreitner` minus from scratch | k = 1: up, k = 20: up | carried, up |
| Giarratano | RATE | `g1_units_svc` ‡ minus from scratch | k = 1: nothing, k = 20: nothing | nothing |
| Giarratano | RATE | earlier simulator `kreitner` minus NULL SET `nullcurves` | k = 1: up, k = 20: up | carried, up |
| Giarratano | RATE | `g1_units_svc` ‡ minus NULL SET `nullcurves` | k = 1: up, k = 20: nothing | at one k only |
| Giarratano | RATE | `g1_units_svc` ‡ minus earlier simulator `kreitner` | k = 1: down, k = 20: nothing | at one k only |

## Better use of labels, or a saving of training time (rule 7 of the first addendum, applied to each variant)

- Giarratano, RATE, NULL SET `nullcurves`: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- Giarratano, RATE, earlier simulator `kreitner`: speaks for better use of labels: the gain remains at k = 20
- Giarratano, RATE, `g1_units_svc` ‡: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- Giarratano, LONG, NULL SET `nullcurves`: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- Giarratano, LONG, earlier simulator `kreitner`: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- Giarratano, LONG, `g1_units_svc` ‡: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)

## Giarratano: every visible vessel (Dice), k = 20

Scored on the 2 validation images (22 to 23); Dice, mean over those images; three draws of the k training images, the first test's (same images, same seed). Variants run here: RATE, LONG, SLOW. Floor 0.010.

The validation part of this set is NOT clean for the PICTURES of the project's own sets (marked ‡): the renderer's AngioVue numbers were fitted on all 30 scans of the ROSE-1 train folder and the stroke of its `all` label was set on Giarratano regions 1 to 30, training and validation parts alike (round2/judging/transfer/verify.md, section 6, point 4; passed on unverified). Every validation number of a ‡ start on this set stands under that.

**0. The first test's cells made again here (`base`)**: 4 of 4 made; 3 of 4 identical to the first test's record (threshold, score on the trained images, every score of every validation image on both grids, first and last loss, the output check).

- earlier simulator `kreitner`, draw 0: IDENTICAL (Dice 0.756000)
- from scratch, draw 0: IDENTICAL (Dice 0.760000)
- from scratch, draw 1: IDENTICAL (Dice 0.762000)
- from scratch, draw 2: DIFFERENT: largest difference of a score 0; fields ['loss_last']; here 0.761000, first test 0.761000

**1. Dice on the validation part** (mean ± SD over the draws; in brackets draw 0 / 1 / 2)

| start | FIRST TEST (scratch 0.002; start 0.0003) | RATE (start 0.002; scratch = base, made again here) | LONG (4 x steps) | SLOW (scratch 0.0003) |
|---|---|---|---|---|
| from scratch | 0.761 ± 0.001 (0.760 / 0.762 / 0.761) | 0.761 ± 0.001 (0.760 / 0.762 / 0.761) | 0.771 ± 0.001 (0.770 / 0.772 / 0.771) | 0.702 ± 0.003 (0.700 / 0.705 / 0.702) |
| NULL SET `nullcurves` | 0.749 ± 0.001 (0.748 / 0.750 / 0.750) | 0.763 ± 0.002 (0.762 / 0.765 / 0.762) | 0.759 ± 0.001 (0.758 / 0.759 / 0.760) | - |
| earlier simulator `kreitner` | 0.756 ± 0.001 (0.756 / 0.755 / 0.756) | 0.776 ± 0.002 (0.775 / 0.778 / 0.776) | 0.771 ± 0.001 (0.771 / 0.770 / 0.772) | - |
| `g1_units_svc` ‡ | 0.750 ± 0.001 (0.750 / 0.751 / 0.749) | 0.776 ± 0.002 (0.775 / 0.778 / 0.776) | 0.741 ± 0.001 (0.740 / 0.742 / 0.741) | - |

**2. Start minus from scratch under the same variant, on the same draw** (mean ± SD (draw 0 / 1 / 2) → reading)

| start | FIRST TEST: start (0.0003) minus scratch (0.002) | RATE: start (0.002) minus scratch (0.002) | LONG: start minus scratch, both 4 x steps | † the first test's start (0.0003) minus SLOW scratch (0.0003): the same low rate |
|---|---|---|---|---|
| NULL SET `nullcurves` | -0.012 ± 0.001 (-0.012 / -0.012 / -0.011) → **down** | +0.002 ± 0.001 (+0.002 / +0.003 / +0.001) → **nothing** (the mean is under the floor of 0.010) | -0.012 ± 0.001 (-0.012 / -0.013 / -0.011) → **down** | +0.047 ± 0.002 (+0.048 / +0.045 / +0.048) → **up** † |
| earlier simulator `kreitner` | -0.005 ± 0.002 (-0.004 / -0.007 / -0.005) → **nothing** (the mean is under the floor of 0.010) | +0.015 ± 0.001 (+0.015 / +0.016 / +0.015) → **up** | +0.000 ± 0.002 (+0.001 / -0.002 / +0.001) → **nothing** (the draws do not agree in sign) | +0.053 ± 0.003 (+0.056 / +0.050 / +0.054) → **up** † |
| `g1_units_svc` ‡ | -0.011 ± 0.001 (-0.010 / -0.011 / -0.012) → **down** | +0.015 ± 0.001 (+0.015 / +0.016 / +0.015) → **nothing** (it does not hold with the wider grid) | -0.030 ± 0.000 (-0.030 / -0.030 / -0.030) → **down** | +0.048 ± 0.002 (+0.050 / +0.046 / +0.047) → **up** † |

**3. What a variant does to a run, on the same draw** (variant minus the same run with the first test's constants)

| run | variant | minus | difference → reading |
|---|---|---|---|
| from scratch | LONG | from scratch with the first test's constants, made again here (base) | +0.010 ± 0.000 (+0.010 / +0.010 / +0.010) → **up** |
| from scratch | SLOW | from scratch with the first test's constants, made again here (base) | -0.059 ± 0.002 (-0.060 / -0.057 / -0.059) → **down** |
| NULL SET `nullcurves` | RATE | the first test's run of the same start | +0.014 ± 0.002 (+0.014 / +0.015 / +0.012) → **up** † |
| NULL SET `nullcurves` | LONG | the first test's run of the same start | +0.010 ± 0.001 (+0.010 / +0.009 / +0.010) → **nothing** (the mean is under the floor of 0.010) † |
| earlier simulator `kreitner` | RATE | the first test's run of the same start | +0.021 ± 0.002 (+0.019 / +0.023 / +0.020) → **up** † |
| earlier simulator `kreitner` | LONG | the first test's run of the same start | +0.015 ± 0.001 (+0.015 / +0.015 / +0.016) → **up** † |
| `g1_units_svc` ‡ | RATE | the first test's run of the same start | +0.026 ± 0.001 (+0.025 / +0.027 / +0.027) → **up** † |
| `g1_units_svc` ‡ | LONG | the first test's run of the same start | -0.009 ± 0.001 (-0.010 / -0.009 / -0.008) → **nothing** (the mean is under the floor of 0.010) † |

**4. Is the handicap gone?** The training loss at the end (mean of the last 50 steps) and the score on the k images trained on, each against the run from scratch under the same variant on the same draw (same seed and same number of steps, hence the same windows). In the first test's records of ROSE-1 superficial a pre-trained run ended at a HIGHER loss and scored LOWER on its own training images in every draw.

| start | variant | end loss (draws) | minus scratch (mean; draws) | higher in every draw | score on the trained images (draws) | minus scratch (mean; draws) | lower in every draw | trained minus validation |
|---|---|---|---|---|---|---|---|---|
| from scratch | FIRST TEST | 0.500 / 0.500 / 0.500 |  |  | 0.800 / 0.800 / 0.800 |  |  | +0.039 |
| from scratch | BASE | 0.500 / 0.500 / 0.500 |  |  | 0.800 / 0.800 / 0.800 |  |  | +0.039 |
| from scratch | LONG | 0.450 / 0.450 / 0.450 |  |  | 0.830 / 0.830 / 0.830 |  |  | +0.059 |
| from scratch | SLOW | 0.600 / 0.600 / 0.600 |  |  | 0.700 / 0.700 / 0.700 |  |  | -0.002 |
| NULL SET `nullcurves` | FIRST TEST | 0.520 / 0.520 / 0.520 | +0.020 (+0.020 / +0.020 / +0.020) | YES | 0.790 / 0.790 / 0.790 | -0.010 (-0.010 / -0.010 / -0.010) | YES | +0.041 |
| NULL SET `nullcurves` | RATE | 0.490 / 0.490 / 0.490 | -0.010 (-0.010 / -0.010 / -0.010) | no | 0.790 / 0.790 / 0.810 | -0.003 (-0.010 / -0.010 / +0.010) | no | +0.034 |
| NULL SET `nullcurves` | LONG | 0.460 / 0.460 / 0.460 | +0.010 (+0.010 / +0.010 / +0.010) | YES | 0.820 / 0.820 / 0.820 | -0.010 (-0.010 / -0.010 / -0.010) | YES | +0.061 |
| earlier simulator `kreitner` | FIRST TEST | 0.520 / 0.520 / 0.520 | +0.020 (+0.020 / +0.020 / +0.020) | YES | 0.795 / 0.795 / 0.795 | -0.005 (-0.005 / -0.005 / -0.005) | YES | +0.039 |
| earlier simulator `kreitner` | BASE | 0.520 |  |  | 0.795 |  |  | +0.039 |
| earlier simulator `kreitner` | RATE | 0.490 / 0.490 / 0.490 | -0.010 (-0.010 / -0.010 / -0.010) | no | 0.810 / 0.810 / 0.810 | +0.010 (+0.010 / +0.010 / +0.010) | no | +0.034 |
| earlier simulator `kreitner` | LONG | 0.460 / 0.460 / 0.460 | +0.010 (+0.010 / +0.010 / +0.010) | YES | 0.830 / 0.830 / 0.830 | +0.000 (+0.000 / +0.000 / +0.000) | no | +0.059 |
| `g1_units_svc` ‡ | FIRST TEST | 0.520 / 0.520 / 0.520 | +0.020 (+0.020 / +0.020 / +0.020) | YES | 0.780 / 0.780 / 0.780 | -0.020 (-0.020 / -0.020 / -0.020) | YES | +0.030 |
| `g1_units_svc` ‡ | RATE | 0.490 / 0.490 / 0.490 | -0.010 (-0.010 / -0.010 / -0.010) | no | 0.810 / 0.810 / 0.810 | +0.010 (+0.010 / +0.010 / +0.010) | no | +0.034 |
| `g1_units_svc` ‡ | LONG | 0.460 / 0.460 / 0.460 | +0.010 (+0.010 / +0.010 / +0.010) | YES | 0.820 / 0.820 / 0.820 | -0.010 (-0.010 / -0.010 / -0.010) | YES | +0.079 |

**5. One pre-trained start minus another, on the same draw, under each variant** (a minus b)

| a minus b | FIRST TEST | RATE | LONG |
|---|---|---|---|
| earlier simulator `kreitner` minus NULL SET `nullcurves` | +0.006 ± 0.002 (+0.008 / +0.005 / +0.006) → **nothing** (the mean is under the floor of 0.010) | +0.013 ± 0.001 (+0.013 / +0.013 / +0.014) → **up** | +0.012 ± 0.001 (+0.013 / +0.011 / +0.012) → **up** |
| `g1_units_svc` ‡ minus NULL SET `nullcurves` | +0.001 ± 0.002 (+0.002 / +0.001 / -0.001) → **nothing** (the draws do not agree in sign) | +0.013 ± 0.001 (+0.013 / +0.013 / +0.014) → **nothing** (it does not hold with the wider grid) | -0.018 ± 0.001 (-0.018 / -0.017 / -0.019) → **down** |
| `g1_units_svc` ‡ minus earlier simulator `kreitner` | -0.006 ± 0.002 (-0.006 / -0.004 / -0.007) → **nothing** (the mean is under the floor of 0.010) | +0.000 ± 0.000 (+0.000 / +0.000 / +0.000) → **nothing** (the draws do not agree in sign) | -0.030 ± 0.002 (-0.031 / -0.028 / -0.031) → **down** |

**6. Beside the score**

| start | variant | steps | rate | thresholds (harness grid; wider grid) | marked on validation (draws; labelled) | highest output per draw | same score, wider grid | training time, s |
|---|---|---|---|---|---|---|---|---|
| from scratch | FIRST TEST | 40 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.200 / 0.200 / 0.200 (0.210) | 0.9900 / 0.9900 / 0.9900 | 0.761 ± 0.001 | 1 |
| from scratch | BASE | 40 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.200 / 0.200 / 0.200 (0.210) | 0.9900 / 0.9900 / 0.9900 | 0.761 ± 0.001 | 1 |
| from scratch | LONG | 160 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.200 / 0.200 / 0.200 (0.210) | 0.9900 / 0.9900 / 0.9900 | 0.771 ± 0.001 | 1 |
| from scratch | SLOW | 40 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.200 / 0.200 / 0.200 (0.210) | 0.9900 / 0.9900 / 0.9900 | 0.702 ± 0.003 | 1 |
| NULL SET `nullcurves` | FIRST TEST | 40 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.200 / 0.200 / 0.200 (0.210) | 0.9900 / 0.9900 / 0.9900 | 0.749 ± 0.001 | 1 |
| NULL SET `nullcurves` | RATE | 40 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.200 / 0.200 / 0.200 (0.210) | 0.9900 / 0.9900 / 0.9900 | 0.763 ± 0.002 | 1 |
| NULL SET `nullcurves` | LONG | 160 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.200 / 0.200 / 0.200 (0.210) | 0.9900 / 0.9900 / 0.9900 | 0.759 ± 0.001 | 1 |
| earlier simulator `kreitner` | FIRST TEST | 40 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.200 / 0.200 / 0.200 (0.210) | 0.9900 / 0.9900 / 0.9900 | 0.756 ± 0.001 | 1 |
| earlier simulator `kreitner` | BASE | 40 | 0.0003 | 0.5; 0.5 | 0.200 (0.210) | 0.9900 | 0.756 ± 0.000 | 1 |
| earlier simulator `kreitner` | RATE | 40 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.200 / 0.200 / 0.200 (0.210) | 0.9900 / 0.9900 / 0.9900 | 0.776 ± 0.002 | 1 |
| earlier simulator `kreitner` | LONG | 160 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.200 / 0.200 / 0.200 (0.210) | 0.9900 / 0.9900 / 0.9900 | 0.771 ± 0.001 | 1 |
| `g1_units_svc` ‡ | FIRST TEST | 40 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.200 / 0.200 / 0.200 (0.210) | 0.9900 / 0.9900 / 0.9900 | 0.750 ± 0.001 | 1 |
| `g1_units_svc` ‡ | RATE | 40 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.200 / 0.200 / 0.200 (0.210) | 0.9900 / 0.9900 / 0.9900 | 0.769 ± 0.012 | 1 |
| `g1_units_svc` ‡ | LONG | 160 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.200 / 0.200 / 0.200 (0.210) | 0.9900 / 0.9900 / 0.9900 | 0.741 ± 0.001 | 1 |

**7. The loss over the run** (this experiment's records keep the loss of every step; mean over the draws of the mean loss in a twentieth of the steps; the first test's records hold no curve). 'Fall over the last fifth' = the mean of the 17th and 18th twentieth minus the mean of the 19th and 20th: by the schedule the rate there is 11 % to 1 % of its peak, so every run is nearly flat at its end whether or not it has converged.

| start | variant | 1st | 5th | 10th | 15th | 17th | 18th | 19th | 20th twentieth | fall over the last fifth | fall from the 10th to the 20th |
|---|---|---|---|---|---|---|---|---|---|---|---|
| from scratch | BASE | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | +0.000 | +0.000 |
| from scratch | LONG | 0.450 | 0.450 | 0.450 | 0.450 | 0.450 | 0.450 | 0.450 | 0.450 | +0.000 | +0.000 |
| from scratch | SLOW | 0.600 | 0.600 | 0.600 | 0.600 | 0.600 | 0.600 | 0.600 | 0.600 | +0.000 | +0.000 |
| NULL SET `nullcurves` | RATE | 0.490 | 0.490 | 0.490 | 0.490 | 0.490 | 0.490 | 0.490 | 0.490 | +0.000 | +0.000 |
| NULL SET `nullcurves` | LONG | 0.460 | 0.460 | 0.460 | 0.460 | 0.460 | 0.460 | 0.460 | 0.460 | +0.000 | +0.000 |
| earlier simulator `kreitner` | BASE | 0.520 | 0.520 | 0.520 | 0.520 | 0.520 | 0.520 | 0.520 | 0.520 | +0.000 | +0.000 |
| earlier simulator `kreitner` | RATE | 0.490 | 0.490 | 0.490 | 0.490 | 0.490 | 0.490 | 0.490 | 0.490 | +0.000 | +0.000 |
| earlier simulator `kreitner` | LONG | 0.460 | 0.460 | 0.460 | 0.460 | 0.460 | 0.460 | 0.460 | 0.460 | +0.000 | +0.000 |
| `g1_units_svc` ‡ | RATE | 0.490 | 0.490 | 0.490 | 0.490 | 0.490 | 0.490 | 0.490 | 0.490 | +0.000 | +0.000 |
| `g1_units_svc` ‡ | LONG | 0.460 | 0.460 | 0.460 | 0.460 | 0.460 | 0.460 | 0.460 | 0.460 | +0.000 | +0.000 |

**8. The statements of the addendum (section 5), computed**

- NULL SET `nullcurves`: first test -0.012 (down). RATE: +0.002 ± 0.001 (nothing): no difference to from scratch is shown; the cost that the first test read is not read under this variant; on its training images -0.003 against scratch, end loss -0.010; 117% of the first test's deficit is gone. LONG: -0.012 ± 0.001 (down): STILL BELOW from scratch, and still lower on its own training images in every draw: this variant has not taken the handicap out; on its training images -0.010 against scratch, end loss +0.010; -3% of the first test's deficit is gone. THE TWO VARIANTS DO NOT AGREE: the answer depends on how the handicap is taken out.
- earlier simulator `kreitner`: first test -0.005 (nothing). RATE: +0.015 ± 0.001 (up): HELPS: above from scratch under this variant; on its training images +0.010 against scratch, end loss -0.010; 387% of the first test's deficit is gone. LONG: +0.000 ± 0.002 (nothing): no difference to from scratch is shown; on its training images +0.000 against scratch, end loss +0.010; 100% of the first test's deficit is gone. THE TWO VARIANTS DO NOT AGREE: the answer depends on how the handicap is taken out.
- `g1_units_svc` ‡: first test -0.011 (down). RATE: +0.015 ± 0.001 (nothing): no difference to from scratch is shown; the cost that the first test read is not read under this variant; on its training images +0.010 against scratch, end loss -0.010; 239% of the first test's deficit is gone. LONG: -0.030 ± 0.000 (down): STILL BELOW from scratch, and still lower on its own training images in every draw: this variant has not taken the handicap out; on its training images -0.010 against scratch, end loss +0.010; -173% of the first test's deficit is gone. THE TWO VARIANTS DO NOT AGREE: the answer depends on how the handicap is taken out.

**9. Was the handicap real here?** (addendum 5.4) THE HANDICAP WAS REAL: the rate alone costs training from scratch more than the floor, and at the rate of training from scratch the starts no longer show what the diagnosis found. (a) SLOW minus base, from scratch: -0.059, reads down. (b) under RATE 3 of 3 starts are mended: NULL SET `nullcurves`: not lower on its training images in every draw, difference to scratch moved up in every draw (+0.014 / +0.015 / +0.012) †; earlier simulator `kreitner`: not lower on its training images in every draw, difference to scratch moved up in every draw (+0.019 / +0.023 / +0.020) †; `g1_units_svc` ‡: not lower on its training images in every draw, difference to scratch moved up in every draw (+0.025 / +0.027 / +0.027) †.

## Giarratano: every visible vessel (Dice), k = 1

Scored on the 2 validation images (22 to 23); Dice, mean over those images; three draws of the k training images, the first test's (same images, same seed). Variants run here: RATE. Floor 0.010.

The validation part of this set is NOT clean for the PICTURES of the project's own sets (marked ‡): the renderer's AngioVue numbers were fitted on all 30 scans of the ROSE-1 train folder and the stroke of its `all` label was set on Giarratano regions 1 to 30, training and validation parts alike (round2/judging/transfer/verify.md, section 6, point 4; passed on unverified). Every validation number of a ‡ start on this set stands under that.

**0. The first test's cells made again here (`base`)**: 3 of 3 made; 3 of 3 identical to the first test's record (threshold, score on the trained images, every score of every validation image on both grids, first and last loss, the output check).

- from scratch, draw 0: IDENTICAL (Dice 0.700000)
- from scratch, draw 1: IDENTICAL (Dice 0.720000)
- from scratch, draw 2: IDENTICAL (Dice 0.710000)

**1. Dice on the validation part** (mean ± SD over the draws; in brackets draw 0 / 1 / 2)

| start | FIRST TEST (scratch 0.002; start 0.0003) | RATE (start 0.002; scratch = base, made again here) |
|---|---|---|
| from scratch | 0.710 ± 0.010 (0.700 / 0.720 / 0.710) | 0.710 ± 0.010 (0.700 / 0.720 / 0.710) |
| NULL SET `nullcurves` | 0.755 ± 0.005 (0.750 / 0.760 / 0.755) | 0.695 ± 0.005 (0.690 / 0.700 / 0.695) |
| earlier simulator `kreitner` | 0.720 ± 0.010 (0.710 / 0.730 / 0.720) | 0.730 ± 0.010 (0.720 / 0.740 / 0.730) |
| `g1_units_svc` ‡ | 0.710 ± 0.010 (0.700 / 0.720 / 0.710) | 0.711 ± 0.005 (0.705 / 0.715 / 0.712) |

**2. Start minus from scratch under the same variant, on the same draw** (mean ± SD (draw 0 / 1 / 2) → reading)

| start | FIRST TEST: start (0.0003) minus scratch (0.002) | RATE: start (0.002) minus scratch (0.002) |
|---|---|---|
| NULL SET `nullcurves` | +0.045 ± 0.005 (+0.050 / +0.040 / +0.045) → **up** | -0.015 ± 0.005 (-0.010 / -0.020 / -0.015) → **down** |
| earlier simulator `kreitner` | +0.010 ± 0.000 (+0.010 / +0.010 / +0.010) → **up** | +0.020 ± 0.000 (+0.020 / +0.020 / +0.020) → **up** |
| `g1_units_svc` ‡ | +0.000 ± 0.000 (+0.000 / +0.000 / +0.000) → **nothing** (the draws do not agree in sign) | +0.001 ± 0.005 (+0.005 / -0.005 / +0.002) → **nothing** (the draws do not agree in sign) |

**3. What a variant does to a run, on the same draw** (variant minus the same run with the first test's constants)

| run | variant | minus | difference → reading |
|---|---|---|---|
| NULL SET `nullcurves` | RATE | the first test's run of the same start | -0.060 ± 0.000 (-0.060 / -0.060 / -0.060) → **down** † |
| earlier simulator `kreitner` | RATE | the first test's run of the same start | +0.010 ± 0.000 (+0.010 / +0.010 / +0.010) → **up** † |
| `g1_units_svc` ‡ | RATE | the first test's run of the same start | +0.001 ± 0.005 (+0.005 / -0.005 / +0.002) → **nothing** (the draws do not agree in sign) † |

**4. Is the handicap gone?** The training loss at the end (mean of the last 50 steps) and the score on the k images trained on, each against the run from scratch under the same variant on the same draw (same seed and same number of steps, hence the same windows). In the first test's records of ROSE-1 superficial a pre-trained run ended at a HIGHER loss and scored LOWER on its own training images in every draw.

| start | variant | end loss (draws) | minus scratch (mean; draws) | higher in every draw | score on the trained images (draws) | minus scratch (mean; draws) | lower in every draw | trained minus validation |
|---|---|---|---|---|---|---|---|---|
| from scratch | FIRST TEST | 0.500 / 0.500 / 0.500 |  |  | 0.800 / 0.800 / 0.800 |  |  | +0.090 |
| from scratch | BASE | 0.500 / 0.500 / 0.500 |  |  | 0.800 / 0.800 / 0.800 |  |  | +0.090 |
| NULL SET `nullcurves` | FIRST TEST | 0.500 / 0.500 / 0.500 | +0.000 (+0.000 / +0.000 / +0.000) | no | 0.800 / 0.800 / 0.800 | +0.000 (+0.000 / +0.000 / +0.000) | no | +0.045 |
| NULL SET `nullcurves` | RATE | 0.500 / 0.500 / 0.500 | +0.000 (+0.000 / +0.000 / +0.000) | no | 0.800 / 0.800 / 0.800 | +0.000 (+0.000 / +0.000 / +0.000) | no | +0.105 |
| earlier simulator `kreitner` | FIRST TEST | 0.500 / 0.500 / 0.500 | +0.000 (+0.000 / +0.000 / +0.000) | no | 0.800 / 0.800 / 0.800 | +0.000 (+0.000 / +0.000 / +0.000) | no | +0.080 |
| earlier simulator `kreitner` | RATE | 0.500 / 0.500 / 0.500 | +0.000 (+0.000 / +0.000 / +0.000) | no | 0.800 / 0.800 / 0.800 | +0.000 (+0.000 / +0.000 / +0.000) | no | +0.070 |
| `g1_units_svc` ‡ | FIRST TEST | 0.500 / 0.500 / 0.500 | +0.000 (+0.000 / +0.000 / +0.000) | no | 0.800 / 0.800 / 0.800 | +0.000 (+0.000 / +0.000 / +0.000) | no | +0.090 |
| `g1_units_svc` ‡ | RATE | 0.500 / 0.500 / 0.500 | +0.000 (+0.000 / +0.000 / +0.000) | no | 0.800 / 0.800 / 0.800 | +0.000 (+0.000 / +0.000 / +0.000) | no | +0.089 |

**5. One pre-trained start minus another, on the same draw, under each variant** (a minus b)

| a minus b | FIRST TEST | RATE |
|---|---|---|
| earlier simulator `kreitner` minus NULL SET `nullcurves` | -0.035 ± 0.005 (-0.040 / -0.030 / -0.035) → **down** | +0.035 ± 0.005 (+0.030 / +0.040 / +0.035) → **up** |
| `g1_units_svc` ‡ minus NULL SET `nullcurves` | -0.045 ± 0.005 (-0.050 / -0.040 / -0.045) → **down** | +0.016 ± 0.001 (+0.015 / +0.015 / +0.017) → **up** |
| `g1_units_svc` ‡ minus earlier simulator `kreitner` | -0.010 ± 0.000 (-0.010 / -0.010 / -0.010) → **down** | -0.019 ± 0.005 (-0.015 / -0.025 / -0.018) → **down** |

**6. Beside the score**

| start | variant | steps | rate | thresholds (harness grid; wider grid) | marked on validation (draws; labelled) | highest output per draw | same score, wider grid | training time, s |
|---|---|---|---|---|---|---|---|---|
| from scratch | FIRST TEST | 20 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.200 / 0.200 / 0.200 (0.210) | 0.9900 / 0.9900 / 0.9900 | 0.710 ± 0.010 | 1 |
| from scratch | BASE | 20 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.200 / 0.200 / 0.200 (0.210) | 0.9900 / 0.9900 / 0.9900 | 0.710 ± 0.010 | 1 |
| NULL SET `nullcurves` | FIRST TEST | 20 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.200 / 0.200 / 0.200 (0.210) | 0.9900 / 0.9900 / 0.9900 | 0.755 ± 0.005 | 1 |
| NULL SET `nullcurves` | RATE | 20 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.200 / 0.200 / 0.200 (0.210) | 0.9900 / 0.9900 / 0.9900 | 0.695 ± 0.005 | 1 |
| earlier simulator `kreitner` | FIRST TEST | 20 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.200 / 0.200 / 0.200 (0.210) | 0.9900 / 0.9900 / 0.9900 | 0.720 ± 0.010 | 1 |
| earlier simulator `kreitner` | RATE | 20 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.200 / 0.200 / 0.200 (0.210) | 0.9900 / 0.9900 / 0.9900 | 0.730 ± 0.010 | 1 |
| `g1_units_svc` ‡ | FIRST TEST | 20 | 0.0003 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.200 / 0.200 / 0.200 (0.210) | 0.9900 / 0.9900 / 0.9900 | 0.710 ± 0.010 | 1 |
| `g1_units_svc` ‡ | RATE | 20 | 0.002 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.200 / 0.200 / 0.200 (0.210) | 0.9900 / 0.9900 / 0.9900 | 0.711 ± 0.005 | 1 |

**7. The loss over the run** (this experiment's records keep the loss of every step; mean over the draws of the mean loss in a twentieth of the steps; the first test's records hold no curve). 'Fall over the last fifth' = the mean of the 17th and 18th twentieth minus the mean of the 19th and 20th: by the schedule the rate there is 11 % to 1 % of its peak, so every run is nearly flat at its end whether or not it has converged.

| start | variant | 1st | 5th | 10th | 15th | 17th | 18th | 19th | 20th twentieth | fall over the last fifth | fall from the 10th to the 20th |
|---|---|---|---|---|---|---|---|---|---|---|---|
| from scratch | BASE | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | +0.000 | +0.000 |
| NULL SET `nullcurves` | RATE | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | +0.000 | +0.000 |
| earlier simulator `kreitner` | RATE | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | +0.000 | +0.000 |
| `g1_units_svc` ‡ | RATE | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | +0.000 | +0.000 |

**8. The statements of the addendum (section 5), computed**

- NULL SET `nullcurves`: first test +0.045 (up). RATE: -0.015 ± 0.005 (down): STILL BELOW from scratch although it is not lower on its own training images in every draw: a worse start, not a slower training; on its training images +0.000 against scratch, end loss +0.000. (One variant: this statement rests on one way of taking the handicap out.)
- earlier simulator `kreitner`: first test +0.010 (up). RATE: +0.020 ± 0.000 (up): HELPS: above from scratch under this variant; on its training images +0.000 against scratch, end loss +0.000. (One variant: this statement rests on one way of taking the handicap out.)
- `g1_units_svc` ‡: first test +0.000 (nothing). RATE: +0.001 ± 0.005 (nothing): no difference to from scratch is shown; on its training images +0.000 against scratch, end loss +0.000. (One variant: this statement rests on one way of taking the handicap out.)

