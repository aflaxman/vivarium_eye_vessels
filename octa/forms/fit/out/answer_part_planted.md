## 2. Planted answers through the fit: what comes back and what does not

Two truths per device were rendered on the fit layouts at points that are not design points, with seeds of
their own, and put through the same code in place of the real pictures (`run_design.TRUTHS`). AngioVue (10 ROSE-1
scans and 21 Giarratano regions together); returned number with its 95 % interval; in bold the planted form:

| truth (law I2) | form fitted | least cost | speckle_cv | overlap_b | speckle_depth_um | smooth_px + | looks_max |
|---|---|---|---|---|---|---|---|
| A: D17, CV 0.55, B 0.27, 8 um, + 0.15 px, limit 8, P 1 | **W-D17** | 0.01 | 0.58 [0.35, 0.67] | 0.28 [0.20, 0.47] | 0.8 [0, 20.6] | 0.10 [0.07, 0.17] | 12.8 [8.2, 14] |
| | W-I1 | 0.00 | 0.57 [0.33, 0.60] | 0.16 [0.14, 0.38] | 2.4 [0.6, 20.6] | 0.12 [0.09, 0.16] | 10.8 [5.1, 12.6] |
| | W-light | 0.22 | 0.61 [0.49, 0.77] | 0.29 [0.20, 0.42] | - | 0.10 [0.06, 0.16] | - |
| | LN-D17 | 1.71 | 0.38 [0.35, 0.49] | 0.45 [0.30, 0.50] | - | 0.07 [0.03, 0.14] | - |
| A, limit held at 8 | **W-D17** | 0.13 | 0.58 [0.43, 0.90] | 0.29 [0.13, 0.39] | 0.7 [0, 13.3] | 0.15 [0.11, 0.23] | (8) |
| | W-I1 | 0.07 | 0.53 [0.35, 0.66] | 0.18 [0.14, 0.33] | 3.5 [0, 17.8] | 0.14 [0.10, 0.20] | (8) |
| B: I1, CV 0.62, B 0.17, 13 um, + 0.25 px, limit 8, P 1 | W-D17 | 0.02 | 0.59 [0.52, 0.84] | 0.26 [0.16, 0.39] | 13.8 [1.9, 22] | 0.22 [0.18, 0.28] | 13.3 [7.5, 14] |
| | **W-I1** | 0.11 | 0.59 [0.46, 0.78] | 0.15 [0.12, 0.44] | 12.9 [0, 20.9] | 0.22 [0.18, 0.27] | 11.9 [5.0, 12.5] |
| | W-light | 0.12 | 0.84 [0.75, 0.90] | 0.20 [0.15, 0.29] | - | 0.23 [0.19, 0.26] | - |
| | LN-D17 | 1.85 | 0.67 [0.52, 0.74] | 0.50 [0.26, 0.50] | - | 0.30 [0.18, 0.35] | - |
| B, limit held at 8 | W-D17 | 0.61 | 0.59 [0.54, 0.89] | 0.28 [0.18, 0.49] | 8.8 [0, 16.8] | 0.22 [0.19, 0.30] | (8) |
| | **W-I1** | 0.29 | 0.55 [0.41, 0.83] | 0.20 [0.13, 0.50] | 9.8 [0, 21.6] | 0.20 [0.15, 0.29] | (8) |

P: the least costs at P 1, 2, 3 differ by 0.4 at most with every number free (0.01, 0.09, 0.38 for the planted
form of A): by the rule the planted start value stays, and the pictures do not decide P.

What the planted cases say of this fit, before any real picture:
1. **Comes back**: the overlap constant (inside its interval every time; the interval is a factor of 1.5 to 2.5
   either way), the smoothing (to 0.05 to 0.1 px), the CV (to +-0.2).
2. **Does not come back**: the correlation along depth (0.8 um returned for 8; intervals of 13 to 21 um) and the
   limit of looks (12.8 returned for 8, the truth a hair outside [8.2, 14]). Stage 1 said so: CV, depth and limit
   pull the same two statistics, and the grain of wide vessels, the one that should part them, is the noisiest
   statistic there is (one rendering of a scan is 1.4 SDs between real scans off; the surfaces predict a
   left-out scan to 0.2 SD in the ridges over V, 0.4 in the edge, 0.5 in V over W, 0.7 in the beading, 1.4 in
   the grain).
3. **The cost does not tell D17 from I1**, with the limit free or held: the wrong form reaches the planted
   pictures as well as the right one (0.00 against 0.01; 0.02 against 0.11; 0.07 against 0.13; 0.61 against 0.29).
   It pays with the constant: I1 on a D17 truth takes 0.16 to 0.18 for 0.27; D17 on an I1 truth 0.26 to 0.28 for
   0.17, a factor of 1.6 (stage 1's matched constant: 2.0).
4. **The log-normal law is told from the Weibull law** (cost 1.7 and 1.85 with three free numbers).
5. On regions alone (two cost statistics) the constant comes back to a factor of four only: a region's
   brightness over its own white is a weak statistic (W is the 83rd brightest pixel on a lattice of 84 grey
   levels; one rendering is 0.6 SD off). For the AngioVue the constant comes from ROSE-1's scans.

**The same truths through the variant fit** of section 3 (edge of wide vessels out of the cost, smoothing held
at its true value, limit 8), from which the CVs of section 8 are taken; the planted form's own fit:

| truth | CV planted -> returned | B planted -> returned | depth planted -> returned | cost; of the other count of looks; of LN-D17 |
|---|---|---|---|---|
| AngioVue A (D17) | 0.55 -> 0.58 [0.41, 0.71] | 0.27 -> 0.29 [0.15, 0.44] | 8 -> 0.7 [0, 17.8] | 0.13; 0.07; 2.25 |
| AngioVue B (I1) | 0.62 -> 0.71 [0.53, 0.82] | 0.17 -> 0.46 [0.14, 0.50] | 13 -> 0 [0, 19.5] | 0.16; 0.82; 2.08 |
| Triton A (D17) | 0.36 -> 0.32 [0.20, 0.37] | 0.45 -> 0.67 [0.30, 0.80] | 6 -> 0 [0, 18.3] | 0.02; 0.31; 0.13 |
| Triton B (I1) | 0.40 -> 0.30 [0.24, 0.44] | 0.36 -> 0.52 [0.24, 0.71] | 10 -> 20 [0, 20] | 0.10; 0.11; 0.14 |

Every planted CV and constant lies inside its interval. The CV's point value is good to 0.1; the constant's can
be off by a factor of 1.5 to 2.7, because the correlation along depth, which does not come back, trades against
it. The intervals are honest and the point values of the constant are soft.

**The choice by the statistics kept out, planted** (the truth rendered on the nine check regions against every
form's fit to it; miss in SDs between real regions and, in brackets, in SEs of the nine pairs):

| statistic kept out | A (truth D17): fit of W-D17 | A: fit of W-I1 | B (truth I1): fit of W-D17 | B: fit of W-I1 |
|---|---|---|---|---|
| width of ridges | -0.77 (-5.6) | +0.46 (+3.3) | -0.83 (-10.2) | -0.20 (-2.3) |
| closed share at equal length | -0.14 (-0.8) | -0.46 (-2.3) | -0.09 (-0.5) | -0.28 (-1.8) |
| free ends per mm | +0.46 (+4.2) | +0.24 (+2.8) | +0.13 (+1.3) | +0.20 (+1.9) |
| beading along strands | +0.14 (+1.1) | -0.04 (-0.2) | -0.12 (-1.3) | -0.11 (-0.9) |
| bead correlation at 1 px | -0.66 (-2.7) | -0.35 (-1.4) | -0.06 (-0.3) | -0.25 (-1.0) |
| cut for 15 mm/mm2 | +0.14 (+4.1) | +0.23 (+7.3) | +0.18 (+4.0) | +0.22 (+4.9) |
| length at 0.4 W | +0.21 (+4.7) | +0.41 (+6.4) | +0.30 (+3.6) | +0.38 (+4.2) |

6. **The choice does not return the planted form on regions.** The fits of D17 do have ridges 0.6 to 1.2 um
   narrower than the fits of I1, as stage 1 found; but a fitted smoothing that is 0.05 px off, well inside its
   interval, moves the width by as much, so with a D17 truth the right form's own fit misses the width by
   -0.77 SD and the wrong form's by +0.46. Only the log-normal form is told from a Weibull truth by the
   statistics kept out (width -2.1 SD, closed share +1.1 SD, beading +0.3 to +0.9 SD).
