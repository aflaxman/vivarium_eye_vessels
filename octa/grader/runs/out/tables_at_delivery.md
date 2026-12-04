Written 2026-12-04 00:08:21 UTC by `code/report_g1.py` from the harness's records and the readings of the saved networks. 13 of 30 planned trainings have a record (13 read again from their weights); 0 failed. Development parts only. A point is 0.01 of a score.

### Giarratano, every visible vessel (Dice; 30 development regions, validation part 22 to 30)

| trained on | seeds | Dice at its own threshold (threshold) | at the graders' marked fraction | on the validation part alone: own threshold / graders' fraction | marks on the real pictures (graders: 0.415) | marks on its own 9 validation pictures (its label there) |
|---|---|---|---|---|---|---|
| best filter (vesselness), as it stands | - | 0.861 (optimistic: searched on training pictures) | marks 0.440 as it stands | 0.848 | 0.440 | - |
| NULL SET (random curves, no anatomy) (device of the set is generic, of the test set optovue_rtvue_xr) | 0, 1, 2 | 0.842 / 0.834 / 0.834 (mean 0.836) (0.5 / 0.5 / 0.5) | 0.839 / 0.832 / 0.834 (mean 0.835) | 0.826 / 0.819 / 0.817 (mean 0.821) / 0.832 / 0.820 / 0.824 (mean 0.825) | 0.454 / 0.433 / 0.446 (mean 0.445) | 0.443 / 0.439 / 0.441 (mean 0.441) (0.438) |
| earlier simulator (Kreitner et al. 2024) (slab of the set is inner_retina, of the test set svc) | 0, 1, 2 | 0.837 / 0.839 / 0.841 (mean 0.839) (0.5 / 0.5 / 0.5) | 0.839 / 0.841 / 0.842 (mean 0.841) | 0.823 / 0.825 / 0.829 (mean 0.826) / 0.822 / 0.824 / 0.829 (mean 0.825) | 0.402 / 0.401 / 0.405 (mean 0.403) | 0.434 / 0.429 / 0.435 (mean 0.433) (0.415) |
| `r2_units_all_svc`: old label, units | 0, 1 | 0.856 / 0.854 (mean 0.855) (0.5 / 0.45) | 0.856 / 0.855 (mean 0.856) | 0.838 / 0.834 (mean 0.836) / 0.847 / 0.846 (mean 0.847) | 0.466 / 0.467 (mean 0.467) | 0.455 / 0.458 (mean 0.457) (0.465) |
| `g1_units_svc`: NEW rule, units | 0 | 0.865 (0.2) | 0.861 | 0.843 / 0.846 | 0.448 | 0.425 (0.431) |
| `g1s_units_svc`: stricter variant, units | not run yet | | | | | |
| `r2_sprouts_all_svc`: old label, sprouts | 0, 1 | 0.843 / 0.839 (mean 0.841) (0.5 / 0.45) | 0.849 / 0.849 (mean 0.849) | 0.813 / 0.807 (mean 0.810) / 0.834 / 0.833 (mean 0.834) | 0.493 / 0.504 (mean 0.499) | 0.515 / 0.518 (mean 0.517) (0.523) |
| `g1_sprouts_svc`: NEW rule, sprouts | 0 | 0.868 (0.3) | 0.866 | 0.842 / 0.851 | 0.468 | 0.488 (0.491) |

New label minus the label before, on the same pictures (points of Dice; mean over every pairing of trainings, in brackets the smallest and the largest pairing):

| new set | minus | at their own thresholds | at equal marked fraction | at the graders' fraction | validation part: own / graders' fraction | two trainings of one set apart (own / graders') | carried |
|---|---|---|---|---|---|---|---|
| `g1_units_svc` | `r2_units_all_svc` | +1.0 (+0.9 to +1.1) | +0.8 (+0.7 to +0.9) | +0.5 (+0.5 to +0.6) | +0.7 (+0.5 to +0.9) / -0.0 (-0.1 to +0.0) | 0.2 / 0.1 | in sign only |
| `g1_sprouts_svc` | `r2_sprouts_all_svc` | +2.7 (+2.5 to +2.9) | +1.9 (+1.9 to +1.9) | +1.7 (+1.7 to +1.7) | +3.2 (+2.9 to +3.5) / +1.7 (+1.7 to +1.8) | 0.4 / 0.0 | yes, up |
| `g1s_units_svc` | `r2_units_all_svc` | not run yet | | | | | |

Further pairs (a minus b):

| what | a | b | at their own thresholds | at the graders' fraction | validation part: own / graders' fraction | two trainings of one set apart (own / graders') | carried |
|---|---|---|---|---|---|---|---|
| units minus sprouts, new label | `g1_units_svc` | `g1_sprouts_svc` | -0.4 | -0.5 | +0.1 / -0.5 | one training each / one training each | in sign only |

What the networks mark on the real development pictures against what the graders mark (means over the pictures and over the seeds read; missed: share of the label left unmarked; outside: share of the marks off the label; far: further than 2 px from the other):

| trained on | own threshold: marked / missed / outside / far outside / far missed | at the graders' fraction: missed / outside / far outside / far missed |
|---|---|---|
| earlier simulator (Kreitner et al. 2024) | 0.402 / 0.163 / 0.154 / 0.020 / 0.007 | 0.148 / 0.165 / 0.021 / 0.006 |
| `r2_units_all_svc` | 0.466 / 0.088 / 0.190 / 0.021 / 0.001 | 0.141 / 0.143 / 0.017 / 0.002 |
| `g1_units_svc` | 0.448 / 0.095 / 0.167 / 0.015 / 0.004 | 0.132 / 0.140 / 0.012 / 0.007 |
| `r2_sprouts_all_svc` | 0.493 / 0.071 / 0.223 / 0.032 / 0.000 | 0.145 / 0.150 / 0.025 / 0.001 |
| `g1_sprouts_svc` | 0.468 / 0.069 / 0.181 / 0.019 / 0.001 | 0.127 / 0.135 / 0.014 / 0.004 |

### ROSE-1 superficial, thick or thin (Dice; train folder 01 to 30, validation part 26 to 30)

| trained on | seeds | Dice at its own threshold (threshold) | at the graders' marked fraction | on the validation part alone: own threshold / graders' fraction | marks on the real pictures (graders: 0.197) | marks on its own 9 validation pictures (its label there) |
|---|---|---|---|---|---|---|
| best filter (vesselness), as it stands | - | 0.740 (optimistic: searched on training pictures) | marks 0.188 as it stands | 0.719 | 0.188 | - |
| NULL SET (random curves, no anatomy) (device of the set is generic, of the test set optovue_rtvue_xr) | 0, 1 | 0.509 / 0.532 (mean 0.521) (0.45 / 0.4) | 0.603 / 0.588 (mean 0.595) | 0.499 / 0.517 (mean 0.508) / 0.584 / 0.569 (mean 0.577) | 0.083 / 0.102 (mean 0.093) | 0.205 / 0.206 (mean 0.206) (0.202) |
| earlier simulator (Kreitner et al. 2024) (slab of the set is inner_retina, of the test set svc) | 0, 1 | 0.687 / 0.688 (mean 0.687) (0.5 / 0.5) | 0.690 / 0.692 (mean 0.691) | 0.668 / 0.669 (mean 0.668) / 0.672 / 0.676 (mean 0.674) | 0.219 / 0.224 (mean 0.222) | 0.229 / 0.231 (mean 0.230) (0.226) |
| `r2_units_all_svc`: old label, units | 0, 1 | 0.673 / 0.672 (mean 0.673) (0.45 / 0.45) | 0.699 / 0.698 (mean 0.698) | 0.652 / 0.650 (mean 0.651) / 0.679 / 0.676 (mean 0.677) | 0.257 / 0.257 (mean 0.257) | 0.286 / 0.287 (mean 0.286) (0.288) |
| `g1_units_svc`: NEW rule, units | 0 | 0.681 (0.3) | 0.687 | 0.658 / 0.665 | 0.220 | 0.254 (0.246) |
| `g1s_units_svc`: stricter variant, units | not run yet | | | | | |
| `g1w_units_svc`: wandering lines, units | not run yet | | | | | |
| `g1l_units_svc`: looser variant, units | not run yet | | | | | |
| `r2_sprouts_all_svc`: old label, sprouts | 0, 1 | 0.667 / 0.667 (mean 0.667) (0.45 / 0.45) | 0.704 / 0.704 (mean 0.704) | 0.648 / 0.646 (mean 0.647) / 0.685 / 0.684 (mean 0.684) | 0.269 / 0.268 (mean 0.268) | 0.274 / 0.279 (mean 0.277) (0.289) |
| `g1_sprouts_svc`: NEW rule, sprouts | 0 | 0.674 (0.3) | 0.684 | 0.651 / 0.662 | 0.230 | 0.247 (0.244) |

New label minus the label before, on the same pictures (points of Dice; mean over every pairing of trainings, in brackets the smallest and the largest pairing):

| new set | minus | at their own thresholds | at equal marked fraction | at the graders' fraction | validation part: own / graders' fraction | two trainings of one set apart (own / graders') | carried |
|---|---|---|---|---|---|---|---|
| `g1_units_svc` | `r2_units_all_svc` | +0.8 (+0.8 to +0.9) | -0.9 (-1.0 to -0.9) | -1.2 (-1.2 to -1.1) | +0.7 (+0.7 to +0.8) / -1.3 (-1.4 to -1.1) | 0.1 / 0.2 | in sign only (the sign does not hold at the graders' fraction) |
| `g1_sprouts_svc` | `r2_sprouts_all_svc` | +0.8 (+0.7 to +0.8) | -1.4 (-1.4 to -1.3) | -2.0 (-2.0 to -2.0) | +0.4 (+0.3 to +0.4) / -2.2 (-2.3 to -2.1) | 0.0 / 0.0 | in sign only (the sign does not hold at the graders' fraction) |
| `g1s_units_svc` | `r2_units_all_svc` | not run yet | | | | | |
| `g1w_units_svc` | `r2_units_all_svc` | not run yet | | | | | |
| `g1l_units_svc` | `r2_units_all_svc` | not run yet | | | | | |

Further pairs (a minus b):

| what | a | b | at their own thresholds | at the graders' fraction | validation part: own / graders' fraction | two trainings of one set apart (own / graders') | carried |
|---|---|---|---|---|---|---|---|
| units minus sprouts, new label | `g1_units_svc` | `g1_sprouts_svc` | +0.7 | +0.2 | +0.7 / +0.2 | one training each / one training each | in sign only |

What the networks mark on the real development pictures against what the graders mark (means over the pictures and over the seeds read; missed: share of the label left unmarked; outside: share of the marks off the label; far: further than 2 px from the other):

| trained on | own threshold: marked / missed / outside / far outside / far missed | thick left unmarked / lines off thick with no mark at them | marks on thick / at a line off thick / elsewhere | border frame of 32 px: marked (label) / outside; inside: marked (label) / outside | at the graders' fraction: missed / outside / far outside / far missed |
|---|---|---|---|---|---|
| earlier simulator (Kreitner et al. 2024) | 0.219 / 0.266 / 0.349 / 0.099 / 0.073 | 0.157 / 0.432 | 0.590 / 0.124 / 0.286 | 0.230 (0.181) / 0.394; 0.213 (0.206) / 0.320 | 0.302 / 0.311 / 0.083 / 0.091 |
| `r2_units_all_svc` | 0.257 / 0.217 / 0.405 / 0.131 / 0.042 | 0.117 / 0.334 | 0.529 / 0.135 / 0.337 | 0.256 (0.181) / 0.434; 0.257 (0.206) / 0.388 | 0.294 / 0.302 / 0.074 / 0.106 |
| `g1_units_svc` | 0.220 / 0.272 / 0.355 / 0.117 / 0.045 | 0.164 / 0.368 | 0.584 / 0.126 / 0.290 | 0.226 (0.181) / 0.392; 0.217 (0.206) / 0.333 | 0.306 / 0.314 / 0.093 / 0.065 |
| `r2_sprouts_all_svc` | 0.269 / 0.204 / 0.422 / 0.143 / 0.031 | 0.106 / 0.293 | 0.512 / 0.136 / 0.352 | 0.271 (0.181) / 0.455; 0.268 (0.206) / 0.402 | 0.288 / 0.297 / 0.068 / 0.125 |
| `g1_sprouts_svc` | 0.230 / 0.262 / 0.375 / 0.132 / 0.033 | 0.158 / 0.317 | 0.563 / 0.131 / 0.306 | 0.236 (0.181) / 0.411; 0.227 (0.206) / 0.352 | 0.309 / 0.317 / 0.097 / 0.057 |

### ROSE-1 deep, centre lines (cl-F1 at 3 px; train folder 01 to 30, validation part 26 to 30)

| trained on | seeds | cl-F1 at 3 px at its own threshold (threshold) | at the graders' marked fraction | on the validation part alone: own threshold / graders' fraction | marks on the real pictures (graders: 0.035) | marks on its own 9 validation pictures (its label there) | cl-rec at 3 px / cl-prec at 3 px / cl-F1 in the labelled zone / share of its marks in that zone (the zone is 0.12 of a picture), at its threshold |
|---|---|---|---|---|---|---|---|
| best filter (vesselness), as it stands | - | 0.367 (optimistic: searched on training pictures) | marks 0.021 as it stands | 0.353 | 0.021 | - | 0.454 / 0.357 / 0.593 / 0.390 |
| NULL SET (random curves, no anatomy) (device of the set is generic, of the test set optovue_rtvue_xr; slab of the set is svc, of the test set dvc) | 0 | 0.190 (0.5) | 0.293 | 0.177 / 0.290 | 0.247 | 0.289 (0.296) | 0.870 / 0.108 / 0.866 / 0.127 |
| earlier simulator (Kreitner et al. 2024) (slab of the set is inner_retina, of the test set dvc) | 0 | 0.168 (0.5) | 0.314 | 0.157 / 0.296 | 0.423 | 0.408 (0.382) | 0.942 / 0.093 / 0.900 / 0.111 |
| `r2_units_loss_dvc`: old label on OTHER pictures (form 'loss'), units | 0 | 0.656 (0.95 END OF GRID) | 0.664 | 0.547 / 0.551 | 0.038 | 0.060 (0.072) | 0.701 / 0.650 / 0.756 / 0.772 |
| `g1old_units_dvc`: old label, same pictures, units | 0 | 0.615 (0.95 END OF GRID) | 0.695 | 0.538 / 0.595 | 0.055 | 0.074 (0.078) | 0.781 / 0.527 / 0.803 / 0.659 |
| `g1_units_dvc`: NEW rule, units | 0, 1 | 0.669 / 0.734 (mean 0.701) (0.85 / 0.95 END OF GRID) | 0.681 / 0.711 (mean 0.696) | 0.582 / 0.662 (mean 0.622) / 0.596 / 0.651 (mean 0.624) | 0.039 / 0.027 (mean 0.033) | 0.051 / 0.039 (mean 0.045) (0.051) | 0.812 / 0.744 (mean 0.778) / 0.586 / 0.761 (mean 0.674) / 0.843 / 0.808 (mean 0.825) / 0.703 / 0.840 (mean 0.771) |
| `g1s_units_dvc`: stricter variant (ring 20 px), units | not run yet | | | | | | |
| `g1l_units_dvc`: looser variant (ring 30 px), units | not run yet | | | | | | |
| `r2_sprouts_loss_dvc`: old label on OTHER pictures (form 'loss'), sprouts | 0 | 0.660 (0.95 END OF GRID) | 0.719 | 0.584 / 0.611 | 0.052 | 0.078 (0.082) | 0.804 / 0.578 / 0.821 / 0.702 |
| `g1old_sprouts_dvc`: old label, same pictures, sprouts | 0 | 0.667 (0.95 END OF GRID) | 0.733 | 0.575 / 0.620 | 0.055 | 0.090 (0.088) | 0.829 / 0.579 / 0.827 / 0.726 |
| `g1_sprouts_dvc`: NEW rule, sprouts | 0 | 0.689 (0.95 END OF GRID) | 0.683 | 0.609 / 0.605 | 0.033 | 0.049 (0.058) | 0.799 / 0.630 / 0.844 / 0.711 |

New label minus the label before, on the same pictures (points of cl-F1 at 3 px; mean over every pairing of trainings, in brackets the smallest and the largest pairing):

| new set | minus | at their own thresholds | at the graders' fraction | validation part: own / graders' fraction | at the best threshold tried | cl-rec at 3 px / cl-prec at 3 px / cl-F1 in the labelled zone, at their own thresholds | two trainings of one set apart (own / graders') | carried |
|---|---|---|---|---|---|---|---|---|
| `g1_units_dvc` | `g1old_units_dvc` | +8.6 (+5.3 to +11.9) | +0.1 (-1.5 to +1.6) | +8.4 (+4.4 to +12.5) / +2.9 (+0.1 to +5.6) | -0.2 (-3.5 to +3.1) | -0.3 (-3.6 to +3.1) / +14.7 (+5.9 to +23.4) / +2.2 (+0.5 to +4.0) | 6.6 / 3.0 | in sign only (the sign does not hold at the graders' fraction) |
| `g1_sprouts_dvc` | `g1old_sprouts_dvc` | +2.2 | -5.0 | +3.4 / -1.4 | -2.1 | -3.0 / +5.1 / +1.7 | one training each / one training each | in sign only (the sign does not hold at the graders' fraction) |
| `g1s_units_dvc` | `g1old_units_dvc` | not run yet | | | | | | |
| `g1l_units_dvc` | `g1old_units_dvc` | not run yet | | | | | | |

Further pairs (a minus b):

| what | a | b | at their own thresholds | at the graders' fraction | validation part: own / graders' fraction | two trainings of one set apart (own / graders') | carried |
|---|---|---|---|---|---|---|---|
| units minus sprouts, new label | `g1_units_dvc` | `g1_sprouts_dvc` | +1.2 (-2.1 to +4.5) | +1.3 (-0.2 to +2.8) | +1.3 (-2.8 to +5.3) / +1.8 (-0.9 to +4.6) | 6.6 / 3.0 | no (the sign does not hold in every pairing of trainings) |
| form 'all' minus form 'loss' of the pictures, old label (units) | `g1old_units_dvc` | `r2_units_loss_dvc` | -4.0 | +3.1 | -0.9 / +4.3 | one training each / one training each | in sign only (the sign does not hold at the graders' fraction) |
| form 'all' minus form 'loss' of the pictures, old label (sprouts) | `g1old_sprouts_dvc` | `r2_sprouts_loss_dvc` | +0.7 | +1.4 | -0.9 / +0.8 | one training each / one training each | in sign only |

What the networks mark on the real development pictures against what the graders mark (means over the pictures and over the seeds read; missed: share of the label left unmarked; outside: share of the marks off the label; far: further than 2 px from the other):

| trained on | own threshold: marked / missed / outside / far outside / far missed | cl-rec at 3 px / cl-prec at 3 px / share of marks in the labelled zone | at the fraction of the graders' grown lines: missed / outside / far outside / far missed | there: cl-rec / cl-prec / share in zone |
|---|---|---|---|---|
| earlier simulator (Kreitner et al. 2024) | 0.423 / 0.157 / 0.930 / 0.902 / 0.047 | 0.942 / 0.093 / 0.112 | 0.801 / 0.804 / 0.780 / 0.422 | 0.662 / 0.211 / 0.233 |
| `r2_units_loss_dvc` | 0.038 / 0.431 / 0.489 / 0.313 / 0.305 | 0.701 / 0.650 / 0.776 | 0.444 / 0.469 / 0.293 / 0.314 | 0.692 / 0.674 / 0.797 |
| `g1old_units_dvc` | 0.055 / 0.340 / 0.586 / 0.422 / 0.216 | 0.781 / 0.527 / 0.663 | 0.434 / 0.459 / 0.283 / 0.274 | 0.732 / 0.689 / 0.807 |
| `g1_units_dvc` | 0.033 / 0.445 / 0.414 / 0.287 / 0.235 | 0.778 / 0.674 / 0.775 | 0.422 / 0.441 / 0.307 / 0.221 | 0.790 / 0.648 / 0.756 |
| `r2_sprouts_loss_dvc` | 0.052 / 0.318 / 0.545 / 0.375 / 0.197 | 0.804 / 0.578 / 0.706 | 0.410 / 0.433 / 0.270 / 0.247 | 0.764 / 0.700 / 0.805 |
| `g1old_sprouts_dvc` | 0.055 / 0.298 / 0.548 / 0.372 / 0.174 | 0.829 / 0.579 / 0.729 | 0.405 / 0.421 / 0.247 / 0.237 | 0.776 / 0.725 / 0.850 |
| `g1_sprouts_dvc` | 0.033 / 0.457 / 0.444 / 0.335 / 0.218 | 0.799 / 0.630 / 0.714 | 0.441 / 0.459 / 0.348 / 0.209 | 0.809 / 0.614 / 0.702 |

### OCTA-500 3 mm, large vessels (Dice; eyes 10301 to 10450, validation part 10441 to 10450)

| trained on | seeds | Dice at its own threshold (threshold) | at the graders' marked fraction | on the validation part alone: own threshold / graders' fraction | marks on the real pictures (graders: 0.065) | marks on its own 9 validation pictures (its label there) |
|---|---|---|---|---|---|---|
| best filter (adaptive_threshold), as it stands | - | 0.812 (optimistic: searched on training pictures) | marks 0.065 as it stands | 0.802 | 0.065 | - |
| NULL SET (random curves, no anatomy) (device of the set is generic, of the test set optovue_rtvue_xr; slab of the set is svc, of the test set inner_retina) | 0, 1, 2 | 0.615 / 0.598 / 0.622 (mean 0.611) (0.45 / 0.45 / 0.5) | 0.622 / 0.608 / 0.625 (mean 0.618) | 0.604 / 0.587 / 0.608 (mean 0.600) / 0.590 / 0.580 / 0.595 (mean 0.589) | 0.033 / 0.031 / 0.034 (mean 0.033) | 0.079 / 0.075 / 0.076 (mean 0.077) (0.071) |
| earlier simulator (Kreitner et al. 2024) | 0, 1, 2 | 0.788 / 0.791 / 0.793 (mean 0.791) (0.55 / 0.55 / 0.55) | 0.802 / 0.804 / 0.807 (mean 0.804) | 0.787 / 0.790 / 0.791 (mean 0.789) / 0.803 / 0.806 / 0.807 (mean 0.805) | 0.081 / 0.083 / 0.082 (mean 0.082) | 0.097 / 0.096 / 0.098 (mean 0.097) (0.091) |
| earlier simulator's pictures with stroke labels | 0 | 0.831 (0.5) | 0.834 | 0.825 / 0.826 | 0.060 | 0.072 (0.067) |
| `r2_units_all_inner`: pilot's label, same pictures, units | 0, 1 | 0.806 / 0.805 (mean 0.805) (0.5 / 0.5) | 0.836 / 0.838 (mean 0.837) | 0.805 / 0.803 (mean 0.804) / 0.832 / 0.833 (mean 0.832) | 0.049 / 0.049 (mean 0.049) | 0.054 / 0.055 (mean 0.054) (0.051) |
| `r2_units_loss_inner_large2`: large2 by lumen on OTHER pictures (form 'loss'), units | 0, 1 | 0.862 / 0.858 (mean 0.860) (0.5 / 0.5) | 0.868 / 0.866 (mean 0.867) | 0.861 / 0.860 (mean 0.860) / 0.864 / 0.863 (mean 0.863) | 0.057 / 0.056 (mean 0.057) | 0.070 / 0.068 (mean 0.069) (0.067) |
| `g1lumen_units_inner`: large2 by lumen, same pictures, units | 0 | 0.878 (0.5) | 0.877 | 0.874 / 0.873 | 0.064 | 0.069 (0.067) |
| `g1_units_inner`: NEW: large2 read from the picture, units | 0 | 0.839 (0.15) | 0.837 | 0.833 / 0.832 | 0.063 | 0.057 (0.059) |
| `r2_sprouts_all_inner`: pilot's label, same pictures, sprouts | 0, 1 | 0.810 / 0.812 (mean 0.811) (0.5 / 0.5) | 0.837 / 0.837 (mean 0.837) | 0.806 / 0.809 (mean 0.808) / 0.831 / 0.833 (mean 0.832) | 0.050 / 0.050 (mean 0.050) | 0.052 / 0.052 (mean 0.052) (0.051) |
| `r2_sprouts_loss_inner_large2`: large2 by lumen on OTHER pictures (form 'loss'), sprouts | 0, 1 | 0.865 / 0.864 (mean 0.864) (0.5 / 0.5) | 0.867 / 0.868 (mean 0.868) | 0.863 / 0.861 (mean 0.862) / 0.864 / 0.865 (mean 0.864) | 0.059 / 0.058 (mean 0.058) | 0.071 / 0.067 (mean 0.069) (0.069) |
| `g1lumen_sprouts_inner`: large2 by lumen, same pictures, sprouts | 0 | 0.878 (0.5) | 0.879 | 0.874 / 0.875 | 0.067 | 0.069 (0.069) |
| `g1_sprouts_inner`: NEW: large2 read from the picture, sprouts | 0 | 0.843 (0.35) | 0.842 | 0.835 / 0.836 | 0.058 | 0.053 (0.055) |

New label minus the label before, on the same pictures (points of Dice; mean over every pairing of trainings, in brackets the smallest and the largest pairing):

| new set | minus | at their own thresholds | at equal marked fraction | at the graders' fraction | validation part: own / graders' fraction | two trainings of one set apart (own / graders') | carried |
|---|---|---|---|---|---|---|---|
| `g1_units_inner` | `r2_units_all_inner` | +3.4 (+3.3 to +3.4) | +0.2 (+0.2 to +0.3) | +0.0 (-0.1 to +0.1) | +2.9 (+2.8 to +3.0) / -0.0 (-0.1 to +0.0) | 0.1 / 0.2 | in sign only (the sign does not hold at the graders' fraction) |
| `g1_sprouts_inner` | `r2_sprouts_all_inner` | +3.2 (+3.1 to +3.3) | +0.7 (+0.7 to +0.8) | +0.6 (+0.5 to +0.6) | +2.7 (+2.5 to +2.8) / +0.5 (+0.3 to +0.6) | 0.2 / 0.1 | yes, up |
| `g1lumen_units_inner` | `r2_units_all_inner` | +7.2 (+7.2 to +7.3) | +3.0 (+3.0 to +3.0) | +4.0 (+3.9 to +4.1) | +7.0 (+6.9 to +7.1) / +4.0 (+4.0 to +4.1) | 0.1 / 0.2 | yes, up |
| `g1lumen_sprouts_inner` | `r2_sprouts_all_inner` | +6.8 (+6.7 to +6.9) | +3.2 (+3.2 to +3.3) | +4.2 (+4.2 to +4.2) | +6.7 (+6.5 to +6.8) / +4.3 (+4.2 to +4.4) | 0.2 / 0.1 | yes, up |

Further pairs (a minus b):

| what | a | b | at their own thresholds | at the graders' fraction | validation part: own / graders' fraction | two trainings of one set apart (own / graders') | carried |
|---|---|---|---|---|---|---|---|
| picture form minus lumen form of large2, same pictures (units) | `g1_units_inner` | `g1lumen_units_inner` | -3.9 | -4.0 | -4.1 / -4.1 | one training each / one training each | yes, down (one training on each side: no spread known) |
| picture form minus lumen form of large2, same pictures (sprouts) | `g1_sprouts_inner` | `g1lumen_sprouts_inner` | -3.6 | -3.7 | -4.0 / -3.9 | one training each / one training each | yes, down (one training on each side: no spread known) |
| form 'all' minus form 'loss' of the pictures, same lumen-cut label (units) | `g1lumen_units_inner` | `r2_units_loss_inner_large2` | +1.8 (+1.6 to +1.9) | +1.0 (+0.9 to +1.2) | +1.3 (+1.2 to +1.4) / +0.9 (+0.9 to +1.0) | 0.4 / 0.2 | yes, up |
| form 'all' minus form 'loss' of the pictures, same lumen-cut label (sprouts) | `g1lumen_sprouts_inner` | `r2_sprouts_loss_inner_large2` | +1.4 (+1.3 to +1.5) | +1.1 (+1.1 to +1.2) | +1.2 (+1.1 to +1.3) / +1.1 (+1.0 to +1.1) | 0.2 / 0.1 | yes, up |
| units minus sprouts, large2 read from the picture | `g1_units_inner` | `g1_sprouts_inner` | -0.4 | -0.5 | -0.2 / -0.4 | one training each / one training each | in sign only |
| units minus sprouts, large2 by lumen | `g1lumen_units_inner` | `g1lumen_sprouts_inner` | -0.1 | -0.2 | -0.0 / -0.2 | one training each / one training each | in sign only |

What the networks mark on the real development pictures against what the graders mark (means over the pictures and over the seeds read; missed: share of the label left unmarked; outside: share of the marks off the label; far: further than 2 px from the other):

| trained on | own threshold: marked / missed / outside / far outside / far missed | at the graders' fraction: missed / outside / far outside / far missed |
|---|---|---|
| earlier simulator (Kreitner et al. 2024) | 0.081 / 0.119 / 0.285 / 0.039 / 0.076 | 0.196 / 0.197 / 0.017 / 0.127 |
| `r2_units_all_inner` | 0.049 / 0.295 / 0.058 / 0.005 / 0.118 | 0.161 / 0.165 / 0.030 / 0.059 |
| `r2_units_loss_inner_large2` | 0.057 / 0.190 / 0.078 / 0.006 / 0.112 | 0.130 / 0.133 / 0.014 / 0.080 |
| `g1lumen_units_inner` | 0.064 / 0.132 / 0.111 / 0.011 / 0.071 | 0.120 / 0.123 / 0.013 / 0.066 |
| `g1_units_inner` | 0.063 / 0.177 / 0.142 / 0.008 / 0.124 | 0.160 / 0.163 / 0.011 / 0.114 |
| `r2_sprouts_all_inner` | 0.050 / 0.286 / 0.064 / 0.006 / 0.112 | 0.161 / 0.164 / 0.031 / 0.058 |
| `r2_sprouts_loss_inner_large2` | 0.059 / 0.177 / 0.085 / 0.011 / 0.100 | 0.130 / 0.133 / 0.022 / 0.076 |
| `g1lumen_sprouts_inner` | 0.067 / 0.112 / 0.129 / 0.018 / 0.058 | 0.119 / 0.122 / 0.016 / 0.061 |
| `g1_sprouts_inner` | 0.058 / 0.201 / 0.106 / 0.008 / 0.131 | 0.155 / 0.157 / 0.013 / 0.106 |

