# The package's report on the seeds 101 to 108 (eight judging eyes), per variant

**Against the check's own reports** (the same command on the study's patch):

- my report of U: every number of the four tables equal to the check's `base`: True
- my report of S: every number of the four tables equal to the check's `best`: True

**What the report prints of itself** (diagnostics; the report says: no score, a panel decides)

| | U | S | B* | B- | B0 |
|---|---|---|---|---|---|
| anatomy (49 quantities): mean within one tolerance / one to two / beyond two | 32 / 13 / 4 | 33 / 13 / 3 | 32 / 14 / 3 | 32 / 13 / 4 | 32 / 13 / 4 |
| image statistics (31) with the mean outside the real range | 0 | 0 | 0 | 0 | 0 |
| statistics outside the real range per eye | 6.12 | 5.38 | 5.62 | 5.75 | 5.88 |
| anatomical quantities equal to U in every eye to the last digit |  | 9 | 11 | 24 | 24 |
| image statistics equal to U in every eye to the last digit |  | 1 | 2 | 2 | 1 |

**S studied stage against U, anatomy scorecard**: quantities whose mean moves by more than half a tolerance: 1 of 49 (the largest shift of all: fovea_to_vessel_gt40um_dfd, -0.75 tolerances).

| quantity | target +- tolerance | U: mean (tolerances from target) | variant: mean (tolerances from target) | shift in tolerances | eyes that fall / rise | eyes beyond two tolerances: U -> variant |
|---|---|---|---|---|---|---|
| fovea_to_vessel_gt40um_dfd | 0.2295 +- 0.0425 | 0.2507 (+0.50) | 0.2188 (-0.25) | -0.75 | 7 / 1 | 1 -> 0 |

**S studied stage against U, image statistics**: statistics whose mean moves by more than half a real SD: 0 of 31 (the largest shift of all: fovea_to_wide_vessel_dfd, +0.41 real SDs).

**B* bounded with a slack of 0.3 against U, anatomy scorecard**: quantities whose mean moves by more than half a tolerance: 0 of 49 (the largest shift of all: fovea_to_vessel_gt60um_dfd, -0.21 tolerances).

**B* bounded with a slack of 0.3 against U, image statistics**: statistics whose mean moves by more than half a real SD: 1 of 31 (the largest shift of all: fovea_to_wide_vessel_dfd, +0.63 real SDs).

| statistic | real mean (SD), range | U: mean | variant: mean | shift in real SDs | eyes that fall / rise | eyes outside the real range: U -> variant | mean in range: U -> variant |
|---|---|---|---|---|---|---|---|
| fovea_to_wide_vessel_dfd | 0.3619 (0.0722), 0.2767 to 0.5355 | 0.4729 | 0.5181 | +0.63 | 3 / 5 | 6 -> 4 | True -> True |

**B- bounded, template -1 against U, anatomy scorecard**: quantities whose mean moves by more than half a tolerance: 0 of 49 (the largest shift of all: fovea_to_vessel_dfd, -0.07 tolerances).

**B- bounded, template -1 against U, image statistics**: statistics whose mean moves by more than half a real SD: 0 of 31 (the largest shift of all: caliber_p99_um, +0.38 real SDs).

**B0 bounded, template 0 against U, anatomy scorecard**: quantities whose mean moves by more than half a tolerance: 0 of 49 (the largest shift of all: fovea_to_vessel_dfd, -0.18 tolerances).

**B0 bounded, template 0 against U, image statistics**: statistics whose mean moves by more than half a real SD: 0 of 31 (the largest shift of all: fovea_to_wide_vessel_dfd, +0.32 real SDs).

**fovea_to_vessel_gt40um_dfd, eye by eye in the report** (target 0.2295 +- 0.0425)

| eye | U | S | B* | B- | B0 |
|---|---|---|---|---|---|
| seed101 | 0.254 | 0.214 | 0.229 | 0.253 | 0.254 |
| seed102 | 0.249 | 0.243 | 0.249 | 0.249 | 0.249 |
| seed103 | 0.254 | 0.255 | 0.254 | 0.255 | 0.255 |
| seed104 | 0.189 | 0.178 | 0.190 | 0.189 | 0.189 |
| seed105 | 0.269 | 0.210 | 0.269 | 0.269 | 0.269 |
| seed106 | 0.382 | 0.261 | 0.384 | 0.383 | 0.382 |
| seed107 | 0.171 | 0.171 | 0.165 | 0.171 | 0.171 |
| seed108 | 0.237 | 0.219 | 0.237 | 0.237 | 0.237 |
| eyes more than two tolerances too near | 0 | 0 | 0 | 0 | 0 |

**fovea_to_vessel_gt60um_dfd, eye by eye in the report** (target 0.3461 +- 0.0658)

| eye | U | S | B* | B- | B0 |
|---|---|---|---|---|---|
| seed101 | 0.520 | 0.515 | 0.519 | 0.520 | 0.520 |
| seed102 | 0.572 | 0.479 | 0.572 | 0.572 | 0.572 |
| seed103 | 0.595 | 0.596 | 0.595 | 0.595 | 0.595 |
| seed104 | 0.221 | 0.222 | 0.221 | 0.221 | 0.221 |
| seed105 | 0.426 | 0.429 | 0.429 | 0.426 | 0.426 |
| seed106 | 0.667 | 0.667 | 0.667 | 0.667 | 0.667 |
| seed107 | 0.460 | 0.319 | 0.345 | 0.460 | 0.460 |
| seed108 | 0.390 | 0.390 | 0.390 | 0.390 | 0.390 |
| eyes more than two tolerances too near | 0 | 0 | 0 | 0 | 0 |

