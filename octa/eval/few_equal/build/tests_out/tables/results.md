# The third few-label experiment: both arms at the same rate. Tables

Written 2026-12-04 11:28:15 UTC by `code/fe_tables.py` from 180 of 270 planned trainings and 0 readings before any label; addendum SHA-256 `0bbb0227df0e2b64f8dcc6e97d91eaeacb7d30609126f7e50f2cd8149d365c3d`; 1 version(s) of the code among the records. A point is 0.01 of a score. No composite score: every table is one test and one k.

How to read a cell: mean ± SD over the three draws (draw 0 / 1 / 2) [the range of the mean when one validation image is left out] → the reading by the rule of the addendum (4.1). THIN: an up or down that falls under the floor, or changes sign, without one image. NEAR THE FLOOR: a nothing with one sign and a mean above the spread that reaches the floor without one image. Validation parts only; no test part was opened, read, listed or scored.

Every record is a cell of the plan with the plan's images, steps, rate, seed and saved network; none was made under another addendum.

## OCTA-500 3 mm: large vessels (Dice on the 10 validation eyes; clean for the project's pictures)

### k = 1

Scores (mean ± SD over the draws; draw 0 / 1 / 2):

| arm | at 0.002 | at 0.0003 | thresholds 0.002 / 0.0003 | score on the k trained images 0.002 / 0.0003 | end loss 0.002 / 0.0003 | marked share 0.002 / 0.0003 |
|---|---|---|---|---|---|---|
| from scratch | 0.8100 ± 0.0100 (0.8000 / 0.8200 / 0.8100) | 0.8000 ± 0.0100 (0.7900 / 0.8100 / 0.8000) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `nullcurves`, training 1 | 0.8107 ± 0.0075 (0.8030 / 0.8180 / 0.8110) | 0.7993 ± 0.0117 (0.7890 / 0.8120 / 0.7970) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `nullcurves`, training 2 | 0.8097 ± 0.0110 (0.8010 / 0.8220 / 0.8060) | 0.8007 ± 0.0085 (0.7920 / 0.8090 / 0.8010) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `kreitner`, training 1 | 0.8107 ± 0.0091 (0.8010 / 0.8190 / 0.8120) | 0.8200 ± 0.0105 (0.8100 / 0.8310 / 0.8190) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `kreitner`, training 2 | 0.8100 ± 0.0115 (0.7980 / 0.8210 / 0.8110) | 0.8200 ± 0.0080 (0.8120 / 0.8280 / 0.8200) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `g1lumen_units_inner`, training 1 | 0.8300 ± 0.0111 (0.8200 / 0.8420 / 0.8280) | 0.8200 ± 0.0090 (0.8110 / 0.8290 / 0.8200) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `g1lumen_units_inner`, training 2 | 0.8300 ± 0.0105 (0.8190 / 0.8400 / 0.8310) | 0.8210 ± 0.0101 (0.8100 / 0.8300 / 0.8230) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `g1_units_inner`, training 1 | 0.8300 ± 0.0105 (0.8200 / 0.8410 / 0.8290) | 0.8200 ± 0.0095 (0.8100 / 0.8290 / 0.8210) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `g1_units_inner`, training 2 | 0.8103 ± 0.0090 (0.8010 / 0.8190 / 0.8110) | 0.7997 ± 0.0106 (0.7900 / 0.8110 / 0.7980) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `kreitnerstroke` | 0.7900 ± 0.0105 (0.7800 / 0.8010 / 0.7890) | 0.7800 ± 0.0105 (0.7690 / 0.7900 / 0.7810) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |

A saved network minus training from scratch, paired on the draw:

| start | BOTH AT 0.002 | BOTH AT 0.0003 | the first test's unequal difference (start at 0.0003 minus scratch at 0.002) | chosen on the k images |
|---|---|---|---|---|
| `nullcurves`, training 1 | +0.0007 ± 0.0025 (+0.0030 / -0.0020 / +0.0010) [+0.0007 to +0.0007] → nothing (the draws do not agree in sign) | -0.0007 ± 0.0025 (-0.0010 / +0.0020 / -0.0030) [-0.0007 to -0.0007] → nothing (the draws do not agree in sign) | -0.0107 ± 0.0025 (-0.0110 / -0.0080 / -0.0130) [-0.0107 to -0.0107] → **down** | +0.0007 ± 0.0025 → nothing |
| `nullcurves`, training 2 | -0.0003 ± 0.0032 (+0.0010 / +0.0020 / -0.0040) [-0.0003 to -0.0003] → nothing (the draws do not agree in sign) | +0.0007 ± 0.0015 (+0.0020 / -0.0010 / +0.0010) [+0.0007 to +0.0007] → nothing (the draws do not agree in sign) | – | -0.0003 ± 0.0032 → nothing |
| `kreitner`, training 1 | +0.0007 ± 0.0015 (+0.0010 / -0.0010 / +0.0020) [+0.0007 to +0.0007] → nothing (the draws do not agree in sign) | +0.0200 ± 0.0010 (+0.0200 / +0.0210 / +0.0190) [+0.0200 to +0.0200] → **up** | +0.0100 ± 0.0010 (+0.0100 / +0.0110 / +0.0090) [+0.0100 to +0.0100] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | +0.0007 ± 0.0015 → nothing |
| `kreitner`, training 2 | -0.0000 ± 0.0017 (-0.0020 / +0.0010 / +0.0010) [+0.0000 to +0.0000] → nothing (the draws do not agree in sign) | +0.0200 ± 0.0020 (+0.0220 / +0.0180 / +0.0200) [+0.0200 to +0.0200] → **up** | – | -0.0000 ± 0.0017 → nothing |
| `g1lumen_units_inner`, training 1 | +0.0200 ± 0.0020 (+0.0200 / +0.0220 / +0.0180) [+0.0200 to +0.0200] → **up** | +0.0200 ± 0.0010 (+0.0210 / +0.0190 / +0.0200) [+0.0200 to +0.0200] → **up** | +0.0100 ± 0.0010 (+0.0110 / +0.0090 / +0.0100) [+0.0100 to +0.0100] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | +0.0200 ± 0.0020 → **up** |
| `g1lumen_units_inner`, training 2 | +0.0200 ± 0.0010 (+0.0190 / +0.0200 / +0.0210) [+0.0200 to +0.0200] → **up** | +0.0210 ± 0.0017 (+0.0200 / +0.0200 / +0.0230) [+0.0210 to +0.0210] → **up** | – | +0.0200 ± 0.0010 → **up** |
| `g1_units_inner`, training 1 | +0.0200 ± 0.0010 (+0.0200 / +0.0210 / +0.0190) [+0.0200 to +0.0200] → **up** | +0.0200 ± 0.0010 (+0.0200 / +0.0190 / +0.0210) [+0.0200 to +0.0200] → **up** | +0.0100 ± 0.0010 (+0.0100 / +0.0090 / +0.0110) [+0.0100 to +0.0100] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | +0.0200 ± 0.0010 → **up** |
| `g1_units_inner`, training 2 | +0.0003 ± 0.0012 (+0.0010 / -0.0010 / +0.0010) [+0.0003 to +0.0003] → nothing (the draws do not agree in sign) | -0.0003 ± 0.0015 (+0.0000 / +0.0010 / -0.0020) [-0.0003 to -0.0003] → nothing (the draws do not agree in sign) | – | +0.0003 ± 0.0012 → nothing |
| `kreitnerstroke` | -0.0200 ± 0.0010 (-0.0200 / -0.0190 / -0.0210) [-0.0200 to -0.0200] → **down** | -0.0200 ± 0.0010 (-0.0210 / -0.0200 / -0.0190) [-0.0200 to -0.0200] → **down** | – | -0.0200 ± 0.0010 → **down** |

What the rule says of each SET (4.3, 4.4), and what its two trainings lie apart (training 1 minus training 2, same rate and draw):

| set | reading at 0.002 | reading at 0.0003 | STATEMENT | chosen on the k images | two trainings apart at 0.002 | at 0.0003 | before any label |
|---|---|---|---|---|---|---|---|
| `nullcurves` | nothing (+0.0007 ; -0.0003) | nothing (-0.0007 ; +0.0007) | **no difference shown** | nothing (+0.0007 ; -0.0003) | +0.0010 ± 0.0046 (+0.0020 / -0.0040 / +0.0050) | -0.0013 ± 0.0038 (-0.0030 / +0.0030 / -0.0040) | – |
| `kreitner` | nothing (+0.0007 ; -0.0000) | **up** (+0.0200 ; +0.0200) | **it depends on the rate** | nothing (+0.0007 ; -0.0000) | +0.0007 ± 0.0025 (+0.0030 / -0.0020 / +0.0010) | +0.0000 ± 0.0026 (-0.0020 / +0.0030 / -0.0010) | – |
| `g1lumen_units_inner` | **up** (+0.0200 ; +0.0200) | **up** (+0.0200 ; +0.0210) | **helps; no more than a saving of training time can be read (rule 7)** | **up** (+0.0200 ; +0.0200) | -0.0000 ± 0.0026 (+0.0010 / +0.0020 / -0.0030) | -0.0010 ± 0.0020 (+0.0010 / -0.0010 / -0.0030) | – |
| `g1_units_inner` | **the two trainings differ** (+0.0200 ; +0.0003) | **the two trainings differ** (+0.0200 ; -0.0003) | **it depends on the training** | **the two trainings differ** (+0.0200 ; +0.0003) | +0.0197 ± 0.0021 (+0.0190 / +0.0220 / +0.0180) | +0.0203 ± 0.0025 (+0.0200 / +0.0180 / +0.0230) | – |
| `kreitnerstroke` | **down** (-0.0200) | **down** (-0.0200) | **costs (ONE TRAINING)** | **down** (-0.0200) | one training | one training | – |

The rate by itself: an arm at 0.002 minus the same arm at 0.0003 (from scratch: the yardstick), and which rate the k training images choose:

| arm | 0.002 minus 0.0003 | draws in which the k images choose 0.002 | draws in which the chosen rate is the higher on the validation part | draws in which 0.002 is the higher on the validation part |
|---|---|---|---|---|
| from scratch | +0.0100 ± 0.0000 (+0.0100 / +0.0100 / +0.0100) [+0.0100 to +0.0100] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves`, training 1 | +0.0113 ± 0.0046 (+0.0140 / +0.0060 / +0.0140) [+0.0113 to +0.0113] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves`, training 2 | +0.0090 ± 0.0040 (+0.0090 / +0.0130 / +0.0050) [+0.0090 to +0.0090] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitner`, training 1 | -0.0093 ± 0.0025 (-0.0090 / -0.0120 / -0.0070) [-0.0093 to -0.0093] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 0 of 3 | 0 of 3 |
| `kreitner`, training 2 | -0.0100 ± 0.0036 (-0.0140 / -0.0070 / -0.0090) [-0.0100 to -0.0100] → **down** | 3 of 3 | 0 of 3 | 0 of 3 |
| `g1lumen_units_inner`, training 1 | +0.0100 ± 0.0026 (+0.0090 / +0.0130 / +0.0080) [+0.0100 to +0.0100] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1lumen_units_inner`, training 2 | +0.0090 ± 0.0010 (+0.0090 / +0.0100 / +0.0080) [+0.0090 to +0.0090] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1_units_inner`, training 1 | +0.0100 ± 0.0020 (+0.0100 / +0.0120 / +0.0080) [+0.0100 to +0.0100] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1_units_inner`, training 2 | +0.0107 ± 0.0025 (+0.0110 / +0.0080 / +0.0130) [+0.0107 to +0.0107] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitnerstroke` | +0.0100 ± 0.0017 (+0.0110 / +0.0110 / +0.0080) [+0.0100 to +0.0100] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |

The first test's unequal difference in its two parts (a description; the sum is exact per draw):

| start (first training) | start at 0.0003 minus scratch at 0.002 | = start minus scratch, both at 0.0003 | + scratch at 0.0003 minus scratch at 0.002 |
|---|---|---|---|
| `nullcurves`, training 1 | -0.0107 | -0.0007 | -0.0100 |
| `kreitner`, training 1 | +0.0100 | +0.0200 | -0.0100 |
| `g1lumen_units_inner`, training 1 | +0.0100 | +0.0200 | -0.0100 |
| `g1_units_inner`, training 1 | +0.0100 | +0.0200 | -0.0100 |

One set minus another at the same rate (every pairing of their trainings: mean ± SD → reading; then the pair by 4.5):

| a minus b | pairings at 0.002 | pair at 0.002 | pairings at 0.0003 | pair at 0.0003 | STATEMENT |
|---|---|---|---|---|---|
| `g1lumen_units_inner` minus `kreitner` | +0.0193 ± 0.0035 → **up** ; +0.0200 ± 0.0026 → **up** ; +0.0193 ± 0.0015 → **up** ; +0.0200 ± 0.0010 → **up** | **up** | +0.0000 ± 0.0017 → nothing ; +0.0000 ± 0.0010 → nothing ; +0.0010 ± 0.0026 → nothing ; +0.0010 ± 0.0026 → nothing | nothing | **it depends on the rate** |
| `g1_units_inner` minus `kreitner` | +0.0193 ± 0.0025 → **up** ; +0.0200 ± 0.0020 → **up** ; -0.0003 ± 0.0006 → nothing ; +0.0003 ± 0.0025 → nothing | **the two trainings differ** | +0.0000 ± 0.0020 → nothing ; +0.0000 ± 0.0017 → nothing ; -0.0203 ± 0.0006 → **down** ; -0.0203 ± 0.0029 → **down** | **the two trainings differ** | **it depends on the training** |
| `g1lumen_units_inner` minus `nullcurves` | +0.0193 ± 0.0040 → **up** ; +0.0203 ± 0.0015 → **up** ; +0.0193 ± 0.0031 → **up** ; +0.0203 ± 0.0040 → **up** | **up** | +0.0207 ± 0.0032 → **up** ; +0.0193 ± 0.0006 → **up** ; +0.0217 ± 0.0040 → **up** ; +0.0203 ± 0.0021 → **up** | **up** | **a better start** |
| `g1_units_inner` minus `nullcurves` | +0.0193 ± 0.0032 → **up** ; +0.0203 ± 0.0023 → **up** ; -0.0003 ± 0.0015 → nothing ; +0.0007 ± 0.0040 → nothing | **the two trainings differ** | +0.0207 ± 0.0035 → **up** ; +0.0193 ± 0.0012 → **up** ; +0.0003 ± 0.0012 → nothing ; -0.0010 ± 0.0026 → nothing | **the two trainings differ** | **it depends on the training** |
| `g1lumen_units_inner` minus `g1_units_inner` | +0.0000 ± 0.0010 → nothing ; +0.0197 ± 0.0031 → **up** ; +0.0000 ± 0.0017 → nothing ; +0.0197 ± 0.0015 → **up** | **the two trainings differ** | +0.0000 ± 0.0010 → nothing ; +0.0203 ± 0.0021 → **up** ; +0.0010 ± 0.0010 → nothing ; +0.0213 ± 0.0032 → **up** | **the two trainings differ** | **it depends on the training** |
| `kreitner` minus `nullcurves` | -0.0000 ± 0.0017 → nothing ; +0.0010 ± 0.0046 → nothing ; -0.0007 ± 0.0040 → nothing ; +0.0003 ± 0.0042 → nothing | nothing | +0.0207 ± 0.0015 → **up** ; +0.0193 ± 0.0023 → **up** ; +0.0207 ± 0.0040 → **up** ; +0.0193 ± 0.0006 → **up** | **up** | **it depends on the rate** |
| `kreitnerstroke` minus `kreitner` | -0.0207 ± 0.0025 → **down** ; -0.0200 ± 0.0020 → **down** | **down** | -0.0400 ± 0.0017 → **down** ; -0.0400 ± 0.0026 → **down** | **down** | **a worse start** |
| `g1lumen_units_inner` minus `kreitnerstroke` | +0.0400 ± 0.0010 → **up** ; +0.0400 ± 0.0017 → **up** | **up** | +0.0400 ± 0.0017 → **up** ; +0.0410 ± 0.0010 → **up** | **up** | **a better start** |
| `g1_units_inner` minus `kreitnerstroke` | +0.0400 ± 0.0000 → **up** ; +0.0203 ± 0.0021 → **up** | **up** | +0.0400 ± 0.0010 → **up** ; +0.0197 ± 0.0023 → **up** | **up** | **a better start** |

### k = 5

Scores (mean ± SD over the draws; draw 0 / 1 / 2):

| arm | at 0.002 | at 0.0003 | thresholds 0.002 / 0.0003 | score on the k trained images 0.002 / 0.0003 | end loss 0.002 / 0.0003 | marked share 0.002 / 0.0003 |
|---|---|---|---|---|---|---|
| from scratch | 0.8100 ± 0.0100 (0.8000 / 0.8200 / 0.8100) | 0.8000 ± 0.0100 (0.7900 / 0.8100 / 0.8000) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `nullcurves`, training 1 | 0.8107 ± 0.0075 (0.8030 / 0.8180 / 0.8110) | 0.7993 ± 0.0117 (0.7890 / 0.8120 / 0.7970) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `nullcurves`, training 2 | 0.8097 ± 0.0110 (0.8010 / 0.8220 / 0.8060) | 0.8007 ± 0.0085 (0.7920 / 0.8090 / 0.8010) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `kreitner`, training 1 | 0.8107 ± 0.0091 (0.8010 / 0.8190 / 0.8120) | 0.8200 ± 0.0105 (0.8100 / 0.8310 / 0.8190) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `kreitner`, training 2 | 0.8100 ± 0.0115 (0.7980 / 0.8210 / 0.8110) | 0.8200 ± 0.0080 (0.8120 / 0.8280 / 0.8200) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `g1lumen_units_inner`, training 1 | 0.8204 ± 0.0100 (0.8104 / 0.8304 / 0.8204) | 0.8200 ± 0.0090 (0.8110 / 0.8290 / 0.8200) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `g1lumen_units_inner`, training 2 | 0.8204 ± 0.0100 (0.8104 / 0.8304 / 0.8204) | 0.8210 ± 0.0101 (0.8100 / 0.8300 / 0.8230) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `g1_units_inner`, training 1 | 0.8300 ± 0.0105 (0.8200 / 0.8410 / 0.8290) | 0.8200 ± 0.0095 (0.8100 / 0.8290 / 0.8210) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `g1_units_inner`, training 2 | 0.8103 ± 0.0090 (0.8010 / 0.8190 / 0.8110) | 0.7997 ± 0.0106 (0.7900 / 0.8110 / 0.7980) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `kreitnerstroke` | 0.7900 ± 0.0105 (0.7800 / 0.8010 / 0.7890) | 0.7800 ± 0.0105 (0.7690 / 0.7900 / 0.7810) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |

A saved network minus training from scratch, paired on the draw:

| start | BOTH AT 0.002 | BOTH AT 0.0003 | the first test's unequal difference (start at 0.0003 minus scratch at 0.002) | chosen on the k images |
|---|---|---|---|---|
| `nullcurves`, training 1 | +0.0007 ± 0.0025 (+0.0030 / -0.0020 / +0.0010) [+0.0007 to +0.0007] → nothing (the draws do not agree in sign) | -0.0007 ± 0.0025 (-0.0010 / +0.0020 / -0.0030) [-0.0007 to -0.0007] → nothing (the draws do not agree in sign) | -0.0107 ± 0.0025 (-0.0110 / -0.0080 / -0.0130) [-0.0107 to -0.0107] → **down** | +0.0007 ± 0.0025 → nothing |
| `nullcurves`, training 2 | -0.0003 ± 0.0032 (+0.0010 / +0.0020 / -0.0040) [-0.0003 to -0.0003] → nothing (the draws do not agree in sign) | +0.0007 ± 0.0015 (+0.0020 / -0.0010 / +0.0010) [+0.0007 to +0.0007] → nothing (the draws do not agree in sign) | – | -0.0003 ± 0.0032 → nothing |
| `kreitner`, training 1 | +0.0007 ± 0.0015 (+0.0010 / -0.0010 / +0.0020) [+0.0007 to +0.0007] → nothing (the draws do not agree in sign) | +0.0200 ± 0.0010 (+0.0200 / +0.0210 / +0.0190) [+0.0200 to +0.0200] → **up** | +0.0100 ± 0.0010 (+0.0100 / +0.0110 / +0.0090) [+0.0100 to +0.0100] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | +0.0007 ± 0.0015 → nothing |
| `kreitner`, training 2 | -0.0000 ± 0.0017 (-0.0020 / +0.0010 / +0.0010) [+0.0000 to +0.0000] → nothing (the draws do not agree in sign) | +0.0200 ± 0.0020 (+0.0220 / +0.0180 / +0.0200) [+0.0200 to +0.0200] → **up** | – | -0.0000 ± 0.0017 → nothing |
| `g1lumen_units_inner`, training 1 | +0.0104 ± 0.0000 (+0.0104 / +0.0104 / +0.0104) [+0.0000 to +0.0116] → **up**, THIN | +0.0200 ± 0.0010 (+0.0210 / +0.0190 / +0.0200) [+0.0200 to +0.0200] → **up** | +0.0100 ± 0.0010 (+0.0110 / +0.0090 / +0.0100) [+0.0100 to +0.0100] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | +0.0104 ± 0.0000 → **up**, THIN |
| `g1lumen_units_inner`, training 2 | +0.0104 ± 0.0000 (+0.0104 / +0.0104 / +0.0104) [+0.0000 to +0.0116] → **up**, THIN | +0.0210 ± 0.0017 (+0.0200 / +0.0200 / +0.0230) [+0.0210 to +0.0210] → **up** | – | +0.0104 ± 0.0000 → **up**, THIN |
| `g1_units_inner`, training 1 | +0.0200 ± 0.0010 (+0.0200 / +0.0210 / +0.0190) [+0.0200 to +0.0200] → **up** | +0.0200 ± 0.0010 (+0.0200 / +0.0190 / +0.0210) [+0.0200 to +0.0200] → **up** | +0.0100 ± 0.0010 (+0.0100 / +0.0090 / +0.0110) [+0.0100 to +0.0100] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | +0.0200 ± 0.0010 → **up** |
| `g1_units_inner`, training 2 | +0.0003 ± 0.0012 (+0.0010 / -0.0010 / +0.0010) [+0.0003 to +0.0003] → nothing (the draws do not agree in sign) | -0.0003 ± 0.0015 (+0.0000 / +0.0010 / -0.0020) [-0.0003 to -0.0003] → nothing (the draws do not agree in sign) | – | +0.0003 ± 0.0012 → nothing |
| `kreitnerstroke` | -0.0200 ± 0.0010 (-0.0200 / -0.0190 / -0.0210) [-0.0200 to -0.0200] → **down** | -0.0200 ± 0.0010 (-0.0210 / -0.0200 / -0.0190) [-0.0200 to -0.0200] → **down** | – | -0.0200 ± 0.0010 → **down** |

What the rule says of each SET (4.3, 4.4), and what its two trainings lie apart (training 1 minus training 2, same rate and draw):

| set | reading at 0.002 | reading at 0.0003 | STATEMENT | chosen on the k images | two trainings apart at 0.002 | at 0.0003 | before any label |
|---|---|---|---|---|---|---|---|
| `nullcurves` | nothing (+0.0007 ; -0.0003) | nothing (-0.0007 ; +0.0007) | **no difference shown** | nothing (+0.0007 ; -0.0003) | +0.0010 ± 0.0046 (+0.0020 / -0.0040 / +0.0050) | -0.0013 ± 0.0038 (-0.0030 / +0.0030 / -0.0040) | – |
| `kreitner` | nothing (+0.0007 ; -0.0000) | **up** (+0.0200 ; +0.0200) | **it depends on the rate** | nothing (+0.0007 ; -0.0000) | +0.0007 ± 0.0025 (+0.0030 / -0.0020 / +0.0010) | +0.0000 ± 0.0026 (-0.0020 / +0.0030 / -0.0010) | – |
| `g1lumen_units_inner` | **up** (+0.0104 ; +0.0104) (THIN) | **up** (+0.0200 ; +0.0210) | **helps; no more than a saving of training time can be read (rule 7)** | **up** (+0.0104 ; +0.0104) | +0.0000 ± 0.0000 (+0.0000 / +0.0000 / +0.0000) | -0.0010 ± 0.0020 (+0.0010 / -0.0010 / -0.0030) | – |
| `g1_units_inner` | **the two trainings differ** (+0.0200 ; +0.0003) | **the two trainings differ** (+0.0200 ; -0.0003) | **it depends on the training** | **the two trainings differ** (+0.0200 ; +0.0003) | +0.0197 ± 0.0021 (+0.0190 / +0.0220 / +0.0180) | +0.0203 ± 0.0025 (+0.0200 / +0.0180 / +0.0230) | – |
| `kreitnerstroke` | **down** (-0.0200) | **down** (-0.0200) | **costs (ONE TRAINING)** | **down** (-0.0200) | one training | one training | – |

The rate by itself: an arm at 0.002 minus the same arm at 0.0003 (from scratch: the yardstick), and which rate the k training images choose:

| arm | 0.002 minus 0.0003 | draws in which the k images choose 0.002 | draws in which the chosen rate is the higher on the validation part | draws in which 0.002 is the higher on the validation part |
|---|---|---|---|---|
| from scratch | +0.0100 ± 0.0000 (+0.0100 / +0.0100 / +0.0100) [+0.0100 to +0.0100] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves`, training 1 | +0.0113 ± 0.0046 (+0.0140 / +0.0060 / +0.0140) [+0.0113 to +0.0113] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves`, training 2 | +0.0090 ± 0.0040 (+0.0090 / +0.0130 / +0.0050) [+0.0090 to +0.0090] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitner`, training 1 | -0.0093 ± 0.0025 (-0.0090 / -0.0120 / -0.0070) [-0.0093 to -0.0093] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 0 of 3 | 0 of 3 |
| `kreitner`, training 2 | -0.0100 ± 0.0036 (-0.0140 / -0.0070 / -0.0090) [-0.0100 to -0.0100] → **down** | 3 of 3 | 0 of 3 | 0 of 3 |
| `g1lumen_units_inner`, training 1 | +0.0004 ± 0.0010 (-0.0006 / +0.0014 / +0.0004) [-0.0100 to +0.0016] → nothing (the draws do not agree in sign) | 3 of 3 | 2 of 3 | 2 of 3 |
| `g1lumen_units_inner`, training 2 | -0.0006 ± 0.0017 (+0.0004 / +0.0004 / -0.0026) [-0.0110 to +0.0006] → nothing (the draws do not agree in sign) | 3 of 3 | 2 of 3 | 2 of 3 |
| `g1_units_inner`, training 1 | +0.0100 ± 0.0020 (+0.0100 / +0.0120 / +0.0080) [+0.0100 to +0.0100] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1_units_inner`, training 2 | +0.0107 ± 0.0025 (+0.0110 / +0.0080 / +0.0130) [+0.0107 to +0.0107] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitnerstroke` | +0.0100 ± 0.0017 (+0.0110 / +0.0110 / +0.0080) [+0.0100 to +0.0100] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |

The first test's unequal difference in its two parts (a description; the sum is exact per draw):

| start (first training) | start at 0.0003 minus scratch at 0.002 | = start minus scratch, both at 0.0003 | + scratch at 0.0003 minus scratch at 0.002 |
|---|---|---|---|
| `nullcurves`, training 1 | -0.0107 | -0.0007 | -0.0100 |
| `kreitner`, training 1 | +0.0100 | +0.0200 | -0.0100 |
| `g1lumen_units_inner`, training 1 | +0.0100 | +0.0200 | -0.0100 |
| `g1_units_inner`, training 1 | +0.0100 | +0.0200 | -0.0100 |

One set minus another at the same rate (every pairing of their trainings: mean ± SD → reading; then the pair by 4.5):

| a minus b | pairings at 0.002 | pair at 0.002 | pairings at 0.0003 | pair at 0.0003 | STATEMENT |
|---|---|---|---|---|---|
| `g1lumen_units_inner` minus `kreitner` | +0.0097 ± 0.0015 → nothing, NEAR THE FLOOR ; +0.0104 ± 0.0017 → **up**, THIN ; +0.0097 ± 0.0015 → nothing, NEAR THE FLOOR ; +0.0104 ± 0.0017 → **up**, THIN | **the two trainings differ** (NEAR THE FLOOR, THIN) | +0.0000 ± 0.0017 → nothing ; +0.0000 ± 0.0010 → nothing ; +0.0010 ± 0.0026 → nothing ; +0.0010 ± 0.0026 → nothing | nothing | **it depends on the training** |
| `g1_units_inner` minus `kreitner` | +0.0193 ± 0.0025 → **up** ; +0.0200 ± 0.0020 → **up** ; -0.0003 ± 0.0006 → nothing ; +0.0003 ± 0.0025 → nothing | **the two trainings differ** | +0.0000 ± 0.0020 → nothing ; +0.0000 ± 0.0017 → nothing ; -0.0203 ± 0.0006 → **down** ; -0.0203 ± 0.0029 → **down** | **the two trainings differ** | **it depends on the training** |
| `g1lumen_units_inner` minus `nullcurves` | +0.0097 ± 0.0025 → nothing, NEAR THE FLOOR ; +0.0107 ± 0.0032 → **up**, THIN ; +0.0097 ± 0.0025 → nothing, NEAR THE FLOOR ; +0.0107 ± 0.0032 → **up**, THIN | **the two trainings differ** (NEAR THE FLOOR, THIN) | +0.0207 ± 0.0032 → **up** ; +0.0193 ± 0.0006 → **up** ; +0.0217 ± 0.0040 → **up** ; +0.0203 ± 0.0021 → **up** | **up** | **it depends on the training** |
| `g1_units_inner` minus `nullcurves` | +0.0193 ± 0.0032 → **up** ; +0.0203 ± 0.0023 → **up** ; -0.0003 ± 0.0015 → nothing ; +0.0007 ± 0.0040 → nothing | **the two trainings differ** | +0.0207 ± 0.0035 → **up** ; +0.0193 ± 0.0012 → **up** ; +0.0003 ± 0.0012 → nothing ; -0.0010 ± 0.0026 → nothing | **the two trainings differ** | **it depends on the training** |
| `g1lumen_units_inner` minus `g1_units_inner` | -0.0096 ± 0.0010 → nothing, NEAR THE FLOOR ; +0.0101 ± 0.0012 → **up**, THIN ; -0.0096 ± 0.0010 → nothing, NEAR THE FLOOR ; +0.0101 ± 0.0012 → **up**, THIN | **the two trainings differ** (NEAR THE FLOOR, THIN) | +0.0000 ± 0.0010 → nothing ; +0.0203 ± 0.0021 → **up** ; +0.0010 ± 0.0010 → nothing ; +0.0213 ± 0.0032 → **up** | **the two trainings differ** | **it depends on the training** |
| `kreitner` minus `nullcurves` | -0.0000 ± 0.0017 → nothing ; +0.0010 ± 0.0046 → nothing ; -0.0007 ± 0.0040 → nothing ; +0.0003 ± 0.0042 → nothing | nothing | +0.0207 ± 0.0015 → **up** ; +0.0193 ± 0.0023 → **up** ; +0.0207 ± 0.0040 → **up** ; +0.0193 ± 0.0006 → **up** | **up** | **it depends on the rate** |
| `kreitnerstroke` minus `kreitner` | -0.0207 ± 0.0025 → **down** ; -0.0200 ± 0.0020 → **down** | **down** | -0.0400 ± 0.0017 → **down** ; -0.0400 ± 0.0026 → **down** | **down** | **a worse start** |
| `g1lumen_units_inner` minus `kreitnerstroke` | +0.0304 ± 0.0010 → **up** ; +0.0304 ± 0.0010 → **up** | **up** | +0.0400 ± 0.0017 → **up** ; +0.0410 ± 0.0010 → **up** | **up** | **a better start** |
| `g1_units_inner` minus `kreitnerstroke` | +0.0400 ± 0.0000 → **up** ; +0.0203 ± 0.0021 → **up** | **up** | +0.0400 ± 0.0010 → **up** ; +0.0197 ± 0.0023 → **up** | **up** | **a better start** |

### k = 20

Scores (mean ± SD over the draws; draw 0 / 1 / 2):

| arm | at 0.002 | at 0.0003 | thresholds 0.002 / 0.0003 | score on the k trained images 0.002 / 0.0003 | end loss 0.002 / 0.0003 | marked share 0.002 / 0.0003 |
|---|---|---|---|---|---|---|
| from scratch | 0.8100 ± 0.0100 (0.8000 / 0.8200 / 0.8100) | 0.8000 ± 0.0100 (0.7900 / 0.8100 / 0.8000) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `nullcurves`, training 1 | 0.8107 ± 0.0075 (0.8030 / 0.8180 / 0.8110) | 0.7993 ± 0.0117 (0.7890 / 0.8120 / 0.7970) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `nullcurves`, training 2 | 0.8097 ± 0.0110 (0.8010 / 0.8220 / 0.8060) | 0.8007 ± 0.0085 (0.7920 / 0.8090 / 0.8010) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `kreitner`, training 1 | 0.8107 ± 0.0091 (0.8010 / 0.8190 / 0.8120) | 0.8200 ± 0.0105 (0.8100 / 0.8310 / 0.8190) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `kreitner`, training 2 | 0.8100 ± 0.0115 (0.7980 / 0.8210 / 0.8110) | 0.8200 ± 0.0080 (0.8120 / 0.8280 / 0.8200) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `g1lumen_units_inner`, training 1 | 0.8300 ± 0.0111 (0.8200 / 0.8420 / 0.8280) | 0.8200 ± 0.0090 (0.8110 / 0.8290 / 0.8200) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `g1lumen_units_inner`, training 2 | 0.8300 ± 0.0105 (0.8190 / 0.8400 / 0.8310) | 0.8210 ± 0.0101 (0.8100 / 0.8300 / 0.8230) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `g1_units_inner`, training 1 | 0.8300 ± 0.0105 (0.8200 / 0.8410 / 0.8290) | 0.8200 ± 0.0095 (0.8100 / 0.8290 / 0.8210) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `g1_units_inner`, training 2 | 0.8103 ± 0.0090 (0.8010 / 0.8190 / 0.8110) | 0.7997 ± 0.0106 (0.7900 / 0.8110 / 0.7980) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |
| `kreitnerstroke` | 0.7900 ± 0.0105 (0.7800 / 0.8010 / 0.7890) | 0.7800 ± 0.0105 (0.7690 / 0.7900 / 0.7810) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9000 / 0.8500 | 0.3000 / 0.3000 | 0.100 / 0.100 |

A saved network minus training from scratch, paired on the draw:

| start | BOTH AT 0.002 | BOTH AT 0.0003 | the first test's unequal difference (start at 0.0003 minus scratch at 0.002) | chosen on the k images |
|---|---|---|---|---|
| `nullcurves`, training 1 | +0.0007 ± 0.0025 (+0.0030 / -0.0020 / +0.0010) [+0.0007 to +0.0007] → nothing (the draws do not agree in sign) | -0.0007 ± 0.0025 (-0.0010 / +0.0020 / -0.0030) [-0.0007 to -0.0007] → nothing (the draws do not agree in sign) | -0.0107 ± 0.0025 (-0.0110 / -0.0080 / -0.0130) [-0.0107 to -0.0107] → **down** | +0.0007 ± 0.0025 → nothing |
| `nullcurves`, training 2 | -0.0003 ± 0.0032 (+0.0010 / +0.0020 / -0.0040) [-0.0003 to -0.0003] → nothing (the draws do not agree in sign) | +0.0007 ± 0.0015 (+0.0020 / -0.0010 / +0.0010) [+0.0007 to +0.0007] → nothing (the draws do not agree in sign) | – | -0.0003 ± 0.0032 → nothing |
| `kreitner`, training 1 | +0.0007 ± 0.0015 (+0.0010 / -0.0010 / +0.0020) [+0.0007 to +0.0007] → nothing (the draws do not agree in sign) | +0.0200 ± 0.0010 (+0.0200 / +0.0210 / +0.0190) [+0.0200 to +0.0200] → **up** | +0.0100 ± 0.0010 (+0.0100 / +0.0110 / +0.0090) [+0.0100 to +0.0100] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | +0.0007 ± 0.0015 → nothing |
| `kreitner`, training 2 | -0.0000 ± 0.0017 (-0.0020 / +0.0010 / +0.0010) [+0.0000 to +0.0000] → nothing (the draws do not agree in sign) | +0.0200 ± 0.0020 (+0.0220 / +0.0180 / +0.0200) [+0.0200 to +0.0200] → **up** | – | -0.0000 ± 0.0017 → nothing |
| `g1lumen_units_inner`, training 1 | +0.0200 ± 0.0020 (+0.0200 / +0.0220 / +0.0180) [+0.0200 to +0.0200] → **up** | +0.0200 ± 0.0010 (+0.0210 / +0.0190 / +0.0200) [+0.0200 to +0.0200] → **up** | +0.0100 ± 0.0010 (+0.0110 / +0.0090 / +0.0100) [+0.0100 to +0.0100] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | +0.0200 ± 0.0020 → **up** |
| `g1lumen_units_inner`, training 2 | +0.0200 ± 0.0010 (+0.0190 / +0.0200 / +0.0210) [+0.0200 to +0.0200] → **up** | +0.0210 ± 0.0017 (+0.0200 / +0.0200 / +0.0230) [+0.0210 to +0.0210] → **up** | – | +0.0200 ± 0.0010 → **up** |
| `g1_units_inner`, training 1 | +0.0200 ± 0.0010 (+0.0200 / +0.0210 / +0.0190) [+0.0200 to +0.0200] → **up** | +0.0200 ± 0.0010 (+0.0200 / +0.0190 / +0.0210) [+0.0200 to +0.0200] → **up** | +0.0100 ± 0.0010 (+0.0100 / +0.0090 / +0.0110) [+0.0100 to +0.0100] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | +0.0200 ± 0.0010 → **up** |
| `g1_units_inner`, training 2 | +0.0003 ± 0.0012 (+0.0010 / -0.0010 / +0.0010) [+0.0003 to +0.0003] → nothing (the draws do not agree in sign) | -0.0003 ± 0.0015 (+0.0000 / +0.0010 / -0.0020) [-0.0003 to -0.0003] → nothing (the draws do not agree in sign) | – | +0.0003 ± 0.0012 → nothing |
| `kreitnerstroke` | -0.0200 ± 0.0010 (-0.0200 / -0.0190 / -0.0210) [-0.0200 to -0.0200] → **down** | -0.0200 ± 0.0010 (-0.0210 / -0.0200 / -0.0190) [-0.0200 to -0.0200] → **down** | – | -0.0200 ± 0.0010 → **down** |

What the rule says of each SET (4.3, 4.4), and what its two trainings lie apart (training 1 minus training 2, same rate and draw):

| set | reading at 0.002 | reading at 0.0003 | STATEMENT | chosen on the k images | two trainings apart at 0.002 | at 0.0003 | before any label |
|---|---|---|---|---|---|---|---|
| `nullcurves` | nothing (+0.0007 ; -0.0003) | nothing (-0.0007 ; +0.0007) | **no difference shown** | nothing (+0.0007 ; -0.0003) | +0.0010 ± 0.0046 (+0.0020 / -0.0040 / +0.0050) | -0.0013 ± 0.0038 (-0.0030 / +0.0030 / -0.0040) | – |
| `kreitner` | nothing (+0.0007 ; -0.0000) | **up** (+0.0200 ; +0.0200) | **it depends on the rate** | nothing (+0.0007 ; -0.0000) | +0.0007 ± 0.0025 (+0.0030 / -0.0020 / +0.0010) | +0.0000 ± 0.0026 (-0.0020 / +0.0030 / -0.0010) | – |
| `g1lumen_units_inner` | **up** (+0.0200 ; +0.0200) | **up** (+0.0200 ; +0.0210) | **helps; speaks for better use of labels (rule 7)** | **up** (+0.0200 ; +0.0200) | -0.0000 ± 0.0026 (+0.0010 / +0.0020 / -0.0030) | -0.0010 ± 0.0020 (+0.0010 / -0.0010 / -0.0030) | – |
| `g1_units_inner` | **the two trainings differ** (+0.0200 ; +0.0003) | **the two trainings differ** (+0.0200 ; -0.0003) | **it depends on the training** | **the two trainings differ** (+0.0200 ; +0.0003) | +0.0197 ± 0.0021 (+0.0190 / +0.0220 / +0.0180) | +0.0203 ± 0.0025 (+0.0200 / +0.0180 / +0.0230) | – |
| `kreitnerstroke` | **down** (-0.0200) | **down** (-0.0200) | **costs (ONE TRAINING)** | **down** (-0.0200) | one training | one training | – |

The rate by itself: an arm at 0.002 minus the same arm at 0.0003 (from scratch: the yardstick), and which rate the k training images choose:

| arm | 0.002 minus 0.0003 | draws in which the k images choose 0.002 | draws in which the chosen rate is the higher on the validation part | draws in which 0.002 is the higher on the validation part |
|---|---|---|---|---|
| from scratch | +0.0100 ± 0.0000 (+0.0100 / +0.0100 / +0.0100) [+0.0100 to +0.0100] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves`, training 1 | +0.0113 ± 0.0046 (+0.0140 / +0.0060 / +0.0140) [+0.0113 to +0.0113] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves`, training 2 | +0.0090 ± 0.0040 (+0.0090 / +0.0130 / +0.0050) [+0.0090 to +0.0090] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitner`, training 1 | -0.0093 ± 0.0025 (-0.0090 / -0.0120 / -0.0070) [-0.0093 to -0.0093] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 0 of 3 | 0 of 3 |
| `kreitner`, training 2 | -0.0100 ± 0.0036 (-0.0140 / -0.0070 / -0.0090) [-0.0100 to -0.0100] → **down** | 3 of 3 | 0 of 3 | 0 of 3 |
| `g1lumen_units_inner`, training 1 | +0.0100 ± 0.0026 (+0.0090 / +0.0130 / +0.0080) [+0.0100 to +0.0100] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1lumen_units_inner`, training 2 | +0.0090 ± 0.0010 (+0.0090 / +0.0100 / +0.0080) [+0.0090 to +0.0090] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1_units_inner`, training 1 | +0.0100 ± 0.0020 (+0.0100 / +0.0120 / +0.0080) [+0.0100 to +0.0100] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1_units_inner`, training 2 | +0.0107 ± 0.0025 (+0.0110 / +0.0080 / +0.0130) [+0.0107 to +0.0107] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitnerstroke` | +0.0100 ± 0.0017 (+0.0110 / +0.0110 / +0.0080) [+0.0100 to +0.0100] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |

The first test's unequal difference in its two parts (a description; the sum is exact per draw):

| start (first training) | start at 0.0003 minus scratch at 0.002 | = start minus scratch, both at 0.0003 | + scratch at 0.0003 minus scratch at 0.002 |
|---|---|---|---|
| `nullcurves`, training 1 | -0.0107 | -0.0007 | -0.0100 |
| `kreitner`, training 1 | +0.0100 | +0.0200 | -0.0100 |
| `g1lumen_units_inner`, training 1 | +0.0100 | +0.0200 | -0.0100 |
| `g1_units_inner`, training 1 | +0.0100 | +0.0200 | -0.0100 |

One set minus another at the same rate (every pairing of their trainings: mean ± SD → reading; then the pair by 4.5):

| a minus b | pairings at 0.002 | pair at 0.002 | pairings at 0.0003 | pair at 0.0003 | STATEMENT |
|---|---|---|---|---|---|
| `g1lumen_units_inner` minus `kreitner` | +0.0193 ± 0.0035 → **up** ; +0.0200 ± 0.0026 → **up** ; +0.0193 ± 0.0015 → **up** ; +0.0200 ± 0.0010 → **up** | **up** | +0.0000 ± 0.0017 → nothing ; +0.0000 ± 0.0010 → nothing ; +0.0010 ± 0.0026 → nothing ; +0.0010 ± 0.0026 → nothing | nothing | **it depends on the rate** |
| `g1_units_inner` minus `kreitner` | +0.0193 ± 0.0025 → **up** ; +0.0200 ± 0.0020 → **up** ; -0.0003 ± 0.0006 → nothing ; +0.0003 ± 0.0025 → nothing | **the two trainings differ** | +0.0000 ± 0.0020 → nothing ; +0.0000 ± 0.0017 → nothing ; -0.0203 ± 0.0006 → **down** ; -0.0203 ± 0.0029 → **down** | **the two trainings differ** | **it depends on the training** |
| `g1lumen_units_inner` minus `nullcurves` | +0.0193 ± 0.0040 → **up** ; +0.0203 ± 0.0015 → **up** ; +0.0193 ± 0.0031 → **up** ; +0.0203 ± 0.0040 → **up** | **up** | +0.0207 ± 0.0032 → **up** ; +0.0193 ± 0.0006 → **up** ; +0.0217 ± 0.0040 → **up** ; +0.0203 ± 0.0021 → **up** | **up** | **a better start** |
| `g1_units_inner` minus `nullcurves` | +0.0193 ± 0.0032 → **up** ; +0.0203 ± 0.0023 → **up** ; -0.0003 ± 0.0015 → nothing ; +0.0007 ± 0.0040 → nothing | **the two trainings differ** | +0.0207 ± 0.0035 → **up** ; +0.0193 ± 0.0012 → **up** ; +0.0003 ± 0.0012 → nothing ; -0.0010 ± 0.0026 → nothing | **the two trainings differ** | **it depends on the training** |
| `g1lumen_units_inner` minus `g1_units_inner` | +0.0000 ± 0.0010 → nothing ; +0.0197 ± 0.0031 → **up** ; +0.0000 ± 0.0017 → nothing ; +0.0197 ± 0.0015 → **up** | **the two trainings differ** | +0.0000 ± 0.0010 → nothing ; +0.0203 ± 0.0021 → **up** ; +0.0010 ± 0.0010 → nothing ; +0.0213 ± 0.0032 → **up** | **the two trainings differ** | **it depends on the training** |
| `kreitner` minus `nullcurves` | -0.0000 ± 0.0017 → nothing ; +0.0010 ± 0.0046 → nothing ; -0.0007 ± 0.0040 → nothing ; +0.0003 ± 0.0042 → nothing | nothing | +0.0207 ± 0.0015 → **up** ; +0.0193 ± 0.0023 → **up** ; +0.0207 ± 0.0040 → **up** ; +0.0193 ± 0.0006 → **up** | **up** | **it depends on the rate** |
| `kreitnerstroke` minus `kreitner` | -0.0207 ± 0.0025 → **down** ; -0.0200 ± 0.0020 → **down** | **down** | -0.0400 ± 0.0017 → **down** ; -0.0400 ± 0.0026 → **down** | **down** | **a worse start** |
| `g1lumen_units_inner` minus `kreitnerstroke` | +0.0400 ± 0.0010 → **up** ; +0.0400 ± 0.0017 → **up** | **up** | +0.0400 ± 0.0017 → **up** ; +0.0410 ± 0.0010 → **up** | **up** | **a better start** |
| `g1_units_inner` minus `kreitnerstroke` | +0.0400 ± 0.0000 → **up** ; +0.0203 ± 0.0021 → **up** | **up** | +0.0400 ± 0.0010 → **up** ; +0.0197 ± 0.0023 → **up** | **up** | **a better start** |

### Over k (4.6)

| set against scratch | statement at k = 1 | k = 5 | k = 20 | carried | readings carried at 0.002 | at 0.0003 |
|---|---|---|---|---|---|---|
| `nullcurves` | no difference shown | no difference shown | no difference shown | nothing | nothing | nothing |
| `kreitner` | it depends on the rate | it depends on the rate | it depends on the rate | nothing | nothing | carried, up |
| `g1lumen_units_inner` | helps | helps | helps | carried, up | carried, up | carried, up |
| `g1_units_inner` | it depends on the training | it depends on the training | it depends on the training | nothing | nothing | nothing |
| `kreitnerstroke` | costs | costs | costs | carried, down | carried, down | carried, down |

| a minus b | statement at k = 1 | k = 5 | k = 20 | carried | readings carried at 0.002 | at 0.0003 |
|---|---|---|---|---|---|---|
| g1lumen_units_inner minus kreitner | it depends on the rate | it depends on the training | it depends on the rate | nothing | carried, up | nothing |
| g1_units_inner minus kreitner | it depends on the training | it depends on the training | it depends on the training | nothing | nothing | nothing |
| g1lumen_units_inner minus nullcurves | a better start | it depends on the training | a better start | carried, up | carried, up | carried, up |
| g1_units_inner minus nullcurves | it depends on the training | it depends on the training | it depends on the training | nothing | nothing | nothing |
| g1lumen_units_inner minus g1_units_inner | it depends on the training | it depends on the training | it depends on the training | nothing | nothing | nothing |
| kreitner minus nullcurves | it depends on the rate | it depends on the rate | it depends on the rate | nothing | nothing | carried, up |
| kreitnerstroke minus kreitner | a worse start | a worse start | a worse start | carried, down | carried, down | carried, down |
| g1lumen_units_inner minus kreitnerstroke | a better start | a better start | a better start | carried, up | carried, up | carried, up |
| g1_units_inner minus kreitnerstroke | a better start | a better start | a better start | carried, up | carried, up | carried, up |

### The first test's cells made again (4.9)

0 of 45 cells that the first test also holds (scratch at 0.002; the first training of a start at 0.0003) are the first test's records again, field for field (threshold, select_score, per_image, summary, loss_first, loss_last, output_check, wider_grid, steps, lr, seed, train_ids, scored_ids). NOT IDENTICAL: k = 1, draw 0, scratch: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 1, draw 1, scratch: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 1, draw 2, scratch: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 1, draw 0, nullcurves: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 1, draw 1, nullcurves: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 1, draw 2, nullcurves: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 1, draw 0, kreitner: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 1, draw 1, kreitner: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 1, draw 2, kreitner: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 1, draw 0, g1lumen_units_inner: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 1, draw 1, g1lumen_units_inner: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 1, draw 2, g1lumen_units_inner: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 1, draw 0, g1_units_inner: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 1, draw 1, g1_units_inner: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 1, draw 2, g1_units_inner: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 5, draw 0, scratch: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 5, draw 1, scratch: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 5, draw 2, scratch: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 5, draw 0, nullcurves: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 5, draw 1, nullcurves: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 5, draw 2, nullcurves: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 5, draw 0, kreitner: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 5, draw 1, kreitner: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 5, draw 2, kreitner: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 5, draw 0, g1lumen_units_inner: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 5, draw 1, g1lumen_units_inner: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 5, draw 2, g1lumen_units_inner: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 5, draw 0, g1_units_inner: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 5, draw 1, g1_units_inner: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 5, draw 2, g1_units_inner: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 20, draw 0, scratch: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 20, draw 1, scratch: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 20, draw 2, scratch: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 20, draw 0, nullcurves: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 20, draw 1, nullcurves: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 20, draw 2, nullcurves: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 20, draw 0, kreitner: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 20, draw 1, kreitner: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 20, draw 2, kreitner: ['select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 20, draw 0, g1lumen_units_inner: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 20, draw 1, g1lumen_units_inner: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 20, draw 2, g1lumen_units_inner: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 20, draw 0, g1_units_inner: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 20, draw 1, g1_units_inner: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']; k = 20, draw 2, g1_units_inner: ['threshold', 'select_score', 'per_image', 'summary', 'loss_first', 'loss_last', 'output_check', 'wider_grid']

