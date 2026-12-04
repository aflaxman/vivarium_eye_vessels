# Development mode: simulated sets on the real training and validation parts

Written 2026-12-03 06:51:33 by `code/report_dev.py` from the records in `runs_dev/`. These are NOT the test tables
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
| simulated set 'kreitnerstroke' | unet | 2000 | - | - | - | 0.831 |
| simulated set 'kverify' | unet | 2000 | 0.839 +- 0.002 (3 seeds) | 0.687 | 0.168 | 0.788 |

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
| unet: simulated set 'kverify' only, no real label | 2000 | 0, 1, 2 | 0.839 +- 0.002 [0.031] | 0.845 +- 0.001 [0.012] | 0.826 +- 0.003 [0.053] |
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
| unet: simulated set 'kverify' only, no real label | 2000 | 0, 1, 2 | 0.839 +- 0.002 [0.031] | 0.871 +- 0.002 [0.044] | 0.986 +- 0.000 [0.033] | 0.977 +- 0.001 [0.058] | 0.997 +- 0.000 [0.003] | 0.923 +- 0.001 [0.043] | 0.403 +- 0.002 [0.067] | 0.415 +- 0.000 [0.102] | 30 images |

Details of each row:

- filter: adaptive threshold: parameters {'sigma_pre': 0.0, 'sigma_win': 64.0}, cut -0.1, min size 3 px, from the record filter__giarratano__adaptive_threshold; parameters searched on 21 images of the training part: optimistic there, clean on the validation part.
- filter: multi-scale vesselness: parameters {'sigmas': [0.5, 1.0], 'beta': 1.0, 'c_rel': 0.25}, cut 0.15, min size 10 px, from the record filter__giarratano__vesselness; parameters searched on 21 images of the training part: optimistic there, clean on the validation part.
- unet: NULL SET 'nullcurves' (no anatomy) only, no real label: 2000 steps on 270 simulated images, seeds 0, 1, 2, label policy all (simulated label fraction 0.436), thresholds 0.5, 0.5, 0.5 from simulated validation images; per seed Dice 0.842, 0.834, 0.834; device of the set is generic, of the test set optovue_rtvue_xr.
- frnet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, seed 0, label policy all (simulated label fraction 0.416), threshold 0.5 from simulated validation images; slab of the set is inner_retina, of the test set svc.
- unet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, seeds 0, 1, 2, label policy all (simulated label fraction 0.416), thresholds 0.5, 0.5, 0.5 from simulated validation images; per seed Dice 0.837, 0.839, 0.841; slab of the set is inner_retina, of the test set svc.
- unet: simulated set 'kverify' only, no real label: 2000 steps on 450 simulated images, seeds 0, 1, 2, label policy all (simulated label fraction 0.416), thresholds 0.5, 0.5, 0.5 from simulated validation images; per seed Dice 0.837, 0.839, 0.841; slab of the set is inner_retina, of the test set svc.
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
| unet, simulated set 'kverify' | NULL SET 'nullcurves' | +0.002 +- 0.016 (15 of 30) |
| unet, simulated set 'kverify' | earlier simulator | +0.000 +- 0.000 (0 of 30) |
| unet, simulated set 'kverify' | best filter (multi-scale vesselness; optimistic on the training part) | -0.023 +- 0.013 (3 of 30) |

### ROSE-1 superficial complex, development part: train folder 01-30 (25 training + 5 validation images)

Dice by part (the primary score of this set):

| method | steps | seeds | whole development part (30) | training part (25) | validation part (5) |
|---|---|---|---|---|---|
| filter: adaptive threshold | - | - | 0.709 +- 0.034 (optimistic) | 0.713 +- 0.032 (optimistic) | 0.688 +- 0.040 |
| filter: multi-scale vesselness | - | - | 0.740 +- 0.035 (optimistic) | 0.744 +- 0.031 (optimistic) | 0.719 +- 0.048 |
| unet: NULL SET 'nullcurves' (no anatomy) only, no real label | 2000 | 0, 1 | 0.521 +- 0.016 [0.050] | 0.523 +- 0.017 [0.045] | 0.508 +- 0.012 [0.078] |
| unet: simulated set 'kreitner' only, no real label | 2000 | 0, 1 | 0.687 +- 0.001 [0.025] | 0.691 +- 0.001 [0.023] | 0.668 +- 0.001 [0.028] |
| unet: simulated set 'kverify' only, no real label | 2000 | 0 | 0.687 +- 0.025 | 0.691 +- 0.023 | 0.668 +- 0.029 |
| unet: all real training labels (25 images), validation part only | 1500 | 0 | - | - | 0.772 |

All scores on the whole development part:

| method | steps | seeds | Dice | clDice | cl-F1@3 | cl-prec@3 | cl-rec@3 | cl-F1@1 | predicted fraction | labelled fraction | n |
|---|---|---|---|---|---|---|---|---|---|---|---|
| filter: adaptive threshold | - | - | 0.709 +- 0.034 | 0.617 +- 0.072 | 0.743 +- 0.051 | 0.926 +- 0.057 | 0.628 +- 0.084 | 0.580 +- 0.072 | 0.160 +- 0.013 | 0.197 +- 0.029 | 30 images |
| filter: multi-scale vesselness | - | - | 0.740 +- 0.035 | 0.633 +- 0.068 | 0.814 +- 0.050 | 0.895 +- 0.066 | 0.758 +- 0.096 | 0.635 +- 0.073 | 0.188 +- 0.034 | 0.197 +- 0.029 | 30 images |
| unet: NULL SET 'nullcurves' (no anatomy) only, no real label | 2000 | 0, 1 | 0.521 +- 0.016 [0.050] | 0.416 +- 0.022 [0.076] | 0.575 +- 0.046 [0.052] | 0.874 +- 0.040 [0.071] | 0.439 +- 0.062 [0.073] | 0.429 +- 0.029 [0.071] | 0.093 +- 0.013 [0.010] | 0.197 +- 0.000 [0.029] | 30 images |
| unet: simulated set 'kreitner' only, no real label | 2000 | 0, 1 | 0.687 +- 0.001 [0.025] | 0.616 +- 0.001 [0.049] | 0.855 +- 0.000 [0.044] | 0.832 +- 0.002 [0.101] | 0.893 +- 0.003 [0.053] | 0.653 +- 0.000 [0.065] | 0.222 +- 0.003 [0.011] | 0.197 +- 0.000 [0.029] | 30 images |
| unet: simulated set 'kverify' only, no real label | 2000 | 0 | 0.687 +- 0.025 | 0.615 +- 0.049 | 0.854 +- 0.044 | 0.833 +- 0.101 | 0.891 +- 0.054 | 0.653 +- 0.065 | 0.219 +- 0.010 | 0.197 +- 0.029 | 30 images |

Details of each row:

- filter: adaptive threshold: parameters {'sigma_pre': 1.0, 'sigma_win': 4.0}, cut 0.3, min size 40 px, from the record filter__rose1_svc__adaptive_threshold; parameters searched on 25 images of the training part: optimistic there, clean on the validation part.
- filter: multi-scale vesselness: parameters {'sigmas': [1.0, 2.0, 3.0], 'beta': 0.5, 'c_rel': 0.5}, cut 0.1, min size 20 px, from the record filter__rose1_svc__vesselness; parameters searched on 25 images of the training part: optimistic there, clean on the validation part.
- unet: NULL SET 'nullcurves' (no anatomy) only, no real label: 2000 steps on 270 simulated images, seeds 0, 1, label policy thick_thin (simulated label fraction 0.193), thresholds 0.45, 0.4 from simulated validation images; per seed Dice 0.509, 0.532; device of the set is generic, of the test set optovue_rtvue_xr.
- unet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, seeds 0, 1, label policy thick_thin (simulated label fraction 0.227), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.687, 0.688; slab of the set is inner_retina, of the test set svc.
- unet: simulated set 'kverify' only, no real label: 2000 steps on 450 simulated images, seed 0, label policy thick_thin (simulated label fraction 0.227), threshold 0.5 from simulated validation images; slab of the set is inner_retina, of the test set svc.
- unet: all real training labels (25 images), validation part only: the network of the test tables; trained on the training part, threshold chosen on the validation part (a little optimistic there); it has no score on the training part; threshold 0.5.

Differences on the same development images (a minus b, Dice; mean +- standard deviation of the per-image differences; in brackets the number of images on which a is better; a set with several seeds enters with its mean over the seeds):

| a | b | difference |
|---|---|---|
| unet, NULL SET 'nullcurves' (no anatomy) | earlier simulator | -0.167 +- 0.046 (0 of 30) |
| unet, NULL SET 'nullcurves' (no anatomy) | best filter (multi-scale vesselness; optimistic on the training part) | -0.219 +- 0.033 (0 of 30) |
| unet, simulated set 'kreitner' | NULL SET 'nullcurves' | +0.167 +- 0.046 (30 of 30) |
| unet, simulated set 'kreitner' | best filter (multi-scale vesselness; optimistic on the training part) | -0.052 +- 0.025 (0 of 30) |
| unet, simulated set 'kverify' | NULL SET 'nullcurves' | +0.166 +- 0.046 (30 of 30) |
| unet, simulated set 'kverify' | earlier simulator | -0.001 +- 0.001 (11 of 30) |
| unet, simulated set 'kverify' | best filter (multi-scale vesselness; optimistic on the training part) | -0.053 +- 0.025 (0 of 30) |

### ROSE-1 deep complex, development part: train folder 01-30 (25 training + 5 validation images)

cl-F1@3 by part (the primary score of this set):

| method | steps | seeds | whole development part (30) | training part (25) | validation part (5) |
|---|---|---|---|---|---|
| filter: adaptive threshold | - | - | 0.370 +- 0.080 (optimistic) | 0.371 +- 0.083 (optimistic) | 0.366 +- 0.068 |
| filter: multi-scale vesselness | - | - | 0.367 +- 0.096 (optimistic) | 0.369 +- 0.092 (optimistic) | 0.353 +- 0.126 |
| unet: NULL SET 'nullcurves' (no anatomy) only, no real label | 2000 | 0 | 0.190 +- 0.061 | 0.192 +- 0.066 | 0.177 +- 0.030 |
| unet: simulated set 'kreitner' only, no real label | 2000 | 0 | 0.168 +- 0.051 | 0.170 +- 0.054 | 0.157 +- 0.027 |
| unet: simulated set 'kverify' only, no real label | 2000 | 0 | 0.168 +- 0.051 | 0.170 +- 0.054 | 0.157 +- 0.027 |
| unet: all real training labels (25 images), validation part only | 1500 | 0 | - | - | 0.591 |

All scores on the whole development part:

| method | steps | seeds | cl-F1@3 | cl-rec@3 | cl-prec@3 | cl-prec@3 in zone | cl-F1@3 in zone | cl-rec@1 | ROSE-code Dice (3 x 3) | Dice | clDice | predicted fraction in zone | predicted fraction | labelled fraction | n |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| filter: adaptive threshold | - | - | 0.370 +- 0.080 | 0.504 +- 0.108 | 0.306 +- 0.090 | 0.939 +- 0.052 | 0.649 +- 0.097 | 0.396 +- 0.096 | 0.327 +- 0.074 | 0.252 +- 0.051 | 0.305 +- 0.064 | 0.090 +- 0.020 | 0.033 +- 0.008 | 0.035 +- 0.012 | 30 images |
| filter: multi-scale vesselness | - | - | 0.367 +- 0.096 | 0.454 +- 0.158 | 0.357 +- 0.144 | 0.927 +- 0.067 | 0.593 +- 0.155 | 0.364 +- 0.137 | 0.331 +- 0.086 | 0.208 +- 0.061 | 0.272 +- 0.079 | 0.062 +- 0.026 | 0.021 +- 0.013 | 0.035 +- 0.012 | 30 images |
| unet: NULL SET 'nullcurves' (no anatomy) only, no real label | 2000 | 0 | 0.190 +- 0.061 | 0.870 +- 0.055 | 0.108 +- 0.038 | 0.870 +- 0.085 | 0.866 +- 0.050 | 0.675 +- 0.073 | 0.133 +- 0.047 | 0.152 +- 0.052 | 0.165 +- 0.055 | 0.260 +- 0.036 | 0.247 +- 0.019 | 0.035 +- 0.012 | 30 images |
| unet: simulated set 'kreitner' only, no real label | 2000 | 0 | 0.168 +- 0.051 | 0.942 +- 0.046 | 0.093 +- 0.030 | 0.869 +- 0.092 | 0.900 +- 0.059 | 0.769 +- 0.064 | 0.106 +- 0.035 | 0.129 +- 0.041 | 0.141 +- 0.044 | 0.396 +- 0.051 | 0.423 +- 0.012 | 0.035 +- 0.012 | 30 images |
| unet: simulated set 'kverify' only, no real label | 2000 | 0 | 0.168 +- 0.051 | 0.942 +- 0.046 | 0.093 +- 0.030 | 0.869 +- 0.092 | 0.900 +- 0.059 | 0.769 +- 0.064 | 0.106 +- 0.035 | 0.129 +- 0.041 | 0.141 +- 0.044 | 0.396 +- 0.051 | 0.423 +- 0.012 | 0.035 +- 0.012 | 30 images |

Details of each row:

- filter: adaptive threshold: parameters {'sigma_pre': 1.0, 'sigma_win': 2.0}, cut 0.3, min size 40 px, from the record filter__rose1_dvc__adaptive_threshold; parameters searched on 10 images of the training part: optimistic there, clean on the validation part.
- filter: multi-scale vesselness: parameters {'sigmas': [1.0], 'beta': 1.0, 'c_rel': 0.5}, cut 0.2, min size 40 px, from the record filter__rose1_dvc__vesselness; parameters searched on 10 images of the training part: optimistic there, clean on the validation part.
- unet: NULL SET 'nullcurves' (no anatomy) only, no real label: 2000 steps on 270 simulated images, seed 0, label policy thin (simulated label fraction 0.288), threshold 0.5 from simulated validation images; device of the set is generic, of the test set optovue_rtvue_xr; slab of the set is svc, of the test set dvc.
- unet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, seed 0, label policy thin (simulated label fraction 0.382), threshold 0.5 from simulated validation images; slab of the set is inner_retina, of the test set dvc.
- unet: simulated set 'kverify' only, no real label: 2000 steps on 450 simulated images, seed 0, label policy thin (simulated label fraction 0.382), threshold 0.5 from simulated validation images; slab of the set is inner_retina, of the test set dvc.
- unet: all real training labels (25 images), validation part only: the network of the test tables; trained on the training part, threshold chosen on the validation part (a little optimistic there); it has no score on the training part; threshold 0.7.

Differences on the same development images (a minus b, cl-F1@3; mean +- standard deviation of the per-image differences; in brackets the number of images on which a is better; a set with several seeds enters with its mean over the seeds):

| a | b | difference |
|---|---|---|
| unet, NULL SET 'nullcurves' (no anatomy) | earlier simulator | +0.022 +- 0.021 (25 of 30) |
| unet, NULL SET 'nullcurves' (no anatomy) | best filter (multi-scale vesselness; optimistic on the training part) | -0.177 +- 0.074 (0 of 30) |
| unet, simulated set 'kreitner' | NULL SET 'nullcurves' | -0.022 +- 0.021 (5 of 30) |
| unet, simulated set 'kreitner' | best filter (multi-scale vesselness; optimistic on the training part) | -0.199 +- 0.072 (0 of 30) |
| unet, simulated set 'kverify' | NULL SET 'nullcurves' | -0.022 +- 0.021 (5 of 30) |
| unet, simulated set 'kverify' | earlier simulator | +0.000 +- 0.000 (1 of 30) |
| unet, simulated set 'kverify' | best filter (multi-scale vesselness; optimistic on the training part) | -0.199 +- 0.072 (0 of 30) |

### OCTA-500 3 mm, development part: eyes 10301-10450 (provisional copy) (140 training + 10 validation images)

Dice by part (the primary score of this set):

| method | steps | seeds | whole development part (150) | training part (140) | validation part (10) |
|---|---|---|---|---|---|
| filter: adaptive threshold | - | - | 0.812 +- 0.024 (optimistic) | 0.813 +- 0.024 (optimistic) | 0.802 +- 0.033 |
| filter: multi-scale vesselness | - | - | 0.809 +- 0.025 (optimistic) | 0.809 +- 0.025 (optimistic) | 0.800 +- 0.024 |
| unet: NULL SET 'nullcurves' (no anatomy) only, no real label | 2000 | 0, 1, 2 | 0.611 +- 0.012 [0.060] | 0.612 +- 0.013 [0.060] | 0.600 +- 0.011 [0.068] |
| frnet: simulated set 'kreitner' only, no real label | 2000 | 0 | 0.798 +- 0.026 | 0.798 +- 0.025 | 0.798 +- 0.033 |
| unet: simulated set 'kreitner' only, no real label | 2000 | 0, 1, 2 | 0.791 +- 0.002 [0.026] | 0.791 +- 0.002 [0.025] | 0.789 +- 0.002 [0.032] |
| unet: simulated set 'kreitnerstroke' only, no real label | 2000 | 0 | 0.831 +- 0.020 | 0.832 +- 0.020 | 0.825 +- 0.017 |
| unet: simulated set 'kverify' only, no real label | 2000 | 0 | 0.788 +- 0.025 | 0.788 +- 0.025 | 0.787 +- 0.031 |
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
| unet: simulated set 'kreitnerstroke' only, no real label | 2000 | 0 | 0.831 +- 0.020 | 0.872 +- 0.026 | 0.911 +- 0.023 | 0.930 +- 0.038 | 0.894 +- 0.036 | 0.882 +- 0.025 | 0.060 +- 0.005 | 0.065 +- 0.009 | 150 images |
| unet: simulated set 'kverify' only, no real label | 2000 | 0 | 0.788 +- 0.025 | 0.864 +- 0.028 | 0.907 +- 0.024 | 0.937 +- 0.035 | 0.880 +- 0.038 | 0.873 +- 0.027 | 0.081 +- 0.010 | 0.065 +- 0.009 | 150 images |

Details of each row:

- filter: adaptive threshold: parameters {'sigma_pre': 0.5, 'sigma_win': 8.0}, cut 0.9, min size 40 px, from the record filter__octa500_3m__adaptive_threshold; parameters searched on 30 images of the training part: optimistic there, clean on the validation part.
- filter: multi-scale vesselness: parameters {'sigmas': [1.0, 2.0, 3.0], 'beta': 1.0, 'c_rel': 0.5}, cut 0.3, min size 20 px, from the record filter__octa500_3m__vesselness; parameters searched on 30 images of the training part: optimistic there, clean on the validation part.
- unet: NULL SET 'nullcurves' (no anatomy) only, no real label: 2000 steps on 270 simulated images, seeds 0, 1, 2, label policy large (simulated label fraction 0.067), thresholds 0.45, 0.45, 0.5 from simulated validation images; per seed Dice 0.615, 0.598, 0.622; device of the set is generic, of the test set optovue_rtvue_xr; slab of the set is svc, of the test set inner_retina.
- frnet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, seed 0, label policy large (simulated label fraction 0.091), threshold 0.55 from simulated validation images.
- unet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, seeds 0, 1, 2, label policy large (simulated label fraction 0.091), thresholds 0.55, 0.55, 0.55 from simulated validation images; per seed Dice 0.788, 0.791, 0.793.
- unet: simulated set 'kreitnerstroke' only, no real label: 2000 steps on 450 simulated images, seed 0, label policy large (simulated label fraction 0.067), threshold 0.5 from simulated validation images.
- unet: simulated set 'kverify' only, no real label: 2000 steps on 450 simulated images, seed 0, label policy large (simulated label fraction 0.091), threshold 0.55 from simulated validation images.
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
| unet, simulated set 'kreitnerstroke' | NULL SET 'nullcurves' | +0.220 +- 0.056 (150 of 150) |
| unet, simulated set 'kreitnerstroke' | earlier simulator | +0.041 +- 0.019 (148 of 150) |
| unet, simulated set 'kreitnerstroke' | best filter (adaptive threshold; optimistic on the training part) | +0.019 +- 0.019 (125 of 150) |
| unet, simulated set 'kverify' | NULL SET 'nullcurves' | +0.177 +- 0.054 (150 of 150) |
| unet, simulated set 'kverify' | earlier simulator | -0.003 +- 0.004 (43 of 150) |
| unet, simulated set 'kverify' | best filter (adaptive threshold; optimistic on the training part) | -0.024 +- 0.026 (20 of 150) |
