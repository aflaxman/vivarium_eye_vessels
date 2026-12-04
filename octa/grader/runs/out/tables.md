Written 2026-12-04 01:20:03 UTC by `code/report_g1.py` from the harness's records and the readings of the saved networks. 30 of 30 planned trainings have a record (30 read again from their weights); 0 failed. Development parts only. A point is 0.01 of a score.

### Giarratano, every visible vessel (Dice; 30 development regions, validation part 22 to 30)

| trained on | seeds | Dice at its own threshold (threshold) | at the graders' marked fraction | on the validation part alone: own threshold / graders' fraction | marks on the real pictures (graders: 0.415) | marks on its own 9 validation pictures (its label there) |
|---|---|---|---|---|---|---|
| best filter (vesselness), as it stands | - | 0.861 (optimistic: searched on training pictures) | marks 0.440 as it stands | 0.848 | 0.440 | - |
| NULL SET (random curves, no anatomy) (device of the set is generic, of the test set optovue_rtvue_xr) | 0, 1, 2 | 0.842 / 0.834 / 0.834 (mean 0.836) (0.5 / 0.5 / 0.5) | 0.839 / 0.832 / 0.834 (mean 0.835) | 0.826 / 0.819 / 0.817 (mean 0.821) / 0.832 / 0.820 / 0.824 (mean 0.825) | 0.454 / 0.433 / 0.446 (mean 0.445) | 0.443 / 0.439 / 0.441 (mean 0.441) (0.438) |
| earlier simulator (Kreitner et al. 2024) (slab of the set is inner_retina, of the test set svc) | 0, 1, 2 | 0.837 / 0.839 / 0.841 (mean 0.839) (0.5 / 0.5 / 0.5) | 0.839 / 0.841 / 0.842 (mean 0.841) | 0.823 / 0.825 / 0.829 (mean 0.826) / 0.822 / 0.824 / 0.829 (mean 0.825) | 0.402 / 0.401 / 0.405 (mean 0.403) | 0.434 / 0.429 / 0.435 (mean 0.433) (0.415) |
| `r2_units_all_svc`: old label, units | 0, 1 | 0.856 / 0.854 (mean 0.855) (0.5 / 0.45) | 0.856 / 0.855 (mean 0.856) | 0.838 / 0.834 (mean 0.836) / 0.847 / 0.846 (mean 0.847) | 0.466 / 0.467 (mean 0.467) | 0.455 / 0.458 (mean 0.457) (0.465) |
| `g1_units_svc`: NEW rule, units | 0, 1 | 0.865 / 0.864 (mean 0.864) (0.2 / 0.15) | 0.861 / 0.860 (mean 0.860) | 0.843 / 0.842 (mean 0.843) / 0.846 / 0.847 (mean 0.847) | 0.448 / 0.454 (mean 0.451) | 0.425 / 0.428 (mean 0.427) (0.431) |
| `g1s_units_svc`: stricter variant, units | 0 | 0.853 (0.25) | 0.857 | 0.839 / 0.840 | 0.402 | 0.396 (0.398) |
| `r2_sprouts_all_svc`: old label, sprouts | 0, 1 | 0.843 / 0.839 (mean 0.841) (0.5 / 0.45) | 0.849 / 0.849 (mean 0.849) | 0.813 / 0.807 (mean 0.810) / 0.834 / 0.833 (mean 0.834) | 0.493 / 0.504 (mean 0.499) | 0.515 / 0.518 (mean 0.517) (0.523) |
| `g1_sprouts_svc`: NEW rule, sprouts | 0, 1 | 0.868 / 0.861 (mean 0.864) (0.3 / 0.15) | 0.866 / 0.866 (mean 0.866) | 0.842 / 0.832 (mean 0.837) / 0.851 / 0.854 (mean 0.853) | 0.468 / 0.498 (mean 0.483) | 0.488 / 0.485 (mean 0.487) (0.491) |

New label minus the label before, on the same pictures (points of Dice; mean over every pairing of trainings, in brackets the smallest and the largest pairing):

| new set | minus | at their own thresholds | at equal marked fraction | at the graders' fraction | validation part: own / graders' fraction | two trainings of one set apart (own / graders') | carried |
|---|---|---|---|---|---|---|---|
| `g1_units_svc` | `r2_units_all_svc` | +1.0 (+0.8 to +1.1) | +0.8 (+0.7 to +0.9) | +0.5 (+0.4 to +0.6) | +0.7 (+0.4 to +0.9) / -0.0 (-0.1 to +0.1) | 0.2 / 0.1 | in sign only |
| `g1_sprouts_svc` | `r2_sprouts_all_svc` | +2.3 (+1.8 to +2.9) | +1.9 (+1.9 to +1.9) | +1.7 (+1.6 to +1.7) | +2.7 (+1.9 to +3.5) / +1.9 (+1.7 to +2.1) | 0.8 / 0.0 | yes, up |
| `g1s_units_svc` | `r2_units_all_svc` | -0.1 (-0.2 to -0.0) | +0.2 (+0.2 to +0.3) | +0.1 (+0.1 to +0.2) | +0.3 (+0.1 to +0.5) / -0.7 (-0.7 to -0.7) | 0.2 / 0.1 | in sign only (the sign does not hold at the graders' fraction) |

Further pairs (a minus b):

| what | a | b | at their own thresholds | at the graders' fraction | validation part: own / graders' fraction | two trainings of one set apart (own / graders') | carried |
|---|---|---|---|---|---|---|---|
| stricter minus fitted (units) | `g1s_units_svc` | `g1_units_svc` | -1.1 (-1.1 to -1.0) | -0.4 (-0.4 to -0.3) | -0.4 (-0.5 to -0.3) / -0.7 (-0.7 to -0.7) | 0.1 / 0.1 | yes, down |
| units minus sprouts, new label | `g1_units_svc` | `g1_sprouts_svc` | -0.0 (-0.4 to +0.4) | -0.5 (-0.6 to -0.5) | +0.5 (-0.0 to +1.1) / -0.6 (-0.8 to -0.4) | 0.8 / 0.1 | no (the sign does not hold in every pairing of trainings) |

What the networks mark on the real development pictures against what the graders mark (means over the pictures and over the seeds read; missed: share of the label left unmarked; outside: share of the marks off the label; far: further than 2 px from the other):

| trained on | own threshold: marked / missed / outside / far outside / far missed | at the graders' fraction: missed / outside / far outside / far missed |
|---|---|---|
| NULL SET (random curves, no anatomy) | 0.454 / 0.113 / 0.195 / 0.023 / 0.002 | 0.156 / 0.162 / 0.018 / 0.004 |
| earlier simulator (Kreitner et al. 2024) | 0.402 / 0.163 / 0.154 / 0.020 / 0.007 | 0.148 / 0.165 / 0.021 / 0.006 |
| `r2_units_all_svc` | 0.466 / 0.088 / 0.190 / 0.021 / 0.001 | 0.141 / 0.143 / 0.017 / 0.002 |
| `g1_units_svc` | 0.451 / 0.092 / 0.170 / 0.014 / 0.004 | 0.133 / 0.140 / 0.011 / 0.007 |
| `g1s_units_svc` | 0.402 / 0.153 / 0.133 / 0.013 / 0.008 | 0.135 / 0.144 / 0.014 / 0.006 |
| `r2_sprouts_all_svc` | 0.493 / 0.071 / 0.223 / 0.032 / 0.000 | 0.145 / 0.150 / 0.025 / 0.001 |
| `g1_sprouts_svc` | 0.483 / 0.058 / 0.196 / 0.022 / 0.001 | 0.128 / 0.134 / 0.013 / 0.004 |

### ROSE-1 superficial, thick or thin (Dice; train folder 01 to 30, validation part 26 to 30)

| trained on | seeds | Dice at its own threshold (threshold) | at the graders' marked fraction | on the validation part alone: own threshold / graders' fraction | marks on the real pictures (graders: 0.197) | marks on its own 9 validation pictures (its label there) |
|---|---|---|---|---|---|---|
| best filter (vesselness), as it stands | - | 0.740 (optimistic: searched on training pictures) | marks 0.188 as it stands | 0.719 | 0.188 | - |
| NULL SET (random curves, no anatomy) (device of the set is generic, of the test set optovue_rtvue_xr) | 0, 1 | 0.509 / 0.532 (mean 0.521) (0.45 / 0.4) | 0.603 / 0.588 (mean 0.595) | 0.499 / 0.517 (mean 0.508) / 0.584 / 0.569 (mean 0.577) | 0.083 / 0.102 (mean 0.093) | 0.205 / 0.206 (mean 0.206) (0.202) |
| earlier simulator (Kreitner et al. 2024) (slab of the set is inner_retina, of the test set svc) | 0, 1 | 0.687 / 0.688 (mean 0.687) (0.5 / 0.5) | 0.690 / 0.692 (mean 0.691) | 0.668 / 0.669 (mean 0.668) / 0.672 / 0.676 (mean 0.674) | 0.219 / 0.224 (mean 0.222) | 0.229 / 0.231 (mean 0.230) (0.226) |
| `r2_units_all_svc`: old label, units | 0, 1 | 0.673 / 0.672 (mean 0.673) (0.45 / 0.45) | 0.699 / 0.698 (mean 0.698) | 0.652 / 0.650 (mean 0.651) / 0.679 / 0.676 (mean 0.677) | 0.257 / 0.257 (mean 0.257) | 0.286 / 0.287 (mean 0.286) (0.288) |
| `g1_units_svc`: NEW rule, units | 0, 1 | 0.681 / 0.683 (mean 0.682) (0.3 / 0.35) | 0.687 / 0.687 (mean 0.687) | 0.658 / 0.660 (mean 0.659) / 0.665 / 0.665 (mean 0.665) | 0.220 / 0.214 (mean 0.217) | 0.254 / 0.254 (mean 0.254) (0.246) |
| `g1s_units_svc`: stricter variant, units | 0 | 0.692 (0.25) | 0.695 | 0.673 / 0.674 | 0.166 | 0.185 (0.185) |
| `g1w_units_svc`: wandering lines, units | 0 | 0.686 (0.3) | 0.690 | 0.665 / 0.668 | 0.177 | 0.202 (0.247) |
| `g1l_units_svc`: looser variant, units | 0 | 0.641 (0.4) | 0.676 | 0.619 / 0.653 | 0.273 | 0.325 (0.311) |
| `r2_sprouts_all_svc`: old label, sprouts | 0, 1 | 0.667 / 0.667 (mean 0.667) (0.45 / 0.45) | 0.704 / 0.704 (mean 0.704) | 0.648 / 0.646 (mean 0.647) / 0.685 / 0.684 (mean 0.684) | 0.269 / 0.268 (mean 0.268) | 0.274 / 0.279 (mean 0.277) (0.289) |
| `g1_sprouts_svc`: NEW rule, sprouts | 0, 1 | 0.674 / 0.677 (mean 0.675) (0.3 / 0.35) | 0.684 / 0.687 (mean 0.686) | 0.651 / 0.654 (mean 0.652) / 0.662 / 0.665 (mean 0.664) | 0.230 / 0.230 (mean 0.230) | 0.247 / 0.245 (mean 0.246) (0.244) |

New label minus the label before, on the same pictures (points of Dice; mean over every pairing of trainings, in brackets the smallest and the largest pairing):

| new set | minus | at their own thresholds | at equal marked fraction | at the graders' fraction | validation part: own / graders' fraction | two trainings of one set apart (own / graders') | carried |
|---|---|---|---|---|---|---|---|
| `g1_units_svc` | `r2_units_all_svc` | +0.9 (+0.8 to +1.1) | -0.9 (-1.0 to -0.9) | -1.1 (-1.2 to -1.0) | +0.8 (+0.7 to +1.0) / -1.2 (-1.4 to -1.1) | 0.2 / 0.2 | in sign only (the sign does not hold at the graders' fraction) |
| `g1_sprouts_svc` | `r2_sprouts_all_svc` | +0.9 (+0.7 to +1.0) | -1.3 (-1.4 to -1.1) | -1.9 (-2.0 to -1.8) | +0.5 (+0.3 to +0.7) / -2.1 (-2.3 to -1.8) | 0.2 / 0.2 | in sign only (the sign does not hold at the graders' fraction) |
| `g1s_units_svc` | `r2_units_all_svc` | +1.9 (+1.9 to +2.0) | -0.4 (-0.4 to -0.3) | -0.3 (-0.4 to -0.2) | +2.2 (+2.1 to +2.3) / -0.3 (-0.5 to -0.1) | 0.1 / 0.2 | in sign only (the sign does not hold at the graders' fraction) |
| `g1w_units_svc` | `r2_units_all_svc` | +1.3 (+1.3 to +1.4) | -0.7 (-0.8 to -0.7) | -0.8 (-0.9 to -0.7) | +1.4 (+1.3 to +1.5) / -0.9 (-1.1 to -0.7) | 0.1 / 0.2 | in sign only (the sign does not hold at the graders' fraction) |
| `g1l_units_svc` | `r2_units_all_svc` | -3.1 (-3.2 to -3.1) | -2.3 (-2.3 to -2.2) | -2.3 (-2.4 to -2.2) | -3.2 (-3.3 to -3.1) / -2.4 (-2.6 to -2.2) | 0.1 / 0.2 | yes, down |

Further pairs (a minus b):

| what | a | b | at their own thresholds | at the graders' fraction | validation part: own / graders' fraction | two trainings of one set apart (own / graders') | carried |
|---|---|---|---|---|---|---|---|
| stricter minus fitted (units) | `g1s_units_svc` | `g1_units_svc` | +1.0 (+0.9 to +1.1) | +0.8 (+0.8 to +0.8) | +1.3 (+1.3 to +1.4) / +0.9 (+0.9 to +0.9) | 0.2 / 0.0 | in sign only |
| wandering minus exact lines (units) | `g1w_units_svc` | `g1_units_svc` | +0.4 (+0.3 to +0.5) | +0.3 (+0.3 to +0.3) | +0.6 (+0.5 to +0.7) / +0.4 (+0.3 to +0.4) | 0.2 / 0.0 | in sign only |
| looser minus fitted (units) | `g1l_units_svc` | `g1_units_svc` | -4.1 (-4.2 to -4.0) | -1.1 (-1.1 to -1.1) | -4.0 (-4.1 to -3.9) / -1.2 (-1.2 to -1.1) | 0.2 / 0.0 | yes, down |
| units minus sprouts, new label | `g1_units_svc` | `g1_sprouts_svc` | +0.7 (+0.5 to +0.9) | +0.2 (+0.0 to +0.3) | +0.7 (+0.4 to +0.9) / +0.1 (-0.1 to +0.3) | 0.2 / 0.2 | in sign only |

What the networks mark on the real development pictures against what the graders mark (means over the pictures and over the seeds read; missed: share of the label left unmarked; outside: share of the marks off the label; far: further than 2 px from the other):

| trained on | own threshold: marked / missed / outside / far outside / far missed | thick left unmarked / lines off thick with no mark at them | marks on thick / at a line off thick / elsewhere | border frame of 32 px: marked (label) / outside; inside: marked (label) / outside | at the graders' fraction: missed / outside / far outside / far missed |
|---|---|---|---|---|---|
| NULL SET (random curves, no anatomy) | 0.083 / 0.634 / 0.149 / 0.055 / 0.473 | 0.546 / 0.948 | 0.835 / 0.029 / 0.136 | 0.113 (0.181) / 0.203; 0.066 (0.206) / 0.095 | 0.392 / 0.397 / 0.198 / 0.118 |
| earlier simulator (Kreitner et al. 2024) | 0.219 / 0.266 / 0.349 / 0.099 / 0.073 | 0.157 / 0.432 | 0.590 / 0.124 / 0.286 | 0.230 (0.181) / 0.394; 0.213 (0.206) / 0.320 | 0.302 / 0.311 / 0.083 / 0.091 |
| `r2_units_all_svc` | 0.257 / 0.217 / 0.405 / 0.131 / 0.042 | 0.117 / 0.334 | 0.529 / 0.135 / 0.337 | 0.256 (0.181) / 0.434; 0.257 (0.206) / 0.388 | 0.294 / 0.302 / 0.074 / 0.106 |
| `g1_units_svc` | 0.217 / 0.276 / 0.350 / 0.114 / 0.046 | 0.168 / 0.374 | 0.589 / 0.125 / 0.286 | 0.223 (0.181) / 0.386; 0.214 (0.206) / 0.328 | 0.306 / 0.314 / 0.093 / 0.064 |
| `g1s_units_svc` | 0.166 / 0.356 / 0.245 / 0.051 / 0.129 | 0.232 / 0.644 | 0.711 / 0.082 / 0.206 | 0.172 (0.181) / 0.280; 0.162 (0.206) / 0.224 | 0.298 / 0.306 / 0.079 / 0.087 |
| `g1w_units_svc` | 0.177 / 0.341 / 0.278 / 0.056 / 0.187 | 0.214 / 0.730 | 0.680 / 0.078 / 0.242 | 0.183 (0.181) / 0.310; 0.174 (0.206) / 0.257 | 0.302 / 0.311 / 0.072 / 0.141 |
| `g1l_units_svc` | 0.273 / 0.229 / 0.447 / 0.191 / 0.012 | 0.139 / 0.199 | 0.486 / 0.144 / 0.370 | 0.283 (0.181) / 0.488; 0.266 (0.206) / 0.421 | 0.318 / 0.325 / 0.106 / 0.052 |
| `r2_sprouts_all_svc` | 0.269 / 0.204 / 0.422 / 0.143 / 0.031 | 0.106 / 0.293 | 0.512 / 0.136 / 0.352 | 0.271 (0.181) / 0.455; 0.268 (0.206) / 0.402 | 0.288 / 0.297 / 0.068 / 0.125 |
| `g1_sprouts_svc` | 0.230 / 0.261 / 0.374 / 0.131 / 0.033 | 0.157 / 0.316 | 0.563 / 0.132 / 0.305 | 0.235 (0.181) / 0.409; 0.227 (0.206) / 0.352 | 0.308 / 0.316 / 0.096 / 0.057 |

### ROSE-1 deep, centre lines (cl-F1 at 3 px; train folder 01 to 30, validation part 26 to 30)

| trained on | seeds | cl-F1 at 3 px at its own threshold (threshold) | at the graders' marked fraction | on the validation part alone: own threshold / graders' fraction | marks on the real pictures (graders: 0.035) | marks on its own 9 validation pictures (its label there) | cl-rec at 3 px / cl-prec at 3 px / cl-F1 in the labelled zone / share of its marks in that zone (the zone is 0.12 of a picture), at its threshold |
|---|---|---|---|---|---|---|---|
| best filter (vesselness), as it stands | - | 0.367 (optimistic: searched on training pictures) | marks 0.021 as it stands | 0.353 | 0.021 | - | 0.454 / 0.357 / 0.593 / 0.390 |
| NULL SET (random curves, no anatomy) (device of the set is generic, of the test set optovue_rtvue_xr; slab of the set is svc, of the test set dvc) | 0 | 0.190 (0.5) | 0.293 | 0.177 / 0.290 | 0.247 | 0.289 (0.296) | 0.870 / 0.108 / 0.866 / 0.127 |
| earlier simulator (Kreitner et al. 2024) (slab of the set is inner_retina, of the test set dvc) | 0 | 0.168 (0.5) | 0.314 | 0.157 / 0.296 | 0.423 | 0.408 (0.382) | 0.942 / 0.093 / 0.900 / 0.111 |
| `r2_units_loss_dvc`: old label on OTHER pictures (form 'loss'), units | 0 | 0.656 (0.95 END OF GRID) | 0.664 | 0.547 / 0.551 | 0.038 | 0.060 (0.072) | 0.701 / 0.650 / 0.756 / 0.772 |
| `g1old_units_dvc`: old label, same pictures, units | 0, 1 | 0.615 / 0.593 (mean 0.604) (0.95 END OF GRID / 0.95 END OF GRID) | 0.695 / 0.668 (mean 0.682) | 0.538 / 0.531 (mean 0.534) / 0.595 / 0.588 (mean 0.591) | 0.055 / 0.056 (mean 0.056) | 0.074 / 0.071 (mean 0.073) (0.078) | 0.781 / 0.754 (mean 0.767) / 0.527 / 0.515 (mean 0.521) / 0.803 / 0.788 (mean 0.796) / 0.659 / 0.638 (mean 0.649) |
| `g1_units_dvc`: NEW rule, units | 0, 1 | 0.669 / 0.734 (mean 0.701) (0.85 / 0.95 END OF GRID) | 0.681 / 0.711 (mean 0.696) | 0.582 / 0.662 (mean 0.622) / 0.596 / 0.651 (mean 0.624) | 0.039 / 0.027 (mean 0.033) | 0.051 / 0.039 (mean 0.045) (0.051) | 0.812 / 0.744 (mean 0.778) / 0.586 / 0.761 (mean 0.674) / 0.843 / 0.808 (mean 0.825) / 0.703 / 0.840 (mean 0.771) |
| `g1s_units_dvc`: stricter variant (ring 20 px), units | 0 | 0.702 (0.8) | 0.000 | 0.641 / 0.000 | 0.037 | 0.048 (0.039) | 0.803 / 0.647 / 0.840 / 0.743 |
| `g1l_units_dvc`: looser variant (ring 30 px), units | 0 | 0.477 (0.75) | 0.000 | 0.437 / 0.000 | 0.064 | 0.097 (0.064) | 0.797 / 0.350 / 0.834 / 0.427 |
| `r2_sprouts_loss_dvc`: old label on OTHER pictures (form 'loss'), sprouts | 0 | 0.660 (0.95 END OF GRID) | 0.719 | 0.584 / 0.611 | 0.052 | 0.078 (0.082) | 0.804 / 0.578 / 0.821 / 0.702 |
| `g1old_sprouts_dvc`: old label, same pictures, sprouts | 0, 1 | 0.667 / 0.709 (mean 0.688) (0.95 END OF GRID / 0.95 END OF GRID) | 0.733 / 0.734 (mean 0.734) | 0.575 / 0.622 (mean 0.598) / 0.620 / 0.638 (mean 0.629) | 0.055 / 0.049 (mean 0.052) | 0.090 / 0.084 (mean 0.087) (0.088) | 0.829 / 0.809 (mean 0.819) / 0.579 / 0.662 (mean 0.621) / 0.827 / 0.820 (mean 0.824) / 0.726 / 0.796 (mean 0.761) |
| `g1_sprouts_dvc`: NEW rule, sprouts | 0, 1 | 0.689 / 0.716 (mean 0.703) (0.95 END OF GRID / 0.95 END OF GRID) | 0.683 / 0.699 (mean 0.691) | 0.609 / 0.642 (mean 0.626) / 0.605 / 0.633 (mean 0.619) | 0.033 / 0.031 (mean 0.032) | 0.049 / 0.051 (mean 0.050) (0.058) | 0.799 / 0.806 (mean 0.803) / 0.630 / 0.665 (mean 0.648) / 0.844 / 0.850 (mean 0.847) / 0.711 / 0.755 (mean 0.733) |

New label minus the label before, on the same pictures (points of cl-F1 at 3 px; mean over every pairing of trainings, in brackets the smallest and the largest pairing):

| new set | minus | at their own thresholds | at the graders' fraction | validation part: own / graders' fraction | at the best threshold tried | cl-rec at 3 px / cl-prec at 3 px / cl-F1 in the labelled zone, at their own thresholds | two trainings of one set apart (own / graders') | carried |
|---|---|---|---|---|---|---|---|---|
| `g1_units_dvc` | `g1old_units_dvc` | +9.7 (+5.3 to +14.1) | +1.4 (-1.5 to +4.3) | +8.8 (+4.4 to +13.2) / +3.2 (+0.1 to +6.3) | +0.6 (-3.5 to +4.6) | +1.1 (-3.6 to +5.8) / +15.2 (+5.9 to +24.5) / +3.0 (+0.5 to +5.5) | 6.6 / 3.0 | in sign only (the sign does not hold at the graders' fraction) |
| `g1_sprouts_dvc` | `g1old_sprouts_dvc` | +1.4 (-2.0 to +4.9) | -4.3 (-5.1 to -3.5) | +2.7 (-1.2 to +6.7) / -1.0 (-3.3 to +1.3) | -0.8 (-2.1 to +0.5) | -1.7 (-3.0 to -0.4) / +2.7 (-3.1 to +8.6) / +2.3 (+1.7 to +2.9) | 4.2 / 1.6 | no (the sign does not hold in every pairing of trainings) |
| `g1s_units_dvc` | `g1old_units_dvc` | +9.8 (+8.7 to +10.9) | -68.2 (-69.5 to -66.8) | +10.7 (+10.4 to +11.1) / -59.1 (-59.5 to -58.8) | +0.6 (-0.2 to +1.4) | +3.6 (+2.3 to +5.0) / +12.6 (+12.1 to +13.2) / +4.4 (+3.7 to +5.2) | 2.2 / 2.7 | in sign only (the sign does not hold at the graders' fraction) |
| `g1l_units_dvc` | `g1old_units_dvc` | -12.7 (-13.8 to -11.6) | -68.2 (-69.5 to -66.8) | -9.8 (-10.1 to -9.4) / -59.1 (-59.5 to -58.8) | -21.8 (-22.6 to -21.1) | +3.0 (+1.6 to +4.3) / -17.1 (-17.7 to -16.6) / +3.9 (+3.1 to +4.6) | 2.2 / 2.7 | yes, down |

Further pairs (a minus b):

| what | a | b | at their own thresholds | at the graders' fraction | validation part: own / graders' fraction | two trainings of one set apart (own / graders') | carried |
|---|---|---|---|---|---|---|---|
| stricter minus fitted (units) | `g1s_units_dvc` | `g1_units_dvc` | +0.1 (-3.2 to +3.4) | -69.6 (-71.1 to -68.1) | +1.9 (-2.1 to +6.0) / -62.4 (-65.1 to -59.6) | 6.6 / 3.0 | no (the sign does not hold in every pairing of trainings) |
| looser minus fitted (units) | `g1l_units_dvc` | `g1_units_dvc` | -22.4 (-25.7 to -19.1) | -69.6 (-71.1 to -68.1) | -18.5 (-22.6 to -14.5) / -62.4 (-65.1 to -59.6) | 6.6 / 3.0 | yes, down |
| units minus sprouts, new label | `g1_units_dvc` | `g1_sprouts_dvc` | -0.1 (-4.7 to +4.5) | +0.5 (-1.8 to +2.8) | -0.3 (-6.0 to +5.3) / +0.4 (-3.7 to +4.6) | 6.6 / 3.0 | no (the sign does not hold in every pairing of trainings) |
| form 'all' minus form 'loss' of the pictures, old label (units) | `g1old_units_dvc` | `r2_units_loss_dvc` | -5.1 (-6.2 to -4.0) | +1.8 (+0.5 to +3.1) | -1.3 (-1.6 to -0.9) / +4.0 (+3.6 to +4.3) | 2.2 / 2.7 | in sign only (the sign does not hold at the graders' fraction) |
| form 'all' minus form 'loss' of the pictures, old label (sprouts) | `g1old_sprouts_dvc` | `r2_sprouts_loss_dvc` | +2.8 (+0.7 to +4.9) | +1.5 (+1.4 to +1.5) | +1.5 (-0.9 to +3.8) / +1.7 (+0.8 to +2.6) | 4.2 / 0.1 | in sign only |

What the networks mark on the real development pictures against what the graders mark (means over the pictures and over the seeds read; missed: share of the label left unmarked; outside: share of the marks off the label; far: further than 2 px from the other):

| trained on | own threshold: marked / missed / outside / far outside / far missed | cl-rec at 3 px / cl-prec at 3 px / share of marks in the labelled zone | at the fraction of the graders' grown lines: missed / outside / far outside / far missed | there: cl-rec / cl-prec / share in zone |
|---|---|---|---|---|
| NULL SET (random curves, no anatomy) | 0.247 / 0.390 / 0.912 / 0.887 / 0.143 | 0.870 / 0.108 / 0.128 | 0.785 / 0.787 / 0.753 / 0.606 | 0.436 / 0.228 / 0.263 |
| earlier simulator (Kreitner et al. 2024) | 0.423 / 0.157 / 0.930 / 0.902 / 0.047 | 0.942 / 0.093 / 0.112 | 0.801 / 0.804 / 0.780 / 0.422 | 0.662 / 0.211 / 0.233 |
| `r2_units_loss_dvc` | 0.038 / 0.431 / 0.489 / 0.313 / 0.305 | 0.701 / 0.650 / 0.776 | 0.444 / 0.469 / 0.293 / 0.314 | 0.692 / 0.674 / 0.797 |
| `g1old_units_dvc` | 0.056 / 0.348 / 0.593 / 0.431 / 0.230 | 0.767 / 0.521 / 0.652 | 0.439 / 0.460 / 0.289 / 0.287 | 0.720 / 0.680 / 0.799 |
| `g1_units_dvc` | 0.033 / 0.445 / 0.414 / 0.287 / 0.235 | 0.778 / 0.674 / 0.775 | 0.422 / 0.441 / 0.307 / 0.221 | 0.790 / 0.648 / 0.756 |
| `g1s_units_dvc` | 0.037 / 0.405 / 0.449 / 0.316 / 0.210 | 0.804 / 0.647 / 0.746 | 0.409 / 0.449 / 0.317 / 0.210 | 0.803 / 0.648 / 0.746 |
| `g1l_units_dvc` | 0.064 / 0.408 / 0.685 / 0.610 / 0.218 | 0.797 / 0.350 / 0.429 | 1.000 / - / - / 1.000 | 0.000 / 0.000 / - |
| `r2_sprouts_loss_dvc` | 0.052 / 0.318 / 0.545 / 0.375 / 0.197 | 0.804 / 0.578 / 0.706 | 0.410 / 0.433 / 0.270 / 0.247 | 0.764 / 0.700 / 0.805 |
| `g1old_sprouts_dvc` | 0.052 / 0.306 / 0.524 / 0.337 / 0.184 | 0.819 / 0.621 / 0.764 | 0.406 / 0.419 / 0.239 / 0.247 | 0.764 / 0.738 / 0.858 |
| `g1_sprouts_dvc` | 0.032 / 0.457 / 0.425 / 0.315 / 0.216 | 0.803 / 0.648 / 0.736 | 0.432 / 0.449 / 0.336 / 0.203 | 0.814 / 0.622 / 0.716 |

### OCTA-500 3 mm, large vessels (Dice; eyes 10301 to 10450, validation part 10441 to 10450)

| trained on | seeds | Dice at its own threshold (threshold) | at the graders' marked fraction | on the validation part alone: own threshold / graders' fraction | marks on the real pictures (graders: 0.065) | marks on its own 9 validation pictures (its label there) |
|---|---|---|---|---|---|---|
| best filter (adaptive_threshold), as it stands | - | 0.812 (optimistic: searched on training pictures) | marks 0.065 as it stands | 0.802 | 0.065 | - |
| NULL SET (random curves, no anatomy) (device of the set is generic, of the test set optovue_rtvue_xr; slab of the set is svc, of the test set inner_retina) | 0, 1, 2 | 0.615 / 0.598 / 0.622 (mean 0.611) (0.45 / 0.45 / 0.5) | 0.622 / 0.608 / 0.625 (mean 0.618) | 0.604 / 0.587 / 0.608 (mean 0.600) / 0.590 / 0.580 / 0.595 (mean 0.589) | 0.033 / 0.031 / 0.034 (mean 0.033) | 0.079 / 0.075 / 0.076 (mean 0.077) (0.071) |
| earlier simulator (Kreitner et al. 2024) | 0, 1, 2 | 0.788 / 0.791 / 0.793 (mean 0.791) (0.55 / 0.55 / 0.55) | 0.802 / 0.804 / 0.807 (mean 0.804) | 0.787 / 0.790 / 0.791 (mean 0.789) / 0.803 / 0.806 / 0.807 (mean 0.805) | 0.081 / 0.083 / 0.082 (mean 0.082) | 0.097 / 0.096 / 0.098 (mean 0.097) (0.091) |
| earlier simulator's pictures with stroke labels | 0 | 0.831 (0.5) | 0.834 | 0.825 / 0.826 | 0.060 | 0.072 (0.067) |
| `r2_units_all_inner`: pilot's label, same pictures, units | 0, 1 | 0.806 / 0.805 (mean 0.805) (0.5 / 0.5) | 0.836 / 0.838 (mean 0.837) | 0.805 / 0.803 (mean 0.804) / 0.832 / 0.833 (mean 0.832) | 0.049 / 0.049 (mean 0.049) | 0.054 / 0.055 (mean 0.054) (0.051) |
| `r2_units_loss_inner_large2`: large2 by lumen on OTHER pictures (form 'loss'), units | 0, 1 | 0.862 / 0.858 (mean 0.860) (0.5 / 0.5) | 0.868 / 0.866 (mean 0.867) | 0.861 / 0.860 (mean 0.860) / 0.864 / 0.863 (mean 0.863) | 0.057 / 0.056 (mean 0.057) | 0.070 / 0.068 (mean 0.069) (0.067) |
| `g1lumen_units_inner`: large2 by lumen, same pictures, units | 0, 1 | 0.878 / 0.879 (mean 0.878) (0.5 / 0.5) | 0.877 / 0.879 (mean 0.878) | 0.874 / 0.876 (mean 0.875) / 0.873 / 0.876 (mean 0.874) | 0.064 / 0.063 (mean 0.063) | 0.069 / 0.069 (mean 0.069) (0.067) |
| `g1_units_inner`: NEW: large2 read from the picture, units | 0, 1 | 0.839 / 0.838 (mean 0.839) (0.15 / 0.15) | 0.837 / 0.837 (mean 0.837) | 0.833 / 0.832 (mean 0.833) / 0.832 / 0.831 (mean 0.831) | 0.063 / 0.064 (mean 0.063) | 0.057 / 0.059 (mean 0.058) (0.059) |
| `r2_sprouts_all_inner`: pilot's label, same pictures, sprouts | 0, 1 | 0.810 / 0.812 (mean 0.811) (0.5 / 0.5) | 0.837 / 0.837 (mean 0.837) | 0.806 / 0.809 (mean 0.808) / 0.831 / 0.833 (mean 0.832) | 0.050 / 0.050 (mean 0.050) | 0.052 / 0.052 (mean 0.052) (0.051) |
| `r2_sprouts_loss_inner_large2`: large2 by lumen on OTHER pictures (form 'loss'), sprouts | 0, 1 | 0.865 / 0.864 (mean 0.864) (0.5 / 0.5) | 0.867 / 0.868 (mean 0.868) | 0.863 / 0.861 (mean 0.862) / 0.864 / 0.865 (mean 0.864) | 0.059 / 0.058 (mean 0.058) | 0.071 / 0.067 (mean 0.069) (0.069) |
| `g1lumen_sprouts_inner`: large2 by lumen, same pictures, sprouts | 0, 1 | 0.878 / 0.880 (mean 0.879) (0.5 / 0.5) | 0.879 / 0.881 (mean 0.880) | 0.874 / 0.877 (mean 0.876) / 0.875 / 0.878 (mean 0.876) | 0.067 / 0.067 (mean 0.067) | 0.069 / 0.069 (mean 0.069) (0.069) |
| `g1_sprouts_inner`: NEW: large2 read from the picture, sprouts | 0, 1 | 0.843 / 0.848 (mean 0.845) (0.35 / 0.25) | 0.842 / 0.845 (mean 0.844) | 0.835 / 0.841 (mean 0.838) / 0.836 / 0.839 (mean 0.838) | 0.058 / 0.060 (mean 0.059) | 0.053 / 0.053 (mean 0.053) (0.055) |

New label minus the label before, on the same pictures (points of Dice; mean over every pairing of trainings, in brackets the smallest and the largest pairing):

| new set | minus | at their own thresholds | at equal marked fraction | at the graders' fraction | validation part: own / graders' fraction | two trainings of one set apart (own / graders') | carried |
|---|---|---|---|---|---|---|---|
| `g1_units_inner` | `r2_units_all_inner` | +3.3 (+3.3 to +3.4) | +0.1 (+0.0 to +0.3) | -0.0 (-0.1 to +0.1) | +2.9 (+2.7 to +3.0) / -0.1 (-0.2 to +0.0) | 0.1 / 0.2 | in sign only (the sign does not hold at the graders' fraction) |
| `g1_sprouts_inner` | `r2_sprouts_all_inner` | +3.5 (+3.1 to +3.8) | +0.9 (+0.7 to +1.0) | +0.7 (+0.5 to +0.9) | +3.0 (+2.5 to +3.5) / +0.6 (+0.3 to +0.9) | 0.5 / 0.3 | yes, up |
| `g1lumen_units_inner` | `r2_units_all_inner` | +7.3 (+7.2 to +7.4) | +3.0 (+3.0 to +3.1) | +4.1 (+3.9 to +4.3) | +7.1 (+6.9 to +7.3) / +4.2 (+4.0 to +4.4) | 0.1 / 0.2 | yes, up |
| `g1lumen_sprouts_inner` | `r2_sprouts_all_inner` | +6.9 (+6.7 to +7.1) | +3.4 (+3.2 to +3.5) | +4.3 (+4.2 to +4.5) | +6.8 (+6.5 to +7.1) / +4.5 (+4.2 to +4.7) | 0.2 / 0.2 | yes, up |

Further pairs (a minus b):

| what | a | b | at their own thresholds | at the graders' fraction | validation part: own / graders' fraction | two trainings of one set apart (own / graders') | carried |
|---|---|---|---|---|---|---|---|
| picture form minus lumen form of large2, same pictures (units) | `g1_units_inner` | `g1lumen_units_inner` | -4.0 (-4.0 to -3.9) | -4.1 (-4.2 to -4.0) | -4.2 (-4.4 to -4.1) / -4.3 (-4.5 to -4.1) | 0.1 / 0.1 | yes, down |
| picture form minus lumen form of large2, same pictures (sprouts) | `g1_sprouts_inner` | `g1lumen_sprouts_inner` | -3.4 (-3.8 to -3.1) | -3.6 (-3.9 to -3.4) | -3.8 (-4.3 to -3.3) / -3.9 (-4.2 to -3.5) | 0.5 / 0.3 | yes, down |
| form 'all' minus form 'loss' of the pictures, same lumen-cut label (units) | `g1lumen_units_inner` | `r2_units_loss_inner_large2` | +1.8 (+1.6 to +2.1) | +1.1 (+0.9 to +1.3) | +1.5 (+1.2 to +1.7) / +1.1 (+0.9 to +1.3) | 0.4 / 0.2 | yes, up |
| form 'all' minus form 'loss' of the pictures, same lumen-cut label (sprouts) | `g1lumen_sprouts_inner` | `r2_sprouts_loss_inner_large2` | +1.5 (+1.3 to +1.7) | +1.2 (+1.1 to +1.4) | +1.3 (+1.1 to +1.6) / +1.2 (+1.0 to +1.4) | 0.2 / 0.2 | yes, up |
| units minus sprouts, large2 read from the picture | `g1_units_inner` | `g1_sprouts_inner` | -0.6 (-0.9 to -0.4) | -0.7 (-0.8 to -0.5) | -0.5 (-0.9 to -0.2) / -0.7 (-0.9 to -0.4) | 0.5 / 0.3 | in sign only |
| units minus sprouts, large2 by lumen | `g1lumen_units_inner` | `g1lumen_sprouts_inner` | -0.1 (-0.3 to +0.1) | -0.2 (-0.4 to -0.0) | -0.1 (-0.3 to +0.2) / -0.2 (-0.5 to +0.1) | 0.2 / 0.2 | no (the sign does not hold in every pairing of trainings) |

What the networks mark on the real development pictures against what the graders mark (means over the pictures and over the seeds read; missed: share of the label left unmarked; outside: share of the marks off the label; far: further than 2 px from the other):

| trained on | own threshold: marked / missed / outside / far outside / far missed | at the graders' fraction: missed / outside / far outside / far missed |
|---|---|---|
| NULL SET (random curves, no anatomy) | 0.033 / 0.538 / 0.072 / 0.052 / 0.367 | 0.375 / 0.374 / 0.306 / 0.266 |
| earlier simulator (Kreitner et al. 2024) | 0.081 / 0.119 / 0.285 / 0.039 / 0.076 | 0.196 / 0.197 / 0.017 / 0.127 |
| `r2_units_all_inner` | 0.049 / 0.295 / 0.058 / 0.005 / 0.118 | 0.161 / 0.165 / 0.030 / 0.059 |
| `r2_units_loss_inner_large2` | 0.057 / 0.190 / 0.078 / 0.006 / 0.112 | 0.130 / 0.133 / 0.014 / 0.080 |
| `g1lumen_units_inner` | 0.063 / 0.134 / 0.108 / 0.010 / 0.075 | 0.120 / 0.123 / 0.012 / 0.068 |
| `g1_units_inner` | 0.063 / 0.172 / 0.148 / 0.009 / 0.121 | 0.160 / 0.163 / 0.010 / 0.114 |
| `r2_sprouts_all_inner` | 0.050 / 0.286 / 0.064 / 0.006 / 0.112 | 0.161 / 0.164 / 0.031 / 0.058 |
| `r2_sprouts_loss_inner_large2` | 0.059 / 0.177 / 0.085 / 0.011 / 0.100 | 0.130 / 0.133 / 0.022 / 0.076 |
| `g1lumen_sprouts_inner` | 0.067 / 0.110 / 0.129 / 0.019 / 0.057 | 0.118 / 0.121 / 0.017 / 0.061 |
| `g1_sprouts_inner` | 0.059 / 0.194 / 0.109 / 0.008 / 0.127 | 0.154 / 0.156 / 0.012 / 0.106 |

