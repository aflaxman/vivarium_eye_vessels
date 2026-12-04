# Evaluation of tthinneg_f15.yaml, seeds 101, 102, 103, 104, 105, 106, 107, 108

These numbers are diagnostics. A quantity far from its target, or a statistic outside the range of real eyes, names a defect to look at. The reverse does not hold: a model can pass every check here and not look like a retina, as an earlier objective of 33 image statistics showed. Whether simulated eyes pass for real ones is decided by the blind panel (`vnv_blind_panel`), which is the arbiter of realism. There is no composite score, and no number in this report is to be optimised.

## What was evaluated

- 8 networks: seed101 (drawn as 01_h), seed102 (drawn as 08_h), seed103 (drawn as 15_h), seed104 (drawn as 07_h), seed105 (drawn as 14_h), seed106 (drawn as 06_h), seed107 (drawn as 13_h), seed108 (drawn as 05_h)
- image scale: 5.2 um per pixel of a photograph (uncertain by 5%); lengths that anatomy fixes are in disc-fovea distances (DFD)
- package version: 0.1.dev26+g76810c3c6
- caliber trait of these eyes: factors of 0.914 to 1.109 on every lumen diameter. The standard deviation of their logarithms is 0.079, 1.5 times that of the eyes of the model (0.053); the vessel area of a drawing goes as about the power 1.5 of the factor, so a wide draw shows more spread between drawings, and more statistics outside the range of real eyes, than the model has, and a narrow one less

## Anatomy scorecard

Of 49 quantities measured on the networks, the mean of 19 lies more than one tolerance from its target, and of 4 more than two. A tolerance is the standard deviation between real eyes (for calibers, with the uncertainty of the image scale), so the mean of several networks should lie well inside it.

| quantity | mean +/- se | target +/- tolerance | deviation | unit | target from |
|---|---|---|---|---|---|
| bifurcation_angle_deg | 72.1 +/- 0.81 | 81.37 +/- 3.1 | -3.0 | degrees | measured |
| fovea_to_vessel_gt60um_dfd | 0.5376 +/- 0.03 | 0.3461 +/- 0.066 | +2.9 | DFD | measured |
| asymmetry_parent_gt78um | 0.2624 +/- 0.0057 | 0.4267 +/- 0.063 | -2.6 | ratio | measured |
| junction_exponent_vein | 2.762 +/- 0.025 | 2 +/- 0.3 | +2.5 | exponent | literature |
| junction_exponent_artery | 3.216 +/- 0.014 | 2.65 +/- 0.3 | +1.9 | exponent | literature |
| side_branch_deviation_deg | 62.25 +/- 0.96 | 71.95 +/- 5.5 | -1.8 | degrees | measured |
| asymmetry_parent_52_78um | 0.3686 +/- 0.01 | 0.5454 +/- 0.11 | -1.7 | ratio | measured |
| run_between_junctions_dfd | 0.1175 +/- 0.0056 | 0.1376 +/- 0.013 | -1.6 | DFD | measured |
| centreline_density_per_dfd | 10.7 +/- 0.37 | 9.431 +/- 0.84 | +1.5 | DFD per DFD^2 | measured |
| arc_over_chord_wide | 1.004 +/- 0.00052 | 1.011 +/- 0.0048 | -1.5 | ratio | measured |
| disc_circle_veins_gt31um | 10 +/- 0.5 | 8.367 +/- 1.1 | +1.5 | count | measured |
| junction_area_ratio | 1.057 +/- 0.0024 | 1.148 +/- 0.064 | -1.4 | ratio | measured |
| side_branch_main_deviation_deg | 9.081 +/- 0.46 | 13.09 +/- 3 | -1.3 | degrees | measured |
| disc_circle_alternation | 0.9167 +/- 0.025 | 0.765 +/- 0.12 | +1.3 | share | measured |
| disc_circle_veins_gt52um | 8.125 +/- 0.48 | 6.4 +/- 1.4 | +1.3 | count | measured |
| disc_circle_veins_all | 12.38 +/- 0.42 | 10.23 +/- 1.8 | +1.2 | count | measured |
| arc_over_chord_thin | 1.035 +/- 0.0014 | 1.028 +/- 0.0065 | +1.1 | ratio | measured |
| fovea_to_vessel_dfd | 0.1249 +/- 0.0076 | 0.1045 +/- 0.02 | +1.0 | DFD | measured |
| raphe_crossings_all | 3.875 +/- 0.52 | 2.4 +/- 1.5 | +1.0 | count | measured |

## Image statistics

Of 31 statistics of the drawings, the mean of 1 lies outside the range of the 15 real eyes. A single network has 5.1 statistics outside that range on average (1 to 11); a real eye held out of the reference has 3.7 outside the range of the other 14 (0 to 10).

| statistic | group | mean +/- se | real mean +/- sd | real range | z | networks outside |
|---|---|---|---|---|---|---|
| fovea_to_wide_vessel_dfd | layout | 0.5811 +/- 0.029 | 0.3619 +/- 0.072 | 0.2767 to 0.5355 | +3.0 | 6 of 8 |
| centreline_density_per_dfd | density | 9.998 +/- 0.43 | 8.939 +/- 0.76 | 7.268 to 10.33 | +1.4 | 3 of 8 |
| junctions_per_dfd | topology | 4.225 +/- 0.23 | 3.762 +/- 0.36 | 3.001 to 4.295 | +1.3 | 5 of 8 |
| loops_per_dfd2 | topology | 5.956 +/- 0.64 | 4.754 +/- 0.99 | 3.225 to 6.939 | +1.2 | 3 of 8 |
| void_median_dfd | voids | 0.0248 +/- 0.0013 | 0.0271 +/- 0.0023 | 0.02262 to 0.03204 | -1.0 | 4 of 8 |
| wide_share | caliber | 0.16 +/- 0.014 | 0.1923 +/- 0.033 | 0.1283 to 0.2628 | -1.0 | 1 of 8 |
| trunk_caliber_um_1.5_2.1dfd | layout | 117.6 +/- 4.3 | 124.3 +/- 7 | 111.5 to 135.9 | -1.0 | 2 of 8 |
| caliber_p99_um | caliber | 150.7 +/- 5.4 | 158 +/- 8.9 | 150 to 171.5 | -0.8 | 3 of 8 |
| void_p95_dfd | voids | 0.0717 +/- 0.0037 | 0.07569 +/- 0.0066 | 0.06595 to 0.08885 | -0.6 | 3 of 8 |
| trunk_caliber_um_0.5_1.0dfd | layout | 142.6 +/- 4.1 | 149.3 +/- 11 | 135.5 to 179.1 | -0.6 | 2 of 8 |
| mean_caliber_um | caliber | 54.32 +/- 1.7 | 56.64 +/- 4.2 | 48.23 to 63.54 | -0.6 | 1 of 8 |
| wide_vertical_share_at_disc | layout | 0.8777 +/- 0.027 | 0.8396 +/- 0.074 | 0.6701 to 0.9639 | +0.5 | 1 of 8 |
| trunk_caliber_um_1.0_1.5dfd | layout | 132.1 +/- 4 | 135.1 +/- 7.7 | 124 to 151 | -0.4 | 2 of 8 |
| vessel_area_share | density | 0.1103 +/- 0.0041 | 0.1067 +/- 0.01 | 0.08905 to 0.1215 | +0.3 | 2 of 8 |
| one_pixel_share | caliber | 0.533 +/- 0.022 | 0.5246 +/- 0.051 | 0.446 to 0.6256 | +0.2 | 1 of 8 |
| trunk_caliber_um_0.2_0.5dfd | layout | 164 +/- 6.2 | 164.9 +/- 12 | 141.2 to 180.3 | -0.1 | 2 of 8 |

## Files

`anatomy_summary.csv` and `structure_summary.csv` hold every quantity and statistic with its target or reference and source; `anatomy_per_network.csv` and `structure_per_network.csv` the values of each network; `contact_sheet.png` and `renders/` the drawings that were measured; `networks/` the node tables.
