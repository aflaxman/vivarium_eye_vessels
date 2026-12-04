# circular test, truth LN at CV 0.5, B 0.16 (21 Giarratano fit regions)

Layouts (mean over the regions): hand_mm_per_mm2 24.99, traced_mm_per_mm2 20.95, hand_mean_lumen_um 9.35, traced_mean_lumen_um 9.60, hand_share_over_9um 0.28, traced_share_over_9um 0.32

## At the planted numbers: rendering of each layout minus the truth picture (paired over the regions)

| statistic | truth mean | true layout (hand_w): miss, in SE | traced layout: miss, in SE | traced - true, in SE |
|---|---|---|---|---|
| ridge_over_W | 0.502 | +0.028 (+9.4) | +0.028 (+9.4) | +0.000 (+0.0) |
| beading | 0.150 | -0.022 (-2.9) | -0.022 (-2.9) | +0.000 (+0.0) |
| cut15_over_W | 0.411 | +0.024 (+6.4) | +0.024 (+6.4) | +0.000 (+0.0) |
| ridge_fwhm_um | 22.963 | +0.071 (+1.1) | +0.071 (+1.1) | +0.000 (+0.0) |
| ends_per_mm | 25.769 | -0.088 (-0.2) | -0.088 (-0.2) | +0.000 (+0.0) |
| closed_share | 0.097 | -0.020 (-2.2) | -0.020 (-2.2) | +0.000 (+0.0) |
| bead_r1 | 0.206 | +0.014 (+0.3) | +0.014 (+0.3) | +0.000 (+0.0) |

## The fit on the grid (planted: CV 0.50, B 0.16)

| cost | layout | CV returned [95 %] | B returned [95 %] | least cost |
|---|---|---|---|---|
| brightness + beading | hand_w | 0.66 [0.57, 0.72] | 0.136 [0.101, 0.199] | 0.000 |
| brightness + beading + cut | hand_w | 0.66 [0.56, 0.72] | 0.133 [0.094, 0.197] | 0.006 |

## Every statistic at the fitted point
- brightness + beading, hand_w: at the fitted point (surface) ridge_over_W +0.000; beading +0.000; cut15_over_W -0.006; ridge_fwhm_um +0.239; ends_per_mm +0.693; closed_share -0.017; bead_r1 -0.041. At the nearest cell (CV 0.62, B 0.160): ridge_over_W -0.001 (-0.5 SE); beading -0.006 (-0.9 SE); cut15_over_W -0.006 (-2.6 SE); ridge_fwhm_um +0.017 (+0.3 SE); ends_per_mm +0.554 (+1.2 SE); closed_share -0.018 (-2.0 SE); bead_r1 -0.038 (-0.9 SE)
- brightness + beading + cut, hand_w: at the fitted point (surface) ridge_over_W +0.001; beading -0.000; cut15_over_W -0.006; ridge_fwhm_um +0.264; ends_per_mm +0.691; closed_share -0.017; bead_r1 -0.041. At the nearest cell (CV 0.62, B 0.113): ridge_over_W +0.022 (+7.4 SE); beading -0.010 (-1.4 SE); cut15_over_W +0.013 (+3.8 SE); ridge_fwhm_um +0.546 (+8.5 SE); ends_per_mm +0.545 (+1.1 SE); closed_share -0.018 (-2.1 SE); bead_r1 -0.059 (-1.5 SE)

Box of the grid: CV 0.32 to 0.72, B 0.080 to 0.320.

