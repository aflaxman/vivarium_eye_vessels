# Two draws of one simulated set as starts: the tables

Written 2026-12-04 15:42:54 UTC by `code/dr_tables.py` from the records in `runs/`; addendum SHA-256 `a1f381caf6b2a68a956889b0ffd339c536c01fb4ca31c0e5db9772c6551881f0`. 162 of 162 trainings have a record; 8 of 8 readings with no label. OCTA-500 3 mm, large vessels, Dice on the ten validation eyes 10441 to 10450 (a provisional copy; about a fifth of its eyes are diseased). No test part was opened. Every word below is the rule of the addendum, section 4; nothing was chosen afterwards. A point is 0.01 of Dice; the floor is the first test's, 0.010.

Blocks: a5 30 of 30; a1 30 of 30; a20 30 of 30; b5 12 of 12; b1 12 of 12; b20 12 of 12; c5 12 of 12; c1 12 of 12; c20 12 of 12.

## 1. The reading: null minus U, beside what two trainings of one draw lie apart

| k | rate | D = null minus U (mean over trainings and over the three draws of the labelled images) | per draw of the labelled images | SD | D without one validation image | W: the largest difference between two trainings of one draw | floor | the word | marks | D on the wider grid (word) |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 (no label) | - | +0.0041 | - | - | +0.0036 to +0.0045 | 0.0034 | 0.010 | no word: no draws of labelled images (larger than W_0: yes; at or above the floor: no) | | reading 2 of the tree experiment: +0.0034 |
| 1 | 0.002 | **-0.0010** (3 trainings each) | -0.0007, -0.0034, +0.0011 | 0.0023 | -0.0013 to -0.0006 | 0.0037 (null_s0 minus null_s1) | 0.010 | **no difference that can be read**: the three draws of the labelled images do not agree in sign |  | -0.0010 (no difference that can be read) |
| 1 | 0.0003 | **-0.0016** (3 trainings each) | -0.0018, -0.0033, +0.0002 | 0.0017 | -0.0019 to -0.0014 | 0.0051 (U_s0 minus U_s2) | 0.010 | **no difference that can be read**: the three draws of the labelled images do not agree in sign |  | -0.0016 (no difference that can be read) |
| 5 | 0.002 | **+0.0005** (3 trainings each) | +0.0008, +0.0002, +0.0005 | 0.0003 | +0.0000 to +0.0008 | 0.0032 (null_s0 minus null_s1) | 0.010 | **no difference that can be read**: the difference is not larger than the largest difference between two trainings of one draw |  | +0.0005 (no difference that can be read) |
| 5 | 0.0003 | **-0.0004** (3 trainings each) | +0.0002, -0.0001, -0.0013 | 0.0008 | -0.0010 to +0.0000 | 0.0037 (null_s0 minus null_s1) | 0.010 | **no difference that can be read**: the three draws of the labelled images do not agree in sign |  | -0.0004 (no difference that can be read) |
| 20 | 0.002 | **-0.0002** (3 trainings each) | +0.0002, -0.0009, +0.0001 | 0.0006 | -0.0005 to -0.0000 | 0.0038 (null_s0 minus null_s2) | 0.010 | **no difference that can be read**: the three draws of the labelled images do not agree in sign |  | -0.0002 (no difference that can be read) |
| 20 | 0.0003 | **+0.0002** (3 trainings each) | +0.0011, -0.0004, -0.0002 | 0.0008 | -0.0004 to +0.0006 | 0.0035 (U_s0 minus U_s2) | 0.010 | **no difference that can be read**: the three draws of the labelled images do not agree in sign |  | +0.0002 (no difference that can be read) |

| k | after k labels, both rates |
|---|---|
| 1 | **no difference that can be read after 1 label** |
| 5 | **no difference that can be read after 5 labels** |
| 20 | **no difference that can be read after 20 labels** |

W of all ten validation images is used for the marks. Where three trainings of each set count, the same numbers with s0 and s1 alone (a description):

| k | rate | D with s0 and s1 alone | per draw | W | word |
|---|---|---|---|---|---|
| 1 | 0.002 | -0.0011 | +0.0009, -0.0048, +0.0005 | 0.0037 | no difference that can be read |
| 1 | 0.0003 | -0.0006 | -0.0002, -0.0020, +0.0004 | 0.0030 | no difference that can be read |
| 5 | 0.002 | +0.0007 | +0.0013, +0.0007, -0.0001 | 0.0032 | no difference that can be read |
| 5 | 0.0003 | +0.0005 | +0.0002, +0.0010, +0.0001 | 0.0037 | no difference that can be read |
| 20 | 0.002 | -0.0009 | -0.0008, -0.0023, +0.0005 | 0.0026 | no difference that can be read |
| 20 | 0.0003 | +0.0007 | +0.0013, +0.0006, +0.0003 | 0.0035 | no difference that can be read |

## 2. With no label (block z; a description, no word)

| start | threshold of its record | Dice (this experiment's reading; it is its record's number) | largest difference to its record | reading 2 of the tree experiment (threshold from the 140 real training images; from its records) |
|---|---|---|---|---|
| `U_s0` | 0.1 | 0.8663 | 0.0e+00 | 0.8712 at 0.4 |
| `U_s1` | 0.1 | 0.8664 | 0.0e+00 | 0.8680 at 0.3 |
| `U_s2` | 0.15 | 0.8697 | 0.0e+00 | 0.8713 at 0.45 |
| `null_s0` | 0.2 | 0.8714 | 0.0e+00 | 0.8730 at 0.5 |
| `null_s1` | 0.2 | 0.8715 | 0.0e+00 | 0.8739 at 0.5 |
| `null_s2` | 0.25 | 0.8719 | 0.0e+00 | 0.8739 at 0.5 |
| `earlier_s0` | 0.5 | 0.8737 | 0.0e+00 | 0.8737 at 0.5 |
| `earlier_s1` | 0.5 | 0.8764 | 0.0e+00 | 0.8764 at 0.5 |

Means: U 0.8675, null 0.8716, earlier 0.8750. D_0 = null minus U = +0.0041; every single difference: null_s0 minus U_s0 +0.0051; null_s0 minus U_s1 +0.0050; null_s0 minus U_s2 +0.0016; null_s1 minus U_s0 +0.0052; null_s1 minus U_s1 +0.0051; null_s1 minus U_s2 +0.0017; null_s2 minus U_s0 +0.0056; null_s2 minus U_s1 +0.0054; null_s2 minus U_s2 +0.0021. Without one validation image: +0.0036 to +0.0045. W_0 = 0.0034 (U_s0 minus U_s1 -0.0001; U_s0 minus U_s2 -0.0034; U_s1 minus U_s2 -0.0033; null_s0 minus null_s1 -0.0001; null_s0 minus null_s2 -0.0005; null_s1 minus null_s2 -0.0004). Earlier minus U +0.0076 (without one image +0.0068 to +0.0086), earlier minus null +0.0035 (+0.0026 to +0.0043); the two trainings of the earlier set lie -0.0026 apart. Reading 2: U 0.8701, null 0.8736, earlier 0.8750.

## 3. k = 1

### k = 1, every arm at 0.002

| arm | Dice, draw 0 | draw 1 | draw 2 | mean | thresholds | on the wider grid | minus scratch: mean (SD; per draw) | without one validation image | the first test's rule |
|---|---|---|---|---|---|---|---|---|---|
| `scratch` | 0.8787 | 0.8606 | 0.8627 | 0.8673 | 0.5, 0.5, 0.5 | 0.8787, 0.8606, 0.8627 | - | - | - |
| `U_s0` | 0.8942 | 0.8976 | 0.9006 | 0.8974 | 0.3, 0.35, 0.4 | 0.8942, 0.8976, 0.9006 | +0.0301 (0.0126; +0.0155, +0.0369, +0.0379) | +0.0284 to +0.0307 | up |
| `U_s1` | 0.8973 | 0.8988 | 0.8997 | 0.8986 | 0.3, 0.45, 0.5 | 0.8973, 0.8988, 0.8997 | +0.0313 (0.0110; +0.0186, +0.0382, +0.0370) | +0.0296 to +0.0321 | up |
| `U_s2` | 0.8995 | 0.8959 | 0.9017 | 0.8990 | 0.35, 0.4, 0.25 | 0.8995, 0.8959, 0.9017 | +0.0317 (0.0096; +0.0208, +0.0353, +0.0390) | +0.0300 to +0.0324 | up |
| `null_s0` | 0.8932 | 0.8929 | 0.8991 | 0.8951 | 0.3, 0.45, 0.35 | 0.8932, 0.8929, 0.8991 | +0.0277 (0.0116; +0.0146, +0.0323, +0.0364) | +0.0261 to +0.0283 | up |
| `null_s1` | 0.9000 | 0.8939 | 0.9022 | 0.8987 | 0.3, 0.35, 0.3 | 0.9000, 0.8939, 0.9022 | +0.0314 (0.0092; +0.0214, +0.0333, +0.0396) | +0.0299 to +0.0321 | up |
| `null_s2` | 0.8956 | 0.8954 | 0.9040 | 0.8983 | 0.45, 0.45, 0.3 | 0.8956, 0.8954, 0.9040 | +0.0310 (0.0126; +0.0169, +0.0347, +0.0414) | +0.0288 to +0.0315 | up |
| `earlier_s0` | 0.8959 | 0.8907 | 0.8984 | 0.8950 | 0.35, 0.4, 0.45 | 0.8959, 0.8907, 0.8984 | +0.0277 (0.0095; +0.0173, +0.0301, +0.0358) | +0.0260 to +0.0282 | up |
| `earlier_s1` | 0.8979 | 0.8947 | 0.9008 | 0.8978 | 0.25, 0.45, 0.4 | 0.8979, 0.8947, 0.9008 | +0.0305 (0.0099; +0.0193, +0.0341, +0.0381) | +0.0289 to +0.0311 | up |

**Null minus U: -0.0010** (per draw of the labelled images -0.0007, -0.0034, +0.0011; SD 0.0023; without one validation image -0.0013 to -0.0006; 3 trainings of each set). W = 0.0037. **no difference that can be read** (the three draws of the labelled images do not agree in sign).

Every single value (a training of null minus a training of U; mean over the three draws of the labelled images, and the three):

| | minus `U_s0` | minus `U_s1` | minus `U_s2` |
|---|---|---|---|
| `null_s0` | -0.0024 (-0.0009, -0.0047, -0.0015) | -0.0035 (-0.0040, -0.0059, -0.0006) | -0.0039 (-0.0063, -0.0030, -0.0026) |
| `null_s1` | +0.0013 (+0.0059, -0.0037, +0.0017) | +0.0001 (+0.0028, -0.0049, +0.0025) | -0.0003 (+0.0006, -0.0020, +0.0006) |
| `null_s2` | +0.0009 (+0.0014, -0.0022, +0.0035) | -0.0003 (-0.0017, -0.0035, +0.0043) | -0.0007 (-0.0039, -0.0005, +0.0024) |

What the trainings of one draw lie apart: U_s0 minus U_s1 -0.0012 (-0.0031, -0.0013, +0.0009); U_s0 minus U_s2 -0.0016 (-0.0053, +0.0017, -0.0011); U_s1 minus U_s2 -0.0004 (-0.0022, +0.0029, -0.0020); null_s0 minus null_s1 -0.0037 (-0.0068, -0.0010, -0.0032); null_s0 minus null_s2 -0.0033 (-0.0023, -0.0025, -0.0050); null_s1 minus null_s2 +0.0004 (+0.0045, -0.0015, -0.0018).

Each set against scratch at this rate: **U** gain +0.0310 (+0.0183, +0.0368, +0.0380), reading: up (U_s0 up, U_s1 up, U_s2 up); **null** gain +0.0301 (+0.0176, +0.0334, +0.0391), reading: up (null_s0 up, null_s1 up, null_s2 up); **earlier** gain +0.0291 (+0.0183, +0.0321, +0.0369), reading: up (earlier_s0 up, earlier_s1 up). The reading against scratch is the same word for U and for null.

The earlier set (other eyes; a description): earlier minus U -0.0019 (-0.0000, -0.0047, -0.0010; without one validation image -0.0023 to -0.0017); earlier minus null -0.0009 (+0.0007, -0.0013, -0.0022; -0.0011 to -0.0007); its two trainings: -0.0028 (-0.0020, -0.0040, -0.0024).

Descriptions (addendum 4.7; none makes a word): seed by seed null_s0 minus U_s0 -0.0024 (-0.0009, -0.0047, -0.0015); null_s1 minus U_s1 +0.0001 (+0.0028, -0.0049, +0.0025); null_s2 minus U_s2 -0.0007 (-0.0039, -0.0005, +0.0024); their mean -0.0010. Share of the difference with no label that is left: -0.24. Welch test of the per-training means: t = -0.78, 2.7 degrees of freedom, two-sided p = 0.497. Rough count of draws per set for a difference of 0.010: 1.

### k = 1, every arm at 0.0003

| arm | Dice, draw 0 | draw 1 | draw 2 | mean | thresholds | on the wider grid | minus scratch: mean (SD; per draw) | without one validation image | the first test's rule |
|---|---|---|---|---|---|---|---|---|---|
| `scratch` CEILING | 0.8535 | 0.8412 | 0.8574 | 0.8507 | 0.45, 0.5, 0.55 | 0.8535, 0.8412, 0.8574 | - | - | - |
| `U_s0` | 0.8912 | 0.8945 | 0.8929 | 0.8928 | 0.4, 0.4, 0.15 | 0.8912, 0.8945, 0.8929 | +0.0421 (0.0097; +0.0377, +0.0532, +0.0355) | +0.0390 to +0.0438 | up |
| `U_s1` | 0.8963 | 0.8952 | 0.8960 | 0.8958 | 0.4, 0.4, 0.2 | 0.8963, 0.8952, 0.8960 | +0.0451 (0.0079; +0.0428, +0.0539, +0.0387) | +0.0421 to +0.0461 | up |
| `U_s2` | 0.8973 | 0.8978 | 0.8986 | 0.8979 | 0.4, 0.4, 0.15 | 0.8973, 0.8978, 0.8986 | +0.0472 (0.0082; +0.0438, +0.0566, +0.0412) | +0.0442 to +0.0488 | up |
| `null_s0` | 0.8906 | 0.8919 | 0.8944 | 0.8923 | 0.4, 0.4, 0.25 | 0.8906, 0.8919, 0.8944 | +0.0416 (0.0079; +0.0371, +0.0507, +0.0370) | +0.0386 to +0.0434 | up |
| `null_s1` | 0.8966 | 0.8938 | 0.8953 | 0.8952 | 0.3, 0.4, 0.2 | 0.8966, 0.8938, 0.8953 | +0.0445 (0.0074; +0.0431, +0.0526, +0.0379) | +0.0416 to +0.0455 | up |
| `null_s2` | 0.8924 | 0.8919 | 0.8983 | 0.8942 | 0.35, 0.3, 0.2 | 0.8924, 0.8919, 0.8983 | +0.0435 (0.0063; +0.0389, +0.0506, +0.0409) | +0.0403 to +0.0450 | up |
| `earlier_s0` | 0.8920 | 0.8910 | 0.8939 | 0.8923 | 0.45, 0.5, 0.25 | 0.8920, 0.8910, 0.8939 | +0.0416 (0.0071; +0.0385, +0.0497, +0.0366) | +0.0383 to +0.0436 | up |
| `earlier_s1` | 0.8936 | 0.8918 | 0.8959 | 0.8938 | 0.35, 0.5, 0.3 | 0.8936, 0.8918, 0.8959 | +0.0430 (0.0066; +0.0401, +0.0506, +0.0385) | +0.0399 to +0.0445 | up |

**Null minus U: -0.0016** (per draw of the labelled images -0.0018, -0.0033, +0.0002; SD 0.0017; without one validation image -0.0019 to -0.0014; 3 trainings of each set). W = 0.0051. **no difference that can be read** (the three draws of the labelled images do not agree in sign).

Every single value (a training of null minus a training of U; mean over the three draws of the labelled images, and the three):

| | minus `U_s0` | minus `U_s1` | minus `U_s2` |
|---|---|---|---|
| `null_s0` | -0.0005 (-0.0006, -0.0026, +0.0015) | -0.0035 (-0.0057, -0.0032, -0.0016) | -0.0056 (-0.0067, -0.0059, -0.0042) |
| `null_s1` | +0.0024 (+0.0054, -0.0007, +0.0024) | -0.0006 (+0.0002, -0.0014, -0.0007) | -0.0027 (-0.0007, -0.0040, -0.0033) |
| `null_s2` | +0.0013 (+0.0012, -0.0026, +0.0054) | -0.0017 (-0.0040, -0.0033, +0.0023) | -0.0037 (-0.0049, -0.0060, -0.0003) |

What the trainings of one draw lie apart: U_s0 minus U_s1 -0.0030 (-0.0052, -0.0007, -0.0031); U_s0 minus U_s2 -0.0051 (-0.0061, -0.0033, -0.0057); U_s1 minus U_s2 -0.0021 (-0.0010, -0.0026, -0.0026); null_s0 minus null_s1 -0.0029 (-0.0060, -0.0019, -0.0009); null_s0 minus null_s2 -0.0019 (-0.0018, +0.0001, -0.0039); null_s1 minus null_s2 +0.0010 (+0.0042, +0.0019, -0.0030).

Each set against scratch at this rate: **U** gain +0.0448 (+0.0414, +0.0546, +0.0385), reading: up (U_s0 up, U_s1 up, U_s2 up); **null** gain +0.0432 (+0.0397, +0.0513, +0.0386), reading: up (null_s0 up, null_s1 up, null_s2 up); **earlier** gain +0.0423 (+0.0393, +0.0501, +0.0375), reading: up (earlier_s0 up, earlier_s1 up). The reading against scratch is the same word for U and for null.

The earlier set (other eyes; a description): earlier minus U -0.0025 (-0.0022, -0.0044, -0.0009; without one validation image -0.0029 to -0.0020); earlier minus null -0.0009 (-0.0004, -0.0012, -0.0011; -0.0011 to -0.0005); its two trainings: -0.0015 (-0.0016, -0.0008, -0.0019).

Descriptions (addendum 4.7; none makes a word): seed by seed null_s0 minus U_s0 -0.0005 (-0.0006, -0.0026, +0.0015); null_s1 minus U_s1 -0.0006 (+0.0002, -0.0014, -0.0007); null_s2 minus U_s2 -0.0037 (-0.0049, -0.0060, -0.0003); their mean -0.0016. Share of the difference with no label that is left: -0.40. Welch test of the per-training means: t = -0.96, 3.2 degrees of freedom, two-sided p = 0.404. Rough count of draws per set for a difference of 0.010: 1.

The yardstick (known before; the first test, every start at 0.0003): g1lumen_units_inner minus kreitner +0.0074; g1lumen_units_inner minus nullcurves +0.0221; g1lumen_units_inner minus g1_units_inner +0.0107; kreitner minus nullcurves +0.0147; g1_units_inner minus kreitner -0.0033.

## 4. k = 5

### k = 5, every arm at 0.002

| arm | Dice, draw 0 | draw 1 | draw 2 | mean | thresholds | on the wider grid | minus scratch: mean (SD; per draw) | without one validation image | the first test's rule |
|---|---|---|---|---|---|---|---|---|---|
| `scratch` | 0.8864 | 0.8780 | 0.8686 | 0.8777 | 0.5, 0.5, 0.5 | 0.8864, 0.8780, 0.8686 | - | - | - |
| `U_s0` | 0.9001 | 0.9011 | 0.8939 | 0.8984 | 0.45, 0.4, 0.3 | 0.9001, 0.9011, 0.8939 | +0.0207 (0.0061; +0.0137, +0.0231, +0.0252) | +0.0189 to +0.0221 | up |
| `U_s1` | 0.8993 | 0.9004 | 0.8958 | 0.8985 | 0.4, 0.3, 0.35 | 0.8993, 0.9004, 0.8958 | +0.0208 (0.0072; +0.0129, +0.0224, +0.0271) | +0.0196 to +0.0220 | up |
| `U_s2` | 0.9018 | 0.9020 | 0.8937 | 0.8992 | 0.4, 0.4, 0.4 | 0.9018, 0.9020, 0.8937 | +0.0215 (0.0053; +0.0154, +0.0239, +0.0251) | +0.0197 to +0.0231 | up |
| `null_s0` | 0.8999 | 0.9006 | 0.8921 | 0.8975 | 0.4, 0.45, 0.3 | 0.8999, 0.9006, 0.8921 | +0.0198 (0.0055; +0.0135, +0.0225, +0.0234) | +0.0185 to +0.0210 | up |
| `null_s1` | 0.9022 | 0.9025 | 0.8974 | 0.9007 | 0.35, 0.4, 0.35 | 0.9022, 0.9025, 0.8974 | +0.0230 (0.0066; +0.0158, +0.0244, +0.0287) | +0.0216 to +0.0244 | up |
| `null_s2` | 0.9017 | 0.9011 | 0.8955 | 0.8994 | 0.45, 0.5, 0.4 | 0.9017, 0.9011, 0.8955 | +0.0217 (0.0059; +0.0153, +0.0230, +0.0269) | +0.0197 to +0.0238 | up |
| `earlier_s0` | 0.9005 | 0.9028 | 0.8944 | 0.8992 | 0.4, 0.35, 0.3 | 0.9005, 0.9028, 0.8944 | +0.0215 (0.0064; +0.0141, +0.0247, +0.0257) | +0.0197 to +0.0227 | up |
| `earlier_s1` | 0.9014 | 0.9016 | 0.8961 | 0.8997 | 0.4, 0.45, 0.45 | 0.9014, 0.9016, 0.8961 | +0.0221 (0.0064; +0.0151, +0.0236, +0.0275) | +0.0203 to +0.0234 | up |

**Null minus U: +0.0005** (per draw of the labelled images +0.0008, +0.0002, +0.0005; SD 0.0003; without one validation image +0.0000 to +0.0008; 3 trainings of each set). W = 0.0032. **no difference that can be read** (the difference is not larger than the largest difference between two trainings of one draw).

Every single value (a training of null minus a training of U; mean over the three draws of the labelled images, and the three):

| | minus `U_s0` | minus `U_s1` | minus `U_s2` |
|---|---|---|---|
| `null_s0` | -0.0009 (-0.0002, -0.0005, -0.0018) | -0.0010 (+0.0006, +0.0001, -0.0037) | -0.0016 (-0.0019, -0.0014, -0.0016) |
| `null_s1` | +0.0023 (+0.0021, +0.0014, +0.0035) | +0.0022 (+0.0029, +0.0020, +0.0016) | +0.0015 (+0.0004, +0.0005, +0.0037) |
| `null_s2` | +0.0011 (+0.0015, -0.0000, +0.0016) | +0.0009 (+0.0023, +0.0006, -0.0002) | +0.0003 (-0.0002, -0.0009, +0.0018) |

What the trainings of one draw lie apart: U_s0 minus U_s1 -0.0001 (+0.0008, +0.0007, -0.0019); U_s0 minus U_s2 -0.0008 (-0.0017, -0.0009, +0.0002); U_s1 minus U_s2 -0.0006 (-0.0025, -0.0015, +0.0021); null_s0 minus null_s1 -0.0032 (-0.0023, -0.0019, -0.0053); null_s0 minus null_s2 -0.0019 (-0.0018, -0.0005, -0.0034); null_s1 minus null_s2 +0.0013 (+0.0006, +0.0014, +0.0018).

Each set against scratch at this rate: **U** gain +0.0210 (+0.0140, +0.0231, +0.0258), reading: up (U_s0 up, U_s1 up, U_s2 up); **null** gain +0.0215 (+0.0149, +0.0233, +0.0264), reading: up (null_s0 up, null_s1 up, null_s2 up); **earlier** gain +0.0218 (+0.0146, +0.0242, +0.0266), reading: up (earlier_s0 up, earlier_s1 up). The reading against scratch is the same word for U and for null.

The earlier set (other eyes; a description): earlier minus U +0.0008 (+0.0005, +0.0011, +0.0008; without one validation image +0.0005 to +0.0010); earlier minus null +0.0003 (-0.0003, +0.0009, +0.0003; -0.0001 to +0.0007); its two trainings: -0.0005 (-0.0009, +0.0011, -0.0018).

Descriptions (addendum 4.7; none makes a word): seed by seed null_s0 minus U_s0 -0.0009 (-0.0002, -0.0005, -0.0018); null_s1 minus U_s1 +0.0022 (+0.0029, +0.0020, +0.0016); null_s2 minus U_s2 +0.0003 (-0.0002, -0.0009, +0.0018); their mean +0.0005. Share of the difference with no label that is left: +0.13. Welch test of the per-training means: t = +0.55, 2.3 degrees of freedom, two-sided p = 0.629. Rough count of draws per set for a difference of 0.010: 1.

### k = 5, every arm at 0.0003

| arm | Dice, draw 0 | draw 1 | draw 2 | mean | thresholds | on the wider grid | minus scratch: mean (SD; per draw) | without one validation image | the first test's rule |
|---|---|---|---|---|---|---|---|---|---|
| `scratch` CEILING | 0.8637 | 0.8699 | 0.8660 | 0.8665 | 0.45, 0.5, 0.6 | 0.8637, 0.8699, 0.8660 | - | - | - |
| `U_s0` | 0.8944 | 0.8972 | 0.8885 | 0.8934 | 0.35, 0.4, 0.3 | 0.8944, 0.8972, 0.8885 | +0.0269 (0.0042; +0.0308, +0.0273, +0.0225) | +0.0227 to +0.0283 | up |
| `U_s1` | 0.8964 | 0.8962 | 0.8924 | 0.8950 | 0.25, 0.3, 0.25 | 0.8964, 0.8962, 0.8924 | +0.0285 (0.0037; +0.0328, +0.0263, +0.0263) | +0.0252 to +0.0296 | up |
| `U_s2` | 0.8981 | 0.8996 | 0.8929 | 0.8969 | 0.25, 0.45, 0.35 | 0.8981, 0.8996, 0.8929 | +0.0303 (0.0038; +0.0344, +0.0297, +0.0269) | +0.0264 to +0.0315 | up |
| `null_s0` | 0.8952 | 0.8970 | 0.8863 | 0.8928 | 0.35, 0.4, 0.35 | 0.8952, 0.8970, 0.8863 | +0.0263 (0.0057; +0.0316, +0.0271, +0.0202) | +0.0224 to +0.0276 | up |
| `null_s1` | 0.8961 | 0.8985 | 0.8949 | 0.8965 | 0.4, 0.4, 0.3 | 0.8961, 0.8985, 0.8949 | +0.0300 (0.0022; +0.0325, +0.0286, +0.0289) | +0.0265 to +0.0312 | up |
| `null_s2` | 0.8981 | 0.8973 | 0.8887 | 0.8947 | 0.3, 0.3, 0.35 | 0.8981, 0.8973, 0.8887 | +0.0282 (0.0059; +0.0345, +0.0274, +0.0227) | +0.0241 to +0.0298 | up |
| `earlier_s0` | 0.8952 | 0.8964 | 0.8906 | 0.8940 | 0.35, 0.4, 0.3 | 0.8952, 0.8964, 0.8906 | +0.0275 (0.0036; +0.0316, +0.0264, +0.0245) | +0.0235 to +0.0287 | up |
| `earlier_s1` | 0.8966 | 0.8975 | 0.8901 | 0.8947 | 0.35, 0.45, 0.45 | 0.8966, 0.8975, 0.8901 | +0.0282 (0.0045; +0.0329, +0.0276, +0.0240) | +0.0245 to +0.0297 | up |

**Null minus U: -0.0004** (per draw of the labelled images +0.0002, -0.0001, -0.0013; SD 0.0008; without one validation image -0.0010 to +0.0000; 3 trainings of each set). W = 0.0037. **no difference that can be read** (the three draws of the labelled images do not agree in sign).

Every single value (a training of null minus a training of U; mean over the three draws of the labelled images, and the three):

| | minus `U_s0` | minus `U_s1` | minus `U_s2` |
|---|---|---|---|
| `null_s0` | -0.0005 (+0.0008, -0.0002, -0.0022) | -0.0022 (-0.0012, +0.0009, -0.0061) | -0.0040 (-0.0029, -0.0026, -0.0066) |
| `null_s1` | +0.0031 (+0.0017, +0.0012, +0.0064) | +0.0015 (-0.0003, +0.0023, +0.0025) | -0.0004 (-0.0019, -0.0012, +0.0020) |
| `null_s2` | +0.0013 (+0.0037, +0.0000, +0.0002) | -0.0003 (+0.0017, +0.0011, -0.0036) | -0.0022 (+0.0000, -0.0024, -0.0042) |

What the trainings of one draw lie apart: U_s0 minus U_s1 -0.0016 (-0.0020, +0.0010, -0.0038); U_s0 minus U_s2 -0.0035 (-0.0037, -0.0024, -0.0044); U_s1 minus U_s2 -0.0019 (-0.0016, -0.0034, -0.0005); null_s0 minus null_s1 -0.0037 (-0.0009, -0.0014, -0.0086); null_s0 minus null_s2 -0.0019 (-0.0029, -0.0002, -0.0024); null_s1 minus null_s2 +0.0018 (-0.0020, +0.0012, +0.0062).

Each set against scratch at this rate: **U** gain +0.0286 (+0.0327, +0.0278, +0.0252), reading: up (U_s0 up, U_s1 up, U_s2 up); **null** gain +0.0281 (+0.0328, +0.0277, +0.0239), reading: up (null_s0 up, null_s1 up, null_s2 up); **earlier** gain +0.0278 (+0.0322, +0.0270, +0.0243), reading: up (earlier_s0 up, earlier_s1 up). The reading against scratch is the same word for U and for null.

The earlier set (other eyes; a description): earlier minus U -0.0007 (-0.0004, -0.0008, -0.0009; without one validation image -0.0012 to -0.0002); earlier minus null -0.0003 (-0.0006, -0.0007, +0.0004; -0.0006 to -0.0001); its two trainings: -0.0007 (-0.0014, -0.0011, +0.0005).

Descriptions (addendum 4.7; none makes a word): seed by seed null_s0 minus U_s0 -0.0005 (+0.0008, -0.0002, -0.0022); null_s1 minus U_s1 +0.0015 (-0.0003, +0.0023, +0.0025); null_s2 minus U_s2 -0.0022 (+0.0000, -0.0024, -0.0042); their mean -0.0004. Share of the difference with no label that is left: -0.10. Welch test of the per-training means: t = -0.28, 4.0 degrees of freedom, two-sided p = 0.794. Rough count of draws per set for a difference of 0.010: 1.

The yardstick (known before; the first test, every start at 0.0003): g1lumen_units_inner minus kreitner +0.0039; g1lumen_units_inner minus nullcurves +0.0187; g1lumen_units_inner minus g1_units_inner +0.0098; kreitner minus nullcurves +0.0149; g1_units_inner minus kreitner -0.0059.

## 5. k = 20

### k = 20, every arm at 0.002

| arm | Dice, draw 0 | draw 1 | draw 2 | mean | thresholds | on the wider grid | minus scratch: mean (SD; per draw) | without one validation image | the first test's rule |
|---|---|---|---|---|---|---|---|---|---|
| `scratch` | 0.8982 | 0.8927 | 0.8949 | 0.8953 | 0.5, 0.5, 0.45 | 0.8982, 0.8927, 0.8949 | - | - | - |
| `U_s0` | 0.9038 | 0.9025 | 0.9013 | 0.9025 | 0.35, 0.3, 0.35 | 0.9038, 0.9025, 0.9013 | +0.0073 (0.0022; +0.0056, +0.0098, +0.0064) | +0.0066 to +0.0085 | nothing (the mean is under the floor of 0.010) |
| `U_s1` | 0.9058 | 0.9020 | 0.9043 | 0.9041 | 0.25, 0.25, 0.3 | 0.9058, 0.9020, 0.9043 | +0.0088 (0.0010; +0.0076, +0.0094, +0.0094) | +0.0081 to +0.0095 | nothing (the mean is under the floor of 0.010) |
| `U_s2` | 0.9049 | 0.9019 | 0.9044 | 0.9037 | 0.3, 0.3, 0.3 | 0.9049, 0.9019, 0.9044 | +0.0085 (0.0015; +0.0067, +0.0092, +0.0095) | +0.0079 to +0.0096 | nothing (the mean is under the floor of 0.010) |
| `null_s0` | 0.9040 | 0.8971 | 0.9023 | 0.9011 | 0.3, 0.35, 0.3 | 0.9040, 0.8971, 0.9023 | +0.0059 (0.0015; +0.0058, +0.0044, +0.0074) | +0.0051 to +0.0069 | nothing (the mean is under the floor of 0.010) |
| `null_s1` | 0.9042 | 0.9027 | 0.9043 | 0.9037 | 0.3, 0.25, 0.35 | 0.9042, 0.9027, 0.9043 | +0.0085 (0.0022; +0.0060, +0.0100, +0.0094) | +0.0078 to +0.0095 | nothing (the mean is under the floor of 0.010) |
| `null_s2` | 0.9069 | 0.9040 | 0.9039 | 0.9049 | 0.3, 0.3, 0.35 | 0.9069, 0.9040, 0.9039 | +0.0096 (0.0014; +0.0087, +0.0113, +0.0089) | +0.0088 to +0.0110 | nothing (the mean is under the floor of 0.010) |
| `earlier_s0` | 0.9041 | 0.9001 | 0.9021 | 0.9021 | 0.25, 0.3, 0.3 | 0.9041, 0.9001, 0.9021 | +0.0068 (0.0008; +0.0059, +0.0074, +0.0072) | +0.0062 to +0.0079 | nothing (the mean is under the floor of 0.010) |
| `earlier_s1` | 0.9048 | 0.9019 | 0.9031 | 0.9033 | 0.35, 0.35, 0.4 | 0.9048, 0.9019, 0.9031 | +0.0080 (0.0013; +0.0066, +0.0092, +0.0082) | +0.0075 to +0.0090 | nothing (the mean is under the floor of 0.010) |

**Null minus U: -0.0002** (per draw of the labelled images +0.0002, -0.0009, +0.0001; SD 0.0006; without one validation image -0.0005 to -0.0000; 3 trainings of each set). W = 0.0038. **no difference that can be read** (the three draws of the labelled images do not agree in sign).

Every single value (a training of null minus a training of U; mean over the three draws of the labelled images, and the three):

| | minus `U_s0` | minus `U_s1` | minus `U_s2` |
|---|---|---|---|
| `null_s0` | -0.0014 (+0.0002, -0.0054, +0.0010) | -0.0029 (-0.0018, -0.0050, -0.0020) | -0.0026 (-0.0009, -0.0048, -0.0021) |
| `null_s1` | +0.0012 (+0.0003, +0.0003, +0.0029) | -0.0004 (-0.0017, +0.0007, -0.0001) | -0.0000 (-0.0008, +0.0008, -0.0002) |
| `null_s2` | +0.0024 (+0.0031, +0.0015, +0.0025) | +0.0008 (+0.0011, +0.0019, -0.0005) | +0.0012 (+0.0020, +0.0021, -0.0006) |

What the trainings of one draw lie apart: U_s0 minus U_s1 -0.0015 (-0.0020, +0.0004, -0.0030); U_s0 minus U_s2 -0.0012 (-0.0011, +0.0006, -0.0031); U_s1 minus U_s2 +0.0003 (+0.0009, +0.0002, -0.0001); null_s0 minus null_s1 -0.0026 (-0.0001, -0.0056, -0.0019); null_s0 minus null_s2 -0.0038 (-0.0029, -0.0069, -0.0015); null_s1 minus null_s2 -0.0012 (-0.0027, -0.0012, +0.0004).

Each set against scratch at this rate: **U** gain +0.0082 (+0.0067, +0.0094, +0.0085), reading: nothing (U_s0 nothing, U_s1 nothing, U_s2 nothing); **null** gain +0.0080 (+0.0068, +0.0086, +0.0086), reading: nothing (null_s0 nothing, null_s1 nothing, null_s2 nothing); **earlier** gain +0.0074 (+0.0063, +0.0083, +0.0077), reading: nothing (earlier_s0 nothing, earlier_s1 nothing). The reading against scratch is the same word for U and for null.

The earlier set (other eyes; a description): earlier minus U -0.0008 (-0.0004, -0.0011, -0.0008; without one validation image -0.0010 to -0.0005); earlier minus null -0.0006 (-0.0006, -0.0003, -0.0009; -0.0008 to -0.0004); its two trainings: -0.0012 (-0.0007, -0.0018, -0.0010).

Descriptions (addendum 4.7; none makes a word): seed by seed null_s0 minus U_s0 -0.0014 (+0.0002, -0.0054, +0.0010); null_s1 minus U_s1 -0.0004 (-0.0017, +0.0007, -0.0001); null_s2 minus U_s2 +0.0012 (+0.0020, +0.0021, -0.0006); their mean -0.0002. Share of the difference with no label that is left: -0.05. Welch test of the per-training means: t = -0.16, 2.7 degrees of freedom, two-sided p = 0.881. Rough count of draws per set for a difference of 0.010: 1.

### k = 20, every arm at 0.0003

| arm | Dice, draw 0 | draw 1 | draw 2 | mean | thresholds | on the wider grid | minus scratch: mean (SD; per draw) | without one validation image | the first test's rule |
|---|---|---|---|---|---|---|---|---|---|
| `scratch` CEILING | 0.8847 | 0.8839 | 0.8867 | 0.8851 | 0.45, 0.5, 0.5 | 0.8847, 0.8839, 0.8867 | - | - | - |
| `U_s0` | 0.8991 | 0.8958 | 0.8979 | 0.8976 | 0.3, 0.3, 0.3 | 0.8991, 0.8958, 0.8979 | +0.0125 (0.0017; +0.0145, +0.0119, +0.0113) | +0.0111 to +0.0138 | up |
| `U_s1` | 0.8998 | 0.8964 | 0.9001 | 0.8988 | 0.25, 0.25, 0.25 | 0.8998, 0.8964, 0.9001 | +0.0137 (0.0013; +0.0151, +0.0125, +0.0134) | +0.0125 to +0.0145 | up |
| `U_s2` | 0.9016 | 0.8998 | 0.9020 | 0.9011 | 0.3, 0.25, 0.3 | 0.9016, 0.8998, 0.9020 | +0.0160 (0.0008; +0.0169, +0.0159, +0.0154) | +0.0150 to +0.0168 | up |
| `null_s0` | 0.9000 | 0.8937 | 0.8978 | 0.8972 | 0.35, 0.35, 0.35 | 0.9000, 0.8937, 0.8978 | +0.0121 (0.0029; +0.0154, +0.0098, +0.0111) | +0.0104 to +0.0132 | up |
| `null_s1` | 0.9015 | 0.8996 | 0.9009 | 0.9007 | 0.3, 0.3, 0.35 | 0.9015, 0.8996, 0.9009 | +0.0156 (0.0013; +0.0168, +0.0157, +0.0143) | +0.0146 to +0.0166 | up |
| `null_s2` | 0.9023 | 0.8974 | 0.9008 | 0.9002 | 0.25, 0.3, 0.3 | 0.9023, 0.8974, 0.9008 | +0.0151 (0.0022; +0.0176, +0.0135, +0.0141) | +0.0139 to +0.0162 | up |
| `earlier_s0` | 0.8988 | 0.8945 | 0.8966 | 0.8966 | 0.35, 0.35, 0.35 | 0.8988, 0.8945, 0.8966 | +0.0116 (0.0022; +0.0141, +0.0106, +0.0099) | +0.0103 to +0.0126 | up |
| `earlier_s1` | 0.9006 | 0.8972 | 0.9004 | 0.8994 | 0.35, 0.35, 0.4 | 0.9006, 0.8972, 0.9004 | +0.0143 (0.0014; +0.0159, +0.0133, +0.0138) | +0.0133 to +0.0152 | up |

**Null minus U: +0.0002** (per draw of the labelled images +0.0011, -0.0004, -0.0002; SD 0.0008; without one validation image -0.0004 to +0.0006; 3 trainings of each set). W = 0.0035. **no difference that can be read** (the three draws of the labelled images do not agree in sign).

Every single value (a training of null minus a training of U; mean over the three draws of the labelled images, and the three):

| | minus `U_s0` | minus `U_s1` | minus `U_s2` |
|---|---|---|---|
| `null_s0` | -0.0004 (+0.0009, -0.0020, -0.0002) | -0.0016 (+0.0002, -0.0026, -0.0024) | -0.0040 (-0.0015, -0.0061, -0.0043) |
| `null_s1` | +0.0031 (+0.0024, +0.0038, +0.0030) | +0.0019 (+0.0017, +0.0032, +0.0008) | -0.0005 (-0.0001, -0.0002, -0.0011) |
| `null_s2` | +0.0026 (+0.0032, +0.0017, +0.0029) | +0.0014 (+0.0025, +0.0011, +0.0007) | -0.0010 (+0.0007, -0.0024, -0.0012) |

What the trainings of one draw lie apart: U_s0 minus U_s1 -0.0011 (-0.0007, -0.0006, -0.0022); U_s0 minus U_s2 -0.0035 (-0.0024, -0.0041, -0.0041); U_s1 minus U_s2 -0.0024 (-0.0017, -0.0034, -0.0019); null_s0 minus null_s1 -0.0035 (-0.0015, -0.0058, -0.0032); null_s0 minus null_s2 -0.0030 (-0.0023, -0.0037, -0.0031); null_s1 minus null_s2 +0.0005 (-0.0008, +0.0021, +0.0001).

Each set against scratch at this rate: **U** gain +0.0141 (+0.0155, +0.0134, +0.0134), reading: up (U_s0 up, U_s1 up, U_s2 up); **null** gain +0.0143 (+0.0166, +0.0130, +0.0132), reading: up (null_s0 up, null_s1 up, null_s2 up); **earlier** gain +0.0129 (+0.0150, +0.0120, +0.0118), reading: up (earlier_s0 up, earlier_s1 up). The reading against scratch is the same word for U and for null.

The earlier set (other eyes; a description): earlier minus U -0.0011 (-0.0005, -0.0014, -0.0015; without one validation image -0.0015 to -0.0008); earlier minus null -0.0013 (-0.0016, -0.0010, -0.0013; -0.0017 to -0.0010); its two trainings: -0.0028 (-0.0018, -0.0026, -0.0038).

Descriptions (addendum 4.7; none makes a word): seed by seed null_s0 minus U_s0 -0.0004 (+0.0009, -0.0020, -0.0002); null_s1 minus U_s1 +0.0019 (+0.0017, +0.0032, +0.0008); null_s2 minus U_s2 -0.0010 (+0.0007, -0.0024, -0.0012); their mean +0.0002. Share of the difference with no label that is left: +0.04. Welch test of the per-training means: t = +0.11, 4.0 degrees of freedom, two-sided p = 0.915. Rough count of draws per set for a difference of 0.010: 1.

The yardstick (known before; the first test, every start at 0.0003): g1lumen_units_inner minus kreitner -0.0015; g1lumen_units_inner minus nullcurves +0.0115; g1lumen_units_inner minus g1_units_inner +0.0066; kreitner minus nullcurves +0.0131; g1_units_inner minus kreitner -0.0081.

## 6. The cells of the first test made again

18 of 18 cells that are also cells of the first test (training from scratch at 0.002; `earlier_s0`, the first test's `g1lumen_units_inner`, at 0.0003) are the first test's record again in threshold, score on the trained images, first and last loss, the scores of every validation image on both grids, steps, rate, seed and images.

## 7. What the records say of themselves

Versions of the code among the records: 1. Networks with a ceiling: ['draws__slow__octa500_3m__unet__k1__d0__scratch', 'draws__slow__octa500_3m__unet__k20__d0__scratch', 'draws__slow__octa500_3m__unet__k5__d0__scratch']. Runs that mark nothing on a validation picture: none. Thresholds at an end of the harness's grid: 0. Wall seconds of a training, median: k = 1: 35 s (54 runs), k = 5: 41 s (54 runs), k = 20: 66 s (54 runs).
