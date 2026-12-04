# Baselines for the test of simulated OCTA images

Written 2026-12-03 02:28:25 by `code/report.py` from the run records in `runs/`. How the numbers were made and how
to read them: `protocol.md`. Every value is a mean +- a standard deviation; over what, each table says.
cl-F1@3, cl-prec@3 and cl-rec@3 are the detection of centre lines with a tolerance of three pixels in both
directions. The predicted fraction is to be read against the labelled fraction of the same row.

## Summary

Primary score of each kind of method (mean +- standard deviation over the test images), with clDice.

| test set | primary score | best filter | U-Net, all real labels | U-Net, earlier simulator only | full-resolution net, all real labels | full-resolution net, earlier simulator only |
|---|---|---|---|---|---|---|
| giarratano | Dice | 0.868 +- 0.017; clDice 0.894 (multi-scale vesselness) | 0.899 +- 0.011; clDice 0.925 | 0.846 +- 0.011; clDice 0.879 | 0.904 +- 0.010; clDice 0.930 | 0.848 +- 0.010; clDice 0.880 |
| rose1_svc | Dice | 0.723 +- 0.046; clDice 0.622 (multi-scale vesselness) | 0.778 +- 0.052; clDice 0.660 | 0.671 +- 0.030; clDice 0.589 | not run | not run |
| rose1_dvc | cl-F1@3 | 0.291 +- 0.098; clDice 0.178 (multi-scale vesselness) | 0.627 +- 0.104; clDice 0.548 | 0.155 +- 0.071; clDice 0.131 | not run | not run |

Few labels (U-Net; mean +- standard deviation over the draws):

| test set | k | from scratch | after pre-training on the earlier simulator | difference on the same draws |
|---|---|---|---|---|
| giarratano | 1 | 0.794 +- 0.077 (3 draws) | 0.843 +- 0.043 (3 draws) | +0.049 +- 0.034 |
| giarratano | 2 | 0.823 +- 0.009 (3 draws) | 0.860 +- 0.024 (3 draws) | +0.038 +- 0.028 |
| giarratano | 5 | 0.854 +- 0.027 (3 draws) | 0.876 +- 0.013 (3 draws) | +0.022 +- 0.029 |
| giarratano | 10 | 0.887 +- 0.008 (3 draws) | 0.883 +- 0.009 (3 draws) | -0.004 +- 0.007 |
| giarratano | 20 | 0.894 +- 0.001 (3 draws) | 0.890 +- 0.001 (3 draws) | -0.004 +- 0.002 |
| rose1_svc | 1 | 0.754 +- 0.004 (3 draws) | 0.752 +- 0.006 (3 draws) | -0.002 +- 0.002 |
| rose1_svc | 2 | 0.758 +- 0.003 (3 draws) | 0.756 +- 0.001 (3 draws) | -0.002 +- 0.004 |
| rose1_svc | 5 | 0.762 +- 0.002 (3 draws) | 0.759 +- 0.002 (3 draws) | -0.003 +- 0.002 |
| rose1_svc | 10 | 0.765 +- 0.003 (3 draws) | 0.761 +- 0.002 (3 draws) | -0.004 +- 0.001 |
| rose1_svc | 20 | 0.769 +- 0.001 (3 draws) | 0.763 +- 0.001 (3 draws) | -0.006 +- 0.002 |
| rose1_dvc | 1 | 0.521 +- 0.166 (3 draws) | 0.682 +- 0.017 (3 draws) | +0.161 +- 0.163 |
| rose1_dvc | 2 | 0.347 +- 0.220 (3 draws) | 0.654 +- 0.014 (3 draws) | +0.308 +- 0.228 |
| rose1_dvc | 5 | 0.456 +- 0.231 (3 draws) | 0.695 +- 0.025 (3 draws) | +0.239 +- 0.238 |
| rose1_dvc | 10 | 0.400 +- 0.221 (3 draws) | 0.699 +- 0.008 (3 draws) | +0.298 +- 0.229 |
| rose1_dvc | 20 | 0.447 +- 0.168 (3 draws) | 0.711 +- 0.008 (3 draws) | +0.264 +- 0.161 |

OCTA-500 (kept apart):

| test set | primary score | best filter | U-Net, all real labels | U-Net, earlier simulator only | full-resolution net, all real labels | full-resolution net, earlier simulator only |
|---|---|---|---|---|---|---|
| octa500_3m | Dice | 0.800 +- 0.037; clDice 0.820 (adaptive threshold) | 0.906 +- 0.022; clDice 0.927 | 0.785 +- 0.025; clDice 0.862 | 0.909 +- 0.022; clDice 0.929 | 0.795 +- 0.025; clDice 0.868 |

Few labels (U-Net; mean +- standard deviation over the draws):

| test set | k | from scratch | after pre-training on the earlier simulator | difference on the same draws |
|---|---|---|---|---|
| octa500_3m | 1 | 0.872 +- 0.010 (3 draws) | 0.886 +- 0.004 (3 draws) | +0.014 +- 0.010 |
| octa500_3m | 2 | 0.878 +- 0.008 (3 draws) | 0.887 +- 0.003 (3 draws) | +0.009 +- 0.009 |
| octa500_3m | 5 | 0.880 +- 0.006 (3 draws) | 0.889 +- 0.001 (3 draws) | +0.010 +- 0.006 |
| octa500_3m | 10 | 0.889 +- 0.006 (3 draws) | 0.893 +- 0.001 (3 draws) | +0.004 +- 0.007 |
| octa500_3m | 20 | 0.894 +- 0.003 (3 draws) | 0.896 +- 0.001 (3 draws) | +0.002 +- 0.004 |

## Main tables

### Giarratano (every visible vessel; 25 test regions of 91 x 91 px; Optovue superficial slab)

| method | Dice | clDice | cl-F1@3 | cl-prec@3 | cl-rec@3 | cl-F1@1 | predicted fraction | labelled fraction | n | time, s |
|---|---|---|---|---|---|---|---|---|---|---|
| filter: adaptive threshold | 0.840 +- 0.051 | 0.873 +- 0.040 | 0.983 +- 0.018 | 0.975 +- 0.038 | 0.992 +- 0.006 | 0.912 +- 0.027 | 0.433 +- 0.055 | 0.389 +- 0.113 | 25 images | 2 |
| filter: multi-scale vesselness | 0.868 +- 0.017 | 0.894 +- 0.017 | 0.991 +- 0.009 | 0.991 +- 0.011 | 0.991 +- 0.010 | 0.936 +- 0.015 | 0.407 +- 0.113 | 0.389 +- 0.113 | 25 images | 7 |
| frnet: all real training labels (21 images) | 0.904 +- 0.010 | 0.930 +- 0.012 | 0.998 +- 0.002 | 0.997 +- 0.003 | 0.998 +- 0.003 | 0.962 +- 0.009 | 0.391 +- 0.112 | 0.389 +- 0.113 | 25 images | 284 |
| unet: all real training labels (21 images) | 0.899 +- 0.011 | 0.925 +- 0.012 | 0.998 +- 0.002 | 0.997 +- 0.003 | 0.998 +- 0.002 | 0.958 +- 0.008 | 0.400 +- 0.115 | 0.389 +- 0.113 | 25 images | 186 |
| frnet: simulated set 'kreitner' only, no real label | 0.848 +- 0.010 | 0.880 +- 0.016 | 0.993 +- 0.007 | 0.989 +- 0.014 | 0.997 +- 0.002 | 0.937 +- 0.015 | 0.374 +- 0.095 | 0.389 +- 0.113 | 25 images | 538 |
| unet: simulated set 'auditfake' only, no real label | 0.714 +- 0.090 | 0.749 +- 0.099 | 0.953 +- 0.029 | 0.998 +- 0.004 | 0.914 +- 0.055 | 0.821 +- 0.085 | 0.237 +- 0.021 | 0.389 +- 0.113 | 25 images | 221 |
| unet: simulated set 'kreitner' only, no real label | 0.846 +- 0.011 | 0.879 +- 0.015 | 0.991 +- 0.008 | 0.986 +- 0.018 | 0.996 +- 0.003 | 0.933 +- 0.015 | 0.380 +- 0.086 | 0.389 +- 0.113 | 25 images | 212 |

Spread: standard deviation over the test images. Details of each row:

- filter: adaptive threshold: parameters {'sigma_pre': 0.0, 'sigma_win': 64.0}, cut -0.1, min size 3 px; chosen on 21 training images.
- filter: multi-scale vesselness: parameters {'sigmas': [0.5, 1.0], 'beta': 1.0, 'c_rel': 0.125}, cut 0.5, min size 10 px; chosen on 21 training images.
- frnet: all real training labels (21 images): 1000 steps, threshold 0.6 from the validation part.
- unet: all real training labels (21 images): 1000 steps, threshold 0.55 from the validation part.
- frnet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, label policy all (simulated label fraction 0.416), threshold 0.5 from simulated validation images; slab of the set is inner_retina, of the test set svc.
- unet: simulated set 'auditfake' only, no real label: 2000 steps on 11 simulated images, label policy all (simulated label fraction 0.137), threshold 0.5 from simulated validation images.
- unet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, label policy all (simulated label fraction 0.416), threshold 0.5 from simulated validation images; slab of the set is inner_retina, of the test set svc.

Differences on the same test images (a minus b; mean +- standard deviation of the per-image differences; in brackets the number of images on which a is better):

| a | b | Dice | clDice |
|---|---|---|---|
| unet, earlier simulator only | best filter (multi-scale vesselness) | -0.022 +- 0.017 (2 of 25) | -0.015 +- 0.011 (2 of 25) |
| unet, earlier simulator only | unet, all real labels | -0.052 +- 0.013 (0 of 25) | -0.046 +- 0.011 (0 of 25) |
| unet, all real labels | best filter (multi-scale vesselness) | +0.030 +- 0.011 (25 of 25) | +0.031 +- 0.010 (25 of 25) |
| frnet, earlier simulator only | best filter (multi-scale vesselness) | -0.021 +- 0.016 (3 of 25) | -0.014 +- 0.012 (1 of 25) |
| frnet, earlier simulator only | frnet, all real labels | -0.057 +- 0.009 (0 of 25) | -0.050 +- 0.012 (0 of 25) |
| frnet, all real labels | best filter (multi-scale vesselness) | +0.036 +- 0.013 (25 of 25) | +0.036 +- 0.013 (25 of 25) |

Few labels (unet; spread: standard deviation over the draws of the k images; in brackets the mean spread over test images):

| method | Dice | clDice | cl-F1@3 | cl-prec@3 | cl-rec@3 | cl-F1@1 | predicted fraction | draws | time per run, s |
|---|---|---|---|---|---|---|---|---|---|
| unet: 1 real image, from scratch | 0.794 +- 0.077 (0.080) | 0.810 +- 0.088 (0.093) | 0.927 +- 0.060 (0.069) | 0.956 +- 0.037 (0.068) | 0.919 +- 0.135 (0.052) | 0.847 +- 0.096 (0.091) | 0.367 +- 0.108 (0.030) | 3 | 28 |
| unet: 1 real image, after pre-training on 'auditfake' | 0.790 +- 0.052 (0.087) | 0.813 +- 0.058 (0.098) | 0.933 +- 0.025 (0.077) | 0.940 +- 0.053 (0.094) | 0.944 +- 0.093 (0.039) | 0.855 +- 0.060 (0.096) | 0.389 +- 0.103 (0.029) | 3 | 33 |
| unet: 1 real image, after pre-training on 'kreitner' | 0.843 +- 0.043 (0.033) | 0.867 +- 0.040 (0.044) | 0.972 +- 0.010 (0.031) | 0.970 +- 0.029 (0.046) | 0.978 +- 0.032 (0.015) | 0.908 +- 0.037 (0.044) | 0.380 +- 0.050 (0.073) | 3 | 34 |
| unet: 2 real images, from scratch | 0.823 +- 0.009 (0.109) | 0.845 +- 0.008 (0.118) | 0.934 +- 0.014 (0.101) | 0.891 +- 0.019 (0.163) | 0.999 +- 0.001 (0.001) | 0.884 +- 0.011 (0.112) | 0.484 +- 0.021 (0.028) | 3 | 27 |
| unet: 2 real images, after pre-training on 'auditfake' | 0.812 +- 0.018 (0.110) | 0.840 +- 0.014 (0.114) | 0.938 +- 0.007 (0.094) | 0.897 +- 0.009 (0.154) | 0.999 +- 0.000 (0.001) | 0.885 +- 0.011 (0.107) | 0.493 +- 0.032 (0.025) | 3 | 33 |
| unet: 2 real images, after pre-training on 'kreitner' | 0.860 +- 0.024 (0.051) | 0.885 +- 0.026 (0.059) | 0.963 +- 0.022 (0.055) | 0.936 +- 0.037 (0.095) | 0.999 +- 0.000 (0.001) | 0.921 +- 0.025 (0.058) | 0.447 +- 0.031 (0.088) | 3 | 32 |
| unet: 5 real images, from scratch | 0.854 +- 0.027 (0.069) | 0.878 +- 0.034 (0.074) | 0.961 +- 0.030 (0.058) | 0.936 +- 0.053 (0.096) | 0.998 +- 0.003 (0.004) | 0.914 +- 0.032 (0.069) | 0.456 +- 0.021 (0.076) | 3 | 35 |
| unet: 5 real images, after pre-training on 'auditfake' | 0.840 +- 0.031 (0.073) | 0.869 +- 0.038 (0.077) | 0.961 +- 0.031 (0.060) | 0.935 +- 0.053 (0.098) | 0.998 +- 0.001 (0.002) | 0.910 +- 0.037 (0.070) | 0.459 +- 0.028 (0.064) | 3 | 40 |
| unet: 5 real images, after pre-training on 'kreitner' | 0.876 +- 0.013 (0.028) | 0.903 +- 0.016 (0.033) | 0.982 +- 0.016 (0.026) | 0.970 +- 0.031 (0.043) | 0.997 +- 0.004 (0.006) | 0.940 +- 0.016 (0.030) | 0.436 +- 0.023 (0.116) | 3 | 38 |
| unet: 10 real images, from scratch | 0.887 +- 0.008 (0.026) | 0.913 +- 0.006 (0.026) | 0.991 +- 0.006 (0.013) | 0.989 +- 0.015 (0.016) | 0.994 +- 0.006 (0.010) | 0.947 +- 0.005 (0.021) | 0.409 +- 0.013 (0.132) | 3 | 49 |
| unet: 10 real images, after pre-training on 'auditfake' | 0.866 +- 0.017 (0.038) | 0.895 +- 0.023 (0.041) | 0.981 +- 0.024 (0.028) | 0.969 +- 0.043 (0.048) | 0.997 +- 0.002 (0.004) | 0.935 +- 0.024 (0.034) | 0.425 +- 0.023 (0.109) | 3 | 53 |
| unet: 10 real images, after pre-training on 'kreitner' | 0.883 +- 0.009 (0.027) | 0.912 +- 0.007 (0.027) | 0.992 +- 0.003 (0.012) | 0.994 +- 0.006 (0.008) | 0.991 +- 0.009 (0.016) | 0.948 +- 0.006 (0.021) | 0.407 +- 0.008 (0.139) | 3 | 49 |
| unet: 20 real images, from scratch | 0.894 +- 0.001 (0.017) | 0.921 +- 0.001 (0.018) | 0.996 +- 0.000 (0.004) | 0.997 +- 0.000 (0.003) | 0.996 +- 0.001 (0.006) | 0.954 +- 0.001 (0.013) | 0.410 +- 0.006 (0.135) | 3 | 54 |
| unet: 20 real images, after pre-training on 'auditfake' | 0.885 +- 0.000 (0.015) | 0.916 +- 0.001 (0.014) | 0.997 +- 0.000 (0.002) | 0.996 +- 0.000 (0.003) | 0.998 +- 0.000 (0.003) | 0.953 +- 0.000 (0.009) | 0.416 +- 0.004 (0.122) | 3 | 62 |
| unet: 20 real images, after pre-training on 'kreitner' | 0.890 +- 0.001 (0.018) | 0.920 +- 0.001 (0.017) | 0.997 +- 0.000 (0.004) | 0.997 +- 0.000 (0.003) | 0.996 +- 0.001 (0.007) | 0.955 +- 0.001 (0.012) | 0.410 +- 0.003 (0.135) | 3 | 55 |

Pre-trained minus from scratch on the same draws (mean +- sd over draws):

| k | pre-training | Dice | clDice | cl-F1@3 | cl-rec@3 | cl-prec@3 | draws |
|---|---|---|---|---|---|---|---|
| 1 | auditfake | -0.003 +- 0.029 | +0.003 +- 0.033 | +0.006 +- 0.040 | +0.025 +- 0.042 | -0.017 +- 0.024 | 3 |
| 1 | kreitner | +0.049 +- 0.034 | +0.057 +- 0.049 | +0.045 +- 0.057 | +0.059 +- 0.102 | +0.013 +- 0.018 | 3 |
| 2 | auditfake | -0.011 +- 0.015 | -0.005 +- 0.017 | +0.005 +- 0.017 | -0.000 +- 0.000 | +0.006 +- 0.023 | 3 |
| 2 | kreitner | +0.038 +- 0.028 | +0.039 +- 0.032 | +0.030 +- 0.035 | +0.000 +- 0.000 | +0.045 +- 0.055 | 3 |
| 5 | auditfake | -0.014 +- 0.004 | -0.010 +- 0.005 | -0.001 +- 0.002 | +0.001 +- 0.002 | -0.001 +- 0.002 | 3 |
| 5 | kreitner | +0.022 +- 0.029 | +0.025 +- 0.027 | +0.021 +- 0.021 | -0.001 +- 0.001 | +0.034 +- 0.034 | 3 |
| 10 | auditfake | -0.020 +- 0.021 | -0.019 +- 0.025 | -0.010 +- 0.018 | +0.003 +- 0.007 | -0.020 +- 0.028 | 3 |
| 10 | kreitner | -0.004 +- 0.007 | -0.001 +- 0.006 | +0.002 +- 0.006 | -0.003 +- 0.003 | +0.006 +- 0.009 | 3 |
| 20 | auditfake | -0.009 +- 0.001 | -0.005 +- 0.002 | +0.001 +- 0.000 | +0.002 +- 0.001 | -0.000 +- 0.000 | 3 |
| 20 | kreitner | -0.004 +- 0.002 | -0.001 +- 0.002 | +0.000 +- 0.000 | +0.000 +- 0.001 | +0.000 +- 0.000 | 3 |

### ROSE-1 superficial complex (thick pixels plus centre lines; 9 test images)

| method | Dice | clDice | cl-F1@3 | cl-prec@3 | cl-rec@3 | cl-F1@1 | predicted fraction | labelled fraction | n | time, s |
|---|---|---|---|---|---|---|---|---|---|---|
| filter: adaptive threshold | 0.703 +- 0.043 | 0.613 +- 0.103 | 0.743 +- 0.073 | 0.919 +- 0.060 | 0.640 +- 0.129 | 0.564 +- 0.100 | 0.171 +- 0.007 | 0.185 +- 0.037 | 9 images | 19 |
| filter: multi-scale vesselness | 0.723 +- 0.046 | 0.622 +- 0.103 | 0.783 +- 0.055 | 0.921 +- 0.049 | 0.692 +- 0.107 | 0.600 +- 0.090 | 0.173 +- 0.026 | 0.185 +- 0.037 | 9 images | 66 |
| unet: all real training labels (25 images) | 0.778 +- 0.052 | 0.660 +- 0.114 | 0.824 +- 0.062 | 0.917 +- 0.068 | 0.767 +- 0.138 | 0.645 +- 0.110 | 0.173 +- 0.012 | 0.185 +- 0.037 | 9 images | 599 |
| unet: simulated set 'auditfake' only, no real label | 0.606 +- 0.028 | 0.522 +- 0.072 | 0.842 +- 0.059 | 0.800 +- 0.129 | 0.909 +- 0.058 | 0.617 +- 0.069 | 0.153 +- 0.010 | 0.185 +- 0.037 | 9 images | 244 |
| unet: simulated set 'kreitner' only, no real label | 0.671 +- 0.030 | 0.589 +- 0.062 | 0.838 +- 0.043 | 0.826 +- 0.124 | 0.872 +- 0.082 | 0.629 +- 0.075 | 0.216 +- 0.012 | 0.185 +- 0.037 | 9 images | 244 |

Spread: standard deviation over the test images. Details of each row:

- filter: adaptive threshold: parameters {'sigma_pre': 1.0, 'sigma_win': 8.0}, cut 0.4, min size 20 px; chosen on 25 training images.
- filter: multi-scale vesselness: parameters {'sigmas': [1.5, 2.5, 3.5], 'beta': 1.0, 'c_rel': 0.25}, cut 0.4, min size 10 px; chosen on 25 training images.
- unet: all real training labels (25 images): 1500 steps, threshold 0.5 from the validation part.
- unet: simulated set 'auditfake' only, no real label: 2000 steps on 11 simulated images, label policy thick_thin (simulated label fraction 0.101), threshold 0.5 from simulated validation images.
- unet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, label policy thick_thin (simulated label fraction 0.227), threshold 0.5 from simulated validation images; slab of the set is inner_retina, of the test set svc.

Differences on the same test images (a minus b; mean +- standard deviation of the per-image differences; in brackets the number of images on which a is better):

| a | b | Dice | clDice |
|---|---|---|---|
| unet, earlier simulator only | best filter (multi-scale vesselness) | -0.051 +- 0.036 (0 of 9) | -0.033 +- 0.055 (3 of 9) |
| unet, earlier simulator only | unet, all real labels | -0.107 +- 0.035 (0 of 9) | -0.071 +- 0.062 (1 of 9) |
| unet, all real labels | best filter (multi-scale vesselness) | +0.056 +- 0.012 (9 of 9) | +0.038 +- 0.015 (9 of 9) |

Few labels (unet; spread: standard deviation over the draws of the k images; in brackets the mean spread over test images):

| method | Dice | clDice | cl-F1@3 | cl-prec@3 | cl-rec@3 | cl-F1@1 | predicted fraction | draws | time per run, s |
|---|---|---|---|---|---|---|---|---|---|
| unet: 1 real image, from scratch | 0.754 +- 0.004 (0.047) | 0.644 +- 0.013 (0.109) | 0.820 +- 0.015 (0.058) | 0.907 +- 0.020 (0.076) | 0.770 +- 0.038 (0.134) | 0.634 +- 0.009 (0.109) | 0.172 +- 0.018 (0.010) | 3 | 26 |
| unet: 1 real image, after pre-training on 'kreitner' | 0.752 +- 0.006 (0.047) | 0.646 +- 0.010 (0.108) | 0.827 +- 0.016 (0.056) | 0.909 +- 0.021 (0.078) | 0.780 +- 0.040 (0.131) | 0.645 +- 0.008 (0.109) | 0.175 +- 0.017 (0.009) | 3 | 25 |
| unet: 2 real images, from scratch | 0.758 +- 0.003 (0.051) | 0.645 +- 0.005 (0.117) | 0.801 +- 0.007 (0.074) | 0.931 +- 0.004 (0.062) | 0.721 +- 0.013 (0.143) | 0.619 +- 0.006 (0.115) | 0.165 +- 0.002 (0.011) | 3 | 22 |
| unet: 2 real images, after pre-training on 'kreitner' | 0.756 +- 0.001 (0.051) | 0.648 +- 0.005 (0.117) | 0.808 +- 0.006 (0.073) | 0.934 +- 0.006 (0.061) | 0.730 +- 0.014 (0.142) | 0.630 +- 0.006 (0.116) | 0.169 +- 0.005 (0.009) | 3 | 23 |
| unet: 5 real images, from scratch | 0.762 +- 0.002 (0.048) | 0.655 +- 0.007 (0.107) | 0.831 +- 0.004 (0.053) | 0.906 +- 0.006 (0.079) | 0.787 +- 0.012 (0.131) | 0.645 +- 0.004 (0.105) | 0.180 +- 0.007 (0.012) | 3 | 31 |
| unet: 5 real images, after pre-training on 'kreitner' | 0.759 +- 0.002 (0.047) | 0.656 +- 0.005 (0.108) | 0.833 +- 0.003 (0.056) | 0.913 +- 0.006 (0.077) | 0.785 +- 0.009 (0.131) | 0.649 +- 0.003 (0.109) | 0.181 +- 0.007 (0.011) | 3 | 37 |
| unet: 10 real images, from scratch | 0.765 +- 0.003 (0.050) | 0.655 +- 0.005 (0.114) | 0.819 +- 0.005 (0.066) | 0.917 +- 0.009 (0.071) | 0.760 +- 0.015 (0.142) | 0.638 +- 0.005 (0.113) | 0.175 +- 0.009 (0.010) | 3 | 44 |
| unet: 10 real images, after pre-training on 'kreitner' | 0.761 +- 0.002 (0.049) | 0.656 +- 0.005 (0.113) | 0.823 +- 0.006 (0.063) | 0.922 +- 0.009 (0.070) | 0.763 +- 0.017 (0.137) | 0.643 +- 0.004 (0.114) | 0.177 +- 0.009 (0.010) | 3 | 38 |
| unet: 20 real images, from scratch | 0.769 +- 0.001 (0.051) | 0.657 +- 0.000 (0.113) | 0.824 +- 0.001 (0.063) | 0.916 +- 0.001 (0.070) | 0.769 +- 0.000 (0.140) | 0.644 +- 0.000 (0.110) | 0.176 +- 0.002 (0.012) | 3 | 51 |
| unet: 20 real images, after pre-training on 'kreitner' | 0.763 +- 0.001 (0.049) | 0.657 +- 0.000 (0.111) | 0.828 +- 0.003 (0.060) | 0.918 +- 0.003 (0.072) | 0.773 +- 0.007 (0.134) | 0.646 +- 0.002 (0.111) | 0.179 +- 0.002 (0.011) | 3 | 54 |

Pre-trained minus from scratch on the same draws (mean +- sd over draws):

| k | pre-training | Dice | clDice | cl-F1@3 | cl-rec@3 | cl-prec@3 | draws |
|---|---|---|---|---|---|---|---|
| 1 | kreitner | -0.002 +- 0.002 | +0.002 +- 0.002 | +0.007 +- 0.001 | +0.010 +- 0.002 | +0.003 +- 0.001 | 3 |
| 2 | kreitner | -0.002 +- 0.004 | +0.003 +- 0.002 | +0.007 +- 0.009 | +0.009 +- 0.020 | +0.003 +- 0.010 | 3 |
| 5 | kreitner | -0.003 +- 0.002 | +0.001 +- 0.002 | +0.002 +- 0.001 | -0.003 +- 0.002 | +0.008 +- 0.001 | 3 |
| 10 | kreitner | -0.004 +- 0.001 | +0.000 +- 0.000 | +0.004 +- 0.001 | +0.002 +- 0.003 | +0.005 +- 0.001 | 3 |
| 20 | kreitner | -0.006 +- 0.002 | +0.000 +- 0.000 | +0.004 +- 0.003 | +0.004 +- 0.007 | +0.003 +- 0.003 | 3 |

### ROSE-1 deep complex (centre lines around the avascular zone only; 9 test images)

| method | cl-F1@3 | cl-rec@3 | cl-prec@3 | cl-prec@3 in zone | cl-F1@3 in zone | cl-rec@1 | ROSE-code Dice (3 x 3) | Dice | clDice | predicted fraction in zone | predicted fraction | labelled fraction | n | time, s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| filter: adaptive threshold | 0.255 +- 0.081 | 0.338 +- 0.090 | 0.222 +- 0.102 | 0.950 +- 0.048 | 0.493 +- 0.094 | 0.214 +- 0.064 | 0.208 +- 0.075 | 0.146 +- 0.045 | 0.189 +- 0.057 | 0.048 +- 0.013 | 0.025 +- 0.006 | 0.033 +- 0.018 | 9 images | 118 |
| filter: multi-scale vesselness | 0.291 +- 0.098 | 0.390 +- 0.115 | 0.242 +- 0.090 | 0.975 +- 0.032 | 0.548 +- 0.119 | 0.232 +- 0.077 | 0.234 +- 0.076 | 0.133 +- 0.049 | 0.178 +- 0.067 | 0.034 +- 0.015 | 0.014 +- 0.007 | 0.033 +- 0.018 | 9 images | 169 |
| unet: all real training labels (25 images) | 0.627 +- 0.104 | 0.920 +- 0.094 | 0.493 +- 0.135 | 0.851 +- 0.098 | 0.879 +- 0.071 | 0.771 +- 0.128 | 0.465 +- 0.113 | 0.501 +- 0.100 | 0.548 +- 0.107 | 0.359 +- 0.043 | 0.063 +- 0.017 | 0.033 +- 0.018 | 9 images | 211 |
| unet: simulated set 'auditfake' only, no real label | 0.150 +- 0.070 | 0.940 +- 0.059 | 0.083 +- 0.042 | 0.855 +- 0.104 | 0.892 +- 0.070 | 0.748 +- 0.100 | 0.094 +- 0.049 | 0.111 +- 0.056 | 0.129 +- 0.063 | 0.349 +- 0.055 | 0.415 +- 0.015 | 0.033 +- 0.018 | 9 images | 257 |
| unet: simulated set 'kreitner' only, no real label | 0.155 +- 0.071 | 0.943 +- 0.050 | 0.086 +- 0.043 | 0.859 +- 0.092 | 0.896 +- 0.057 | 0.755 +- 0.080 | 0.100 +- 0.051 | 0.121 +- 0.059 | 0.131 +- 0.062 | 0.397 +- 0.053 | 0.419 +- 0.007 | 0.033 +- 0.018 | 9 images | 263 |
| unet: all real training labels, 3,000 steps instead of 1,500 (extra run) | 0.744 +- 0.100 | 0.852 +- 0.128 | 0.695 +- 0.170 | 0.893 +- 0.083 | 0.864 +- 0.079 | 0.694 +- 0.146 | 0.639 +- 0.113 | 0.580 +- 0.091 | 0.648 +- 0.111 | 0.223 +- 0.034 | 0.029 +- 0.007 | 0.033 +- 0.018 | 9 images | 131 |
| unet: all real training labels after pre-training on 'kreitner', 1,500 steps (extra run) | 0.752 +- 0.087 | 0.763 +- 0.173 | 0.783 +- 0.134 | 0.913 +- 0.063 | 0.820 +- 0.110 | 0.621 +- 0.183 | 0.674 +- 0.080 | 0.552 +- 0.110 | 0.634 +- 0.114 | 0.173 +- 0.049 | 0.021 +- 0.008 | 0.033 +- 0.018 | 9 images | 64 |

Spread: standard deviation over the test images. Details of each row:

- filter: adaptive threshold: parameters {'sigma_pre': 1.0, 'sigma_win': 16.0}, cut 1.1, min size 10 px; chosen on 10 training images.
- filter: multi-scale vesselness: parameters {'sigmas': [1.5, 2.5, 3.5], 'beta': 0.5, 'c_rel': 0.5}, cut 0.4, min size 0 px; chosen on 10 training images.
- unet: all real training labels (25 images): 1500 steps, threshold 0.7 from the validation part.
- unet: simulated set 'auditfake' only, no real label: 2000 steps on 11 simulated images, label policy thin (simulated label fraction 0.226), threshold 0.5 from simulated validation images; slab of the set is svc, of the test set dvc.
- unet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, label policy thin (simulated label fraction 0.382), threshold 0.5 from simulated validation images; slab of the set is inner_retina, of the test set dvc.
- unet: all real training labels, 3,000 steps instead of 1,500 (extra run): 3000 steps, threshold 0.95 from the validation part.
- unet: all real training labels after pre-training on 'kreitner', 1,500 steps (extra run): 1500 steps, threshold 0.95 from the validation part.
- Rows marked "extra run" were not planned: they were made after the planned row above them had been seen, and they are not used in the summary, the differences or the few-label comparison.

Differences on the same test images (a minus b; mean +- standard deviation of the per-image differences; in brackets the number of images on which a is better):

| a | b | cl-F1@3 | clDice |
|---|---|---|---|
| unet, earlier simulator only | best filter (multi-scale vesselness) | -0.136 +- 0.058 (0 of 9) | -0.047 +- 0.048 (1 of 9) |
| unet, earlier simulator only | unet, all real labels | -0.471 +- 0.064 (0 of 9) | -0.417 +- 0.066 (0 of 9) |
| unet, all real labels | best filter (multi-scale vesselness) | +0.336 +- 0.066 (9 of 9) | +0.370 +- 0.063 (9 of 9) |

Few labels (unet; spread: standard deviation over the draws of the k images; in brackets the mean spread over test images):

| method | cl-F1@3 | cl-rec@3 | cl-prec@3 | cl-prec@3 in zone | cl-F1@3 in zone | cl-rec@1 | ROSE-code Dice (3 x 3) | Dice | clDice | predicted fraction in zone | predicted fraction | draws | time per run, s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| unet: 1 real image, from scratch | 0.521 +- 0.166 (0.107) | 0.824 +- 0.102 (0.126) | 0.431 +- 0.197 (0.121) | 0.864 +- 0.008 (0.093) | 0.834 +- 0.053 (0.092) | 0.645 +- 0.079 (0.136) | 0.402 +- 0.142 (0.102) | 0.412 +- 0.119 (0.096) | 0.447 +- 0.151 (0.106) | 0.307 +- 0.053 (0.057) | 0.080 +- 0.057 (0.025) | 3 | 23 |
| unet: 1 real image, after pre-training on 'kreitner' | 0.682 +- 0.017 (0.117) | 0.643 +- 0.040 (0.189) | 0.786 +- 0.024 (0.131) | 0.922 +- 0.023 (0.057) | 0.742 +- 0.029 (0.139) | 0.520 +- 0.037 (0.189) | 0.631 +- 0.003 (0.085) | 0.493 +- 0.043 (0.127) | 0.573 +- 0.034 (0.132) | 0.153 +- 0.029 (0.059) | 0.019 +- 0.004 (0.010) | 3 | 26 |
| unet: 2 real images, from scratch | 0.347 +- 0.220 (0.091) | 0.819 +- 0.120 (0.115) | 0.272 +- 0.249 (0.084) | 0.892 +- 0.019 (0.077) | 0.843 +- 0.063 (0.084) | 0.606 +- 0.089 (0.134) | 0.283 +- 0.194 (0.079) | 0.276 +- 0.167 (0.077) | 0.299 +- 0.198 (0.084) | 0.231 +- 0.096 (0.045) | 0.124 +- 0.104 (0.029) | 3 | 22 |
| unet: 2 real images, after pre-training on 'kreitner' | 0.654 +- 0.014 (0.128) | 0.641 +- 0.076 (0.194) | 0.745 +- 0.065 (0.158) | 0.935 +- 0.018 (0.049) | 0.742 +- 0.048 (0.149) | 0.512 +- 0.071 (0.183) | 0.604 +- 0.014 (0.103) | 0.459 +- 0.058 (0.130) | 0.539 +- 0.040 (0.140) | 0.143 +- 0.054 (0.057) | 0.020 +- 0.009 (0.011) | 3 | 20 |
| unet: 5 real images, from scratch | 0.456 +- 0.231 (0.093) | 0.842 +- 0.077 (0.101) | 0.366 +- 0.244 (0.103) | 0.880 +- 0.012 (0.079) | 0.854 +- 0.043 (0.071) | 0.620 +- 0.036 (0.123) | 0.360 +- 0.193 (0.091) | 0.369 +- 0.181 (0.083) | 0.386 +- 0.196 (0.092) | 0.281 +- 0.086 (0.053) | 0.097 +- 0.074 (0.020) | 3 | 27 |
| unet: 5 real images, after pre-training on 'kreitner' | 0.695 +- 0.025 (0.104) | 0.664 +- 0.073 (0.179) | 0.793 +- 0.059 (0.132) | 0.941 +- 0.006 (0.044) | 0.764 +- 0.051 (0.127) | 0.531 +- 0.064 (0.181) | 0.642 +- 0.010 (0.087) | 0.466 +- 0.054 (0.121) | 0.561 +- 0.039 (0.127) | 0.130 +- 0.030 (0.047) | 0.016 +- 0.005 (0.009) | 3 | 24 |
| unet: 10 real images, from scratch | 0.400 +- 0.221 (0.095) | 0.856 +- 0.168 (0.085) | 0.338 +- 0.300 (0.086) | 0.876 +- 0.048 (0.074) | 0.850 +- 0.078 (0.079) | 0.658 +- 0.170 (0.112) | 0.328 +- 0.217 (0.085) | 0.290 +- 0.106 (0.090) | 0.315 +- 0.153 (0.100) | 0.288 +- 0.164 (0.046) | 0.134 +- 0.108 (0.049) | 3 | 32 |
| unet: 10 real images, after pre-training on 'kreitner' | 0.699 +- 0.008 (0.102) | 0.679 +- 0.024 (0.200) | 0.784 +- 0.026 (0.130) | 0.927 +- 0.009 (0.052) | 0.768 +- 0.019 (0.138) | 0.550 +- 0.019 (0.204) | 0.633 +- 0.007 (0.074) | 0.503 +- 0.037 (0.132) | 0.582 +- 0.025 (0.128) | 0.163 +- 0.033 (0.068) | 0.021 +- 0.004 (0.012) | 3 | 34 |
| unet: 20 real images, from scratch | 0.447 +- 0.168 (0.099) | 0.923 +- 0.053 (0.065) | 0.323 +- 0.178 (0.095) | 0.856 +- 0.021 (0.085) | 0.884 +- 0.015 (0.060) | 0.726 +- 0.056 (0.099) | 0.346 +- 0.164 (0.091) | 0.369 +- 0.134 (0.092) | 0.374 +- 0.145 (0.099) | 0.364 +- 0.084 (0.048) | 0.114 +- 0.065 (0.029) | 3 | 54 |
| unet: 20 real images, after pre-training on 'kreitner' | 0.711 +- 0.008 (0.110) | 0.691 +- 0.026 (0.202) | 0.789 +- 0.032 (0.120) | 0.910 +- 0.011 (0.061) | 0.770 +- 0.014 (0.139) | 0.560 +- 0.029 (0.202) | 0.640 +- 0.011 (0.080) | 0.522 +- 0.041 (0.128) | 0.602 +- 0.031 (0.130) | 0.176 +- 0.039 (0.066) | 0.021 +- 0.005 (0.011) | 3 | 49 |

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

| method | Dice | clDice | cl-F1@3 | cl-prec@3 | cl-rec@3 | cl-F1@1 | predicted fraction | labelled fraction | n | time, s |
|---|---|---|---|---|---|---|---|---|---|---|
| filter: adaptive threshold | 0.800 +- 0.037 | 0.820 +- 0.036 | 0.877 +- 0.030 | 0.953 +- 0.048 | 0.815 +- 0.048 | 0.830 +- 0.036 | 0.062 +- 0.009 | 0.068 +- 0.010 | 50 images | 16 |
| filter: multi-scale vesselness | 0.794 +- 0.035 | 0.839 +- 0.032 | 0.899 +- 0.026 | 0.949 +- 0.051 | 0.857 +- 0.041 | 0.856 +- 0.032 | 0.064 +- 0.009 | 0.068 +- 0.010 | 50 images | 49 |
| frnet: all real training labels (140 images) | 0.909 +- 0.022 | 0.929 +- 0.024 | 0.962 +- 0.018 | 0.977 +- 0.016 | 0.948 +- 0.027 | 0.943 +- 0.022 | 0.064 +- 0.010 | 0.068 +- 0.010 | 50 images | 1451 |
| unet: all real training labels (140 images) | 0.906 +- 0.022 | 0.927 +- 0.024 | 0.961 +- 0.019 | 0.974 +- 0.017 | 0.948 +- 0.028 | 0.941 +- 0.022 | 0.064 +- 0.010 | 0.068 +- 0.010 | 50 images | 273 |
| frnet: simulated set 'kreitner' only, no real label | 0.795 +- 0.025 | 0.868 +- 0.029 | 0.911 +- 0.024 | 0.949 +- 0.033 | 0.877 +- 0.034 | 0.879 +- 0.028 | 0.082 +- 0.014 | 0.068 +- 0.010 | 50 images | 1287 |
| unet: simulated set 'auditfake' only, no real label | 0.388 +- 0.132 | 0.430 +- 0.138 | 0.492 +- 0.144 | 0.585 +- 0.155 | 0.433 +- 0.144 | 0.445 +- 0.138 | 0.033 +- 0.008 | 0.068 +- 0.010 | 50 images | 291 |
| unet: simulated set 'kreitner' only, no real label | 0.785 +- 0.025 | 0.862 +- 0.030 | 0.905 +- 0.024 | 0.940 +- 0.036 | 0.874 +- 0.035 | 0.871 +- 0.029 | 0.083 +- 0.014 | 0.068 +- 0.010 | 50 images | 227 |
| unet: simulated set 'kreitnerstroke' only, no real label | 0.830 +- 0.023 | 0.870 +- 0.030 | 0.910 +- 0.026 | 0.936 +- 0.039 | 0.886 +- 0.032 | 0.881 +- 0.028 | 0.061 +- 0.007 | 0.068 +- 0.010 | 50 images | 168 |

Spread: standard deviation over the test images. Details of each row:

- filter: adaptive threshold: parameters {'sigma_pre': 1.0, 'sigma_win': 64.0}, cut 1.1, min size 10 px; chosen on 30 training images.
- filter: multi-scale vesselness: parameters {'sigmas': [2.0, 3.0, 4.0], 'beta': 1.0, 'c_rel': 0.5}, cut 0.3, min size 10 px; chosen on 30 training images.
- frnet: all real training labels (140 images): 2000 steps, threshold 0.45 from the validation part.
- unet: all real training labels (140 images): 2000 steps, threshold 0.3 from the validation part.
- frnet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, label policy large (simulated label fraction 0.091), threshold 0.55 from simulated validation images.
- unet: simulated set 'auditfake' only, no real label: 2000 steps on 11 simulated images, label policy large (simulated label fraction 0.030), threshold 0.5 from simulated validation images; slab of the set is svc, of the test set inner_retina.
- unet: simulated set 'kreitner' only, no real label: 2000 steps on 450 simulated images, label policy large (simulated label fraction 0.091), threshold 0.55 from simulated validation images.
- unet: simulated set 'kreitnerstroke' only, no real label: 2000 steps on 450 simulated images, label policy large (simulated label fraction 0.067), threshold 0.5 from simulated validation images.

Differences on the same test images (a minus b; mean +- standard deviation of the per-image differences; in brackets the number of images on which a is better):

| a | b | Dice | clDice |
|---|---|---|---|
| unet, earlier simulator only | best filter (adaptive threshold) | -0.016 +- 0.028 (13 of 50) | +0.041 +- 0.022 (49 of 50) |
| unet, earlier simulator only | unet, all real labels | -0.122 +- 0.017 (0 of 50) | -0.066 +- 0.020 (0 of 50) |
| unet, all real labels | best filter (adaptive threshold) | +0.106 +- 0.023 (50 of 50) | +0.107 +- 0.028 (50 of 50) |
| frnet, earlier simulator only | best filter (adaptive threshold) | -0.005 +- 0.027 (19 of 50) | +0.048 +- 0.020 (49 of 50) |
| frnet, earlier simulator only | frnet, all real labels | -0.115 +- 0.015 (0 of 50) | -0.061 +- 0.019 (0 of 50) |
| frnet, all real labels | best filter (adaptive threshold) | +0.109 +- 0.023 (50 of 50) | +0.109 +- 0.028 (50 of 50) |

Few labels (unet; spread: standard deviation over the draws of the k images; in brackets the mean spread over test images):

| method | Dice | clDice | cl-F1@3 | cl-prec@3 | cl-rec@3 | cl-F1@1 | predicted fraction | draws | time per run, s |
|---|---|---|---|---|---|---|---|---|---|
| unet: 1 real image, from scratch | 0.872 +- 0.010 (0.029) | 0.894 +- 0.013 (0.033) | 0.937 +- 0.009 (0.029) | 0.933 +- 0.034 (0.049) | 0.945 +- 0.039 (0.022) | 0.909 +- 0.014 (0.032) | 0.068 +- 0.004 (0.007) | 3 | 31 |
| unet: 1 real image, after pre-training on 'kreitner' | 0.886 +- 0.004 (0.025) | 0.909 +- 0.006 (0.030) | 0.948 +- 0.006 (0.025) | 0.938 +- 0.027 (0.041) | 0.961 +- 0.017 (0.018) | 0.924 +- 0.005 (0.028) | 0.070 +- 0.003 (0.010) | 3 | 36 |
| unet: 2 real images, from scratch | 0.878 +- 0.008 (0.021) | 0.901 +- 0.007 (0.024) | 0.943 +- 0.003 (0.020) | 0.973 +- 0.003 (0.027) | 0.916 +- 0.006 (0.029) | 0.914 +- 0.006 (0.023) | 0.064 +- 0.002 (0.007) | 3 | 35 |
| unet: 2 real images, after pre-training on 'kreitner' | 0.887 +- 0.003 (0.023) | 0.909 +- 0.005 (0.024) | 0.949 +- 0.006 (0.019) | 0.965 +- 0.003 (0.027) | 0.934 +- 0.012 (0.025) | 0.923 +- 0.006 (0.023) | 0.068 +- 0.002 (0.010) | 3 | 36 |
| unet: 5 real images, from scratch | 0.880 +- 0.006 (0.025) | 0.900 +- 0.006 (0.027) | 0.940 +- 0.005 (0.023) | 0.966 +- 0.013 (0.038) | 0.918 +- 0.004 (0.028) | 0.913 +- 0.006 (0.027) | 0.064 +- 0.002 (0.008) | 3 | 40 |
| unet: 5 real images, after pre-training on 'kreitner' | 0.889 +- 0.001 (0.024) | 0.910 +- 0.001 (0.026) | 0.949 +- 0.001 (0.022) | 0.956 +- 0.006 (0.035) | 0.944 +- 0.005 (0.023) | 0.924 +- 0.001 (0.025) | 0.068 +- 0.002 (0.010) | 3 | 39 |
| unet: 10 real images, from scratch | 0.889 +- 0.006 (0.022) | 0.911 +- 0.005 (0.025) | 0.949 +- 0.006 (0.021) | 0.972 +- 0.002 (0.029) | 0.928 +- 0.012 (0.028) | 0.924 +- 0.006 (0.025) | 0.064 +- 0.001 (0.008) | 3 | 53 |
| unet: 10 real images, after pre-training on 'kreitner' | 0.893 +- 0.001 (0.023) | 0.917 +- 0.001 (0.025) | 0.955 +- 0.002 (0.020) | 0.958 +- 0.003 (0.029) | 0.953 +- 0.001 (0.022) | 0.931 +- 0.002 (0.024) | 0.069 +- 0.001 (0.011) | 3 | 49 |
| unet: 20 real images, from scratch | 0.894 +- 0.003 (0.022) | 0.915 +- 0.003 (0.024) | 0.952 +- 0.001 (0.020) | 0.974 +- 0.002 (0.025) | 0.932 +- 0.003 (0.027) | 0.929 +- 0.003 (0.023) | 0.063 +- 0.001 (0.008) | 3 | 61 |
| unet: 20 real images, after pre-training on 'kreitner' | 0.896 +- 0.001 (0.022) | 0.918 +- 0.000 (0.024) | 0.956 +- 0.001 (0.019) | 0.965 +- 0.000 (0.024) | 0.948 +- 0.001 (0.023) | 0.932 +- 0.001 (0.023) | 0.067 +- 0.001 (0.011) | 3 | 56 |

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
| few_labels/unet | 135 | 4849 | 308 |
| filter | 8 | 438 | 8 |
| simulated/frnet | 2 | 1745 | 80 |
| simulated/unet | 9 | 2074 | 52 |
| supervised/frnet | 2 | 1692 | 43 |
| supervised/unet | 6 | 1449 | 15 |

Sum of training, search and scoring time over these runs: 213 min; wall-clock time of the queue: 191 min.

## Not run

- sup__rose1_svc__frnet__s0
- sim__kreitner__rose1_svc__frnet__s0
- sup__rose1_dvc__frnet__s0
- sim__kreitner__rose1_dvc__frnet__s0
