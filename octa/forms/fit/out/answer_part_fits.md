## 3. The fits on real pictures

Number, then its 95 % interval from the bootstrap over pictures. "(box)": the minimum lies on the edge of the
box. Three fits per device: **declared** (every number free, the cost as written down before the fit);
**limit held** (looks_max 8, and under the light's form the tail of wide vessels as the raw volume has it):
what a preset would take, since the planted cases show that the limit is not returned; and a **variant
decided after the fact** (the edge of wide vessels out of the cost, the smoothing at the preset's, the limit
at 8), which is there because the edge turned out to be no clean handle on the smoothing (section 5) and is
to be read beside the declared fit, not in its place.

### 3.1 AngioVue (ROSE-1 training folder, 10 fit scans, tracer layouts; Giarratano, 21 fit regions, hand layouts)

| fit | form | cost | speckle_cv | overlap_b | speckle_depth_um | smooth_px + | looks_max | other | P (cost at 1, 2, 3) |
|---|---|---|---|---|---|---|---|---|---|
| declared | W-D17 | 4.68 | 0.66 [0.38, 0.90] | 0.22 [0.08, 0.39] | 0.3 [0, 22] | 0.13 [0.01, 0.28] | 4 [4, 14] (box) | | 1 (4.68, 5.84, 6.21) |
| | W-I1 | 3.01 | 0.32 [0.30, 0.90] | 0.27 [0.09, 0.47] | 22 [0, 22] (box) | 0.02 [0, 0.25] | 11.9 [4, 14] | | 3 (4.03, 4.16, 3.01) |
| | W-light | 5.01 | 0.75 [0.61, 0.90] | 0.14 [0.08, 0.24] | - | 0.05 [0, 0.14] | - | w_cap 0.18 [0, 0.39]; t_wide 0.71 [0.6, 1.28] | 1 (5.01, 5.01, 5.29) |
| | LN-D17 | 9.34 | 0.52 [0.48, 0.65] | 0.15 [0.08, 0.23] | - | 0.01 [0, 0.09] | (8) | | - |
| limit held | W-D17 | 6.91 | 0.90 [0.36, 0.90] (box) | 0.20 [0.09, 0.42] | 0 [0, 22] | 0.10 [0, 0.23] | (8) | | 1 (6.91, 8.93, 11.01) |
| | W-I1 | 7.00 | 0.54 [0.32, 0.83] | 0.18 [0.10, 0.35] | 0 [0, 22] | 0.02 [0, 0.15] | (8) | | 1 (7.00, 9.68, 6.93) |
| | W-light | 5.22 | 0.80 [0.64, 0.90] | 0.11 [0.08, 0.21] | - | 0.07 [0.02, 0.14] | - | w_cap 0.12 [0, 0.37] | 1 (5.22, 5.20, 5.43) |
| variant | W-D17 | 2.77 | 0.52 [0.32, 0.60] | 0.23 [0.12, 0.43] | 0 [0, 22] | (0) | (8) | | 1 (2.77, 4.87, 6.92) |
| | W-I1 | 3.16 | 0.50 [0.30, 0.55] | 0.19 [0.11, 0.40] | 0 [0, 22] | (0) | (8) | | 1 (3.16, 8.05, 6.24) |
| | W-light | 2.37 | 0.63 [0.53, 0.75] | 0.17 [0.13, 0.24] | - | (0) | - | w_cap 0.34 [0, 0.40] | 1 (2.37, 2.37, 1.72) |
| | LN-D17 | 4.32 | 0.50 [0.47, 0.53] | 0.16 [0.11, 0.23] | - | (0) | (8) | | - |

Misses at the minimum of the declared fit, in SDs between real pictures (ROSE-1: ridges over V, judge's beading,
grain of wide vessels, edge of wide vessels, V over W; Giarratano: ridges over W, beading): W-D17 -0.71, -0.36,
+0.70, **-1.37**, -0.33; -0.22, **-1.24**. W-I1 -0.17, +0.13, +0.05, **-1.52**, +0.49; +0.22, -0.61. W-light -0.01, -0.16, +0.58,
**-1.67**, **+1.28**; +0.35, -0.30. LN-D17 -0.31, -0.85, **+1.75**, **-2.15**, +0.87; +0.05, -0.31.

What the AngioVue fits say:
1. **No form reaches the real pictures**: the planted truths were reached to 0.0 to 0.3, the real pictures leave
   3.0 to 9.3. What every form misses is the edge of wide vessels, 2.7 to 4.2 um too sharp (1.4 to 2.1 SD) with the
   smoothing free; the fit takes +0.0 to +0.13 px and no more, because smoothing takes the beading, the
   brightness and the grain with it (section 5).
2. **The law**: the log-normal form is the worst by the cost in every fit (9.3 against 3.0 to 5.0; 4.3 against 2.4 to
   3.2) and was told from a Weibull truth in the planted cases. The pictures agree with the raw volume.
3. **The constant**: 0.18 to 0.27 under D17 and I1, intervals of a factor of 2 either way that hold both the
   published 0.32 and the renderer update's 0.14. **By its point values I1 does not ask for a lower constant than
   D17 on real layouts** (0.18 to 0.27 against 0.20 to 0.23), where the planted twins differ by a factor of 1.6:
   the two forms settle the brightness with the CV and the limit instead. (Point values only: a factor of
   1.6 fits inside either interval.) The light's form and the log-normal form ask for
   0.11 to 0.17, with intervals that end at 0.24.
4. **The CV**: 0.50 to 0.66 inside the raw range of one pair with a split spectrum (0.37 to 0.77), except in two
   corners: D17 with the limit held runs to the edge of the box (0.90: it wants to leave the range), I1 with
   every number free to 0.32 with P 3 and the largest correlation along depth. The variant puts D17 and I1 at
   0.52 and 0.50, between the 0.46 of eleven overlapping bands and the 0.56 of four. The pictures pin the CV to
   +-0.15 to +-0.25.
5. **Correlation along depth and limit of looks: not decided** (intervals are the boxes). The fit scans pull
   the limit down under D17 (4, the edge of the box; cost 4.7 against 6.9 at 8) and the depth to 0: what they ask
   for is less grain on wide vessels (+0.7 to +1.4 SD too much under D17) with more beading on capillaries, and
   no number of the model gives both. **The check scans do not repeat this**: their wide vessels are grainier
   (0.116 against 0.097), and there the renderings bead as much or more for their grain than the real pictures
   do (section 6). The raw volume's 9 to 19 um for a split spectrum is neither confirmed nor refuted.
6. **P**: 1 under D17 in every fit (2 or 3 cost 1.2 to 4.1 more), and under I1 in the variant (3.1 to 4.9 more);
   under I1 with the smoothing free 3 is lower by 1.0 or 0.1: not decided there.

### 3.2 Triton (OCTAGON, 10 fit eyes, tracer layouts)

| fit | form | cost | speckle_cv | overlap_b | speckle_depth_um | smooth_px + | looks_max | other | P (cost at 1, 2, 3) |
|---|---|---|---|---|---|---|---|---|---|
| declared | W-D17 | 1.21 | 0.51 [0.27, 0.60] | 0.63 [0.33, 0.80] | 3.5 [0, 20] | 0.13 [0.04, 0.37] | 9.9 [5.4, 13.8] | | 3 (1.66, 1.90, 1.21) |
| | W-I1 | 0.46 | 0.55 [0.32, 0.60] | 0.80 [0.20, 0.80] (box) | 0 [0, 20] | 0.21 [0.13, 0.36] | 6.0 [4, 12.7] | | 3 (1.29, 1.37, 0.46) |
| | W-light | 0.95 | 0.60 [0.56, 0.60] (box) | 0.22 [0.20, 0.40] | - | 0.14 [0.06, 0.27] | - | w_cap 0.21 [0.02, 0.40]; t_wide 0.6 [0.6, 1.18] | 3 (2.04, 1.60, 0.95) |
| | LN-D17 | 0.70 | 0.49 [0.44, 0.50] (box) | 0.53 [0.39, 0.80] | - | 0.14 [0.08, 0.17] | (8) | | - |
| limit held | W-D17 | 1.32 | 0.48 [0.33, 0.60] | 0.68 [0.38, 0.80] | 6.1 [0, 20] | 0.15 [0.09, 0.34] | (8) | | 3 (1.74, 1.96, 1.32) |
| | W-I1 | 0.89 | 0.42 [0.31, 0.60] | 0.46 [0.20, 0.80] | 20 [0, 20] (box) | 0.20 [0.11, 0.40] | (8) | | 3 (1.43, 1.74, 0.89) |
| | W-light | 1.57 | 0.60 (box) | 0.20 (box) | - | 0.13 [0.05, 0.29] | - | w_cap 0.35 [0, 0.40] | 3 (2.38, 2.00, 1.57) |
| variant | W-D17 | 1.29 | 0.30 [0.23, 0.36] | 0.59 [0.40, 0.80] | 5.8 [0, 14] | (0) | (8) | | 3 (1.12, 1.48, 1.29) |
| | W-I1 | 1.32 | 0.28 [0.20, 0.35] | 0.48 [0.29, 0.77] | 9.2 [0, 18.4] | (0) | (8) | | 3 (1.28, 1.96, 1.32) |
| | W-light | 0.53 | 0.56 [0.42, 0.60] | 0.43 [0.22, 0.72] | - | (0) | - | w_cap 0 [0, 0.38] | 3 (0.04, 0.04, 0.53) |
| | LN-D17 | 2.45 | 0.34 [0.27, 0.41] | 0.65 [0.40, 0.80] | - | (0) | (8) | | - |

Misses at the minimum of the declared fit (ridges over V, beading, grain of wide vessels, edge, V over W): W-D17
+0.47, -0.29, +0.49, -0.75, +0.33; W-I1 +0.30, -0.10, +0.15, -0.47, +0.35; W-light -0.10, -0.28, 0.00, -0.92, -0.11; LN-D17
-0.17, -0.05, +0.17, -0.62, +0.51.

What the Triton fits say:
1. Every form reaches the OCTAGON pictures to about half an SD a statistic (cost 0.5 to 1.3; planted truths 0.0
   to 0.2). The cost tells neither the count of looks nor, on this device, the law: the mean of three
   Weibull variates is too near a log-normal variate (planted: cost 0.13 and 0.24).
2. **The smoothing and the CV are one decision.** With the smoothing free the fit takes +0.13 to +0.21 px
   (stage 1's +0.2 px, now fitted) and then needs a CV of 0.42 to 0.55, **above the raw range of a ratio with four
   repeats (0.25 to 0.39)** and at or above the renderer update's 0.41, to keep the beading that the smoothing
   takes. With the smoothing at the preset's and the edge out of the cost the CV is 0.28 to 0.30 [0.20, 0.36]:
   inside the raw range.
3. **The constant**: 0.46 to 0.68 under D17 and I1 with the limit held or in the variant, intervals of [0.2 to 0.4,
   0.8] that hold the published 0.50 and the update's 0.40; I1 with every number free runs to the edge of the
   box. D17 asks for the larger constant here (0.59 to 0.68 against 0.46 to 0.48), as the planted twins do.
4. Depth and limit: not decided. P: with the smoothing free 3 is the lowest under D17 and I1 (by 0.4 to 0.9,
   under the rule's 1); in the variant 1 and 3 are level (within 0.2): not decided, the start value stays.
