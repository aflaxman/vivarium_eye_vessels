# The few-label test in its development form: tables

Written 2026-12-04 04:43:06 UTC by `code/fd_tables.py` from the records in `runs/` that carry the SHA-256 of the addendum (`83fdcc91976573661a42b2820d7e011448468e20cfe5a6aaf0f288628fb4c20b`): 196 of 196 jobs of the plan have a record.

Development form: k real labelled images of the real TRAINING part, scored on the real VALIDATION part alone. No test image was opened. A table per test; there is no number across tests. How a cell is read is fixed in `addendum.md` and computed here, not chosen: **up / down** = the three per-draw differences have one sign, their mean is above their spread and not under the floor, and all of that holds with the wider threshold grid too; **nothing** = anything less. With three draws a cell passes the first two conditions by chance about once in 5 cells when there is no difference at all (addendum), so a single cell is weak: read what is CARRIED over two or more k. A gain over scratch of a point or two at equal steps is partly a saving of training time (protocol, end of section 7).

## Giarratano: every visible vessel (Dice)

Scored on the 9 validation images (22 to 30); Dice, mean over those images. Three draws of the k training images (k = 1, k = 5, k = 20); the same draw and the same seed for every start. Marks: * n = the threshold sits at an end of the grid in n draws; ^c n = n runs of the cell have a network with a ceiling; ^0 n = n runs mark nothing on a validation picture.

The validation part of this set is NOT clean for the PICTURES of the project's own sets (marked ‡): the renderer's AngioVue numbers were fitted on all 30 scans of the ROSE-1 train folder and the stroke of its `all` label was set on Giarratano regions 1 to 30, training and validation parts alike (round2/judging/transfer/verify.md, section 6, point 4; passed on unverified). Every validation number of a ‡ start on this set stands under that.

**1. Dice of every start** (mean ± SD over the draws; in brackets draw 0 / 1 / 2; * a threshold at an end of the harness's grid in that many draws)

| start | before any real label (its threshold) | k = 1 | k = 5 | k = 20 |
|---|---|---|---|---|
| from scratch | - | 0.774 ± 0.070 (0.693 / 0.821 / 0.806) *1 | 0.836 ± 0.032 (0.812 / 0.872 / 0.822) | 0.884 ± 0.002 (0.882 / 0.886 / 0.885) |
| NULL SET `nullcurves` (random curves, no anatomy) | 0.826 (0.5) | 0.780 ± 0.060 (0.710 / 0.814 / 0.815) | 0.840 ± 0.024 (0.820 / 0.867 / 0.834) | 0.878 ± 0.000 (0.879 / 0.879 / 0.878) |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 0.823 (0.5) | 0.817 ± 0.028 (0.787 / 0.841 / 0.824) *1 | 0.847 ± 0.015 (0.830 / 0.856 / 0.855) | 0.879 ± 0.001 (0.878 / 0.880 / 0.878) |
| `g1_units_svc` ‡ | 0.843 (0.2) | 0.832 ± 0.024 (0.808 / 0.856 / 0.831) *1 | 0.847 ± 0.027 (0.816 / 0.861 / 0.863) | 0.876 ± 0.001 (0.876 / 0.877 / 0.875) |
| `g1_sprouts_svc` ‡ | 0.842 (0.3) | 0.832 ± 0.036 (0.792 / 0.862 / 0.842) *1 | 0.866 ± 0.010 (0.855 / 0.868 / 0.874) | 0.881 ± 0.001 (0.880 / 0.882 / 0.880) |

**2. Pre-trained minus from scratch, on the same draw** (Dice; floor 0.010)

| a minus b | k = 1: mean ± SD (draw 0 / 1 / 2) → reading | k = 5: mean ± SD (draw 0 / 1 / 2) → reading | k = 20: mean ± SD (draw 0 / 1 / 2) → reading | over k |
|---|---|---|---|---|
| NULL SET `nullcurves` (random curves, no anatomy) minus from scratch | +0.006 ± 0.012 (+0.017 / -0.007 / +0.008) → **nothing** (the draws do not agree in sign) | +0.005 ± 0.009 (+0.008 / -0.006 / +0.012) → **nothing** (the draws do not agree in sign) | -0.006 ± 0.002 (-0.004 / -0.007 / -0.007) → **nothing** (the mean is under the floor of 0.010) | nothing |
| earlier simulator `kreitner` (Kreitner et al. 2024) minus from scratch | +0.044 ± 0.043 (+0.093 / +0.020 / +0.018) → **up** | +0.012 ± 0.025 (+0.017 / -0.016 / +0.033) → **nothing** (the draws do not agree in sign) | -0.006 ± 0.002 (-0.004 / -0.006 / -0.007) → **nothing** (the mean is under the floor of 0.010) | at one k only |
| `g1_units_svc` ‡ minus from scratch | +0.058 ± 0.049 (+0.114 / +0.035 / +0.025) → **up** | +0.011 ± 0.027 (+0.004 / -0.011 / +0.041) → **nothing** (the draws do not agree in sign) | -0.009 ± 0.002 (-0.006 / -0.009 / -0.010) → **nothing** (the mean is under the floor of 0.010) | at one k only |
| `g1_sprouts_svc` ‡ minus from scratch | +0.059 ± 0.035 (+0.098 / +0.041 / +0.036) → **up** | +0.030 ± 0.030 (+0.043 / -0.004 / +0.052) → **nothing** (the draws do not agree in sign) | -0.004 ± 0.002 (-0.002 / -0.004 / -0.005) → **nothing** (the mean is under the floor of 0.010) | at one k only |

Better use of labels, or a saving of training time (protocol, end of section 7; the rule of the addendum):

- NULL SET `nullcurves` (random curves, no anatomy): no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- earlier simulator `kreitner` (Kreitner et al. 2024): speaks for better use of labels: the gain is well above a point or two at k = [1]
- `g1_units_svc` ‡: speaks for better use of labels: the gain is well above a point or two at k = [1]
- `g1_sprouts_svc` ‡: speaks for better use of labels: the gain is well above a point or two at k = [1]

**3. One pre-trained start minus another, on the same draw** (Dice)

| a minus b | k = 1: mean ± SD (draw 0 / 1 / 2) → reading | k = 5: mean ± SD (draw 0 / 1 / 2) → reading | k = 20: mean ± SD (draw 0 / 1 / 2) → reading | over k |
|---|---|---|---|---|
| earlier simulator `kreitner` (Kreitner et al. 2024) minus NULL SET `nullcurves` (random curves, no anatomy) | +0.038 ± 0.034 (+0.076 / +0.027 / +0.010) → **up** | +0.007 ± 0.016 (+0.010 / -0.010 / +0.022) → **nothing** (the draws do not agree in sign) | +0.000 ± 0.001 (-0.000 / +0.002 / -0.000) → **nothing** (the draws do not agree in sign) | at one k only |
| `g1_units_svc` ‡ minus NULL SET `nullcurves` (random curves, no anatomy) | +0.052 ± 0.041 (+0.097 / +0.043 / +0.017) → **up** | +0.007 ± 0.020 (-0.004 / -0.005 / +0.030) → **nothing** (the draws do not agree in sign) | -0.003 ± 0.001 (-0.002 / -0.002 / -0.003) → **nothing** (the mean is under the floor of 0.010) | at one k only |
| `g1_sprouts_svc` ‡ minus NULL SET `nullcurves` (random curves, no anatomy) | +0.053 ± 0.027 (+0.081 / +0.049 / +0.028) → **up** | +0.026 ± 0.021 (+0.035 / +0.001 / +0.040) → **up** | +0.002 ± 0.001 (+0.002 / +0.004 / +0.002) → **nothing** (the mean is under the floor of 0.010) | carried, up |
| `g1_units_svc` ‡ minus earlier simulator `kreitner` (Kreitner et al. 2024) | +0.014 ± 0.007 (+0.021 / +0.016 / +0.007) → **up** | -0.000 ± 0.012 (-0.014 / +0.005 / +0.008) → **nothing** (the draws do not agree in sign) | -0.003 ± 0.001 (-0.002 / -0.003 / -0.003) → **nothing** (the mean is under the floor of 0.010) | at one k only |
| `g1_sprouts_svc` ‡ minus earlier simulator `kreitner` (Kreitner et al. 2024) | +0.015 ± 0.008 (+0.005 / +0.021 / +0.018) → **up** | +0.019 ± 0.007 (+0.025 / +0.012 / +0.019) → **up** | +0.002 ± 0.000 (+0.002 / +0.002 / +0.002) → **nothing** (the mean is under the floor of 0.010) | carried, up |
| `g1_sprouts_svc` ‡ minus `g1_units_svc` ‡ | +0.000 ± 0.014 (-0.016 / +0.006 / +0.011) → **nothing** (the draws do not agree in sign) | +0.019 ± 0.018 (+0.039 / +0.007 / +0.011) → **up** | +0.005 ± 0.001 (+0.004 / +0.005 / +0.005) → **nothing** (the mean is under the floor of 0.010) | at one k only |

**4. The same with the wider threshold grid** (0.002 to 0.998, the threshold still from the k images; Dice; mean ± SD over the draws)

| | k = 1 | k = 5 | k = 20 |
|---|---|---|---|
| from scratch | 0.774 ± 0.070 | 0.836 ± 0.032 | 0.884 ± 0.002 |
| NULL SET `nullcurves` (random curves, no anatomy) | 0.780 ± 0.060 | 0.840 ± 0.024 | 0.878 ± 0.000 |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 0.817 ± 0.028 | 0.847 ± 0.015 | 0.879 ± 0.001 |
| `g1_units_svc` ‡ | 0.832 ± 0.024 | 0.847 ± 0.027 | 0.876 ± 0.001 |
| `g1_sprouts_svc` ‡ | 0.832 ± 0.036 | 0.866 ± 0.010 | 0.881 ± 0.001 |
| NULL SET `nullcurves` (random curves, no anatomy) minus from scratch | +0.006 ± 0.012 (+0.017 / -0.007 / +0.008) | +0.005 ± 0.009 (+0.008 / -0.006 / +0.012) | -0.006 ± 0.002 (-0.004 / -0.007 / -0.007) |
| earlier simulator `kreitner` (Kreitner et al. 2024) minus from scratch | +0.044 ± 0.043 (+0.093 / +0.020 / +0.018) | +0.012 ± 0.025 (+0.017 / -0.016 / +0.033) | -0.006 ± 0.002 (-0.004 / -0.006 / -0.007) |
| `g1_units_svc` ‡ minus from scratch | +0.058 ± 0.049 (+0.114 / +0.035 / +0.025) | +0.011 ± 0.027 (+0.004 / -0.011 / +0.041) | -0.009 ± 0.002 (-0.006 / -0.009 / -0.010) |
| `g1_sprouts_svc` ‡ minus from scratch | +0.059 ± 0.035 (+0.098 / +0.041 / +0.036) | +0.030 ± 0.030 (+0.043 / -0.004 / +0.052) | -0.004 ± 0.002 (-0.002 / -0.004 / -0.005) |
| earlier simulator `kreitner` (Kreitner et al. 2024) minus NULL SET `nullcurves` (random curves, no anatomy) | +0.038 ± 0.034 (+0.076 / +0.027 / +0.010) | +0.007 ± 0.016 (+0.010 / -0.010 / +0.022) | +0.000 ± 0.001 (-0.000 / +0.002 / -0.000) |
| `g1_units_svc` ‡ minus NULL SET `nullcurves` (random curves, no anatomy) | +0.052 ± 0.041 (+0.097 / +0.043 / +0.017) | +0.007 ± 0.020 (-0.004 / -0.005 / +0.030) | -0.003 ± 0.001 (-0.002 / -0.002 / -0.003) |
| `g1_sprouts_svc` ‡ minus NULL SET `nullcurves` (random curves, no anatomy) | +0.053 ± 0.027 (+0.081 / +0.049 / +0.028) | +0.026 ± 0.021 (+0.035 / +0.001 / +0.040) | +0.002 ± 0.001 (+0.002 / +0.004 / +0.002) |
| `g1_units_svc` ‡ minus earlier simulator `kreitner` (Kreitner et al. 2024) | +0.014 ± 0.007 (+0.021 / +0.016 / +0.007) | -0.000 ± 0.012 (-0.014 / +0.005 / +0.008) | -0.003 ± 0.001 (-0.002 / -0.003 / -0.003) |
| `g1_sprouts_svc` ‡ minus earlier simulator `kreitner` (Kreitner et al. 2024) | +0.015 ± 0.008 (+0.005 / +0.021 / +0.018) | +0.019 ± 0.007 (+0.025 / +0.012 / +0.019) | +0.002 ± 0.000 (+0.002 / +0.002 / +0.002) |
| `g1_sprouts_svc` ‡ minus `g1_units_svc` ‡ | +0.000 ± 0.014 (-0.016 / +0.006 / +0.011) | +0.019 ± 0.018 (+0.039 / +0.007 / +0.011) | +0.005 ± 0.001 (+0.004 / +0.005 / +0.005) |

**5. Beside the score** (means over the draws; thresholds per draw; the output check: highest output of the network on the validation pictures and the share of pixels that have it)

| start | k | thresholds (harness grid; wider grid) | clDice | cl-F1@1 | marked | labelled | highest output per draw | share of pixels at it | after k labels minus before any |
|---|---|---|---|---|---|---|---|---|---|
| from scratch | 1 | 0.05 / 0.5 / 0.5; 0.05 / 0.5 / 0.5 | 0.793 | 0.830 | 0.366 | 0.371 | 0.9985 / 1.0000 / 1.0000 | 1.3e-05 / 1.3e-05 / 1.3e-05 | - |
| from scratch | 5 | 0.5 / 0.45 / 0.5; 0.5 / 0.45 / 0.5 | 0.865 | 0.901 | 0.458 | 0.371 | 0.9999 / 0.9999 / 1.0000 | 1.3e-05 / 1.3e-05 / 2.7e-05 | - |
| from scratch | 20 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.917 | 0.949 | 0.411 | 0.371 | 0.9999 / 0.9999 / 0.9999 | 2.7e-05 / 1.3e-05 / 1.3e-05 | - |
| NULL SET `nullcurves` (random curves, no anatomy) | 0 | 0.5 | 0.859 | 0.912 | 0.437 | 0.371 | 1.0000 | 1.3e-05 | |
| NULL SET `nullcurves` (random curves, no anatomy) | 1 | 0.25 / 0.4 / 0.5; 0.25 / 0.4 / 0.5 | 0.803 | 0.849 | 0.376 | 0.371 | 1.0000 / 1.0000 / 1.0000 | 2.7e-05 / 1.7e-04 / 6.7e-05 | -0.047 |
| NULL SET `nullcurves` (random curves, no anatomy) | 5 | 0.5 / 0.45 / 0.5; 0.5 / 0.45 / 0.5 | 0.870 | 0.911 | 0.448 | 0.371 | 1.0000 / 1.0000 / 1.0000 | 4.0e-05 / 4.0e-05 / 1.3e-05 | +0.014 |
| NULL SET `nullcurves` (random curves, no anatomy) | 20 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.910 | 0.950 | 0.416 | 0.371 | 1.0000 / 1.0000 / 1.0000 | 1.3e-05 / 2.7e-05 / 2.7e-05 | +0.052 |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 0 | 0.5 | 0.851 | 0.907 | 0.384 | 0.371 | 1.0000 | 1.3e-05 | |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 1 | 0.05 / 0.35 / 0.55; 0.05 / 0.35 / 0.55 | 0.845 | 0.886 | 0.386 | 0.371 | 1.0000 / 1.0000 / 1.0000 | 2.7e-05 / 1.3e-05 / 1.3e-05 | -0.005 |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 5 | 0.5 / 0.4 / 0.5; 0.5 / 0.4 / 0.5 | 0.877 | 0.916 | 0.444 | 0.371 | 1.0000 / 1.0000 / 1.0000 | 1.3e-05 / 1.3e-05 / 1.3e-05 | +0.025 |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 20 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.912 | 0.946 | 0.414 | 0.371 | 1.0000 / 1.0000 / 1.0000 | 1.3e-05 / 1.3e-05 / 1.3e-05 | +0.056 |
| `g1_units_svc` ‡ | 0 | 0.2 | 0.877 | 0.917 | 0.431 | 0.371 | 1.0000 | 2.7e-05 | |
| `g1_units_svc` ‡ | 1 | 0.05 / 0.5 / 0.5; 0.05 / 0.5 / 0.5 | 0.855 | 0.890 | 0.388 | 0.371 | 1.0000 / 1.0000 / 1.0000 | 1.3e-05 / 1.3e-05 / 2.7e-05 | -0.012 |
| `g1_units_svc` ‡ | 5 | 0.5 / 0.35 / 0.5; 0.5 / 0.35 / 0.5 | 0.876 | 0.916 | 0.437 | 0.371 | 1.0000 / 1.0000 / 0.9999 | 2.7e-05 / 1.3e-05 / 1.3e-05 | +0.004 |
| `g1_units_svc` ‡ | 20 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.906 | 0.941 | 0.406 | 0.371 | 1.0000 / 1.0000 / 1.0000 | 1.3e-05 / 1.3e-05 / 1.3e-05 | +0.033 |
| `g1_sprouts_svc` ‡ | 0 | 0.3 | 0.876 | 0.914 | 0.451 | 0.371 | 1.0000 | 6.7e-05 | |
| `g1_sprouts_svc` ‡ | 1 | 0.05 / 0.45 / 0.45; 0.05 / 0.45 / 0.45 | 0.857 | 0.889 | 0.382 | 0.371 | 0.9999 / 1.0000 / 1.0000 | 1.3e-05 / 1.3e-05 / 2.7e-05 | -0.010 |
| `g1_sprouts_svc` ‡ | 5 | 0.5 / 0.4 / 0.5; 0.5 / 0.4 / 0.5 | 0.895 | 0.930 | 0.426 | 0.371 | 1.0000 / 1.0000 / 1.0000 | 2.7e-05 / 1.3e-05 / 1.3e-05 | +0.024 |
| `g1_sprouts_svc` ‡ | 20 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.912 | 0.946 | 0.413 | 0.371 | 1.0000 / 1.0000 / 1.0000 | 1.3e-05 / 1.3e-05 / 1.3e-05 | +0.039 |

## OCTA-500 3 mm: large vessels (Dice)

Scored on the 10 validation images (10441 to 10450); Dice, mean over those images. Three draws of the k training images (k = 1, k = 5, k = 20); the same draw and the same seed for every start. Marks: * n = the threshold sits at an end of the grid in n draws; ^c n = n runs of the cell have a network with a ceiling; ^0 n = n runs mark nothing on a validation picture.

**1. Dice of every start** (mean ± SD over the draws; in brackets draw 0 / 1 / 2; * a threshold at an end of the harness's grid in that many draws)

| start | before any real label (its threshold) | k = 1 | k = 5 | k = 20 |
|---|---|---|---|---|
| from scratch | - | 0.867 ± 0.010 (0.879 / 0.861 / 0.863) | 0.878 ± 0.009 (0.886 / 0.878 / 0.869) | 0.895 ± 0.003 (0.898 / 0.893 / 0.895) |
| NULL SET `nullcurves` (random curves, no anatomy) | 0.604 (0.45) | 0.870 ± 0.003 (0.867 / 0.871 / 0.872) | 0.875 ± 0.002 (0.876 / 0.877 / 0.873) | 0.885 ± 0.003 (0.886 / 0.881 / 0.888) |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 0.787 (0.55) | 0.885 ± 0.005 (0.885 / 0.880 / 0.890) | 0.890 ± 0.001 (0.892 / 0.889 / 0.890) | 0.898 ± 0.000 (0.898 / 0.898 / 0.899) |
| `g1lumen_units_inner` | 0.874 (0.5) | 0.892 ± 0.002 (0.892 / 0.891 / 0.894) | 0.894 ± 0.003 (0.895 / 0.896 / 0.891) | 0.897 ± 0.002 (0.899 / 0.895 / 0.897) |
| `g1_units_inner` | 0.833 (0.15) | 0.882 ± 0.003 (0.879 / 0.884 / 0.882) | 0.884 ± 0.005 (0.887 / 0.887 / 0.879) | 0.890 ± 0.001 (0.891 / 0.889 / 0.891) |

**2. Pre-trained minus from scratch, on the same draw** (Dice; floor 0.010)

| a minus b | k = 1: mean ± SD (draw 0 / 1 / 2) → reading | k = 5: mean ± SD (draw 0 / 1 / 2) → reading | k = 20: mean ± SD (draw 0 / 1 / 2) → reading | over k |
|---|---|---|---|---|
| NULL SET `nullcurves` (random curves, no anatomy) minus from scratch | +0.003 ± 0.012 (-0.011 / +0.010 / +0.010) → **nothing** (the draws do not agree in sign) | -0.002 ± 0.008 (-0.011 / -0.001 / +0.004) → **nothing** (the draws do not agree in sign) | -0.010 ± 0.003 (-0.012 / -0.011 / -0.007) → **down** | at one k only |
| earlier simulator `kreitner` (Kreitner et al. 2024) minus from scratch | +0.018 ± 0.011 (+0.006 / +0.019 / +0.027) → **up** | +0.012 ± 0.008 (+0.005 / +0.011 / +0.022) → **up** | +0.003 ± 0.003 (-0.000 / +0.005 / +0.004) → **nothing** (the draws do not agree in sign) | carried, up |
| `g1lumen_units_inner` minus from scratch | +0.025 ± 0.010 (+0.013 / +0.030 / +0.031) → **up** | +0.016 ± 0.007 (+0.009 / +0.018 / +0.022) → **up** | +0.001 ± 0.001 (+0.001 / +0.002 / +0.002) → **nothing** (the mean is under the floor of 0.010) | carried, up |
| `g1_units_inner` minus from scratch | +0.014 ± 0.012 (+0.000 / +0.023 / +0.020) → **up** | +0.007 ± 0.005 (+0.001 / +0.009 / +0.010) → **nothing** (the mean is under the floor of 0.010) | -0.005 ± 0.002 (-0.007 / -0.004 / -0.004) → **nothing** (the mean is under the floor of 0.010) | at one k only |

Better use of labels, or a saving of training time (protocol, end of section 7; the rule of the addendum):

- NULL SET `nullcurves` (random curves, no anatomy): no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- earlier simulator `kreitner` (Kreitner et al. 2024): no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- `g1lumen_units_inner`: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- `g1_units_inner`: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)

**3. One pre-trained start minus another, on the same draw** (Dice)

| a minus b | k = 1: mean ± SD (draw 0 / 1 / 2) → reading | k = 5: mean ± SD (draw 0 / 1 / 2) → reading | k = 20: mean ± SD (draw 0 / 1 / 2) → reading | over k |
|---|---|---|---|---|
| earlier simulator `kreitner` (Kreitner et al. 2024) minus NULL SET `nullcurves` (random curves, no anatomy) | +0.015 ± 0.005 (+0.018 / +0.009 / +0.018) → **up** | +0.015 ± 0.003 (+0.016 / +0.012 / +0.017) → **up** | +0.013 ± 0.003 (+0.012 / +0.017 / +0.011) → **up** | carried, up |
| `g1lumen_units_inner` minus NULL SET `nullcurves` (random curves, no anatomy) | +0.022 ± 0.002 (+0.025 / +0.020 / +0.022) → **up** | +0.019 ± 0.001 (+0.019 / +0.019 / +0.018) → **up** | +0.012 ± 0.003 (+0.013 / +0.013 / +0.009) → **up** | carried, up |
| `g1_units_inner` minus NULL SET `nullcurves` (random curves, no anatomy) | +0.011 ± 0.002 (+0.012 / +0.013 / +0.010) → **up** | +0.009 ± 0.003 (+0.011 / +0.010 / +0.006) → **nothing** (the mean is under the floor of 0.010) | +0.005 ± 0.002 (+0.005 / +0.007 / +0.003) → **nothing** (the mean is under the floor of 0.010) | at one k only |
| `g1lumen_units_inner` minus earlier simulator `kreitner` (Kreitner et al. 2024) | +0.007 ± 0.004 (+0.007 / +0.011 / +0.004) → **nothing** (the mean is under the floor of 0.010) | +0.004 ± 0.004 (+0.004 / +0.008 / +0.000) → **nothing** (the mean is under the floor of 0.010) | -0.002 ± 0.002 (+0.001 / -0.003 / -0.002) → **nothing** (the draws do not agree in sign) | nothing |
| `g1_units_inner` minus earlier simulator `kreitner` (Kreitner et al. 2024) | -0.003 ± 0.006 (-0.006 / +0.004 / -0.008) → **nothing** (the draws do not agree in sign) | -0.006 ± 0.005 (-0.005 / -0.002 / -0.011) → **nothing** (the mean is under the floor of 0.010) | -0.008 ± 0.001 (-0.007 / -0.009 / -0.008) → **nothing** (the mean is under the floor of 0.010) | nothing |
| `g1_units_inner` minus `g1lumen_units_inner` | -0.011 ± 0.003 (-0.013 / -0.007 / -0.012) → **down** | -0.010 ± 0.002 (-0.008 / -0.010 / -0.012) → **nothing** (the mean is under the floor of 0.010) | -0.007 ± 0.001 (-0.008 / -0.006 / -0.006) → **nothing** (the mean is under the floor of 0.010) | at one k only |

**4. The same with the wider threshold grid** (0.002 to 0.998, the threshold still from the k images; Dice; mean ± SD over the draws)

| | k = 1 | k = 5 | k = 20 |
|---|---|---|---|
| from scratch | 0.867 ± 0.010 | 0.878 ± 0.009 | 0.895 ± 0.003 |
| NULL SET `nullcurves` (random curves, no anatomy) | 0.870 ± 0.003 | 0.875 ± 0.002 | 0.885 ± 0.003 |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 0.885 ± 0.005 | 0.890 ± 0.001 | 0.898 ± 0.000 |
| `g1lumen_units_inner` | 0.892 ± 0.002 | 0.894 ± 0.003 | 0.897 ± 0.002 |
| `g1_units_inner` | 0.882 ± 0.003 | 0.884 ± 0.005 | 0.890 ± 0.001 |
| NULL SET `nullcurves` (random curves, no anatomy) minus from scratch | +0.003 ± 0.012 (-0.011 / +0.010 / +0.010) | -0.002 ± 0.008 (-0.011 / -0.001 / +0.004) | -0.010 ± 0.003 (-0.012 / -0.011 / -0.007) |
| earlier simulator `kreitner` (Kreitner et al. 2024) minus from scratch | +0.018 ± 0.011 (+0.006 / +0.019 / +0.027) | +0.012 ± 0.008 (+0.005 / +0.011 / +0.022) | +0.003 ± 0.003 (-0.000 / +0.005 / +0.004) |
| `g1lumen_units_inner` minus from scratch | +0.025 ± 0.010 (+0.013 / +0.030 / +0.031) | +0.016 ± 0.007 (+0.009 / +0.018 / +0.022) | +0.001 ± 0.001 (+0.001 / +0.002 / +0.002) |
| `g1_units_inner` minus from scratch | +0.014 ± 0.012 (+0.000 / +0.023 / +0.020) | +0.007 ± 0.005 (+0.001 / +0.009 / +0.010) | -0.005 ± 0.002 (-0.007 / -0.004 / -0.004) |
| earlier simulator `kreitner` (Kreitner et al. 2024) minus NULL SET `nullcurves` (random curves, no anatomy) | +0.015 ± 0.005 (+0.018 / +0.009 / +0.018) | +0.015 ± 0.003 (+0.016 / +0.012 / +0.017) | +0.013 ± 0.003 (+0.012 / +0.017 / +0.011) |
| `g1lumen_units_inner` minus NULL SET `nullcurves` (random curves, no anatomy) | +0.022 ± 0.002 (+0.025 / +0.020 / +0.022) | +0.019 ± 0.001 (+0.019 / +0.019 / +0.018) | +0.012 ± 0.003 (+0.013 / +0.013 / +0.009) |
| `g1_units_inner` minus NULL SET `nullcurves` (random curves, no anatomy) | +0.011 ± 0.002 (+0.012 / +0.013 / +0.010) | +0.009 ± 0.003 (+0.011 / +0.010 / +0.006) | +0.005 ± 0.002 (+0.005 / +0.007 / +0.003) |
| `g1lumen_units_inner` minus earlier simulator `kreitner` (Kreitner et al. 2024) | +0.007 ± 0.004 (+0.007 / +0.011 / +0.004) | +0.004 ± 0.004 (+0.004 / +0.008 / +0.000) | -0.002 ± 0.002 (+0.001 / -0.003 / -0.002) |
| `g1_units_inner` minus earlier simulator `kreitner` (Kreitner et al. 2024) | -0.003 ± 0.006 (-0.006 / +0.004 / -0.008) | -0.006 ± 0.005 (-0.005 / -0.002 / -0.011) | -0.008 ± 0.001 (-0.007 / -0.009 / -0.008) |
| `g1_units_inner` minus `g1lumen_units_inner` | -0.011 ± 0.003 (-0.013 / -0.007 / -0.012) | -0.010 ± 0.002 (-0.008 / -0.010 / -0.012) | -0.007 ± 0.001 (-0.008 / -0.006 / -0.006) |

**5. Beside the score** (means over the draws; thresholds per draw; the output check: highest output of the network on the validation pictures and the share of pixels that have it)

| start | k | thresholds (harness grid; wider grid) | clDice | cl-F1@1 | marked | labelled | highest output per draw | share of pixels at it | after k labels minus before any |
|---|---|---|---|---|---|---|---|---|---|
| from scratch | 1 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.887 | 0.902 | 0.063 | 0.062 | 0.9969 / 0.9999 / 0.9983 | 1.1e-06 / 1.1e-06 / 1.1e-06 | - |
| from scratch | 5 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.899 | 0.913 | 0.059 | 0.062 | 0.9938 / 1.0000 / 0.9989 | 1.1e-06 / 1.1e-06 / 1.1e-06 | - |
| from scratch | 20 | 0.5 / 0.5 / 0.45; 0.5 / 0.5 / 0.45 | 0.918 | 0.931 | 0.059 | 0.062 | 1.0000 / 1.0000 / 0.9999 | 1.1e-06 / 1.1e-06 / 2.2e-06 | - |
| NULL SET `nullcurves` (random curves, no anatomy) | 0 | 0.45 | 0.593 | 0.606 | 0.032 | 0.062 | 0.9991 | 1.1e-06 | |
| NULL SET `nullcurves` (random curves, no anatomy) | 1 | 0.5 / 0.5 / 0.45; 0.5 / 0.5 / 0.45 | 0.887 | 0.902 | 0.063 | 0.062 | 0.9999 / 0.9997 / 0.9999 | 1.1e-06 / 1.1e-06 / 1.1e-06 | +0.266 |
| NULL SET `nullcurves` (random curves, no anatomy) | 5 | 0.45 / 0.5 / 0.45; 0.45 / 0.5 / 0.45 | 0.890 | 0.903 | 0.059 | 0.062 | 0.9999 / 0.9999 / 0.9999 | 1.1e-06 / 1.1e-06 / 1.1e-06 | +0.271 |
| NULL SET `nullcurves` (random curves, no anatomy) | 20 | 0.45 / 0.5 / 0.5; 0.45 / 0.5 / 0.5 | 0.902 | 0.917 | 0.059 | 0.062 | 1.0000 / 1.0000 / 1.0000 | 2.2e-06 / 2.2e-06 / 1.1e-06 | +0.281 |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 0 | 0.55 | 0.863 | 0.872 | 0.078 | 0.062 | 1.0000 | 1.1e-06 | |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 1 | 0.5 / 0.6 / 0.5; 0.5 / 0.6 / 0.5 | 0.904 | 0.918 | 0.066 | 0.062 | 1.0000 / 1.0000 / 1.0000 | 8.7e-06 / 1.1e-05 / 1.5e-05 | +0.098 |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 5 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.909 | 0.921 | 0.063 | 0.062 | 1.0000 / 1.0000 / 1.0000 | 1.7e-05 / 1.2e-05 / 1.5e-05 | +0.103 |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 20 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.919 | 0.930 | 0.062 | 0.062 | 1.0000 / 1.0000 / 1.0000 | 4.9e-05 / 2.1e-05 / 1.2e-05 | +0.111 |
| `g1lumen_units_inner` | 0 | 0.5 | 0.894 | 0.902 | 0.061 | 0.062 | 1.0000 | 3.2e-06 | |
| `g1lumen_units_inner` | 1 | 0.45 / 0.5 / 0.25; 0.45 / 0.5 / 0.25 | 0.915 | 0.928 | 0.061 | 0.062 | 1.0000 / 1.0000 / 1.0000 | 1.1e-06 / 1.1e-06 / 1.1e-06 | +0.019 |
| `g1lumen_units_inner` | 5 | 0.35 / 0.4 / 0.3; 0.35 / 0.4 / 0.3 | 0.913 | 0.926 | 0.059 | 0.062 | 1.0000 / 1.0000 / 1.0000 | 2.2e-06 / 1.1e-06 / 2.2e-06 | +0.020 |
| `g1lumen_units_inner` | 20 | 0.35 / 0.35 / 0.35; 0.35 / 0.35 / 0.35 | 0.917 | 0.930 | 0.058 | 0.062 | 1.0000 / 1.0000 / 1.0000 | 3.2e-06 / 1.1e-06 / 1.1e-06 | +0.023 |
| `g1_units_inner` | 0 | 0.15 | 0.841 | 0.843 | 0.060 | 0.062 | 0.9999 | 1.1e-06 | |
| `g1_units_inner` | 1 | 0.4 / 0.3 / 0.2; 0.4 / 0.3 / 0.2 | 0.903 | 0.915 | 0.060 | 0.062 | 1.0000 / 1.0000 / 1.0000 | 1.1e-06 / 1.1e-06 / 2.2e-06 | +0.049 |
| `g1_units_inner` | 5 | 0.2 / 0.25 / 0.15; 0.2 / 0.25 / 0.15 | 0.901 | 0.914 | 0.058 | 0.062 | 1.0000 / 1.0000 / 1.0000 | 2.2e-06 / 5.4e-06 / 1.1e-06 | +0.051 |
| `g1_units_inner` | 20 | 0.2 / 0.2 / 0.2; 0.2 / 0.2 / 0.2 | 0.907 | 0.918 | 0.058 | 0.062 | 1.0000 / 1.0000 / 1.0000 | 3.2e-06 / 2.2e-06 / 1.1e-06 | +0.057 |

## ROSE-1 superficial: thick vessels as pixels and thin ones as lines (Dice)

Scored on the 5 validation images (train_26 to train_30); Dice, mean over those images. Three draws of the k training images (k = 1, k = 5, k = 20); the same draw and the same seed for every start. Marks: * n = the threshold sits at an end of the grid in n draws; ^c n = n runs of the cell have a network with a ceiling; ^0 n = n runs mark nothing on a validation picture.

The validation part of this set is NOT clean for the PICTURES of the project's own sets (marked ‡): the renderer's AngioVue numbers were fitted on all 30 scans of the ROSE-1 train folder and the stroke of its `all` label was set on Giarratano regions 1 to 30, training and validation parts alike (round2/judging/transfer/verify.md, section 6, point 4; passed on unverified). Every validation number of a ‡ start on this set stands under that.

**1. Dice of every start** (mean ± SD over the draws; in brackets draw 0 / 1 / 2; * a threshold at an end of the harness's grid in that many draws)

| start | before any real label (its threshold) | k = 1 | k = 5 | k = 20 |
|---|---|---|---|---|
| from scratch | - | 0.744 ± 0.003 (0.746 / 0.741 / 0.744) | 0.754 ± 0.002 (0.752 / 0.754 / 0.754) | 0.762 ± 0.001 (0.761 / 0.762 / 0.761) |
| NULL SET `nullcurves` (random curves, no anatomy) | 0.499 (0.45) | 0.735 ± 0.002 (0.737 / 0.734 / 0.734) | 0.744 ± 0.001 (0.743 / 0.744 / 0.745) | 0.750 ± 0.000 (0.749 / 0.750 / 0.750) |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 0.668 (0.5) | 0.743 ± 0.004 (0.747 / 0.740 / 0.741) | 0.751 ± 0.001 (0.752 / 0.750 / 0.751) | 0.756 ± 0.001 (0.756 / 0.755 / 0.756) |
| `g1s_units_svc` ‡ | 0.673 (0.25) | 0.725 ± 0.004 (0.729 / 0.721 / 0.725) | 0.734 ± 0.000 (0.733 / 0.734 / 0.733) | 0.743 ± 0.000 (0.743 / 0.744 / 0.743) |
| `r2_units_all_svc` ‡ | 0.652 (0.45) | 0.739 ± 0.002 (0.740 / 0.740 / 0.736) | 0.746 ± 0.001 (0.747 / 0.747 / 0.745) | 0.753 ± 0.000 (0.754 / 0.753 / 0.753) |

**2. Pre-trained minus from scratch, on the same draw** (Dice; floor 0.010)

| a minus b | k = 1: mean ± SD (draw 0 / 1 / 2) → reading | k = 5: mean ± SD (draw 0 / 1 / 2) → reading | k = 20: mean ± SD (draw 0 / 1 / 2) → reading | over k |
|---|---|---|---|---|
| NULL SET `nullcurves` (random curves, no anatomy) minus from scratch | -0.009 ± 0.002 (-0.009 / -0.007 / -0.010) → **nothing** (the mean is under the floor of 0.010) | -0.010 ± 0.001 (-0.009 / -0.010 / -0.009) → **nothing** (the mean is under the floor of 0.010) | -0.012 ± 0.001 (-0.012 / -0.012 / -0.011) → **down** | at one k only |
| earlier simulator `kreitner` (Kreitner et al. 2024) minus from scratch | -0.001 ± 0.002 (+0.001 / -0.001 / -0.003) → **nothing** (the draws do not agree in sign) | -0.003 ± 0.002 (-0.000 / -0.004 / -0.003) → **nothing** (the mean is under the floor of 0.010) | -0.006 ± 0.001 (-0.006 / -0.007 / -0.005) → **nothing** (the mean is under the floor of 0.010) | nothing |
| `g1s_units_svc` ‡ minus from scratch | -0.019 ± 0.002 (-0.017 / -0.020 / -0.020) → **down** | -0.020 ± 0.001 (-0.018 / -0.020 / -0.021) → **down** | -0.018 ± 0.000 (-0.018 / -0.018 / -0.018) → **down** | carried, down |
| `r2_units_all_svc` ‡ minus from scratch | -0.005 ± 0.004 (-0.006 / -0.001 / -0.008) → **nothing** (the mean is under the floor of 0.010) | -0.007 ± 0.002 (-0.005 / -0.007 / -0.009) → **nothing** (the mean is under the floor of 0.010) | -0.008 ± 0.001 (-0.008 / -0.009 / -0.008) → **nothing** (the mean is under the floor of 0.010) | nothing |

Better use of labels, or a saving of training time (protocol, end of section 7; the rule of the addendum):

- NULL SET `nullcurves` (random curves, no anatomy): no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- earlier simulator `kreitner` (Kreitner et al. 2024): no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- `g1s_units_svc` ‡: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- `r2_units_all_svc` ‡: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)

**3. One pre-trained start minus another, on the same draw** (Dice)

| a minus b | k = 1: mean ± SD (draw 0 / 1 / 2) → reading | k = 5: mean ± SD (draw 0 / 1 / 2) → reading | k = 20: mean ± SD (draw 0 / 1 / 2) → reading | over k |
|---|---|---|---|---|
| earlier simulator `kreitner` (Kreitner et al. 2024) minus NULL SET `nullcurves` (random curves, no anatomy) | +0.008 ± 0.002 (+0.010 / +0.006 / +0.007) → **nothing** (the mean is under the floor of 0.010) | +0.007 ± 0.001 (+0.009 / +0.006 / +0.006) → **nothing** (the mean is under the floor of 0.010) | +0.006 ± 0.001 (+0.006 / +0.005 / +0.006) → **nothing** (the mean is under the floor of 0.010) | nothing |
| `g1s_units_svc` ‡ minus NULL SET `nullcurves` (random curves, no anatomy) | -0.010 ± 0.003 (-0.008 / -0.013 / -0.010) → **down** | -0.010 ± 0.001 (-0.009 / -0.010 / -0.012) → **down** | -0.006 ± 0.000 (-0.006 / -0.006 / -0.007) → **nothing** (the mean is under the floor of 0.010) | carried, down |
| `r2_units_all_svc` ‡ minus NULL SET `nullcurves` (random curves, no anatomy) | +0.004 ± 0.002 (+0.003 / +0.006 / +0.002) → **nothing** (the mean is under the floor of 0.010) | +0.003 ± 0.002 (+0.004 / +0.003 / +0.000) → **nothing** (the mean is under the floor of 0.010) | +0.004 ± 0.000 (+0.004 / +0.003 / +0.004) → **nothing** (the mean is under the floor of 0.010) | nothing |
| `g1s_units_svc` ‡ minus earlier simulator `kreitner` (Kreitner et al. 2024) | -0.018 ± 0.001 (-0.018 / -0.019 / -0.017) → **down** | -0.017 ± 0.001 (-0.018 / -0.016 / -0.018) → **down** | -0.012 ± 0.001 (-0.012 / -0.011 / -0.013) → **down** | carried, down |
| `r2_units_all_svc` ‡ minus earlier simulator `kreitner` (Kreitner et al. 2024) | -0.004 ± 0.003 (-0.007 / -0.000 / -0.005) → **nothing** (the mean is under the floor of 0.010) | -0.005 ± 0.002 (-0.005 / -0.003 / -0.006) → **nothing** (the mean is under the floor of 0.010) | -0.002 ± 0.000 (-0.002 / -0.002 / -0.003) → **nothing** (the mean is under the floor of 0.010) | nothing |
| `r2_units_all_svc` ‡ minus `g1s_units_svc` ‡ | +0.014 ± 0.005 (+0.011 / +0.019 / +0.012) → **up** | +0.013 ± 0.001 (+0.014 / +0.013 / +0.012) → **up** | +0.010 ± 0.001 (+0.010 / +0.009 / +0.010) → **up** | carried, up |

**4. The same with the wider threshold grid** (0.002 to 0.998, the threshold still from the k images; Dice; mean ± SD over the draws)

| | k = 1 | k = 5 | k = 20 |
|---|---|---|---|
| from scratch | 0.744 ± 0.003 | 0.754 ± 0.002 | 0.762 ± 0.001 |
| NULL SET `nullcurves` (random curves, no anatomy) | 0.735 ± 0.002 | 0.744 ± 0.001 | 0.750 ± 0.000 |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 0.743 ± 0.004 | 0.751 ± 0.001 | 0.756 ± 0.001 |
| `g1s_units_svc` ‡ | 0.725 ± 0.004 | 0.734 ± 0.000 | 0.743 ± 0.000 |
| `r2_units_all_svc` ‡ | 0.739 ± 0.002 | 0.746 ± 0.001 | 0.753 ± 0.000 |
| NULL SET `nullcurves` (random curves, no anatomy) minus from scratch | -0.009 ± 0.002 (-0.009 / -0.007 / -0.010) | -0.010 ± 0.001 (-0.009 / -0.010 / -0.009) | -0.012 ± 0.001 (-0.012 / -0.012 / -0.011) |
| earlier simulator `kreitner` (Kreitner et al. 2024) minus from scratch | -0.001 ± 0.002 (+0.001 / -0.001 / -0.003) | -0.003 ± 0.002 (-0.000 / -0.004 / -0.003) | -0.006 ± 0.001 (-0.006 / -0.007 / -0.005) |
| `g1s_units_svc` ‡ minus from scratch | -0.019 ± 0.002 (-0.017 / -0.020 / -0.020) | -0.020 ± 0.001 (-0.018 / -0.020 / -0.021) | -0.018 ± 0.000 (-0.018 / -0.018 / -0.018) |
| `r2_units_all_svc` ‡ minus from scratch | -0.005 ± 0.004 (-0.006 / -0.001 / -0.008) | -0.007 ± 0.002 (-0.005 / -0.007 / -0.009) | -0.008 ± 0.001 (-0.008 / -0.009 / -0.008) |
| earlier simulator `kreitner` (Kreitner et al. 2024) minus NULL SET `nullcurves` (random curves, no anatomy) | +0.008 ± 0.002 (+0.010 / +0.006 / +0.007) | +0.007 ± 0.001 (+0.009 / +0.006 / +0.006) | +0.006 ± 0.001 (+0.006 / +0.005 / +0.006) |
| `g1s_units_svc` ‡ minus NULL SET `nullcurves` (random curves, no anatomy) | -0.010 ± 0.003 (-0.008 / -0.013 / -0.010) | -0.010 ± 0.001 (-0.009 / -0.010 / -0.012) | -0.006 ± 0.000 (-0.006 / -0.006 / -0.007) |
| `r2_units_all_svc` ‡ minus NULL SET `nullcurves` (random curves, no anatomy) | +0.004 ± 0.002 (+0.003 / +0.006 / +0.002) | +0.003 ± 0.002 (+0.004 / +0.003 / +0.000) | +0.004 ± 0.000 (+0.004 / +0.003 / +0.004) |
| `g1s_units_svc` ‡ minus earlier simulator `kreitner` (Kreitner et al. 2024) | -0.018 ± 0.001 (-0.018 / -0.019 / -0.017) | -0.017 ± 0.001 (-0.018 / -0.016 / -0.018) | -0.012 ± 0.001 (-0.012 / -0.011 / -0.013) |
| `r2_units_all_svc` ‡ minus earlier simulator `kreitner` (Kreitner et al. 2024) | -0.004 ± 0.003 (-0.007 / -0.000 / -0.005) | -0.005 ± 0.002 (-0.005 / -0.003 / -0.006) | -0.002 ± 0.000 (-0.002 / -0.002 / -0.003) |
| `r2_units_all_svc` ‡ minus `g1s_units_svc` ‡ | +0.014 ± 0.005 (+0.011 / +0.019 / +0.012) | +0.013 ± 0.001 (+0.014 / +0.013 / +0.012) | +0.010 ± 0.001 (+0.010 / +0.009 / +0.010) |

**5. Beside the score** (means over the draws; thresholds per draw; the output check: highest output of the network on the validation pictures and the share of pixels that have it)

| start | k | thresholds (harness grid; wider grid) | clDice | cl-F1@1 | marked | labelled | highest output per draw | share of pixels at it | after k labels minus before any |
|---|---|---|---|---|---|---|---|---|---|
| from scratch | 1 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.639 | 0.629 | 0.173 | 0.190 | 0.9944 / 1.0000 / 1.0000 | 2.2e-06 / 1.1e-05 / 1.1e-05 | - |
| from scratch | 5 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.649 | 0.638 | 0.183 | 0.190 | 1.0000 / 1.0000 / 1.0000 | 6.5e-06 / 4.3e-06 / 6.5e-06 | - |
| from scratch | 20 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.653 | 0.638 | 0.177 | 0.190 | 1.0000 / 1.0000 / 1.0000 | 2.8e-05 / 2.4e-05 / 1.1e-05 | - |
| NULL SET `nullcurves` (random curves, no anatomy) | 0 | 0.45 | 0.393 | 0.402 | 0.080 | 0.190 | 1.0000 | 4.3e-06 | |
| NULL SET `nullcurves` (random curves, no anatomy) | 1 | 0.5 / 0.5 / 0.45; 0.5 / 0.5 / 0.45 | 0.626 | 0.617 | 0.171 | 0.190 | 1.0000 / 1.0000 / 1.0000 | 4.3e-06 / 2.0e-05 / 6.5e-06 | +0.236 |
| NULL SET `nullcurves` (random curves, no anatomy) | 5 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.639 | 0.625 | 0.180 | 0.190 | 1.0000 / 1.0000 / 1.0000 | 1.3e-05 / 8.7e-06 / 1.7e-05 | +0.245 |
| NULL SET `nullcurves` (random curves, no anatomy) | 20 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.642 | 0.626 | 0.179 | 0.190 | 1.0000 / 1.0000 / 1.0000 | 4.3e-06 / 6.5e-06 / 4.3e-06 | +0.250 |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 0 | 0.5 | 0.585 | 0.624 | 0.215 | 0.190 | 1.0000 | 6.5e-06 | |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 1 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.638 | 0.637 | 0.174 | 0.190 | 1.0000 / 1.0000 / 1.0000 | 1.7e-05 / 8.3e-05 / 7.0e-05 | +0.075 |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 5 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.648 | 0.640 | 0.181 | 0.190 | 1.0000 / 1.0000 / 1.0000 | 3.0e-05 / 4.3e-06 / 4.1e-05 | +0.083 |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 20 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.650 | 0.638 | 0.180 | 0.190 | 1.0000 / 1.0000 / 1.0000 | 1.7e-05 / 1.7e-05 / 1.7e-05 | +0.088 |
| `g1s_units_svc` ‡ | 0 | 0.25 | 0.565 | 0.617 | 0.159 | 0.190 | 1.0000 | 1.9e-04 | |
| `g1s_units_svc` ‡ | 1 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.618 | 0.620 | 0.175 | 0.190 | 1.0000 / 1.0000 / 1.0000 | 1.7e-05 / 1.6e-04 / 1.2e-04 | +0.052 |
| `g1s_units_svc` ‡ | 5 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.629 | 0.625 | 0.181 | 0.190 | 1.0000 / 1.0000 / 1.0000 | 7.6e-05 / 2.0e-05 / 8.5e-05 | +0.061 |
| `g1s_units_svc` ‡ | 20 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.637 | 0.627 | 0.178 | 0.190 | 1.0000 / 1.0000 / 1.0000 | 4.3e-05 / 3.7e-05 / 4.8e-05 | +0.071 |
| `r2_units_all_svc` ‡ | 0 | 0.45 | 0.585 | 0.629 | 0.250 | 0.190 | 1.0000 | 1.4e-04 | |
| `r2_units_all_svc` ‡ | 1 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.633 | 0.627 | 0.169 | 0.190 | 1.0000 / 1.0000 / 1.0000 | 5.4e-05 / 1.3e-04 / 1.4e-04 | +0.087 |
| `r2_units_all_svc` ‡ | 5 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.645 | 0.633 | 0.177 | 0.190 | 1.0000 / 1.0000 / 1.0000 | 1.1e-04 / 3.9e-05 / 1.1e-04 | +0.095 |
| `r2_units_all_svc` ‡ | 20 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.647 | 0.633 | 0.174 | 0.190 | 1.0000 / 1.0000 / 1.0000 | 5.0e-05 / 5.9e-05 / 4.1e-05 | +0.102 |

## ROSE-1 deep: centre lines around the avascular zone (cl-F1 within 3 px)

Scored on the 5 validation images (train_26 to train_30); cl-F1@3, mean over those images. Three draws of the k training images (k = 1, k = 5, k = 20); the same draw and the same seed for every start. Marks: * n = the threshold sits at an end of the grid in n draws; ^c n = n runs of the cell have a network with a ceiling; ^0 n = n runs mark nothing on a validation picture.

The validation part of this set is NOT clean for the PICTURES of the project's own sets (marked ‡): the renderer's AngioVue numbers were fitted on all 30 scans of the ROSE-1 train folder and the stroke of its `all` label was set on Giarratano regions 1 to 30, training and validation parts alike (round2/judging/transfer/verify.md, section 6, point 4; passed on unverified). Every validation number of a ‡ start on this set stands under that.

**Networks whose output has a ceiling, and runs that mark nothing on a validation picture** (a network with a ceiling has one operating point; its score stands as measured, addendum rule 5; the cells of these runs are marked ^c and ^0):

- CEILING: scratch, k = 5, draw 0: highest output 0.544480 on 3.601% of the pixels
- CEILING: scratch, k = 5, draw 1: highest output 0.482004 on 2.961% of the pixels
- CEILING: scratch, k = 5, draw 2: highest output 0.522939 on 16.248% of the pixels
- CEILING: scratch, k = 1, draw 0: highest output 0.554335 on 1.173% of the pixels
- CEILING: scratch, k = 20, draw 0: highest output 0.594324 on 14.862% of the pixels
- CEILING: scratch, k = 20, draw 2: highest output 0.565613 on 14.518% of the pixels

**1. cl-F1@3 of every start** (mean ± SD over the draws; in brackets draw 0 / 1 / 2; * a threshold at an end of the harness's grid in that many draws)

| start | before any real label (its threshold) | k = 1 | k = 5 | k = 20 |
|---|---|---|---|---|
| from scratch | - | 0.512 ± 0.165 (0.577 / 0.324 / 0.634) ^c1 | 0.443 ± 0.220 (0.639 / 0.486 / 0.205) ^c3 | 0.428 ± 0.144 (0.345 / 0.594 / 0.344) *1 ^c2 |
| NULL SET `nullcurves` (random curves, no anatomy) | 0.177 (0.5) | 0.592 ± 0.041 (0.545 / 0.611 / 0.620) | 0.587 ± 0.020 (0.566 / 0.606 / 0.589) *2 | 0.660 ± 0.007 (0.665 / 0.663 / 0.651) *3 |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 0.157 (0.5) | 0.648 ± 0.039 (0.607 / 0.654 / 0.684) *1 | 0.657 ± 0.024 (0.641 / 0.684 / 0.645) *2 | 0.670 ± 0.003 (0.666 / 0.672 / 0.670) *1 |
| `g1_units_dvc` ‡ | 0.582 (0.85) | 0.612 ± 0.052 (0.595 / 0.569 / 0.670) *2 | 0.658 ± 0.033 (0.671 / 0.620 / 0.682) *3 | 0.695 ± 0.008 (0.686 / 0.699 / 0.700) *3 |
| `g1old_units_dvc` ‡ | 0.538 (0.95, END OF GRID) | 0.611 ± 0.025 (0.627 / 0.582 / 0.623) *3 | 0.666 ± 0.032 (0.682 / 0.628 / 0.687) *3 | 0.663 ± 0.007 (0.666 / 0.655 / 0.668) *3 |

**2. Pre-trained minus from scratch, on the same draw** (cl-F1@3; floor 0.030)

| a minus b | k = 1: mean ± SD (draw 0 / 1 / 2) → reading | k = 5: mean ± SD (draw 0 / 1 / 2) → reading | k = 20: mean ± SD (draw 0 / 1 / 2) → reading | over k |
|---|---|---|---|---|
| NULL SET `nullcurves` (random curves, no anatomy) minus from scratch | +0.080 ± 0.180 (-0.032 / +0.288 / -0.014) → **nothing** (the draws do not agree in sign) ^c1 | +0.144 ± 0.230 (-0.073 / +0.120 / +0.384) → **nothing** (the draws do not agree in sign) ^c3 | +0.232 ± 0.141 (+0.319 / +0.070 / +0.307) → **nothing** (it does not hold with the wider grid) ^c2 | nothing |
| earlier simulator `kreitner` (Kreitner et al. 2024) minus from scratch | +0.137 ± 0.168 (+0.030 / +0.331 / +0.050) → **nothing** (the mean is not above the spread over the draws) ^c1 | +0.213 ± 0.219 (+0.002 / +0.198 / +0.440) → **nothing** (the mean is not above the spread over the draws) ^c3 | +0.242 ± 0.141 (+0.321 / +0.079 / +0.326) → **nothing** (it does not hold with the wider grid) ^c2 | nothing |
| `g1_units_dvc` ‡ minus from scratch [floor 0.066] | +0.100 ± 0.127 (+0.018 / +0.246 / +0.036) → **nothing** (the mean is not above the spread over the draws) ^c1 | +0.214 ± 0.233 (+0.032 / +0.134 / +0.477) → **nothing** (the mean is not above the spread over the draws) ^c3 | +0.268 ± 0.140 (+0.341 / +0.106 / +0.356) → **up** ^c2 | at one k only |
| `g1old_units_dvc` ‡ minus from scratch | +0.099 ± 0.141 (+0.050 / +0.258 / -0.011) → **nothing** (the draws do not agree in sign) ^c1 | +0.222 ± 0.230 (+0.043 / +0.142 / +0.482) → **nothing** (the mean is not above the spread over the draws) ^c3 | +0.235 ± 0.151 (+0.321 / +0.061 / +0.324) → **up** ^c2 | at one k only |

Better use of labels, or a saving of training time (protocol, end of section 7; the rule of the addendum):

- NULL SET `nullcurves` (random curves, no anatomy): not read on this test: the from-scratch runs are not a sound yardstick here (addendum)
- earlier simulator `kreitner` (Kreitner et al. 2024): not read on this test: the from-scratch runs are not a sound yardstick here (addendum)
- `g1_units_dvc` ‡: not read on this test: the from-scratch runs are not a sound yardstick here (addendum)
- `g1old_units_dvc` ‡: not read on this test: the from-scratch runs are not a sound yardstick here (addendum)

**3. One pre-trained start minus another, on the same draw** (cl-F1@3)

| a minus b | k = 1: mean ± SD (draw 0 / 1 / 2) → reading | k = 5: mean ± SD (draw 0 / 1 / 2) → reading | k = 20: mean ± SD (draw 0 / 1 / 2) → reading | over k |
|---|---|---|---|---|
| earlier simulator `kreitner` (Kreitner et al. 2024) minus NULL SET `nullcurves` (random curves, no anatomy) | +0.056 ± 0.012 (+0.062 / +0.043 / +0.064) → **up** | +0.070 ± 0.012 (+0.075 / +0.078 / +0.056) → **up** | +0.010 ± 0.008 (+0.002 / +0.009 / +0.019) → **nothing** (the mean is under the floor of 0.030) | carried, up |
| `g1_units_dvc` ‡ minus NULL SET `nullcurves` (random curves, no anatomy) [floor 0.066] | +0.020 ± 0.053 (+0.050 / -0.042 / +0.051) → **nothing** (the draws do not agree in sign) | +0.071 ± 0.050 (+0.106 / +0.014 / +0.093) → **up** | +0.035 ± 0.014 (+0.021 / +0.036 / +0.049) → **nothing** (the mean is under the floor of 0.066) | at one k only |
| `g1old_units_dvc` ‡ minus NULL SET `nullcurves` (random curves, no anatomy) | +0.019 ± 0.057 (+0.082 / -0.030 / +0.004) → **nothing** (the draws do not agree in sign) | +0.079 ± 0.050 (+0.116 / +0.022 / +0.098) → **up** | +0.003 ± 0.013 (+0.001 / -0.008 / +0.017) → **nothing** (the draws do not agree in sign) | at one k only |
| `g1_units_dvc` ‡ minus earlier simulator `kreitner` (Kreitner et al. 2024) [floor 0.066] | -0.037 ± 0.042 (-0.012 / -0.085 / -0.013) → **nothing** (the mean is not above the spread over the draws) | +0.001 ± 0.057 (+0.030 / -0.064 / +0.037) → **nothing** (the draws do not agree in sign) | +0.026 ± 0.006 (+0.020 / +0.027 / +0.030) → **nothing** (the mean is under the floor of 0.066) | nothing |
| `g1old_units_dvc` ‡ minus earlier simulator `kreitner` (Kreitner et al. 2024) | -0.038 ± 0.050 (+0.020 / -0.072 / -0.061) → **nothing** (the draws do not agree in sign) | +0.009 ± 0.056 (+0.041 / -0.056 / +0.042) → **nothing** (the draws do not agree in sign) | -0.007 ± 0.009 (-0.000 / -0.017 / -0.002) → **nothing** (the mean is not above the spread over the draws) | nothing |
| `g1old_units_dvc` ‡ minus `g1_units_dvc` ‡ [not read] | -0.001 ± 0.041 (+0.032 / +0.012 / -0.047) → **not read** (the addendum takes this pair out of the reading) | +0.008 ± 0.003 (+0.010 / +0.008 / +0.005) → **not read** (the addendum takes this pair out of the reading) | -0.032 ± 0.012 (-0.020 / -0.044 / -0.032) → **not read** (the addendum takes this pair out of the reading) | not read |

**4. The same with the wider threshold grid** (0.002 to 0.998, the threshold still from the k images; cl-F1@3; mean ± SD over the draws)

| | k = 1 | k = 5 | k = 20 |
|---|---|---|---|
| from scratch | 0.512 ± 0.165 | 0.443 ± 0.220 | 0.454 ± 0.189 |
| NULL SET `nullcurves` (random curves, no anatomy) | 0.592 ± 0.041 | 0.587 ± 0.020 | 0.660 ± 0.007 |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 0.647 ± 0.041 | 0.651 ± 0.029 | 0.670 ± 0.003 |
| `g1_units_dvc` ‡ | 0.612 ± 0.052 | 0.658 ± 0.033 | 0.693 ± 0.005 |
| `g1old_units_dvc` ‡ | 0.637 ± 0.080 *1 | 0.650 ± 0.029 | 0.703 ± 0.003 |
| NULL SET `nullcurves` (random curves, no anatomy) minus from scratch | +0.080 ± 0.180 (-0.032 / +0.288 / -0.014) | +0.144 ± 0.230 (-0.073 / +0.120 / +0.384) | +0.206 ± 0.187 (+0.319 / -0.010 / +0.307) |
| earlier simulator `kreitner` (Kreitner et al. 2024) minus from scratch | +0.135 ± 0.170 (+0.026 / +0.331 / +0.050) | +0.208 ± 0.211 (+0.002 / +0.198 / +0.423) | +0.216 ± 0.187 (+0.321 / -0.000 / +0.326) |
| `g1_units_dvc` ‡ minus from scratch | +0.100 ± 0.127 (+0.018 / +0.246 / +0.036) | +0.214 ± 0.233 (+0.032 / +0.134 / +0.477) | +0.239 ± 0.189 (+0.343 / +0.020 / +0.353) |
| `g1old_units_dvc` ‡ minus from scratch | +0.125 ± 0.203 (-0.033 / +0.354 / +0.054) | +0.207 ± 0.214 (-0.002 / +0.197 / +0.425) | +0.248 ± 0.192 (+0.357 / +0.026 / +0.362) |
| earlier simulator `kreitner` (Kreitner et al. 2024) minus NULL SET `nullcurves` (random curves, no anatomy) | +0.055 ± 0.011 (+0.058 / +0.043 / +0.064) | +0.064 ± 0.022 (+0.075 / +0.078 / +0.039) | +0.010 ± 0.008 (+0.002 / +0.009 / +0.019) |
| `g1_units_dvc` ‡ minus NULL SET `nullcurves` (random curves, no anatomy) | +0.020 ± 0.053 (+0.050 / -0.042 / +0.051) | +0.071 ± 0.050 (+0.106 / +0.014 / +0.093) | +0.033 ± 0.012 (+0.023 / +0.030 / +0.046) |
| `g1old_units_dvc` ‡ minus NULL SET `nullcurves` (random curves, no anatomy) | +0.045 ± 0.039 (-0.001 / +0.067 / +0.069) | +0.063 ± 0.019 (+0.071 / +0.077 / +0.041) | +0.043 ± 0.010 (+0.038 / +0.036 / +0.054) |
| `g1_units_dvc` ‡ minus earlier simulator `kreitner` (Kreitner et al. 2024) | -0.035 ± 0.043 (-0.008 / -0.085 / -0.013) | +0.007 ± 0.063 (+0.030 / -0.064 / +0.054) | +0.023 ± 0.004 (+0.021 / +0.020 / +0.027) |
| `g1old_units_dvc` ‡ minus earlier simulator `kreitner` (Kreitner et al. 2024) | -0.010 ± 0.043 (-0.058 / +0.024 / +0.004) | -0.001 ± 0.003 (-0.004 / -0.001 / +0.002) | +0.033 ± 0.005 (+0.036 / +0.027 / +0.036) |
| `g1old_units_dvc` ‡ minus `g1_units_dvc` ‡ | +0.025 ± 0.080 (-0.051 / +0.109 / +0.018) | -0.008 ± 0.062 (-0.035 / +0.063 / -0.052) | +0.010 ± 0.004 (+0.015 / +0.006 / +0.009) |

**5. Beside the score** (means over the draws; thresholds per draw; the output check: highest output of the network on the validation pictures and the share of pixels that have it)

| start | k | thresholds (harness grid; wider grid) | cl-rec@3 | cl-prec@3 | cl-F1@3 in zone | cl-rec@1 | marked in zone | marked | labelled | highest output per draw | share of pixels at it | after k labels minus before any |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| from scratch | 1 | 0.55 / 0.5 / 0.5; 0.55 / 0.5 / 0.5 | 0.842 | 0.408 | 0.808 | 0.671 | 0.315 | 0.092 | 0.031 | 0.5543 / 0.5740 / 0.5355 | 2.2e-06 / 2.2e-06 / 2.2e-06 CEILING in 1 | - |
| from scratch | 5 | 0.5 / 0.45 / 0.5; 0.5 / 0.45 / 0.5 | 0.873 | 0.337 | 0.821 | 0.664 | 0.286 | 0.109 | 0.031 | 0.5445 / 0.4820 / 0.5229 | 3.6e-02 / 2.2e-06 / 1.6e-01 CEILING in 3 | - |
| from scratch | 20 | 0.55 / 0.95 / 0.55; 0.55 / 0.98 / 0.55 | 0.930 | 0.293 | 0.833 | 0.753 | 0.367 | 0.125 | 0.031 | 0.5943 / 1.0000 / 0.5656 | 1.5e-01 / 2.2e-06 / 1.5e-01 CEILING in 2 | - |
| NULL SET `nullcurves` (random curves, no anatomy) | 0 | 0.5 | 0.871 | 0.099 | 0.822 | 0.692 | 0.252 | 0.245 | 0.031 | 1.0000 | 7.8e-05 | |
| NULL SET `nullcurves` (random curves, no anatomy) | 1 | 0.8 / 0.9 / 0.8; 0.8 / 0.9 / 0.8 | 0.623 | 0.605 | 0.702 | 0.485 | 0.145 | 0.025 | 0.031 | 0.9988 / 1.0000 / 0.9999 | 2.2e-06 / 1.1e-04 / 2.2e-06 | +0.415 |
| NULL SET `nullcurves` (random curves, no anatomy) | 5 | 0.95 / 0.85 / 0.95; 0.95 / 0.85 / 0.95 | 0.599 | 0.643 | 0.684 | 0.467 | 0.122 | 0.021 | 0.031 | 0.9999 / 1.0000 / 1.0000 | 2.2e-06 / 3.9e-05 / 2.2e-06 | +0.410 |
| NULL SET `nullcurves` (random curves, no anatomy) | 20 | 0.95 / 0.95 / 0.95; 0.95 / 0.95 / 0.95 | 0.716 | 0.630 | 0.764 | 0.584 | 0.171 | 0.028 | 0.031 | 1.0000 / 1.0000 / 1.0000 | 2.2e-06 / 2.2e-06 / 4.3e-06 | +0.483 |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 0 | 0.5 | 0.959 | 0.086 | 0.851 | 0.774 | 0.394 | 0.421 | 0.031 | 0.9994 | 2.2e-06 | |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 1 | 0.95 / 0.85 / 0.7; 0.97 / 0.85 / 0.7 | 0.652 | 0.661 | 0.723 | 0.545 | 0.156 | 0.023 | 0.031 | 0.9998 / 0.9996 / 0.9997 | 2.2e-06 / 2.2e-06 / 2.2e-06 | +0.491 |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 5 | 0.95 / 0.9 / 0.95; 0.95 / 0.9 / 0.99 | 0.678 | 0.656 | 0.745 | 0.558 | 0.134 | 0.020 | 0.031 | 0.9992 / 0.9997 / 1.0000 | 2.2e-06 / 2.2e-06 / 2.2e-06 | +0.499 |
| earlier simulator `kreitner` (Kreitner et al. 2024) | 20 | 0.8 / 0.8 / 0.95; 0.8 / 0.8 / 0.95 | 0.702 | 0.651 | 0.747 | 0.593 | 0.181 | 0.027 | 0.031 | 0.9996 / 0.9994 / 0.9998 | 2.2e-06 / 2.2e-06 / 2.2e-06 | +0.513 |
| `g1_units_dvc` ‡ | 0 | 0.85 | 0.728 | 0.493 | 0.748 | 0.594 | 0.207 | 0.039 | 0.031 | 0.9841 | 2.2e-06 | |
| `g1_units_dvc` ‡ | 1 | 0.95 / 0.9 / 0.95; 0.95 / 0.9 / 0.95 | 0.692 | 0.603 | 0.728 | 0.532 | 0.159 | 0.028 | 0.031 | 0.9907 / 0.9901 / 0.9953 | 2.2e-06 / 2.2e-06 / 2.2e-06 | +0.030 |
| `g1_units_dvc` ‡ | 5 | 0.95 / 0.95 / 0.95; 0.95 / 0.95 / 0.95 | 0.636 | 0.697 | 0.707 | 0.445 | 0.104 | 0.015 | 0.031 | 0.9930 / 0.9912 / 0.9940 | 2.2e-06 / 2.2e-06 / 2.2e-06 | +0.076 |
| `g1_units_dvc` ‡ | 20 | 0.95 / 0.95 / 0.95; 0.96 / 0.96 / 0.96 | 0.782 | 0.642 | 0.787 | 0.623 | 0.176 | 0.027 | 0.031 | 0.9984 / 0.9981 / 0.9955 | 2.2e-06 / 2.2e-06 / 2.2e-06 | +0.114 |
| `g1old_units_dvc` ‡ | 0 | 0.95 END OF GRID | 0.708 | 0.444 | 0.705 | 0.564 | 0.283 | 0.060 | 0.031 | 1.0000 | 9.6e-05 | |
| `g1old_units_dvc` ‡ | 1 | 0.95 / 0.95 / 0.95; 0.998 / 0.99 / 0.99 | 0.780 | 0.540 | 0.772 | 0.644 | 0.241 | 0.047 | 0.031 | 1.0000 / 1.0000 / 1.0000 | 2.2e-06 / 4.3e-06 / 2.2e-06 | +0.073 |
| `g1old_units_dvc` ‡ | 5 | 0.95 / 0.95 / 0.95; 0.995 / 0.99 / 0.995 | 0.803 | 0.589 | 0.797 | 0.663 | 0.228 | 0.040 | 0.031 | 0.9999 / 0.9999 / 0.9999 | 2.2e-06 / 4.3e-06 / 4.3e-06 | +0.128 |
| `g1old_units_dvc` ‡ | 20 | 0.95 / 0.95 / 0.95; 0.99 / 0.99 / 0.99 | 0.846 | 0.561 | 0.814 | 0.717 | 0.269 | 0.048 | 0.031 | 1.0000 / 1.0000 / 1.0000 | 2.2e-06 / 4.3e-06 / 2.2e-06 | +0.125 |

# The reading in plain words, by the rule of the addendum

Added 2026-12-04 04:43:06 UTC by `code/fd_reading.py` (the stage that ran the queue) to the tables above, which `code/fd_tables.py` made. Every sentence below is built from the cells' readings; none is chosen. A point is 0.01 of a score. "YES" stands only where a difference is CARRIED (the same direction at two or more of the three k and the other at none); a single cell passes "one sign and mean above spread" by chance about once in five when nothing differs, so "at one k only" is reported and not built on; "shows no difference" means not shown, not absent (a true difference as large as its spread is read in 55 of 100 cells). Validation parts only (9 regions, 10 eyes, 5 images, 5 images); one training per start; three draws; nothing here was confirmed on a test part.

## In short

- IN ONE PARAGRAPH. With few real labels, a start from the project's simulated sets is worth something where labels are fewest and little or nothing after that: with ONE labelled image it reads above scratch on Giarratano (both sets, +0.058 and +0.059 Dice, most of it one foveal draw) and on OCTA-500 (both labels, +0.025 and +0.014); with FIVE only the lumen label on OCTA-500 still does (+0.016); with TWENTY nothing does on the three tests with mask labels (on ROSE-1 deep both deep sets read above scratch at k = 20, and so would random curves but for one draw: scratch fails to train there). On ROSE-1 superficial no start ever beats scratch and the project's stricter new label is a worse start than scratch, than random curves and than the earlier simulator. Against the earlier simulator one set is carried ahead on one test (sprouts on Giarratano, at k = 1 and 5); on OCTA-500 and ROSE-1 deep no set of the project is shown to be a better start than the earlier simulator. Only the k = 1 gains on Giarratano pass the addendum's bar for "better use of labels"; the other gains over scratch on the tests with mask labels are, by its rule, no more than a saving of training time. What the project's sets have that the others lack is their row BEFORE any label; on three of the four tests a lead before any label is not followed by a lead as a start (on Giarratano a part of it is: at k = 1 for both sets, at k = 5 for sprouts).
- WHAT RAN. 180 of 180 trainings and 16 of 16 zero-shot readings have a record; none failed and none was run twice. The queue ran once, from 02:32:25 to 04:33:06 UTC, and never waited: at none of its looks (before every job, and every 5 s while one ran) did another process have PyTorch loaded (0 seen beside a job). Every score, paired difference and reading was computed a second time from the record files with other code (196 of 196 cells agree, and 56 of 56 readings over k and of labels or training time), and 196 of 196 records score exactly the validation part and train on training images only. One training at a time, one thread, at nice 5; the queue set the weight of its own scheduling group to -5, as the builder's command does (by the builder's account the two queues before it did the same; I did not check that). No weight file was written, so there was none to delete. Validation parts only: nothing here is confirmed on a test part.
- DOES STARTING FROM A SIMULATED SET OF THE PROJECT BEAT STARTING FROM SCRATCH BY MORE THAN THE SPREAD? Carried UP over k (up at two or more k, down at none) for 1 of the 8 starts of the project: octa500_3m, g1lumen_units_inner. OCTA-500, the lumen label (g1lumen_units_inner): +0.025 ± 0.010 at k = 1 and +0.016 ± 0.007 at k = 5, nothing at k = 20 (+0.001 ± 0.001). At one k only: Giarratano at k = 1, both sets (+0.058 ± 0.049 and +0.059 ± 0.035; most of it is draw 0: region 1, by the protocol's numbering a foveal region), and OCTA-500 at k = 1 for the picture label (+0.014 ± 0.012, by a hair). On ROSE-1 superficial NO start reads up at any k and the stricter new label (g1s_units_svc) is CARRIED DOWN: -0.019, -0.020 and -0.018 at k = 1, 5, 20. On ROSE-1 deep nothing reads against scratch at k = 1 or 5 (means of +0.08 to +0.22 under spreads of 0.13 to 0.23); at k = 20 both deep sets read up (+0.268 ± 0.140 and +0.235 ± 0.151), but the null set and the earlier simulator stand as far above scratch there (+0.232, +0.242) and miss the rule only on one draw of the wider grid (-0.010, -0.0004): two of the three from-scratch networks did not finish training, and ANY start mends that. Scratch is no sound yardstick on that test (addendum 4.8).
- DOES IT BEAT THE NULL SET AND THE EARLIER SIMULATOR? The null set: yes, carried, for two sets: sprouts on Giarratano (+0.053 at k = 1, +0.026 at k = 5) and the lumen label on OCTA-500 (+0.022, +0.019, +0.012 at k = 1, 5, 20); at one k only for units on Giarratano (k = 1) and the picture label on OCTA-500 (k = 1); on ROSE-1 deep g1_units_dvc: at one k only, g1old_units_dvc: at one k only (both read up at k = 5, neither at k = 1); and on ROSE-1 superficial the null set is the BETTER start than g1s_units_svc (carried, k = 1 and 5). The earlier simulator: yes, carried, for ONE set: sprouts on Giarratano (+0.015 ± 0.008 at k = 1, +0.019 ± 0.007 at k = 5); at k = 1 only for units (+0.014 ± 0.007). On OCTA-500 neither label reads against the earlier simulator at any k (lumen label +0.007, +0.004, -0.002), on ROSE-1 deep neither deep set does (at k = 1 the earlier simulator is ahead in the mean: -0.037 and -0.038; at k = 20 g1_units_dvc is ahead in every draw, +0.026 ± 0.006, under its floor of 0.066), and on ROSE-1 superficial g1s_units_svc is carried DOWN against it.
- DOES ANYTHING REMAIN AT k = 20? Against scratch, on the three tests with mask labels: NO gain (no cell reads up). What reads against scratch there at k = 20 is a COST of the start: octa500_3m: the null set -0.010; rose1_svc: the null set -0.012; rose1_svc: g1s_units_svc -0.018. On Giarratano 12 of the 12 paired differences of the four starts to scratch are negative at k = 20, by 0.4 to 0.9 points in the mean (under the floor). Between starts at k = 20: on OCTA-500 the earlier simulator and the lumen label stay above the null set (+0.013, +0.012), which is the null set falling under scratch; on ROSE-1 superficial the old label stays above g1s_units_svc (+0.010) and g1s_units_svc under the earlier simulator (-0.012). ROSE-1 deep at k = 20, against scratch: the null set +0.232 ± 0.141 (nothing); the earlier simulator +0.242 ± 0.141 (nothing); g1_units_dvc +0.268 ± 0.140 (up); g1old_units_dvc +0.235 ± 0.151 (up); no gain over scratch is read as use of labels there (addendum 4.8), and against the null set neither deep set reads at k = 20 (+0.035 ± 0.014, under its floor of 0.066; +0.003 ± 0.013).
- LABELS OR TRAINING TIME (addendum 4.7). The rule calls a gain over scratch "better use of labels" only if it reads up at k = 20 or is above 0.040. That holds for: 3 starts, all on Giarratano (the earlier simulator, g1_units_svc and g1_sprouts_svc): the k = 1 gains on Giarratano (+0.044, +0.058, +0.059 for the earlier simulator, units and sprouts), where one region is 8,281 pixels and from scratch takes its threshold at the end of the grid on a foveal region. Everything else that reads up against scratch (OCTA-500) is, by the rule, no more than a saving of training time. ROSE-1 deep is not read this way.
- THE COORDINATOR'S FOUR CONTRASTS. OCTA-500, lumen label against picture label: the four points that part them before any label (0.874, 0.833) shrink to one with real labels and that one stays: -0.011, -0.010, -0.007 at k = 1, 5, 20, negative in 9 of 9 draws; it reads (down) at k = 1 only, because the other two are under the floor of a point, which is what two trainings of one set may differ by. Giarratano, the two patterns: no difference at k = 1 (+0.000 ± 0.014), sprouts ahead at k = 5 (+0.019 ± 0.018, reads up), half a point at k = 20: at one k only. ROSE-1 superficial, stricter new label against old label: the OLD label is the better start at every k (carried: +0.014, +0.013, +0.010), although the stricter label has the higher row before any label (0.673 against 0.652). ROSE-1 deep, new rule against old label: not read (addendum 4.8); the starts are seed 0 of each (for g1_units_dvc the lower of its two trainings, for g1old_units_dvc the higher).
- A ROW BEFORE ANY LABEL IS A POOR GUIDE TO WHAT A START IS WORTH (on three tests of four). ROSE-1 superficial: the best row before any label is the worst start. ROSE-1 deep: the project's deep sets start at 0.582 and 0.538, the earlier simulator at 0.157; after ONE labelled image they stand at 0.612 ± 0.052, 0.611 ± 0.025 and 0.648 ± 0.039. OCTA-500: the earlier simulator is 8.7 points under the lumen label before any label and 0.7 points under it after one image. Giarratano: the project's networks without any real label (0.843, 0.842) are level with five labelled regions from scratch (0.836 ± 0.032) and above one labelled region from any start.

## Giarratano: every visible vessel (Dice)

The owner's questions (addendum 4.9):

- Does starting from `g1_units_svc` beat starting from nothing (Dice)? at one k only: up at k = 1 (a single cell: reported, not built on). Labels or training time: speaks for better use of labels: the gain is well above a point or two at k = [1].
- Does `g1_units_svc` teach more than the null set (random curves) does? at one k only: up at k = 1 (a single cell: reported, not built on).
- Is `g1_units_svc` a better start than the earlier simulator? at one k only: up at k = 1 (a single cell: reported, not built on).
- Does starting from `g1_sprouts_svc` beat starting from nothing (Dice)? at one k only: up at k = 1 (a single cell: reported, not built on). Labels or training time: speaks for better use of labels: the gain is well above a point or two at k = [1].
- Does `g1_sprouts_svc` teach more than the null set (random curves) does? YES (carried: up at k = 1, 5, down at none).
- Is `g1_sprouts_svc` a better start than the earlier simulator? YES (carried: up at k = 1, 5, down at none).
- `g1_sprouts_svc` minus `g1_units_svc` (the project's two sets): at one k only: up at k = 5 (a single cell: reported, not built on).
- Yardsticks: the null set minus scratch: this test shows no difference; the earlier simulator minus scratch: at one k only: up at k = 1 (a single cell: reported, not built on); the earlier simulator minus the null set: at one k only: up at k = 1 (a single cell: reported, not built on).

The largest k: At k = 20 no cell reads up or down: nothing remains with 20 labelled images.

The cells behind these answers (mean ± SD of the three paired differences, in brackets draw 0 / 1 / 2):

- the null set minus from scratch: k = 1: +0.006 ± 0.012 (+0.017 / -0.007 / +0.008) → nothing [the draws do not agree in sign]; k = 5: +0.005 ± 0.009 (+0.008 / -0.006 / +0.012) → nothing [the draws do not agree in sign]; k = 20: -0.006 ± 0.002 (-0.004 / -0.007 / -0.007) → nothing [the mean is under the floor of 0.010]. Over k: nothing.
- the earlier simulator minus from scratch: k = 1: +0.044 ± 0.043 (+0.093 / +0.020 / +0.018) → up; k = 5: +0.012 ± 0.025 (+0.017 / -0.016 / +0.033) → nothing [the draws do not agree in sign]; k = 20: -0.006 ± 0.002 (-0.004 / -0.006 / -0.007) → nothing [the mean is under the floor of 0.010]. Over k: at one k only (reads at k = 1).
- `g1_units_svc` minus from scratch: k = 1: +0.058 ± 0.049 (+0.114 / +0.035 / +0.025) → up; k = 5: +0.011 ± 0.027 (+0.004 / -0.011 / +0.041) → nothing [the draws do not agree in sign]; k = 20: -0.009 ± 0.002 (-0.006 / -0.009 / -0.010) → nothing [the mean is under the floor of 0.010]. Over k: at one k only (reads at k = 1).
- `g1_sprouts_svc` minus from scratch: k = 1: +0.059 ± 0.035 (+0.098 / +0.041 / +0.036) → up; k = 5: +0.030 ± 0.030 (+0.043 / -0.004 / +0.052) → nothing [the draws do not agree in sign]; k = 20: -0.004 ± 0.002 (-0.002 / -0.004 / -0.005) → nothing [the mean is under the floor of 0.010]. Over k: at one k only (reads at k = 1).
- the earlier simulator minus the null set: k = 1: +0.038 ± 0.034 (+0.076 / +0.027 / +0.010) → up; k = 5: +0.007 ± 0.016 (+0.010 / -0.010 / +0.022) → nothing [the draws do not agree in sign]; k = 20: +0.000 ± 0.001 (-0.000 / +0.002 / -0.000) → nothing [the draws do not agree in sign]. Over k: at one k only (reads at k = 1).
- `g1_units_svc` minus the null set: k = 1: +0.052 ± 0.041 (+0.097 / +0.043 / +0.017) → up; k = 5: +0.007 ± 0.020 (-0.004 / -0.005 / +0.030) → nothing [the draws do not agree in sign]; k = 20: -0.003 ± 0.001 (-0.002 / -0.002 / -0.003) → nothing [the mean is under the floor of 0.010]. Over k: at one k only (reads at k = 1).
- `g1_sprouts_svc` minus the null set: k = 1: +0.053 ± 0.027 (+0.081 / +0.049 / +0.028) → up; k = 5: +0.026 ± 0.021 (+0.035 / +0.001 / +0.040) → up; k = 20: +0.002 ± 0.001 (+0.002 / +0.004 / +0.002) → nothing [the mean is under the floor of 0.010]. Over k: carried, up (reads at k = 1, k = 5).
- `g1_units_svc` minus the earlier simulator: k = 1: +0.014 ± 0.007 (+0.021 / +0.016 / +0.007) → up; k = 5: -0.000 ± 0.012 (-0.014 / +0.005 / +0.008) → nothing [the draws do not agree in sign]; k = 20: -0.003 ± 0.001 (-0.002 / -0.003 / -0.003) → nothing [the mean is under the floor of 0.010]. Over k: at one k only (reads at k = 1).
- `g1_sprouts_svc` minus the earlier simulator: k = 1: +0.015 ± 0.008 (+0.005 / +0.021 / +0.018) → up; k = 5: +0.019 ± 0.007 (+0.025 / +0.012 / +0.019) → up; k = 20: +0.002 ± 0.000 (+0.002 / +0.002 / +0.002) → nothing [the mean is under the floor of 0.010]. Over k: carried, up (reads at k = 1, k = 5).
- `g1_sprouts_svc` minus `g1_units_svc`: k = 1: +0.000 ± 0.014 (-0.016 / +0.006 / +0.011) → nothing [the draws do not agree in sign]; k = 5: +0.019 ± 0.018 (+0.039 / +0.007 / +0.011) → up; k = 20: +0.005 ± 0.001 (+0.004 / +0.005 / +0.005) → nothing [the mean is under the floor of 0.010]. Over k: at one k only (reads at k = 5).

- NOTE: Scores (Dice): from scratch 0.774 ± 0.070 / 0.836 ± 0.032 / 0.884 ± 0.002 at k = 1 / 5 / 20; units 0.832 ± 0.024 / 0.847 ± 0.027 / 0.876 ± 0.001; sprouts 0.832 ± 0.036 / 0.866 ± 0.010 / 0.881 ± 0.001; before any label 0.843 and 0.842 (null set 0.826, earlier simulator 0.823).
- NOTE: The k = 1 gains over scratch are mostly ONE draw: draw 0 is region 1 (by the protocol's numbering the foveal region of its scan), where from scratch takes its threshold at the lower end of the grid (0.05) and scores 0.693; the per-draw differences are +0.114 / +0.035 / +0.025 (units) and +0.098 / +0.041 / +0.036 (sprouts). At k = 5 draw 1 is the draw on which scratch does best (0.872), and all four starts are below it there (sprouts by 0.004), which is why no cell reads against scratch at k = 5.
- NOTE: After one labelled region every pre-trained network is worse on the validation part than before any label (null set -0.047, earlier simulator -0.005, units -0.012, sprouts -0.010); a description, not read by rule (addendum 4.12). The protocol found the same for the earlier simulator.
- NOTE: ‡ The validation part is not clean for the pictures of the project's sets (the stroke of the `all` label was set on regions 1 to 30; passed on unverified).

## OCTA-500 3 mm: large vessels (Dice)

The owner's questions (addendum 4.9):

- Does starting from `g1lumen_units_inner` beat starting from nothing (Dice)? YES (carried: up at k = 1, 5, down at none). Labels or training time: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040).
- Does `g1lumen_units_inner` teach more than the null set (random curves) does? YES (carried: up at k = 1, 5, 20, down at none).
- Is `g1lumen_units_inner` a better start than the earlier simulator? this test shows no difference.
- Does starting from `g1_units_inner` beat starting from nothing (Dice)? at one k only: up at k = 1 (a single cell: reported, not built on). Labels or training time: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040).
- Does `g1_units_inner` teach more than the null set (random curves) does? at one k only: up at k = 1 (a single cell: reported, not built on).
- Is `g1_units_inner` a better start than the earlier simulator? this test shows no difference.
- `g1_units_inner` minus `g1lumen_units_inner` (the project's two sets): at one k only: down at k = 1 (a single cell: reported, not built on).
- Yardsticks: the null set minus scratch: at one k only: down at k = 20 (a single cell: reported, not built on); the earlier simulator minus scratch: carried UP (carried: up at k = 1, 5, down at none); the earlier simulator minus the null set: carried UP (carried: up at k = 1, 5, 20, down at none).

The largest k: At k = 20 these cells read up or down: the null set minus from scratch -0.010 ± 0.003 (down); the earlier simulator minus the null set +0.013 ± 0.003 (up); `g1lumen_units_inner` minus the null set +0.012 ± 0.003 (up).

The cells behind these answers (mean ± SD of the three paired differences, in brackets draw 0 / 1 / 2):

- the null set minus from scratch: k = 1: +0.003 ± 0.012 (-0.011 / +0.010 / +0.010) → nothing [the draws do not agree in sign]; k = 5: -0.002 ± 0.008 (-0.011 / -0.001 / +0.004) → nothing [the draws do not agree in sign]; k = 20: -0.010 ± 0.003 (-0.012 / -0.011 / -0.007) → down. Over k: at one k only (reads at k = 20).
- the earlier simulator minus from scratch: k = 1: +0.018 ± 0.011 (+0.006 / +0.019 / +0.027) → up; k = 5: +0.012 ± 0.008 (+0.005 / +0.011 / +0.022) → up; k = 20: +0.003 ± 0.003 (-0.000 / +0.005 / +0.004) → nothing [the draws do not agree in sign]. Over k: carried, up (reads at k = 1, k = 5).
- `g1lumen_units_inner` minus from scratch: k = 1: +0.025 ± 0.010 (+0.013 / +0.030 / +0.031) → up; k = 5: +0.016 ± 0.007 (+0.009 / +0.018 / +0.022) → up; k = 20: +0.001 ± 0.001 (+0.001 / +0.002 / +0.002) → nothing [the mean is under the floor of 0.010]. Over k: carried, up (reads at k = 1, k = 5).
- `g1_units_inner` minus from scratch: k = 1: +0.014 ± 0.012 (+0.000 / +0.023 / +0.020) → up; k = 5: +0.007 ± 0.005 (+0.001 / +0.009 / +0.010) → nothing [the mean is under the floor of 0.010]; k = 20: -0.005 ± 0.002 (-0.007 / -0.004 / -0.004) → nothing [the mean is under the floor of 0.010]. Over k: at one k only (reads at k = 1).
- the earlier simulator minus the null set: k = 1: +0.015 ± 0.005 (+0.018 / +0.009 / +0.018) → up; k = 5: +0.015 ± 0.003 (+0.016 / +0.012 / +0.017) → up; k = 20: +0.013 ± 0.003 (+0.012 / +0.017 / +0.011) → up. Over k: carried, up (reads at k = 1, k = 5, k = 20).
- `g1lumen_units_inner` minus the null set: k = 1: +0.022 ± 0.002 (+0.025 / +0.020 / +0.022) → up; k = 5: +0.019 ± 0.001 (+0.019 / +0.019 / +0.018) → up; k = 20: +0.012 ± 0.003 (+0.013 / +0.013 / +0.009) → up. Over k: carried, up (reads at k = 1, k = 5, k = 20).
- `g1_units_inner` minus the null set: k = 1: +0.011 ± 0.002 (+0.012 / +0.013 / +0.010) → up; k = 5: +0.009 ± 0.003 (+0.011 / +0.010 / +0.006) → nothing [the mean is under the floor of 0.010]; k = 20: +0.005 ± 0.002 (+0.005 / +0.007 / +0.003) → nothing [the mean is under the floor of 0.010]. Over k: at one k only (reads at k = 1).
- `g1lumen_units_inner` minus the earlier simulator: k = 1: +0.007 ± 0.004 (+0.007 / +0.011 / +0.004) → nothing [the mean is under the floor of 0.010]; k = 5: +0.004 ± 0.004 (+0.004 / +0.008 / +0.000) → nothing [the mean is under the floor of 0.010]; k = 20: -0.002 ± 0.002 (+0.001 / -0.003 / -0.002) → nothing [the draws do not agree in sign]. Over k: nothing.
- `g1_units_inner` minus the earlier simulator: k = 1: -0.003 ± 0.006 (-0.006 / +0.004 / -0.008) → nothing [the draws do not agree in sign]; k = 5: -0.006 ± 0.005 (-0.005 / -0.002 / -0.011) → nothing [the mean is under the floor of 0.010]; k = 20: -0.008 ± 0.001 (-0.007 / -0.009 / -0.008) → nothing [the mean is under the floor of 0.010]. Over k: nothing.
- `g1_units_inner` minus `g1lumen_units_inner`: k = 1: -0.011 ± 0.003 (-0.013 / -0.007 / -0.012) → down; k = 5: -0.010 ± 0.002 (-0.008 / -0.010 / -0.012) → nothing [the mean is under the floor of 0.010]; k = 20: -0.007 ± 0.001 (-0.008 / -0.006 / -0.006) → nothing [the mean is under the floor of 0.010]. Over k: at one k only (reads at k = 1).

- NOTE: Scores (Dice): from scratch 0.867 ± 0.010 / 0.878 ± 0.009 / 0.895 ± 0.003; lumen label 0.892 ± 0.002 / 0.894 ± 0.003 / 0.897 ± 0.002; picture label 0.882 ± 0.003 / 0.884 ± 0.005 / 0.890 ± 0.001; earlier simulator 0.885 ± 0.005 / 0.890 ± 0.001 / 0.898 ± 0.000; null set 0.870 ± 0.003 / 0.875 ± 0.002 / 0.885 ± 0.003.
- NOTE: The earlier simulator, with its authors' labels, is carried up against scratch as the lumen label is (+0.018, +0.012 against +0.025, +0.016), and the lumen label does not read against it at any k (+0.007, +0.004, -0.002; the first two have one sign and lie under the floor). So on this test the project's best set is not shown to be a better start than another group's simulator; what it has over it is the row before any label.
- NOTE: Two readings are thin: 'picture label over scratch at k = 1' passes with a first draw of +0.00007 and a mean of 0.0143 against a spread of 0.0125; 'picture label under lumen label' is -0.0107 at k = 1 (reads) and -0.0098 at k = 5 (does not): the same point on both sides of the floor.
- NOTE: The thresholds from the k images stay near each start's own (lumen label 0.25 to 0.5, its own 0.5; picture label 0.15 to 0.4, its own 0.15; from scratch 0.45 to 0.5; the earlier simulator 0.5 to 0.6). My reading, not measured: training further at 3e-4 moves the marks towards the graders' and leaves the outputs of a network that was taught a timid label where they were; the threshold from the k images takes that up.

## ROSE-1 superficial: thick vessels as pixels and thin ones as lines (Dice)

The owner's questions (addendum 4.9):

- Does starting from `g1s_units_svc` beat starting from nothing (Dice)? NO, THE OTHER WAY ROUND (carried: down at k = 1, 5, 20, up at none).
- Does `g1s_units_svc` teach more than the null set (random curves) does? NO, THE OTHER WAY ROUND (carried: down at k = 1, 5, up at none).
- Is `g1s_units_svc` a better start than the earlier simulator? NO, THE OTHER WAY ROUND (carried: down at k = 1, 5, 20, up at none).
- Does starting from `r2_units_all_svc` beat starting from nothing (Dice)? this test shows no difference.
- Does `r2_units_all_svc` teach more than the null set (random curves) does? this test shows no difference.
- Is `r2_units_all_svc` a better start than the earlier simulator? this test shows no difference.
- `r2_units_all_svc` minus `g1s_units_svc` (the project's two sets): carried UP (carried: up at k = 1, 5, 20, down at none).
- Yardsticks: the null set minus scratch: at one k only: down at k = 20 (a single cell: reported, not built on); the earlier simulator minus scratch: this test shows no difference; the earlier simulator minus the null set: this test shows no difference.

The largest k: At k = 20 these cells read up or down: the null set minus from scratch -0.012 ± 0.001 (down); `g1s_units_svc` minus from scratch -0.018 ± 0.000 (down); `g1s_units_svc` minus the earlier simulator -0.012 ± 0.001 (down); `r2_units_all_svc` minus `g1s_units_svc` +0.010 ± 0.001 (up).

The cells behind these answers (mean ± SD of the three paired differences, in brackets draw 0 / 1 / 2):

- the null set minus from scratch: k = 1: -0.009 ± 0.002 (-0.009 / -0.007 / -0.010) → nothing [the mean is under the floor of 0.010]; k = 5: -0.010 ± 0.001 (-0.009 / -0.010 / -0.009) → nothing [the mean is under the floor of 0.010]; k = 20: -0.012 ± 0.001 (-0.012 / -0.012 / -0.011) → down. Over k: at one k only (reads at k = 20).
- the earlier simulator minus from scratch: k = 1: -0.001 ± 0.002 (+0.001 / -0.001 / -0.003) → nothing [the draws do not agree in sign]; k = 5: -0.003 ± 0.002 (-0.000 / -0.004 / -0.003) → nothing [the mean is under the floor of 0.010]; k = 20: -0.006 ± 0.001 (-0.006 / -0.007 / -0.005) → nothing [the mean is under the floor of 0.010]. Over k: nothing.
- `g1s_units_svc` minus from scratch: k = 1: -0.019 ± 0.002 (-0.017 / -0.020 / -0.020) → down; k = 5: -0.020 ± 0.001 (-0.018 / -0.020 / -0.021) → down; k = 20: -0.018 ± 0.000 (-0.018 / -0.018 / -0.018) → down. Over k: carried, down (reads at k = 1, k = 5, k = 20).
- `r2_units_all_svc` minus from scratch: k = 1: -0.005 ± 0.004 (-0.006 / -0.001 / -0.008) → nothing [the mean is under the floor of 0.010]; k = 5: -0.007 ± 0.002 (-0.005 / -0.007 / -0.009) → nothing [the mean is under the floor of 0.010]; k = 20: -0.008 ± 0.001 (-0.008 / -0.009 / -0.008) → nothing [the mean is under the floor of 0.010]. Over k: nothing.
- the earlier simulator minus the null set: k = 1: +0.008 ± 0.002 (+0.010 / +0.006 / +0.007) → nothing [the mean is under the floor of 0.010]; k = 5: +0.007 ± 0.001 (+0.009 / +0.006 / +0.006) → nothing [the mean is under the floor of 0.010]; k = 20: +0.006 ± 0.001 (+0.006 / +0.005 / +0.006) → nothing [the mean is under the floor of 0.010]. Over k: nothing.
- `g1s_units_svc` minus the null set: k = 1: -0.010 ± 0.003 (-0.008 / -0.013 / -0.010) → down; k = 5: -0.010 ± 0.001 (-0.009 / -0.010 / -0.012) → down; k = 20: -0.006 ± 0.000 (-0.006 / -0.006 / -0.007) → nothing [the mean is under the floor of 0.010]. Over k: carried, down (reads at k = 1, k = 5).
- `r2_units_all_svc` minus the null set: k = 1: +0.004 ± 0.002 (+0.003 / +0.006 / +0.002) → nothing [the mean is under the floor of 0.010]; k = 5: +0.003 ± 0.002 (+0.004 / +0.003 / +0.000) → nothing [the mean is under the floor of 0.010]; k = 20: +0.004 ± 0.000 (+0.004 / +0.003 / +0.004) → nothing [the mean is under the floor of 0.010]. Over k: nothing.
- `g1s_units_svc` minus the earlier simulator: k = 1: -0.018 ± 0.001 (-0.018 / -0.019 / -0.017) → down; k = 5: -0.017 ± 0.001 (-0.018 / -0.016 / -0.018) → down; k = 20: -0.012 ± 0.001 (-0.012 / -0.011 / -0.013) → down. Over k: carried, down (reads at k = 1, k = 5, k = 20).
- `r2_units_all_svc` minus the earlier simulator: k = 1: -0.004 ± 0.003 (-0.007 / -0.000 / -0.005) → nothing [the mean is under the floor of 0.010]; k = 5: -0.005 ± 0.002 (-0.005 / -0.003 / -0.006) → nothing [the mean is under the floor of 0.010]; k = 20: -0.002 ± 0.000 (-0.002 / -0.002 / -0.003) → nothing [the mean is under the floor of 0.010]. Over k: nothing.
- `r2_units_all_svc` minus `g1s_units_svc`: k = 1: +0.014 ± 0.005 (+0.011 / +0.019 / +0.012) → up; k = 5: +0.013 ± 0.001 (+0.014 / +0.013 / +0.012) → up; k = 20: +0.010 ± 0.001 (+0.010 / +0.009 / +0.010) → up. Over k: carried, up (reads at k = 1, k = 5, k = 20).

- NOTE: Scores (Dice): from scratch 0.744 ± 0.003 / 0.754 ± 0.002 / 0.762 ± 0.001; g1s_units_svc 0.725 ± 0.004 / 0.734 ± 0.000 / 0.743 ± 0.000; r2_units_all_svc 0.739 ± 0.002 / 0.746 ± 0.001 / 0.753 ± 0.000; earlier simulator 0.743 ± 0.004 / 0.751 ± 0.001 / 0.756 ± 0.001; null set 0.735 ± 0.002 / 0.744 ± 0.001 / 0.750 ± 0.000.
- NOTE: 35 of the 36 paired differences to scratch on this test are negative: with 1, 5 or 20 labelled ROSE-1 images, starting from any of the four sets is at best level with starting from nothing. The earlier simulator and the old label are 0.1 to 0.8 points under scratch (under the floor: nothing); the null set and g1s_units_svc 0.9 to 2.0.
- NOTE: The spreads between draws are 0.000 to 0.005 here (five validation images of one instrument; at k = 20 the draws share most of their images), so one-sign cells are easy and the floor is what keeps half-point differences from being read.
- NOTE: g1s_units_svc is ONE training (no second exists). ‡ The validation part is not clean for the pictures of the project's sets (the renderer was fitted on all 30 scans of the ROSE-1 train folder; passed on unverified): that would favour them, and they are below scratch all the same.

## ROSE-1 deep: centre lines around the avascular zone (cl-F1 within 3 px)

The owner's questions (addendum 4.9):

- Does starting from `g1_units_dvc` beat starting from nothing (cl-F1@3)? at one k only: up at k = 20 (a single cell: reported, not built on). Labels or training time: not read on this test: the from-scratch runs are not a sound yardstick here (addendum).
- Does `g1_units_dvc` teach more than the null set (random curves) does? at one k only: up at k = 5 (a single cell: reported, not built on).
- Is `g1_units_dvc` a better start than the earlier simulator? this test shows no difference.
- Does starting from `g1old_units_dvc` beat starting from nothing (cl-F1@3)? at one k only: up at k = 20 (a single cell: reported, not built on). Labels or training time: not read on this test: the from-scratch runs are not a sound yardstick here (addendum).
- Does `g1old_units_dvc` teach more than the null set (random curves) does? at one k only: up at k = 5 (a single cell: reported, not built on).
- Is `g1old_units_dvc` a better start than the earlier simulator? this test shows no difference.
- `g1old_units_dvc` minus `g1_units_dvc` (the project's two sets): not read (the addendum takes this pair out of the reading).
- Yardsticks: the null set minus scratch: this test shows no difference; the earlier simulator minus scratch: this test shows no difference; the earlier simulator minus the null set: carried UP (carried: up at k = 1, 5, down at none).

The largest k: At k = 20 these cells read up or down: `g1_units_dvc` minus from scratch +0.268 ± 0.140 (up); `g1old_units_dvc` minus from scratch +0.235 ± 0.151 (up).

The cells behind these answers (mean ± SD of the three paired differences, in brackets draw 0 / 1 / 2):

- the null set minus from scratch: k = 1: +0.080 ± 0.180 (-0.032 / +0.288 / -0.014) → nothing [the draws do not agree in sign]; k = 5: +0.144 ± 0.230 (-0.073 / +0.120 / +0.384) → nothing [the draws do not agree in sign]; k = 20: +0.232 ± 0.141 (+0.319 / +0.070 / +0.307) → nothing [it does not hold with the wider grid]. Over k: nothing.
- the earlier simulator minus from scratch: k = 1: +0.137 ± 0.168 (+0.030 / +0.331 / +0.050) → nothing [the mean is not above the spread over the draws]; k = 5: +0.213 ± 0.219 (+0.002 / +0.198 / +0.440) → nothing [the mean is not above the spread over the draws]; k = 20: +0.242 ± 0.141 (+0.321 / +0.079 / +0.326) → nothing [it does not hold with the wider grid]. Over k: nothing.
- `g1_units_dvc` minus from scratch: k = 1: +0.100 ± 0.127 (+0.018 / +0.246 / +0.036) → nothing [the mean is not above the spread over the draws]; k = 5: +0.214 ± 0.233 (+0.032 / +0.134 / +0.477) → nothing [the mean is not above the spread over the draws]; k = 20: +0.268 ± 0.140 (+0.341 / +0.106 / +0.356) → up. Over k: at one k only (reads at k = 20).
- `g1old_units_dvc` minus from scratch: k = 1: +0.099 ± 0.141 (+0.050 / +0.258 / -0.011) → nothing [the draws do not agree in sign]; k = 5: +0.222 ± 0.230 (+0.043 / +0.142 / +0.482) → nothing [the mean is not above the spread over the draws]; k = 20: +0.235 ± 0.151 (+0.321 / +0.061 / +0.324) → up. Over k: at one k only (reads at k = 20).
- the earlier simulator minus the null set: k = 1: +0.056 ± 0.012 (+0.062 / +0.043 / +0.064) → up; k = 5: +0.070 ± 0.012 (+0.075 / +0.078 / +0.056) → up; k = 20: +0.010 ± 0.008 (+0.002 / +0.009 / +0.019) → nothing [the mean is under the floor of 0.030]. Over k: carried, up (reads at k = 1, k = 5).
- `g1_units_dvc` minus the null set: k = 1: +0.020 ± 0.053 (+0.050 / -0.042 / +0.051) → nothing [the draws do not agree in sign]; k = 5: +0.071 ± 0.050 (+0.106 / +0.014 / +0.093) → up; k = 20: +0.035 ± 0.014 (+0.021 / +0.036 / +0.049) → nothing [the mean is under the floor of 0.066]. Over k: at one k only (reads at k = 5).
- `g1old_units_dvc` minus the null set: k = 1: +0.019 ± 0.057 (+0.082 / -0.030 / +0.004) → nothing [the draws do not agree in sign]; k = 5: +0.079 ± 0.050 (+0.116 / +0.022 / +0.098) → up; k = 20: +0.003 ± 0.013 (+0.001 / -0.008 / +0.017) → nothing [the draws do not agree in sign]. Over k: at one k only (reads at k = 5).
- `g1_units_dvc` minus the earlier simulator: k = 1: -0.037 ± 0.042 (-0.012 / -0.085 / -0.013) → nothing [the mean is not above the spread over the draws]; k = 5: +0.001 ± 0.057 (+0.030 / -0.064 / +0.037) → nothing [the draws do not agree in sign]; k = 20: +0.026 ± 0.006 (+0.020 / +0.027 / +0.030) → nothing [the mean is under the floor of 0.066]. Over k: nothing.
- `g1old_units_dvc` minus the earlier simulator: k = 1: -0.038 ± 0.050 (+0.020 / -0.072 / -0.061) → nothing [the draws do not agree in sign]; k = 5: +0.009 ± 0.056 (+0.041 / -0.056 / +0.042) → nothing [the draws do not agree in sign]; k = 20: -0.007 ± 0.009 (-0.000 / -0.017 / -0.002) → nothing [the mean is not above the spread over the draws]. Over k: nothing.
- `g1old_units_dvc` minus `g1_units_dvc`: k = 1: -0.001 ± 0.041 (+0.032 / +0.012 / -0.047) → not read [the addendum takes this pair out of the reading]; k = 5: +0.008 ± 0.003 (+0.010 / +0.008 / +0.005) → not read [the addendum takes this pair out of the reading]; k = 20: -0.032 ± 0.012 (-0.020 / -0.044 / -0.032) → not read [the addendum takes this pair out of the reading]. Over k: not read.

- NOTE: Scores (cl-F1@3): from scratch 0.512 ± 0.165 / 0.443 ± 0.220 / 0.428 ± 0.144; g1_units_dvc 0.612 ± 0.052 / 0.658 ± 0.033 / 0.695 ± 0.008; g1old_units_dvc 0.611 ± 0.025 / 0.666 ± 0.032 / 0.663 ± 0.007; earlier simulator 0.648 ± 0.039 / 0.657 ± 0.024 / 0.670 ± 0.003; null set 0.592 ± 0.041 / 0.587 ± 0.020 / 0.660 ± 0.007.
- NOTE: From scratch is not a sound yardstick on this test (addendum 4.8): 6 of its 9 networks have a ceiling by the rule, and 8 of the nine have a highest output of only 0.48 to 0.59: not finished networks after 500 to 1,000 steps on sparse centre lines (1 of the nine, k = 20 draw 1, reaches 1.000). Their scores stand as measured (rule 5).
- NOTE: Over k: the null set minus scratch: nothing; the earlier simulator minus scratch: nothing; g1_units_dvc minus scratch: at one k only; g1old_units_dvc minus scratch: at one k only; the earlier simulator minus the null set: carried, up; g1_units_dvc minus the null set: at one k only; g1old_units_dvc minus the null set: at one k only; g1_units_dvc minus the earlier simulator: nothing; g1old_units_dvc minus the earlier simulator: nothing. The pair of the two project sets is not read.
- NOTE: The thresholds of the pre-trained starts sit at an end of the harness's grid in 5 of 9 runs (the null set), 4 of 9 runs (the earlier simulator), 8 of 9 runs (g1_units_dvc), 9 of 9 runs (g1old_units_dvc); with the wider grid g1old_units_dvc takes 0.99 to 0.998 and its nine scores move by up to 0.096 (mean 0.058), in either direction: a threshold taken from a few sparse labels is not stable up there, and rule 4 reads a cell only when both grids agree.
- NOTE: k = 20: both deep sets read up against scratch on both grids; the null set and the earlier simulator have the same difference on the harness's grid (+0.232 ± 0.141, +0.242 ± 0.141) and lose the reading on the wider grid, where the one from-scratch network that finished training (draw 1, highest output 1.000) takes a threshold of 0.98 and scores 0.673 where the harness's grid gives it 0.594. So these two cells say that from scratch fails in two draws of three and that any start mends it; they do not part the project's sets from random curves. And the pair that is not read shows why it is not: g1old_units_dvc minus g1_units_dvc is -0.032 on the harness's grid and +0.010 on the wider one.
- NOTE: Which saved network each deep start is: seed 0 of each; for g1_units_dvc the LOWER of its two trainings before any label, for g1old_units_dvc the higher. ‡ The validation part is not clean for the pictures of the project's sets (passed on unverified).

## A second computation of the tables

every score, every paired difference (both grids) and every reading of results.json computed again from the record files by code that shares nothing with fd_tables.py (means from the per-image rows of the records, not from their summaries): 196 of 196 cells agree; and of the 56 readings over k (carried, at one k only, nothing: addendum 4.6) and of labels or training time (4.7), 56 agree.

The images of every record: every record scores exactly the validation part (Giarratano 22-30, OCTA-500 10441-10450, ROSE-1 train_26-30), in its order, and was trained on k distinct images of the training part and on none of the validation part: 196 of 196 records. Records that say their fine-tuned weights were kept: 0.

## How the queue ran

- Started 2026-12-04 02:32:25 UTC; ended: 2026-12-04 04:33:06: (every job has a record): 196 jobs run in this call in 120.7 min, 0 failed , 0 jobs of the plan without a record; waited 0.0 min for the machine in all.
- Jobs with a record: 180 trainings and 16 zero-shot readings; failed: none; gave way to another process with PyTorch: 0; not run because the machine was busy: 0.
- Trainings: 119.5 minutes of wall time, 113.7 of CPU; largest process 511 MB; load average at the start of a training 1.04 to 6.65.
- Seconds per training, whole process (median; largest): giarratano k=5: 34; 38; giarratano k=1: 28; 30; giarratano k=20: 54; 62; octa500_3m k=5: 35; 36; octa500_3m k=1: 30; 33; octa500_3m k=20: 55; 59; rose1_svc k=5: 34; 36; rose1_svc k=1: 29; 33; rose1_svc k=20: 54; 60; rose1_dvc k=5: 35; 37; rose1_dvc k=1: 29; 32; rose1_dvc k=20: 60; 65.
- Waiting: the queue never waited for another process with PyTorch.
- Other processes with PyTorch seen beside a running job: none.
- Weight files: NONE was written by this experiment: a network that was trained further on real images lives in the memory of its process and ends with it (`fine_tuned_weights_kept: false` in every record), so there was nothing to delete, for ROSE-1 or for the others.
- Files written under few_dev/ (and restricted/few_dev/, which does not exist: nothing image-like of ROSE was written anywhere) since the queue started, by suffix: .json: 198, .jsonl: 1, .lock: 1, .log: 198, .md: 2, .out: 1, .png: 4, .py: 5, .sh: 1; weight files, arrays or pictures among them other than the charts of numbers in sheets/: none.
- The harness's folders against the snapshot taken before the queue (name, size, time of every entry): eval/runs: 186 entries before, 186 now, new none, gone none, changed none; eval/runs_dev: 133 entries before, 133 now, new none, gone none, changed none; eval/weights: 125 entries before, 125 now, new none, gone none, changed none; eval/code: 39 entries before, 39 now, new none, gone none, changed none.

## Surprises, with the hypothesis and the check that would test it

- S1 (Giarratano; against my expectation that the two patterns would not differ): sprouts reads above units at k = 5 (+0.019 ± 0.018; +0.039 / +0.007 / +0.011), not at k = 1 (+0.000 ± 0.014), and by half a point in every draw at k = 20 (+0.005 ± 0.001, under the floor). Hypotheses: chance (a fifth of cells pass 'one sign, mean above spread' with no difference); the two saved networks differ as two trainings of one set do; the pattern. Check: the second saved training of each set (seed 1 exists for both) as a start on the same draws, and ten draws at k = 5.
- S2 (Giarratano, k = 20): all four pre-trained starts end below scratch, 12 of 12 paired differences negative (-0.006, -0.006, -0.009, -0.004), each under the floor. Hypothesis: the rate for training further (3e-4 against 2e-3 from scratch, both 1,000 steps) does not carry a pre-trained network all the way to the graders' policy; the protocol's caution about a saving of training time, turned round. Check: the k = 20 cells with a longer schedule or a higher rate for training further (the harness's pilot tried other rates at k = 1 and 5 only).
- S3 (OCTA-500 and ROSE-1 superficial, k = 20): the NULL SET reads DOWN against scratch (-0.010 ± 0.003 and -0.012 ± 0.001). I had expected a null start to be harmless once 20 images are there. Hypothesis and check as S2. It matters for reading 'beats the null set' at k = 20: that distance is partly the null set's cost.
- S4 (ROSE-1 superficial): the start with the best row before any label (g1s_units_svc, 0.673) is the worst start at every k: -0.019, -0.020, -0.018 against scratch, and a point under random curves at k = 1 and 5. Hypotheses: the stricter label taught a rule of the picture that the graders do not follow and that 500 to 1,000 steps at 3e-4 do not unlearn (its centre-line scores after real labels are lower too: clDice 0.629 against 0.649 from scratch at k = 5); or it is this ONE training (g1s_units_svc has no second). Check: a second training of g1s_units_svc as a start; the same cells with a longer schedule; the thick and the thin part of the label scored apart.
- S5 (ROSE-1 deep; against my expectation that the project's deep sets would beat the earlier simulator clearly at k = 1 and 5): after ONE labelled image the earlier simulator's network goes from 0.157 to 0.648 ± 0.039, the project's from 0.582 and 0.538 to 0.612 ± 0.052 and 0.611 ± 0.025; at k = 5 the three are level (0.657 ± 0.024, 0.658 ± 0.033, 0.666 ± 0.032); at k = 20 g1_units_dvc is ahead of the earlier simulator in every draw (+0.026 ± 0.006, under its floor) and g1old_units_dvc is not (-0.007 ± 0.009). Hypothesis: the 40 points before any label are 'where the graders' ring is', and one labelled image teaches that to any network that knows bright curves. What it would mean: this test does not show a deep-slab simulator to be a better start than a superficial one. Check: cl-rec@1 and the marks inside the labelled zone of the same records (protocol 11, point 3b); more draws; a deep test with labels of the whole image.
- S6 (how thin a reading can be): OCTA-500, picture label minus lumen label, is one point of Dice at every k and reads at k = 1 only (-0.0107; -0.0098 at k = 5 is two ten-thousandths under the floor). The floor is doing its work (one training per start), and the answer to 'does the label rule of the start still matter' hangs on it. Check: the second saved training of each label as a start.
- S7 (not a surprise: a check that came out as it should): the 4 cells of the plan whose numbers were known beforehand came out to the last digit: the earlier simulator, draw 0, Giarratano k = 1 and 5 (0.786599, 0.829881) and OCTA-500 k = 1 and 5 (0.884991, 0.891600) are the harness's pilot records of 2 December, per image (largest difference of any score of any image: 0.0).

## Proposals (not run: the addendum has no such run)

- P1. Tell a SET from a TRAINING: run the same cells from the second saved training (seed 1) of each start that has one, and train a second g1s_units_svc. It decides S1, S4 and S6, costs about 45 trainings of half a minute per test, and needs a new addendum (rule 10: no start is exchanged under this one).
- P2. Ten draws on Giarratano at k = 1 and 5, as the protocol asks for a final comparison (end of 9.3): the gains over scratch there are as large as their spread, and one foveal draw carries them.
- P3. A longer schedule (or a higher rate) for training further at k = 20, and for g1s_units_svc at every k: is a start that ends below scratch slow, or wrong? (S2, S3, S4.)
- P4. The earlier simulator's pictures with stroke labels (the saved network `kreitnerstroke`) as a start on OCTA-500: it takes the label rule out of the comparison with the earlier simulator, which the lumen label does not beat here (the builder's proposal; I second it).
- P5. Before a deep-slab set is credited with anything on ROSE-1 deep: read cl-rec@1 and the marks in the zone of these records, and look for a deep test with whole-image labels (S5).
- P6. Confirm once on the test parts, with section 7 as it stands, the few things this form carries: the lumen label on OCTA-500 (over scratch at k = 1 and 5, over the null set at every k), sprouts on Giarratano (over the null set and the earlier simulator at k = 1 and 5), and g1s_units_svc under scratch on ROSE-1 superficial.

## Not done

- Nothing of the plan is missing: 180 of 180 trainings, 16 of 16 zero-shot readings.
- Not confirmed on any test part: this is the development form. No test part was opened, read, listed or scored; the folder restricted/_sheets/_test_part_do_not_open was not opened or listed.
- Not in the plan, and not run: k = 2 and 10; more than three draws; a second training of any start; another rate or schedule for training further; the full-resolution network; `kreitnerstroke` as a start. Each is a proposal above where a number invites it.
- No weight was deleted, because none was written: a network trained further on real images lives in the memory of its process (`fine_tuned_weights_kept: false` in every record; the harness writes a weight file only when asked, train.py line 290, and the development form does not ask).
- No significance test: the readings are the addendum's fixed rule on three per-draw differences (a cell without any difference passes 'one sign, mean above spread' in 21 of 100 cases; a pair is carried by chance in about 6 of 100).
- I did not check the grader stage's tables, the note that the renderer was fitted on the ROSE-1 train folder and Giarratano regions 1 to 30, or the coordinator's numbers for the deep starts: passed on as I got them, unverified.
- Per-image counts (on how many validation images one start is ahead of another) are in the records and were not tabled: the addendum reads paired differences of means and nothing else.
- I did not run the builder's planted tests again: the queue checks by SHA-256 that every section of them ran on the code as it is, and it started on that. What I added to the builder's evidence is the second computation of the tables, the check of every record's images, and the comparison of the four known cells with the harness's pilot records.

## What stands beside every number

- Small validation parts: 9 regions (of 4 scans), 10 eyes, 5 images, 5 images. A score is a mean over that few pictures.
- Three draws show a direction, not a size; at k = 20 the draws share most of their images, so their spread is mostly the seed's.
- One training per start (seed 0 of each set). The floors (0.010 Dice, 0.030 cl-F1@3, 0.066 for g1_units_dvc) stand in for what a second training would change; they decide several cells here.
- ‡ ROSE-1 and Giarratano validation parts are not clean for the pictures of the project's sets (transfer/verify.md, section 6, point 4; passed on unverified).
- The starts were chosen from zero-shot tables of development parts that contain these validation parts; the learning rate for training further was chosen on the Giarratano and OCTA-500 validation parts with the earlier simulator's network (draw 0, k = 1 and 5): on those cells the earlier simulator has the rate that suited it.
- One small U-Net, 500 to 1,000 steps, one rate for training further: the size of a gain, and perhaps the sign of a small one at k = 20, is tied to these.
- A label is its graders' policy; a start whose label follows another policy has to unlearn it, and this test counts that against it.

## Charts

One chart per test (numbers only; no picture of any data set), three panels: the saved network of every start before any real label (a scale of its own); the score of every start with k real labels (dots: the three draws; line: their mean); the paired difference to scratch, which is the number that is read (filled mean: the cell reads up or down by the rule; hollow: nothing; grey band: the floor).

- `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_dev/sheets/fewdev_giarratano.png`
- `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_dev/sheets/fewdev_octa500_3m.png`
- `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_dev/sheets/fewdev_rose1_dvc.png`
- `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_dev/sheets/fewdev_rose1_svc.png`

