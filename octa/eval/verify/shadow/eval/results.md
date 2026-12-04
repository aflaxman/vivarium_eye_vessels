# Baselines for the test of simulated OCTA images

Written 2026-12-03 06:51:33 by `code/report.py` from the run records in `runs/`. How the numbers were made and how
to read them: `protocol.md`. Every value is a mean +- a standard deviation; over what, each table says.
cl-F1@3, cl-prec@3 and cl-rec@3 are the detection of centre lines with a tolerance of three pixels in both
directions. The predicted fraction is to be read against the labelled fraction of the same row.
Every row was scored on the TEST part of its set. While a simulator is being developed its sets are scored on
the real training and validation parts instead (`evaluate_simulated.py --dev`); those tables, with the same bar,
are `results_dev.md`.

## Summary

Primary score of each kind of method (mean +- standard deviation over the test images), with clDice. The best
filter is the one whose parameter search scored higher on its training images. The NULL SET holds no anatomy:
its column is what a test gives for nothing.

| test set | primary score | best filter | U-Net, NULL SET only (no anatomy) | U-Net, earlier simulator only | U-Net, all real labels | full-resolution net, earlier simulator only | full-resolution net, all real labels |
|---|---|---|---|---|---|---|---|
| giarratano | Dice | 0.867 +- 0.019; clDice 0.892 (multi-scale vesselness) | 0.852 +- 0.017; clDice 0.889; 2000 steps, seed 0 | 0.848 +- 0.002 [0.011]; clDice 0.882; 2000 steps, seeds 0, 1 | 0.899 +- 0.011; clDice 0.925; 1000 steps, seed 0 | 0.848 +- 0.010; clDice 0.880; 2000 steps, seed 0 | 0.904 +- 0.010; clDice 0.930; 1000 steps, seed 0 |
| rose1_svc | Dice | 0.735 +- 0.048; clDice 0.614 (multi-scale vesselness) | 0.536 +- 0.056; clDice 0.414; 2000 steps, seed 0 | 0.671 +- 0.030; clDice 0.589; 2000 steps, seed 0 | 0.778 +- 0.052; clDice 0.660; 1500 steps, seed 0 | not run | not run |
| rose1_dvc | cl-F1@3 | 0.378 +- 0.108; clDice 0.265 (multi-scale vesselness) | 0.181 +- 0.078; clDice 0.156; 2000 steps, seed 0 | 0.155 +- 0.071; clDice 0.131; 2000 steps, seed 0 | 0.627 +- 0.104; clDice 0.548; 1500 steps, seed 0 | not run | not run |

Few labels (U-Net; mean +- standard deviation over the draws; the differences are to the from-scratch runs of the same draws):

| test set | k | from scratch | after pre-training on the earlier simulator | difference on the same draws | after pre-training on the NULL SET | difference on the same draws |
|---|---|---|---|---|---|---|
| giarratano | 1 | 0.794 +- 0.077 (3 draws) | 0.843 +- 0.043 (3 draws) | +0.049 +- 0.034 | 0.802 +- 0.072 (3 draws) | +0.009 +- 0.009 |
| giarratano | 2 | 0.823 +- 0.009 (3 draws) | 0.860 +- 0.024 (3 draws) | +0.038 +- 0.028 | 0.834 +- 0.004 (3 draws) | +0.011 +- 0.009 |
| giarratano | 5 | 0.854 +- 0.027 (3 draws) | 0.876 +- 0.013 (3 draws) | +0.022 +- 0.029 | 0.865 +- 0.016 (3 draws) | +0.011 +- 0.014 |
| giarratano | 10 | 0.887 +- 0.008 (3 draws) | 0.883 +- 0.009 (3 draws) | -0.004 +- 0.007 | 0.887 +- 0.000 (3 draws) | +0.000 +- 0.008 |
| giarratano | 20 | 0.894 +- 0.001 (3 draws) | 0.890 +- 0.001 (3 draws) | -0.004 +- 0.002 | 0.891 +- 0.001 (3 draws) | -0.002 +- 0.002 |
| rose1_svc | 1 | 0.754 +- 0.004 (3 draws) | 0.752 +- 0.006 (3 draws) | -0.002 +- 0.002 | not run | - |
| rose1_svc | 2 | 0.758 +- 0.003 (3 draws) | 0.756 +- 0.001 (3 draws) | -0.002 +- 0.004 | not run | - |
| rose1_svc | 5 | 0.762 +- 0.002 (3 draws) | 0.759 +- 0.002 (3 draws) | -0.003 +- 0.002 | not run | - |
| rose1_svc | 10 | 0.765 +- 0.003 (3 draws) | 0.761 +- 0.002 (3 draws) | -0.004 +- 0.001 | not run | - |
| rose1_svc | 20 | 0.769 +- 0.001 (3 draws) | 0.763 +- 0.001 (3 draws) | -0.006 +- 0.002 | not run | - |
| rose1_dvc | 1 | 0.521 +- 0.166 (3 draws) | 0.682 +- 0.017 (3 draws) | +0.161 +- 0.163 | not run | - |
| rose1_dvc | 2 | 0.347 +- 0.220 (3 draws) | 0.654 +- 0.014 (3 draws) | +0.308 +- 0.228 | not run | - |
| rose1_dvc | 5 | 0.456 +- 0.231 (3 draws) | 0.695 +- 0.025 (3 draws) | +0.239 +- 0.238 | not run | - |
| rose1_dvc | 10 | 0.400 +- 0.221 (3 draws) | 0.699 +- 0.008 (3 draws) | +0.298 +- 0.229 | not run | - |
| rose1_dvc | 20 | 0.447 +- 0.168 (3 draws) | 0.711 +- 0.008 (3 draws) | +0.264 +- 0.161 | not run | - |

OCTA-500 (kept apart):

| test set | primary score | best filter | U-Net, NULL SET only (no anatomy) | U-Net, earlier simulator only | U-Net, all real labels | full-resolution net, earlier simulator only | full-resolution net, all real labels |
|---|---|---|---|---|---|---|---|
| octa500_3m | Dice | 0.813 +- 0.030; clDice 0.829 (adaptive threshold) | 0.613 +- 0.063; clDice 0.610; 2000 steps, seed 0 | 0.785 +- 0.025; clDice 0.862; 2000 steps, seed 0 | 0.906 +- 0.022; clDice 0.927; 2000 steps, seed 0 | 0.795 +- 0.025; clDice 0.868; 2000 steps, seed 0 | 0.909 +- 0.022; clDice 0.929; 2000 steps, seed 0 |

Few labels (U-Net; mean +- standard deviation over the draws; the differences are to the from-scratch runs of the same draws):

| test set | k | from scratch | after pre-training on the earlier simulator | difference on the same draws | after pre-training on the NULL SET | difference on the same draws |
|---|---|---|---|---|---|---|
| octa500_3m | 1 | 0.872 +- 0.010 (3 draws) | 0.886 +- 0.004 (3 draws) | +0.014 +- 0.010 | not run | - |
| octa500_3m | 2 | 0.878 +- 0.008 (3 draws) | 0.887 +- 0.003 (3 draws) | +0.009 +- 0.009 | not run | - |
| octa500_3m | 5 | 0.880 +- 0.006 (3 draws) | 0.889 +- 0.001 (3 draws) | +0.010 +- 0.006 | not run | - |
| octa500_3m | 10 | 0.889 +- 0.006 (3 draws) | 0.893 +- 0.001 (3 draws) | +0.004 +- 0.007 | not run | - |
| octa500_3m | 20 | 0.894 +- 0.003 (3 draws) | 0.896 +- 0.001 (3 draws) | +0.002 +- 0.004 | not run | - |

## Main tables

### Giarratano (every visible vessel; 25 test regions of 91 x 91 px; Optovue superficial slab)

| method | steps | seeds | Dice | clDice | cl-F1@3 | cl-prec@3 | cl-rec@3 | cl-F1@1 | predicted fraction | labelled fraction | n | time per run, s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| filter: adaptive threshold | - | - | 0.840 +- 0.051 | 0.873 +- 0.040 | 0.983 +- 0.018 | 0.975 +- 0.038 | 0.992 +- 0.006 | 0.912 +- 0.027 | 0.433 +- 0.055 | 0.389 +- 0.113 | 25 images | 4 |
| filter: multi-scale vesselness | - | - | 0.867 +- 0.019 | 0.892 +- 0.019 | 0.990 +- 0.010 | 0.988 +- 0.015 | 0.992 +- 0.009 | 0.934 +- 0.017 | 0.422 +- 0.115 | 0.389 +- 0.113 | 25 images | 9 |
| frnet: all real training labels (21 images) | 1000 | 0 | 0.904 +- 0.010 | 0.930 +- 0.012 | 0.998 +- 0.002 | 0.997 +- 0.003 | 0.998 +- 0.003 | 0.962 +- 0.009 | 0.391 +- 0.112 | 0.389 +- 0.113 | 25 images | 284 |
| unet: all real training labels (21 images) | 1000 | 0 | 0.899 +- 0.011 | 0.925 +- 0.012 | 0.998 +- 0.002 | 0.997 +- 0.003 | 0.998 +- 0.002 | 0.958 +- 0.008 | 0.400 +- 0.115 | 0.389 +- 0.113 | 25 images | 186 |
| unet: NULL SET 'nullcurves' (no anatomy) only, no real label | 2000 | 0 | 0.852 +- 0.017 | 0.889 +- 0.019 | 0.990 +- 0.012 | 0.983 +- 0.023 | 0.998 +- 0.002 | 0.942 +- 0.012 | 0.430 +- 0.124 | 0.389 +- 0.113 | 25 images | 195 |
| frnet: simulated set 'kreitner' only, no real label | 2000 | 0 | 0.848 +- 0.010 | 0.880 +- 0.016 | 0.993 +- 0.007 | 0.989 +- 0.014 | 0.997 +- 0.002 | 0.937 +- 0.015 | 0.374 +- 0.095 | 0.389 +- 0.113 | 25 images | 538 |
| unet: simulated set 'kreitner' only, no real label | 2000 | 0, 1 | 0.848 +- 0.002 [0.011] | 0.882 +- 0.005 [0.016] | 0.992 +- 0.002 [0.007] | 0.989 +- 0.003 [0.015] | 0.996 +- 0.000 [0.002] | 0.936 +- 0.004 [0.014] | 0.378 +- 0.003 [0.089] | 0.389 +- 0.000 [0.113] | 25 images | 109 |
| unet: simulated set 'kverify' only, no real label | 2000 | 0 | 0.846 +- 0.011 | 0.879 +- 0.015 | 0.991 +- 0.008 | 0.986 +- 0.018 | 0.996 +- 0.003 | 0.933 +- 0.015 | 0.380 +- 0.086 | 0.389 +- 0.113 | 25 images | 5 |

Spread: standard deviation over the test images. A row with several seeds gives the mean over its seeds +- the standard deviation over the seeds, and in square brackets the mean standard deviation over the test images. Details of each row:

- filter: adaptive threshold: parameters {'sigma_pre': 0.0, 'sigma_win': 64.0}, cut -0.1, min size 3 px; joint search of parameters, cut and smallest component on 21 training images (score there 0.860).
- filter: multi-scale vesselness: parameters {'sigmas': [0.5, 1.0], 'beta': 1.0, 'c_rel': 0.25}, cut 0.15, min size 10 px; joint search of parameters, cut and smallest component on 21 training images (score there 0.867).
- frnet: all real training labels (21 images): 1000 steps, seed 0, threshold 0.6 from the validation part.
- unet: all real training labels (21 images): 1000 steps, seed 0, threshold 0.55 from the validation part.
- unet: NULL SET 'nullcurves' (no anatomy) only, no real label: 2000 steps on 270 simulated images, seed 0, label policy all (simulated label fraction 0.436), threshold 0.5 from simulated validation images; device of the set is generic, of the test set optovue_rtvue_xr.
- frnet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, seed 0, label policy all (simulated label fraction 0.416), threshold 0.5 from simulated validation images; slab of the set is inner_retina, of the test set svc.
- unet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, seeds 0, 1, label policy all (simulated label fraction 0.416), thresholds 0.5, 0.5 from simulated validation images; per seed Dice 0.846, 0.850; slab of the set is inner_retina, of the test set svc.
- unet: simulated set 'kverify' only, no real label: 2000 steps on 450 simulated images, seed 0, label policy all (simulated label fraction 0.416), threshold 0.5 from simulated validation images; slab of the set is inner_retina, of the test set svc.
- "Best filter" below is the multi-scale vesselness: the filter whose search scored higher on its training images.
- A NULL SET holds no anatomy (random bright curves on noise, `code/make_null_set.py`): its row is what this test gives for nothing.

Differences on the same test images (a minus b; mean +- standard deviation of the per-image differences; in brackets the number of images on which a is better; a set with several seeds enters with its mean over the seeds):

| a | b | Dice | clDice |
|---|---|---|---|
| unet, earlier simulator only | best filter (multi-scale vesselness) | -0.019 +- 0.020 (5 of 25) | -0.010 +- 0.014 (5 of 25) |
| unet, earlier simulator only | unet, all real labels | -0.051 +- 0.013 (0 of 25) | -0.043 +- 0.010 (0 of 25) |
| unet, all real labels | best filter (multi-scale vesselness) | +0.031 +- 0.012 (25 of 25) | +0.033 +- 0.012 (25 of 25) |
| frnet, earlier simulator only | best filter (multi-scale vesselness) | -0.020 +- 0.018 (4 of 25) | -0.012 +- 0.015 (5 of 25) |
| frnet, earlier simulator only | frnet, all real labels | -0.057 +- 0.009 (0 of 25) | -0.050 +- 0.012 (0 of 25) |
| frnet, all real labels | best filter (multi-scale vesselness) | +0.037 +- 0.014 (25 of 25) | +0.037 +- 0.015 (25 of 25) |
| unet, null set 'nullcurves' only | best filter (multi-scale vesselness) | -0.016 +- 0.014 (4 of 25) | -0.003 +- 0.010 (8 of 25) |
| unet, earlier simulator only | unet, null set 'nullcurves' only | -0.003 +- 0.015 (11 of 25) | -0.007 +- 0.012 (5 of 25) |

Few labels (unet; spread: standard deviation over the draws of the k images; in brackets the mean spread over test images):

| method | steps | Dice | clDice | cl-F1@3 | cl-prec@3 | cl-rec@3 | cl-F1@1 | predicted fraction | draws | time per run, s |
|---|---|---|---|---|---|---|---|---|---|---|
| unet: 1 real image, from scratch | 500 | 0.794 +- 0.077 (0.080) | 0.810 +- 0.088 (0.093) | 0.927 +- 0.060 (0.069) | 0.956 +- 0.037 (0.068) | 0.919 +- 0.135 (0.052) | 0.847 +- 0.096 (0.091) | 0.367 +- 0.108 (0.030) | 3 | 28 |
| unet: 1 real image, after pre-training on 'kreitner' | 500 | 0.843 +- 0.043 (0.033) | 0.867 +- 0.040 (0.044) | 0.972 +- 0.010 (0.031) | 0.970 +- 0.029 (0.046) | 0.978 +- 0.032 (0.015) | 0.908 +- 0.037 (0.044) | 0.380 +- 0.050 (0.073) | 3 | 34 |
| unet: 1 real image, after pre-training on 'kverify' | 500 | 0.843 +- 0.043 (0.033) | 0.867 +- 0.040 (0.044) | 0.972 +- 0.010 (0.031) | 0.970 +- 0.029 (0.046) | 0.978 +- 0.032 (0.015) | 0.908 +- 0.037 (0.044) | 0.380 +- 0.050 (0.073) | 3 | 27 |
| unet: 1 real image, after pre-training on the NULL SET 'nullcurves' (no anatomy) | 500 | 0.802 +- 0.072 (0.073) | 0.822 +- 0.081 (0.085) | 0.937 +- 0.041 (0.065) | 0.955 +- 0.039 (0.070) | 0.935 +- 0.108 (0.045) | 0.865 +- 0.078 (0.084) | 0.372 +- 0.109 (0.050) | 3 | 24 |
| unet: 2 real images, from scratch | 500 | 0.823 +- 0.009 (0.109) | 0.845 +- 0.008 (0.118) | 0.934 +- 0.014 (0.101) | 0.891 +- 0.019 (0.163) | 0.999 +- 0.001 (0.001) | 0.884 +- 0.011 (0.112) | 0.484 +- 0.021 (0.028) | 3 | 27 |
| unet: 2 real images, after pre-training on 'kreitner' | 500 | 0.860 +- 0.024 (0.051) | 0.885 +- 0.026 (0.059) | 0.963 +- 0.022 (0.055) | 0.936 +- 0.037 (0.095) | 0.999 +- 0.000 (0.001) | 0.921 +- 0.025 (0.058) | 0.447 +- 0.031 (0.088) | 3 | 32 |
| unet: 2 real images, after pre-training on 'kverify' | 500 | 0.860 +- 0.024 (0.051) | 0.885 +- 0.026 (0.059) | 0.963 +- 0.022 (0.055) | 0.936 +- 0.037 (0.095) | 0.999 +- 0.000 (0.001) | 0.921 +- 0.025 (0.058) | 0.447 +- 0.031 (0.088) | 3 | 27 |
| unet: 2 real images, after pre-training on the NULL SET 'nullcurves' (no anatomy) | 500 | 0.834 +- 0.004 (0.085) | 0.858 +- 0.003 (0.093) | 0.943 +- 0.004 (0.087) | 0.904 +- 0.005 (0.144) | 0.999 +- 0.000 (0.001) | 0.898 +- 0.004 (0.092) | 0.467 +- 0.016 (0.055) | 3 | 24 |
| unet: 5 real images, from scratch | 600 | 0.854 +- 0.027 (0.069) | 0.878 +- 0.034 (0.074) | 0.961 +- 0.030 (0.058) | 0.936 +- 0.053 (0.096) | 0.998 +- 0.003 (0.004) | 0.914 +- 0.032 (0.069) | 0.456 +- 0.021 (0.076) | 3 | 35 |
| unet: 5 real images, after pre-training on 'kreitner' | 600 | 0.876 +- 0.013 (0.028) | 0.903 +- 0.016 (0.033) | 0.982 +- 0.016 (0.026) | 0.970 +- 0.031 (0.043) | 0.997 +- 0.004 (0.006) | 0.940 +- 0.016 (0.030) | 0.436 +- 0.023 (0.116) | 3 | 38 |
| unet: 5 real images, after pre-training on 'kverify' | 600 | 0.876 +- 0.013 (0.028) | 0.903 +- 0.016 (0.033) | 0.982 +- 0.016 (0.026) | 0.970 +- 0.031 (0.043) | 0.997 +- 0.004 (0.006) | 0.940 +- 0.016 (0.030) | 0.436 +- 0.023 (0.116) | 3 | 33 |
| unet: 5 real images, after pre-training on the NULL SET 'nullcurves' (no anatomy) | 600 | 0.865 +- 0.016 (0.044) | 0.891 +- 0.023 (0.050) | 0.973 +- 0.022 (0.040) | 0.953 +- 0.039 (0.070) | 0.999 +- 0.001 (0.002) | 0.930 +- 0.024 (0.046) | 0.443 +- 0.015 (0.097) | 3 | 29 |
| unet: 10 real images, from scratch | 800 | 0.887 +- 0.008 (0.026) | 0.913 +- 0.006 (0.026) | 0.991 +- 0.006 (0.013) | 0.989 +- 0.015 (0.016) | 0.994 +- 0.006 (0.010) | 0.947 +- 0.005 (0.021) | 0.409 +- 0.013 (0.132) | 3 | 49 |
| unet: 10 real images, after pre-training on 'kreitner' | 800 | 0.883 +- 0.009 (0.027) | 0.912 +- 0.007 (0.027) | 0.992 +- 0.003 (0.012) | 0.994 +- 0.006 (0.008) | 0.991 +- 0.009 (0.016) | 0.948 +- 0.006 (0.021) | 0.407 +- 0.008 (0.139) | 3 | 49 |
| unet: 10 real images, after pre-training on 'kverify' | 800 | 0.883 +- 0.009 (0.027) | 0.912 +- 0.007 (0.027) | 0.992 +- 0.003 (0.012) | 0.994 +- 0.006 (0.008) | 0.991 +- 0.009 (0.016) | 0.948 +- 0.006 (0.021) | 0.407 +- 0.008 (0.139) | 3 | 42 |
| unet: 10 real images, after pre-training on the NULL SET 'nullcurves' (no anatomy) | 800 | 0.887 +- 0.000 (0.016) | 0.917 +- 0.000 (0.016) | 0.996 +- 0.002 (0.005) | 0.994 +- 0.005 (0.008) | 0.998 +- 0.001 (0.002) | 0.955 +- 0.001 (0.011) | 0.412 +- 0.004 (0.129) | 3 | 38 |
| unet: 20 real images, from scratch | 1000 | 0.894 +- 0.001 (0.017) | 0.921 +- 0.001 (0.018) | 0.996 +- 0.000 (0.004) | 0.997 +- 0.000 (0.003) | 0.996 +- 0.001 (0.006) | 0.954 +- 0.001 (0.013) | 0.410 +- 0.006 (0.135) | 3 | 54 |
| unet: 20 real images, after pre-training on 'kreitner' | 1000 | 0.890 +- 0.001 (0.018) | 0.920 +- 0.001 (0.017) | 0.997 +- 0.000 (0.004) | 0.997 +- 0.000 (0.003) | 0.996 +- 0.001 (0.007) | 0.955 +- 0.001 (0.012) | 0.410 +- 0.003 (0.135) | 3 | 55 |
| unet: 20 real images, after pre-training on 'kverify' | 1000 | 0.890 +- 0.001 (0.018) | 0.920 +- 0.001 (0.017) | 0.997 +- 0.000 (0.004) | 0.997 +- 0.000 (0.003) | 0.996 +- 0.001 (0.007) | 0.955 +- 0.001 (0.012) | 0.410 +- 0.003 (0.135) | 3 | 53 |
| unet: 20 real images, after pre-training on the NULL SET 'nullcurves' (no anatomy) | 1000 | 0.891 +- 0.001 (0.013) | 0.921 +- 0.001 (0.014) | 0.998 +- 0.000 (0.002) | 0.996 +- 0.000 (0.003) | 0.999 +- 0.000 (0.002) | 0.959 +- 0.000 (0.008) | 0.415 +- 0.002 (0.126) | 3 | 47 |

Pre-trained minus from scratch on the same draws (mean +- sd over draws):

| k | pre-training | Dice | clDice | cl-F1@3 | cl-rec@3 | cl-prec@3 | draws |
|---|---|---|---|---|---|---|---|
| 1 | kreitner | +0.049 +- 0.034 | +0.057 +- 0.049 | +0.045 +- 0.057 | +0.059 +- 0.102 | +0.013 +- 0.018 | 3 |
| 1 | kverify | +0.049 +- 0.034 | +0.057 +- 0.049 | +0.045 +- 0.057 | +0.059 +- 0.102 | +0.013 +- 0.018 | 3 |
| 1 | nullcurves | +0.009 +- 0.009 | +0.012 +- 0.012 | +0.010 +- 0.020 | +0.017 +- 0.027 | -0.002 +- 0.009 | 3 |
| 2 | kreitner | +0.038 +- 0.028 | +0.039 +- 0.032 | +0.030 +- 0.035 | +0.000 +- 0.000 | +0.045 +- 0.055 | 3 |
| 2 | kverify | +0.038 +- 0.028 | +0.039 +- 0.032 | +0.030 +- 0.035 | +0.000 +- 0.000 | +0.045 +- 0.055 | 3 |
| 2 | nullcurves | +0.011 +- 0.009 | +0.013 +- 0.010 | +0.009 +- 0.016 | +0.000 +- 0.000 | +0.013 +- 0.022 | 3 |
| 5 | kreitner | +0.022 +- 0.029 | +0.025 +- 0.027 | +0.021 +- 0.021 | -0.001 +- 0.001 | +0.034 +- 0.034 | 3 |
| 5 | kverify | +0.022 +- 0.029 | +0.025 +- 0.027 | +0.021 +- 0.021 | -0.001 +- 0.001 | +0.034 +- 0.034 | 3 |
| 5 | nullcurves | +0.011 +- 0.014 | +0.013 +- 0.013 | +0.012 +- 0.010 | +0.001 +- 0.002 | +0.017 +- 0.017 | 3 |
| 10 | kreitner | -0.004 +- 0.007 | -0.001 +- 0.006 | +0.002 +- 0.006 | -0.003 +- 0.003 | +0.006 +- 0.009 | 3 |
| 10 | kverify | -0.004 +- 0.007 | -0.001 +- 0.006 | +0.002 +- 0.006 | -0.003 +- 0.003 | +0.006 +- 0.009 | 3 |
| 10 | nullcurves | +0.000 +- 0.008 | +0.004 +- 0.006 | +0.005 +- 0.004 | +0.005 +- 0.005 | +0.005 +- 0.009 | 3 |
| 20 | kreitner | -0.004 +- 0.002 | -0.001 +- 0.002 | +0.000 +- 0.000 | +0.000 +- 0.001 | +0.000 +- 0.000 | 3 |
| 20 | kverify | -0.004 +- 0.002 | -0.001 +- 0.002 | +0.000 +- 0.000 | +0.000 +- 0.001 | +0.000 +- 0.000 | 3 |
| 20 | nullcurves | -0.002 +- 0.002 | +0.000 +- 0.002 | +0.001 +- 0.000 | +0.003 +- 0.000 | -0.000 +- 0.000 | 3 |

Two sets against each other on the same draws (pre-trained on a minus pre-trained on b; mean +- sd over draws; pairs named with `report.py --pair a b`):

| k | a | b | Dice | clDice | cl-F1@3 | cl-rec@3 | cl-prec@3 | draws |
|---|---|---|---|---|---|---|---|---|
| 1 | kreitner | nullcurves | +0.041 +- 0.031 | +0.045 +- 0.044 | +0.035 +- 0.040 | +0.043 +- 0.076 | +0.015 +- 0.025 | 3 |
| 2 | kreitner | nullcurves | +0.026 +- 0.021 | +0.026 +- 0.025 | +0.020 +- 0.023 | -0.000 +- 0.000 | +0.032 +- 0.037 | 3 |
| 5 | kreitner | nullcurves | +0.011 +- 0.015 | +0.013 +- 0.015 | +0.009 +- 0.011 | -0.002 +- 0.003 | +0.017 +- 0.017 | 3 |
| 10 | kreitner | nullcurves | -0.004 +- 0.009 | -0.004 +- 0.008 | -0.004 +- 0.004 | -0.007 +- 0.008 | +0.000 +- 0.000 | 3 |
| 20 | kreitner | nullcurves | -0.001 +- 0.001 | -0.001 +- 0.001 | -0.001 +- 0.000 | -0.003 +- 0.001 | +0.001 +- 0.000 | 3 |
| 1 | kverify | nullcurves | +0.041 +- 0.031 | +0.045 +- 0.044 | +0.035 +- 0.040 | +0.043 +- 0.076 | +0.015 +- 0.025 | 3 |
| 2 | kverify | nullcurves | +0.026 +- 0.021 | +0.026 +- 0.025 | +0.020 +- 0.023 | -0.000 +- 0.000 | +0.032 +- 0.037 | 3 |
| 5 | kverify | nullcurves | +0.011 +- 0.015 | +0.013 +- 0.015 | +0.009 +- 0.011 | -0.002 +- 0.003 | +0.017 +- 0.017 | 3 |
| 10 | kverify | nullcurves | -0.004 +- 0.009 | -0.004 +- 0.008 | -0.004 +- 0.004 | -0.007 +- 0.008 | +0.000 +- 0.000 | 3 |
| 20 | kverify | nullcurves | -0.001 +- 0.001 | -0.001 +- 0.001 | -0.001 +- 0.000 | -0.003 +- 0.001 | +0.001 +- 0.000 | 3 |

### ROSE-1 superficial complex (thick pixels plus centre lines; 9 test images)

| method | steps | seeds | Dice | clDice | cl-F1@3 | cl-prec@3 | cl-rec@3 | cl-F1@1 | predicted fraction | labelled fraction | n | time per run, s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| filter: adaptive threshold | - | - | 0.710 +- 0.045 | 0.606 +- 0.108 | 0.728 +- 0.079 | 0.930 +- 0.049 | 0.612 +- 0.127 | 0.564 +- 0.103 | 0.154 +- 0.011 | 0.185 +- 0.037 | 9 images | 37 |
| filter: multi-scale vesselness | - | - | 0.735 +- 0.048 | 0.614 +- 0.099 | 0.784 +- 0.053 | 0.917 +- 0.061 | 0.698 +- 0.112 | 0.605 +- 0.087 | 0.169 +- 0.028 | 0.185 +- 0.037 | 9 images | 94 |
| unet: all real training labels (25 images) | 1500 | 0 | 0.778 +- 0.052 | 0.660 +- 0.114 | 0.824 +- 0.062 | 0.917 +- 0.068 | 0.767 +- 0.138 | 0.645 +- 0.110 | 0.173 +- 0.012 | 0.185 +- 0.037 | 9 images | 599 |
| unet: NULL SET 'nullcurves' (no anatomy) only, no real label | 2000 | 0 | 0.536 +- 0.056 | 0.414 +- 0.099 | 0.554 +- 0.085 | 0.905 +- 0.064 | 0.411 +- 0.103 | 0.419 +- 0.100 | 0.086 +- 0.011 | 0.185 +- 0.037 | 9 images | 220 |
| unet: simulated set 'kreitner' only, no real label | 2000 | 0 | 0.671 +- 0.030 | 0.589 +- 0.062 | 0.838 +- 0.043 | 0.826 +- 0.124 | 0.872 +- 0.082 | 0.629 +- 0.075 | 0.216 +- 0.012 | 0.185 +- 0.037 | 9 images | 244 |
| unet: simulated set 'kverify' only, no real label | 2000 | 0 | 0.671 +- 0.030 | 0.589 +- 0.062 | 0.838 +- 0.043 | 0.826 +- 0.124 | 0.872 +- 0.082 | 0.629 +- 0.075 | 0.216 +- 0.012 | 0.185 +- 0.037 | 9 images | 6 |

Spread: standard deviation over the test images. A row with several seeds gives the mean over its seeds +- the standard deviation over the seeds, and in square brackets the mean standard deviation over the test images. Details of each row:

- filter: adaptive threshold: parameters {'sigma_pre': 1.0, 'sigma_win': 4.0}, cut 0.3, min size 40 px; joint search of parameters, cut and smallest component on 25 training images (score there 0.713).
- filter: multi-scale vesselness: parameters {'sigmas': [1.0, 2.0, 3.0], 'beta': 0.5, 'c_rel': 0.5}, cut 0.1, min size 20 px; joint search of parameters, cut and smallest component on 25 training images (score there 0.744).
- unet: all real training labels (25 images): 1500 steps, seed 0, threshold 0.5 from the validation part.
- unet: NULL SET 'nullcurves' (no anatomy) only, no real label: 2000 steps on 270 simulated images, seed 0, label policy thick_thin (simulated label fraction 0.193), threshold 0.45 from simulated validation images; device of the set is generic, of the test set optovue_rtvue_xr.
- unet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, seed 0, label policy thick_thin (simulated label fraction 0.227), threshold 0.5 from simulated validation images; slab of the set is inner_retina, of the test set svc.
- unet: simulated set 'kverify' only, no real label: 2000 steps on 450 simulated images, seed 0, label policy thick_thin (simulated label fraction 0.227), threshold 0.5 from simulated validation images; slab of the set is inner_retina, of the test set svc.
- "Best filter" below is the multi-scale vesselness: the filter whose search scored higher on its training images.
- A NULL SET holds no anatomy (random bright curves on noise, `code/make_null_set.py`): its row is what this test gives for nothing.

Differences on the same test images (a minus b; mean +- standard deviation of the per-image differences; in brackets the number of images on which a is better; a set with several seeds enters with its mean over the seeds):

| a | b | Dice | clDice |
|---|---|---|---|
| unet, earlier simulator only | best filter (multi-scale vesselness) | -0.063 +- 0.037 (0 of 9) | -0.025 +- 0.050 (3 of 9) |
| unet, earlier simulator only | unet, all real labels | -0.107 +- 0.035 (0 of 9) | -0.071 +- 0.062 (1 of 9) |
| unet, all real labels | best filter (multi-scale vesselness) | +0.044 +- 0.011 (9 of 9) | +0.046 +- 0.018 (9 of 9) |
| unet, null set 'nullcurves' only | best filter (multi-scale vesselness) | -0.199 +- 0.044 (0 of 9) | -0.200 +- 0.044 (0 of 9) |
| unet, earlier simulator only | unet, null set 'nullcurves' only | +0.135 +- 0.061 (9 of 9) | +0.175 +- 0.071 (9 of 9) |

Few labels (unet; spread: standard deviation over the draws of the k images; in brackets the mean spread over test images):

| method | steps | Dice | clDice | cl-F1@3 | cl-prec@3 | cl-rec@3 | cl-F1@1 | predicted fraction | draws | time per run, s |
|---|---|---|---|---|---|---|---|---|---|---|
| unet: 1 real image, from scratch | 500 | 0.754 +- 0.004 (0.047) | 0.644 +- 0.013 (0.109) | 0.820 +- 0.015 (0.058) | 0.907 +- 0.020 (0.076) | 0.770 +- 0.038 (0.134) | 0.634 +- 0.009 (0.109) | 0.172 +- 0.018 (0.010) | 3 | 26 |
| unet: 1 real image, after pre-training on 'kreitner' | 500 | 0.752 +- 0.006 (0.047) | 0.646 +- 0.010 (0.108) | 0.827 +- 0.016 (0.056) | 0.909 +- 0.021 (0.078) | 0.780 +- 0.040 (0.131) | 0.645 +- 0.008 (0.109) | 0.175 +- 0.017 (0.009) | 3 | 25 |
| unet: 2 real images, from scratch | 500 | 0.758 +- 0.003 (0.051) | 0.645 +- 0.005 (0.117) | 0.801 +- 0.007 (0.074) | 0.931 +- 0.004 (0.062) | 0.721 +- 0.013 (0.143) | 0.619 +- 0.006 (0.115) | 0.165 +- 0.002 (0.011) | 3 | 22 |
| unet: 2 real images, after pre-training on 'kreitner' | 500 | 0.756 +- 0.001 (0.051) | 0.648 +- 0.005 (0.117) | 0.808 +- 0.006 (0.073) | 0.934 +- 0.006 (0.061) | 0.730 +- 0.014 (0.142) | 0.630 +- 0.006 (0.116) | 0.169 +- 0.005 (0.009) | 3 | 23 |
| unet: 5 real images, from scratch | 600 | 0.762 +- 0.002 (0.048) | 0.655 +- 0.007 (0.107) | 0.831 +- 0.004 (0.053) | 0.906 +- 0.006 (0.079) | 0.787 +- 0.012 (0.131) | 0.645 +- 0.004 (0.105) | 0.180 +- 0.007 (0.012) | 3 | 31 |
| unet: 5 real images, after pre-training on 'kreitner' | 600 | 0.759 +- 0.002 (0.047) | 0.656 +- 0.005 (0.108) | 0.833 +- 0.003 (0.056) | 0.913 +- 0.006 (0.077) | 0.785 +- 0.009 (0.131) | 0.649 +- 0.003 (0.109) | 0.181 +- 0.007 (0.011) | 3 | 37 |
| unet: 10 real images, from scratch | 800 | 0.765 +- 0.003 (0.050) | 0.655 +- 0.005 (0.114) | 0.819 +- 0.005 (0.066) | 0.917 +- 0.009 (0.071) | 0.760 +- 0.015 (0.142) | 0.638 +- 0.005 (0.113) | 0.175 +- 0.009 (0.010) | 3 | 44 |
| unet: 10 real images, after pre-training on 'kreitner' | 800 | 0.761 +- 0.002 (0.049) | 0.656 +- 0.005 (0.113) | 0.823 +- 0.006 (0.063) | 0.922 +- 0.009 (0.070) | 0.763 +- 0.017 (0.137) | 0.643 +- 0.004 (0.114) | 0.177 +- 0.009 (0.010) | 3 | 38 |
| unet: 20 real images, from scratch | 1000 | 0.769 +- 0.001 (0.051) | 0.657 +- 0.000 (0.113) | 0.824 +- 0.001 (0.063) | 0.916 +- 0.001 (0.070) | 0.769 +- 0.000 (0.140) | 0.644 +- 0.000 (0.110) | 0.176 +- 0.002 (0.012) | 3 | 51 |
| unet: 20 real images, after pre-training on 'kreitner' | 1000 | 0.763 +- 0.001 (0.049) | 0.657 +- 0.000 (0.111) | 0.828 +- 0.003 (0.060) | 0.918 +- 0.003 (0.072) | 0.773 +- 0.007 (0.134) | 0.646 +- 0.002 (0.111) | 0.179 +- 0.002 (0.011) | 3 | 54 |

Pre-trained minus from scratch on the same draws (mean +- sd over draws):

| k | pre-training | Dice | clDice | cl-F1@3 | cl-rec@3 | cl-prec@3 | draws |
|---|---|---|---|---|---|---|---|
| 1 | kreitner | -0.002 +- 0.002 | +0.002 +- 0.002 | +0.007 +- 0.001 | +0.010 +- 0.002 | +0.003 +- 0.001 | 3 |
| 2 | kreitner | -0.002 +- 0.004 | +0.003 +- 0.002 | +0.007 +- 0.009 | +0.009 +- 0.020 | +0.003 +- 0.010 | 3 |
| 5 | kreitner | -0.003 +- 0.002 | +0.001 +- 0.002 | +0.002 +- 0.001 | -0.003 +- 0.002 | +0.008 +- 0.001 | 3 |
| 10 | kreitner | -0.004 +- 0.001 | +0.000 +- 0.000 | +0.004 +- 0.001 | +0.002 +- 0.003 | +0.005 +- 0.001 | 3 |
| 20 | kreitner | -0.006 +- 0.002 | +0.000 +- 0.000 | +0.004 +- 0.003 | +0.004 +- 0.007 | +0.003 +- 0.003 | 3 |

### ROSE-1 deep complex (centre lines around the avascular zone only; 9 test images)

| method | steps | seeds | cl-F1@3 | cl-rec@3 | cl-prec@3 | cl-prec@3 in zone | cl-F1@3 in zone | cl-rec@1 | ROSE-code Dice (3 x 3) | Dice | clDice | predicted fraction in zone | predicted fraction | labelled fraction | n | time per run, s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| filter: adaptive threshold | - | - | 0.364 +- 0.113 | 0.442 +- 0.150 | 0.328 +- 0.117 | 0.938 +- 0.059 | 0.588 +- 0.141 | 0.342 +- 0.136 | 0.326 +- 0.100 | 0.242 +- 0.080 | 0.296 +- 0.099 | 0.080 +- 0.025 | 0.025 +- 0.008 | 0.033 +- 0.018 | 9 images | 367 |
| filter: multi-scale vesselness | - | - | 0.378 +- 0.108 | 0.361 +- 0.145 | 0.445 +- 0.172 | 0.950 +- 0.052 | 0.508 +- 0.151 | 0.289 +- 0.125 | 0.353 +- 0.088 | 0.190 +- 0.063 | 0.265 +- 0.083 | 0.046 +- 0.023 | 0.012 +- 0.009 | 0.033 +- 0.018 | 9 images | 732 |
| unet: all real training labels (25 images) | 1500 | 0 | 0.627 +- 0.104 | 0.920 +- 0.094 | 0.493 +- 0.135 | 0.851 +- 0.098 | 0.879 +- 0.071 | 0.771 +- 0.128 | 0.465 +- 0.113 | 0.501 +- 0.100 | 0.548 +- 0.107 | 0.359 +- 0.043 | 0.063 +- 0.017 | 0.033 +- 0.018 | 9 images | 211 |
| unet: NULL SET 'nullcurves' (no anatomy) only, no real label | 2000 | 0 | 0.181 +- 0.078 | 0.888 +- 0.040 | 0.103 +- 0.050 | 0.863 +- 0.097 | 0.872 +- 0.055 | 0.675 +- 0.073 | 0.128 +- 0.060 | 0.145 +- 0.065 | 0.156 +- 0.070 | 0.269 +- 0.037 | 0.241 +- 0.017 | 0.033 +- 0.018 | 9 images | 222 |
| unet: simulated set 'kreitner' only, no real label | 2000 | 0 | 0.155 +- 0.071 | 0.943 +- 0.050 | 0.086 +- 0.043 | 0.859 +- 0.092 | 0.896 +- 0.057 | 0.755 +- 0.080 | 0.100 +- 0.051 | 0.121 +- 0.059 | 0.131 +- 0.062 | 0.397 +- 0.053 | 0.419 +- 0.007 | 0.033 +- 0.018 | 9 images | 263 |
| unet: simulated set 'kverify' only, no real label | 2000 | 0 | 0.155 +- 0.071 | 0.943 +- 0.050 | 0.086 +- 0.043 | 0.859 +- 0.092 | 0.896 +- 0.057 | 0.755 +- 0.080 | 0.100 +- 0.051 | 0.121 +- 0.059 | 0.131 +- 0.062 | 0.397 +- 0.053 | 0.419 +- 0.007 | 0.033 +- 0.018 | 9 images | 20 |
| unet: all real training labels, 3,000 steps instead of 1,500 (extra run) | 3000 | 0 | 0.744 +- 0.100 | 0.852 +- 0.128 | 0.695 +- 0.170 | 0.893 +- 0.083 | 0.864 +- 0.079 | 0.694 +- 0.146 | 0.639 +- 0.113 | 0.580 +- 0.091 | 0.648 +- 0.111 | 0.223 +- 0.034 | 0.029 +- 0.007 | 0.033 +- 0.018 | 9 images | 131 |
| unet: all real training labels after pre-training on 'kreitner', 1,500 steps (extra run) | 1500 | 0 | 0.752 +- 0.087 | 0.763 +- 0.173 | 0.783 +- 0.134 | 0.913 +- 0.063 | 0.820 +- 0.110 | 0.621 +- 0.183 | 0.674 +- 0.080 | 0.552 +- 0.110 | 0.634 +- 0.114 | 0.173 +- 0.049 | 0.021 +- 0.008 | 0.033 +- 0.018 | 9 images | 64 |

Spread: standard deviation over the test images. A row with several seeds gives the mean over its seeds +- the standard deviation over the seeds, and in square brackets the mean standard deviation over the test images. Details of each row:

- filter: adaptive threshold: parameters {'sigma_pre': 1.0, 'sigma_win': 2.0}, cut 0.3, min size 40 px; joint search of parameters, cut and smallest component on 10 training images (score there 0.363).
- filter: multi-scale vesselness: parameters {'sigmas': [1.0], 'beta': 1.0, 'c_rel': 0.5}, cut 0.2, min size 40 px; joint search of parameters, cut and smallest component on 10 training images (score there 0.380).
- unet: all real training labels (25 images): 1500 steps, seed 0, threshold 0.7 from the validation part.
- unet: NULL SET 'nullcurves' (no anatomy) only, no real label: 2000 steps on 270 simulated images, seed 0, label policy thin (simulated label fraction 0.288), threshold 0.5 from simulated validation images; device of the set is generic, of the test set optovue_rtvue_xr; slab of the set is svc, of the test set dvc.
- unet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, seed 0, label policy thin (simulated label fraction 0.382), threshold 0.5 from simulated validation images; slab of the set is inner_retina, of the test set dvc.
- unet: simulated set 'kverify' only, no real label: 2000 steps on 450 simulated images, seed 0, label policy thin (simulated label fraction 0.382), threshold 0.5 from simulated validation images; slab of the set is inner_retina, of the test set dvc.
- unet: all real training labels, 3,000 steps instead of 1,500 (extra run): 3000 steps, seed 0, threshold 0.95 from the validation part.
- unet: all real training labels after pre-training on 'kreitner', 1,500 steps (extra run): 1500 steps, seed 0, threshold 0.95 from the validation part.
- "Best filter" below is the multi-scale vesselness: the filter whose search scored higher on its training images.
- A NULL SET holds no anatomy (random bright curves on noise, `code/make_null_set.py`): its row is what this test gives for nothing.
- Rows marked "extra run" were not planned: they were made after the planned row above them had been seen, and they are not used in the summary, the differences or the few-label comparison.

Differences on the same test images (a minus b; mean +- standard deviation of the per-image differences; in brackets the number of images on which a is better; a set with several seeds enters with its mean over the seeds):

| a | b | cl-F1@3 | clDice |
|---|---|---|---|
| unet, earlier simulator only | best filter (multi-scale vesselness) | -0.223 +- 0.087 (0 of 9) | -0.134 +- 0.065 (0 of 9) |
| unet, earlier simulator only | unet, all real labels | -0.471 +- 0.064 (0 of 9) | -0.417 +- 0.066 (0 of 9) |
| unet, all real labels | best filter (multi-scale vesselness) | +0.248 +- 0.108 (9 of 9) | +0.283 +- 0.085 (9 of 9) |
| unet, null set 'nullcurves' only | best filter (multi-scale vesselness) | -0.197 +- 0.091 (0 of 9) | -0.108 +- 0.066 (1 of 9) |
| unet, earlier simulator only | unet, null set 'nullcurves' only | -0.026 +- 0.018 (1 of 9) | -0.026 +- 0.019 (1 of 9) |

Few labels (unet; spread: standard deviation over the draws of the k images; in brackets the mean spread over test images):

| method | steps | cl-F1@3 | cl-rec@3 | cl-prec@3 | cl-prec@3 in zone | cl-F1@3 in zone | cl-rec@1 | ROSE-code Dice (3 x 3) | Dice | clDice | predicted fraction in zone | predicted fraction | draws | time per run, s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| unet: 1 real image, from scratch | 500 | 0.521 +- 0.166 (0.107) | 0.824 +- 0.102 (0.126) | 0.431 +- 0.197 (0.121) | 0.864 +- 0.008 (0.093) | 0.834 +- 0.053 (0.092) | 0.645 +- 0.079 (0.136) | 0.402 +- 0.142 (0.102) | 0.412 +- 0.119 (0.096) | 0.447 +- 0.151 (0.106) | 0.307 +- 0.053 (0.057) | 0.080 +- 0.057 (0.025) | 3 | 23 |
| unet: 1 real image, after pre-training on 'kreitner' | 500 | 0.682 +- 0.017 (0.117) | 0.643 +- 0.040 (0.189) | 0.786 +- 0.024 (0.131) | 0.922 +- 0.023 (0.057) | 0.742 +- 0.029 (0.139) | 0.520 +- 0.037 (0.189) | 0.631 +- 0.003 (0.085) | 0.493 +- 0.043 (0.127) | 0.573 +- 0.034 (0.132) | 0.153 +- 0.029 (0.059) | 0.019 +- 0.004 (0.010) | 3 | 26 |
| unet: 2 real images, from scratch | 500 | 0.347 +- 0.220 (0.091) | 0.819 +- 0.120 (0.115) | 0.272 +- 0.249 (0.084) | 0.892 +- 0.019 (0.077) | 0.843 +- 0.063 (0.084) | 0.606 +- 0.089 (0.134) | 0.283 +- 0.194 (0.079) | 0.276 +- 0.167 (0.077) | 0.299 +- 0.198 (0.084) | 0.231 +- 0.096 (0.045) | 0.124 +- 0.104 (0.029) | 3 | 22 |
| unet: 2 real images, after pre-training on 'kreitner' | 500 | 0.654 +- 0.014 (0.128) | 0.641 +- 0.076 (0.194) | 0.745 +- 0.065 (0.158) | 0.935 +- 0.018 (0.049) | 0.742 +- 0.048 (0.149) | 0.512 +- 0.071 (0.183) | 0.604 +- 0.014 (0.103) | 0.459 +- 0.058 (0.130) | 0.539 +- 0.040 (0.140) | 0.143 +- 0.054 (0.057) | 0.020 +- 0.009 (0.011) | 3 | 20 |
| unet: 5 real images, from scratch | 600 | 0.456 +- 0.231 (0.093) | 0.842 +- 0.077 (0.101) | 0.366 +- 0.244 (0.103) | 0.880 +- 0.012 (0.079) | 0.854 +- 0.043 (0.071) | 0.620 +- 0.036 (0.123) | 0.360 +- 0.193 (0.091) | 0.369 +- 0.181 (0.083) | 0.386 +- 0.196 (0.092) | 0.281 +- 0.086 (0.053) | 0.097 +- 0.074 (0.020) | 3 | 27 |
| unet: 5 real images, after pre-training on 'kreitner' | 600 | 0.695 +- 0.025 (0.104) | 0.664 +- 0.073 (0.179) | 0.793 +- 0.059 (0.132) | 0.941 +- 0.006 (0.044) | 0.764 +- 0.051 (0.127) | 0.531 +- 0.064 (0.181) | 0.642 +- 0.010 (0.087) | 0.466 +- 0.054 (0.121) | 0.561 +- 0.039 (0.127) | 0.130 +- 0.030 (0.047) | 0.016 +- 0.005 (0.009) | 3 | 24 |
| unet: 10 real images, from scratch | 800 | 0.400 +- 0.221 (0.095) | 0.856 +- 0.168 (0.085) | 0.338 +- 0.300 (0.086) | 0.876 +- 0.048 (0.074) | 0.850 +- 0.078 (0.079) | 0.658 +- 0.170 (0.112) | 0.328 +- 0.217 (0.085) | 0.290 +- 0.106 (0.090) | 0.315 +- 0.153 (0.100) | 0.288 +- 0.164 (0.046) | 0.134 +- 0.108 (0.049) | 3 | 32 |
| unet: 10 real images, after pre-training on 'kreitner' | 800 | 0.699 +- 0.008 (0.102) | 0.679 +- 0.024 (0.200) | 0.784 +- 0.026 (0.130) | 0.927 +- 0.009 (0.052) | 0.768 +- 0.019 (0.138) | 0.550 +- 0.019 (0.204) | 0.633 +- 0.007 (0.074) | 0.503 +- 0.037 (0.132) | 0.582 +- 0.025 (0.128) | 0.163 +- 0.033 (0.068) | 0.021 +- 0.004 (0.012) | 3 | 34 |
| unet: 20 real images, from scratch | 1000 | 0.447 +- 0.168 (0.099) | 0.923 +- 0.053 (0.065) | 0.323 +- 0.178 (0.095) | 0.856 +- 0.021 (0.085) | 0.884 +- 0.015 (0.060) | 0.726 +- 0.056 (0.099) | 0.346 +- 0.164 (0.091) | 0.369 +- 0.134 (0.092) | 0.374 +- 0.145 (0.099) | 0.364 +- 0.084 (0.048) | 0.114 +- 0.065 (0.029) | 3 | 54 |
| unet: 20 real images, after pre-training on 'kreitner' | 1000 | 0.711 +- 0.008 (0.110) | 0.691 +- 0.026 (0.202) | 0.789 +- 0.032 (0.120) | 0.910 +- 0.011 (0.061) | 0.770 +- 0.014 (0.139) | 0.560 +- 0.029 (0.202) | 0.640 +- 0.011 (0.080) | 0.522 +- 0.041 (0.128) | 0.602 +- 0.031 (0.130) | 0.176 +- 0.039 (0.066) | 0.021 +- 0.005 (0.011) | 3 | 49 |

Pre-trained minus from scratch on the same draws (mean +- sd over draws):

| k | pre-training | Dice | clDice | cl-F1@3 | cl-rec@3 | cl-prec@3 | draws |
|---|---|---|---|---|---|---|---|
| 1 | kreitner | +0.081 +- 0.133 | +0.126 +- 0.156 | +0.161 +- 0.163 | -0.182 +- 0.085 | +0.355 +- 0.177 | 3 |
| 2 | kreitner | +0.182 +- 0.212 | +0.240 +- 0.225 | +0.308 +- 0.228 | -0.178 +- 0.047 | +0.473 +- 0.188 | 3 |
| 5 | kreitner | +0.098 +- 0.208 | +0.175 +- 0.213 | +0.239 +- 0.238 | -0.178 +- 0.029 | +0.427 +- 0.187 | 3 |
| 10 | kreitner | +0.213 +- 0.128 | +0.268 +- 0.164 | +0.298 +- 0.229 | -0.177 +- 0.144 | +0.446 +- 0.275 | 3 |
| 20 | kreitner | +0.154 +- 0.122 | +0.228 +- 0.128 | +0.264 +- 0.161 | -0.232 +- 0.066 | +0.466 +- 0.181 | 3 |

## OCTA-500 (kept apart: provisional copy of the data)

### OCTA-500 3 mm (large vessels as strokes; 50 official test eyes; provisional copy)

| method | steps | seeds | Dice | clDice | cl-F1@3 | cl-prec@3 | cl-rec@3 | cl-F1@1 | predicted fraction | labelled fraction | n | time per run, s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| filter: adaptive threshold | - | - | 0.813 +- 0.030 | 0.829 +- 0.031 | 0.896 +- 0.025 | 0.920 +- 0.043 | 0.875 +- 0.038 | 0.843 +- 0.029 | 0.067 +- 0.008 | 0.068 +- 0.010 | 50 images | 37 |
| filter: multi-scale vesselness | - | - | 0.811 +- 0.027 | 0.844 +- 0.032 | 0.904 +- 0.026 | 0.910 +- 0.056 | 0.900 +- 0.035 | 0.864 +- 0.030 | 0.064 +- 0.008 | 0.068 +- 0.010 | 50 images | 96 |
| frnet: all real training labels (140 images) | 2000 | 0 | 0.909 +- 0.022 | 0.929 +- 0.024 | 0.962 +- 0.018 | 0.977 +- 0.016 | 0.948 +- 0.027 | 0.943 +- 0.022 | 0.064 +- 0.010 | 0.068 +- 0.010 | 50 images | 1451 |
| unet: all real training labels (140 images) | 2000 | 0 | 0.906 +- 0.022 | 0.927 +- 0.024 | 0.961 +- 0.019 | 0.974 +- 0.017 | 0.948 +- 0.028 | 0.941 +- 0.022 | 0.064 +- 0.010 | 0.068 +- 0.010 | 50 images | 273 |
| unet: NULL SET 'nullcurves' (no anatomy) only, no real label | 2000 | 0 | 0.613 +- 0.063 | 0.610 +- 0.074 | 0.658 +- 0.069 | 0.925 +- 0.048 | 0.514 +- 0.078 | 0.621 +- 0.073 | 0.033 +- 0.007 | 0.068 +- 0.010 | 50 images | 210 |
| frnet: simulated set 'kreitner' only, no real label | 2000 | 0 | 0.795 +- 0.025 | 0.868 +- 0.029 | 0.911 +- 0.024 | 0.949 +- 0.033 | 0.877 +- 0.034 | 0.879 +- 0.028 | 0.082 +- 0.014 | 0.068 +- 0.010 | 50 images | 1287 |
| unet: simulated set 'kreitner' only, no real label | 2000 | 0 | 0.785 +- 0.025 | 0.862 +- 0.030 | 0.905 +- 0.024 | 0.940 +- 0.036 | 0.874 +- 0.035 | 0.871 +- 0.029 | 0.083 +- 0.014 | 0.068 +- 0.010 | 50 images | 227 |
| unet: simulated set 'kreitnerstroke' only, no real label | 2000 | 0 | 0.830 +- 0.023 | 0.870 +- 0.030 | 0.910 +- 0.026 | 0.936 +- 0.039 | 0.886 +- 0.032 | 0.881 +- 0.028 | 0.061 +- 0.007 | 0.068 +- 0.010 | 50 images | 168 |
| unet: simulated set 'kverify' only, no real label | 2000 | 0 | 0.785 +- 0.025 | 0.862 +- 0.030 | 0.905 +- 0.024 | 0.940 +- 0.036 | 0.874 +- 0.035 | 0.871 +- 0.029 | 0.083 +- 0.014 | 0.068 +- 0.010 | 50 images | 10 |

Spread: standard deviation over the test images. A row with several seeds gives the mean over its seeds +- the standard deviation over the seeds, and in square brackets the mean standard deviation over the test images. Details of each row:

- filter: adaptive threshold: parameters {'sigma_pre': 0.5, 'sigma_win': 8.0}, cut 0.9, min size 40 px; joint search of parameters, cut and smallest component on 30 training images (score there 0.814).
- filter: multi-scale vesselness: parameters {'sigmas': [1.0, 2.0, 3.0], 'beta': 1.0, 'c_rel': 0.5}, cut 0.3, min size 20 px; joint search of parameters, cut and smallest component on 30 training images (score there 0.810).
- frnet: all real training labels (140 images): 2000 steps, seed 0, threshold 0.45 from the validation part.
- unet: all real training labels (140 images): 2000 steps, seed 0, threshold 0.3 from the validation part.
- unet: NULL SET 'nullcurves' (no anatomy) only, no real label: 2000 steps on 270 simulated images, seed 0, label policy large (simulated label fraction 0.067), threshold 0.45 from simulated validation images; device of the set is generic, of the test set optovue_rtvue_xr; slab of the set is svc, of the test set inner_retina.
- frnet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, seed 0, label policy large (simulated label fraction 0.091), threshold 0.55 from simulated validation images.
- unet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, seed 0, label policy large (simulated label fraction 0.091), threshold 0.55 from simulated validation images.
- unet: simulated set 'kreitnerstroke' only, no real label: 2000 steps on 450 simulated images, seed 0, label policy large (simulated label fraction 0.067), threshold 0.5 from simulated validation images.
- unet: simulated set 'kverify' only, no real label: 2000 steps on 450 simulated images, seed 0, label policy large (simulated label fraction 0.091), threshold 0.55 from simulated validation images.
- "Best filter" below is the adaptive threshold: the filter whose search scored higher on its training images.
- A NULL SET holds no anatomy (random bright curves on noise, `code/make_null_set.py`): its row is what this test gives for nothing.

Differences on the same test images (a minus b; mean +- standard deviation of the per-image differences; in brackets the number of images on which a is better; a set with several seeds enters with its mean over the seeds):

| a | b | Dice | clDice |
|---|---|---|---|
| unet, earlier simulator only | best filter (adaptive threshold) | -0.029 +- 0.022 (8 of 50) | +0.033 +- 0.020 (46 of 50) |
| unet, earlier simulator only | unet, all real labels | -0.122 +- 0.017 (0 of 50) | -0.066 +- 0.020 (0 of 50) |
| unet, all real labels | best filter (adaptive threshold) | +0.093 +- 0.017 (50 of 50) | +0.099 +- 0.020 (50 of 50) |
| frnet, earlier simulator only | best filter (adaptive threshold) | -0.018 +- 0.021 (9 of 50) | +0.040 +- 0.019 (49 of 50) |
| frnet, earlier simulator only | frnet, all real labels | -0.115 +- 0.015 (0 of 50) | -0.061 +- 0.019 (0 of 50) |
| frnet, all real labels | best filter (adaptive threshold) | +0.096 +- 0.017 (50 of 50) | +0.101 +- 0.020 (50 of 50) |
| unet, null set 'nullcurves' only | best filter (adaptive threshold) | -0.201 +- 0.062 (0 of 50) | -0.219 +- 0.071 (0 of 50) |
| unet, earlier simulator only | unet, null set 'nullcurves' only | +0.172 +- 0.062 (50 of 50) | +0.252 +- 0.061 (50 of 50) |

Few labels (unet; spread: standard deviation over the draws of the k images; in brackets the mean spread over test images):

| method | steps | Dice | clDice | cl-F1@3 | cl-prec@3 | cl-rec@3 | cl-F1@1 | predicted fraction | draws | time per run, s |
|---|---|---|---|---|---|---|---|---|---|---|
| unet: 1 real image, from scratch | 500 | 0.872 +- 0.010 (0.029) | 0.894 +- 0.013 (0.033) | 0.937 +- 0.009 (0.029) | 0.933 +- 0.034 (0.049) | 0.945 +- 0.039 (0.022) | 0.909 +- 0.014 (0.032) | 0.068 +- 0.004 (0.007) | 3 | 31 |
| unet: 1 real image, after pre-training on 'kreitner' | 500 | 0.886 +- 0.004 (0.025) | 0.909 +- 0.006 (0.030) | 0.948 +- 0.006 (0.025) | 0.938 +- 0.027 (0.041) | 0.961 +- 0.017 (0.018) | 0.924 +- 0.005 (0.028) | 0.070 +- 0.003 (0.010) | 3 | 36 |
| unet: 2 real images, from scratch | 500 | 0.878 +- 0.008 (0.021) | 0.901 +- 0.007 (0.024) | 0.943 +- 0.003 (0.020) | 0.973 +- 0.003 (0.027) | 0.916 +- 0.006 (0.029) | 0.914 +- 0.006 (0.023) | 0.064 +- 0.002 (0.007) | 3 | 35 |
| unet: 2 real images, after pre-training on 'kreitner' | 500 | 0.887 +- 0.003 (0.023) | 0.909 +- 0.005 (0.024) | 0.949 +- 0.006 (0.019) | 0.965 +- 0.003 (0.027) | 0.934 +- 0.012 (0.025) | 0.923 +- 0.006 (0.023) | 0.068 +- 0.002 (0.010) | 3 | 36 |
| unet: 5 real images, from scratch | 600 | 0.880 +- 0.006 (0.025) | 0.900 +- 0.006 (0.027) | 0.940 +- 0.005 (0.023) | 0.966 +- 0.013 (0.038) | 0.918 +- 0.004 (0.028) | 0.913 +- 0.006 (0.027) | 0.064 +- 0.002 (0.008) | 3 | 40 |
| unet: 5 real images, after pre-training on 'kreitner' | 600 | 0.889 +- 0.001 (0.024) | 0.910 +- 0.001 (0.026) | 0.949 +- 0.001 (0.022) | 0.956 +- 0.006 (0.035) | 0.944 +- 0.005 (0.023) | 0.924 +- 0.001 (0.025) | 0.068 +- 0.002 (0.010) | 3 | 39 |
| unet: 10 real images, from scratch | 800 | 0.889 +- 0.006 (0.022) | 0.911 +- 0.005 (0.025) | 0.949 +- 0.006 (0.021) | 0.972 +- 0.002 (0.029) | 0.928 +- 0.012 (0.028) | 0.924 +- 0.006 (0.025) | 0.064 +- 0.001 (0.008) | 3 | 53 |
| unet: 10 real images, after pre-training on 'kreitner' | 800 | 0.893 +- 0.001 (0.023) | 0.917 +- 0.001 (0.025) | 0.955 +- 0.002 (0.020) | 0.958 +- 0.003 (0.029) | 0.953 +- 0.001 (0.022) | 0.931 +- 0.002 (0.024) | 0.069 +- 0.001 (0.011) | 3 | 49 |
| unet: 20 real images, from scratch | 1000 | 0.894 +- 0.003 (0.022) | 0.915 +- 0.003 (0.024) | 0.952 +- 0.001 (0.020) | 0.974 +- 0.002 (0.025) | 0.932 +- 0.003 (0.027) | 0.929 +- 0.003 (0.023) | 0.063 +- 0.001 (0.008) | 3 | 61 |
| unet: 20 real images, after pre-training on 'kreitner' | 1000 | 0.896 +- 0.001 (0.022) | 0.918 +- 0.000 (0.024) | 0.956 +- 0.001 (0.019) | 0.965 +- 0.000 (0.024) | 0.948 +- 0.001 (0.023) | 0.932 +- 0.001 (0.023) | 0.067 +- 0.001 (0.011) | 3 | 56 |

Pre-trained minus from scratch on the same draws (mean +- sd over draws):

| k | pre-training | Dice | clDice | cl-F1@3 | cl-rec@3 | cl-prec@3 | draws |
|---|---|---|---|---|---|---|---|
| 1 | kreitner | +0.014 +- 0.010 | +0.015 +- 0.015 | +0.011 +- 0.011 | +0.017 +- 0.024 | +0.005 +- 0.007 | 3 |
| 2 | kreitner | +0.009 +- 0.009 | +0.008 +- 0.011 | +0.006 +- 0.006 | +0.018 +- 0.011 | -0.008 +- 0.002 | 3 |
| 5 | kreitner | +0.010 +- 0.006 | +0.009 +- 0.005 | +0.009 +- 0.004 | +0.026 +- 0.004 | -0.010 +- 0.011 | 3 |
| 10 | kreitner | +0.004 +- 0.007 | +0.006 +- 0.006 | +0.006 +- 0.007 | +0.024 +- 0.013 | -0.014 +- 0.002 | 3 |
| 20 | kreitner | +0.002 +- 0.004 | +0.002 +- 0.003 | +0.004 +- 0.001 | +0.015 +- 0.004 | -0.009 +- 0.002 | 3 |

## Time

| stage / network | runs | training or parameter search, s | scoring, s |
|---|---|---|---|
| few_labels/unet | 150 | 5217 | 311 |
| filter | 8 | 1370 | 6 |
| simulated/frnet | 2 | 1745 | 80 |
| simulated/unet | 14 | 1893 | 115 |
| supervised/frnet | 2 | 1692 | 43 |
| supervised/unet | 6 | 1449 | 15 |

Sum of training, search and scoring time over these runs: 232 min; wall-clock time of the queue: 241 min.

## Not run

- sup__rose1_svc__frnet__s0
- sim__kreitner__rose1_svc__frnet__s0
- sup__rose1_dvc__frnet__s0
- sim__kreitner__rose1_dvc__frnet__s0
