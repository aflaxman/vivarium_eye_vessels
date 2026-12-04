### angiovue_3mm, fit `real`: target real, sets rose1 self_w, giarratano hand_w

| form | least cost | speckle_cv | overlap_b | speckle_depth_um | smooth_px (preset +) | looks_max | tail under a capillary | factor on the tail of wide vessels | P (cost at P = 1, 2, 3; share of bootstrap minima) | misses in SD at the minimum |
|---|---|---|---|---|---|---|---|---|---|---|
| W-D17 | 4.68 | 0.662 [0.376, 0.9] (box 40%) | 0.224 [0.08, 0.391] | 0.314 [0, 22] (box 38%) | 0.133 [0.00813, 0.281] | 4 [4, 14] (box 60%) | - | - | 1 (4.68, 5.84, 6.21; 0.69, 0.22, 0.09) | rose:ridge_over_V -0.71; rose:ridge_beading_cv -0.36; rose:wide_grain_cv +0.70; rose:wide_edge_um -1.37; rose:V_over_W -0.33; giar:ridge_over_W -0.22; giar:ridge_beading_cv -1.24 |
| W-I1 | 3.01 | 0.318 [0.3, 0.9] | 0.272 [0.0878, 0.475] | 22 [0, 22] (box 44%) | 0.0157 [0, 0.254] | 11.9 [4, 14] (box 51%) | - | - | 3 (4.03, 4.16, 3.01; 0.26, 0.12, 0.62) | rose:ridge_over_V -0.17; rose:ridge_beading_cv +0.13; rose:wide_grain_cv +0.05; rose:wide_edge_um -1.52; rose:V_over_W +0.49; giar:ridge_over_W +0.22; giar:ridge_beading_cv -0.61 |
| W-light | 5.01 | 0.748 [0.614, 0.9] | 0.144 [0.08, 0.242] (box 25%) | - | 0.0512 [0, 0.144] | - | 0.176 [0, 0.394] | 0.708 [0.6, 1.28] (box 40%) | 1 (5.01, 5.01, 5.29; 0.47, 0.27, 0.26) | rose:ridge_over_V -0.01; rose:ridge_beading_cv -0.16; rose:wide_grain_cv +0.58; rose:wide_edge_um -1.67; rose:V_over_W +1.28; giar:ridge_over_W +0.35; giar:ridge_beading_cv -0.30 |
| LN-D17 | 9.34 | 0.518 [0.479, 0.652] | 0.153 [0.08, 0.23] | - | 0.0135 [0, 0.0871] (box 36%) | - | - | - | - | rose:ridge_over_V -0.31; rose:ridge_beading_cv -0.85; rose:wide_grain_cv +1.75; rose:wide_edge_um -2.15; rose:V_over_W +0.87; giar:ridge_over_W +0.05; giar:ridge_beading_cv -0.31 |

### angiovue_3mm, fit `real_l8`: target real, sets rose1 self_w, giarratano hand_w; held: {'lmax': 8.0, 'twide': 1.0}

| form | least cost | speckle_cv | overlap_b | speckle_depth_um | smooth_px (preset +) | looks_max | tail under a capillary | factor on the tail of wide vessels | P (cost at P = 1, 2, 3; share of bootstrap minima) | misses in SD at the minimum |
|---|---|---|---|---|---|---|---|---|---|---|
| W-D17 | 6.91 | 0.9 [0.359, 0.9] (box 36%) | 0.2 [0.0932, 0.416] | 0 [0, 22] (box 40%) | 0.104 [0, 0.229] | (8) | - | - | 1 (6.91, 8.93, 11.01; 0.87, 0.10, 0.03) | rose:ridge_over_V -1.49; rose:ridge_beading_cv -0.93; rose:wide_grain_cv +1.41; rose:wide_edge_um -1.09; rose:V_over_W +0.10; giar:ridge_over_W -0.77; giar:ridge_beading_cv +0.21 |
| W-I1 | 7.00 | 0.541 [0.316, 0.835] | 0.181 [0.0989, 0.354] | 0 [0, 22] (box 82%) | 0.0215 [0, 0.147] | (8) | - | - | 1 (7.00, 9.68, 6.93; 0.53, 0.06, 0.41) | rose:ridge_over_V -1.48; rose:ridge_beading_cv -0.41; rose:wide_grain_cv +0.70; rose:wide_edge_um -1.83; rose:V_over_W +0.77; giar:ridge_over_W -0.28; giar:ridge_beading_cv -0.39 |
| W-light | 5.22 | 0.8 [0.642, 0.9] | 0.112 [0.08, 0.21] (box 26%) | - | 0.0745 [0.0186, 0.136] | - | 0.121 [0, 0.37] | (1) | 1 (5.22, 5.20, 5.43; 0.48, 0.26, 0.26) | rose:ridge_over_V -0.05; rose:ridge_beading_cv -0.14; rose:wide_grain_cv +0.62; rose:wide_edge_um -1.64; rose:V_over_W +1.33; giar:ridge_over_W +0.49; giar:ridge_beading_cv -0.35 |
| LN-D17 | 9.34 | 0.518 [0.479, 0.652] | 0.153 [0.08, 0.23] | - | 0.0135 [0, 0.0871] (box 36%) | - | - | - | - | rose:ridge_over_V -0.31; rose:ridge_beading_cv -0.85; rose:wide_grain_cv +1.75; rose:wide_edge_um -2.15; rose:V_over_W +0.87; giar:ridge_over_W +0.05; giar:ridge_beading_cv -0.31 |

### angiovue_3mm, fit `real_noedge`: target real, sets rose1 self_w, giarratano hand_w; held: {'lmax': 8.0, 'twide': 1.0, 'smooth': 0.0}

| form | least cost | speckle_cv | overlap_b | speckle_depth_um | smooth_px (preset +) | looks_max | tail under a capillary | factor on the tail of wide vessels | P (cost at P = 1, 2, 3; share of bootstrap minima) | misses in SD at the minimum |
|---|---|---|---|---|---|---|---|---|---|---|
| W-D17 | 2.77 | 0.52 [0.321, 0.605] | 0.227 [0.116, 0.429] | 0 [0, 22] (box 46%) | (0) | (8) | - | - | 1 (2.77, 4.87, 6.92; 0.85, 0.13, 0.02) | rose:ridge_over_V -0.59; rose:ridge_beading_cv -0.57; rose:wide_grain_cv +1.01; rose:V_over_W +0.61; giar:ridge_over_W +0.19; giar:ridge_beading_cv -0.81 |
| W-I1 | 3.16 | 0.503 [0.3, 0.548] | 0.189 [0.108, 0.404] | 0 [0, 22] (box 75%) | (0) | (8) | - | - | 1 (3.16, 8.05, 6.24; 0.83, 0.08, 0.09) | rose:ridge_over_V -1.26; rose:ridge_beading_cv -0.46; rose:wide_grain_cv +0.71; rose:V_over_W +0.83; giar:ridge_over_W -0.22; giar:ridge_beading_cv -0.34 |
| W-light | 2.37 | 0.627 [0.534, 0.747] | 0.169 [0.129, 0.241] | - | (0) | - | 0.339 [0, 0.4] | (1) | 1 (2.37, 2.37, 1.72; 0.15, 0.07, 0.78) | rose:ridge_over_V +0.15; rose:ridge_beading_cv +0.37; rose:wide_grain_cv -0.04; rose:V_over_W +1.11; giar:ridge_over_W +0.80; giar:ridge_beading_cv -0.57 |
| LN-D17 | 4.32 | 0.497 [0.471, 0.529] | 0.162 [0.114, 0.23] | - | (0) | - | - | - | - | rose:ridge_over_V -0.24; rose:ridge_beading_cv -0.83; rose:wide_grain_cv +1.66; rose:V_over_W +0.85; giar:ridge_over_W +0.12; giar:ridge_beading_cv -0.28 |

### angiovue_3mm, fit `A`: target A, sets rose1 self_w, giarratano hand_w; planted {'form': 'W-D17', 'cv': 0.55, 'B': 0.27, 'depth': 8.0, 'smooth': 0.15, 'lmax': 8.0, 'pairs': 1.0}

| form | least cost | speckle_cv | overlap_b | speckle_depth_um | smooth_px (preset +) | looks_max | tail under a capillary | factor on the tail of wide vessels | P (cost at P = 1, 2, 3; share of bootstrap minima) | misses in SD at the minimum |
|---|---|---|---|---|---|---|---|---|---|---|
| W-D17 | 0.01 | 0.575 [0.354, 0.672] | 0.275 [0.195, 0.472] | 0.838 [0, 20.6] | 0.1 [0.0716, 0.17] | 12.8 [8.15, 14] | - | - | 1 (0.01, 0.09, 0.38; 0.67, 0.21, 0.11) | rose:ridge_over_V +0.04; rose:ridge_beading_cv -0.03; rose:wide_grain_cv +0.01; rose:wide_edge_um -0.04; rose:V_over_W +0.05; giar:ridge_over_W -0.02; giar:ridge_beading_cv +0.06 |
| W-I1 | 0.00 | 0.565 [0.33, 0.601] | 0.159 [0.139, 0.384] | 2.4 [0.583, 20.6] | 0.122 [0.0936, 0.164] | 10.8 [5.05, 12.6] | - | - | 1 (0.00, 0.00, 0.09; 0.64, 0.23, 0.13) | rose:ridge_over_V -0.01; rose:ridge_beading_cv -0.01; rose:wide_grain_cv +0.00; rose:wide_edge_um -0.03; rose:V_over_W +0.00; giar:ridge_over_W -0.02; giar:ridge_beading_cv +0.00 |
| W-light | 0.22 | 0.614 [0.494, 0.766] | 0.287 [0.198, 0.423] | - | 0.103 [0.0639, 0.162] | - | 0.371 [0.0334, 0.4] (box 33%) | 1.25 [0.6, 1.39] (box 26%) | 1 (0.22, 0.11, 0.09; 0.19, 0.29, 0.52) | rose:ridge_over_V +0.10; rose:ridge_beading_cv +0.03; rose:wide_grain_cv +0.04; rose:wide_edge_um -0.23; rose:V_over_W +0.37; giar:ridge_over_W +0.08; giar:ridge_beading_cv -0.14 |
| LN-D17 | 1.71 | 0.377 [0.347, 0.488] | 0.445 [0.295, 0.5] | - | 0.0669 [0.0319, 0.143] | - | - | - | - | rose:ridge_over_V -0.20; rose:ridge_beading_cv -0.60; rose:wide_grain_cv +0.77; rose:wide_edge_um -0.67; rose:V_over_W -0.16; giar:ridge_over_W -0.47; giar:ridge_beading_cv +0.16 |

### angiovue_3mm, fit `A_l8`: target A, sets rose1 self_w, giarratano hand_w; planted {'form': 'W-D17', 'cv': 0.55, 'B': 0.27, 'depth': 8.0, 'smooth': 0.15, 'lmax': 8.0, 'pairs': 1.0}; held: {'lmax': 8.0, 'twide': 1.0}

| form | least cost | speckle_cv | overlap_b | speckle_depth_um | smooth_px (preset +) | looks_max | tail under a capillary | factor on the tail of wide vessels | P (cost at P = 1, 2, 3; share of bootstrap minima) | misses in SD at the minimum |
|---|---|---|---|---|---|---|---|---|---|---|
| W-D17 | 0.13 | 0.577 [0.426, 0.9] | 0.292 [0.125, 0.39] | 0.662 [0, 13.3] | 0.151 [0.11, 0.23] | (8) | - | - | 1 (0.13, 0.58, 1.66; 0.76, 0.17, 0.07) | rose:ridge_over_V -0.11; rose:ridge_beading_cv +0.05; rose:wide_grain_cv +0.05; rose:wide_edge_um -0.00; rose:V_over_W -0.10; giar:ridge_over_W -0.05; giar:ridge_beading_cv -0.32 |
| W-I1 | 0.07 | 0.53 [0.353, 0.658] | 0.184 [0.142, 0.327] | 3.5 [0, 17.8] | 0.144 [0.0957, 0.202] | (8) | - | - | 1 (0.07, 0.22, 0.17; 0.65, 0.17, 0.17) | rose:ridge_over_V +0.05; rose:ridge_beading_cv +0.08; rose:wide_grain_cv +0.01; rose:wide_edge_um -0.01; rose:V_over_W +0.05; giar:ridge_over_W -0.03; giar:ridge_beading_cv -0.24 |
| W-light | 0.29 | 0.616 [0.502, 0.771] | 0.284 [0.184, 0.387] | - | 0.124 [0.0652, 0.178] | - | 0.363 [0.0532, 0.4] | (1) | 1 (0.29, 0.25, 0.11; 0.23, 0.15, 0.63) | rose:ridge_over_V +0.17; rose:ridge_beading_cv +0.13; rose:wide_grain_cv -0.03; rose:wide_edge_um -0.04; rose:V_over_W +0.36; giar:ridge_over_W +0.07; giar:ridge_beading_cv -0.32 |
| LN-D17 | 1.71 | 0.377 [0.347, 0.488] | 0.445 [0.295, 0.5] | - | 0.0669 [0.0319, 0.143] | - | - | - | - | rose:ridge_over_V -0.20; rose:ridge_beading_cv -0.60; rose:wide_grain_cv +0.77; rose:wide_edge_um -0.67; rose:V_over_W -0.16; giar:ridge_over_W -0.47; giar:ridge_beading_cv +0.16 |

### angiovue_3mm, fit `B`: target B, sets rose1 self_w, giarratano hand_w; planted {'form': 'W-I1', 'cv': 0.62, 'B': 0.17, 'depth': 13.0, 'smooth': 0.25, 'lmax': 8.0, 'pairs': 1.0}

| form | least cost | speckle_cv | overlap_b | speckle_depth_um | smooth_px (preset +) | looks_max | tail under a capillary | factor on the tail of wide vessels | P (cost at P = 1, 2, 3; share of bootstrap minima) | misses in SD at the minimum |
|---|---|---|---|---|---|---|---|---|---|---|
| W-D17 | 0.02 | 0.594 [0.516, 0.835] | 0.259 [0.163, 0.391] | 13.8 [1.94, 22] | 0.216 [0.175, 0.28] | 13.3 [7.47, 14] | - | - | 1 (0.02, 0.05, 0.18; 0.51, 0.43, 0.06) | rose:ridge_over_V +0.09; rose:ridge_beading_cv -0.01; rose:wide_grain_cv +0.03; rose:wide_edge_um -0.05; rose:V_over_W +0.02; giar:ridge_over_W -0.06; giar:ridge_beading_cv -0.07 |
| W-I1 | 0.11 | 0.591 [0.463, 0.78] | 0.153 [0.118, 0.436] | 12.9 [0, 20.9] | 0.221 [0.184, 0.273] | 11.9 [5.03, 12.5] | - | - | 1 (0.11, 0.04, 0.05; 0.31, 0.49, 0.20) | rose:ridge_over_V +0.20; rose:ridge_beading_cv -0.03; rose:wide_grain_cv -0.00; rose:wide_edge_um -0.09; rose:V_over_W +0.14; giar:ridge_over_W -0.20; giar:ridge_beading_cv -0.00 |
| W-light | 0.12 | 0.841 [0.75, 0.9] | 0.202 [0.15, 0.285] | - | 0.225 [0.191, 0.26] | - | 0.0965 [0, 0.345] | 0.917 [0.6, 1.19] | 1 (0.12, 0.08, 0.37; 0.21, 0.68, 0.11) | rose:ridge_over_V -0.16; rose:ridge_beading_cv -0.09; rose:wide_grain_cv +0.04; rose:wide_edge_um -0.24; rose:V_over_W -0.14; giar:ridge_over_W -0.09; giar:ridge_beading_cv +0.04 |
| LN-D17 | 1.85 | 0.672 [0.517, 0.744] | 0.5 [0.26, 0.5] (box 49%) | - | 0.302 [0.179, 0.35] | - | - | - | - | rose:ridge_over_V -0.54; rose:ridge_beading_cv -0.69; rose:wide_grain_cv +0.72; rose:wide_edge_um +0.34; rose:V_over_W -0.09; giar:ridge_over_W -0.60; giar:ridge_beading_cv +0.27 |

### angiovue_3mm, fit `B_l8`: target B, sets rose1 self_w, giarratano hand_w; planted {'form': 'W-I1', 'cv': 0.62, 'B': 0.17, 'depth': 13.0, 'smooth': 0.25, 'lmax': 8.0, 'pairs': 1.0}; held: {'lmax': 8.0, 'twide': 1.0}

| form | least cost | speckle_cv | overlap_b | speckle_depth_um | smooth_px (preset +) | looks_max | tail under a capillary | factor on the tail of wide vessels | P (cost at P = 1, 2, 3; share of bootstrap minima) | misses in SD at the minimum |
|---|---|---|---|---|---|---|---|---|---|---|
| W-D17 | 0.61 | 0.585 [0.535, 0.894] | 0.284 [0.181, 0.494] | 8.77 [0, 16.8] | 0.216 [0.192, 0.296] | (8) | - | - | 1 (0.61, 1.49, 2.03; 0.88, 0.07, 0.05) | rose:ridge_over_V -0.10; rose:ridge_beading_cv -0.30; rose:wide_grain_cv +0.29; rose:wide_edge_um -0.38; rose:V_over_W -0.42; giar:ridge_over_W -0.17; giar:ridge_beading_cv -0.27 |
| W-I1 | 0.29 | 0.546 [0.409, 0.833] | 0.198 [0.134, 0.5] | 9.83 [0, 21.6] | 0.202 [0.152, 0.288] | (8) | - | - | 1 (0.29, 0.87, 0.71; 0.63, 0.17, 0.20) | rose:ridge_over_V -0.13; rose:ridge_beading_cv -0.15; rose:wide_grain_cv +0.14; rose:wide_edge_um -0.39; rose:V_over_W -0.00; giar:ridge_over_W -0.27; giar:ridge_beading_cv -0.09 |
| W-light | 0.13 | 0.844 [0.706, 0.9] | 0.196 [0.15, 0.337] | - | 0.225 [0.17, 0.269] | - | 0.101 [0.00547, 0.382] | (1) | 1 (0.13, 0.09, 0.40; 0.20, 0.74, 0.06) | rose:ridge_over_V -0.17; rose:ridge_beading_cv -0.09; rose:wide_grain_cv +0.04; rose:wide_edge_um -0.27; rose:V_over_W -0.13; giar:ridge_over_W -0.07; giar:ridge_beading_cv +0.04 |
| LN-D17 | 1.85 | 0.672 [0.517, 0.744] | 0.5 [0.26, 0.5] (box 49%) | - | 0.302 [0.179, 0.35] | - | - | - | - | rose:ridge_over_V -0.54; rose:ridge_beading_cv -0.69; rose:wide_grain_cv +0.72; rose:wide_edge_um +0.34; rose:V_over_W -0.09; giar:ridge_over_W -0.60; giar:ridge_beading_cv +0.27 |

