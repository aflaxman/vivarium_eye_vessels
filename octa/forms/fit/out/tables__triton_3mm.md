### triton_3mm, fit `real`: target real, sets octagon self_w

| form | least cost | speckle_cv | overlap_b | speckle_depth_um | smooth_px (preset +) | looks_max | tail under a capillary | factor on the tail of wide vessels | P (cost at P = 1, 2, 3; share of bootstrap minima) | misses in SD at the minimum |
|---|---|---|---|---|---|---|---|---|---|---|
| W-D17 | 1.21 | 0.507 [0.268, 0.6] | 0.626 [0.33, 0.8] | 3.45 [0, 20] | 0.133 [0.044, 0.369] | 9.9 [5.37, 13.8] | - | - | 3 (1.66, 1.90, 1.21; 0.42, 0.11, 0.47) | octa:ridge_over_V +0.47; octa:ridge_beading_cv -0.29; octa:wide_grain_cv +0.49; octa:wide_edge_um -0.75; octa:V_over_W +0.33 |
| W-I1 | 0.46 | 0.546 [0.315, 0.6] | 0.8 [0.2, 0.8] (box 26%) | 0 [0, 20] (box 26%) | 0.211 [0.13, 0.361] | 6.01 [4, 12.7] | - | - | 3 (1.29, 1.37, 0.46; 0.13, 0.11, 0.76) | octa:ridge_over_V +0.29; octa:ridge_beading_cv -0.10; octa:wide_grain_cv +0.14; octa:wide_edge_um -0.47; octa:V_over_W +0.34 |
| W-light | 0.95 | 0.6 [0.556, 0.6] (box 90%) | 0.223 [0.2, 0.401] (box 34%) | - | 0.135 [0.0567, 0.269] | - | 0.207 [0.0194, 0.4] | 0.6 [0.6, 1.18] (box 33%) | 3 (2.04, 1.60, 0.95; 0.01, 0.08, 0.91) | octa:ridge_over_V -0.10; octa:ridge_beading_cv -0.28; octa:wide_grain_cv +0.00; octa:wide_edge_um -0.92; octa:V_over_W -0.11 |
| LN-D17 | 0.70 | 0.494 [0.443, 0.5] (box 46%) | 0.53 [0.39, 0.8] | - | 0.138 [0.0822, 0.17] | - | - | - | - | octa:ridge_over_V -0.17; octa:ridge_beading_cv -0.05; octa:wide_grain_cv +0.17; octa:wide_edge_um -0.62; octa:V_over_W +0.51 |

### triton_3mm, fit `real_l8`: target real, sets octagon self_w; held: {'lmax': 8.0, 'twide': 1.0}

| form | least cost | speckle_cv | overlap_b | speckle_depth_um | smooth_px (preset +) | looks_max | tail under a capillary | factor on the tail of wide vessels | P (cost at P = 1, 2, 3; share of bootstrap minima) | misses in SD at the minimum |
|---|---|---|---|---|---|---|---|---|---|---|
| W-D17 | 1.32 | 0.484 [0.333, 0.6] | 0.681 [0.384, 0.8] | 6.14 [0, 20] | 0.152 [0.09, 0.338] | (8) | - | - | 3 (1.74, 1.96, 1.32; 0.34, 0.15, 0.50) | octa:ridge_over_V +0.50; octa:ridge_beading_cv -0.31; octa:wide_grain_cv +0.59; octa:wide_edge_um -0.69; octa:V_over_W +0.38 |
| W-I1 | 0.89 | 0.418 [0.315, 0.6] | 0.462 [0.2, 0.8] | 20 [0, 20] (box 50%) | 0.203 [0.11, 0.397] | (8) | - | - | 3 (1.43, 1.74, 0.89; 0.23, 0.14, 0.62) | octa:ridge_over_V +0.35; octa:ridge_beading_cv -0.10; octa:wide_grain_cv +0.53; octa:wide_edge_um -0.41; octa:V_over_W +0.55 |
| W-light | 1.57 | 0.6 [0.558, 0.6] (box 83%) | 0.2 [0.2, 0.453] (box 36%) | - | 0.134 [0.0466, 0.292] | - | 0.35 [0, 0.4] | (1) | 3 (2.38, 2.00, 1.57; 0.05, 0.16, 0.79) | octa:ridge_over_V -0.02; octa:ridge_beading_cv -0.67; octa:wide_grain_cv +0.35; octa:wide_edge_um -0.99; octa:V_over_W -0.04 |
| LN-D17 | 0.70 | 0.494 [0.443, 0.5] (box 46%) | 0.53 [0.39, 0.8] | - | 0.138 [0.0822, 0.17] | - | - | - | - | octa:ridge_over_V -0.17; octa:ridge_beading_cv -0.05; octa:wide_grain_cv +0.17; octa:wide_edge_um -0.62; octa:V_over_W +0.51 |

### triton_3mm, fit `real_noedge`: target real, sets octagon self_w; held: {'lmax': 8.0, 'twide': 1.0, 'smooth': 0.0}

| form | least cost | speckle_cv | overlap_b | speckle_depth_um | smooth_px (preset +) | looks_max | tail under a capillary | factor on the tail of wide vessels | P (cost at P = 1, 2, 3; share of bootstrap minima) | misses in SD at the minimum |
|---|---|---|---|---|---|---|---|---|---|---|
| W-D17 | 1.29 | 0.303 [0.228, 0.363] | 0.591 [0.404, 0.8] | 5.82 [0, 14] | (0) | (8) | - | - | 3 (1.12, 1.48, 1.29; 0.41, 0.15, 0.45) | octa:ridge_over_V +1.02; octa:ridge_beading_cv -0.29; octa:wide_grain_cv +0.41; octa:V_over_W -0.03 |
| W-I1 | 1.32 | 0.281 [0.197, 0.353] | 0.481 [0.287, 0.77] | 9.16 [0, 18.4] | (0) | (8) | - | - | 3 (1.28, 1.96, 1.32; 0.39, 0.06, 0.55) | octa:ridge_over_V +0.87; octa:ridge_beading_cv +0.07; octa:wide_grain_cv +0.38; octa:V_over_W +0.65 |
| W-light | 0.53 | 0.559 [0.417, 0.6] | 0.434 [0.225, 0.715] | - | (0) | - | 0 [0, 0.385] (box 63%) | (1) | 3 (0.04, 0.04, 0.53; 0.44, 0.40, 0.16) | octa:ridge_over_V +0.44; octa:ridge_beading_cv +0.14; octa:wide_grain_cv -0.33; octa:V_over_W +0.46 |
| LN-D17 | 2.45 | 0.337 [0.275, 0.413] | 0.653 [0.402, 0.8] | - | (0) | - | - | - | - | octa:ridge_over_V +1.54; octa:ridge_beading_cv -0.05; octa:wide_grain_cv -0.03; octa:V_over_W -0.29 |

### triton_3mm, fit `A`: target A, sets octagon self_w; planted {'form': 'W-D17', 'cv': 0.36, 'B': 0.45, 'depth': 6.0, 'smooth': 0.15, 'lmax': 8.0, 'pairs': 3.0}

| form | least cost | speckle_cv | overlap_b | speckle_depth_um | smooth_px (preset +) | looks_max | tail under a capillary | factor on the tail of wide vessels | P (cost at P = 1, 2, 3; share of bootstrap minima) | misses in SD at the minimum |
|---|---|---|---|---|---|---|---|---|---|---|
| W-D17 | 0.00 | 0.322 [0.167, 0.359] | 0.529 [0.301, 0.8] | 2.59 [0, 18.3] | 0.114 [0.0533, 0.214] | 12 [5.59, 13.5] | - | - | 3 (0.01, 0.02, 0.00; 0.41, 0.25, 0.34) | octa:ridge_over_V +0.00; octa:ridge_beading_cv -0.00; octa:wide_grain_cv +0.00; octa:wide_edge_um +0.00; octa:V_over_W +0.00 |
| W-I1 | 0.02 | 0.291 [0.15, 0.349] | 0.522 [0.2, 0.8] | 0 [0, 20] | 0.173 [0.0607, 0.212] | 5.7 [4.4, 13.3] | - | - | 3 (0.00, 0.14, 0.02; 0.47, 0.20, 0.33) | octa:ridge_over_V +0.04; octa:ridge_beading_cv -0.00; octa:wide_grain_cv +0.04; octa:wide_edge_um +0.10; octa:V_over_W +0.10 |
| W-light | 0.04 | 0.415 [0.312, 0.476] | 0.554 [0.209, 0.728] | - | 0.096 [0.0408, 0.186] | - | 0.4 [0, 0.4] | 0.704 [0.6, 1.27] | 3 (0.15, 0.15, 0.04; 0.21, 0.13, 0.65) | octa:ridge_over_V -0.01; octa:ridge_beading_cv -0.02; octa:wide_grain_cv +0.10; octa:wide_edge_um -0.15; octa:V_over_W +0.08 |
| LN-D17 | 0.13 | 0.321 [0.259, 0.378] | 0.523 [0.431, 0.705] | - | 0.148 [0.0989, 0.207] | - | - | - | - | octa:ridge_over_V +0.33; octa:ridge_beading_cv -0.10; octa:wide_grain_cv +0.12; octa:wide_edge_um +0.05; octa:V_over_W +0.02 |

### triton_3mm, fit `B`: target B, sets octagon self_w; planted {'form': 'W-I1', 'cv': 0.4, 'B': 0.36, 'depth': 10.0, 'smooth': 0.22, 'lmax': 8.0, 'pairs': 3.0}

| form | least cost | speckle_cv | overlap_b | speckle_depth_um | smooth_px (preset +) | looks_max | tail under a capillary | factor on the tail of wide vessels | P (cost at P = 1, 2, 3; share of bootstrap minima) | misses in SD at the minimum |
|---|---|---|---|---|---|---|---|---|---|---|
| W-D17 | 0.02 | 0.381 [0.251, 0.429] | 0.711 [0.324, 0.8] | 5.09 [0, 16.3] | 0.17 [0.0921, 0.272] | 10.2 [6.59, 12.7] | - | - | 3 (0.03, 0.06, 0.02; 0.49, 0.23, 0.28) | octa:ridge_over_V +0.09; octa:ridge_beading_cv -0.06; octa:wide_grain_cv +0.07; octa:wide_edge_um -0.01; octa:V_over_W +0.02 |
| W-I1 | 0.00 | 0.383 [0.194, 0.439] | 0.305 [0.237, 0.8] | 0.998 [0, 20] | 0.207 [0.0995, 0.269] | 11.6 [4.49, 13.2] | - | - | 3 (0.00, 0.00, 0.00; 0.41, 0.23, 0.36) | octa:ridge_over_V -0.00; octa:ridge_beading_cv -0.00; octa:wide_grain_cv +0.00; octa:wide_edge_um -0.00; octa:V_over_W -0.00 |
| W-light | 0.01 | 0.552 [0.457, 0.6] | 0.692 [0.272, 0.8] | - | 0.191 [0.122, 0.258] | - | 0.4 [0, 0.4] | 0.758 [0.6, 1.32] | 3 (0.36, 0.11, 0.01; 0.08, 0.11, 0.81) | octa:ridge_over_V -0.00; octa:ridge_beading_cv -0.00; octa:wide_grain_cv +0.04; octa:wide_edge_um -0.04; octa:V_over_W +0.05 |
| LN-D17 | 0.24 | 0.445 [0.384, 0.492] | 0.578 [0.432, 0.8] | - | 0.228 [0.174, 0.267] | - | - | - | - | octa:ridge_over_V +0.22; octa:ridge_beading_cv -0.01; octa:wide_grain_cv +0.15; octa:wide_edge_um +0.36; octa:V_over_W -0.19 |

