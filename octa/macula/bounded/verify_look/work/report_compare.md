# The package's report on the seeds 101 to 108: U against B*

## 1. My reports against the colleague's kept reports

| report | file | cells | numbers that differ | largest absolute difference |
|---|---|---|---|---|
| U | anatomy_per_network.csv | 8 x 54 | 0 | 0 |
| U | anatomy_summary.csv | 49 x 11 | 0 | 0 |
| U | structure_per_network.csv | 8 x 32 | 0 | 0 |
| U | structure_summary.csv | 31 x 13 | 0 | 0 |
| Bs | anatomy_per_network.csv | 8 x 54 | 0 | 0 |
| Bs | anatomy_summary.csv | 49 x 11 | 0 | 0 |
| Bs | structure_per_network.csv | 8 x 32 | 0 | 0 |
| Bs | structure_summary.csv | 31 x 13 | 0 | 0 |

## 2. Anatomy scorecard (49 quantities)

- mean within one tolerance / one to two / beyond two: U 32 / 13 / 4, B* 32 / 14 / 3
- quantities whose MEAN of the eight eyes moves by more than half a tolerance: 0 (largest: fovea_to_vessel_gt60um_dfd, -0.21 tolerances)
- quantities in which AT LEAST ONE EYE moves by more than half a tolerance: 8; by more than one tolerance: 1
- quantities equal to U in every eye to the last digit: 11
- single eyes beyond two tolerances, counted over all quantities (a count of cells, no score): U 62, B* 62

Every quantity in which an eye moves by more than half a tolerance, or the mean by more than a quarter:

| quantity | target +- tolerance | U: mean (tolerances from target) | B*: mean (tolerances from target) | shift of the mean (tolerances) | eyes that move by more than 0.5 / 1 tolerance | largest move of one eye | eyes beyond two tolerances: U -> B* |
|---|---|---|---|---|---|---|---|
| fovea_to_vessel_gt60um_dfd | 0.3461 +- 0.0658 | 0.4814 (+2.06) | 0.4674 (+1.84) | -0.21 | 1 / 1 of 8 | seed107 -1.74 | 4 -> 4 |
| disc_circle_arteries_all | 11.23 +- 1.55 | 12.5 (+0.82) | 12.25 (+0.66) | -0.16 | 2 / 0 of 8 | seed104 -0.65 | 0 -> 0 |
| raphe_crossings_gt40um | 0 +- 1 | 0 (+0.00) | 0.125 (+0.12) | +0.12 | 1 / 0 of 8 | seed104 +1.00 | 0 -> 0 |
| disc_circle_veins_gt31um | 8.367 +- 1.11 | 10.38 (+1.81) | 10.25 (+1.70) | -0.11 | 1 / 0 of 8 | seed106 -0.90 | 4 -> 4 |
| disc_circle_arteries_gt31um | 9.233 +- 1.18 | 10.12 (+0.76) | 10 (+0.65) | -0.11 | 1 / 0 of 8 | seed108 -0.85 | 1 -> 1 |
| fovea_to_vessel_gt40um_dfd | 0.2295 +- 0.0425 | 0.2507 (+0.50) | 0.2472 (+0.42) | -0.08 | 1 / 0 of 8 | seed101 -0.59 | 1 -> 1 |
| disc_circle_veins_all | 10.23 +- 1.8 | 12.5 (+1.26) | 12.38 (+1.19) | -0.07 | 1 / 0 of 8 | seed103 -0.56 | 3 -> 3 |
| fovea_to_vessel_dfd | 0.1045 +- 0.0199 | 0.1073 (+0.14) | 0.1073 (+0.14) | -0.00 | 1 / 0 of 8 | seed104 +0.57 | 0 -> 0 |

## 3. Image statistics (31); a shift is in SDs between the real eyes

- statistics with the mean outside the real range: U 0, B* 0
- statistics outside the real range per eye: U 6.12, B* 5.62
- statistics whose MEAN moves by more than half a real SD: 1 (largest: fovea_to_wide_vessel_dfd, +0.63)
- statistics in which at least one eye moves by more than half a real SD: 12; by more than one: 6
- the same counts for the UNCHANGED eye drawn by another hand (labeller seed k + 1000): the mean moves by more than half a real SD in 2 statistics (largest: caliber_p99_um, +0.51); at least one eye moves by more than half a real SD in 16
- B* against U when BOTH are drawn by the other hand: the mean moves by more than half a real SD in 1 statistics
- my drawings with the report's hand give the report's statistics to the last digit in 31 of 31 statistics

Every statistic whose mean moves by more than a quarter of a real SD from U to B* (by either hand), or in which half the eyes move by more than half an SD:

| statistic | real mean (SD), range | U: mean | B*: mean | shift of the mean | mean absolute move of an eye | eyes that move by more than 0.5 / 1 SD | another hand on U: shift of the mean; mean absolute move of an eye | B* against U, both by the other hand: shift of the mean | eyes outside the real range: U -> B* |
|---|---|---|---|---|---|---|---|---|---|
| fovea_to_wide_vessel_dfd | 0.3619 (0.0722), 0.2767 to 0.5355 | 0.4729 | 0.5181 | +0.63 | 0.66 | 4 / 2 of 8 | +0.47; 0.48 | -0.02 | 6 -> 4 |
| terminal_branch_share | 0.4429 (0.0207), 0.4103 to 0.478 | 0.4468 | 0.442 | -0.23 | 0.46 | 4 / 1 of 8 | -0.18; 0.49 | -0.29 | 1 -> 0 |
| loops_per_dfd2 | 4.754 (0.988), 3.225 to 6.939 | 5.763 | 5.794 | +0.03 | 0.42 | 4 / 0 of 8 | +0.16; 0.29 | +0.02 | 3 -> 3 |
| hairpin_share | 0.002626 (0.00274), 0 to 0.009009 | 0.0008499 | 0.0009293 | +0.03 | 0.65 | 6 / 1 of 8 | +0.12; 0.53 | -0.10 | 0 -> 0 |
| fovea_to_vessel_dfd | 0.1098 (0.0188), 0.08753 to 0.1672 | 0.1139 | 0.1138 | -0.00 | 0.34 | 2 / 1 of 8 | -0.50; 0.76 | +0.51 | 2 -> 2 |

