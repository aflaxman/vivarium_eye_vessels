# circular test, truth D17 at CV 0.52, B 0.23 (21 Giarratano fit regions)

Layouts (mean over the regions): hand_mm_per_mm2 24.99, traced_mm_per_mm2 21.09, hand_mean_lumen_um 9.35, traced_mean_lumen_um 9.52, hand_share_over_9um 0.28, traced_share_over_9um 0.31

## At the planted numbers: rendering of each layout minus the truth picture (paired over the regions)

| statistic | truth mean | true layout (hand_w): miss, in SE | traced layout: miss, in SE | traced - true, in SE |
|---|---|---|---|---|
| ridge_over_W | 0.502 | -0.003 (-1.1) | -0.011 (-2.0) | -0.009 (-1.6) |
| beading | 0.136 | -0.006 (-0.8) | +0.001 (+0.1) | +0.004 (+0.5) |
| cut15_over_W | 0.413 | -0.003 (-1.5) | -0.007 (-1.5) | -0.004 (-0.8) |
| ridge_fwhm_um | 22.523 | +0.036 (+0.6) | -0.517 (-3.3) | -0.553 (-3.9) |
| ends_per_mm | 25.960 | -0.213 (-0.6) | -1.791 (-4.9) | -1.578 (-4.9) |
| closed_share | 0.091 | -0.016 (-2.2) | -0.018 (-1.7) | -0.001 (-0.2) |
| bead_r1 | 0.234 | -0.052 (-1.2) | -0.054 (-1.1) | -0.026 (-0.6) |

## The fit on the grid (planted: CV 0.52, B 0.23)

| cost | layout | CV returned [95 %] | B returned [95 %] | least cost |
|---|---|---|---|---|
| brightness + beading | hand_w | 0.58 [0.47, 0.66] | 0.180 [0.133, 0.258] | 0.000 |
| brightness + beading | traced_w | 0.54 [0.36, 0.66] | 0.190 [0.115, 0.328] | 0.000 |
| brightness + beading + cut | hand_w | 0.58 [0.47, 0.66] | 0.179 [0.128, 0.255] | 0.003 |
| brightness + beading + cut | traced_w | 0.54 [0.35, 0.66] | 0.190 [0.115, 0.337] | 0.000 |

## Every statistic at the fitted point
- brightness + beading, hand_w: at the fitted point (surface) ridge_over_W +0.000; beading +0.000; cut15_over_W -0.004; ridge_fwhm_um +0.323; ends_per_mm +0.095; closed_share -0.016; bead_r1 -0.074. At the nearest cell (CV 0.62, B 0.163): ridge_over_W -0.002 (-0.8 SE); beading +0.006 (+0.9 SE); cut15_over_W -0.009 (-3.7 SE); ridge_fwhm_um +0.436 (+6.4 SE); ends_per_mm +0.369 (+0.9 SE); closed_share -0.014 (-1.9 SE); bead_r1 -0.058 (-1.4 SE)
- brightness + beading, traced_w: at the fitted point (surface) ridge_over_W -0.000; beading +0.000; cut15_over_W +0.001; ridge_fwhm_um -0.281; ends_per_mm -1.880; closed_share -0.021; bead_r1 -0.050. At the nearest cell (CV 0.52, B 0.163): ridge_over_W +0.020 (+3.8 SE); beading -0.008 (-1.0 SE); cut15_over_W +0.017 (+4.5 SE); ridge_fwhm_um -0.048 (-0.3 SE); ends_per_mm -2.269 (-6.8 SE); closed_share -0.021 (-1.9 SE); bead_r1 -0.074 (-1.5 SE)
- brightness + beading + cut, hand_w: at the fitted point (surface) ridge_over_W +0.001; beading -0.000; cut15_over_W -0.004; ridge_fwhm_um +0.335; ends_per_mm +0.093; closed_share -0.015; bead_r1 -0.074. At the nearest cell (CV 0.62, B 0.163): ridge_over_W -0.002 (-0.8 SE); beading +0.006 (+0.9 SE); cut15_over_W -0.009 (-3.7 SE); ridge_fwhm_um +0.436 (+6.4 SE); ends_per_mm +0.369 (+0.9 SE); closed_share -0.014 (-1.9 SE); bead_r1 -0.058 (-1.4 SE)
- brightness + beading + cut, traced_w: at the fitted point (surface) ridge_over_W -0.000; beading +0.000; cut15_over_W +0.001; ridge_fwhm_um -0.281; ends_per_mm -1.880; closed_share -0.021; bead_r1 -0.050. At the nearest cell (CV 0.52, B 0.163): ridge_over_W +0.020 (+3.8 SE); beading -0.008 (-1.0 SE); cut15_over_W +0.017 (+4.5 SE); ridge_fwhm_um -0.048 (-0.3 SE); ends_per_mm -2.269 (-6.8 SE); closed_share -0.021 (-1.9 SE); bead_r1 -0.074 (-1.5 SE)

Box of the grid: CV 0.32 to 0.72, B 0.115 to 0.460.

