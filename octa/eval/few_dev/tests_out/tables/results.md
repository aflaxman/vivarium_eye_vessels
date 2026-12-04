# The few-label test in its development form: tables

Written 2026-12-04 02:20:24 UTC by `code/fd_tables.py` from the records in `runs/` that carry the SHA-256 of the addendum (`65030570f0ee3d984238a809686da9dc40ecf3ad7ca18a2499f57d1a7a758fad`): 48 of 49 jobs of the plan have a record.

Development form: k real labelled images of the real TRAINING part, scored on the real VALIDATION part alone. No test image was opened. A table per test; there is no number across tests. How a cell is read is fixed in `addendum.md` and computed here, not chosen: **up / down** = the three per-draw differences have one sign, their mean is above their spread and not under the floor, and all of that holds with the wider threshold grid too; **nothing** = anything less. With three draws a cell passes the first two conditions by chance about once in 5 cells when there is no difference at all (addendum), so a single cell is weak: read what is CARRIED over two or more k. A gain over scratch of a point or two at equal steps is partly a saving of training time (protocol, end of section 7).

Records in `runs/` that are NOT used:

- fewdev__hand__unet__k1__d0__A_under_other_rules.json: made under another addendum (000000000000)
- fewdev__hand__unet__k20__d2__B_other_draw: its training images are not the draw the addendum lists
- fewdev__hand__unet__k20__d2__B_scored_elsewhere: its scored images are not the validation part the addendum names

## hand

Scored on the 2 validation images (v1 to v2); Dice, mean over those images. Three draws of the k training images (k = 1, k = 5, k = 20); the same draw and the same seed for every start. Marks: * n = the threshold sits at an end of the grid in n draws; ^c n = n runs of the cell have a network with a ceiling; ^0 n = n runs mark nothing on a validation picture.

**Networks whose output has a ceiling, and runs that mark nothing on a validation picture** (a network with a ceiling has one operating point; its score stands as measured, addendum rule 5; the cells of these runs are marked ^c and ^0):

- CEILING: D, k = 1, draw 2: highest output 0.750000 on 5.000% of the pixels

**1. Dice of every start** (mean ± SD over the draws; in brackets draw 0 / 1 / 2; * a threshold at an end of the harness's grid in that many draws)

| start | before any real label (its threshold) | k = 1 | k = 5 | k = 20 |
|---|---|---|---|---|
| from scratch | - | 0.710 ± 0.010 (0.700 / 0.720 / 0.710) | 0.800 ± 0.000 (0.800 / 0.800 / 0.800) | 0.860 ± 0.010 (0.850 / 0.860 / 0.870) |
| `A` | 0.600 (0.5) | 0.760 ± 0.010 (0.750 / 0.760 / 0.770) | 0.804 ± 0.001 (0.803 / 0.805 / 0.804) | 0.897 ± 0.038 (0.880 / 0.870 / 0.940) |
| `B` | 0.600 (0.5) | 0.717 ± 0.012 (0.710 / 0.710 / 0.730) *3 | 0.740 ± 0.040 (0.780 / 0.740 / 0.700) | 0.865 ± 0.007 (0.860 / 0.870) [2 draws only] |
| `C` | 0.600 (0.5) | 0.750 ± 0.010 (0.740 / 0.750 / 0.760) | 0.840 ± 0.010 (0.830 / 0.840 / 0.850) | 0.910 ± 0.010 (0.900 / 0.910 / 0.920) |
| `D` | 0.600 (0.5) | 0.810 ± 0.010 (0.800 / 0.820 / 0.810) ^c1 | 0.860 ± 0.010 (0.850 / 0.860 / 0.870) | 0.910 ± 0.010 (0.900 / 0.910 / 0.920) |

**2. Pre-trained minus from scratch, on the same draw** (Dice; floor 0.010)

| a minus b | k = 1: mean ± SD (draw 0 / 1 / 2) → reading | k = 5: mean ± SD (draw 0 / 1 / 2) → reading | k = 20: mean ± SD (draw 0 / 1 / 2) → reading | over k |
|---|---|---|---|---|
| `A` minus from scratch | +0.050 ± 0.010 (+0.050 / +0.040 / +0.060) → **up** | +0.004 ± 0.001 (+0.003 / +0.005 / +0.004) → **nothing** (the mean is under the floor of 0.010) | +0.037 ± 0.031 (+0.030 / +0.010 / +0.070) → **up** | carried, up |
| `B` minus from scratch | +0.007 ± 0.015 (+0.010 / -0.010 / +0.020) → **nothing** (the draws do not agree in sign) | -0.060 ± 0.040 (-0.020 / -0.060 / -0.100) → **down** | +0.010 ± 0.000 (+0.010 / +0.010) → **incomplete** (2 of 3 draws) | at one k only |
| `C` minus from scratch | +0.040 ± 0.010 (+0.040 / +0.030 / +0.050) → **up** | +0.040 ± 0.010 (+0.030 / +0.040 / +0.050) → **nothing** (it does not hold with the wider grid) | +0.050 ± 0.000 (+0.050 / +0.050 / +0.050) → **up** | carried, up |
| `D` minus from scratch | +0.100 ± 0.000 (+0.100 / +0.100 / +0.100) → **up** ^c1 | +0.060 ± 0.010 (+0.050 / +0.060 / +0.070) → **up** | +0.050 ± 0.000 (+0.050 / +0.050 / +0.050) → **up** | carried, up |

Better use of labels, or a saving of training time (protocol, end of section 7; the rule of the addendum):

- `A`: speaks for better use of labels: the gain remains at k = 20 and the gain is well above a point or two at k = [1]
- `B`: no more than a saving of training time can be read (no gain that remains at the largest k, none above 0.040)
- `C`: speaks for better use of labels: the gain remains at k = 20 and the gain is well above a point or two at k = [1, 20]
- `D`: speaks for better use of labels: the gain remains at k = 20 and the gain is well above a point or two at k = [5, 1, 20]

**3. One pre-trained start minus another, on the same draw** (Dice)

| a minus b | k = 1: mean ± SD (draw 0 / 1 / 2) → reading | k = 5: mean ± SD (draw 0 / 1 / 2) → reading | k = 20: mean ± SD (draw 0 / 1 / 2) → reading | over k |
|---|---|---|---|---|
| `B` minus `A` | -0.043 ± 0.006 (-0.040 / -0.050 / -0.040) → **down** | -0.064 ± 0.041 (-0.023 / -0.065 / -0.104) → **down** | -0.010 ± 0.014 (-0.020 / +0.000) → **incomplete** (2 of 3 draws) | carried, down |
| `C` minus `A` [not read] | -0.010 ± 0.000 (-0.010 / -0.010 / -0.010) → **not read** (the addendum takes this pair out of the reading) | +0.036 ± 0.010 (+0.027 / +0.035 / +0.046) → **not read** (the addendum takes this pair out of the reading) | +0.013 ± 0.031 (+0.020 / +0.040 / -0.020) → **not read** (the addendum takes this pair out of the reading) | not read |
| `D` minus `A` | +0.050 ± 0.010 (+0.050 / +0.060 / +0.040) → **up** ^c1 | +0.056 ± 0.010 (+0.047 / +0.055 / +0.066) → **up** | +0.013 ± 0.031 (+0.020 / +0.040 / -0.020) → **nothing** (the draws do not agree in sign) | carried, up |
| `C` minus `B` | +0.033 ± 0.006 (+0.030 / +0.040 / +0.030) → **up** | +0.100 ± 0.050 (+0.050 / +0.100 / +0.150) → **up** | +0.040 ± 0.000 (+0.040 / +0.040) → **incomplete** (2 of 3 draws) | carried, up |
| `D` minus `B` | +0.093 ± 0.015 (+0.090 / +0.110 / +0.080) → **up** ^c1 | +0.120 ± 0.050 (+0.070 / +0.120 / +0.170) → **up** | +0.040 ± 0.000 (+0.040 / +0.040) → **incomplete** (2 of 3 draws) | carried, up |
| `D` minus `C` | +0.060 ± 0.010 (+0.060 / +0.070 / +0.050) → **up** ^c1 | +0.020 ± 0.000 (+0.020 / +0.020 / +0.020) → **up** | +0.000 ± 0.000 (+0.000 / +0.000 / +0.000) → **nothing** (the draws do not agree in sign) | carried, up |

**4. The same with the wider threshold grid** (0.002 to 0.998, the threshold still from the k images; Dice; mean ± SD over the draws)

| | k = 1 | k = 5 | k = 20 |
|---|---|---|---|
| from scratch | 0.710 ± 0.010 | 0.800 ± 0.000 | 0.860 ± 0.010 |
| `A` | 0.760 ± 0.010 | 0.804 ± 0.001 | 0.897 ± 0.038 |
| `B` | 0.717 ± 0.012 | 0.740 ± 0.040 | 0.865 ± 0.007 |
| `C` | 0.750 ± 0.010 | 0.823 ± 0.031 | 0.910 ± 0.010 |
| `D` | 0.810 ± 0.010 | 0.860 ± 0.010 | 0.910 ± 0.010 |
| `A` minus from scratch | +0.050 ± 0.010 (+0.050 / +0.040 / +0.060) | +0.004 ± 0.001 (+0.003 / +0.005 / +0.004) | +0.037 ± 0.031 (+0.030 / +0.010 / +0.070) |
| `B` minus from scratch | +0.007 ± 0.015 (+0.010 / -0.010 / +0.020) | -0.060 ± 0.040 (-0.020 / -0.060 / -0.100) | +0.010 ± 0.000 (+0.010 / +0.010) |
| `C` minus from scratch | +0.040 ± 0.010 (+0.040 / +0.030 / +0.050) | +0.023 ± 0.031 (+0.030 / -0.010 / +0.050) | +0.050 ± 0.000 (+0.050 / +0.050 / +0.050) |
| `D` minus from scratch | +0.100 ± 0.000 (+0.100 / +0.100 / +0.100) | +0.060 ± 0.010 (+0.050 / +0.060 / +0.070) | +0.050 ± 0.000 (+0.050 / +0.050 / +0.050) |
| `B` minus `A` | -0.043 ± 0.006 (-0.040 / -0.050 / -0.040) | -0.064 ± 0.041 (-0.023 / -0.065 / -0.104) | -0.010 ± 0.014 (-0.020 / +0.000) |
| `C` minus `A` | -0.010 ± 0.000 (-0.010 / -0.010 / -0.010) | +0.019 ± 0.031 (+0.027 / -0.015 / +0.046) | +0.013 ± 0.031 (+0.020 / +0.040 / -0.020) |
| `D` minus `A` | +0.050 ± 0.010 (+0.050 / +0.060 / +0.040) | +0.056 ± 0.010 (+0.047 / +0.055 / +0.066) | +0.013 ± 0.031 (+0.020 / +0.040 / -0.020) |
| `C` minus `B` | +0.033 ± 0.006 (+0.030 / +0.040 / +0.030) | +0.083 ± 0.058 (+0.050 / +0.050 / +0.150) | +0.040 ± 0.000 (+0.040 / +0.040) |
| `D` minus `B` | +0.093 ± 0.015 (+0.090 / +0.110 / +0.080) | +0.120 ± 0.050 (+0.070 / +0.120 / +0.170) | +0.040 ± 0.000 (+0.040 / +0.040) |
| `D` minus `C` | +0.060 ± 0.010 (+0.060 / +0.070 / +0.050) | +0.037 ± 0.029 (+0.020 / +0.070 / +0.020) | +0.000 ± 0.000 (+0.000 / +0.000 / +0.000) |

**5. Beside the score** (means over the draws; thresholds per draw; the output check: highest output of the network on the validation pictures and the share of pixels that have it)

| start | k | thresholds (harness grid; wider grid) | clDice | cl-F1@1 | marked | labelled | highest output per draw | share of pixels at it | after k labels minus before any |
|---|---|---|---|---|---|---|---|---|---|
| from scratch | 1 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.500 | 0.500 | 0.100 | 0.100 | 0.9900 / 0.9900 / 0.9900 | 1.0e-06 / 1.0e-06 / 1.0e-06 | - |
| from scratch | 5 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.500 | 0.500 | 0.100 | 0.100 | 0.9900 / 0.9900 / 0.9900 | 1.0e-06 / 1.0e-06 / 1.0e-06 | - |
| from scratch | 20 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.500 | 0.500 | 0.100 | 0.100 | 0.9900 / 0.9900 / 0.9900 | 1.0e-06 / 1.0e-06 / 1.0e-06 | - |
| `A` | 0 | 0.5 | - | - | - | - | 0.9900 | 1.0e-06 | |
| `A` | 1 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.500 | 0.500 | 0.100 | 0.100 | 0.9900 / 0.9900 / 0.9900 | 1.0e-06 / 1.0e-06 / 1.0e-06 | +0.160 |
| `A` | 5 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.500 | 0.500 | 0.100 | 0.100 | 0.9900 / 0.9900 / 0.9900 | 1.0e-06 / 1.0e-06 / 1.0e-06 | +0.204 |
| `A` | 20 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.500 | 0.500 | 0.100 | 0.100 | 0.9900 / 0.9900 / 0.9900 | 1.0e-06 / 1.0e-06 / 1.0e-06 | +0.297 |
| `B` | 0 | 0.5 | - | - | - | - | 0.9900 | 1.0e-06 | |
| `B` | 1 | 0.95 / 0.95 / 0.95; 0.95 / 0.95 / 0.95 | 0.500 | 0.500 | 0.100 | 0.100 | 0.9900 / 0.9900 / 0.9900 | 1.0e-06 / 1.0e-06 / 1.0e-06 | +0.117 |
| `B` | 5 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.500 | 0.500 | 0.100 | 0.100 | 0.9900 / 0.9900 / 0.9900 | 1.0e-06 / 1.0e-06 / 1.0e-06 | +0.140 |
| `B` | 20 | 0.5 / 0.5; 0.5 / 0.5 | 0.500 | 0.500 | 0.100 | 0.100 | 0.9900 / 0.9900 | 1.0e-06 / 1.0e-06 | +0.265 |
| `C` | 0 | 0.5 | - | - | - | - | 0.9900 | 1.0e-06 | |
| `C` | 1 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.500 | 0.500 | 0.100 | 0.100 | 0.9900 / 0.9900 / 0.9900 | 1.0e-06 / 1.0e-06 / 1.0e-06 | +0.150 |
| `C` | 5 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.500 | 0.500 | 0.100 | 0.100 | 0.9900 / 0.9900 / 0.9900 | 1.0e-06 / 1.0e-06 / 1.0e-06 | +0.240 |
| `C` | 20 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.500 | 0.500 | 0.100 | 0.100 | 0.9900 / 0.9900 / 0.9900 | 1.0e-06 / 1.0e-06 / 1.0e-06 | +0.310 |
| `D` | 0 | 0.5 | - | - | - | - | 0.9900 | 1.0e-06 | |
| `D` | 1 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.500 | 0.500 | 0.100 | 0.100 | 0.9900 / 0.9900 / 0.7500 | 1.0e-06 / 1.0e-06 / 5.0e-02 CEILING in 1 | +0.210 |
| `D` | 5 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.500 | 0.500 | 0.100 | 0.100 | 0.9900 / 0.9900 / 0.9900 | 1.0e-06 / 1.0e-06 / 1.0e-06 | +0.260 |
| `D` | 20 | 0.5 / 0.5 / 0.5; 0.5 / 0.5 / 0.5 | 0.500 | 0.500 | 0.100 | 0.100 | 0.9900 / 0.9900 / 0.9900 | 1.0e-06 / 1.0e-06 / 1.0e-06 | +0.310 |
