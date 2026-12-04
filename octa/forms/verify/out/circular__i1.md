# circular test, truth I1 at CV 0.5, B 0.19 (21 Giarratano fit regions)

Layouts (mean over the regions): hand_mm_per_mm2 24.99, traced_mm_per_mm2 20.97, hand_mean_lumen_um 9.35, traced_mean_lumen_um 9.46, hand_share_over_9um 0.28, traced_share_over_9um 0.30

## At the planted numbers: rendering of each layout minus the truth picture (paired over the regions)

| statistic | truth mean | true layout (hand_w): miss, in SE | traced layout: miss, in SE | traced - true, in SE |
|---|---|---|---|---|
| ridge_over_W | 0.489 | -0.009 (-3.5) | -0.021 (-3.9) | -0.013 (-2.8) |
| beading | 0.140 | +0.010 (+1.4) | +0.031 (+4.8) | +0.025 (+2.2) |
| cut15_over_W | 0.401 | -0.010 (-5.8) | -0.017 (-3.1) | -0.007 (-1.4) |
| ridge_fwhm_um | 22.929 | +0.012 (+0.2) | -0.510 (-3.2) | -0.522 (-4.2) |
| ends_per_mm | 26.453 | -0.071 (-0.2) | -1.357 (-3.2) | -1.285 (-3.0) |
| closed_share | 0.083 | -0.035 (-1.0) | -0.002 (-0.2) | +0.032 (+1.2) |
| bead_r1 | 0.231 | -0.040 (-1.2) | -0.066 (-1.6) | -0.004 (-0.1) |

## The fit on the grid (planted: CV 0.50, B 0.19)

| cost | layout | CV returned [95 %] | B returned [95 %] | least cost |
|---|---|---|---|---|
| brightness + beading | hand_w | 0.46 [0.39, 0.54] | 0.211 [0.149, 0.281] | 0.000 |
| brightness + beading | traced_w | 0.39 [0.32, 0.46] | 0.249 [0.182, 0.322] | 0.000 |
| brightness + beading + cut | hand_w | 0.46 [0.39, 0.54] | 0.215 [0.152, 0.281] | 0.000 |
| brightness + beading + cut | traced_w | 0.39 [0.32, 0.46] | 0.255 [0.174, 0.337] | 0.012 |

## Every statistic at the fitted point
- brightness + beading, hand_w: at the fitted point (surface) ridge_over_W +0.000; beading +0.000; cut15_over_W +0.001; ridge_fwhm_um -0.143; ends_per_mm -0.255; closed_share -0.020; bead_r1 -0.037. At the nearest cell (CV 0.42, B 0.190): ridge_over_W +0.024 (+10.8 SE); beading -0.018 (-3.8 SE); cut15_over_W +0.022 (+5.8 SE); ridge_fwhm_um +0.001 (+0.0 SE); ends_per_mm -0.685 (-1.5 SE); closed_share -0.000 (-0.1 SE); bead_r1 -0.043 (-1.1 SE)
- brightness + beading, traced_w: at the fitted point (surface) ridge_over_W +0.000; beading -0.000; cut15_over_W +0.008; ridge_fwhm_um -0.874; ends_per_mm -1.961; closed_share -0.001; bead_r1 -0.042. At the nearest cell (CV 0.42, B 0.269): ridge_over_W -0.018 (-3.2 SE); beading +0.009 (+1.2 SE); cut15_over_W -0.009 (-1.8 SE); ridge_fwhm_um -0.913 (-5.6 SE); ends_per_mm -1.453 (-3.0 SE); closed_share +0.002 (+0.2 SE); bead_r1 -0.043 (-1.1 SE)
- brightness + beading + cut, hand_w: at the fitted point (surface) ridge_over_W -0.000; beading -0.000; cut15_over_W +0.000; ridge_fwhm_um -0.165; ends_per_mm -0.264; closed_share -0.020; bead_r1 -0.036. At the nearest cell (CV 0.42, B 0.190): ridge_over_W +0.024 (+10.8 SE); beading -0.018 (-3.8 SE); cut15_over_W +0.022 (+5.8 SE); ridge_fwhm_um +0.001 (+0.0 SE); ends_per_mm -0.685 (-1.5 SE); closed_share -0.000 (-0.1 SE); bead_r1 -0.043 (-1.1 SE)
- brightness + beading + cut, traced_w: at the fitted point (surface) ridge_over_W -0.002; beading +0.000; cut15_over_W +0.006; ridge_fwhm_um -0.902; ends_per_mm -1.916; closed_share -0.001; bead_r1 -0.043. At the nearest cell (CV 0.42, B 0.269): ridge_over_W -0.018 (-3.2 SE); beading +0.009 (+1.2 SE); cut15_over_W -0.009 (-1.8 SE); ridge_fwhm_um -0.913 (-5.6 SE); ends_per_mm -1.453 (-3.0 SE); closed_share +0.002 (+0.2 SE); bead_r1 -0.043 (-1.1 SE)

Box of the grid: CV 0.32 to 0.72, B 0.095 to 0.380.

