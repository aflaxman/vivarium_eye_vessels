# Development mode: simulated sets on the real training and validation parts

Written 2026-12-04 01:19:05 by `code/report_dev.py` from the records in `runs_dev/`. These are NOT the test tables
(`results.md`): every row here was scored on the real training and validation parts of its set, and no test image
was read for it. A network trained on simulated images has seen no real label, so these parts are unseen data for
it; they serve while a simulator is being built and its sets are compared. The test parts are kept for the final
comparison of a few chosen sets (`evaluate_simulated.py` without `--dev`). How to read the numbers: `protocol.md`,
sections 6 and 9.4.

- Every value is a mean +- a standard deviation: over the development images for a row with one seed; for a row with
  several seeds the mean over its seeds +- the standard deviation over the seeds, and in square brackets the mean
  standard deviation over the images.
- Compare sets at the same number of steps (column "steps") and with two or three seeds. On the test parts another
  seed moved the earlier simulator's rows by 0.002 to 0.005 Dice and three times the steps by about a point (protocol,
  section 4): a difference under a point between two sets is nothing. The trainings of the null set differ more
  from each other than that (the tables below; protocol, section 9.4).
- The filter's parameters were searched on images of the training part, so its score there is optimistic; its score
  on the validation part is clean. The best filter is the one whose search scored higher on its training images.
- The NULL SET holds no anatomy (random bright curves on noise, `code/make_null_set.py`). What a set scores above it is
  what the set's anatomy and appearance are worth on that test; what it scores below it is worse than nothing.
- The network trained on all real labels has no development score: it was trained on the training part. Its primary
  score on the validation part (where its threshold was chosen) is given for orientation.

## The bar

Primary score on the whole development part, then on the validation part.

| test set | primary score | best filter (optimistic on the training part) | U-Net, NULL SET only (no anatomy) | U-Net, earlier simulator only | U-Net, all real labels |
|---|---|---|---|---|---|
| giarratano | Dice | 0.861 +- 0.029; validation part 0.848 +- 0.047 (multi-scale vesselness) | 0.836 +- 0.004 [0.036]; validation part 0.821 +- 0.005 [0.061]; 2000 steps, seeds 0, 1, 2 | 0.839 +- 0.002 [0.031]; validation part 0.826 +- 0.003 [0.053]; 2000 steps, seeds 0, 1, 2 | validation part 0.884; 1000 steps (no score on the training part) |
| rose1_svc | Dice | 0.740 +- 0.035; validation part 0.719 +- 0.048 (multi-scale vesselness) | 0.521 +- 0.016 [0.050]; validation part 0.508 +- 0.012 [0.078]; 2000 steps, seeds 0, 1 | 0.687 +- 0.001 [0.025]; validation part 0.668 +- 0.001 [0.028]; 2000 steps, seeds 0, 1 | validation part 0.772; 1500 steps (no score on the training part) |
| rose1_dvc | cl-F1@3 | 0.367 +- 0.096; validation part 0.353 +- 0.126 (multi-scale vesselness) | 0.190 +- 0.061; validation part 0.177 +- 0.030; 2000 steps, seed 0 | 0.168 +- 0.051; validation part 0.157 +- 0.027; 2000 steps, seed 0 | validation part 0.591; 1500 steps (no score on the training part) |
| octa500_3m | Dice | 0.812 +- 0.024; validation part 0.802 +- 0.033 (adaptive threshold) | 0.611 +- 0.012 [0.060]; validation part 0.600 +- 0.011 [0.068]; 2000 steps, seeds 0, 1, 2 | 0.791 +- 0.002 [0.026]; validation part 0.789 +- 0.002 [0.032]; 2000 steps, seeds 0, 1, 2 | validation part 0.909; 2000 steps (no score on the training part) |

## Every set on one line

Primary score on the whole development part (a set with several seeds: mean over the seeds +- the standard deviation between them).

| set | network | steps | giarratano, Dice | rose1_svc, Dice | rose1_dvc, cl-F1@3 | octa500_3m, Dice |
|---|---|---|---|---|---|---|
| best filter (optimistic: see below) | - | - | 0.861 | 0.740 | 0.367 | 0.812 |
| NULL SET 'nullcurves' (no anatomy) | unet | 2000 | 0.836 +- 0.004 (3 seeds) | 0.521 +- 0.016 (2 seeds) | 0.190 | 0.611 +- 0.012 (3 seeds) |
| simulated set 'kreitner' | frnet | 2000 | 0.838 | - | - | 0.798 |
| simulated set 'kreitner' | unet | 2000 | 0.839 +- 0.002 (3 seeds) | 0.687 +- 0.001 (2 seeds) | 0.168 | 0.791 +- 0.002 (3 seeds) |
| simulated set 'g1_sprouts_dvc' | unet | 2000 | - | - | 0.703 +- 0.019 (2 seeds) | - |
| simulated set 'g1_sprouts_inner' | unet | 2000 | - | - | - | 0.845 +- 0.003 (2 seeds) |
| simulated set 'g1_sprouts_svc' | unet | 2000 | 0.864 +- 0.005 (2 seeds) | 0.675 +- 0.002 (2 seeds) | - | - |
| simulated set 'g1_units_dvc' | unet | 2000 | - | - | 0.701 +- 0.046 (2 seeds) | - |
| simulated set 'g1_units_inner' | unet | 2000 | - | - | - | 0.839 +- 0.000 (2 seeds) |
| simulated set 'g1_units_svc' | unet | 2000 | 0.864 +- 0.001 (2 seeds) | 0.682 +- 0.001 (2 seeds) | - | - |
| simulated set 'g1l_units_dvc' | unet | 2000 | - | - | 0.477 | - |
| simulated set 'g1l_units_svc' | unet | 2000 | - | 0.641 | - | - |
| simulated set 'g1lumen_sprouts_inner' | unet | 2000 | - | - | - | 0.879 +- 0.001 (2 seeds) |
| simulated set 'g1lumen_units_inner' | unet | 2000 | - | - | - | 0.878 +- 0.001 (2 seeds) |
| simulated set 'g1old_sprouts_dvc' | unet | 2000 | - | - | 0.688 +- 0.030 (2 seeds) | - |
| simulated set 'g1old_units_dvc' | unet | 2000 | - | - | 0.604 +- 0.016 (2 seeds) | - |
| simulated set 'g1s_units_dvc' | unet | 2000 | - | - | 0.702 | - |
| simulated set 'g1s_units_svc' | unet | 2000 | 0.853 | 0.692 | - | - |
| simulated set 'g1w_units_svc' | unet | 2000 | - | 0.686 | - | - |
| simulated set 'kreitnerstroke' | unet | 2000 | - | - | - | 0.831 |
| simulated set 'pilot_mesh_physics_svc' | unet | 2000 | - | 0.638 | - | 0.656 |
| simulated set 'pilot_meshnotwigs_physics_svc' | unet | 2000 | - | 0.642 | - | 0.644 |
| simulated set 'pilot_trees_export_svc' | unet | 2000 | 0.573 | 0.665 +- 0.011 (2 seeds) | - | 0.681 +- 0.033 (2 seeds) |
| simulated set 'pilot_trees_physics_svc' | unet | 2000 | - | 0.668 | - | 0.736 |
| simulated set 'pilot_units_export_dvc' | unet | 2000 | - | - | 0.213 | - |
| simulated set 'pilot_units_export_svc' | unet | 2000 | 0.837 | 0.695 +- 0.001 (2 seeds) | - | 0.719 +- 0.002 (2 seeds) |
| simulated set 'pilot_units_physics_dvc' | unet | 2000 | - | - | 0.444 | - |
| simulated set 'pilot_units_physics_svc' | unet | 2000 | - | 0.668 | - | 0.721 |
| simulated set 'r2_fitted_loss_dvc' | unet | 2000 | - | - | 0.620 | - |
| simulated set 'r2_fitted_loss_inner' | unet | 2000 | - | - | - | 0.760 +- 0.001 (2 seeds) |
| simulated set 'r2_fitted_loss_svc' | unet | 2000 | 0.828 +- 0.007 (2 seeds) | 0.680 +- 0.002 (2 seeds) | - | 0.618 +- 0.001 (2 seeds) |
| simulated set 'r2_lobules_loss_dvc' | unet | 2000 | - | - | 0.648 | - |
| simulated set 'r2_lobules_loss_inner' | unet | 2000 | - | - | - | 0.751 +- 0.003 (2 seeds) |
| simulated set 'r2_lobules_loss_svc' | unet | 2000 | 0.845 +- 0.004 (2 seeds) | 0.686 +- 0.002 (2 seeds) | - | 0.623 +- 0.041 (2 seeds) |
| simulated set 'r2_sprouts_all_inner' | unet | 2000 | - | - | - | 0.811 +- 0.001 (2 seeds) |
| simulated set 'r2_sprouts_all_svc' | unet | 2000 | 0.841 +- 0.003 (2 seeds) | 0.667 +- 0.000 (2 seeds) | - | - |
| simulated set 'r2_sprouts_loss_dvc' | unet | 2000 | - | - | 0.660 | - |
| simulated set 'r2_sprouts_loss_inner' | unet | 2000 | - | - | - | 0.766 +- 0.003 (2 seeds) |
| simulated set 'r2_sprouts_loss_inner_large2' | unet | 2000 | - | - | - | 0.864 +- 0.001 (2 seeds) |
| simulated set 'r2_sprouts_loss_svc' | unet | 2000 | 0.821 +- 0.001 (2 seeds) | 0.669 +- 0.000 (2 seeds) | - | 0.653 +- 0.000 (2 seeds) |
| simulated set 'r2_units_all_inner' | unet | 2000 | - | - | - | 0.805 +- 0.001 (2 seeds) |
| simulated set 'r2_units_all_svc' | unet | 2000 | 0.855 +- 0.001 (2 seeds) | 0.673 +- 0.001 (2 seeds) | - | 0.707 +- 0.007 (2 seeds) |
| simulated set 'r2_units_loss_dvc' | unet | 2000 | - | - | 0.656 | - |
| simulated set 'r2_units_loss_inner' | unet | 2000 | - | - | - | 0.767 +- 0.002 (2 seeds) |
| simulated set 'r2_units_loss_inner_large2' | unet | 2000 | - | - | - | 0.860 +- 0.003 (2 seeds) |
| simulated set 'r2_units_loss_svc' | unet | 2000 | 0.841 +- 0.002 (2 seeds) | 0.672 +- 0.001 (2 seeds) | - | 0.677 +- 0.003 (2 seeds) |

## Tables

### Giarratano, development part: files 1-30 (21 training + 9 validation images)

Dice by part (the primary score of this set):

| method | steps | seeds | whole development part (30) | training part (21) | validation part (9) |
|---|---|---|---|---|---|
| filter: adaptive threshold | - | - | 0.848 +- 0.061 (optimistic) | 0.860 +- 0.024 (optimistic) | 0.819 +- 0.104 |
| filter: multi-scale vesselness | - | - | 0.861 +- 0.029 (optimistic) | 0.867 +- 0.013 (optimistic) | 0.848 +- 0.047 |
| unet: NULL SET 'nullcurves' (no anatomy) only, no real label | 2000 | 0, 1, 2 | 0.836 +- 0.004 [0.036] | 0.843 +- 0.004 [0.016] | 0.821 +- 0.005 [0.061] |
| frnet: simulated set 'kreitner' only, no real label | 2000 | 0 | 0.838 +- 0.032 | 0.843 +- 0.011 | 0.826 +- 0.055 |
| unet: simulated set 'kreitner' only, no real label | 2000 | 0, 1, 2 | 0.839 +- 0.002 [0.031] | 0.845 +- 0.001 [0.012] | 0.826 +- 0.003 [0.053] |
| unet: simulated set 'g1_sprouts_svc' only, no real label | 2000 | 0, 1 | 0.864 +- 0.005 [0.049] | 0.876 +- 0.005 [0.016] | 0.837 +- 0.007 [0.083] |
| unet: simulated set 'g1_units_svc' only, no real label | 2000 | 0, 1 | 0.864 +- 0.001 [0.040] | 0.873 +- 0.000 [0.014] | 0.843 +- 0.001 [0.068] |
| unet: simulated set 'g1s_units_svc' only, no real label | 2000 | 0 | 0.853 +- 0.034 | 0.860 +- 0.013 | 0.839 +- 0.058 |
| unet: simulated set 'pilot_trees_export_svc' only, no real label | 2000 | 0 | 0.573 +- 0.152 | 0.561 +- 0.147 | 0.602 +- 0.168 |
| unet: simulated set 'pilot_units_export_svc' only, no real label | 2000 | 0 | 0.837 +- 0.039 | 0.848 +- 0.024 | 0.812 +- 0.054 |
| unet: simulated set 'r2_fitted_loss_svc' only, no real label | 2000 | 0, 1 | 0.828 +- 0.007 [0.060] | 0.839 +- 0.004 [0.026] | 0.802 +- 0.012 [0.102] |
| unet: simulated set 'r2_lobules_loss_svc' only, no real label | 2000 | 0, 1 | 0.845 +- 0.004 [0.041] | 0.854 +- 0.004 [0.017] | 0.822 +- 0.006 [0.067] |
| unet: simulated set 'r2_sprouts_all_svc' only, no real label | 2000 | 0, 1 | 0.841 +- 0.003 [0.058] | 0.854 +- 0.002 [0.016] | 0.810 +- 0.004 [0.100] |
| unet: simulated set 'r2_sprouts_loss_svc' only, no real label | 2000 | 0, 1 | 0.821 +- 0.001 [0.059] | 0.835 +- 0.002 [0.021] | 0.788 +- 0.002 [0.100] |
| unet: simulated set 'r2_units_all_svc' only, no real label | 2000 | 0, 1 | 0.855 +- 0.001 [0.038] | 0.863 +- 0.001 [0.013] | 0.836 +- 0.003 [0.066] |
| unet: simulated set 'r2_units_loss_svc' only, no real label | 2000 | 0, 1 | 0.841 +- 0.002 [0.045] | 0.852 +- 0.002 [0.018] | 0.816 +- 0.001 [0.075] |
| frnet: all real training labels (21 images), validation part only | 1000 | 0 | - | - | 0.891 |
| unet: all real training labels (21 images), validation part only | 1000 | 0 | - | - | 0.884 |

All scores on the whole development part:

| method | steps | seeds | Dice | clDice | cl-F1@3 | cl-prec@3 | cl-rec@3 | cl-F1@1 | predicted fraction | labelled fraction | n |
|---|---|---|---|---|---|---|---|---|---|---|---|
| filter: adaptive threshold | - | - | 0.848 +- 0.061 | 0.869 +- 0.068 | 0.979 +- 0.044 | 0.969 +- 0.076 | 0.992 +- 0.006 | 0.902 +- 0.058 | 0.442 +- 0.043 | 0.415 +- 0.102 | 30 images |
| filter: multi-scale vesselness | - | - | 0.861 +- 0.029 | 0.885 +- 0.035 | 0.987 +- 0.028 | 0.979 +- 0.047 | 0.995 +- 0.004 | 0.926 +- 0.032 | 0.440 +- 0.092 | 0.415 +- 0.102 | 30 images |
| unet: NULL SET 'nullcurves' (no anatomy) only, no real label | 2000 | 0, 1, 2 | 0.836 +- 0.004 [0.036] | 0.871 +- 0.006 [0.050] | 0.979 +- 0.004 [0.046] | 0.964 +- 0.007 [0.078] | 0.998 +- 0.000 [0.002] | 0.921 +- 0.004 [0.048] | 0.445 +- 0.010 [0.082] | 0.415 +- 0.000 [0.102] | 30 images |
| frnet: simulated set 'kreitner' only, no real label | 2000 | 0 | 0.838 +- 0.032 | 0.869 +- 0.045 | 0.986 +- 0.035 | 0.977 +- 0.060 | 0.998 +- 0.002 | 0.923 +- 0.046 | 0.400 +- 0.071 | 0.415 +- 0.102 | 30 images |
| unet: simulated set 'kreitner' only, no real label | 2000 | 0, 1, 2 | 0.839 +- 0.002 [0.031] | 0.871 +- 0.002 [0.044] | 0.986 +- 0.000 [0.033] | 0.977 +- 0.001 [0.058] | 0.997 +- 0.000 [0.003] | 0.923 +- 0.001 [0.043] | 0.403 +- 0.002 [0.067] | 0.415 +- 0.000 [0.102] | 30 images |
| unet: simulated set 'g1_sprouts_svc' only, no real label | 2000 | 0, 1 | 0.864 +- 0.005 [0.049] | 0.893 +- 0.004 [0.058] | 0.984 +- 0.002 [0.041] | 0.972 +- 0.004 [0.068] | 0.999 +- 0.000 [0.001] | 0.924 +- 0.004 [0.050] | 0.483 +- 0.021 [0.099] | 0.415 +- 0.000 [0.102] | 30 images |
| unet: simulated set 'g1_units_svc' only, no real label | 2000 | 0, 1 | 0.864 +- 0.001 [0.040] | 0.894 +- 0.000 [0.047] | 0.988 +- 0.000 [0.031] | 0.981 +- 0.000 [0.053] | 0.997 +- 0.000 [0.002] | 0.925 +- 0.001 [0.040] | 0.451 +- 0.004 [0.094] | 0.415 +- 0.000 [0.102] | 30 images |
| unet: simulated set 'g1s_units_svc' only, no real label | 2000 | 0 | 0.853 +- 0.034 | 0.877 +- 0.041 | 0.988 +- 0.030 | 0.983 +- 0.052 | 0.995 +- 0.003 | 0.915 +- 0.037 | 0.402 +- 0.083 | 0.415 +- 0.102 | 30 images |
| unet: simulated set 'pilot_trees_export_svc' only, no real label | 2000 | 0 | 0.573 +- 0.152 | 0.566 +- 0.171 | 0.794 +- 0.108 | 0.997 +- 0.011 | 0.675 +- 0.167 | 0.597 +- 0.168 | 0.179 +- 0.038 | 0.415 +- 0.102 | 30 images |
| unet: simulated set 'pilot_units_export_svc' only, no real label | 2000 | 0 | 0.837 +- 0.039 | 0.881 +- 0.036 | 0.990 +- 0.022 | 0.983 +- 0.039 | 0.998 +- 0.002 | 0.922 +- 0.027 | 0.540 +- 0.117 | 0.415 +- 0.102 | 30 images |
| unet: simulated set 'r2_fitted_loss_svc' only, no real label | 2000 | 0, 1 | 0.828 +- 0.007 [0.060] | 0.864 +- 0.008 [0.067] | 0.978 +- 0.003 [0.057] | 0.962 +- 0.004 [0.090] | 1.000 +- 0.000 [0.000] | 0.908 +- 0.007 [0.065] | 0.506 +- 0.011 [0.105] | 0.415 +- 0.000 [0.102] | 30 images |
| unet: simulated set 'r2_lobules_loss_svc' only, no real label | 2000 | 0, 1 | 0.845 +- 0.004 [0.041] | 0.883 +- 0.004 [0.045] | 0.988 +- 0.000 [0.030] | 0.979 +- 0.000 [0.052] | 0.999 +- 0.000 [0.001] | 0.924 +- 0.001 [0.039] | 0.500 +- 0.008 [0.110] | 0.415 +- 0.000 [0.102] | 30 images |
| unet: simulated set 'r2_sprouts_all_svc' only, no real label | 2000 | 0, 1 | 0.841 +- 0.003 [0.058] | 0.879 +- 0.002 [0.064] | 0.984 +- 0.000 [0.046] | 0.972 +- 0.000 [0.074] | 1.000 +- 0.000 [0.001] | 0.921 +- 0.001 [0.058] | 0.499 +- 0.008 [0.102] | 0.415 +- 0.000 [0.102] | 30 images |
| unet: simulated set 'r2_sprouts_loss_svc' only, no real label | 2000 | 0, 1 | 0.821 +- 0.001 [0.059] | 0.858 +- 0.000 [0.066] | 0.982 +- 0.000 [0.044] | 0.967 +- 0.000 [0.072] | 1.000 +- 0.000 [0.000] | 0.904 +- 0.001 [0.059] | 0.537 +- 0.000 [0.110] | 0.415 +- 0.000 [0.102] | 30 images |
| unet: simulated set 'r2_units_all_svc' only, no real label | 2000 | 0, 1 | 0.855 +- 0.001 [0.038] | 0.894 +- 0.001 [0.044] | 0.989 +- 0.000 [0.031] | 0.981 +- 0.000 [0.053] | 0.999 +- 0.000 [0.002] | 0.933 +- 0.000 [0.039] | 0.467 +- 0.001 [0.103] | 0.415 +- 0.000 [0.102] | 30 images |
| unet: simulated set 'r2_units_loss_svc' only, no real label | 2000 | 0, 1 | 0.841 +- 0.002 [0.045] | 0.879 +- 0.002 [0.050] | 0.986 +- 0.001 [0.035] | 0.975 +- 0.001 [0.059] | 0.999 +- 0.000 [0.001] | 0.921 +- 0.000 [0.044] | 0.498 +- 0.001 [0.103] | 0.415 +- 0.000 [0.102] | 30 images |

Details of each row:

- filter: adaptive threshold: parameters {'sigma_pre': 0.0, 'sigma_win': 64.0}, cut -0.1, min size 3 px, from the record filter__giarratano__adaptive_threshold; parameters searched on 21 images of the training part: optimistic there, clean on the validation part.
- filter: multi-scale vesselness: parameters {'sigmas': [0.5, 1.0], 'beta': 1.0, 'c_rel': 0.25}, cut 0.15, min size 10 px, from the record filter__giarratano__vesselness; parameters searched on 21 images of the training part: optimistic there, clean on the validation part.
- unet: NULL SET 'nullcurves' (no anatomy) only, no real label: 2000 steps on 270 simulated images, seeds 0, 1, 2, label policy all (simulated label fraction 0.436), thresholds 0.5, 0.5, 0.5 from simulated validation images; per seed Dice 0.842, 0.834, 0.834; device of the set is generic, of the test set optovue_rtvue_xr.
- frnet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, seed 0, label policy all (simulated label fraction 0.416), threshold 0.5 from simulated validation images; slab of the set is inner_retina, of the test set svc.
- unet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, seeds 0, 1, 2, label policy all (simulated label fraction 0.416), thresholds 0.5, 0.5, 0.5 from simulated validation images; per seed Dice 0.837, 0.839, 0.841; slab of the set is inner_retina, of the test set svc.
- unet: simulated set 'g1_sprouts_svc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy all (simulated label fraction 0.516), thresholds 0.3, 0.15 from simulated validation images; per seed Dice 0.868, 0.861.
- unet: simulated set 'g1_units_svc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy all (simulated label fraction 0.449), thresholds 0.2, 0.15 from simulated validation images; per seed Dice 0.865, 0.864.
- unet: simulated set 'g1s_units_svc' only, no real label: 2000 steps on 87 simulated images, seed 0, label policy all (simulated label fraction 0.418), threshold 0.25 from simulated validation images.
- unet: simulated set 'pilot_trees_export_svc' only, no real label: 2000 steps on 116 simulated images, seed 0, label policy all (simulated label fraction 0.186), threshold 0.5 from simulated validation images.
- unet: simulated set 'pilot_units_export_svc' only, no real label: 2000 steps on 116 simulated images, seed 0, label policy all (simulated label fraction 0.572), threshold 0.5 from simulated validation images.
- unet: simulated set 'r2_fitted_loss_svc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy all (simulated label fraction 0.501), thresholds 0.45, 0.5 from simulated validation images; per seed Dice 0.824, 0.833.
- unet: simulated set 'r2_lobules_loss_svc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy all (simulated label fraction 0.460), thresholds 0.4, 0.35 from simulated validation images; per seed Dice 0.848, 0.842.
- unet: simulated set 'r2_sprouts_all_svc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy all (simulated label fraction 0.539), thresholds 0.5, 0.45 from simulated validation images; per seed Dice 0.843, 0.839.
- unet: simulated set 'r2_sprouts_loss_svc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy all (simulated label fraction 0.517), thresholds 0.4, 0.4 from simulated validation images; per seed Dice 0.821, 0.821.
- unet: simulated set 'r2_units_all_svc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy all (simulated label fraction 0.469), thresholds 0.5, 0.45 from simulated validation images; per seed Dice 0.856, 0.854.
- unet: simulated set 'r2_units_loss_svc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy all (simulated label fraction 0.449), thresholds 0.35, 0.35 from simulated validation images; per seed Dice 0.842, 0.840.
- frnet: all real training labels (21 images), validation part only: the network of the test tables; trained on the training part, threshold chosen on the validation part (a little optimistic there); it has no score on the training part; threshold 0.6.
- unet: all real training labels (21 images), validation part only: the network of the test tables; trained on the training part, threshold chosen on the validation part (a little optimistic there); it has no score on the training part; threshold 0.55.

Differences on the same development images (a minus b, Dice; mean +- standard deviation of the per-image differences; in brackets the number of images on which a is better; a set with several seeds enters with its mean over the seeds):

| a | b | difference |
|---|---|---|
| unet, NULL SET 'nullcurves' (no anatomy) | earlier simulator | -0.002 +- 0.016 (15 of 30) |
| unet, NULL SET 'nullcurves' (no anatomy) | best filter (multi-scale vesselness; optimistic on the training part) | -0.025 +- 0.012 (0 of 30) |
| frnet, simulated set 'kreitner' | best filter (multi-scale vesselness; optimistic on the training part) | -0.023 +- 0.013 (2 of 30) |
| unet, simulated set 'kreitner' | NULL SET 'nullcurves' | +0.002 +- 0.016 (15 of 30) |
| unet, simulated set 'kreitner' | best filter (multi-scale vesselness; optimistic on the training part) | -0.023 +- 0.013 (3 of 30) |
| unet, simulated set 'g1_sprouts_svc' | NULL SET 'nullcurves' | +0.028 +- 0.017 (29 of 30) |
| unet, simulated set 'g1_sprouts_svc' | earlier simulator | +0.026 +- 0.024 (27 of 30) |
| unet, simulated set 'g1_sprouts_svc' | best filter (multi-scale vesselness; optimistic on the training part) | +0.003 +- 0.023 (21 of 30) |
| unet, simulated set 'g1_units_svc' | NULL SET 'nullcurves' | +0.028 +- 0.015 (30 of 30) |
| unet, simulated set 'g1_units_svc' | earlier simulator | +0.025 +- 0.016 (27 of 30) |
| unet, simulated set 'g1_units_svc' | best filter (multi-scale vesselness; optimistic on the training part) | +0.003 +- 0.016 (17 of 30) |
| unet, simulated set 'g1s_units_svc' | NULL SET 'nullcurves' | +0.017 +- 0.015 (27 of 30) |
| unet, simulated set 'g1s_units_svc' | earlier simulator | +0.014 +- 0.007 (29 of 30) |
| unet, simulated set 'g1s_units_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.008 +- 0.013 (6 of 30) |
| unet, simulated set 'pilot_trees_export_svc' | NULL SET 'nullcurves' | -0.263 +- 0.173 (5 of 30) |
| unet, simulated set 'pilot_trees_export_svc' | earlier simulator | -0.266 +- 0.160 (5 of 30) |
| unet, simulated set 'pilot_trees_export_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.288 +- 0.168 (4 of 30) |
| unet, simulated set 'pilot_units_export_svc' | NULL SET 'nullcurves' | +0.001 +- 0.025 (16 of 30) |
| unet, simulated set 'pilot_units_export_svc' | earlier simulator | -0.002 +- 0.027 (16 of 30) |
| unet, simulated set 'pilot_units_export_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.024 +- 0.022 (5 of 30) |
| unet, simulated set 'r2_fitted_loss_svc' | NULL SET 'nullcurves' | -0.008 +- 0.028 (13 of 30) |
| unet, simulated set 'r2_fitted_loss_svc' | earlier simulator | -0.011 +- 0.038 (15 of 30) |
| unet, simulated set 'r2_fitted_loss_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.033 +- 0.037 (1 of 30) |
| unet, simulated set 'r2_lobules_loss_svc' | NULL SET 'nullcurves' | +0.008 +- 0.017 (20 of 30) |
| unet, simulated set 'r2_lobules_loss_svc' | earlier simulator | +0.006 +- 0.022 (20 of 30) |
| unet, simulated set 'r2_lobules_loss_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.017 +- 0.018 (5 of 30) |
| unet, simulated set 'r2_sprouts_all_svc' | NULL SET 'nullcurves' | +0.005 +- 0.026 (22 of 30) |
| unet, simulated set 'r2_sprouts_all_svc' | earlier simulator | +0.002 +- 0.033 (18 of 30) |
| unet, simulated set 'r2_sprouts_all_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.020 +- 0.032 (3 of 30) |
| unet, simulated set 'r2_sprouts_loss_svc' | NULL SET 'nullcurves' | -0.015 +- 0.029 (6 of 30) |
| unet, simulated set 'r2_sprouts_loss_svc' | earlier simulator | -0.018 +- 0.037 (11 of 30) |
| unet, simulated set 'r2_sprouts_loss_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.040 +- 0.034 (0 of 30) |
| unet, simulated set 'r2_units_all_svc' | NULL SET 'nullcurves' | +0.018 +- 0.014 (29 of 30) |
| unet, simulated set 'r2_units_all_svc' | earlier simulator | +0.016 +- 0.017 (24 of 30) |
| unet, simulated set 'r2_units_all_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.007 +- 0.016 (8 of 30) |
| unet, simulated set 'r2_units_loss_svc' | NULL SET 'nullcurves' | +0.005 +- 0.017 (18 of 30) |
| unet, simulated set 'r2_units_loss_svc' | earlier simulator | +0.002 +- 0.025 (18 of 30) |
| unet, simulated set 'r2_units_loss_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.020 +- 0.021 (3 of 30) |

### ROSE-1 superficial complex, development part: train folder 01-30 (25 training + 5 validation images)

Dice by part (the primary score of this set):

| method | steps | seeds | whole development part (30) | training part (25) | validation part (5) |
|---|---|---|---|---|---|
| filter: adaptive threshold | - | - | 0.709 +- 0.034 (optimistic) | 0.713 +- 0.032 (optimistic) | 0.688 +- 0.040 |
| filter: multi-scale vesselness | - | - | 0.740 +- 0.035 (optimistic) | 0.744 +- 0.031 (optimistic) | 0.719 +- 0.048 |
| unet: NULL SET 'nullcurves' (no anatomy) only, no real label | 2000 | 0, 1 | 0.521 +- 0.016 [0.050] | 0.523 +- 0.017 [0.045] | 0.508 +- 0.012 [0.078] |
| unet: simulated set 'kreitner' only, no real label | 2000 | 0, 1 | 0.687 +- 0.001 [0.025] | 0.691 +- 0.001 [0.023] | 0.668 +- 0.001 [0.028] |
| unet: simulated set 'g1_sprouts_svc' only, no real label | 2000 | 0, 1 | 0.675 +- 0.002 [0.024] | 0.680 +- 0.001 [0.022] | 0.652 +- 0.002 [0.028] |
| unet: simulated set 'g1_units_svc' only, no real label | 2000 | 0, 1 | 0.682 +- 0.001 [0.024] | 0.687 +- 0.001 [0.021] | 0.659 +- 0.001 [0.028] |
| unet: simulated set 'g1l_units_svc' only, no real label | 2000 | 0 | 0.641 +- 0.028 | 0.646 +- 0.025 | 0.619 +- 0.034 |
| unet: simulated set 'g1s_units_svc' only, no real label | 2000 | 0 | 0.692 +- 0.032 | 0.696 +- 0.030 | 0.673 +- 0.040 |
| unet: simulated set 'g1w_units_svc' only, no real label | 2000 | 0 | 0.686 +- 0.031 | 0.690 +- 0.028 | 0.665 +- 0.037 |
| unet: simulated set 'pilot_mesh_physics_svc' only, no real label | 2000 | 0 | 0.638 +- 0.023 | 0.642 +- 0.021 | 0.620 +- 0.025 |
| unet: simulated set 'pilot_meshnotwigs_physics_svc' only, no real label | 2000 | 0 | 0.642 +- 0.024 | 0.646 +- 0.022 | 0.624 +- 0.027 |
| unet: simulated set 'pilot_trees_export_svc' only, no real label | 2000 | 0, 1 | 0.665 +- 0.011 [0.025] | 0.670 +- 0.011 [0.023] | 0.641 +- 0.013 [0.027] |
| unet: simulated set 'pilot_trees_physics_svc' only, no real label | 2000 | 0 | 0.668 +- 0.027 | 0.671 +- 0.024 | 0.650 +- 0.033 |
| unet: simulated set 'pilot_units_export_svc' only, no real label | 2000 | 0, 1 | 0.695 +- 0.001 [0.026] | 0.700 +- 0.001 [0.024] | 0.672 +- 0.001 [0.027] |
| unet: simulated set 'pilot_units_physics_svc' only, no real label | 2000 | 0 | 0.668 +- 0.024 | 0.673 +- 0.022 | 0.648 +- 0.025 |
| unet: simulated set 'r2_fitted_loss_svc' only, no real label | 2000 | 0, 1 | 0.680 +- 0.002 [0.023] | 0.684 +- 0.002 [0.020] | 0.660 +- 0.002 [0.027] |
| unet: simulated set 'r2_lobules_loss_svc' only, no real label | 2000 | 0, 1 | 0.686 +- 0.002 [0.023] | 0.690 +- 0.002 [0.021] | 0.665 +- 0.002 [0.028] |
| unet: simulated set 'r2_sprouts_all_svc' only, no real label | 2000 | 0, 1 | 0.667 +- 0.000 [0.026] | 0.671 +- 0.000 [0.024] | 0.647 +- 0.001 [0.030] |
| unet: simulated set 'r2_sprouts_loss_svc' only, no real label | 2000 | 0, 1 | 0.669 +- 0.000 [0.023] | 0.673 +- 0.000 [0.020] | 0.649 +- 0.000 [0.026] |
| unet: simulated set 'r2_units_all_svc' only, no real label | 2000 | 0, 1 | 0.673 +- 0.001 [0.026] | 0.677 +- 0.001 [0.023] | 0.651 +- 0.001 [0.030] |
| unet: simulated set 'r2_units_loss_svc' only, no real label | 2000 | 0, 1 | 0.672 +- 0.001 [0.023] | 0.676 +- 0.001 [0.020] | 0.650 +- 0.001 [0.024] |
| unet: all real training labels (25 images), validation part only | 1500 | 0 | - | - | 0.772 |

All scores on the whole development part:

| method | steps | seeds | Dice | clDice | cl-F1@3 | cl-prec@3 | cl-rec@3 | cl-F1@1 | predicted fraction | labelled fraction | n |
|---|---|---|---|---|---|---|---|---|---|---|---|
| filter: adaptive threshold | - | - | 0.709 +- 0.034 | 0.617 +- 0.072 | 0.743 +- 0.051 | 0.926 +- 0.057 | 0.628 +- 0.084 | 0.580 +- 0.072 | 0.160 +- 0.013 | 0.197 +- 0.029 | 30 images |
| filter: multi-scale vesselness | - | - | 0.740 +- 0.035 | 0.633 +- 0.068 | 0.814 +- 0.050 | 0.895 +- 0.066 | 0.758 +- 0.096 | 0.635 +- 0.073 | 0.188 +- 0.034 | 0.197 +- 0.029 | 30 images |
| unet: NULL SET 'nullcurves' (no anatomy) only, no real label | 2000 | 0, 1 | 0.521 +- 0.016 [0.050] | 0.416 +- 0.022 [0.076] | 0.575 +- 0.046 [0.052] | 0.874 +- 0.040 [0.071] | 0.439 +- 0.062 [0.073] | 0.429 +- 0.029 [0.071] | 0.093 +- 0.013 [0.010] | 0.197 +- 0.000 [0.029] | 30 images |
| unet: simulated set 'kreitner' only, no real label | 2000 | 0, 1 | 0.687 +- 0.001 [0.025] | 0.616 +- 0.001 [0.049] | 0.855 +- 0.000 [0.044] | 0.832 +- 0.002 [0.101] | 0.893 +- 0.003 [0.053] | 0.653 +- 0.000 [0.065] | 0.222 +- 0.003 [0.011] | 0.197 +- 0.000 [0.029] | 30 images |
| unet: simulated set 'g1_sprouts_svc' only, no real label | 2000 | 0, 1 | 0.675 +- 0.002 [0.024] | 0.586 +- 0.003 [0.042] | 0.858 +- 0.001 [0.068] | 0.785 +- 0.002 [0.115] | 0.962 +- 0.001 [0.024] | 0.653 +- 0.001 [0.072] | 0.230 +- 0.000 [0.012] | 0.197 +- 0.000 [0.029] | 30 images |
| unet: simulated set 'g1_units_svc' only, no real label | 2000 | 0, 1 | 0.682 +- 0.001 [0.024] | 0.593 +- 0.001 [0.044] | 0.864 +- 0.001 [0.059] | 0.807 +- 0.003 [0.109] | 0.943 +- 0.001 [0.032] | 0.658 +- 0.002 [0.066] | 0.217 +- 0.004 [0.013] | 0.197 +- 0.000 [0.029] | 30 images |
| unet: simulated set 'g1l_units_svc' only, no real label | 2000 | 0 | 0.641 +- 0.028 | 0.553 +- 0.040 | 0.828 +- 0.090 | 0.722 +- 0.129 | 0.990 +- 0.007 | 0.621 +- 0.085 | 0.273 +- 0.015 | 0.197 +- 0.029 | 30 images |
| unet: simulated set 'g1s_units_svc' only, no real label | 2000 | 0 | 0.692 +- 0.032 | 0.595 +- 0.067 | 0.843 +- 0.030 | 0.891 +- 0.075 | 0.810 +- 0.072 | 0.646 +- 0.060 | 0.166 +- 0.010 | 0.197 +- 0.029 | 30 images |
| unet: simulated set 'g1w_units_svc' only, no real label | 2000 | 0 | 0.686 +- 0.031 | 0.609 +- 0.064 | 0.785 +- 0.039 | 0.908 +- 0.068 | 0.702 +- 0.085 | 0.593 +- 0.063 | 0.177 +- 0.010 | 0.197 +- 0.029 | 30 images |
| unet: simulated set 'pilot_mesh_physics_svc' only, no real label | 2000 | 0 | 0.638 +- 0.023 | 0.534 +- 0.039 | 0.845 +- 0.078 | 0.756 +- 0.121 | 0.974 +- 0.014 | 0.642 +- 0.072 | 0.197 +- 0.010 | 0.197 +- 0.029 | 30 images |
| unet: simulated set 'pilot_meshnotwigs_physics_svc' only, no real label | 2000 | 0 | 0.642 +- 0.024 | 0.538 +- 0.042 | 0.853 +- 0.071 | 0.774 +- 0.116 | 0.964 +- 0.019 | 0.649 +- 0.067 | 0.184 +- 0.009 | 0.197 +- 0.029 | 30 images |
| unet: simulated set 'pilot_trees_export_svc' only, no real label | 2000 | 0, 1 | 0.665 +- 0.011 [0.025] | 0.647 +- 0.004 [0.043] | 0.853 +- 0.002 [0.043] | 0.832 +- 0.015 [0.095] | 0.886 +- 0.022 [0.045] | 0.640 +- 0.009 [0.060] | 0.239 +- 0.021 [0.019] | 0.197 +- 0.000 [0.029] | 30 images |
| unet: simulated set 'pilot_trees_physics_svc' only, no real label | 2000 | 0 | 0.668 +- 0.027 | 0.573 +- 0.051 | 0.856 +- 0.047 | 0.822 +- 0.099 | 0.906 +- 0.039 | 0.654 +- 0.055 | 0.171 +- 0.013 | 0.197 +- 0.029 | 30 images |
| unet: simulated set 'pilot_units_export_svc' only, no real label | 2000 | 0, 1 | 0.695 +- 0.001 [0.026] | 0.613 +- 0.002 [0.049] | 0.861 +- 0.001 [0.042] | 0.837 +- 0.006 [0.093] | 0.897 +- 0.009 [0.042] | 0.649 +- 0.003 [0.056] | 0.203 +- 0.006 [0.016] | 0.197 +- 0.000 [0.029] | 30 images |
| unet: simulated set 'pilot_units_physics_svc' only, no real label | 2000 | 0 | 0.668 +- 0.024 | 0.558 +- 0.041 | 0.855 +- 0.069 | 0.777 +- 0.114 | 0.966 +- 0.020 | 0.655 +- 0.069 | 0.200 +- 0.012 | 0.197 +- 0.029 | 30 images |
| unet: simulated set 'r2_fitted_loss_svc' only, no real label | 2000 | 0, 1 | 0.680 +- 0.002 [0.023] | 0.598 +- 0.003 [0.039] | 0.861 +- 0.001 [0.056] | 0.804 +- 0.007 [0.104] | 0.937 +- 0.007 [0.029] | 0.642 +- 0.000 [0.058] | 0.224 +- 0.002 [0.010] | 0.197 +- 0.000 [0.029] | 30 images |
| unet: simulated set 'r2_lobules_loss_svc' only, no real label | 2000 | 0, 1 | 0.686 +- 0.002 [0.023] | 0.600 +- 0.002 [0.042] | 0.862 +- 0.002 [0.056] | 0.807 +- 0.003 [0.106] | 0.937 +- 0.001 [0.031] | 0.652 +- 0.002 [0.060] | 0.216 +- 0.002 [0.011] | 0.197 +- 0.000 [0.029] | 30 images |
| unet: simulated set 'r2_sprouts_all_svc' only, no real label | 2000 | 0, 1 | 0.667 +- 0.000 [0.026] | 0.601 +- 0.003 [0.034] | 0.850 +- 0.001 [0.073] | 0.767 +- 0.003 [0.118] | 0.968 +- 0.002 [0.017] | 0.641 +- 0.001 [0.069] | 0.268 +- 0.000 [0.010] | 0.197 +- 0.000 [0.029] | 30 images |
| unet: simulated set 'r2_sprouts_loss_svc' only, no real label | 2000 | 0, 1 | 0.669 +- 0.000 [0.023] | 0.577 +- 0.002 [0.035] | 0.848 +- 0.000 [0.076] | 0.757 +- 0.002 [0.117] | 0.978 +- 0.002 [0.012] | 0.636 +- 0.001 [0.068] | 0.241 +- 0.001 [0.012] | 0.197 +- 0.000 [0.029] | 30 images |
| unet: simulated set 'r2_units_all_svc' only, no real label | 2000 | 0, 1 | 0.673 +- 0.001 [0.026] | 0.612 +- 0.003 [0.036] | 0.855 +- 0.001 [0.065] | 0.788 +- 0.002 [0.113] | 0.948 +- 0.000 [0.027] | 0.648 +- 0.001 [0.066] | 0.257 +- 0.000 [0.014] | 0.197 +- 0.000 [0.029] | 30 images |
| unet: simulated set 'r2_units_loss_svc' only, no real label | 2000 | 0, 1 | 0.672 +- 0.001 [0.023] | 0.593 +- 0.002 [0.036] | 0.854 +- 0.001 [0.067] | 0.777 +- 0.002 [0.112] | 0.961 +- 0.002 [0.021] | 0.643 +- 0.002 [0.065] | 0.241 +- 0.001 [0.020] | 0.197 +- 0.000 [0.029] | 30 images |

Details of each row:

- filter: adaptive threshold: parameters {'sigma_pre': 1.0, 'sigma_win': 4.0}, cut 0.3, min size 40 px, from the record filter__rose1_svc__adaptive_threshold; parameters searched on 25 images of the training part: optimistic there, clean on the validation part.
- filter: multi-scale vesselness: parameters {'sigmas': [1.0, 2.0, 3.0], 'beta': 0.5, 'c_rel': 0.5}, cut 0.1, min size 20 px, from the record filter__rose1_svc__vesselness; parameters searched on 25 images of the training part: optimistic there, clean on the validation part.
- unet: NULL SET 'nullcurves' (no anatomy) only, no real label: 2000 steps on 270 simulated images, seeds 0, 1, label policy thick_thin (simulated label fraction 0.193), thresholds 0.45, 0.4 from simulated validation images; per seed Dice 0.509, 0.532; device of the set is generic, of the test set optovue_rtvue_xr.
- unet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, seeds 0, 1, label policy thick_thin (simulated label fraction 0.227), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.687, 0.688; slab of the set is inner_retina, of the test set svc.
- unet: simulated set 'g1_sprouts_svc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy thick_thin (simulated label fraction 0.240), thresholds 0.3, 0.35 from simulated validation images; per seed Dice 0.674, 0.677.
- unet: simulated set 'g1_units_svc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy thick_thin (simulated label fraction 0.251), thresholds 0.3, 0.35 from simulated validation images; per seed Dice 0.681, 0.683.
- unet: simulated set 'g1l_units_svc' only, no real label: 2000 steps on 87 simulated images, seed 0, label policy thick_thin (simulated label fraction 0.315), threshold 0.4 from simulated validation images.
- unet: simulated set 'g1s_units_svc' only, no real label: 2000 steps on 87 simulated images, seed 0, label policy thick_thin (simulated label fraction 0.190), threshold 0.25 from simulated validation images.
- unet: simulated set 'g1w_units_svc' only, no real label: 2000 steps on 87 simulated images, seed 0, label policy thick_thin (simulated label fraction 0.252), threshold 0.3 from simulated validation images.
- unet: simulated set 'pilot_mesh_physics_svc' only, no real label: 2000 steps on 116 simulated images, seed 0, label policy thick_thin (simulated label fraction 0.202), threshold 0.4 from simulated validation images.
- unet: simulated set 'pilot_meshnotwigs_physics_svc' only, no real label: 2000 steps on 116 simulated images, seed 0, label policy thick_thin (simulated label fraction 0.197), threshold 0.45 from simulated validation images.
- unet: simulated set 'pilot_trees_export_svc' only, no real label: 2000 steps on 116 simulated images, seeds 0, 1, label policy thick_thin (simulated label fraction 0.192), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.673, 0.657.
- unet: simulated set 'pilot_trees_physics_svc' only, no real label: 2000 steps on 116 simulated images, seed 0, label policy thick_thin (simulated label fraction 0.131), threshold 0.5 from simulated validation images.
- unet: simulated set 'pilot_units_export_svc' only, no real label: 2000 steps on 116 simulated images, seeds 0, 1, label policy thick_thin (simulated label fraction 0.309), thresholds 0.45, 0.5 from simulated validation images; per seed Dice 0.694, 0.696.
- unet: simulated set 'pilot_units_physics_svc' only, no real label: 2000 steps on 116 simulated images, seed 0, label policy thick_thin (simulated label fraction 0.207), threshold 0.4 from simulated validation images.
- unet: simulated set 'r2_fitted_loss_svc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy thick_thin (simulated label fraction 0.288), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.681, 0.678.
- unet: simulated set 'r2_lobules_loss_svc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy thick_thin (simulated label fraction 0.278), thresholds 0.45, 0.5 from simulated validation images; per seed Dice 0.685, 0.687.
- unet: simulated set 'r2_sprouts_all_svc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy thick_thin (simulated label fraction 0.311), thresholds 0.45, 0.45 from simulated validation images; per seed Dice 0.667, 0.667.
- unet: simulated set 'r2_sprouts_loss_svc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy thick_thin (simulated label fraction 0.303), thresholds 0.45, 0.45 from simulated validation images; per seed Dice 0.669, 0.669.
- unet: simulated set 'r2_units_all_svc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy thick_thin (simulated label fraction 0.317), thresholds 0.45, 0.45 from simulated validation images; per seed Dice 0.673, 0.672.
- unet: simulated set 'r2_units_loss_svc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy thick_thin (simulated label fraction 0.311), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.671, 0.673.
- unet: all real training labels (25 images), validation part only: the network of the test tables; trained on the training part, threshold chosen on the validation part (a little optimistic there); it has no score on the training part; threshold 0.5.

Differences on the same development images (a minus b, Dice; mean +- standard deviation of the per-image differences; in brackets the number of images on which a is better; a set with several seeds enters with its mean over the seeds):

| a | b | difference |
|---|---|---|
| unet, NULL SET 'nullcurves' (no anatomy) | earlier simulator | -0.167 +- 0.046 (0 of 30) |
| unet, NULL SET 'nullcurves' (no anatomy) | best filter (multi-scale vesselness; optimistic on the training part) | -0.219 +- 0.033 (0 of 30) |
| unet, simulated set 'kreitner' | NULL SET 'nullcurves' | +0.167 +- 0.046 (30 of 30) |
| unet, simulated set 'kreitner' | best filter (multi-scale vesselness; optimistic on the training part) | -0.052 +- 0.025 (0 of 30) |
| unet, simulated set 'g1_sprouts_svc' | NULL SET 'nullcurves' | +0.155 +- 0.049 (30 of 30) |
| unet, simulated set 'g1_sprouts_svc' | earlier simulator | -0.012 +- 0.008 (3 of 30) |
| unet, simulated set 'g1_sprouts_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.064 +- 0.029 (0 of 30) |
| unet, simulated set 'g1_units_svc' | NULL SET 'nullcurves' | +0.162 +- 0.045 (30 of 30) |
| unet, simulated set 'g1_units_svc' | earlier simulator | -0.005 +- 0.007 (6 of 30) |
| unet, simulated set 'g1_units_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.058 +- 0.025 (0 of 30) |
| unet, simulated set 'g1l_units_svc' | NULL SET 'nullcurves' | +0.121 +- 0.059 (30 of 30) |
| unet, simulated set 'g1l_units_svc' | earlier simulator | -0.046 +- 0.018 (0 of 30) |
| unet, simulated set 'g1l_units_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.098 +- 0.040 (0 of 30) |
| unet, simulated set 'g1s_units_svc' | NULL SET 'nullcurves' | +0.171 +- 0.031 (30 of 30) |
| unet, simulated set 'g1s_units_svc' | earlier simulator | +0.005 +- 0.021 (16 of 30) |
| unet, simulated set 'g1s_units_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.048 +- 0.010 (0 of 30) |
| unet, simulated set 'g1w_units_svc' | NULL SET 'nullcurves' | +0.166 +- 0.033 (30 of 30) |
| unet, simulated set 'g1w_units_svc' | earlier simulator | -0.001 +- 0.020 (14 of 30) |
| unet, simulated set 'g1w_units_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.054 +- 0.012 (0 of 30) |
| unet, simulated set 'pilot_mesh_physics_svc' | NULL SET 'nullcurves' | +0.118 +- 0.040 (30 of 30) |
| unet, simulated set 'pilot_mesh_physics_svc' | earlier simulator | -0.049 +- 0.012 (0 of 30) |
| unet, simulated set 'pilot_mesh_physics_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.102 +- 0.023 (0 of 30) |
| unet, simulated set 'pilot_meshnotwigs_physics_svc' | NULL SET 'nullcurves' | +0.122 +- 0.037 (30 of 30) |
| unet, simulated set 'pilot_meshnotwigs_physics_svc' | earlier simulator | -0.045 +- 0.013 (0 of 30) |
| unet, simulated set 'pilot_meshnotwigs_physics_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.097 +- 0.019 (0 of 30) |
| unet, simulated set 'pilot_trees_export_svc' | NULL SET 'nullcurves' | +0.145 +- 0.051 (30 of 30) |
| unet, simulated set 'pilot_trees_export_svc' | earlier simulator | -0.022 +- 0.012 (0 of 30) |
| unet, simulated set 'pilot_trees_export_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.075 +- 0.032 (0 of 30) |
| unet, simulated set 'pilot_trees_physics_svc' | NULL SET 'nullcurves' | +0.147 +- 0.032 (30 of 30) |
| unet, simulated set 'pilot_trees_physics_svc' | earlier simulator | -0.020 +- 0.017 (5 of 30) |
| unet, simulated set 'pilot_trees_physics_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.072 +- 0.014 (0 of 30) |
| unet, simulated set 'pilot_units_export_svc' | NULL SET 'nullcurves' | +0.175 +- 0.040 (30 of 30) |
| unet, simulated set 'pilot_units_export_svc' | earlier simulator | +0.008 +- 0.011 (24 of 30) |
| unet, simulated set 'pilot_units_export_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.045 +- 0.017 (0 of 30) |
| unet, simulated set 'pilot_units_physics_svc' | NULL SET 'nullcurves' | +0.148 +- 0.040 (30 of 30) |
| unet, simulated set 'pilot_units_physics_svc' | earlier simulator | -0.019 +- 0.011 (3 of 30) |
| unet, simulated set 'pilot_units_physics_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.071 +- 0.020 (0 of 30) |
| unet, simulated set 'r2_fitted_loss_svc' | NULL SET 'nullcurves' | +0.159 +- 0.047 (30 of 30) |
| unet, simulated set 'r2_fitted_loss_svc' | earlier simulator | -0.008 +- 0.010 (5 of 30) |
| unet, simulated set 'r2_fitted_loss_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.060 +- 0.027 (0 of 30) |
| unet, simulated set 'r2_lobules_loss_svc' | NULL SET 'nullcurves' | +0.166 +- 0.045 (30 of 30) |
| unet, simulated set 'r2_lobules_loss_svc' | earlier simulator | -0.001 +- 0.008 (15 of 30) |
| unet, simulated set 'r2_lobules_loss_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.054 +- 0.024 (0 of 30) |
| unet, simulated set 'r2_sprouts_all_svc' | NULL SET 'nullcurves' | +0.146 +- 0.057 (30 of 30) |
| unet, simulated set 'r2_sprouts_all_svc' | earlier simulator | -0.021 +- 0.018 (2 of 30) |
| unet, simulated set 'r2_sprouts_all_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.073 +- 0.038 (0 of 30) |
| unet, simulated set 'r2_sprouts_loss_svc' | NULL SET 'nullcurves' | +0.148 +- 0.051 (30 of 30) |
| unet, simulated set 'r2_sprouts_loss_svc' | earlier simulator | -0.019 +- 0.011 (0 of 30) |
| unet, simulated set 'r2_sprouts_loss_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.071 +- 0.031 (0 of 30) |
| unet, simulated set 'r2_units_all_svc' | NULL SET 'nullcurves' | +0.152 +- 0.056 (30 of 30) |
| unet, simulated set 'r2_units_all_svc' | earlier simulator | -0.015 +- 0.015 (3 of 30) |
| unet, simulated set 'r2_units_all_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.067 +- 0.036 (0 of 30) |
| unet, simulated set 'r2_units_loss_svc' | NULL SET 'nullcurves' | +0.152 +- 0.050 (30 of 30) |
| unet, simulated set 'r2_units_loss_svc' | earlier simulator | -0.015 +- 0.010 (0 of 30) |
| unet, simulated set 'r2_units_loss_svc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.068 +- 0.029 (0 of 30) |

### ROSE-1 deep complex, development part: train folder 01-30 (25 training + 5 validation images)

cl-F1@3 by part (the primary score of this set):

| method | steps | seeds | whole development part (30) | training part (25) | validation part (5) |
|---|---|---|---|---|---|
| filter: adaptive threshold | - | - | 0.370 +- 0.080 (optimistic) | 0.371 +- 0.083 (optimistic) | 0.366 +- 0.068 |
| filter: multi-scale vesselness | - | - | 0.367 +- 0.096 (optimistic) | 0.369 +- 0.092 (optimistic) | 0.353 +- 0.126 |
| unet: NULL SET 'nullcurves' (no anatomy) only, no real label | 2000 | 0 | 0.190 +- 0.061 | 0.192 +- 0.066 | 0.177 +- 0.030 |
| unet: simulated set 'kreitner' only, no real label | 2000 | 0 | 0.168 +- 0.051 | 0.170 +- 0.054 | 0.157 +- 0.027 |
| unet: simulated set 'g1_sprouts_dvc' only, no real label | 2000 | 0, 1 | 0.703 +- 0.019 [0.119] | 0.718 +- 0.018 [0.077] | 0.626 +- 0.023 [0.243] |
| unet: simulated set 'g1_units_dvc' only, no real label | 2000 | 0, 1 | 0.701 +- 0.046 [0.134] | 0.717 +- 0.044 [0.090] | 0.622 +- 0.057 [0.268] |
| unet: simulated set 'g1l_units_dvc' only, no real label | 2000 | 0 | 0.477 +- 0.102 | 0.486 +- 0.097 | 0.437 +- 0.132 |
| unet: simulated set 'g1old_sprouts_dvc' only, no real label | 2000 | 0, 1 | 0.688 +- 0.030 [0.129] | 0.706 +- 0.029 [0.083] | 0.598 +- 0.033 [0.261] |
| unet: simulated set 'g1old_units_dvc' only, no real label | 2000 | 0, 1 | 0.604 +- 0.016 [0.140] | 0.618 +- 0.018 [0.111] | 0.534 +- 0.005 [0.248] |
| unet: simulated set 'g1s_units_dvc' only, no real label | 2000 | 0 | 0.702 +- 0.135 | 0.714 +- 0.096 | 0.641 +- 0.266 |
| unet: simulated set 'pilot_units_export_dvc' only, no real label | 2000 | 0 | 0.213 +- 0.149 | 0.223 +- 0.142 | 0.161 +- 0.187 |
| unet: simulated set 'pilot_units_physics_dvc' only, no real label | 2000 | 0 | 0.444 +- 0.119 | 0.457 +- 0.114 | 0.379 +- 0.135 |
| unet: simulated set 'r2_fitted_loss_dvc' only, no real label | 2000 | 0 | 0.620 +- 0.130 | 0.635 +- 0.093 | 0.548 +- 0.251 |
| unet: simulated set 'r2_lobules_loss_dvc' only, no real label | 2000 | 0 | 0.648 +- 0.116 | 0.665 +- 0.074 | 0.562 +- 0.232 |
| unet: simulated set 'r2_sprouts_loss_dvc' only, no real label | 2000 | 0 | 0.660 +- 0.144 | 0.676 +- 0.095 | 0.584 +- 0.298 |
| unet: simulated set 'r2_units_loss_dvc' only, no real label | 2000 | 0 | 0.656 +- 0.180 | 0.678 +- 0.141 | 0.547 +- 0.314 |
| unet: all real training labels (25 images), validation part only | 1500 | 0 | - | - | 0.591 |

All scores on the whole development part:

| method | steps | seeds | cl-F1@3 | cl-rec@3 | cl-prec@3 | cl-prec@3 in zone | cl-F1@3 in zone | cl-rec@1 | ROSE-code Dice (3 x 3) | Dice | clDice | predicted fraction in zone | predicted fraction | labelled fraction | n |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| filter: adaptive threshold | - | - | 0.370 +- 0.080 | 0.504 +- 0.108 | 0.306 +- 0.090 | 0.939 +- 0.052 | 0.649 +- 0.097 | 0.396 +- 0.096 | 0.327 +- 0.074 | 0.252 +- 0.051 | 0.305 +- 0.064 | 0.090 +- 0.020 | 0.033 +- 0.008 | 0.035 +- 0.012 | 30 images |
| filter: multi-scale vesselness | - | - | 0.367 +- 0.096 | 0.454 +- 0.158 | 0.357 +- 0.144 | 0.927 +- 0.067 | 0.593 +- 0.155 | 0.364 +- 0.137 | 0.331 +- 0.086 | 0.208 +- 0.061 | 0.272 +- 0.079 | 0.062 +- 0.026 | 0.021 +- 0.013 | 0.035 +- 0.012 | 30 images |
| unet: NULL SET 'nullcurves' (no anatomy) only, no real label | 2000 | 0 | 0.190 +- 0.061 | 0.870 +- 0.055 | 0.108 +- 0.038 | 0.870 +- 0.085 | 0.866 +- 0.050 | 0.675 +- 0.073 | 0.133 +- 0.047 | 0.152 +- 0.052 | 0.165 +- 0.055 | 0.260 +- 0.036 | 0.247 +- 0.019 | 0.035 +- 0.012 | 30 images |
| unet: simulated set 'kreitner' only, no real label | 2000 | 0 | 0.168 +- 0.051 | 0.942 +- 0.046 | 0.093 +- 0.030 | 0.869 +- 0.092 | 0.900 +- 0.059 | 0.769 +- 0.064 | 0.106 +- 0.035 | 0.129 +- 0.041 | 0.141 +- 0.044 | 0.396 +- 0.051 | 0.423 +- 0.012 | 0.035 +- 0.012 | 30 images |
| unet: simulated set 'g1_sprouts_dvc' only, no real label | 2000 | 0, 1 | 0.703 +- 0.019 [0.119] | 0.803 +- 0.004 [0.148] | 0.648 +- 0.025 [0.146] | 0.910 +- 0.000 [0.107] | 0.847 +- 0.004 [0.114] | 0.650 +- 0.002 [0.156] | 0.602 +- 0.021 [0.114] | 0.541 +- 0.016 [0.102] | 0.607 +- 0.017 [0.113] | 0.208 +- 0.002 [0.053] | 0.032 +- 0.001 [0.007] | 0.035 +- 0.000 [0.012] | 30 images |
| unet: simulated set 'g1_units_dvc' only, no real label | 2000 | 0, 1 | 0.701 +- 0.046 [0.134] | 0.778 +- 0.048 [0.170] | 0.674 +- 0.123 [0.156] | 0.900 +- 0.012 [0.123] | 0.825 +- 0.025 [0.132] | 0.631 +- 0.043 [0.172] | 0.600 +- 0.054 [0.122] | 0.546 +- 0.014 [0.118] | 0.608 +- 0.040 [0.129] | 0.221 +- 0.029 [0.061] | 0.033 +- 0.008 [0.007] | 0.035 +- 0.000 [0.012] | 30 images |
| unet: simulated set 'g1l_units_dvc' only, no real label | 2000 | 0 | 0.477 +- 0.102 | 0.797 +- 0.159 | 0.350 +- 0.096 | 0.899 +- 0.111 | 0.834 +- 0.119 | 0.659 +- 0.163 | 0.394 +- 0.092 | 0.398 +- 0.090 | 0.418 +- 0.092 | 0.239 +- 0.062 | 0.064 +- 0.013 | 0.035 +- 0.012 | 30 images |
| unet: simulated set 'g1old_sprouts_dvc' only, no real label | 2000 | 0, 1 | 0.688 +- 0.030 [0.129] | 0.819 +- 0.014 [0.150] | 0.621 +- 0.058 [0.155] | 0.843 +- 0.007 [0.131] | 0.824 +- 0.005 [0.124] | 0.670 +- 0.010 [0.153] | 0.526 +- 0.024 [0.117] | 0.548 +- 0.019 [0.116] | 0.594 +- 0.029 [0.124] | 0.336 +- 0.007 [0.065] | 0.052 +- 0.004 [0.014] | 0.035 +- 0.000 [0.012] | 30 images |
| unet: simulated set 'g1old_units_dvc' only, no real label | 2000 | 0, 1 | 0.604 +- 0.016 [0.140] | 0.767 +- 0.019 [0.180] | 0.521 +- 0.008 [0.154] | 0.851 +- 0.005 [0.142] | 0.796 +- 0.011 [0.144] | 0.613 +- 0.020 [0.172] | 0.466 +- 0.011 [0.117] | 0.486 +- 0.014 [0.121] | 0.520 +- 0.012 [0.131] | 0.315 +- 0.006 [0.076] | 0.056 +- 0.000 [0.013] | 0.035 +- 0.000 [0.012] | 30 images |
| unet: simulated set 'g1s_units_dvc' only, no real label | 2000 | 0 | 0.702 +- 0.135 | 0.803 +- 0.156 | 0.647 +- 0.158 | 0.895 +- 0.104 | 0.840 +- 0.115 | 0.671 +- 0.159 | 0.584 +- 0.125 | 0.554 +- 0.118 | 0.615 +- 0.128 | 0.242 +- 0.063 | 0.037 +- 0.007 | 0.035 +- 0.012 | 30 images |
| unet: simulated set 'pilot_units_export_dvc' only, no real label | 2000 | 0 | 0.213 +- 0.149 | 0.431 +- 0.338 | 0.153 +- 0.116 | 0.800 +- 0.275 | 0.495 +- 0.323 | 0.326 +- 0.275 | 0.164 +- 0.116 | 0.159 +- 0.115 | 0.172 +- 0.121 | 0.134 +- 0.121 | 0.071 +- 0.035 | 0.035 +- 0.012 | 30 images |
| unet: simulated set 'pilot_units_physics_dvc' only, no real label | 2000 | 0 | 0.444 +- 0.119 | 0.742 +- 0.218 | 0.353 +- 0.139 | 0.839 +- 0.128 | 0.769 +- 0.174 | 0.544 +- 0.177 | 0.337 +- 0.115 | 0.344 +- 0.108 | 0.363 +- 0.108 | 0.304 +- 0.094 | 0.086 +- 0.041 | 0.035 +- 0.012 | 30 images |
| unet: simulated set 'r2_fitted_loss_dvc' only, no real label | 2000 | 0 | 0.620 +- 0.130 | 0.826 +- 0.155 | 0.513 +- 0.140 | 0.847 +- 0.135 | 0.831 +- 0.131 | 0.680 +- 0.154 | 0.474 +- 0.116 | 0.501 +- 0.116 | 0.538 +- 0.122 | 0.332 +- 0.067 | 0.060 +- 0.011 | 0.035 +- 0.012 | 30 images |
| unet: simulated set 'r2_lobules_loss_dvc' only, no real label | 2000 | 0 | 0.648 +- 0.116 | 0.811 +- 0.151 | 0.559 +- 0.131 | 0.869 +- 0.127 | 0.832 +- 0.123 | 0.675 +- 0.151 | 0.517 +- 0.109 | 0.530 +- 0.107 | 0.571 +- 0.113 | 0.302 +- 0.060 | 0.051 +- 0.013 | 0.035 +- 0.012 | 30 images |
| unet: simulated set 'r2_sprouts_loss_dvc' only, no real label | 2000 | 0 | 0.660 +- 0.144 | 0.804 +- 0.180 | 0.578 +- 0.155 | 0.854 +- 0.133 | 0.821 +- 0.144 | 0.665 +- 0.177 | 0.511 +- 0.119 | 0.533 +- 0.125 | 0.577 +- 0.135 | 0.318 +- 0.080 | 0.052 +- 0.011 | 0.035 +- 0.012 | 30 images |
| unet: simulated set 'r2_units_loss_dvc' only, no real label | 2000 | 0 | 0.656 +- 0.180 | 0.701 +- 0.227 | 0.650 +- 0.195 | 0.862 +- 0.157 | 0.756 +- 0.184 | 0.562 +- 0.210 | 0.534 +- 0.143 | 0.518 +- 0.154 | 0.566 +- 0.169 | 0.261 +- 0.090 | 0.038 +- 0.010 | 0.035 +- 0.012 | 30 images |

Details of each row:

- filter: adaptive threshold: parameters {'sigma_pre': 1.0, 'sigma_win': 2.0}, cut 0.3, min size 40 px, from the record filter__rose1_dvc__adaptive_threshold; parameters searched on 10 images of the training part: optimistic there, clean on the validation part.
- filter: multi-scale vesselness: parameters {'sigmas': [1.0], 'beta': 1.0, 'c_rel': 0.5}, cut 0.2, min size 40 px, from the record filter__rose1_dvc__vesselness; parameters searched on 10 images of the training part: optimistic there, clean on the validation part.
- unet: NULL SET 'nullcurves' (no anatomy) only, no real label: 2000 steps on 270 simulated images, seed 0, label policy thin (simulated label fraction 0.288), threshold 0.5 from simulated validation images; device of the set is generic, of the test set optovue_rtvue_xr; slab of the set is svc, of the test set dvc.
- unet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, seed 0, label policy thin (simulated label fraction 0.382), threshold 0.5 from simulated validation images; slab of the set is inner_retina, of the test set dvc.
- unet: simulated set 'g1_sprouts_dvc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy thin (simulated label fraction 0.049), thresholds 0.95, 0.95 from simulated validation images; per seed cl-F1@3 0.689, 0.716.
- unet: simulated set 'g1_units_dvc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy thin (simulated label fraction 0.042), thresholds 0.85, 0.95 from simulated validation images; per seed cl-F1@3 0.669, 0.734.
- unet: simulated set 'g1l_units_dvc' only, no real label: 2000 steps on 87 simulated images, seed 0, label policy thin (simulated label fraction 0.053), threshold 0.75 from simulated validation images.
- unet: simulated set 'g1old_sprouts_dvc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy thin (simulated label fraction 0.076), thresholds 0.95, 0.95 from simulated validation images; per seed cl-F1@3 0.667, 0.709.
- unet: simulated set 'g1old_units_dvc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy thin (simulated label fraction 0.066), thresholds 0.95, 0.95 from simulated validation images; per seed cl-F1@3 0.615, 0.593.
- unet: simulated set 'g1s_units_dvc' only, no real label: 2000 steps on 87 simulated images, seed 0, label policy thin (simulated label fraction 0.032), threshold 0.8 from simulated validation images.
- unet: simulated set 'pilot_units_export_dvc' only, no real label: 2000 steps on 116 simulated images, seed 0, label policy thin (simulated label fraction 0.057), threshold 0.95 from simulated validation images.
- unet: simulated set 'pilot_units_physics_dvc' only, no real label: 2000 steps on 116 simulated images, seed 0, label policy thin (simulated label fraction 0.057), threshold 0.7 from simulated validation images.
- unet: simulated set 'r2_fitted_loss_dvc' only, no real label: 2000 steps on 87 simulated images, seed 0, label policy thin (simulated label fraction 0.068), threshold 0.95 from simulated validation images.
- unet: simulated set 'r2_lobules_loss_dvc' only, no real label: 2000 steps on 87 simulated images, seed 0, label policy thin (simulated label fraction 0.064), threshold 0.95 from simulated validation images.
- unet: simulated set 'r2_sprouts_loss_dvc' only, no real label: 2000 steps on 87 simulated images, seed 0, label policy thin (simulated label fraction 0.072), threshold 0.95 from simulated validation images.
- unet: simulated set 'r2_units_loss_dvc' only, no real label: 2000 steps on 87 simulated images, seed 0, label policy thin (simulated label fraction 0.062), threshold 0.95 from simulated validation images.
- unet: all real training labels (25 images), validation part only: the network of the test tables; trained on the training part, threshold chosen on the validation part (a little optimistic there); it has no score on the training part; threshold 0.7.

Differences on the same development images (a minus b, cl-F1@3; mean +- standard deviation of the per-image differences; in brackets the number of images on which a is better; a set with several seeds enters with its mean over the seeds):

| a | b | difference |
|---|---|---|
| unet, NULL SET 'nullcurves' (no anatomy) | earlier simulator | +0.022 +- 0.021 (25 of 30) |
| unet, NULL SET 'nullcurves' (no anatomy) | best filter (multi-scale vesselness; optimistic on the training part) | -0.177 +- 0.074 (0 of 30) |
| unet, simulated set 'kreitner' | NULL SET 'nullcurves' | -0.022 +- 0.021 (5 of 30) |
| unet, simulated set 'kreitner' | best filter (multi-scale vesselness; optimistic on the training part) | -0.199 +- 0.072 (0 of 30) |
| unet, simulated set 'g1_sprouts_dvc' | NULL SET 'nullcurves' | +0.513 +- 0.117 (30 of 30) |
| unet, simulated set 'g1_sprouts_dvc' | earlier simulator | +0.535 +- 0.110 (30 of 30) |
| unet, simulated set 'g1_sprouts_dvc' | best filter (multi-scale vesselness; optimistic on the training part) | +0.336 +- 0.117 (30 of 30) |
| unet, simulated set 'g1_units_dvc' | NULL SET 'nullcurves' | +0.512 +- 0.136 (30 of 30) |
| unet, simulated set 'g1_units_dvc' | earlier simulator | +0.534 +- 0.129 (30 of 30) |
| unet, simulated set 'g1_units_dvc' | best filter (multi-scale vesselness; optimistic on the training part) | +0.335 +- 0.134 (30 of 30) |
| unet, simulated set 'g1l_units_dvc' | NULL SET 'nullcurves' | +0.288 +- 0.108 (30 of 30) |
| unet, simulated set 'g1l_units_dvc' | earlier simulator | +0.310 +- 0.096 (30 of 30) |
| unet, simulated set 'g1l_units_dvc' | best filter (multi-scale vesselness; optimistic on the training part) | +0.111 +- 0.119 (23 of 30) |
| unet, simulated set 'g1old_sprouts_dvc' | NULL SET 'nullcurves' | +0.498 +- 0.130 (30 of 30) |
| unet, simulated set 'g1old_sprouts_dvc' | earlier simulator | +0.520 +- 0.123 (30 of 30) |
| unet, simulated set 'g1old_sprouts_dvc' | best filter (multi-scale vesselness; optimistic on the training part) | +0.322 +- 0.126 (30 of 30) |
| unet, simulated set 'g1old_units_dvc' | NULL SET 'nullcurves' | +0.415 +- 0.149 (30 of 30) |
| unet, simulated set 'g1old_units_dvc' | earlier simulator | +0.437 +- 0.140 (30 of 30) |
| unet, simulated set 'g1old_units_dvc' | best filter (multi-scale vesselness; optimistic on the training part) | +0.238 +- 0.148 (28 of 30) |
| unet, simulated set 'g1s_units_dvc' | NULL SET 'nullcurves' | +0.512 +- 0.136 (30 of 30) |
| unet, simulated set 'g1s_units_dvc' | earlier simulator | +0.534 +- 0.128 (30 of 30) |
| unet, simulated set 'g1s_units_dvc' | best filter (multi-scale vesselness; optimistic on the training part) | +0.335 +- 0.133 (30 of 30) |
| unet, simulated set 'pilot_units_export_dvc' | NULL SET 'nullcurves' | +0.023 +- 0.178 (18 of 30) |
| unet, simulated set 'pilot_units_export_dvc' | earlier simulator | +0.045 +- 0.164 (18 of 30) |
| unet, simulated set 'pilot_units_export_dvc' | best filter (multi-scale vesselness; optimistic on the training part) | -0.154 +- 0.194 (7 of 30) |
| unet, simulated set 'pilot_units_physics_dvc' | NULL SET 'nullcurves' | +0.255 +- 0.136 (29 of 30) |
| unet, simulated set 'pilot_units_physics_dvc' | earlier simulator | +0.276 +- 0.128 (29 of 30) |
| unet, simulated set 'pilot_units_physics_dvc' | best filter (multi-scale vesselness; optimistic on the training part) | +0.078 +- 0.139 (21 of 30) |
| unet, simulated set 'r2_fitted_loss_dvc' | NULL SET 'nullcurves' | +0.430 +- 0.125 (29 of 30) |
| unet, simulated set 'r2_fitted_loss_dvc' | earlier simulator | +0.452 +- 0.118 (30 of 30) |
| unet, simulated set 'r2_fitted_loss_dvc' | best filter (multi-scale vesselness; optimistic on the training part) | +0.254 +- 0.119 (29 of 30) |
| unet, simulated set 'r2_lobules_loss_dvc' | NULL SET 'nullcurves' | +0.458 +- 0.126 (30 of 30) |
| unet, simulated set 'r2_lobules_loss_dvc' | earlier simulator | +0.480 +- 0.118 (30 of 30) |
| unet, simulated set 'r2_lobules_loss_dvc' | best filter (multi-scale vesselness; optimistic on the training part) | +0.281 +- 0.115 (30 of 30) |
| unet, simulated set 'r2_sprouts_loss_dvc' | NULL SET 'nullcurves' | +0.471 +- 0.149 (29 of 30) |
| unet, simulated set 'r2_sprouts_loss_dvc' | earlier simulator | +0.493 +- 0.141 (29 of 30) |
| unet, simulated set 'r2_sprouts_loss_dvc' | best filter (multi-scale vesselness; optimistic on the training part) | +0.294 +- 0.141 (29 of 30) |
| unet, simulated set 'r2_units_loss_dvc' | NULL SET 'nullcurves' | +0.466 +- 0.203 (28 of 30) |
| unet, simulated set 'r2_units_loss_dvc' | earlier simulator | +0.488 +- 0.194 (28 of 30) |
| unet, simulated set 'r2_units_loss_dvc' | best filter (multi-scale vesselness; optimistic on the training part) | +0.289 +- 0.201 (27 of 30) |

### OCTA-500 3 mm, development part: eyes 10301-10450 (provisional copy) (140 training + 10 validation images)

Dice by part (the primary score of this set):

| method | steps | seeds | whole development part (150) | training part (140) | validation part (10) |
|---|---|---|---|---|---|
| filter: adaptive threshold | - | - | 0.812 +- 0.024 (optimistic) | 0.813 +- 0.024 (optimistic) | 0.802 +- 0.033 |
| filter: multi-scale vesselness | - | - | 0.809 +- 0.025 (optimistic) | 0.809 +- 0.025 (optimistic) | 0.800 +- 0.024 |
| unet: NULL SET 'nullcurves' (no anatomy) only, no real label | 2000 | 0, 1, 2 | 0.611 +- 0.012 [0.060] | 0.612 +- 0.013 [0.060] | 0.600 +- 0.011 [0.068] |
| frnet: simulated set 'kreitner' only, no real label | 2000 | 0 | 0.798 +- 0.026 | 0.798 +- 0.025 | 0.798 +- 0.033 |
| unet: simulated set 'kreitner' only, no real label | 2000 | 0, 1, 2 | 0.791 +- 0.002 [0.026] | 0.791 +- 0.002 [0.025] | 0.789 +- 0.002 [0.032] |
| unet: simulated set 'g1_sprouts_inner' only, no real label | 2000 | 0, 1 | 0.845 +- 0.003 [0.023] | 0.846 +- 0.003 [0.022] | 0.838 +- 0.005 [0.031] |
| unet: simulated set 'g1_units_inner' only, no real label | 2000 | 0, 1 | 0.839 +- 0.000 [0.023] | 0.839 +- 0.000 [0.022] | 0.833 +- 0.001 [0.031] |
| unet: simulated set 'g1lumen_sprouts_inner' only, no real label | 2000 | 0, 1 | 0.879 +- 0.001 [0.019] | 0.880 +- 0.001 [0.018] | 0.876 +- 0.002 [0.025] |
| unet: simulated set 'g1lumen_units_inner' only, no real label | 2000 | 0, 1 | 0.878 +- 0.001 [0.018] | 0.879 +- 0.001 [0.017] | 0.875 +- 0.002 [0.023] |
| unet: simulated set 'kreitnerstroke' only, no real label | 2000 | 0 | 0.831 +- 0.020 | 0.832 +- 0.020 | 0.825 +- 0.017 |
| unet: simulated set 'pilot_mesh_physics_svc' only, no real label | 2000 | 0 | 0.656 +- 0.041 | 0.657 +- 0.039 | 0.641 +- 0.071 |
| unet: simulated set 'pilot_meshnotwigs_physics_svc' only, no real label | 2000 | 0 | 0.644 +- 0.041 | 0.644 +- 0.038 | 0.637 +- 0.066 |
| unet: simulated set 'pilot_trees_export_svc' only, no real label | 2000 | 0, 1 | 0.681 +- 0.033 [0.042] | 0.681 +- 0.033 [0.042] | 0.678 +- 0.035 [0.047] |
| unet: simulated set 'pilot_trees_physics_svc' only, no real label | 2000 | 0 | 0.736 +- 0.034 | 0.736 +- 0.033 | 0.724 +- 0.040 |
| unet: simulated set 'pilot_units_export_svc' only, no real label | 2000 | 0, 1 | 0.719 +- 0.002 [0.038] | 0.719 +- 0.001 [0.038] | 0.721 +- 0.003 [0.041] |
| unet: simulated set 'pilot_units_physics_svc' only, no real label | 2000 | 0 | 0.721 +- 0.034 | 0.721 +- 0.034 | 0.718 +- 0.046 |
| unet: simulated set 'r2_fitted_loss_inner' only, no real label | 2000 | 0, 1 | 0.760 +- 0.001 [0.030] | 0.761 +- 0.001 [0.030] | 0.757 +- 0.000 [0.032] |
| unet: simulated set 'r2_fitted_loss_svc' only, no real label | 2000 | 0, 1 | 0.618 +- 0.001 [0.050] | 0.620 +- 0.001 [0.047] | 0.591 +- 0.002 [0.079] |
| unet: simulated set 'r2_lobules_loss_inner' only, no real label | 2000 | 0, 1 | 0.751 +- 0.003 [0.031] | 0.751 +- 0.003 [0.031] | 0.749 +- 0.004 [0.035] |
| unet: simulated set 'r2_lobules_loss_svc' only, no real label | 2000 | 0, 1 | 0.623 +- 0.041 [0.046] | 0.624 +- 0.040 [0.043] | 0.602 +- 0.052 [0.076] |
| unet: simulated set 'r2_sprouts_all_inner' only, no real label | 2000 | 0, 1 | 0.811 +- 0.001 [0.022] | 0.811 +- 0.001 [0.023] | 0.808 +- 0.002 [0.020] |
| unet: simulated set 'r2_sprouts_loss_inner' only, no real label | 2000 | 0, 1 | 0.766 +- 0.003 [0.030] | 0.766 +- 0.003 [0.030] | 0.763 +- 0.005 [0.031] |
| unet: simulated set 'r2_sprouts_loss_inner_large2' only, no real label | 2000 | 0, 1 | 0.864 +- 0.001 [0.021] | 0.865 +- 0.001 [0.021] | 0.862 +- 0.001 [0.026] |
| unet: simulated set 'r2_sprouts_loss_svc' only, no real label | 2000 | 0, 1 | 0.653 +- 0.000 [0.042] | 0.654 +- 0.000 [0.039] | 0.634 +- 0.001 [0.072] |
| unet: simulated set 'r2_units_all_inner' only, no real label | 2000 | 0, 1 | 0.805 +- 0.001 [0.024] | 0.805 +- 0.001 [0.024] | 0.804 +- 0.001 [0.021] |
| unet: simulated set 'r2_units_all_svc' only, no real label | 2000 | 0, 1 | 0.707 +- 0.007 [0.035] | 0.708 +- 0.007 [0.035] | 0.703 +- 0.010 [0.044] |
| unet: simulated set 'r2_units_loss_inner' only, no real label | 2000 | 0, 1 | 0.767 +- 0.002 [0.031] | 0.767 +- 0.002 [0.031] | 0.767 +- 0.003 [0.029] |
| unet: simulated set 'r2_units_loss_inner_large2' only, no real label | 2000 | 0, 1 | 0.860 +- 0.003 [0.022] | 0.860 +- 0.003 [0.022] | 0.860 +- 0.001 [0.025] |
| unet: simulated set 'r2_units_loss_svc' only, no real label | 2000 | 0, 1 | 0.677 +- 0.003 [0.038] | 0.677 +- 0.003 [0.037] | 0.670 +- 0.005 [0.053] |
| frnet: all real training labels (140 images), validation part only | 2000 | 0 | - | - | 0.912 |
| unet: all real training labels (140 images), validation part only | 2000 | 0 | - | - | 0.909 |

All scores on the whole development part:

| method | steps | seeds | Dice | clDice | cl-F1@3 | cl-prec@3 | cl-rec@3 | cl-F1@1 | predicted fraction | labelled fraction | n |
|---|---|---|---|---|---|---|---|---|---|---|---|
| filter: adaptive threshold | - | - | 0.812 +- 0.024 | 0.829 +- 0.028 | 0.897 +- 0.025 | 0.918 +- 0.041 | 0.879 +- 0.043 | 0.842 +- 0.027 | 0.065 +- 0.007 | 0.065 +- 0.009 | 150 images |
| filter: multi-scale vesselness | - | - | 0.809 +- 0.025 | 0.842 +- 0.032 | 0.900 +- 0.028 | 0.902 +- 0.062 | 0.904 +- 0.044 | 0.860 +- 0.031 | 0.062 +- 0.008 | 0.065 +- 0.009 | 150 images |
| unet: NULL SET 'nullcurves' (no anatomy) only, no real label | 2000 | 0, 1, 2 | 0.611 +- 0.012 [0.060] | 0.610 +- 0.013 [0.071] | 0.657 +- 0.016 [0.069] | 0.912 +- 0.018 [0.048] | 0.518 +- 0.025 [0.077] | 0.621 +- 0.016 [0.070] | 0.033 +- 0.001 [0.005] | 0.065 +- 0.000 [0.009] | 150 images |
| frnet: simulated set 'kreitner' only, no real label | 2000 | 0 | 0.798 +- 0.026 | 0.869 +- 0.028 | 0.912 +- 0.024 | 0.947 +- 0.036 | 0.881 +- 0.038 | 0.880 +- 0.027 | 0.079 +- 0.010 | 0.065 +- 0.009 | 150 images |
| unet: simulated set 'kreitner' only, no real label | 2000 | 0, 1, 2 | 0.791 +- 0.002 [0.026] | 0.870 +- 0.005 [0.027] | 0.912 +- 0.005 [0.023] | 0.934 +- 0.003 [0.039] | 0.893 +- 0.011 [0.036] | 0.879 +- 0.005 [0.027] | 0.082 +- 0.001 [0.010] | 0.065 +- 0.000 [0.009] | 150 images |
| unet: simulated set 'g1_sprouts_inner' only, no real label | 2000 | 0, 1 | 0.845 +- 0.003 [0.023] | 0.845 +- 0.006 [0.032] | 0.882 +- 0.005 [0.028] | 0.989 +- 0.000 [0.017] | 0.798 +- 0.008 [0.046] | 0.848 +- 0.006 [0.033] | 0.059 +- 0.001 [0.007] | 0.065 +- 0.000 [0.009] | 150 images |
| unet: simulated set 'g1_units_inner' only, no real label | 2000 | 0, 1 | 0.839 +- 0.000 [0.023] | 0.851 +- 0.004 [0.031] | 0.887 +- 0.004 [0.027] | 0.988 +- 0.000 [0.017] | 0.805 +- 0.006 [0.044] | 0.853 +- 0.004 [0.032] | 0.063 +- 0.001 [0.007] | 0.065 +- 0.000 [0.009] | 150 images |
| unet: simulated set 'g1lumen_sprouts_inner' only, no real label | 2000 | 0, 1 | 0.879 +- 0.001 [0.019] | 0.904 +- 0.000 [0.024] | 0.936 +- 0.001 [0.021] | 0.973 +- 0.002 [0.022] | 0.903 +- 0.001 [0.033] | 0.913 +- 0.001 [0.023] | 0.067 +- 0.000 [0.007] | 0.065 +- 0.000 [0.009] | 150 images |
| unet: simulated set 'g1lumen_units_inner' only, no real label | 2000 | 0, 1 | 0.878 +- 0.001 [0.018] | 0.896 +- 0.003 [0.025] | 0.927 +- 0.004 [0.022] | 0.986 +- 0.002 [0.014] | 0.876 +- 0.008 [0.037] | 0.904 +- 0.003 [0.024] | 0.063 +- 0.001 [0.007] | 0.065 +- 0.000 [0.009] | 150 images |
| unet: simulated set 'kreitnerstroke' only, no real label | 2000 | 0 | 0.831 +- 0.020 | 0.872 +- 0.026 | 0.911 +- 0.023 | 0.930 +- 0.038 | 0.894 +- 0.036 | 0.882 +- 0.025 | 0.060 +- 0.005 | 0.065 +- 0.009 | 150 images |
| unet: simulated set 'pilot_mesh_physics_svc' only, no real label | 2000 | 0 | 0.656 +- 0.041 | 0.689 +- 0.054 | 0.735 +- 0.051 | 0.996 +- 0.009 | 0.585 +- 0.064 | 0.698 +- 0.054 | 0.033 +- 0.004 | 0.065 +- 0.009 | 150 images |
| unet: simulated set 'pilot_meshnotwigs_physics_svc' only, no real label | 2000 | 0 | 0.644 +- 0.041 | 0.676 +- 0.054 | 0.724 +- 0.051 | 0.994 +- 0.010 | 0.572 +- 0.063 | 0.685 +- 0.054 | 0.032 +- 0.004 | 0.065 +- 0.009 | 150 images |
| unet: simulated set 'pilot_trees_export_svc' only, no real label | 2000 | 0, 1 | 0.681 +- 0.033 [0.042] | 0.716 +- 0.036 [0.055] | 0.775 +- 0.038 [0.051] | 0.986 +- 0.006 [0.018] | 0.643 +- 0.054 [0.068] | 0.728 +- 0.036 [0.054] | 0.035 +- 0.003 [0.004] | 0.065 +- 0.000 [0.009] | 150 images |
| unet: simulated set 'pilot_trees_physics_svc' only, no real label | 2000 | 0 | 0.736 +- 0.034 | 0.775 +- 0.045 | 0.833 +- 0.041 | 0.933 +- 0.053 | 0.757 +- 0.066 | 0.790 +- 0.044 | 0.046 +- 0.004 | 0.065 +- 0.009 | 150 images |
| unet: simulated set 'pilot_units_export_svc' only, no real label | 2000 | 0, 1 | 0.719 +- 0.002 [0.038] | 0.732 +- 0.003 [0.050] | 0.769 +- 0.002 [0.048] | 0.997 +- 0.001 [0.007] | 0.628 +- 0.002 [0.062] | 0.736 +- 0.002 [0.050] | 0.038 +- 0.000 [0.005] | 0.065 +- 0.000 [0.009] | 150 images |
| unet: simulated set 'pilot_units_physics_svc' only, no real label | 2000 | 0 | 0.721 +- 0.034 | 0.755 +- 0.046 | 0.796 +- 0.043 | 0.996 +- 0.007 | 0.665 +- 0.059 | 0.763 +- 0.046 | 0.038 +- 0.004 | 0.065 +- 0.009 | 150 images |
| unet: simulated set 'r2_fitted_loss_inner' only, no real label | 2000 | 0, 1 | 0.760 +- 0.001 [0.030] | 0.799 +- 0.003 [0.040] | 0.837 +- 0.003 [0.036] | 0.997 +- 0.000 [0.007] | 0.724 +- 0.004 [0.053] | 0.803 +- 0.003 [0.040] | 0.043 +- 0.000 [0.005] | 0.065 +- 0.000 [0.009] | 150 images |
| unet: simulated set 'r2_fitted_loss_svc' only, no real label | 2000 | 0, 1 | 0.618 +- 0.001 [0.050] | 0.646 +- 0.004 [0.059] | 0.702 +- 0.001 [0.053] | 0.997 +- 0.000 [0.008] | 0.544 +- 0.001 [0.063] | 0.658 +- 0.002 [0.057] | 0.030 +- 0.000 [0.004] | 0.065 +- 0.000 [0.009] | 150 images |
| unet: simulated set 'r2_lobules_loss_inner' only, no real label | 2000 | 0, 1 | 0.751 +- 0.003 [0.031] | 0.784 +- 0.001 [0.042] | 0.822 +- 0.001 [0.038] | 0.997 +- 0.000 [0.008] | 0.701 +- 0.001 [0.054] | 0.789 +- 0.002 [0.041] | 0.041 +- 0.000 [0.005] | 0.065 +- 0.000 [0.009] | 150 images |
| unet: simulated set 'r2_lobules_loss_svc' only, no real label | 2000 | 0, 1 | 0.623 +- 0.041 [0.046] | 0.654 +- 0.038 [0.056] | 0.707 +- 0.032 [0.052] | 0.997 +- 0.000 [0.008] | 0.551 +- 0.038 [0.062] | 0.666 +- 0.035 [0.055] | 0.030 +- 0.003 [0.004] | 0.065 +- 0.000 [0.009] | 150 images |
| unet: simulated set 'r2_sprouts_all_inner' only, no real label | 2000 | 0, 1 | 0.811 +- 0.001 [0.022] | 0.866 +- 0.002 [0.030] | 0.900 +- 0.003 [0.026] | 0.992 +- 0.002 [0.011] | 0.825 +- 0.006 [0.044] | 0.871 +- 0.002 [0.030] | 0.050 +- 0.000 [0.005] | 0.065 +- 0.000 [0.009] | 150 images |
| unet: simulated set 'r2_sprouts_loss_inner' only, no real label | 2000 | 0, 1 | 0.766 +- 0.003 [0.030] | 0.802 +- 0.001 [0.039] | 0.839 +- 0.000 [0.035] | 0.997 +- 0.000 [0.007] | 0.726 +- 0.000 [0.052] | 0.806 +- 0.000 [0.039] | 0.043 +- 0.000 [0.005] | 0.065 +- 0.000 [0.009] | 150 images |
| unet: simulated set 'r2_sprouts_loss_inner_large2' only, no real label | 2000 | 0, 1 | 0.864 +- 0.001 [0.021] | 0.866 +- 0.004 [0.030] | 0.901 +- 0.005 [0.027] | 0.986 +- 0.001 [0.017] | 0.830 +- 0.009 [0.044] | 0.872 +- 0.004 [0.030] | 0.058 +- 0.001 [0.006] | 0.065 +- 0.000 [0.009] | 150 images |
| unet: simulated set 'r2_sprouts_loss_svc' only, no real label | 2000 | 0, 1 | 0.653 +- 0.000 [0.042] | 0.679 +- 0.004 [0.053] | 0.730 +- 0.002 [0.049] | 0.997 +- 0.000 [0.008] | 0.578 +- 0.002 [0.061] | 0.689 +- 0.004 [0.053] | 0.032 +- 0.000 [0.004] | 0.065 +- 0.000 [0.009] | 150 images |
| unet: simulated set 'r2_units_all_inner' only, no real label | 2000 | 0, 1 | 0.805 +- 0.001 [0.024] | 0.859 +- 0.000 [0.032] | 0.895 +- 0.001 [0.028] | 0.994 +- 0.001 [0.009] | 0.815 +- 0.002 [0.046] | 0.865 +- 0.000 [0.032] | 0.049 +- 0.000 [0.005] | 0.065 +- 0.000 [0.009] | 150 images |
| unet: simulated set 'r2_units_all_svc' only, no real label | 2000 | 0, 1 | 0.707 +- 0.007 [0.035] | 0.737 +- 0.005 [0.048] | 0.780 +- 0.003 [0.044] | 0.996 +- 0.000 [0.008] | 0.643 +- 0.004 [0.059] | 0.744 +- 0.003 [0.048] | 0.037 +- 0.001 [0.005] | 0.065 +- 0.000 [0.009] | 150 images |
| unet: simulated set 'r2_units_loss_inner' only, no real label | 2000 | 0, 1 | 0.767 +- 0.002 [0.031] | 0.806 +- 0.001 [0.040] | 0.843 +- 0.001 [0.037] | 0.997 +- 0.000 [0.006] | 0.732 +- 0.001 [0.054] | 0.811 +- 0.001 [0.040] | 0.043 +- 0.000 [0.005] | 0.065 +- 0.000 [0.009] | 150 images |
| unet: simulated set 'r2_units_loss_inner_large2' only, no real label | 2000 | 0, 1 | 0.860 +- 0.003 [0.022] | 0.859 +- 0.005 [0.033] | 0.892 +- 0.006 [0.029] | 0.992 +- 0.002 [0.010] | 0.811 +- 0.011 [0.047] | 0.864 +- 0.005 [0.032] | 0.057 +- 0.001 [0.006] | 0.065 +- 0.000 [0.009] | 150 images |
| unet: simulated set 'r2_units_loss_svc' only, no real label | 2000 | 0, 1 | 0.677 +- 0.003 [0.038] | 0.706 +- 0.001 [0.051] | 0.752 +- 0.001 [0.048] | 0.996 +- 0.001 [0.009] | 0.606 +- 0.001 [0.061] | 0.714 +- 0.000 [0.051] | 0.034 +- 0.000 [0.004] | 0.065 +- 0.000 [0.009] | 150 images |

Details of each row:

- filter: adaptive threshold: parameters {'sigma_pre': 0.5, 'sigma_win': 8.0}, cut 0.9, min size 40 px, from the record filter__octa500_3m__adaptive_threshold; parameters searched on 30 images of the training part: optimistic there, clean on the validation part.
- filter: multi-scale vesselness: parameters {'sigmas': [1.0, 2.0, 3.0], 'beta': 1.0, 'c_rel': 0.5}, cut 0.3, min size 20 px, from the record filter__octa500_3m__vesselness; parameters searched on 30 images of the training part: optimistic there, clean on the validation part.
- unet: NULL SET 'nullcurves' (no anatomy) only, no real label: 2000 steps on 270 simulated images, seeds 0, 1, 2, label policy large (simulated label fraction 0.067), thresholds 0.45, 0.45, 0.5 from simulated validation images; per seed Dice 0.615, 0.598, 0.622; device of the set is generic, of the test set optovue_rtvue_xr; slab of the set is svc, of the test set inner_retina.
- frnet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, seed 0, label policy large (simulated label fraction 0.091), threshold 0.55 from simulated validation images.
- unet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, seeds 0, 1, 2, label policy large (simulated label fraction 0.091), thresholds 0.55, 0.55, 0.55 from simulated validation images; per seed Dice 0.788, 0.791, 0.793.
- unet: simulated set 'g1_sprouts_inner' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy large (simulated label fraction 0.060), thresholds 0.35, 0.25 from simulated validation images; per seed Dice 0.843, 0.848.
- unet: simulated set 'g1_units_inner' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy large (simulated label fraction 0.061), thresholds 0.15, 0.15 from simulated validation images; per seed Dice 0.839, 0.838.
- unet: simulated set 'g1lumen_sprouts_inner' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy large (simulated label fraction 0.085), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.878, 0.880.
- unet: simulated set 'g1lumen_units_inner' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy large (simulated label fraction 0.083), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.878, 0.879.
- unet: simulated set 'kreitnerstroke' only, no real label: 2000 steps on 450 simulated images, seed 0, label policy large (simulated label fraction 0.067), threshold 0.5 from simulated validation images.
- unet: simulated set 'pilot_mesh_physics_svc' only, no real label: 2000 steps on 116 simulated images, seed 0, label policy large (simulated label fraction 0.057), threshold 0.5 from simulated validation images; slab of the set is svc, of the test set inner_retina.
- unet: simulated set 'pilot_meshnotwigs_physics_svc' only, no real label: 2000 steps on 116 simulated images, seed 0, label policy large (simulated label fraction 0.057), threshold 0.5 from simulated validation images; slab of the set is svc, of the test set inner_retina.
- unet: simulated set 'pilot_trees_export_svc' only, no real label: 2000 steps on 116 simulated images, seeds 0, 1, label policy large (simulated label fraction 0.057), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.705, 0.657; slab of the set is svc, of the test set inner_retina.
- unet: simulated set 'pilot_trees_physics_svc' only, no real label: 2000 steps on 116 simulated images, seed 0, label policy large (simulated label fraction 0.057), threshold 0.5 from simulated validation images; slab of the set is svc, of the test set inner_retina.
- unet: simulated set 'pilot_units_export_svc' only, no real label: 2000 steps on 116 simulated images, seeds 0, 1, label policy large (simulated label fraction 0.058), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.718, 0.721; slab of the set is svc, of the test set inner_retina.
- unet: simulated set 'pilot_units_physics_svc' only, no real label: 2000 steps on 116 simulated images, seed 0, label policy large (simulated label fraction 0.058), threshold 0.45 from simulated validation images; slab of the set is svc, of the test set inner_retina.
- unet: simulated set 'r2_fitted_loss_inner' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy large (simulated label fraction 0.062), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.761, 0.759.
- unet: simulated set 'r2_fitted_loss_svc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy large (simulated label fraction 0.062), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.618, 0.617; slab of the set is svc, of the test set inner_retina.
- unet: simulated set 'r2_lobules_loss_inner' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy large (simulated label fraction 0.062), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.749, 0.753.
- unet: simulated set 'r2_lobules_loss_svc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy large (simulated label fraction 0.062), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.594, 0.652; slab of the set is svc, of the test set inner_retina.
- unet: simulated set 'r2_sprouts_all_inner' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy large (simulated label fraction 0.063), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.810, 0.812.
- unet: simulated set 'r2_sprouts_loss_inner' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy large (simulated label fraction 0.063), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.763, 0.768.
- unet: simulated set 'r2_sprouts_loss_inner_large2' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy large (simulated label fraction 0.085), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.865, 0.864.
- unet: simulated set 'r2_sprouts_loss_svc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy large (simulated label fraction 0.062), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.653, 0.653; slab of the set is svc, of the test set inner_retina.
- unet: simulated set 'r2_units_all_inner' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy large (simulated label fraction 0.062), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.806, 0.805.
- unet: simulated set 'r2_units_all_svc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy large (simulated label fraction 0.062), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.702, 0.713; slab of the set is svc, of the test set inner_retina.
- unet: simulated set 'r2_units_loss_inner' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy large (simulated label fraction 0.062), thresholds 0.5, 0.55 from simulated validation images; per seed Dice 0.768, 0.765.
- unet: simulated set 'r2_units_loss_inner_large2' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy large (simulated label fraction 0.083), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.862, 0.858.
- unet: simulated set 'r2_units_loss_svc' only, no real label: 2000 steps on 87 simulated images, seeds 0, 1, label policy large (simulated label fraction 0.062), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.674, 0.679; slab of the set is svc, of the test set inner_retina.
- frnet: all real training labels (140 images), validation part only: the network of the test tables; trained on the training part, threshold chosen on the validation part (a little optimistic there); it has no score on the training part; threshold 0.45.
- unet: all real training labels (140 images), validation part only: the network of the test tables; trained on the training part, threshold chosen on the validation part (a little optimistic there); it has no score on the training part; threshold 0.3.

Differences on the same development images (a minus b, Dice; mean +- standard deviation of the per-image differences; in brackets the number of images on which a is better; a set with several seeds enters with its mean over the seeds):

| a | b | difference |
|---|---|---|
| unet, NULL SET 'nullcurves' (no anatomy) | earlier simulator | -0.179 +- 0.055 (0 of 150) |
| unet, NULL SET 'nullcurves' (no anatomy) | best filter (adaptive threshold; optimistic on the training part) | -0.201 +- 0.056 (0 of 150) |
| frnet, simulated set 'kreitner' | best filter (adaptive threshold; optimistic on the training part) | -0.014 +- 0.026 (41 of 150) |
| unet, simulated set 'kreitner' | NULL SET 'nullcurves' | +0.179 +- 0.055 (150 of 150) |
| unet, simulated set 'kreitner' | best filter (adaptive threshold; optimistic on the training part) | -0.021 +- 0.025 (24 of 150) |
| unet, simulated set 'g1_sprouts_inner' | NULL SET 'nullcurves' | +0.234 +- 0.047 (150 of 150) |
| unet, simulated set 'g1_sprouts_inner' | earlier simulator | +0.054 +- 0.022 (148 of 150) |
| unet, simulated set 'g1_sprouts_inner' | best filter (adaptive threshold; optimistic on the training part) | +0.033 +- 0.017 (149 of 150) |
| unet, simulated set 'g1_units_inner' | NULL SET 'nullcurves' | +0.227 +- 0.047 (150 of 150) |
| unet, simulated set 'g1_units_inner' | earlier simulator | +0.048 +- 0.018 (149 of 150) |
| unet, simulated set 'g1_units_inner' | best filter (adaptive threshold; optimistic on the training part) | +0.027 +- 0.019 (138 of 150) |
| unet, simulated set 'g1lumen_sprouts_inner' | NULL SET 'nullcurves' | +0.268 +- 0.051 (150 of 150) |
| unet, simulated set 'g1lumen_sprouts_inner' | earlier simulator | +0.089 +- 0.014 (150 of 150) |
| unet, simulated set 'g1lumen_sprouts_inner' | best filter (adaptive threshold; optimistic on the training part) | +0.067 +- 0.018 (150 of 150) |
| unet, simulated set 'g1lumen_units_inner' | NULL SET 'nullcurves' | +0.267 +- 0.051 (150 of 150) |
| unet, simulated set 'g1lumen_units_inner' | earlier simulator | +0.088 +- 0.018 (150 of 150) |
| unet, simulated set 'g1lumen_units_inner' | best filter (adaptive threshold; optimistic on the training part) | +0.066 +- 0.019 (150 of 150) |
| unet, simulated set 'kreitnerstroke' | NULL SET 'nullcurves' | +0.220 +- 0.056 (150 of 150) |
| unet, simulated set 'kreitnerstroke' | earlier simulator | +0.041 +- 0.019 (148 of 150) |
| unet, simulated set 'kreitnerstroke' | best filter (adaptive threshold; optimistic on the training part) | +0.019 +- 0.019 (125 of 150) |
| unet, simulated set 'pilot_mesh_physics_svc' | NULL SET 'nullcurves' | +0.044 +- 0.048 (129 of 150) |
| unet, simulated set 'pilot_mesh_physics_svc' | earlier simulator | -0.135 +- 0.049 (1 of 150) |
| unet, simulated set 'pilot_mesh_physics_svc' | best filter (adaptive threshold; optimistic on the training part) | -0.157 +- 0.040 (0 of 150) |
| unet, simulated set 'pilot_meshnotwigs_physics_svc' | NULL SET 'nullcurves' | +0.033 +- 0.048 (117 of 150) |
| unet, simulated set 'pilot_meshnotwigs_physics_svc' | earlier simulator | -0.147 +- 0.049 (0 of 150) |
| unet, simulated set 'pilot_meshnotwigs_physics_svc' | best filter (adaptive threshold; optimistic on the training part) | -0.168 +- 0.041 (0 of 150) |
| unet, simulated set 'pilot_trees_export_svc' | NULL SET 'nullcurves' | +0.070 +- 0.045 (140 of 150) |
| unet, simulated set 'pilot_trees_export_svc' | earlier simulator | -0.110 +- 0.046 (0 of 150) |
| unet, simulated set 'pilot_trees_export_svc' | best filter (adaptive threshold; optimistic on the training part) | -0.131 +- 0.042 (0 of 150) |
| unet, simulated set 'pilot_trees_physics_svc' | NULL SET 'nullcurves' | +0.124 +- 0.045 (150 of 150) |
| unet, simulated set 'pilot_trees_physics_svc' | earlier simulator | -0.055 +- 0.037 (8 of 150) |
| unet, simulated set 'pilot_trees_physics_svc' | best filter (adaptive threshold; optimistic on the training part) | -0.077 +- 0.032 (1 of 150) |
| unet, simulated set 'pilot_units_export_svc' | NULL SET 'nullcurves' | +0.108 +- 0.044 (149 of 150) |
| unet, simulated set 'pilot_units_export_svc' | earlier simulator | -0.071 +- 0.039 (5 of 150) |
| unet, simulated set 'pilot_units_export_svc' | best filter (adaptive threshold; optimistic on the training part) | -0.093 +- 0.036 (0 of 150) |
| unet, simulated set 'pilot_units_physics_svc' | NULL SET 'nullcurves' | +0.110 +- 0.051 (150 of 150) |
| unet, simulated set 'pilot_units_physics_svc' | earlier simulator | -0.070 +- 0.043 (6 of 150) |
| unet, simulated set 'pilot_units_physics_svc' | best filter (adaptive threshold; optimistic on the training part) | -0.091 +- 0.035 (1 of 150) |
| unet, simulated set 'r2_fitted_loss_inner' | NULL SET 'nullcurves' | +0.149 +- 0.058 (150 of 150) |
| unet, simulated set 'r2_fitted_loss_inner' | earlier simulator | -0.030 +- 0.039 (36 of 150) |
| unet, simulated set 'r2_fitted_loss_inner' | best filter (adaptive threshold; optimistic on the training part) | -0.052 +- 0.031 (10 of 150) |
| unet, simulated set 'r2_fitted_loss_svc' | NULL SET 'nullcurves' | +0.006 +- 0.063 (79 of 150) |
| unet, simulated set 'r2_fitted_loss_svc' | earlier simulator | -0.173 +- 0.059 (0 of 150) |
| unet, simulated set 'r2_fitted_loss_svc' | best filter (adaptive threshold; optimistic on the training part) | -0.194 +- 0.047 (0 of 150) |
| unet, simulated set 'r2_lobules_loss_inner' | NULL SET 'nullcurves' | +0.140 +- 0.055 (150 of 150) |
| unet, simulated set 'r2_lobules_loss_inner' | earlier simulator | -0.040 +- 0.038 (21 of 150) |
| unet, simulated set 'r2_lobules_loss_inner' | best filter (adaptive threshold; optimistic on the training part) | -0.061 +- 0.030 (4 of 150) |
| unet, simulated set 'r2_lobules_loss_svc' | NULL SET 'nullcurves' | +0.012 +- 0.056 (86 of 150) |
| unet, simulated set 'r2_lobules_loss_svc' | earlier simulator | -0.168 +- 0.053 (0 of 150) |
| unet, simulated set 'r2_lobules_loss_svc' | best filter (adaptive threshold; optimistic on the training part) | -0.189 +- 0.042 (0 of 150) |
| unet, simulated set 'r2_sprouts_all_inner' | NULL SET 'nullcurves' | +0.199 +- 0.060 (150 of 150) |
| unet, simulated set 'r2_sprouts_all_inner' | earlier simulator | +0.020 +- 0.032 (108 of 150) |
| unet, simulated set 'r2_sprouts_all_inner' | best filter (adaptive threshold; optimistic on the training part) | -0.002 +- 0.027 (72 of 150) |
| unet, simulated set 'r2_sprouts_loss_inner' | NULL SET 'nullcurves' | +0.154 +- 0.057 (150 of 150) |
| unet, simulated set 'r2_sprouts_loss_inner' | earlier simulator | -0.025 +- 0.038 (41 of 150) |
| unet, simulated set 'r2_sprouts_loss_inner' | best filter (adaptive threshold; optimistic on the training part) | -0.047 +- 0.030 (13 of 150) |
| unet, simulated set 'r2_sprouts_loss_inner_large2' | NULL SET 'nullcurves' | +0.253 +- 0.049 (150 of 150) |
| unet, simulated set 'r2_sprouts_loss_inner_large2' | earlier simulator | +0.074 +- 0.021 (150 of 150) |
| unet, simulated set 'r2_sprouts_loss_inner_large2' | best filter (adaptive threshold; optimistic on the training part) | +0.052 +- 0.019 (150 of 150) |
| unet, simulated set 'r2_sprouts_loss_svc' | NULL SET 'nullcurves' | +0.042 +- 0.054 (122 of 150) |
| unet, simulated set 'r2_sprouts_loss_svc' | earlier simulator | -0.138 +- 0.050 (0 of 150) |
| unet, simulated set 'r2_sprouts_loss_svc' | best filter (adaptive threshold; optimistic on the training part) | -0.159 +- 0.039 (0 of 150) |
| unet, simulated set 'r2_units_all_inner' | NULL SET 'nullcurves' | +0.194 +- 0.059 (150 of 150) |
| unet, simulated set 'r2_units_all_inner' | earlier simulator | +0.015 +- 0.033 (98 of 150) |
| unet, simulated set 'r2_units_all_inner' | best filter (adaptive threshold; optimistic on the training part) | -0.007 +- 0.028 (59 of 150) |
| unet, simulated set 'r2_units_all_svc' | NULL SET 'nullcurves' | +0.096 +- 0.048 (145 of 150) |
| unet, simulated set 'r2_units_all_svc' | earlier simulator | -0.083 +- 0.040 (0 of 150) |
| unet, simulated set 'r2_units_all_svc' | best filter (adaptive threshold; optimistic on the training part) | -0.105 +- 0.033 (0 of 150) |
| unet, simulated set 'r2_units_loss_inner' | NULL SET 'nullcurves' | +0.155 +- 0.055 (150 of 150) |
| unet, simulated set 'r2_units_loss_inner' | earlier simulator | -0.024 +- 0.037 (42 of 150) |
| unet, simulated set 'r2_units_loss_inner' | best filter (adaptive threshold; optimistic on the training part) | -0.045 +- 0.031 (15 of 150) |
| unet, simulated set 'r2_units_loss_inner_large2' | NULL SET 'nullcurves' | +0.249 +- 0.048 (150 of 150) |
| unet, simulated set 'r2_units_loss_inner_large2' | earlier simulator | +0.069 +- 0.022 (150 of 150) |
| unet, simulated set 'r2_units_loss_inner_large2' | best filter (adaptive threshold; optimistic on the training part) | +0.048 +- 0.022 (149 of 150) |
| unet, simulated set 'r2_units_loss_svc' | NULL SET 'nullcurves' | +0.065 +- 0.046 (139 of 150) |
| unet, simulated set 'r2_units_loss_svc' | earlier simulator | -0.114 +- 0.043 (0 of 150) |
| unet, simulated set 'r2_units_loss_svc' | best filter (adaptive threshold; optimistic on the training part) | -0.136 +- 0.038 (0 of 150) |
