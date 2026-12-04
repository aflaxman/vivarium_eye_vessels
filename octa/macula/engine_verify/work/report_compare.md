# The package's report on the seeds 101 to 108: unchanged engine and best variant (my runs)

## My reports against the study's (the same command, the study's copy of the engine)

- base anatomy_per_network.csv: shape (8, 53), every number equal to the study's: True
- base structure_per_network.csv: shape (8, 31), every number equal to the study's: True
- base anatomy_summary.csv: shape (49, 10), every number equal to the study's: True
- base structure_summary.csv: shape (31, 12), every number equal to the study's: True
- best anatomy_per_network.csv: shape (8, 53), every number equal to the study's: True
- best structure_per_network.csv: shape (8, 31), every number equal to the study's: True
- best anatomy_summary.csv: shape (49, 10), every number equal to the study's: True
- best structure_summary.csv: shape (31, 12), every number equal to the study's: True

## Anatomy scorecard (49 quantities)

Mean within one tolerance / one to two / beyond two: unchanged (32, 13, 4), best (33, 13, 3).

| quantity | target +- tolerance | unchanged: mean (tolerances from target) | best: mean (tolerances from target) | shift in tolerances | paired difference: mean (SD of the 8) | eyes that fall / rise | shift over its standard error | eyes beyond two tolerances: unchanged -> best |
|---|---|---|---|---|---|---|---|---|
| fovea_to_vessel_gt40um_dfd | 0.2295 +- 0.0425 | 0.2507 (+0.50) | 0.2188 (-0.25) | -0.75 | -0.03184 (0.0414) | 7 / 1 | -2.2 | 1 -> 0 |
| fovea_to_vessel_gt60um_dfd | 0.3461 +- 0.0658 | 0.4814 (+2.06) | 0.4522 (+1.61) | -0.44 | -0.02926 (0.0555) | 4 / 4 | -1.5 | 4 -> 4 |
| disc_circle_arteries_gt31um | 9.233 +- 1.18 | 10.12 (+0.76) | 9.625 (+0.33) | -0.42 | -0.5 (0.535) | 4 / 0 | -2.6 | 1 -> 0 |
| disc_circle_veins_all | 10.23 +- 1.8 | 12.5 (+1.26) | 11.88 (+0.91) | -0.35 | -0.625 (0.744) | 4 / 0 | -2.4 | 3 -> 1 |
| disc_circle_veins_gt31um | 8.367 +- 1.11 | 10.38 (+1.81) | 10 (+1.47) | -0.34 | -0.375 (0.518) | 3 / 0 | -2.0 | 4 -> 2 |
| disc_circle_arteries_all | 11.23 +- 1.55 | 12.5 (+0.82) | 12.12 (+0.58) | -0.24 | -0.375 (0.518) | 3 / 0 | -2.0 | 0 -> 0 |
| centreline_density_per_dfd | 9.431 +- 0.842 | 10.78 (+1.60) | 10.59 (+1.38) | -0.23 | -0.1929 (0.0877) | 8 / 0 | -6.2 | 4 -> 3 |
| run_between_junctions_dfd | 0.1376 +- 0.0129 | 0.1139 (-1.84) | 0.1163 (-1.65) | +0.19 | +0.002456 (0.00384) | 3 / 5 | +1.8 | 4 -> 3 |
| fovea_to_vessel_dfd | 0.1045 +- 0.0199 | 0.1073 (+0.14) | 0.1037 (-0.04) | -0.18 | -0.003592 (0.0138) | 5 / 3 | -0.7 | 0 -> 0 |
| artery_vein_crossings | 44.4 +- 8.31 | 48 (+0.43) | 49.5 (+0.61) | +0.18 | +1.5 (3.38) | 2 / 4 | +1.3 | 2 -> 0 |
| artery_to_vein_spacing_dfd | 0.07952 +- 0.00829 | 0.08022 (+0.08) | 0.08164 (+0.26) | +0.17 | +0.001425 (0.00119) | 1 / 7 | +3.4 | 0 -> 1 |
| disc_circle_veins_gt52um | 6.4 +- 1.35 | 8 (+1.18) | 8.125 (+1.28) | +0.09 | +0.125 (0.354) | 0 / 1 | +1.0 | 1 -> 1 |
| raphe_crossings_all | 2.4 +- 1.45 | 3.75 (+0.93) | 3.625 (+0.84) | -0.09 | -0.125 (0.641) | 2 / 1 | -0.6 | 0 -> 0 |
| asymmetry_parent_gt78um | 0.4267 +- 0.0625 | 0.2778 (-2.38) | 0.2725 (-2.47) | -0.09 | -0.005344 (0.0107) | 3 / 5 | -1.4 | 7 -> 7 |
| disc_circle_alternation | 0.765 +- 0.117 | 0.9161 (+1.29) | 0.9077 (+1.22) | -0.07 | -0.008333 (0.0236) | 1 / 0 | -1.0 | 3 -> 2 |
| bifurcation_angle_deg | 81.37 +- 3.06 | 72.07 (-3.04) | 71.93 (-3.09) | -0.04 | -0.135 (0.61) | 4 / 4 | -0.6 | 8 -> 8 |
| artery_share_of_length | 0.4957 +- 0.0159 | 0.5046 (+0.56) | 0.5052 (+0.60) | +0.04 | +0.0006167 (0.00253) | 4 / 4 | +0.7 | 0 -> 0 |
| arc_over_chord_thin | 1.028 +- 0.00651 | 1.035 (+1.05) | 1.034 (+1.01) | -0.03 | -0.0002224 (0.00201) | 4 / 4 | -0.3 | 1 -> 0 |
| asymmetry_parent_52_78um | 0.5454 +- 0.106 | 0.3582 (-1.77) | 0.355 (-1.80) | -0.03 | -0.003234 (0.00724) | 7 / 1 | -1.3 | 1 -> 1 |
| junction_area_ratio | 1.148 +- 0.0637 | 1.057 (-1.43) | 1.057 (-1.44) | -0.01 | -0.0008461 (0.000973) | 8 / 0 | -2.5 | 0 -> 0 |
| junction_exponent_artery | 2.65 +- 0.3 | 3.21 (+1.87) | 3.207 (+1.86) | -0.01 | -0.003058 (0.0107) | 3 / 5 | -0.8 | 1 -> 1 |
| side_branch_main_deviation_deg | 13.09 +- 3 | 8.514 (-1.53) | 8.488 (-1.54) | -0.01 | -0.02586 (0.25) | 4 / 4 | -0.3 | 0 -> 0 |
| side_branch_deviation_deg | 71.95 +- 5.46 | 63.43 (-1.56) | 63.39 (-1.57) | -0.01 | -0.04468 (1.08) | 2 / 6 | -0.1 | 1 -> 1 |
| widest_vein_um | 154.1 +- 19.8 | 148.2 (-0.30) | 148.4 (-0.29) | +0.01 | +0.143 (0.188) | 1 / 7 | +2.2 | 0 -> 0 |
| arcade_vein_caliber_um_at_1.5 | 101.1 +- 11.7 | 102.4 (+0.11) | 102.3 (+0.10) | -0.01 | -0.08434 (0.213) | 4 / 1 | -1.1 | 0 -> 0 |
| arcade_vein_caliber_um_at_0.5 | 125.5 +- 15 | 132.7 (+0.49) | 132.8 (+0.49) | +0.01 | +0.1015 (0.139) | 1 / 7 | +2.1 | 0 -> 0 |
| arcade_vein_caliber_um_at_1.0 | 111.3 +- 14.3 | 116 (+0.32) | 115.9 (+0.32) | -0.01 | -0.08584 (0.183) | 6 / 2 | -1.3 | 0 -> 0 |
| arcade_vein_caliber_um_at_0.25 | 132.8 +- 14.4 | 143.1 (+0.72) | 143.2 (+0.72) | +0.01 | +0.0813 (0.209) | 4 / 4 | +1.1 | 1 -> 1 |
| junction_exponent_vein | 2 +- 0.3 | 2.743 (+2.48) | 2.744 (+2.48) | +0.00 | +0.001374 (0.0148) | 4 / 4 | +0.3 | 8 -> 8 |
| crve_um | 241.2 +- 25 | 236.8 (-0.17) | 236.9 (-0.17) | +0.00 | +0.07663 (0.187) | 4 / 4 | +1.2 | 0 -> 0 |
| arc_over_chord_wide | 1.011 +- 0.00484 | 1.004 (-1.46) | 1.004 (-1.46) | +0.00 | +1.447e-05 (0.000138) | 5 / 3 | +0.3 | 0 -> 0 |
| crae_um | 161.6 +- 16.9 | 162.2 (+0.03) | 162.2 (+0.04) | +0.00 | +0.03545 (0.0893) | 2 / 6 | +1.1 | 0 -> 0 |
| superior_vein_offset_dfd_at_0.5 | 0.7653 +- 0.17 | 0.6863 (-0.46) | 0.686 (-0.47) | -0.00 | -0.0002974 (0.00047) | 6 / 2 | -1.8 | 0 -> 0 |
| avr | 0.6713 +- 0.0408 | 0.6883 (+0.42) | 0.6883 (+0.42) | -0.00 | -5.972e-05 (0.000543) | 4 / 4 | -0.3 | 1 -> 1 |
| superior_vein_offset_dfd_at_1.0 | 0.9618 +- 0.171 | 0.9061 (-0.32) | 0.9064 (-0.32) | +0.00 | +0.0002336 (0.000524) | 3 / 5 | +1.3 | 0 -> 0 |
| widest_artery_um | 118.5 +- 17.1 | 121.1 (+0.15) | 121.1 (+0.15) | -0.00 | -0.02309 (0.138) | 5 / 3 | -0.5 | 0 -> 0 |
| inferior_vein_offset_dfd_at_0.5 | 0.7373 +- 0.182 | 0.6884 (-0.27) | 0.6886 (-0.27) | +0.00 | +0.0001622 (0.000282) | 3 / 5 | +1.6 | 0 -> 0 |
| superior_vein_offset_dfd_at_0.25 | 0.6061 +- 0.173 | 0.473 (-0.77) | 0.4729 (-0.77) | -0.00 | -0.0001402 (0.000369) | 3 / 5 | -1.1 | 0 -> 0 |
| inferior_vein_offset_dfd_at_1.0 | 0.8518 +- 0.178 | 0.8305 (-0.12) | 0.8303 (-0.12) | -0.00 | -0.0001353 (0.000237) | 7 / 1 | -1.6 | 0 -> 0 |
| inferior_vein_offset_dfd_at_0.25 | 0.6142 +- 0.204 | 0.4165 (-0.97) | 0.4164 (-0.97) | -0.00 | -0.0001331 (0.000623) | 4 / 4 | -0.6 | 0 -> 0 |
| disc_fovea_distance_mm | 4.76 +- 0.34 | 4.9 (+0.41) | 4.9 (+0.41) | +0.00 | +0 (0) | 0 / 0 | +nan | 0 -> 0 |
| fovea_below_disc_deg | 7.76 +- 3.63 | 5.432 (-0.64) | 5.432 (-0.64) | +0.00 | +0 (0) | 0 / 0 | +nan | 2 -> 2 |
| disc_fovea_over_disc_diameter | 2.65 +- 0.3 | 2.626 (-0.08) | 2.626 (-0.08) | +0.00 | +0 (0) | 0 / 0 | +nan | 0 -> 0 |
| disc_circle_arteries_gt52um | 6.8 +- 1.52 | 7.625 (+0.54) | 7.625 (+0.54) | +0.00 | +0 (0) | 0 / 0 | +nan | 0 -> 0 |
| disc_circle_arteries_gt78um | 4.4 +- 1.18 | 3.625 (-0.65) | 3.625 (-0.65) | +0.00 | +0 (0) | 0 / 0 | +nan | 2 -> 2 |
| disc_circle_veins_gt78um | 4.533 +- 0.915 | 4.75 (+0.24) | 4.75 (+0.24) | +0.00 | +0 (0) | 0 / 0 | +nan | 2 -> 2 |
| raphe_crossings_gt40um | 0 +- 1 | 0 (+0.00) | 0 (+0.00) | +0.00 | +0 (0) | 0 / 0 | +nan | 0 -> 0 |
| same_type_crossings | 0 +- 1 | 0 (+0.00) | 0 (+0.00) | +0.00 | +0 (0) | 0 / 0 | +nan | 0 -> 0 |
| visible_anastomoses | 0 +- 0.5 | 0 (+0.00) | 0 (+0.00) | +0.00 | +0 (0) | 0 / 0 | +nan | 0 -> 0 |

Quantities equal in every eye to the last digit: 9 (disc_fovea_distance_mm, fovea_below_disc_deg, disc_fovea_over_disc_diameter, disc_circle_arteries_gt52um, disc_circle_arteries_gt78um, disc_circle_veins_gt78um, raphe_crossings_gt40um, same_type_crossings, visible_anastomoses).

## Image statistics (31)

Statistics with the mean outside the real range: unchanged 0, best 0. Statistics outside the real range per eye: unchanged 6.12, best 5.38.

| statistic | real mean (SD), range | unchanged: mean | best: mean | shift in real SDs | paired difference: mean (SD) | eyes that fall / rise | over its standard error | eyes outside the real range: unchanged -> best | mean in range: unchanged -> best |
|---|---|---|---|---|---|---|---|---|---|
| fovea_to_wide_vessel_dfd | 0.3619 (0.0722), 0.2767 to 0.5355 | 0.4729 | 0.5025 | +0.41 | +0.0296 (0.0959) | 2 / 4 | +0.9 | 6 -> 4 | True -> True |
| hairpin_share | 0.002626 (0.00274), 0 to 0.009009 | 0.0008499 | 0.00179 | +0.34 | +0.00094 (0.00129) | 0 / 5 | +2.1 | 0 -> 0 | True -> True |
| terminal_branch_share | 0.4429 (0.0207), 0.4103 to 0.478 | 0.4468 | 0.4399 | -0.33 | -0.006924 (0.0161) | 7 / 1 | -1.2 | 1 -> 0 | True -> True |
| fovea_to_vessel_dfd | 0.1098 (0.0188), 0.08753 to 0.1672 | 0.1139 | 0.108 | -0.32 | -0.005944 (0.0123) | 5 / 3 | -1.4 | 2 -> 3 | True -> True |
| caliber_p50_um | 47.34 (8.41), 41.6 to 58.83 | 45.91 | 48.06 | +0.26 | +2.154 (6.09) | 0 / 1 | +1.0 | 0 -> 0 | True -> True |
| loops_per_dfd2 | 4.754 (0.988), 3.225 to 6.939 | 5.763 | 6.002 | +0.24 | +0.2391 (0.782) | 1 / 5 | +0.9 | 3 -> 3 | True -> True |
| centreline_density_per_dfd | 8.939 (0.762), 7.268 to 10.33 | 10.03 | 9.849 | -0.24 | -0.1793 (0.128) | 8 / 0 | -3.9 | 4 -> 3 | True -> True |
| branch_tortuosity_median | 1.017 (0.00409), 1.011 to 1.026 | 1.017 | 1.016 | -0.22 | -0.0008802 (0.00148) | 7 / 1 | -1.7 | 0 -> 0 | True -> True |
| junctions_per_dfd | 3.762 (0.357), 3.001 to 4.295 | 4.212 | 4.286 | +0.20 | +0.0732 (0.1) | 1 / 7 | +2.1 | 5 -> 5 | True -> True |
| void_median_dfd | 0.0271 (0.0023), 0.02262 to 0.03204 | 0.0248 | 0.0252 | +0.18 | +0.0004091 (0.000514) | 0 / 4 | +2.2 | 4 -> 3 | True -> True |
| wide_turning_deg | 11.75 (2.6), 8.231 to 17.04 | 10.77 | 11.23 | +0.18 | +0.4611 (1.58) | 2 / 6 | +0.8 | 0 -> 0 | True -> True |
| void_p95_dfd | 0.07569 (0.00656), 0.06595 to 0.08885 | 0.07165 | 0.07273 | +0.16 | +0.001078 (0.00103) | 0 / 6 | +3.0 | 4 -> 3 | True -> True |
| caliber_p99_um | 158 (8.94), 150 to 171.5 | 152.9 | 154.2 | +0.15 | +1.378 (9.01) | 1 / 2 | +0.4 | 2 -> 2 | True -> True |
| one_pixel_share | 0.5246 (0.0512), 0.446 to 0.6256 | 0.5382 | 0.5304 | -0.15 | -0.007874 (0.00388) | 8 / 0 | -5.7 | 1 -> 1 | True -> True |
| mean_caliber_um | 56.64 (4.2), 48.23 to 63.54 | 54.01 | 54.63 | +0.15 | +0.6209 (0.393) | 1 / 7 | +4.5 | 1 -> 1 | True -> True |
| small_component_share | 0.02129 (0.012), 0.001809 to 0.04465 | 0.02017 | 0.01851 | -0.14 | -0.001659 (0.00375) | 4 / 4 | -1.3 | 0 -> 0 | True -> True |
| void_max_dfd | 0.1446 (0.0164), 0.1138 to 0.1686 | 0.142 | 0.1439 | +0.11 | +0.001847 (0.00793) | 3 / 2 | +0.7 | 1 -> 1 | True -> True |
| trunk_caliber_um_0.5_1.0dfd | 149.3 (11.4), 135.5 to 179.1 | 143.2 | 144.4 | +0.11 | +1.229 (1.83) | 2 / 6 | +1.9 | 2 -> 2 | True -> True |
| trunk_caliber_um_1.5_2.1dfd | 124.3 (7.03), 111.5 to 135.9 | 114.6 | 115.3 | +0.11 | +0.7583 (1.33) | 1 / 7 | +1.6 | 3 -> 3 | True -> True |
| wide_share | 0.1923 (0.0331), 0.1283 to 0.2628 | 0.1616 | 0.1649 | +0.10 | +0.003347 (0.00353) | 2 / 6 | +2.7 | 1 -> 1 | True -> True |
| wide_vertical_share_at_disc | 0.8396 (0.0739), 0.6701 to 0.9639 | 0.8798 | 0.886 | +0.08 | +0.006209 (0.013) | 3 / 5 | +1.4 | 1 -> 1 | True -> True |
| trunk_caliber_um_0.2_0.5dfd | 164.9 (12.3), 141.2 to 180.3 | 163.6 | 164.6 | +0.08 | +1.016 (2.02) | 3 / 5 | +1.4 | 3 -> 2 | True -> True |
| void_heterogeneity | 2.795 (0.115), 2.6 to 2.984 | 2.897 | 2.888 | -0.08 | -0.00896 (0.0661) | 2 / 5 | -0.4 | 1 -> 1 | True -> True |
| trunk_caliber_um_1.0_1.5dfd | 135.1 (7.66), 124 to 151 | 133 | 132.4 | -0.07 | -0.5401 (1.71) | 5 / 3 | -0.9 | 2 -> 2 | True -> True |
| vessel_area_share | 0.1067 (0.0103), 0.08905 to 0.1215 | 0.1099 | 0.1092 | -0.06 | -0.0006684 (0.000737) | 7 / 1 | -2.6 | 2 -> 2 | True -> True |
| free_ends_per_dfd | 5.401 (1.6), 2.868 to 8.384 | 5.513 | 5.423 | -0.06 | -0.08983 (0.322) | 4 / 4 | -0.8 | 0 -> 0 | True -> True |
| components_per_dfd2 | 14.57 (7.68), 1.501 to 28.68 | 14.64 | 14.22 | -0.05 | -0.4197 (1.41) | 5 / 3 | -0.8 | 0 -> 0 | True -> True |
| single_tree_cycles_per_junction | 0.01047 (0.0138), 0 to 0.04545 | 0.001805 | 0.001409 | -0.03 | -0.0003954 (0.00229) | 2 / 2 | -0.5 | 0 -> 0 | True -> True |
| layout_correlation | 0.7522 (0.0905), 0.5493 to 0.8731 | 0.7681 | 0.7704 | +0.03 | +0.002274 (0.00997) | 3 / 5 | +0.6 | 0 -> 0 | True -> True |
| papillomacular_wide_per_dfd | 0.1512 (0.266), 0 to 0.948 | 0.01743 | 0.01894 | +0.01 | +0.001508 (0.00427) | 0 / 1 | +1.0 | 0 -> 0 | True -> True |
| caliber_p90_um | 109.9 (12.5), 93.02 to 124.8 | 106.2 | 106.2 | +0.00 | +0 (0) | 0 / 0 | +nan | 0 -> 0 | True -> True |
