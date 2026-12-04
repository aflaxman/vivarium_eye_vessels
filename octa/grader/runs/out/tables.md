Written 2026-12-03 22:36:33 UTC by `code/report_g1.py` from the harness's records and the readings of the saved networks. 0 of 30 planned trainings have a record (0 read again from their weights); 0 failed. Development parts only. A point is 0.01 of a score.

### Giarratano, every visible vessel (Dice; 30 development regions, validation part 22 to 30)

| trained on | seeds | Dice at its own threshold (threshold) | at the graders' marked fraction | on the validation part alone: own threshold / graders' fraction | marks on the real pictures (graders: 0.415) | marks on its own 9 validation pictures (its label there) |
|---|---|---|---|---|---|---|
| best filter (vesselness), as it stands | - | 0.861 (optimistic: searched on training pictures) | marks 0.440 as it stands | 0.848 | 0.440 | - |
| NULL SET (random curves, no anatomy) (device of the set is generic, of the test set optovue_rtvue_xr) | 0, 1, 2 | 0.842 / 0.834 / 0.834 (mean 0.836) (0.5 / 0.5 / 0.5) | 0.839 / 0.832 / 0.834 (mean 0.835) | 0.826 / 0.819 / 0.817 (mean 0.821) / 0.832 / 0.820 / 0.824 (mean 0.825) | 0.454 / 0.433 / 0.446 (mean 0.445) | 0.443 / 0.439 / 0.441 (mean 0.441) (0.438) |
| earlier simulator (Kreitner et al. 2024) (slab of the set is inner_retina, of the test set svc) | 0, 1, 2 | 0.837 / 0.839 / 0.841 (mean 0.839) (0.5 / 0.5 / 0.5) | 0.839 / 0.841 / 0.842 (mean 0.841) | 0.823 / 0.825 / 0.829 (mean 0.826) / 0.822 / 0.824 / 0.829 (mean 0.825) | 0.402 / 0.401 / 0.405 (mean 0.403) | 0.434 / 0.429 / 0.435 (mean 0.433) (0.415) |
| `r2_units_all_svc`: old label, units | 0, 1 | 0.856 / 0.854 (mean 0.855) (0.5 / 0.45) | 0.856 / 0.855 (mean 0.856) | 0.838 / 0.834 (mean 0.836) / 0.847 / 0.846 (mean 0.847) | 0.466 / 0.467 (mean 0.467) | 0.455 / 0.458 (mean 0.457) (0.465) |
| `g1_units_svc`: NEW rule, units | not run yet | | | | | |
| `g1s_units_svc`: stricter variant, units | not run yet | | | | | |
| `g1l_units_svc`: looser variant, units | not run yet | | | | | |
| `r2_sprouts_all_svc`: old label, sprouts | 0, 1 | 0.843 / 0.839 (mean 0.841) (0.5 / 0.45) | 0.849 / 0.849 (mean 0.849) | 0.813 / 0.807 (mean 0.810) / 0.834 / 0.833 (mean 0.834) | 0.493 / 0.504 (mean 0.499) | 0.515 / 0.518 (mean 0.517) (0.523) |
| `g1_sprouts_svc`: NEW rule, sprouts | not run yet | | | | | |

New label minus the label before, on the same pictures (points of Dice; mean over every pairing of trainings, in brackets the smallest and the largest pairing):

| new set | minus | at their own thresholds | at equal marked fraction | at the graders' fraction | validation part: own / graders' fraction | two trainings of one set apart (own / graders') | carried |
|---|---|---|---|---|---|---|---|
| `g1_units_svc` | `r2_units_all_svc` | not run yet | | | | | |
| `g1_sprouts_svc` | `r2_sprouts_all_svc` | not run yet | | | | | |
| `g1s_units_svc` | `r2_units_all_svc` | not run yet | | | | | |
| `g1l_units_svc` | `r2_units_all_svc` | not run yet | | | | | |

### ROSE-1 superficial, thick or thin (Dice; train folder 01 to 30, validation part 26 to 30)

| trained on | seeds | Dice at its own threshold (threshold) | at the graders' marked fraction | on the validation part alone: own threshold / graders' fraction | marks on the real pictures (graders: 0.197) | marks on its own 9 validation pictures (its label there) |
|---|---|---|---|---|---|---|
| best filter (vesselness), as it stands | - | 0.740 (optimistic: searched on training pictures) | marks 0.188 as it stands | 0.719 | 0.188 | - |
| NULL SET (random curves, no anatomy) (device of the set is generic, of the test set optovue_rtvue_xr) | 0, 1 | 0.509 / 0.532 (mean 0.521) (0.45 / 0.4) | 0.603 / 0.588 (mean 0.595) | 0.499 / 0.517 (mean 0.508) / 0.584 / 0.569 (mean 0.577) | 0.083 / 0.102 (mean 0.093) | 0.205 / 0.206 (mean 0.206) (0.202) |
| earlier simulator (Kreitner et al. 2024) (slab of the set is inner_retina, of the test set svc) | 0, 1 | 0.687 / 0.688 (mean 0.687) (0.5 / 0.5) | 0.690 / 0.692 (mean 0.691) | 0.668 / 0.669 (mean 0.668) / 0.672 / 0.676 (mean 0.674) | 0.219 / 0.224 (mean 0.222) | 0.229 / 0.231 (mean 0.230) (0.226) |
| `r2_units_all_svc`: old label, units | 0, 1 | 0.673 / 0.672 (mean 0.673) (0.45 / 0.45) | 0.699 / 0.698 (mean 0.698) | 0.652 / 0.650 (mean 0.651) / 0.679 / 0.676 (mean 0.677) | 0.257 / 0.257 (mean 0.257) | 0.286 / 0.287 (mean 0.286) (0.288) |
| `g1_units_svc`: NEW rule, units | not run yet | | | | | |
| `g1s_units_svc`: stricter variant, units | not run yet | | | | | |
| `g1w_units_svc`: wandering lines, units | not run yet | | | | | |
| `g1l_units_svc`: looser variant, units | not run yet | | | | | |
| `r2_sprouts_all_svc`: old label, sprouts | 0, 1 | 0.667 / 0.667 (mean 0.667) (0.45 / 0.45) | 0.704 / 0.704 (mean 0.704) | 0.648 / 0.646 (mean 0.647) / 0.685 / 0.684 (mean 0.684) | 0.269 / 0.268 (mean 0.268) | 0.274 / 0.279 (mean 0.277) (0.289) |
| `g1_sprouts_svc`: NEW rule, sprouts | not run yet | | | | | |
| `g1s_sprouts_svc`: stricter variant, sprouts | not run yet | | | | | |

New label minus the label before, on the same pictures (points of Dice; mean over every pairing of trainings, in brackets the smallest and the largest pairing):

| new set | minus | at their own thresholds | at equal marked fraction | at the graders' fraction | validation part: own / graders' fraction | two trainings of one set apart (own / graders') | carried |
|---|---|---|---|---|---|---|---|
| `g1_units_svc` | `r2_units_all_svc` | not run yet | | | | | |
| `g1_sprouts_svc` | `r2_sprouts_all_svc` | not run yet | | | | | |
| `g1s_units_svc` | `r2_units_all_svc` | not run yet | | | | | |
| `g1w_units_svc` | `r2_units_all_svc` | not run yet | | | | | |
| `g1l_units_svc` | `r2_units_all_svc` | not run yet | | | | | |
| `g1s_sprouts_svc` | `r2_sprouts_all_svc` | not run yet | | | | | |

### ROSE-1 deep, centre lines (cl-F1 at 3 px; train folder 01 to 30, validation part 26 to 30)

| trained on | seeds | cl-F1 at 3 px at its own threshold (threshold) | at the graders' marked fraction | on the validation part alone: own threshold / graders' fraction | marks on the real pictures (graders: 0.035) | marks on its own 9 validation pictures (its label there) |
|---|---|---|---|---|---|---|
| best filter (vesselness), as it stands | - | 0.367 (optimistic: searched on training pictures) | marks 0.021 as it stands | 0.353 | 0.021 | - |
| NULL SET (random curves, no anatomy) (device of the set is generic, of the test set optovue_rtvue_xr; slab of the set is svc, of the test set dvc) | 0 | 0.190 (0.5) | 0.293 | 0.177 / 0.290 | 0.247 | 0.289 (0.296) |
| earlier simulator (Kreitner et al. 2024) (slab of the set is inner_retina, of the test set dvc) | 0 | 0.168 (0.5) | 0.314 | 0.157 / 0.296 | 0.423 | 0.408 (0.382) |
| `r2_units_loss_dvc`: old label on OTHER pictures (form 'loss'), units | 0 | 0.656 (0.95 END OF GRID) | 0.664 | 0.547 / 0.551 | 0.038 | 0.060 (0.072) |
| `g1old_units_dvc`: old label, same pictures, units | not run yet | | | | | |
| `g1_units_dvc`: NEW rule, units | not run yet | | | | | |
| `g1s_units_dvc`: stricter variant (ring 20 px), units | not run yet | | | | | |
| `g1l_units_dvc`: looser variant (ring 30 px), units | not run yet | | | | | |
| `r2_sprouts_loss_dvc`: old label on OTHER pictures (form 'loss'), sprouts | 0 | 0.660 (0.95 END OF GRID) | 0.719 | 0.584 / 0.611 | 0.052 | 0.078 (0.082) |
| `g1old_sprouts_dvc`: old label, same pictures, sprouts | not run yet | | | | | |
| `g1_sprouts_dvc`: NEW rule, sprouts | not run yet | | | | | |

New label minus the label before, on the same pictures (points of cl-F1 at 3 px; mean over every pairing of trainings, in brackets the smallest and the largest pairing):

| new set | minus | at their own thresholds | at the graders' fraction | validation part: own / graders' fraction | at the best threshold tried | two trainings of one set apart (own / graders') | carried |
|---|---|---|---|---|---|---|---|
| `g1_units_dvc` | `g1old_units_dvc` | not run yet | | | | | |
| `g1_sprouts_dvc` | `g1old_sprouts_dvc` | not run yet | | | | | |
| `g1s_units_dvc` | `g1old_units_dvc` | not run yet | | | | | |
| `g1l_units_dvc` | `g1old_units_dvc` | not run yet | | | | | |

### OCTA-500 3 mm, large vessels (Dice; eyes 10301 to 10450, validation part 10441 to 10450)

| trained on | seeds | Dice at its own threshold (threshold) | at the graders' marked fraction | on the validation part alone: own threshold / graders' fraction | marks on the real pictures (graders: 0.065) | marks on its own 9 validation pictures (its label there) |
|---|---|---|---|---|---|---|
| best filter (adaptive_threshold), as it stands | - | 0.812 (optimistic: searched on training pictures) | marks 0.065 as it stands | 0.802 | 0.065 | - |
| NULL SET (random curves, no anatomy) (device of the set is generic, of the test set optovue_rtvue_xr; slab of the set is svc, of the test set inner_retina) | 0, 1, 2 | 0.615 / 0.598 / 0.622 (mean 0.611) (0.45 / 0.45 / 0.5) | 0.622 / 0.608 / 0.625 (mean 0.618) | 0.604 / 0.587 / 0.608 (mean 0.600) / 0.590 / 0.580 / 0.595 (mean 0.589) | 0.033 / 0.031 / 0.034 (mean 0.033) | 0.079 / 0.075 / 0.076 (mean 0.077) (0.071) |
| earlier simulator (Kreitner et al. 2024) | 0, 1, 2 | 0.788 / 0.791 / 0.793 (mean 0.791) (0.55 / 0.55 / 0.55) | 0.802 / 0.804 / 0.807 (mean 0.804) | 0.787 / 0.790 / 0.791 (mean 0.789) / 0.803 / 0.806 / 0.807 (mean 0.805) | 0.081 / 0.083 / 0.082 (mean 0.082) | 0.097 / 0.096 / 0.098 (mean 0.097) (0.091) |
| earlier simulator's pictures with stroke labels | 0 | 0.831 (0.5) | 0.834 | 0.825 / 0.826 | 0.060 | 0.072 (0.067) |
| `r2_units_all_inner`: pilot's label, same pictures, units | 0, 1 | 0.806 / 0.805 (mean 0.805) (0.5 / 0.5) | 0.836 / 0.838 (mean 0.837) | 0.805 / 0.803 (mean 0.804) / 0.832 / 0.833 (mean 0.832) | 0.049 / 0.049 (mean 0.049) | 0.054 / 0.055 (mean 0.054) (0.051) |
| `r2_units_loss_inner_large2`: large2 by lumen on OTHER pictures (form 'loss'), units | 0, 1 | 0.862 / 0.858 (mean 0.860) (0.5 / 0.5) | 0.868 / 0.866 (mean 0.867) | 0.861 / 0.860 (mean 0.860) / 0.864 / 0.863 (mean 0.863) | 0.057 / 0.056 (mean 0.057) | 0.070 / 0.068 (mean 0.069) (0.067) |
| `g1lumen_units_inner`: large2 by lumen, same pictures, units | not run yet | | | | | |
| `g1_units_inner`: NEW: large2 read from the picture, units | not run yet | | | | | |
| `r2_sprouts_all_inner`: pilot's label, same pictures, sprouts | 0, 1 | 0.810 / 0.812 (mean 0.811) (0.5 / 0.5) | 0.837 / 0.837 (mean 0.837) | 0.806 / 0.809 (mean 0.808) / 0.831 / 0.833 (mean 0.832) | 0.050 / 0.050 (mean 0.050) | 0.052 / 0.052 (mean 0.052) (0.051) |
| `r2_sprouts_loss_inner_large2`: large2 by lumen on OTHER pictures (form 'loss'), sprouts | 0, 1 | 0.865 / 0.864 (mean 0.864) (0.5 / 0.5) | 0.867 / 0.868 (mean 0.868) | 0.863 / 0.861 (mean 0.862) / 0.864 / 0.865 (mean 0.864) | 0.059 / 0.058 (mean 0.058) | 0.071 / 0.067 (mean 0.069) (0.069) |
| `g1lumen_sprouts_inner`: large2 by lumen, same pictures, sprouts | not run yet | | | | | |
| `g1_sprouts_inner`: NEW: large2 read from the picture, sprouts | not run yet | | | | | |

New label minus the label before, on the same pictures (points of Dice; mean over every pairing of trainings, in brackets the smallest and the largest pairing):

| new set | minus | at their own thresholds | at equal marked fraction | at the graders' fraction | validation part: own / graders' fraction | two trainings of one set apart (own / graders') | carried |
|---|---|---|---|---|---|---|---|
| `g1_units_inner` | `r2_units_all_inner` | not run yet | | | | | |
| `g1_sprouts_inner` | `r2_sprouts_all_inner` | not run yet | | | | | |
| `g1lumen_units_inner` | `r2_units_all_inner` | not run yet | | | | | |
| `g1lumen_sprouts_inner` | `r2_sprouts_all_inner` | not run yet | | | | | |

