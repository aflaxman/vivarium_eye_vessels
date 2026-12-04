# Evaluation of ref40_f15_tm1_nt_hold.yaml, seeds 101, 102, 103, 104, 105, 106, 107, 108

These numbers are diagnostics. A quantity far from its target, or a statistic outside the range of real eyes, names a defect to look at. The reverse does not hold: a model can pass every check here and not look like a retina, as an earlier objective of 33 image statistics showed. Whether simulated eyes pass for real ones is decided by the blind panel (`vnv_blind_panel`), which is the arbiter of realism. There is no composite score, and no number in this report is to be optimised.

## What was evaluated

- 8 networks: seed101 (drawn as 01_h), seed102 (drawn as 08_h), seed103 (drawn as 15_h), seed104 (drawn as 07_h), seed105 (drawn as 14_h), seed106 (drawn as 06_h), seed107 (drawn as 13_h), seed108 (drawn as 05_h)
- image scale: 5.2 um per pixel of a photograph (uncertain by 5%); lengths that anatomy fixes are in disc-fovea distances (DFD)
- package version: 0.1.dev26+g76810c3c6
- caliber trait of these eyes: factors of 0.914 to 1.109 on every lumen diameter. The standard deviation of their logarithms is 0.079, 1.5 times that of the eyes of the model (0.053); the vessel area of a drawing goes as about the power 1.5 of the factor, so a wide draw shows more spread between drawings, and more statistics outside the range of real eyes, than the model has, and a narrow one less

## Anatomy scorecard

Of 49 quantities measured on the networks, the mean of 16 lies more than one tolerance from its target, and of 3 more than two. A tolerance is the standard deviation between real eyes (for calibers, with the uncertainty of the image scale), so the mean of several networks should lie well inside it.

| quantity | mean +/- se | target +/- tolerance | deviation | unit | target from |
|---|---|---|---|---|---|
| bifurcation_angle_deg | 71.93 +/- 0.8 | 81.37 +/- 3.1 | -3.1 | degrees | measured |
| junction_exponent_vein | 2.744 +/- 0.019 | 2 +/- 0.3 | +2.5 | exponent | literature |
| asymmetry_parent_gt78um | 0.2725 +/- 0.0077 | 0.4267 +/- 0.063 | -2.5 | ratio | measured |
| junction_exponent_artery | 3.207 +/- 0.015 | 2.65 +/- 0.3 | +1.9 | exponent | literature |
| asymmetry_parent_52_78um | 0.355 +/- 0.0065 | 0.5454 +/- 0.11 | -1.8 | ratio | measured |
| run_between_junctions_dfd | 0.1163 +/- 0.0063 | 0.1376 +/- 0.013 | -1.6 | DFD | measured |
| fovea_to_vessel_gt60um_dfd | 0.4522 +/- 0.051 | 0.3461 +/- 0.066 | +1.6 | DFD | measured |
| side_branch_deviation_deg | 63.39 +/- 0.96 | 71.95 +/- 5.5 | -1.6 | degrees | measured |
| side_branch_main_deviation_deg | 8.488 +/- 0.37 | 13.09 +/- 3 | -1.5 | degrees | measured |
| disc_circle_veins_gt31um | 10 +/- 0.5 | 8.367 +/- 1.1 | +1.5 | count | measured |
| arc_over_chord_wide | 1.004 +/- 0.00065 | 1.011 +/- 0.0048 | -1.5 | ratio | measured |
| junction_area_ratio | 1.057 +/- 0.00098 | 1.148 +/- 0.064 | -1.4 | ratio | measured |
| centreline_density_per_dfd | 10.59 +/- 0.37 | 9.431 +/- 0.84 | +1.4 | DFD per DFD^2 | measured |
| disc_circle_veins_gt52um | 8.125 +/- 0.4 | 6.4 +/- 1.4 | +1.3 | count | measured |
| disc_circle_alternation | 0.9077 +/- 0.026 | 0.765 +/- 0.12 | +1.2 | share | measured |
| arc_over_chord_thin | 1.034 +/- 0.0011 | 1.028 +/- 0.0065 | +1.0 | ratio | measured |

## Image statistics

Of 31 statistics of the drawings, the mean of 0 lies outside the range of the 15 real eyes. A single network has 5.4 statistics outside that range on average (0 to 11); a real eye held out of the reference has 3.7 outside the range of the other 14 (0 to 10).

| statistic | group | mean +/- se | real mean +/- sd | real range | z | networks outside |
|---|---|---|---|---|---|---|
| fovea_to_wide_vessel_dfd | layout | 0.5025 +/- 0.041 | 0.3619 +/- 0.072 | 0.2767 to 0.5355 | +1.9 | 4 of 8 |
| junctions_per_dfd | topology | 4.286 +/- 0.24 | 3.762 +/- 0.36 | 3.001 to 4.295 | +1.5 | 5 of 8 |
| trunk_caliber_um_1.5_2.1dfd | layout | 115.3 +/- 4.4 | 124.3 +/- 7 | 111.5 to 135.9 | -1.3 | 3 of 8 |
| loops_per_dfd2 | topology | 6.002 +/- 0.7 | 4.754 +/- 0.99 | 3.225 to 6.939 | +1.3 | 3 of 8 |
| centreline_density_per_dfd | density | 9.849 +/- 0.46 | 8.939 +/- 0.76 | 7.268 to 10.33 | +1.2 | 3 of 8 |
| wide_share | caliber | 0.1649 +/- 0.014 | 0.1923 +/- 0.033 | 0.1283 to 0.2628 | -0.8 | 1 of 8 |
| void_median_dfd | voids | 0.0252 +/- 0.0014 | 0.0271 +/- 0.0023 | 0.02262 to 0.03204 | -0.8 | 3 of 8 |
| void_heterogeneity | voids | 2.888 +/- 0.021 | 2.795 +/- 0.12 | 2.6 to 2.984 | +0.8 | 1 of 8 |
| wide_vertical_share_at_disc | layout | 0.886 +/- 0.028 | 0.8396 +/- 0.074 | 0.6701 to 0.9639 | +0.6 | 1 of 8 |
| mean_caliber_um | caliber | 54.63 +/- 1.8 | 56.64 +/- 4.2 | 48.23 to 63.54 | -0.5 | 1 of 8 |
| void_p95_dfd | voids | 0.07273 +/- 0.0038 | 0.07569 +/- 0.0066 | 0.06595 to 0.08885 | -0.5 | 3 of 8 |
| trunk_caliber_um_0.5_1.0dfd | layout | 144.4 +/- 4.3 | 149.3 +/- 11 | 135.5 to 179.1 | -0.4 | 2 of 8 |
| caliber_p99_um | caliber | 154.2 +/- 5.6 | 158 +/- 8.9 | 150 to 171.5 | -0.4 | 2 of 8 |
| trunk_caliber_um_1.0_1.5dfd | layout | 132.4 +/- 3.9 | 135.1 +/- 7.7 | 124 to 151 | -0.4 | 2 of 8 |
| vessel_area_share | density | 0.1092 +/- 0.0043 | 0.1067 +/- 0.01 | 0.08905 to 0.1215 | +0.2 | 2 of 8 |
| one_pixel_share | caliber | 0.5304 +/- 0.022 | 0.5246 +/- 0.051 | 0.446 to 0.6256 | +0.1 | 1 of 8 |
| fovea_to_vessel_dfd | layout | 0.108 +/- 0.011 | 0.1098 +/- 0.019 | 0.08753 to 0.1672 | -0.1 | 3 of 8 |
| void_max_dfd | voids | 0.1439 +/- 0.0079 | 0.1446 +/- 0.016 | 0.1138 to 0.1686 | -0.0 | 1 of 8 |
| trunk_caliber_um_0.2_0.5dfd | layout | 164.6 +/- 6.5 | 164.9 +/- 12 | 141.2 to 180.3 | -0.0 | 2 of 8 |

## Files

`anatomy_summary.csv` and `structure_summary.csv` hold every quantity and statistic with its target or reference and source; `anatomy_per_network.csv` and `structure_per_network.csv` the values of each network; `contact_sheet.png` and `renders/` the drawings that were measured; `networks/` the node tables.
