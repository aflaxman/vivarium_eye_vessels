# The third few-label experiment: both arms at the same rate. Tables

Written 2026-12-04 14:26:21 UTC by `code/fe_tables.py` from 243 of 270 planned trainings and 17 readings before any label; addendum SHA-256 `0bbb0227df0e2b64f8dcc6e97d91eaeacb7d30609126f7e50f2cd8149d365c3d`; 1 version(s) of the code among the records. A point is 0.01 of a score. No composite score: every table is one test and one k.

How to read a cell: mean ± SD over the three draws (draw 0 / 1 / 2) [the range of the mean when one validation image is left out] → the reading by the rule of the addendum (4.1). THIN: an up or down that falls under the floor, or changes sign, without one image. NEAR THE FLOOR: a nothing with one sign and a mean above the spread that reaches the floor without one image. Validation parts only; no test part was opened, read, listed or scored.

Every record is a cell of the plan with the plan's images, steps, rate, seed and saved network; none was made under another addendum.

## OCTA-500 3 mm: large vessels (Dice on the 10 validation eyes; clean for the project's pictures)

### Before any real label (k = 0): each saved network on the validation part, at the threshold of its own record

| saved network | Dice | threshold | marked share | largest difference to its own development record | the first test's reading again |
|---|---|---|---|---|---|
| `nullcurves`, training 1 | 0.6040 | 0.45 | 0.032 | 0 | yes |
| `nullcurves`, training 2 | 0.5873 | 0.45 | 0.031 | 0 | – |
| `kreitner`, training 1 | 0.7869 | 0.55 | 0.078 | 0 | yes |
| `kreitner`, training 2 | 0.7900 | 0.55 | 0.079 | 0 | – |
| `g1lumen_units_inner`, training 1 | 0.8737 | 0.5 | 0.061 | 0 | yes |
| `g1lumen_units_inner`, training 2 | 0.8764 | 0.5 | 0.061 | 0 | – |
| `g1_units_inner`, training 1 | 0.8329 | 0.15 | 0.060 | 0 | yes |
| `g1_units_inner`, training 2 | 0.8322 | 0.15 | 0.061 | 0 | – |
| `kreitnerstroke` | 0.8253 | 0.5 | 0.058 | 0 | – |

### k = 1

Scores (mean ± SD over the draws; draw 0 / 1 / 2):

| arm | at 0.002 | at 0.0003 | thresholds 0.002 / 0.0003 | score on the k trained images 0.002 / 0.0003 | end loss 0.002 / 0.0003 | marked share 0.002 / 0.0003 |
|---|---|---|---|---|---|---|
| from scratch | 0.8673 ± 0.0099 (0.8787 / 0.8606 / 0.8627) | 0.8507 ± 0.0084 (0.8535 / 0.8412 / 0.8574) | 0.5 / 0.5 / 0.5 ; 0.45 / 0.5 / 0.55 | 0.8963 / 0.8782 | 0.2506 / 0.7962 | 0.063 / 0.068 |
| `nullcurves`, training 1 | 0.8874 ± 0.0046 (0.8851 / 0.8843 / 0.8926) | 0.8702 ± 0.0027 (0.8672 / 0.8710 / 0.8724) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.45 | 0.9102 / 0.8882 | 0.1813 / 0.2430 | 0.063 / 0.063 |
| `nullcurves`, training 2 | 0.8931 ± 0.0050 (0.8922 / 0.8887 / 0.8985) | 0.8742 ± 0.0066 (0.8674 / 0.8747 / 0.8805) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.4 | 0.9134 / 0.8893 | 0.1744 / 0.2300 | 0.063 / 0.064 |
| `kreitner`, training 1 | 0.8933 ± 0.0056 (0.8913 / 0.8889 / 0.8996) | 0.8849 ± 0.0051 (0.8850 / 0.8798 / 0.8900) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.6 / 0.5 | 0.9150 / 0.9004 | 0.1698 / 0.1982 | 0.064 / 0.066 |
| `kreitner`, training 2 | 0.8938 ± 0.0064 (0.8930 / 0.8878 / 0.9006) | 0.8837 ± 0.0077 (0.8867 / 0.8749 / 0.8894) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9159 / 0.8999 | 0.1709 / 0.2011 | 0.064 / 0.066 |
| `g1lumen_units_inner`, training 1 | 0.8950 ± 0.0039 (0.8959 / 0.8907 / 0.8984) | 0.8923 ± 0.0015 (0.8920 / 0.8910 / 0.8939) | 0.35 / 0.4 / 0.45 ; 0.45 / 0.5 / 0.25 | 0.9169 / 0.9094 | 0.1635 / 0.1837 | 0.062 / 0.061 |
| `g1lumen_units_inner`, training 2 | 0.8978 ± 0.0030 (0.8979 / 0.8947 / 0.9008) | 0.8938 ± 0.0020 (0.8936 / 0.8918 / 0.8959) | 0.25 / 0.45 / 0.4 ; 0.35 / 0.5 / 0.3 | 0.9213 / 0.9112 | 0.1580 / 0.1783 | 0.062 / 0.061 |
| `g1_units_inner`, training 1 | 0.8901 ± 0.0009 (0.8911 / 0.8896 / 0.8895) | 0.8816 ± 0.0027 (0.8787 / 0.8840 / 0.8822) | 0.25 / 0.35 / 0.4 ; 0.4 / 0.3 / 0.2 | 0.9116 / 0.8985 | 0.1732 / 0.2024 | 0.061 / 0.060 |
| `g1_units_inner`, training 2 | 0.8917 ± 0.0029 (0.8919 / 0.8887 / 0.8945) | 0.8832 ± 0.0022 (0.8807 / 0.8849 / 0.8841) | 0.4 / 0.4 / 0.3 ; 0.45 / 0.4 / 0.2 | 0.9148 / 0.9010 | 0.1735 / 0.2032 | 0.062 / 0.061 |
| `kreitnerstroke` | 0.8938 ± 0.0050 (0.8939 / 0.8887 / 0.8988) | 0.8833 ± 0.0040 (0.8852 / 0.8787 / 0.8861) | 0.5 / 0.5 / 0.45 ; 0.5 / 0.5 / 0.5 | 0.9155 / 0.8990 | 0.1724 / 0.2077 | 0.063 / 0.064 |

- from scratch at 0.0003: 1 run(s) with a ceiling of the output, 0 validation picture(s) with nothing marked (scores stand as measured).

A saved network minus training from scratch, paired on the draw:

| start | BOTH AT 0.002 | BOTH AT 0.0003 | the first test's unequal difference (start at 0.0003 minus scratch at 0.002) | chosen on the k images |
|---|---|---|---|---|
| `nullcurves`, training 1 | +0.0200 ± 0.0122 (+0.0064 / +0.0237 / +0.0300) [+0.0190 to +0.0211] → **up** | +0.0195 ± 0.0089 (+0.0137 / +0.0298 / +0.0151) [+0.0160 to +0.0211] → **up** | +0.0029 ± 0.0124 (-0.0115 / +0.0104 / +0.0098) [+0.0004 to +0.0057] → nothing (the draws do not agree in sign) | +0.0200 ± 0.0122 → **up** |
| `nullcurves`, training 2 | +0.0258 ± 0.0113 (+0.0135 / +0.0281 / +0.0358) [+0.0242 to +0.0267] → **up** | +0.0235 ± 0.0098 (+0.0139 / +0.0334 / +0.0232) [+0.0204 to +0.0259] → **up** | – | +0.0258 ± 0.0113 → **up** |
| `kreitner`, training 1 | +0.0259 ± 0.0123 (+0.0126 / +0.0283 / +0.0369) [+0.0246 to +0.0265] → **up** | +0.0342 ± 0.0038 (+0.0315 / +0.0386 / +0.0326) [+0.0325 to +0.0353] → **up** | +0.0176 ± 0.0106 (+0.0063 / +0.0192 / +0.0273) [+0.0167 to +0.0186] → **up** | +0.0259 ± 0.0123 → **up** |
| `kreitner`, training 2 | +0.0265 ± 0.0118 (+0.0144 / +0.0272 / +0.0379) [+0.0259 to +0.0273] → **up** | +0.0330 ± 0.0008 (+0.0332 / +0.0336 / +0.0321) [+0.0316 to +0.0337] → **up** | – | +0.0265 ± 0.0118 → **up** |
| `g1lumen_units_inner`, training 1 | +0.0277 ± 0.0095 (+0.0173 / +0.0301 / +0.0358) [+0.0260 to +0.0282] → **up** | +0.0416 ± 0.0071 (+0.0385 / +0.0497 / +0.0366) [+0.0383 to +0.0436] → **up** | +0.0250 ± 0.0101 (+0.0133 / +0.0303 / +0.0313) [+0.0226 to +0.0256] → **up** | +0.0277 ± 0.0095 → **up** |
| `g1lumen_units_inner`, training 2 | +0.0305 ± 0.0099 (+0.0193 / +0.0341 / +0.0381) [+0.0289 to +0.0311] → **up** | +0.0430 ± 0.0066 (+0.0401 / +0.0506 / +0.0385) [+0.0399 to +0.0445] → **up** | – | +0.0305 ± 0.0099 → **up** |
| `g1_units_inner`, training 1 | +0.0228 ± 0.0090 (+0.0124 / +0.0290 / +0.0268) [+0.0213 to +0.0237] → **up** | +0.0309 ± 0.0102 (+0.0252 / +0.0427 / +0.0248) [+0.0276 to +0.0334] → **up** | +0.0143 ± 0.0125 (+0.0001 / +0.0233 / +0.0195) [+0.0119 to +0.0154] → **up** | +0.0228 ± 0.0090 → **up** |
| `g1_units_inner`, training 2 | +0.0244 ± 0.0098 (+0.0133 / +0.0281 / +0.0319) [+0.0235 to +0.0253] → **up** | +0.0325 ± 0.0096 (+0.0273 / +0.0436 / +0.0267) [+0.0302 to +0.0346] → **up** | – | +0.0244 ± 0.0098 → **up** |
| `kreitnerstroke` | +0.0265 ± 0.0105 (+0.0152 / +0.0281 / +0.0361) [+0.0254 to +0.0270] → **up** | +0.0326 ± 0.0045 (+0.0317 / +0.0375 / +0.0287) [+0.0303 to +0.0337] → **up** | – | +0.0265 ± 0.0105 → **up** |

What the rule says of each SET (4.3, 4.4), and what its two trainings lie apart (training 1 minus training 2, same rate and draw):

| set | reading at 0.002 | reading at 0.0003 | STATEMENT | chosen on the k images | two trainings apart at 0.002 | at 0.0003 | before any label |
|---|---|---|---|---|---|---|---|
| `nullcurves` | **up** (+0.0200 ; +0.0258) | **up** (+0.0195 ; +0.0235) | **helps; no more than a saving of training time can be read (rule 7)** | **up** (+0.0200 ; +0.0258) | -0.0058 ± 0.0014 (-0.0071 / -0.0043 / -0.0058) | -0.0040 ± 0.0040 (-0.0002 / -0.0037 / -0.0081) | +0.0167 |
| `kreitner` | **up** (+0.0259 ; +0.0265) | **up** (+0.0342 ; +0.0330) | **helps; no more than a saving of training time can be read (rule 7)** | **up** (+0.0259 ; +0.0265) | -0.0006 ± 0.0015 (-0.0018 / +0.0011 / -0.0010) | +0.0013 ± 0.0034 (-0.0017 / +0.0049 / +0.0005) | -0.0031 |
| `g1lumen_units_inner` | **up** (+0.0277 ; +0.0305) | **up** (+0.0416 ; +0.0430) | **helps; no more than a saving of training time can be read (rule 7)** | **up** (+0.0277 ; +0.0305) | -0.0028 ± 0.0011 (-0.0020 / -0.0040 / -0.0024) | -0.0015 ± 0.0006 (-0.0016 / -0.0008 / -0.0019) | -0.0026 |
| `g1_units_inner` | **up** (+0.0228 ; +0.0244) | **up** (+0.0309 ; +0.0325) | **helps; no more than a saving of training time can be read (rule 7)** | **up** (+0.0228 ; +0.0244) | -0.0017 ± 0.0031 (-0.0009 / +0.0009 / -0.0051) | -0.0016 ± 0.0006 (-0.0020 / -0.0009 / -0.0019) | +0.0008 |
| `kreitnerstroke` | **up** (+0.0265) | **up** (+0.0326) | **helps; no more than a saving of training time can be read (rule 7) (ONE TRAINING)** | **up** (+0.0265) | one training | one training | – |

The rate by itself: an arm at 0.002 minus the same arm at 0.0003 (from scratch: the yardstick), and which rate the k training images choose:

| arm | 0.002 minus 0.0003 | draws in which the k images choose 0.002 | draws in which the chosen rate is the higher on the validation part | draws in which 0.002 is the higher on the validation part |
|---|---|---|---|---|
| from scratch | +0.0166 ± 0.0102 (+0.0252 / +0.0194 / +0.0053) [+0.0152 to +0.0180] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves`, training 1 | +0.0171 ± 0.0035 (+0.0179 / +0.0133 / +0.0202) [+0.0154 to +0.0186] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves`, training 2 | +0.0189 ± 0.0055 (+0.0248 / +0.0140 / +0.0179) [+0.0162 to +0.0201] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitner`, training 1 | +0.0083 ± 0.0018 (+0.0063 / +0.0091 / +0.0096) [+0.0076 to +0.0092] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitner`, training 2 | +0.0102 ± 0.0034 (+0.0064 / +0.0130 / +0.0112) [+0.0091 to +0.0109] → **up**, THIN | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1lumen_units_inner`, training 1 | +0.0027 ± 0.0026 (+0.0040 / -0.0002 / +0.0045) [+0.0022 to +0.0034] → nothing (the draws do not agree in sign) | 3 of 3 | 2 of 3 | 2 of 3 |
| `g1lumen_units_inner`, training 2 | +0.0041 ± 0.0010 (+0.0043 / +0.0029 / +0.0049) [+0.0035 to +0.0048] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1_units_inner`, training 1 | +0.0084 ± 0.0035 (+0.0124 / +0.0057 / +0.0073) [+0.0078 to +0.0093] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1_units_inner`, training 2 | +0.0085 ± 0.0040 (+0.0112 / +0.0039 / +0.0104) [+0.0078 to +0.0094] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitnerstroke` | +0.0105 ± 0.0020 (+0.0087 / +0.0100 / +0.0127) [+0.0097 to +0.0110] → **up**, THIN | 3 of 3 | 3 of 3 | 3 of 3 |

The first test's unequal difference in its two parts (a description; the sum is exact per draw):

| start (first training) | start at 0.0003 minus scratch at 0.002 | = start minus scratch, both at 0.0003 | + scratch at 0.0003 minus scratch at 0.002 |
|---|---|---|---|
| `nullcurves`, training 1 | +0.0029 | +0.0195 | -0.0166 |
| `kreitner`, training 1 | +0.0176 | +0.0342 | -0.0166 |
| `g1lumen_units_inner`, training 1 | +0.0250 | +0.0416 | -0.0166 |
| `g1_units_inner`, training 1 | +0.0143 | +0.0309 | -0.0166 |

One set minus another at the same rate (every pairing of their trainings: mean ± SD → reading; then the pair by 4.5):

| a minus b | pairings at 0.002 | pair at 0.002 | pairings at 0.0003 | pair at 0.0003 | STATEMENT |
|---|---|---|---|---|---|
| `g1lumen_units_inner` minus `kreitner` | +0.0018 ± 0.0029 → nothing ; +0.0012 ± 0.0029 → nothing ; +0.0046 ± 0.0029 → nothing ; +0.0040 ± 0.0034 → nothing | nothing | +0.0074 ± 0.0036 → nothing ; +0.0086 ± 0.0065 → nothing ; +0.0088 ± 0.0031 → nothing ; +0.0101 ± 0.0059 → **up**, THIN | **the two trainings differ** (THIN) | **it depends on the training** |
| `g1_units_inner` minus `kreitner` | -0.0032 ± 0.0060 → nothing ; -0.0038 ± 0.0067 → nothing ; -0.0015 ± 0.0031 → nothing ; -0.0021 ± 0.0036 → nothing | nothing | -0.0033 ± 0.0065 → nothing ; -0.0020 ± 0.0096 → nothing ; -0.0017 ± 0.0059 → nothing ; -0.0004 ± 0.0090 → nothing | nothing | **no difference shown** |
| `g1lumen_units_inner` minus `nullcurves` | +0.0077 ± 0.0028 → nothing ; +0.0019 ± 0.0019 → nothing ; +0.0105 ± 0.0024 → **up**, THIN ; +0.0047 ± 0.0021 → nothing | **the two trainings differ** (THIN) | +0.0221 ± 0.0025 → **up** ; +0.0181 ± 0.0058 → **up** ; +0.0235 ± 0.0028 → **up** ; +0.0196 ± 0.0058 → **up** | **up** | **it depends on the training** |
| `g1_units_inner` minus `nullcurves` | +0.0027 ± 0.0051 → nothing ; -0.0031 ± 0.0053 → nothing ; +0.0044 ± 0.0025 → nothing ; -0.0014 ± 0.0022 → nothing | nothing | +0.0114 ± 0.0016 → **up**, THIN ; +0.0074 ± 0.0051 → nothing ; +0.0130 ± 0.0012 → **up** ; +0.0090 ± 0.0050 → nothing, NEAR THE FLOOR | **the two trainings differ** (NEAR THE FLOOR, THIN) | **it depends on the training** |
| `g1lumen_units_inner` minus `g1_units_inner` | +0.0050 ± 0.0039 → nothing ; +0.0033 ± 0.0011 → nothing ; +0.0077 ± 0.0032 → nothing ; +0.0061 ± 0.0002 → nothing | nothing | +0.0107 ± 0.0033 → **up**, THIN ; +0.0090 ± 0.0026 → nothing ; +0.0121 ± 0.0038 → **up** ; +0.0105 ± 0.0031 → **up**, THIN | **the two trainings differ** (THIN) | **it depends on the training** |
| `kreitner` minus `nullcurves` | +0.0059 ± 0.0012 → nothing ; +0.0001 ± 0.0010 → nothing ; +0.0065 ± 0.0026 → nothing ; +0.0007 ± 0.0015 → nothing | nothing | +0.0147 ± 0.0051 → **up** ; +0.0107 ± 0.0063 → **up**, THIN ; +0.0135 ± 0.0084 → **up** ; +0.0095 ± 0.0096 → nothing | **the two trainings differ** (THIN) | **it depends on the training** |
| `kreitnerstroke` minus `kreitner` | +0.0005 ± 0.0018 → nothing ; -0.0000 ± 0.0016 → nothing | nothing | -0.0016 ± 0.0021 → nothing ; -0.0004 ± 0.0037 → nothing | nothing | **no difference shown** |
| `g1lumen_units_inner` minus `kreitnerstroke` | +0.0013 ± 0.0014 → nothing ; +0.0040 ± 0.0020 → nothing | nothing | +0.0090 ± 0.0029 → nothing ; +0.0104 ± 0.0024 → **up**, THIN | **the two trainings differ** (THIN) | **it depends on the training** |
| `g1_units_inner` minus `kreitnerstroke` | -0.0037 ± 0.0052 → nothing ; -0.0020 ± 0.0021 → nothing | nothing | -0.0017 ± 0.0061 → nothing ; -0.0001 ± 0.0055 → nothing | nothing | **no difference shown** |

### k = 5

Scores (mean ± SD over the draws; draw 0 / 1 / 2):

| arm | at 0.002 | at 0.0003 | thresholds 0.002 / 0.0003 | score on the k trained images 0.002 / 0.0003 | end loss 0.002 / 0.0003 | marked share 0.002 / 0.0003 |
|---|---|---|---|---|---|---|
| from scratch | 0.8777 ± 0.0089 (0.8864 / 0.8780 / 0.8686) | 0.8665 ± 0.0032 (0.8637 / 0.8699 / 0.8660) | 0.5 / 0.5 / 0.5 ; 0.45 / 0.5 / 0.6 | 0.8920 / 0.8825 | 0.2527 / 0.7554 | 0.059 / 0.064 |
| `nullcurves`, training 1 | 0.8948 ± 0.0021 (0.8951 / 0.8968 / 0.8926) | 0.8753 ± 0.0021 (0.8759 / 0.8771 / 0.8730) | 0.5 / 0.5 / 0.5 ; 0.45 / 0.5 / 0.45 | 0.9057 / 0.8889 | 0.1974 / 0.2392 | 0.061 / 0.059 |
| `nullcurves`, training 2 | 0.8998 ± 0.0024 (0.9012 / 0.9012 / 0.8970) | 0.8804 ± 0.0023 (0.8815 / 0.8820 / 0.8777) | 0.5 / 0.5 / 0.5 ; 0.4 / 0.5 / 0.45 | 0.9091 / 0.8923 | 0.1918 / 0.2307 | 0.060 / 0.060 |
| `kreitner`, training 1 | 0.8986 ± 0.0015 (0.9003 / 0.8977 / 0.8978) | 0.8902 ± 0.0014 (0.8916 / 0.8888 / 0.8902) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9094 / 0.8993 | 0.1838 / 0.2017 | 0.062 / 0.063 |
| `kreitner`, training 2 | 0.9001 ± 0.0010 (0.9010 / 0.9004 / 0.8990) | 0.8894 ± 0.0013 (0.8909 / 0.8888 / 0.8885) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9097 / 0.8989 | 0.1865 / 0.2069 | 0.061 / 0.062 |
| `g1lumen_units_inner`, training 1 | 0.8992 ± 0.0044 (0.9005 / 0.9028 / 0.8944) | 0.8940 ± 0.0031 (0.8952 / 0.8964 / 0.8906) | 0.4 / 0.35 / 0.3 ; 0.35 / 0.4 / 0.3 | 0.9109 / 0.9058 | 0.1827 / 0.1919 | 0.059 / 0.059 |
| `g1lumen_units_inner`, training 2 | 0.8997 ± 0.0031 (0.9014 / 0.9016 / 0.8961) | 0.8947 ± 0.0040 (0.8966 / 0.8975 / 0.8901) | 0.4 / 0.45 / 0.45 ; 0.35 / 0.45 / 0.45 | 0.9115 / 0.9066 | 0.1786 / 0.1875 | 0.059 / 0.058 |
| `g1_units_inner`, training 1 | 0.8925 ± 0.0045 (0.8940 / 0.8961 / 0.8875) | 0.8842 ± 0.0046 (0.8870 / 0.8868 / 0.8789) | 0.4 / 0.3 / 0.25 ; 0.2 / 0.25 / 0.15 | 0.9053 / 0.8963 | 0.1913 / 0.2094 | 0.058 / 0.058 |
| `g1_units_inner`, training 2 | 0.8951 ± 0.0028 (0.8941 / 0.8983 / 0.8929) | 0.8846 ± 0.0048 (0.8854 / 0.8890 / 0.8794) | 0.5 / 0.45 / 0.4 ; 0.35 / 0.45 / 0.4 | 0.9077 / 0.8980 | 0.1896 / 0.2095 | 0.059 / 0.058 |
| `kreitnerstroke` | 0.8985 ± 0.0029 (0.9001 / 0.9003 / 0.8952) | 0.8875 ± 0.0020 (0.8884 / 0.8889 / 0.8852) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9091 / 0.8981 | 0.1868 / 0.2130 | 0.060 / 0.061 |

- from scratch at 0.0003: 1 run(s) with a ceiling of the output, 0 validation picture(s) with nothing marked (scores stand as measured).

A saved network minus training from scratch, paired on the draw:

| start | BOTH AT 0.002 | BOTH AT 0.0003 | the first test's unequal difference (start at 0.0003 minus scratch at 0.002) | chosen on the k images |
|---|---|---|---|---|
| `nullcurves`, training 1 | +0.0172 ± 0.0078 (+0.0087 / +0.0187 / +0.0240) [+0.0161 to +0.0189] → **up** | +0.0088 ± 0.0030 (+0.0122 / +0.0072 / +0.0069) [+0.0049 to +0.0113] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | -0.0024 ± 0.0075 (-0.0105 / -0.0009 / +0.0043) [-0.0047 to +0.0005] → nothing (the draws do not agree in sign) | +0.0172 ± 0.0078 → **up** |
| `nullcurves`, training 2 | +0.0221 ± 0.0068 (+0.0149 / +0.0231 / +0.0284) [+0.0211 to +0.0233] → **up** | +0.0139 ± 0.0035 (+0.0179 / +0.0121 / +0.0117) [+0.0103 to +0.0172] → **up** | – | +0.0221 ± 0.0068 → **up** |
| `kreitner`, training 1 | +0.0209 ± 0.0077 (+0.0139 / +0.0197 / +0.0292) [+0.0198 to +0.0225] → **up** | +0.0237 ± 0.0045 (+0.0279 / +0.0189 / +0.0241) [+0.0217 to +0.0254] → **up** | +0.0125 ± 0.0083 (+0.0052 / +0.0108 / +0.0215) [+0.0109 to +0.0146] → **up** | +0.0209 ± 0.0077 → **up** |
| `kreitner`, training 2 | +0.0224 ± 0.0079 (+0.0146 / +0.0224 / +0.0304) [+0.0214 to +0.0233] → **up** | +0.0229 ± 0.0042 (+0.0273 / +0.0189 / +0.0224) [+0.0213 to +0.0244] → **up** | – | +0.0224 ± 0.0079 → **up** |
| `g1lumen_units_inner`, training 1 | +0.0215 ± 0.0064 (+0.0141 / +0.0247 / +0.0257) [+0.0197 to +0.0227] → **up** | +0.0275 ± 0.0036 (+0.0316 / +0.0264 / +0.0245) [+0.0235 to +0.0287] → **up** | +0.0164 ± 0.0068 (+0.0088 / +0.0183 / +0.0219) [+0.0140 to +0.0176] → **up** | +0.0215 ± 0.0064 → **up** |
| `g1lumen_units_inner`, training 2 | +0.0221 ± 0.0064 (+0.0151 / +0.0236 / +0.0275) [+0.0203 to +0.0234] → **up** | +0.0282 ± 0.0045 (+0.0329 / +0.0276 / +0.0240) [+0.0245 to +0.0297] → **up** | – | +0.0221 ± 0.0064 → **up** |
| `g1_units_inner`, training 1 | +0.0148 ± 0.0063 (+0.0076 / +0.0181 / +0.0189) [+0.0133 to +0.0162] → **up** | +0.0177 ± 0.0053 (+0.0233 / +0.0169 / +0.0129) [+0.0144 to +0.0189] → **up** | +0.0065 ± 0.0052 (+0.0006 / +0.0087 / +0.0103) [+0.0048 to +0.0080] → nothing (the mean is under the floor of 0.010) | +0.0148 ± 0.0063 → **up** |
| `g1_units_inner`, training 2 | +0.0174 ± 0.0087 (+0.0077 / +0.0202 / +0.0243) [+0.0162 to +0.0187] → **up** | +0.0181 ± 0.0043 (+0.0218 / +0.0191 / +0.0134) [+0.0148 to +0.0199] → **up** | – | +0.0174 ± 0.0087 → **up** |
| `kreitnerstroke` | +0.0208 ± 0.0065 (+0.0137 / +0.0222 / +0.0265) [+0.0201 to +0.0216] → **up** | +0.0209 ± 0.0033 (+0.0247 / +0.0190 / +0.0191) [+0.0187 to +0.0219] → **up** | – | +0.0208 ± 0.0065 → **up** |

What the rule says of each SET (4.3, 4.4), and what its two trainings lie apart (training 1 minus training 2, same rate and draw):

| set | reading at 0.002 | reading at 0.0003 | STATEMENT | chosen on the k images | two trainings apart at 0.002 | at 0.0003 | before any label |
|---|---|---|---|---|---|---|---|
| `nullcurves` | **up** (+0.0172 ; +0.0221) | **the two trainings differ** (+0.0088 ; +0.0139) (NEAR THE FLOOR) | **it depends on the training** | **up** (+0.0172 ; +0.0221) | -0.0050 ± 0.0010 (-0.0062 / -0.0044 / -0.0043) | -0.0051 ± 0.0005 (-0.0056 / -0.0049 / -0.0048) | +0.0167 |
| `kreitner` | **up** (+0.0209 ; +0.0224) | **up** (+0.0237 ; +0.0229) | **helps; no more than a saving of training time can be read (rule 7)** | **up** (+0.0209 ; +0.0224) | -0.0015 ± 0.0010 (-0.0007 / -0.0027 / -0.0012) | +0.0008 ± 0.0008 (+0.0007 / -0.0000 / +0.0017) | -0.0031 |
| `g1lumen_units_inner` | **up** (+0.0215 ; +0.0221) | **up** (+0.0275 ; +0.0282) | **helps; no more than a saving of training time can be read (rule 7)** | **up** (+0.0215 ; +0.0221) | -0.0005 ± 0.0015 (-0.0009 / +0.0011 / -0.0018) | -0.0007 ± 0.0010 (-0.0014 / -0.0011 / +0.0005) | -0.0026 |
| `g1_units_inner` | **up** (+0.0148 ; +0.0174) | **up** (+0.0177 ; +0.0181) | **helps; no more than a saving of training time can be read (rule 7)** | **up** (+0.0148 ; +0.0174) | -0.0025 ± 0.0027 (-0.0001 / -0.0022 / -0.0054) | -0.0004 ± 0.0019 (+0.0016 / -0.0022 / -0.0005) | +0.0008 |
| `kreitnerstroke` | **up** (+0.0208) | **up** (+0.0209) | **helps; no more than a saving of training time can be read (rule 7) (ONE TRAINING)** | **up** (+0.0208) | one training | one training | – |

The rate by itself: an arm at 0.002 minus the same arm at 0.0003 (from scratch: the yardstick), and which rate the k training images choose:

| arm | 0.002 minus 0.0003 | draws in which the k images choose 0.002 | draws in which the chosen rate is the higher on the validation part | draws in which 0.002 is the higher on the validation part |
|---|---|---|---|---|
| from scratch | +0.0112 ± 0.0104 (+0.0227 / +0.0081 / +0.0026) [+0.0096 to +0.0124] → **up**, THIN | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves`, training 1 | +0.0195 ± 0.0003 (+0.0192 / +0.0196 / +0.0197) [+0.0185 to +0.0213] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves`, training 2 | +0.0194 ± 0.0003 (+0.0197 / +0.0192 / +0.0192) [+0.0169 to +0.0204] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitner`, training 1 | +0.0084 ± 0.0007 (+0.0087 / +0.0089 / +0.0077) [+0.0080 to +0.0090] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitner`, training 2 | +0.0107 ± 0.0008 (+0.0101 / +0.0116 / +0.0105) [+0.0096 to +0.0112] → **up**, THIN | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1lumen_units_inner`, training 1 | +0.0052 ± 0.0013 (+0.0053 / +0.0064 / +0.0038) [+0.0047 to +0.0057] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1lumen_units_inner`, training 2 | +0.0050 ± 0.0010 (+0.0049 / +0.0042 / +0.0060) [+0.0046 to +0.0055] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1_units_inner`, training 1 | +0.0083 ± 0.0012 (+0.0070 / +0.0093 / +0.0086) [+0.0078 to +0.0087] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1_units_inner`, training 2 | +0.0105 ± 0.0026 (+0.0086 / +0.0093 / +0.0135) [+0.0095 to +0.0111] → **up**, THIN | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitnerstroke` | +0.0111 ± 0.0009 (+0.0117 / +0.0114 / +0.0100) [+0.0105 to +0.0116] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |

The first test's unequal difference in its two parts (a description; the sum is exact per draw):

| start (first training) | start at 0.0003 minus scratch at 0.002 | = start minus scratch, both at 0.0003 | + scratch at 0.0003 minus scratch at 0.002 |
|---|---|---|---|
| `nullcurves`, training 1 | -0.0024 | +0.0088 | -0.0112 |
| `kreitner`, training 1 | +0.0125 | +0.0237 | -0.0112 |
| `g1lumen_units_inner`, training 1 | +0.0164 | +0.0275 | -0.0112 |
| `g1_units_inner`, training 1 | +0.0065 | +0.0177 | -0.0112 |

One set minus another at the same rate (every pairing of their trainings: mean ± SD → reading; then the pair by 4.5):

| a minus b | pairings at 0.002 | pair at 0.002 | pairings at 0.0003 | pair at 0.0003 | STATEMENT |
|---|---|---|---|---|---|
| `g1lumen_units_inner` minus `kreitner` | +0.0006 ± 0.0043 → nothing ; -0.0009 ± 0.0035 → nothing ; +0.0011 ± 0.0028 → nothing ; -0.0004 ± 0.0022 → nothing | nothing | +0.0039 ± 0.0036 → nothing ; +0.0046 ± 0.0027 → nothing ; +0.0045 ± 0.0044 → nothing ; +0.0053 ± 0.0036 → nothing | nothing | **no difference shown** |
| `g1_units_inner` minus `kreitner` | -0.0061 ± 0.0043 → nothing ; -0.0076 ± 0.0036 → nothing ; -0.0035 ± 0.0036 → nothing ; -0.0050 ± 0.0026 → nothing | nothing | -0.0059 ± 0.0047 → nothing ; -0.0052 ± 0.0039 → nothing ; -0.0056 ± 0.0055 → nothing ; -0.0048 ± 0.0047 → nothing | nothing | **no difference shown** |
| `g1lumen_units_inner` minus `nullcurves` | +0.0044 ± 0.0023 → nothing ; -0.0006 ± 0.0021 → nothing ; +0.0049 ± 0.0014 → nothing ; -0.0001 ± 0.0007 → nothing | nothing | +0.0187 ± 0.0010 → **up** ; +0.0136 ± 0.0008 → **up** ; +0.0194 ± 0.0020 → **up** ; +0.0143 ± 0.0017 → **up** | **up** | **it depends on the rate** |
| `g1_units_inner` minus `nullcurves` | -0.0023 ± 0.0024 → nothing ; -0.0073 ± 0.0022 → nothing ; +0.0002 ± 0.0013 → nothing ; -0.0047 ± 0.0022 → nothing | nothing | +0.0089 ± 0.0026 → nothing ; +0.0038 ± 0.0023 → nothing ; +0.0093 ± 0.0027 → nothing, NEAR THE FLOOR ; +0.0042 ± 0.0027 → nothing | nothing (NEAR THE FLOOR) | **no difference shown** |
| `g1lumen_units_inner` minus `g1_units_inner` | +0.0067 ± 0.0001 → nothing ; +0.0041 ± 0.0025 → nothing ; +0.0072 ± 0.0015 → nothing ; +0.0047 ± 0.0024 → nothing | nothing | +0.0098 ± 0.0017 → nothing, NEAR THE FLOOR ; +0.0094 ± 0.0019 → nothing, NEAR THE FLOOR ; +0.0105 ± 0.0008 → **up**, THIN ; +0.0101 ± 0.0014 → **up**, THIN | **the two trainings differ** (NEAR THE FLOOR, THIN) | **it depends on the training** |
| `kreitner` minus `nullcurves` | +0.0038 ± 0.0025 → nothing ; -0.0012 ± 0.0022 → nothing ; +0.0053 ± 0.0015 → nothing ; +0.0003 ± 0.0015 → nothing | nothing | +0.0149 ± 0.0029 → **up** ; +0.0098 ± 0.0028 → nothing, NEAR THE FLOOR ; +0.0141 ± 0.0021 → **up** ; +0.0090 ± 0.0020 → nothing, NEAR THE FLOOR | **the two trainings differ** (NEAR THE FLOOR) | **it depends on the training** |
| `kreitnerstroke` minus `kreitner` | -0.0001 ± 0.0026 → nothing ; -0.0016 ± 0.0019 → nothing | nothing | -0.0027 ± 0.0026 → nothing ; -0.0019 ± 0.0018 → nothing | nothing | **no difference shown** |
| `g1lumen_units_inner` minus `kreitnerstroke` | +0.0007 ± 0.0017 → nothing ; +0.0012 ± 0.0002 → nothing | nothing | +0.0066 ± 0.0011 → nothing ; +0.0072 ± 0.0020 → nothing | nothing | **no difference shown** |
| `g1_units_inner` minus `kreitnerstroke` | -0.0060 ± 0.0017 → nothing ; -0.0034 ± 0.0023 → nothing | nothing | -0.0032 ± 0.0026 → nothing ; -0.0028 ± 0.0029 → nothing | nothing | **no difference shown** |

### k = 20

Scores (mean ± SD over the draws; draw 0 / 1 / 2):

| arm | at 0.002 | at 0.0003 | thresholds 0.002 / 0.0003 | score on the k trained images 0.002 / 0.0003 | end loss 0.002 / 0.0003 | marked share 0.002 / 0.0003 |
|---|---|---|---|---|---|---|
| from scratch | 0.8953 ± 0.0028 (0.8982 / 0.8927 / 0.8949) | 0.8851 ± 0.0014 (0.8847 / 0.8839 / 0.8867) | 0.5 / 0.5 / 0.45 ; 0.45 / 0.5 / 0.5 | 0.8987 / 0.8905 | 0.2041 / 0.5745 | 0.059 / 0.062 |
| `nullcurves`, training 1 | 0.9015 ± 0.0017 (0.9034 / 0.8999 / 0.9013) | 0.8851 ± 0.0035 (0.8861 / 0.8812 / 0.8880) | 0.5 / 0.5 / 0.5 ; 0.45 / 0.5 / 0.5 | 0.9057 / 0.8921 | 0.1871 / 0.2194 | 0.060 / 0.059 |
| `nullcurves`, training 2 | 0.9039 ± 0.0007 (0.9043 / 0.9031 / 0.9044) | 0.8901 ± 0.0028 (0.8914 / 0.8868 / 0.8920) | 0.4 / 0.5 / 0.35 ; 0.5 / 0.5 / 0.5 | 0.9070 / 0.8949 | 0.1833 / 0.2156 | 0.059 / 0.059 |
| `kreitner`, training 1 | 0.9036 ± 0.0013 (0.9050 / 0.9032 / 0.9026) | 0.8982 ± 0.0004 (0.8979 / 0.8979 / 0.8987) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9072 / 0.9001 | 0.1805 / 0.1978 | 0.059 / 0.062 |
| `kreitner`, training 2 | 0.9036 ± 0.0013 (0.9049 / 0.9023 / 0.9036) | 0.8971 ± 0.0005 (0.8971 / 0.8967 / 0.8976) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9066 / 0.8988 | 0.1832 / 0.2049 | 0.059 / 0.062 |
| `g1lumen_units_inner`, training 1 | 0.9021 ± 0.0020 (0.9041 / 0.9001 / 0.9021) | 0.8966 ± 0.0021 (0.8988 / 0.8945 / 0.8966) | 0.25 / 0.3 / 0.3 ; 0.35 / 0.35 / 0.35 | 0.9068 / 0.9022 | 0.1802 / 0.1877 | 0.059 / 0.058 |
| `g1lumen_units_inner`, training 2 | 0.9033 ± 0.0015 (0.9048 / 0.9019 / 0.9031) | 0.8994 ± 0.0019 (0.9006 / 0.8972 / 0.9004) | 0.35 / 0.35 / 0.4 ; 0.35 / 0.35 / 0.4 | 0.9076 / 0.9038 | 0.1760 / 0.1841 | 0.058 / 0.058 |
| `g1_units_inner`, training 1 | 0.8978 ± 0.0019 (0.8989 / 0.8956 / 0.8989) | 0.8900 ± 0.0012 (0.8908 / 0.8886 / 0.8906) | 0.25 / 0.3 / 0.25 ; 0.2 / 0.2 / 0.2 | 0.9037 / 0.8963 | 0.1854 / 0.2002 | 0.058 / 0.058 |
| `g1_units_inner`, training 2 | 0.9006 ± 0.0018 (0.9022 / 0.8986 / 0.9009) | 0.8901 ± 0.0022 (0.8918 / 0.8876 / 0.8911) | 0.3 / 0.35 / 0.35 ; 0.3 / 0.35 / 0.35 | 0.9048 / 0.8960 | 0.1841 / 0.2018 | 0.059 / 0.058 |
| `kreitnerstroke` | 0.9023 ± 0.0015 (0.9034 / 0.9005 / 0.9028) | 0.8948 ± 0.0017 (0.8951 / 0.8930 / 0.8962) | 0.5 / 0.5 / 0.45 ; 0.5 / 0.5 / 0.5 | 0.9061 / 0.8976 | 0.1839 / 0.2074 | 0.059 / 0.060 |

- from scratch at 0.0003: 1 run(s) with a ceiling of the output, 0 validation picture(s) with nothing marked (scores stand as measured).

A saved network minus training from scratch, paired on the draw:

| start | BOTH AT 0.002 | BOTH AT 0.0003 | the first test's unequal difference (start at 0.0003 minus scratch at 0.002) | chosen on the k images |
|---|---|---|---|---|
| `nullcurves`, training 1 | +0.0063 ± 0.0011 (+0.0052 / +0.0073 / +0.0064) [+0.0056 to +0.0077] → nothing (the mean is under the floor of 0.010) | +0.0000 ± 0.0023 (+0.0014 / -0.0027 / +0.0013) [-0.0010 to +0.0015] → nothing (the draws do not agree in sign) | -0.0102 ± 0.0028 (-0.0121 / -0.0115 / -0.0070) [-0.0109 to -0.0083] → **down**, THIN | +0.0063 ± 0.0011 → nothing |
| `nullcurves`, training 2 | +0.0087 ± 0.0023 (+0.0061 / +0.0104 / +0.0095) [+0.0082 to +0.0097] → nothing (the mean is under the floor of 0.010) | +0.0050 ± 0.0019 (+0.0067 / +0.0029 / +0.0053) [+0.0032 to +0.0068] → nothing (the mean is under the floor of 0.010) | – | +0.0087 ± 0.0023 → nothing |
| `kreitner`, training 1 | +0.0083 ± 0.0019 (+0.0068 / +0.0105 / +0.0077) [+0.0075 to +0.0098] → nothing (the mean is under the floor of 0.010) | +0.0131 ± 0.0010 (+0.0133 / +0.0140 / +0.0120) [+0.0121 to +0.0143] → **up** | +0.0029 ± 0.0028 (-0.0003 / +0.0052 / +0.0037) [+0.0017 to +0.0044] → nothing (the draws do not agree in sign) | +0.0083 ± 0.0019 → nothing |
| `kreitner`, training 2 | +0.0084 ± 0.0015 (+0.0067 / +0.0096 / +0.0087) [+0.0076 to +0.0093] → nothing (the mean is under the floor of 0.010) | +0.0120 ± 0.0010 (+0.0124 / +0.0128 / +0.0109) [+0.0112 to +0.0131] → **up** | – | +0.0084 ± 0.0015 → nothing |
| `g1lumen_units_inner`, training 1 | +0.0068 ± 0.0008 (+0.0059 / +0.0074 / +0.0072) [+0.0062 to +0.0079] → nothing (the mean is under the floor of 0.010) | +0.0116 ± 0.0022 (+0.0141 / +0.0106 / +0.0099) [+0.0103 to +0.0126] → **up** | +0.0014 ± 0.0007 (+0.0006 / +0.0019 / +0.0017) [+0.0006 to +0.0023] → nothing (the mean is under the floor of 0.010) | +0.0068 ± 0.0008 → nothing |
| `g1lumen_units_inner`, training 2 | +0.0080 ± 0.0013 (+0.0066 / +0.0092 / +0.0082) [+0.0075 to +0.0090] → nothing (the mean is under the floor of 0.010) | +0.0143 ± 0.0014 (+0.0159 / +0.0133 / +0.0138) [+0.0133 to +0.0152] → **up** | – | +0.0080 ± 0.0013 → nothing |
| `g1_units_inner`, training 1 | +0.0026 ± 0.0017 (+0.0007 / +0.0029 / +0.0040) [+0.0019 to +0.0039] → nothing (the mean is under the floor of 0.010) | +0.0049 ± 0.0011 (+0.0062 / +0.0047 / +0.0039) [+0.0039 to +0.0059] → nothing (the mean is under the floor of 0.010) | -0.0052 ± 0.0018 (-0.0074 / -0.0040 / -0.0043) [-0.0065 to -0.0042] → nothing (the mean is under the floor of 0.010) | +0.0026 ± 0.0017 → nothing |
| `g1_units_inner`, training 2 | +0.0053 ± 0.0011 (+0.0040 / +0.0059 / +0.0060) [+0.0048 to +0.0066] → nothing (the mean is under the floor of 0.010) | +0.0051 ± 0.0018 (+0.0071 / +0.0037 / +0.0044) [+0.0040 to +0.0065] → nothing (the mean is under the floor of 0.010) | – | +0.0053 ± 0.0011 → nothing |
| `kreitnerstroke` | +0.0070 ± 0.0015 (+0.0053 / +0.0078 / +0.0079) [+0.0066 to +0.0075] → nothing (the mean is under the floor of 0.010) | +0.0097 ± 0.0007 (+0.0105 / +0.0091 / +0.0096) [+0.0089 to +0.0105] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | – | +0.0070 ± 0.0015 → nothing |

What the rule says of each SET (4.3, 4.4), and what its two trainings lie apart (training 1 minus training 2, same rate and draw):

| set | reading at 0.002 | reading at 0.0003 | STATEMENT | chosen on the k images | two trainings apart at 0.002 | at 0.0003 | before any label |
|---|---|---|---|---|---|---|---|
| `nullcurves` | nothing (+0.0063 ; +0.0087) | nothing (+0.0000 ; +0.0050) | **no difference shown** | nothing (+0.0063 ; +0.0087) | -0.0024 ± 0.0013 (-0.0010 / -0.0032 / -0.0031) | -0.0050 ± 0.0008 (-0.0053 / -0.0056 / -0.0040) | +0.0167 |
| `kreitner` | nothing (+0.0083 ; +0.0084) | **up** (+0.0131 ; +0.0120) | **it depends on the rate** | nothing (+0.0083 ; +0.0084) | -0.0000 ± 0.0010 (+0.0001 / +0.0008 / -0.0011) | +0.0011 ± 0.0002 (+0.0009 / +0.0012 / +0.0011) | -0.0031 |
| `g1lumen_units_inner` | nothing (+0.0068 ; +0.0080) | **up** (+0.0116 ; +0.0143) | **it depends on the rate** | nothing (+0.0068 ; +0.0080) | -0.0012 ± 0.0006 (-0.0007 / -0.0018 / -0.0010) | -0.0028 ± 0.0010 (-0.0018 / -0.0026 / -0.0038) | -0.0026 |
| `g1_units_inner` | nothing (+0.0026 ; +0.0053) | nothing (+0.0049 ; +0.0051) | **no difference shown** | nothing (+0.0026 ; +0.0053) | -0.0027 ± 0.0007 (-0.0033 / -0.0030 / -0.0020) | -0.0001 ± 0.0010 (-0.0009 / +0.0010 / -0.0005) | +0.0008 |
| `kreitnerstroke` | nothing (+0.0070) | nothing (+0.0097) (NEAR THE FLOOR) | **no difference shown (ONE TRAINING)** | nothing (+0.0070) | one training | one training | – |

The rate by itself: an arm at 0.002 minus the same arm at 0.0003 (from scratch: the yardstick), and which rate the k training images choose:

| arm | 0.002 minus 0.0003 | draws in which the k images choose 0.002 | draws in which the chosen rate is the higher on the validation part | draws in which 0.002 is the higher on the validation part |
|---|---|---|---|---|
| from scratch | +0.0102 ± 0.0029 (+0.0135 / +0.0088 / +0.0082) [+0.0091 to +0.0111] → **up**, THIN | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves`, training 1 | +0.0164 ± 0.0028 (+0.0172 / +0.0187 / +0.0133) [+0.0157 to +0.0170] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves`, training 2 | +0.0139 ± 0.0021 (+0.0129 / +0.0163 / +0.0124) [+0.0127 to +0.0145] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitner`, training 1 | +0.0054 ± 0.0016 (+0.0071 / +0.0052 / +0.0039) [+0.0045 to +0.0061] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitner`, training 2 | +0.0065 ± 0.0012 (+0.0078 / +0.0056 / +0.0060) [+0.0057 to +0.0072] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1lumen_units_inner`, training 1 | +0.0055 ± 0.0001 (+0.0053 / +0.0055 / +0.0055) [+0.0051 to +0.0059] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1lumen_units_inner`, training 2 | +0.0039 ± 0.0011 (+0.0042 / +0.0047 / +0.0027) [+0.0035 to +0.0041] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1_units_inner`, training 1 | +0.0078 ± 0.0007 (+0.0081 / +0.0070 / +0.0084) [+0.0072 to +0.0084] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1_units_inner`, training 2 | +0.0104 ± 0.0006 (+0.0104 / +0.0110 / +0.0098) [+0.0096 to +0.0111] → **up**, THIN | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitnerstroke` | +0.0075 ± 0.0009 (+0.0083 / +0.0076 / +0.0066) [+0.0068 to +0.0080] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |

The first test's unequal difference in its two parts (a description; the sum is exact per draw):

| start (first training) | start at 0.0003 minus scratch at 0.002 | = start minus scratch, both at 0.0003 | + scratch at 0.0003 minus scratch at 0.002 |
|---|---|---|---|
| `nullcurves`, training 1 | -0.0102 | +0.0000 | -0.0102 |
| `kreitner`, training 1 | +0.0029 | +0.0131 | -0.0102 |
| `g1lumen_units_inner`, training 1 | +0.0014 | +0.0116 | -0.0102 |
| `g1_units_inner`, training 1 | -0.0052 | +0.0049 | -0.0102 |

One set minus another at the same rate (every pairing of their trainings: mean ± SD → reading; then the pair by 4.5):

| a minus b | pairings at 0.002 | pair at 0.002 | pairings at 0.0003 | pair at 0.0003 | STATEMENT |
|---|---|---|---|---|---|
| `g1lumen_units_inner` minus `kreitner` | -0.0015 ± 0.0014 → nothing ; -0.0015 ± 0.0007 → nothing ; -0.0003 ± 0.0009 → nothing ; -0.0003 ± 0.0002 → nothing | nothing | -0.0015 ± 0.0022 → nothing ; -0.0005 ± 0.0020 → nothing ; +0.0012 ± 0.0018 → nothing ; +0.0023 ± 0.0016 → nothing | nothing | **no difference shown** |
| `g1_units_inner` minus `kreitner` | -0.0057 ± 0.0020 → nothing ; -0.0058 ± 0.0010 → nothing ; -0.0030 ± 0.0015 → nothing ; -0.0031 ± 0.0006 → nothing | nothing | -0.0081 ± 0.0011 → nothing ; -0.0071 ± 0.0009 → nothing ; -0.0080 ± 0.0021 → nothing ; -0.0070 ± 0.0019 → nothing | nothing | **no difference shown** |
| `g1lumen_units_inner` minus `nullcurves` | +0.0006 ± 0.0004 → nothing ; -0.0018 ± 0.0015 → nothing ; +0.0017 ± 0.0003 → nothing ; -0.0007 ± 0.0010 → nothing | nothing | +0.0115 ± 0.0025 → **up** ; +0.0066 ± 0.0017 → nothing ; +0.0143 ± 0.0018 → **up** ; +0.0093 ± 0.0010 → nothing, NEAR THE FLOOR | **the two trainings differ** (NEAR THE FLOOR) | **it depends on the training** |
| `g1_units_inner` minus `nullcurves` | -0.0037 ± 0.0012 → nothing ; -0.0061 ± 0.0012 → nothing ; -0.0010 ± 0.0005 → nothing ; -0.0034 ± 0.0012 → nothing | nothing | +0.0049 ± 0.0024 → nothing ; -0.0000 ± 0.0017 → nothing ; +0.0050 ± 0.0017 → nothing ; +0.0001 ± 0.0009 → nothing | nothing | **no difference shown** |
| `g1lumen_units_inner` minus `g1_units_inner` | +0.0043 ± 0.0010 → nothing ; +0.0015 ± 0.0004 → nothing ; +0.0055 ± 0.0011 → nothing ; +0.0027 ± 0.0006 → nothing | nothing | +0.0066 ± 0.0012 → nothing ; +0.0065 ± 0.0009 → nothing ; +0.0094 ± 0.0007 → nothing, NEAR THE FLOOR ; +0.0093 ± 0.0004 → nothing, NEAR THE FLOOR | nothing (NEAR THE FLOOR) | **no difference shown** |
| `kreitner` minus `nullcurves` | +0.0020 ± 0.0010 → nothing ; -0.0004 ± 0.0013 → nothing ; +0.0021 ± 0.0005 → nothing ; -0.0003 ± 0.0008 → nothing | nothing | +0.0131 ± 0.0032 → **up** ; +0.0081 ± 0.0026 → nothing ; +0.0120 ± 0.0030 → **up** ; +0.0071 ± 0.0024 → nothing | **the two trainings differ** | **it depends on the training** |
| `kreitnerstroke` minus `kreitner` | -0.0013 ± 0.0015 → nothing ; -0.0013 ± 0.0005 → nothing | nothing | -0.0034 ± 0.0014 → nothing ; -0.0023 ± 0.0012 → nothing | nothing | **no difference shown** |
| `g1lumen_units_inner` minus `kreitnerstroke` | -0.0002 ± 0.0007 → nothing ; +0.0010 ± 0.0007 → nothing | nothing | +0.0019 ± 0.0017 → nothing ; +0.0046 ± 0.0007 → nothing | nothing | **no difference shown** |
| `g1_units_inner` minus `kreitnerstroke` | -0.0044 ± 0.0005 → nothing ; -0.0017 ± 0.0004 → nothing | nothing | -0.0048 ± 0.0008 → nothing ; -0.0046 ± 0.0011 → nothing | nothing | **no difference shown** |

### Over k (4.6)

| set against scratch | statement at k = 1 | k = 5 | k = 20 | carried | readings carried at 0.002 | at 0.0003 |
|---|---|---|---|---|---|---|
| `nullcurves` | helps | it depends on the training | no difference shown | at one k only | carried, up | at one k only |
| `kreitner` | helps | helps | it depends on the rate | carried, up | carried, up | carried, up |
| `g1lumen_units_inner` | helps | helps | it depends on the rate | carried, up | carried, up | carried, up |
| `g1_units_inner` | helps | helps | no difference shown | carried, up | carried, up | carried, up |
| `kreitnerstroke` | helps | helps | no difference shown | carried, up | carried, up | carried, up |

| a minus b | statement at k = 1 | k = 5 | k = 20 | carried | readings carried at 0.002 | at 0.0003 |
|---|---|---|---|---|---|---|
| g1lumen_units_inner minus kreitner | it depends on the training | no difference shown | no difference shown | nothing | nothing | nothing |
| g1_units_inner minus kreitner | no difference shown | no difference shown | no difference shown | nothing | nothing | nothing |
| g1lumen_units_inner minus nullcurves | it depends on the training | it depends on the rate | it depends on the training | nothing | nothing | carried, up |
| g1_units_inner minus nullcurves | it depends on the training | no difference shown | no difference shown | nothing | nothing | nothing |
| g1lumen_units_inner minus g1_units_inner | it depends on the training | it depends on the training | no difference shown | nothing | nothing | nothing |
| kreitner minus nullcurves | it depends on the training | it depends on the training | it depends on the training | nothing | nothing | nothing |
| kreitnerstroke minus kreitner | no difference shown | no difference shown | no difference shown | nothing | nothing | nothing |
| g1lumen_units_inner minus kreitnerstroke | it depends on the training | no difference shown | no difference shown | nothing | nothing | nothing |
| g1_units_inner minus kreitnerstroke | no difference shown | no difference shown | no difference shown | nothing | nothing | nothing |

### The first test's cells made again (4.9)

45 of 45 cells that the first test also holds (scratch at 0.002; the first training of a start at 0.0003) are the first test's records again, field for field (threshold, select_score, per_image, summary, loss_first, loss_last, output_check, wider_grid, steps, lr, seed, train_ids, scored_ids).

## ROSE-1 superficial (Dice on the 5 validation images; NOT clean for the project's pictures, marked ‡)

### Before any real label (k = 0): each saved network on the validation part, at the threshold of its own record

| saved network | Dice | threshold | marked share | largest difference to its own development record | the first test's reading again |
|---|---|---|---|---|---|
| `nullcurves` | 0.4991 | 0.45 | 0.080 | 0 | yes |
| `kreitner` | 0.6676 | 0.5 | 0.215 | 0 | yes |
| `g1s_units_svc` ‡ | 0.6725 | 0.25 | 0.159 | 0 | yes |
| `r2_units_all_svc` ‡ | 0.6517 | 0.45 | 0.250 | 0 | yes |

### k = 1

Scores (mean ± SD over the draws; draw 0 / 1 / 2):

| arm | at 0.002 | at 0.0003 | thresholds 0.002 / 0.0003 | score on the k trained images 0.002 / 0.0003 | end loss 0.002 / 0.0003 | marked share 0.002 / 0.0003 |
|---|---|---|---|---|---|---|
| from scratch | not run | 0.7343 ± 0.0024 (0.7333 / 0.7325 / 0.7370) | – ; 0.5 / 0.55 / 0.5 | – / 0.7482 | – / 0.7252 | – / 0.176 |

A saved network minus training from scratch, paired on the draw:

| start | BOTH AT 0.002 | BOTH AT 0.0003 | the first test's unequal difference (start at 0.0003 minus scratch at 0.002) | chosen on the k images |
|---|---|---|---|---|
| `nullcurves` | not run | not run | not run | not run |
| `kreitner` | not run | not run | not run | not run |
| `g1s_units_svc` ‡ | not run | not run | not run | not run |
| `r2_units_all_svc` ‡ | not run | not run | not run | not run |

What the rule says of each SET (4.3, 4.4), and what its two trainings lie apart (training 1 minus training 2, same rate and draw):

| set | reading at 0.002 | reading at 0.0003 | STATEMENT | chosen on the k images | two trainings apart at 0.002 | at 0.0003 | before any label |
|---|---|---|---|---|---|---|---|
| `nullcurves` | incomplete (–) | incomplete (–) | **incomplete (ONE TRAINING)** | incomplete (–) | one training | one training | – |
| `kreitner` | incomplete (–) | incomplete (–) | **incomplete (ONE TRAINING)** | incomplete (–) | one training | one training | – |
| `g1s_units_svc` ‡ | incomplete (–) | incomplete (–) | **incomplete (ONE TRAINING)** | incomplete (–) | one training | one training | – |
| `r2_units_all_svc` ‡ | incomplete (–) | incomplete (–) | **incomplete (ONE TRAINING)** | incomplete (–) | one training | one training | – |

The rate by itself: an arm at 0.002 minus the same arm at 0.0003 (from scratch: the yardstick), and which rate the k training images choose:

| arm | 0.002 minus 0.0003 | draws in which the k images choose 0.002 | draws in which the chosen rate is the higher on the validation part | draws in which 0.002 is the higher on the validation part |
|---|---|---|---|---|
| from scratch | not run | – | – | – |

### k = 5

Scores (mean ± SD over the draws; draw 0 / 1 / 2):

| arm | at 0.002 | at 0.0003 | thresholds 0.002 / 0.0003 | score on the k trained images 0.002 / 0.0003 | end loss 0.002 / 0.0003 | marked share 0.002 / 0.0003 |
|---|---|---|---|---|---|---|
| from scratch | 0.7535 ± 0.0015 (0.7517 / 0.7544 / 0.7544) | 0.7413 ± 0.0026 (0.7388 / 0.7411 / 0.7439) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.7741 / 0.7611 | 0.5514 / 0.6883 | 0.183 / 0.187 |
| `nullcurves` | 0.7587 ± 0.0006 (0.7581 / 0.7585 / 0.7593) | 0.7440 ± 0.0010 (0.7429 / 0.7440 / 0.7450) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.7784 / 0.7644 | 0.5389 / 0.5671 | 0.179 / 0.180 |
| `kreitner` | 0.7613 ± 0.0002 (0.7613 / 0.7615 / 0.7611) | 0.7510 ± 0.0009 (0.7516 / 0.7500 / 0.7514) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.7821 / 0.7706 | 0.5333 / 0.5535 | 0.180 / 0.181 |
| `g1s_units_svc` ‡ | 0.7534 ± 0.0005 (0.7539 / 0.7529 / 0.7535) | 0.7337 ± 0.0005 (0.7335 / 0.7342 / 0.7334) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.7737 / 0.7558 | 0.5449 / 0.5807 | 0.181 / 0.181 |
| `r2_units_all_svc` ‡ | 0.7576 ± 0.0008 (0.7576 / 0.7568 / 0.7584) | 0.7465 ± 0.0010 (0.7471 / 0.7470 / 0.7453) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.7779 / 0.7655 | 0.5382 / 0.5626 | 0.181 / 0.177 |

A saved network minus training from scratch, paired on the draw:

| start | BOTH AT 0.002 | BOTH AT 0.0003 | the first test's unequal difference (start at 0.0003 minus scratch at 0.002) | chosen on the k images |
|---|---|---|---|---|
| `nullcurves` | +0.0051 ± 0.0011 (+0.0064 / +0.0041 / +0.0049) [Left out of this copy: the range without one picture of ROSE-1.] → nothing (the mean is under the floor of 0.010) | +0.0027 ± 0.0016 (+0.0042 / +0.0029 / +0.0011) [Left out of this copy: the range without one picture of ROSE-1.] → nothing (the mean is under the floor of 0.010) | -0.0096 ± 0.0008 (-0.0088 / -0.0104 / -0.0094) [Left out of this copy: the range without one picture of ROSE-1.] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | +0.0051 ± 0.0011 → nothing |
| `kreitner` | +0.0078 ± 0.0016 (+0.0096 / +0.0071 / +0.0067) [Left out of this copy: the range without one picture of ROSE-1.] → nothing (the mean is under the floor of 0.010) | +0.0097 ± 0.0028 (+0.0129 / +0.0089 / +0.0075) [Left out of this copy: the range without one picture of ROSE-1.] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | -0.0025 ± 0.0022 (-0.0001 / -0.0045 / -0.0030) [Left out of this copy: the range without one picture of ROSE-1.] → nothing (the mean is under the floor of 0.010) | +0.0078 ± 0.0016 → nothing |
| `g1s_units_svc` ‡ | -0.0001 ± 0.0020 (+0.0022 / -0.0015 / -0.0009) [Left out of this copy: the range without one picture of ROSE-1.] → nothing (the draws do not agree in sign) | -0.0076 ± 0.0027 (-0.0053 / -0.0069 / -0.0106) [Left out of this copy: the range without one picture of ROSE-1.] → nothing (the mean is under the floor of 0.010) | -0.0198 ± 0.0014 (-0.0183 / -0.0202 / -0.0210) [Left out of this copy: the range without one picture of ROSE-1.] → **down** | -0.0001 ± 0.0020 → nothing |
| `r2_units_all_svc` ‡ | +0.0041 ± 0.0018 (+0.0058 / +0.0023 / +0.0040) [Left out of this copy: the range without one picture of ROSE-1.] → nothing (the mean is under the floor of 0.010) | +0.0052 ± 0.0035 (+0.0084 / +0.0059 / +0.0014) [Left out of this copy: the range without one picture of ROSE-1.] → nothing (the mean is under the floor of 0.010) | -0.0070 ± 0.0023 (-0.0046 / -0.0074 / -0.0091) [Left out of this copy: the range without one picture of ROSE-1.] → nothing (the mean is under the floor of 0.010) | +0.0041 ± 0.0018 → nothing |

What the rule says of each SET (4.3, 4.4), and what its two trainings lie apart (training 1 minus training 2, same rate and draw):

| set | reading at 0.002 | reading at 0.0003 | STATEMENT | chosen on the k images | two trainings apart at 0.002 | at 0.0003 | before any label |
|---|---|---|---|---|---|---|---|
| `nullcurves` | nothing (+0.0051) | nothing (+0.0027) | **no difference shown (ONE TRAINING)** | nothing (+0.0051) | one training | one training | – |
| `kreitner` | nothing (+0.0078) | nothing (+0.0097) (NEAR THE FLOOR) | **no difference shown (ONE TRAINING)** | nothing (+0.0078) | one training | one training | – |
| `g1s_units_svc` ‡ | nothing (-0.0001) | nothing (-0.0076) | **no difference shown (ONE TRAINING)** | nothing (-0.0001) | one training | one training | – |
| `r2_units_all_svc` ‡ | nothing (+0.0041) | nothing (+0.0052) | **no difference shown (ONE TRAINING)** | nothing (+0.0041) | one training | one training | – |

The rate by itself: an arm at 0.002 minus the same arm at 0.0003 (from scratch: the yardstick), and which rate the k training images choose:

| arm | 0.002 minus 0.0003 | draws in which the k images choose 0.002 | draws in which the chosen rate is the higher on the validation part | draws in which 0.002 is the higher on the validation part |
|---|---|---|---|---|
| from scratch | +0.0123 ± 0.0016 (+0.0130 / +0.0133 / +0.0105) [Left out of this copy: the range without one picture of ROSE-1.] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves` | +0.0147 ± 0.0004 (+0.0152 / +0.0146 / +0.0144) [Left out of this copy: the range without one picture of ROSE-1.] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitner` | +0.0103 ± 0.0011 (+0.0097 / +0.0116 / +0.0097) [Left out of this copy: the range without one picture of ROSE-1.] → **up**, THIN | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1s_units_svc` ‡ | +0.0198 ± 0.0009 (+0.0204 / +0.0187 / +0.0202) [Left out of this copy: the range without one picture of ROSE-1.] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `r2_units_all_svc` ‡ | +0.0111 ± 0.0018 (+0.0105 / +0.0098 / +0.0131) [Left out of this copy: the range without one picture of ROSE-1.] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |

The first test's unequal difference in its two parts (a description; the sum is exact per draw):

| start (first training) | start at 0.0003 minus scratch at 0.002 | = start minus scratch, both at 0.0003 | + scratch at 0.0003 minus scratch at 0.002 |
|---|---|---|---|
| `nullcurves` | -0.0096 | +0.0027 | -0.0123 |
| `kreitner` | -0.0025 | +0.0097 | -0.0123 |
| `g1s_units_svc` ‡ | -0.0198 | -0.0076 | -0.0123 |
| `r2_units_all_svc` ‡ | -0.0070 | +0.0052 | -0.0123 |

One set minus another at the same rate (every pairing of their trainings: mean ± SD → reading; then the pair by 4.5):

| a minus b | pairings at 0.002 | pair at 0.002 | pairings at 0.0003 | pair at 0.0003 | STATEMENT |
|---|---|---|---|---|---|
| `g1s_units_svc` minus `kreitner` | -0.0079 ± 0.0006 → nothing | nothing | -0.0173 ± 0.0013 → **down** | **down** | **it depends on the rate** |
| `r2_units_all_svc` minus `kreitner` | -0.0038 ± 0.0010 → nothing | nothing | -0.0045 ± 0.0016 → nothing | nothing | **no difference shown** |
| `g1s_units_svc` minus `nullcurves` | -0.0052 ± 0.0009 → nothing | nothing | -0.0103 ± 0.0012 → **down**, THIN | **down** (THIN) | **it depends on the rate** |
| `r2_units_all_svc` minus `nullcurves` | -0.0011 ± 0.0006 → nothing | nothing | +0.0025 ± 0.0020 → nothing | nothing | **no difference shown** |
| `g1s_units_svc` minus `r2_units_all_svc` | -0.0041 ± 0.0007 → nothing | nothing | -0.0128 ± 0.0009 → **down** | **down** | **it depends on the rate** |
| `kreitner` minus `nullcurves` | +0.0027 ± 0.0008 → nothing | nothing | +0.0070 ± 0.0015 → nothing | nothing | **no difference shown** |

### The first test's cells made again (4.9)

15 of 15 cells that the first test also holds (scratch at 0.002; the first training of a start at 0.0003) are the first test's records again, field for field (threshold, select_score, per_image, summary, loss_first, loss_last, output_check, wider_grid, steps, lr, seed, train_ids, scored_ids).

### Start by rate, k = 1: this experiment (E3) beside the first test (E1) and the second experiment (E2)

A mean is named by the experiment whose records it is; † marks a difference between records of two experiments (a description, with the reading the same criteria would give).

| | from scratch | `nullcurves` | `kreitner` | `g1s_units_svc` ‡ | `r2_units_all_svc` ‡ |
|---|---|---|---|---|---|
| validation Dice at 0.0003 | 0.7343 (E3) | 0.7350 (E1) | 0.7427 (E1) | 0.7248 (E1) | 0.7387 (E1) |
| validation Dice at 0.002 | 0.7438 (E2) | 0.7495 (E2) | 0.7529 (E2) | 0.7436 (E2) | 0.7500 (E2) |
| what the higher rate gives | +0.0095 ± 0.0031 → nothing †, NEAR THE FLOOR | +0.0146 ± 0.0015 → **up** † | +0.0103 ± 0.0004 → **up** †, THIN | +0.0189 ± 0.0014 → **up** † | +0.0113 ± 0.0027 → **up** † |
| start minus scratch, both at 0.0003 | – | +0.0007 ± 0.0034 → nothing † | +0.0084 ± 0.0049 → nothing † | -0.0095 ± 0.0047 → nothing †, NEAR THE FLOOR | +0.0044 ± 0.0047 → nothing † |
| start minus scratch, both at 0.002 | – | +0.0058 ± 0.0026 → nothing | +0.0092 ± 0.0016 → nothing, NEAR THE FLOOR | -0.0001 ± 0.0016 → nothing | +0.0063 ± 0.0020 → nothing |
| the first test's difference (0.0003 against 0.002) | – | -0.0088 ± 0.0016 → nothing † | -0.0011 ± 0.0020 → nothing † | -0.0190 ± 0.0017 → **down** † | -0.0051 ± 0.0038 → nothing † |
| statement, if both readings are read | – | no difference shown | no difference shown | no difference shown | no difference shown |

### Start by rate, k = 5: this experiment (E3) beside the first test (E1) and the second experiment (E2)

A mean is named by the experiment whose records it is; † marks a difference between records of two experiments (a description, with the reading the same criteria would give).

| | from scratch | `nullcurves` | `kreitner` | `g1s_units_svc` ‡ | `r2_units_all_svc` ‡ |
|---|---|---|---|---|---|
| validation Dice at 0.0003 | 0.7413 (E3) | 0.7440 (E3) | 0.7510 (E3) | 0.7337 (E3) | 0.7465 (E3) |
| validation Dice at 0.002 | 0.7535 (E3) | 0.7587 (E3) | 0.7613 (E3) | 0.7534 (E3) | 0.7576 (E3) |
| what the higher rate gives | +0.0123 ± 0.0016 → **up** | +0.0147 ± 0.0004 → **up** | +0.0103 ± 0.0011 → **up**, THIN | +0.0198 ± 0.0009 → **up** | +0.0111 ± 0.0018 → **up** |
| start minus scratch, both at 0.0003 | – | +0.0027 ± 0.0016 → nothing | +0.0097 ± 0.0028 → nothing, NEAR THE FLOOR | -0.0076 ± 0.0027 → nothing | +0.0052 ± 0.0035 → nothing |
| start minus scratch, both at 0.002 | – | +0.0051 ± 0.0011 → nothing | +0.0078 ± 0.0016 → nothing | -0.0001 ± 0.0020 → nothing | +0.0041 ± 0.0018 → nothing |
| the first test's difference (0.0003 against 0.002) | – | -0.0096 ± 0.0008 → nothing, NEAR THE FLOOR | -0.0025 ± 0.0022 → nothing | -0.0198 ± 0.0014 → **down** | -0.0070 ± 0.0023 → nothing |
| statement, if both readings are read | – | no difference shown | no difference shown | no difference shown | no difference shown |

### Start by rate, k = 20: this experiment (E3) beside the first test (E1) and the second experiment (E2)

A mean is named by the experiment whose records it is; † marks a difference between records of two experiments (a description, with the reading the same criteria would give).

| | from scratch | `nullcurves` | `kreitner` | `g1s_units_svc` ‡ | `r2_units_all_svc` ‡ |
|---|---|---|---|---|---|
| validation Dice at 0.0003 | 0.7517 (E2) | 0.7496 (E1) | 0.7557 (E1) | 0.7434 (E1) | 0.7534 (E1) |
| validation Dice at 0.002 | 0.7615 (E2) | 0.7638 (E2) | 0.7658 (E2) | 0.7603 (E2) | 0.7634 (E2) |
| what the higher rate gives | +0.0098 ± 0.0018 → nothing, NEAR THE FLOOR | +0.0142 ± 0.0010 → **up** † | +0.0101 ± 0.0005 → **up** †, THIN | +0.0170 ± 0.0006 → **up** † | +0.0100 ± 0.0017 → **up** †, THIN |
| start minus scratch, both at 0.0003 | – | -0.0021 ± 0.0013 → nothing † | +0.0040 ± 0.0015 → nothing † | -0.0083 ± 0.0017 → nothing † | +0.0017 ± 0.0016 → nothing † |
| start minus scratch, both at 0.002 | – | +0.0023 ± 0.0004 → nothing | +0.0043 ± 0.0007 → nothing | -0.0012 ± 0.0005 → nothing | +0.0019 ± 0.0010 → nothing |
| the first test's difference (0.0003 against 0.002) | – | -0.0119 ± 0.0006 → **down** † | -0.0058 ± 0.0011 → nothing † | -0.0181 ± 0.0002 → **down** † | -0.0081 ± 0.0007 → nothing † |
| statement, if both readings are read | – | no difference shown | no difference shown | no difference shown | no difference shown |

## Giarratano (Dice on the 9 validation regions; NOT clean for the project's pictures, marked ‡)

### Before any real label (k = 0): each saved network on the validation part, at the threshold of its own record

| saved network | Dice | threshold | marked share | largest difference to its own development record | the first test's reading again |
|---|---|---|---|---|---|
| `nullcurves` | 0.8261 | 0.5 | 0.437 | 0 | yes |
| `kreitner` | 0.8226 | 0.5 | 0.384 | 0 | yes |
| `g1_units_svc` ‡ | 0.8434 | 0.2 | 0.431 | 0 | yes |
| `g1_sprouts_svc` ‡ | 0.8421 | 0.3 | 0.451 | 0 | yes |

### k = 5

Scores (mean ± SD over the draws; draw 0 / 1 / 2):

| arm | at 0.002 | at 0.0003 | thresholds 0.002 / 0.0003 | score on the k trained images 0.002 / 0.0003 | end loss 0.002 / 0.0003 | marked share 0.002 / 0.0003 |
|---|---|---|---|---|---|---|
| from scratch | 0.8356 ± 0.0320 (0.8124 / 0.8721 / 0.8221) | 0.8266 ± 0.0336 (0.8022 / 0.8649 / 0.8127) | 0.5 / 0.45 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.8952 / 0.8865 | 0.4024 / 0.5391 | 0.458 / 0.460 |
| `nullcurves` | 0.8408 ± 0.0311 (0.8156 / 0.8756 / 0.8311) | 0.8402 ± 0.0238 (0.8203 / 0.8666 / 0.8338) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.45 / 0.5 | 0.8993 / 0.8895 | 0.3850 / 0.4123 | 0.449 / 0.448 |
| `kreitner` | 0.8329 ± 0.0262 (0.8127 / 0.8624 / 0.8234) | 0.8472 ± 0.0150 (0.8299 / 0.8562 / 0.8554) | 0.5 / 0.45 / 0.5 ; 0.5 / 0.4 / 0.5 | 0.8970 / 0.8902 | 0.3776 / 0.4006 | 0.458 / 0.444 |
| `g1_units_svc` ‡ | 0.8378 ± 0.0264 (0.8151 / 0.8668 / 0.8316) | 0.8470 ± 0.0267 (0.8161 / 0.8614 / 0.8634) | 0.5 / 0.35 / 0.5 ; 0.5 / 0.35 / 0.5 | 0.8937 / 0.8894 | 0.3914 / 0.4062 | 0.458 / 0.437 |
| `g1_sprouts_svc` ‡ | 0.8406 ± 0.0307 (0.8153 / 0.8747 / 0.8319) | 0.8658 ± 0.0096 (0.8553 / 0.8680 / 0.8742) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.4 / 0.5 | 0.8984 / 0.8915 | 0.3892 / 0.4053 | 0.452 / 0.426 |

A saved network minus training from scratch, paired on the draw:

| start | BOTH AT 0.002 | BOTH AT 0.0003 | the first test's unequal difference (start at 0.0003 minus scratch at 0.002) | chosen on the k images |
|---|---|---|---|---|
| `nullcurves` | +0.0052 ± 0.0033 (+0.0032 / +0.0035 / +0.0090) [+0.0034 to +0.0060] → nothing (the mean is under the floor of 0.010) | +0.0136 ± 0.0104 (+0.0181 / +0.0017 / +0.0211) [+0.0092 to +0.0154] → **up**, THIN | +0.0047 ± 0.0090 (+0.0079 / -0.0055 / +0.0117) [-0.0000 to +0.0066] → nothing (the draws do not agree in sign) | +0.0052 ± 0.0033 → nothing |
| `kreitner` | -0.0027 ± 0.0061 (+0.0003 / -0.0097 / +0.0013) [-0.0039 to -0.0011] → nothing (the draws do not agree in sign) | +0.0206 ± 0.0264 (+0.0277 / -0.0087 / +0.0427) [+0.0122 to +0.0232] → nothing (the draws do not agree in sign) | +0.0116 ± 0.0251 (+0.0175 / -0.0159 / +0.0333) [+0.0030 to +0.0143] → nothing (the draws do not agree in sign) | -0.0027 ± 0.0061 → nothing |
| `g1_units_svc` ‡ | +0.0023 ± 0.0074 (+0.0027 / -0.0054 / +0.0095) [+0.0010 to +0.0029] → nothing (the draws do not agree in sign) | +0.0204 ± 0.0277 (+0.0139 / -0.0035 / +0.0507) [+0.0106 to +0.0226] → nothing (the draws do not agree in sign) | +0.0114 ± 0.0268 (+0.0037 / -0.0107 / +0.0413) [+0.0013 to +0.0135] → nothing (the draws do not agree in sign) | +0.0023 ± 0.0074 → nothing |
| `g1_sprouts_svc` ‡ | +0.0051 ± 0.0041 (+0.0028 / +0.0026 / +0.0098) [+0.0029 to +0.0058] → nothing (the mean is under the floor of 0.010) | +0.0392 ± 0.0316 (+0.0531 / +0.0031 / +0.0615) [+0.0249 to +0.0437] → **up** | +0.0303 ± 0.0302 (+0.0429 / -0.0042 / +0.0521) [+0.0156 to +0.0345] → nothing (the draws do not agree in sign) | +0.0051 ± 0.0041 → nothing |

What the rule says of each SET (4.3, 4.4), and what its two trainings lie apart (training 1 minus training 2, same rate and draw):

| set | reading at 0.002 | reading at 0.0003 | STATEMENT | chosen on the k images | two trainings apart at 0.002 | at 0.0003 | before any label |
|---|---|---|---|---|---|---|---|
| `nullcurves` | nothing (+0.0052) | **up** (+0.0136) (THIN) | **it depends on the rate (ONE TRAINING)** | nothing (+0.0052) | one training | one training | – |
| `kreitner` | nothing (-0.0027) | nothing (+0.0206) | **no difference shown (ONE TRAINING)** | nothing (-0.0027) | one training | one training | – |
| `g1_units_svc` ‡ | nothing (+0.0023) | nothing (+0.0204) | **no difference shown (ONE TRAINING)** | nothing (+0.0023) | one training | one training | – |
| `g1_sprouts_svc` ‡ | nothing (+0.0051) | **up** (+0.0392) | **it depends on the rate (ONE TRAINING)** | nothing (+0.0051) | one training | one training | – |

The rate by itself: an arm at 0.002 minus the same arm at 0.0003 (from scratch: the yardstick), and which rate the k training images choose:

| arm | 0.002 minus 0.0003 | draws in which the k images choose 0.002 | draws in which the chosen rate is the higher on the validation part | draws in which 0.002 is the higher on the validation part |
|---|---|---|---|---|
| from scratch | +0.0090 ± 0.0016 (+0.0102 / +0.0072 / +0.0094) [+0.0079 to +0.0093] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves` | +0.0005 ± 0.0074 (-0.0047 / +0.0090 / -0.0027) [-0.0007 to +0.0034] → nothing (the draws do not agree in sign) | 3 of 3 | 1 of 3 | 1 of 3 |
| `kreitner` | -0.0143 ± 0.0193 (-0.0171 / +0.0062 / -0.0321) [-0.0168 to -0.0066] → nothing (the draws do not agree in sign) | 3 of 3 | 1 of 3 | 1 of 3 |
| `g1_units_svc` ‡ | -0.0091 ± 0.0198 (-0.0010 / +0.0054 / -0.0317) [-0.0109 to +0.0001] → nothing (the draws do not agree in sign) | 3 of 3 | 1 of 3 | 1 of 3 |
| `g1_sprouts_svc` ‡ | -0.0252 ± 0.0277 (-0.0400 / +0.0068 / -0.0423) [-0.0290 to -0.0112] → nothing (the draws do not agree in sign) | 3 of 3 | 1 of 3 | 1 of 3 |

The first test's unequal difference in its two parts (a description; the sum is exact per draw):

| start (first training) | start at 0.0003 minus scratch at 0.002 | = start minus scratch, both at 0.0003 | + scratch at 0.0003 minus scratch at 0.002 |
|---|---|---|---|
| `nullcurves` | +0.0047 | +0.0136 | -0.0090 |
| `kreitner` | +0.0116 | +0.0206 | -0.0090 |
| `g1_units_svc` ‡ | +0.0114 | +0.0204 | -0.0090 |
| `g1_sprouts_svc` ‡ | +0.0303 | +0.0392 | -0.0090 |

One set minus another at the same rate (every pairing of their trainings: mean ± SD → reading; then the pair by 4.5):

| a minus b | pairings at 0.002 | pair at 0.002 | pairings at 0.0003 | pair at 0.0003 | STATEMENT |
|---|---|---|---|---|---|
| `g1_units_svc` minus `kreitner` | +0.0050 ± 0.0030 → nothing | nothing | -0.0002 ± 0.0118 → nothing | nothing | **no difference shown** |
| `g1_sprouts_svc` minus `kreitner` | +0.0078 ± 0.0049 → nothing | nothing | +0.0186 ± 0.0068 → **up** | **up** | **it depends on the rate** |
| `g1_units_svc` minus `nullcurves` | -0.0029 ± 0.0051 → nothing | nothing | +0.0067 ± 0.0198 → nothing | nothing | **no difference shown** |
| `g1_sprouts_svc` minus `nullcurves` | -0.0001 ± 0.0008 → nothing | nothing | +0.0256 ± 0.0211 → **up** | **up** | **it depends on the rate** |
| `g1_units_svc` minus `g1_sprouts_svc` | -0.0028 ± 0.0045 → nothing | nothing | -0.0188 ± 0.0177 → **down** | **down** | **it depends on the rate** |
| `kreitner` minus `nullcurves` | -0.0079 ± 0.0051 → nothing | nothing | +0.0069 ± 0.0162 → nothing | nothing | **no difference shown** |

### The first test's cells made again (4.9)

15 of 15 cells that the first test also holds (scratch at 0.002; the first training of a start at 0.0003) are the first test's records again, field for field (threshold, select_score, per_image, summary, loss_first, loss_last, output_check, wider_grid, steps, lr, seed, train_ids, scored_ids).

### Start by rate, k = 1: this experiment (E3) beside the first test (E1) and the second experiment (E2)

A mean is named by the experiment whose records it is; † marks a difference between records of two experiments (a description, with the reading the same criteria would give).

| | from scratch | `nullcurves` | `kreitner` | `g1_units_svc` ‡ | `g1_sprouts_svc` ‡ |
|---|---|---|---|---|---|
| validation Dice at 0.0003 | not run | 0.7795 (E1) | 0.8173 (E1) | 0.8317 (E1) | 0.8322 (E1) |
| validation Dice at 0.002 | 0.7736 (E2) | 0.7741 (E2) | 0.7606 (E2) | 0.7920 (E2) | 0.7843 (E2) |
| what the higher rate gives | – | -0.0055 ± 0.0051 → nothing † | -0.0567 ± 0.0483 → **down** † | -0.0397 ± 0.0329 → **down** † | -0.0478 ± 0.0113 → **down** † |
| start minus scratch, both at 0.0003 | – | not run | not run | not run | not run |
| start minus scratch, both at 0.002 | – | +0.0005 ± 0.0173 → nothing | -0.0129 ± 0.0066 → nothing | +0.0184 ± 0.0168 → **up** | +0.0108 ± 0.0239 → nothing |
| the first test's difference (0.0003 against 0.002) | – | +0.0060 ± 0.0123 → nothing † | +0.0437 ± 0.0428 → **up** † | +0.0582 ± 0.0489 → **up** † | +0.0586 ± 0.0346 → **up** † |
| statement, if both readings are read | – | incomplete | incomplete | incomplete | incomplete |

### Start by rate, k = 5: this experiment (E3) beside the first test (E1) and the second experiment (E2)

A mean is named by the experiment whose records it is; † marks a difference between records of two experiments (a description, with the reading the same criteria would give).

| | from scratch | `nullcurves` | `kreitner` | `g1_units_svc` ‡ | `g1_sprouts_svc` ‡ |
|---|---|---|---|---|---|
| validation Dice at 0.0003 | 0.8266 (E3) | 0.8402 (E3) | 0.8472 (E3) | 0.8470 (E3) | 0.8658 (E3) |
| validation Dice at 0.002 | 0.8356 (E3) | 0.8408 (E3) | 0.8329 (E3) | 0.8378 (E3) | 0.8406 (E3) |
| what the higher rate gives | +0.0090 ± 0.0016 → nothing | +0.0005 ± 0.0074 → nothing | -0.0143 ± 0.0193 → nothing | -0.0091 ± 0.0198 → nothing | -0.0252 ± 0.0277 → nothing |
| start minus scratch, both at 0.0003 | – | +0.0136 ± 0.0104 → **up**, THIN | +0.0206 ± 0.0264 → nothing | +0.0204 ± 0.0277 → nothing | +0.0392 ± 0.0316 → **up** |
| start minus scratch, both at 0.002 | – | +0.0052 ± 0.0033 → nothing | -0.0027 ± 0.0061 → nothing | +0.0023 ± 0.0074 → nothing | +0.0051 ± 0.0041 → nothing |
| the first test's difference (0.0003 against 0.002) | – | +0.0047 ± 0.0090 → nothing | +0.0116 ± 0.0251 → nothing | +0.0114 ± 0.0268 → nothing | +0.0303 ± 0.0302 → nothing |
| statement, if both readings are read | – | it depends on the rate | no difference shown | no difference shown | it depends on the rate |

### Start by rate, k = 20: this experiment (E3) beside the first test (E1) and the second experiment (E2)

A mean is named by the experiment whose records it is; † marks a difference between records of two experiments (a description, with the reading the same criteria would give).

| | from scratch | `nullcurves` | `kreitner` | `g1_units_svc` ‡ | `g1_sprouts_svc` ‡ |
|---|---|---|---|---|---|
| validation Dice at 0.0003 | 0.8747 (E2) | 0.8785 (E1) | 0.8788 (E1) | 0.8759 (E1) | 0.8809 (E1) |
| validation Dice at 0.002 | 0.8845 (E2) | 0.8840 (E2) | 0.8838 (E2) | 0.8805 (E2) | 0.8827 (E2) |
| what the higher rate gives | +0.0098 ± 0.0026 → nothing, NEAR THE FLOOR | +0.0055 ± 0.0008 → nothing † | +0.0050 ± 0.0013 → nothing † | +0.0046 ± 0.0012 → nothing † | +0.0018 ± 0.0005 → nothing † |
| start minus scratch, both at 0.0003 | – | +0.0038 ± 0.0037 → nothing † | +0.0041 ± 0.0027 → nothing † | +0.0012 ± 0.0032 → nothing † | +0.0062 ± 0.0027 → nothing † |
| start minus scratch, both at 0.002 | – | -0.0005 ± 0.0012 → nothing | -0.0007 ± 0.0012 → nothing | -0.0040 ± 0.0034 → nothing | -0.0018 ± 0.0017 → nothing |
| the first test's difference (0.0003 against 0.002) | – | -0.0060 ± 0.0020 → nothing † | -0.0057 ± 0.0017 → nothing † | -0.0086 ± 0.0022 → nothing † | -0.0036 ± 0.0016 → nothing † |
| statement, if both readings are read | – | no difference shown | no difference shown | no difference shown | no difference shown |

