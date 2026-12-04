# Real layouts through the instrument: the candidate forms fitted, and what the pictures decide (stage 2 of 3)

3 December 2026, 21:29 to 23:48 UTC. Written by the agent that did the work (an AI model). Every run with its
numbers is in `log.md`; paths are under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/forms/fit/`
unless they begin with `octa/`. No test part was opened (Giarratano 31 to 55, the ROSE-1 test folder, OCTA-500). No
note from the coordinator lay in `octa/forms/` at the start, before the fits, or before this text was written.
Names: **W-D17** = the law of I2 (mean of P Weibull variates) with the looks of D17; **W-I1** = the same law with
the looks of I1; **W-light** = the same law with the form that follows the light; **LN-D17** = the specification
as it stands (log-normal law, D17).

## 0. In short

1. **The pictures do not decide between D17 and I1.** Not by the cost: on planted pictures the wrong count of
   looks reaches the truth as well as the right one (cost 0.00 against 0.01; 0.02 against 0.11) and pays with the
   constant (a factor of 1.6). Not by the statistics kept out of the cost: on check regions and on check scans
   a planted form does not come back, because a fitted smoothing that is 0.05 px off moves the width of ridges
   as much as the count of looks does. On real check parts: Giarratano's regions lean to I1 (the renderer
   update's `vl` as it stands and I1 fitted with the limit held are the only two labels within 3 SE in every
   statistic of the table of 4.1), ROSE-1's scans are mixed, OCTAGON's show nothing. The form that follows the light is
   not better and runs to the edges of its boxes.
2. **The law of I2 stands on pictures where they can speak**: on the AngioVue the log-normal form has the
   highest cost in every fit (9.3 against 3.0 to 5.0) and is told from a Weibull truth; P = 1 is the pictures' own
   there (P 2 or 3 cost 1.2 to 4.9 more; the one exception is I1 with the smoothing free, where P 3 costs 0.1 to
   1.0 less). On the Triton (P = 3) the two laws cannot be told apart.
3. **What the fit returns, and with what**: the overlap constant to a factor of 2 (its interval; the point value is softer), the CV
   to +-0.1 to 0.2, the smoothing to 0.05 to 0.1 px. **What it does not return**: the correlation along depth and the limit of looks
   (planted 8 um and 8 came back as 1 to 14 um and 10 to 13; on real pictures their intervals are their boxes).
4. **The numbers** (95 % intervals; section 8): AngioVue CV 0.52 [0.32, 0.60] with D17, 0.50 [0.30, 0.55] with I1, in
   the middle of the raw range; constant 0.23 [0.12, 0.43] and 0.19 [0.11, 0.40]. Triton CV 0.30 [0.23, 0.36] and 0.28
   [0.20, 0.35], inside the raw range; constant 0.59 [0.40, 0.80] and 0.48 [0.29, 0.77]. **The published constants
   (0.32, 0.50) lie inside every interval and stay.** On the AngioVue's real layouts D17's point value is as
   low as I1's (0.20 to 0.23 against 0.18 to 0.27), so the renderer update's fall to 0.14 cannot be read as "I1
   paid back" there (point values only: both intervals are a factor of 2 either way).
5. **These CVs hold with the smoothing at the preset's.** With the smoothing free, as the fit was declared,
   the fit buys the soft edge of wide vessels with smoothing and pays the beading back with the CV, which
   then leaves the raw range (Triton 0.42 to 0.55; AngioVue up to the edge of the box) and breaks other
   statistics on the check eyes. The edge of wide vessels is no handle on the smoothing: every form leaves
   it 2 to 4 um too sharp, and ROSE-1's hand strokes alone soften it by 1.6 to 2.0 um.
6. **Hand layouts and tracer layouts do not agree** (the same 21 regions, the same numbers): the tracer's
   render ridges 1.3 um narrower and 0.035 to 0.04 W dimmer. So a tracer-layout fit (ROSE-1's scans, the Triton,
   the PLEX Elite) asks for +0.07 px of smoothing that is the tracer's and reads the constant low by a factor
   of 1.3 to 2. The constant also moves by a factor of 1.3 to 1.7 per um of the lumen given to a traced line.
7. **What every form misses alike is larger than what sets the forms apart**: on the AngioVue capillaries
   too dim and wide vessels with too sharp an edge (no form reaches the real pictures: cost 3 to 9 where
   planted truths gave 0 to 0.3); on the Triton, at equal length of line, beds too open with 2 to 4 SD too many
   free ends. One miss of the AngioVue's fit scans did NOT repeat on its check scans: capillaries too smooth
   for wide vessels that are too grainy. The wide vessels of ROSE-1's check scans are grainier (0.116 against
   0.097), and there the renderings bead as much or more for their grain than the real pictures do.
8. **The floor**: between the lines of a real layout the lines themselves leave nothing, so the whole real
   floor is the noise model's or vessels no layout holds. In the specification's family a mask on weak
   signal and a black point are the same operation and neither makes the growth of grain (SD of the ring 1.1
   to 1.9 times the pit's; real 2.1 and 2.5); a scale that grows (`scale_per_um`) makes it and overshoots (2.9, 3.4).
   On the Triton the family is right where there is tissue and no vessel: the growth there belongs to the
   vessels, not to the noise.
9. **PLEX Elite**: six scans; constant and CV run to the lower edges of their boxes under every form. Not
   numbers for a preset.

## 1. What was done, and how

**Tool.** The colleague's (`octa/forms/code/`), called and not changed. Its tests were run again first:
`test_forms.py quick` 44 of 44 (30 comparisons, 0 pixels differ), `test_layouts.py` 9 of 9. What I added is in
`code/` and has tests of its own: `test_fit.py` 26 of 26 (my faster measure of the cost statistics equals
`stats.measure` number for number under each form on a region and a scan; my unit V with 20,000 draws is within
0.4 % of `forms.unit_v`); `test_surface.py` 13 of 13 (the fit code alone on made-up rows with a planted point).

**The fit** (written into `log.md` at 21:44, before any fit).
- *Surface.* Rendering every candidate on every scan is out of reach on one shared processor (a scan costs
  17 s of scene and 3 to 4 s a rendering with its measurement). So per set, form and statistic a response
  surface is built once: every picture is rendered at a few points of a Latin hypercube in the box of the
  form's free numbers (regions: 21 fit regions x 24 points, 504 rows per form; scans: 10 fit scans spread over
  the fit part x 8 points, 80 rows per form; a point is shared by two or three pictures; one seed a point),
  and (rendered - real of the same picture) is regressed on a number per picture plus a polynomial in the
  free numbers. The degree (first, with squares, with products) is the one that predicts left-out pictures
  best, chosen on rendered rows only.
- *Cost.* The miss of a statistic is the mean over the pictures of (rendered - real), over the SD of the
  statistic between the real pictures of the fit part. **cost = sum of squared misses; no weights.** Scans:
  ridges over V, judge's beading, grain of wide vessels, edge of wide vessels, V over W. Regions: ridges over
  W, judge's beading. An AngioVue fit sums over ROSE-1 scans and Giarratano regions with the same numbers.
- *Kept out of the cost, to test with*: closed share at equal length, width of ridges, free ends per mm,
  beading along strands (the continuity measure: another code than the judge's), bead correlation, gaps,
  cut for 15 mm/mm2, length at 0.4 W, dimmest tenth of ridges. The floor is neither (section 7).
- *Minimum and interval.* Random search and polish on the surfaces; the interval of a number is the 2.5 to
  97.5 % range of a bootstrap over the pictures (pictures drawn again, surfaces fitted again, minimum found
  again), so it carries the spread between pictures AND the noise of the surface. A number whose interval is
  its box is not decided.
- *P* has the levels 1, 2, 3; the estimator's start value (AngioVue 1, Triton 3, PLEX Elite 3) stays unless
  another P lowers the least cost by more than 1 (the renderer update's rule).

**Forms and free numbers.**

| name here | law of a look | looks | free numbers |
|---|---|---|---|
| W-D17 | mean of P Weibull variates (I2) | D17, limit `looks_max` | speckle_cv, overlap_b, speckle_depth_um, smooth_px, looks_max (scans), P |
| W-I1 | the same | I1, limit `looks_max` | the same |
| W-light | the same | the band's stretch law, no limit, tail down the slab; band numbers held (AngioVue 0.4 + hypot(h, 10.7) / 6.9 um; Triton, PLEX 0.5 + hypot(h, 6) / 2.9 um) | speckle_cv, overlap_b, smooth_px, P, tail under a capillary, a factor on the tail of vessels of 19 um and more (scans) |
| LN-D17 | log-normal (D4), the specification as it stands | D17, limit 8, no correlation along depth | speckle_cv, overlap_b, smooth_px |

Boxes: AngioVue CV 0.30 to 0.90, B 0.08 to 0.50, depth 0 to 22 um, smoothing the preset's + 0 to 0.40 px, limit 4 to
14; Triton and PLEX Elite CV 0.15 to 0.60, B 0.20 to 0.80, depth 0 to 20 um. Floor and display: stage 1's (what
the renderer update fitted for `vl` and the export), the same for every form.

**Layouts.** Giarratano: hand tracings with lumens from ridge widths (`hand_w`), regions 1 to 21 fitted, 22 to 30
checked. ROSE-1 training folder: the tracer's layouts with lumens from widths (`self_w`); 10 of the 20 fit scans
carry the surfaces, the 10 check scans the check. OCTAGON: `self_w`, 10 of 24 fit eyes, 12 check eyes. Assumed, as
in stage 1: a traced line is a lumen of 6.5 um at 50 um of depth unless its own ridge is wider than the
picture's typical ridge; a wide vessel is the judge's wide mask + 2 um.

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

### 3.3 PLEX Elite (AROMA graded Good, 6 fit scans, tracer layouts): thin, and not numbers for a preset

Stage 1 left the PLEX Elite at layouts with one lumen. Made here: the curve from ridge excess to lumen for the
PLEX preset, layouts with lumens from widths for 6 fit and 6 check scans, real statistics of 24 scans, a design
on the 6 fit scans (48 renderings per form). No planted truths (no time).

| fit | form | cost | speckle_cv | overlap_b | speckle_depth_um | smooth_px + | looks_max | P (cost at 1, 2, 3) |
|---|---|---|---|---|---|---|---|---|
| declared | W-D17 | 2.68 | 0.23 [0.15, 0.33] | 0.20 [0.20, 0.38] (box) | 7.2 [3.3, 20] | 0.06 [0, 0.37] | 4 [4, 9.8] (box) | 3 (2.34, 2.44, 2.68) |
| | W-I1 | 2.96 | 0.22 [0.15, 0.31] | 0.20 [0.20, 0.33] (box) | 8.3 [0, 20] | 0.06 [0, 0.18] | 4 [4, 14] (box) | 3 (2.52, 2.75, 2.96) |
| | W-light | 3.33 | 0.22 [0.17, 0.36] | 0.20 [0.20, 0.21] (box) | - | 0 [0, 0.10] | - | 3 (4.16, 3.43, 3.33) |
| | LN-D17 | 6.60 | 0.21 [0.12, 0.24] | 0.20 [0.20, 0.32] (box) | - | 0.06 [0, 0.24] | (8) | - |
| limit held | W-D17 | 3.50 | 0.15 [0.15, 0.25] (box) | 0.20 [0.20, 0.25] (box) | 13.4 [4.3, 20] | 0 [0, 0.14] | (8) | 3 (3.06, 3.26, 3.50) |
| | W-I1 | 3.69 | 0.16 [0.15, 0.28] | 0.20 [0.20, 0.22] (box) | 11.1 [0, 20] | 0 [0, 0.11] | (8) | 3 (3.17, 3.58, 3.69) |
| variant | W-D17 | 0.93 | 0.15 [0.15, 0.25] (box) | 0.20 [0.20, 0.30] (box) | 13.2 [0, 20] | (0) | (8) | 3 (1.51, 1.13, 0.93) |
| | W-I1 | 1.19 | 0.16 [0.15, 0.27] | 0.20 [0.20, 0.54] (box) | 11.1 [0, 20] | (0) | (8) | 3 (1.79, 1.51, 1.19) |
| | W-light | 2.98 | 0.23 [0.17, 0.34] | 0.20 [0.20, 0.27] (box) | - | (0) | - | 3 (4.11, 3.42, 2.98) |
| | LN-D17 | 4.06 | 0.21 [0.12, 0.24] | 0.23 [0.20, 0.30] | - | (0) | (8) | - |

- **Under every form the constant lies on the lower edge of its box (0.20) and the CV at or near its lower
  edge (0.15 to 0.23): the fit wants to leave the box**, away from the published 0.55 and from the raw range of
  a complex difference with four repeats (0.41 to 0.46); the renderer update on networks has 0.44 and 0.30.
  **These are not numbers for a preset.**
- What the layouts lack for this device, each a hypothesis: the PLEX slab is 140 um deep and holds three
  beds, and a layout puts every line at one depth, so that lines which cross at different depths in the real
  picture are one lumen here and real ridges are brighter over the plateau than any constant of the box
  gives; the tracer's bias adds its factor of 1.3 to 2; the display has a local background and a removal of
  row offsets, which change what "over V" means; six scans.
- What carries over all the same: the log-normal form is the worst again (6.6 against 2.7 to 3.3; 4.1 against
  0.9 to 3.0); D17 and I1 are within 0.3 of each other in cost; the edge of wide vessels is 4.3 to 6.1 um too
  sharp (1.1 to 1.5 SD of 4.0 um); P is not decided (costs within 0.6; the start value 3 stays).

## 4. The forms on the check parts, by the statistics kept out of the cost

Every check picture was rendered from its layout under: the specification's preset as it stands (`spec`:
log-normal, D17, published constant, preset blur), the renderer update's `vl` as it stands (I1, its fitted CV
and constant, preset blur), and every form at its fitted numbers (`fit`: declared; `fit8`: limit held; `ne`: the
variant with the edge of wide vessels out and the smoothing at the preset's). Miss = mean over the check
pictures of (rendered - real), in SDs between real fit pictures; in brackets in SEs of the pairs. Every
statistic stands by itself; the whole tables, with every pair of forms, are `out/choose__SET__KIND__real.md`.

### 4.1 AngioVue, Giarratano regions 22 to 30 (hand layouts; 9 regions, three seeds a form)

| statistic (real mean) | spec | vl | fit W-D17 | fit W-I1 | fit W-light | fit LN-D17 | fit8 W-D17 | fit8 W-I1 | ne W-D17 | ne W-I1 | ne W-light |
|---|---|---|---|---|---|---|---|---|---|---|---|
| width of ridges (20.2 um) | -1.41 (-5.4) | +0.22 (+0.9) | +1.31 (+4.8) | -0.58 (-3.2) | +0.68 (+3.3) | +0.11 (+0.5) | +0.98 (+3.8) | +0.17 (+0.7) | -0.91 (-3.5) | -0.25 (-0.9) | -0.44 (-2.4) |
| closed share (0.061) | +1.36 (+3.0) | -0.06 (-0.5) | +0.64 (+2.1) | +0.73 (+2.0) | +0.11 (+1.1) | +0.64 (+2.2) | +0.07 (+0.3) | +0.15 (+1.0) | +0.84 (+2.2) | +0.37 (+1.7) | +0.44 (+1.9) |
| free ends per mm (22.4) | -0.32 (-1.2) | -0.18 (-0.8) | -1.19 (-5.1) | -0.47 (-2.1) | -0.65 (-4.1) | -0.54 (-2.9) | -0.35 (-1.1) | -0.32 (-1.4) | -0.40 (-2.1) | -0.24 (-1.0) | -0.41 (-2.5) |
| beading along strands (0.214) | -0.34 (-0.9) | -0.13 (-0.4) | -0.94 (-2.2) | -1.10 (-3.2) | -0.79 (-2.1) | -0.77 (-2.0) | +0.61 (+1.9) | -0.49 (-1.4) | -1.01 (-2.6) | -0.65 (-1.8) | -1.19 (-3.4) |
| bead correlation at 1 px (0.330) | +0.84 (+1.2) | +0.46 (+0.6) | +3.87 (+4.9) | +1.15 (+1.6) | +0.70 (+0.9) | +0.61 (+0.8) | +2.59 (+3.8) | +1.51 (+1.9) | +1.00 (+1.2) | +0.93 (+1.1) | -0.27 (-0.4) |
| cut for 15 mm/mm2 (0.356 W) | +0.14 (+0.8) | +0.24 (+1.7) | +0.23 (+2.0) | +0.88 (+7.4) | +0.72 (+6.3) | +0.53 (+4.0) | -0.27 (-1.2) | +0.30 (+2.1) | +0.54 (+4.8) | +0.39 (+3.0) | +0.95 (+6.6) |
| length at 0.4 W (13.5 mm/mm2) | 0.00 (0.0) | +0.19 (+1.6) | +0.29 (+3.3) | +1.54 (+16.2) | +1.28 (+11.1) | +0.98 (+8.8) | -0.88 (-3.7) | +0.33 (+2.9) | +0.96 (+10.1) | +0.55 (+5.4) | +1.76 (+9.8) |
| in the cost: ridges over W (0.620) | -1.39 (-2.7) | -1.00 (-1.9) | -0.84 (-1.3) | +0.16 (+0.3) | +0.11 (+0.3) | -0.35 (-0.9) | -1.92 (-3.2) | -0.88 (-1.7) | -0.43 (-0.9) | -0.58 (-1.1) | +0.52 (+1.6) |
| in the cost: judge's beading (0.180) | -0.14 (-0.6) | +0.45 (+2.1) | -1.42 (-7.0) | -1.04 (-4.3) | -0.41 (-1.8) | -0.27 (-1.3) | +0.12 (+0.6) | -0.34 (-1.7) | -0.80 (-3.3) | -0.39 (-1.8) | -0.51 (-2.2) |

- **Within 3 SE of the real check regions in every statistic above: `vl` as it stands (I1, CV 0.60, B 0.14, preset
  blur) and I1 fitted with the limit held (CV 0.54, B 0.18, + 0.02 px).** No other label is.
- D17 fitted with the smoothing free took +0.10 to +0.13 px for the edge of ROSE-1's wide vessels, and the
  regions do not bear it: ridges 1.0 to 1.3 um too wide, bead correlation 2.6 to 3.9 SD too high. D17 with the
  smoothing at the preset's (`ne`): ridges 0.9 um too narrow (-3.5 SE), judge's beading -0.8 SD (-3.3 SE), where I1
  treated the same way has -0.25 um (-0.9 SE) and -0.4 SD (-1.8 SE).
- The specification's preset as it stands: ridges 1.4 um too narrow (-5.4 SE) and the bed too closed (+0.09,
  +3.0 SE); the rest within 3 SE.
- The fits with every number free went to corners of their boxes (D17: limit 4; I1: P 3, CV 0.32, 22 um along
  depth) and are worse on the check regions than the fits with the limit held (judge's beading -1.0 to -1.4
  SD; length of line): more free numbers than the pictures pin.
- **Read with section 2**: the planted cases forbid reading "I1 is nearer" as "I1 is right". On these regions
  a form's own fit misses its own truth by as much as D17 misses the real regions here.

### 4.2 AngioVue, the 10 ROSE-1 check scans (tracer layouts; one seed a form; numbers only)

| statistic (real mean) | spec | vl | fit W-D17 | fit W-I1 | fit W-light | fit LN-D17 | fit8 W-D17 | fit8 W-I1 | ne W-D17 | ne W-I1 |
|---|---|---|---|---|---|---|---|---|---|---|
| width of ridges (20.9 um; SD 0.5) | -5.43 (-10.8) | -2.82 (-5.4) | -0.98 (-1.7) | -4.14 (-7.8) | -1.99 (-3.5) | -3.18 (-5.8) | -0.79 (-1.5) | -2.97 (-5.8) | -4.82 (-9.0) | -3.81 (-7.2) |
| closed share (0.081) | +0.45 (+1.0) | -0.66 (-2.2) | +0.15 (+0.4) | -0.12 (-0.3) | -0.09 (-0.2) | +0.05 (+0.1) | -0.76 (-3.0) | -0.45 (-1.5) | -0.05 (-0.1) | -0.54 (-1.8) |
| free ends per mm (20.1) | -0.26 (-0.7) | +0.08 (+0.3) | -2.17 (-5.2) | -0.93 (-2.9) | -2.24 (-6.1) | -1.85 (-5.0) | +0.86 (+2.5) | -0.06 (-0.2) | -1.10 (-3.0) | -0.28 (-0.9) |
| beading along strands (0.202) | +1.00 (+3.6) | +1.65 (+7.4) | -0.12 (-0.4) | -0.65 (-2.0) | +0.71 (+2.2) | +0.40 (+1.5) | +3.23 (+12.5) | +0.72 (+2.7) | -0.32 (-1.2) | +0.55 (+2.2) |
| bead correlation at 1 px (0.336) | +0.71 (+1.7) | -0.29 (-0.7) | +5.15 (+18.3) | +0.73 (+2.1) | +1.08 (+3.5) | +0.29 (+0.7) | +3.52 (+8.1) | +1.25 (+3.4) | +0.71 (+1.8) | +0.66 (+1.7) |
| cut for 15 mm/mm2 (0.315 W) | -0.49 (-4.4) | -0.45 (-4.0) | -0.23 (-2.6) | +0.53 (+4.7) | +0.22 (+2.0) | +0.20 (+2.1) | -1.30 (-8.0) | -0.45 (-4.0) | +0.15 (+1.7) | -0.27 (-2.8) |
| dimmest tenth of ridges over V (0.402) | -0.43 (-2.4) | -0.29 (-1.4) | +0.13 (+0.7) | +0.46 (+3.0) | +0.74 (+4.6) | +0.74 (+4.0) | -1.43 (-6.3) | -0.49 (-2.5) | +0.40 (+2.3) | -0.20 (-1.0) |
| in the cost: ridges over V (0.553) | -1.53 | -1.15 | -0.80 | -0.60 | -0.26 | -0.31 | -2.10 | -1.52 | -0.74 | -1.23 |
| in the cost: judge's beading (0.174; SD 0.007) | +1.26 | +3.54 | -1.85 | -1.16 | +1.68 | +1.32 | +2.37 | +1.01 | -0.15 | +1.16 |
| in the cost: grain of wide vessels (0.116) | -0.21 | -0.47 | -1.16 | -1.21 | -0.10 | +0.41 | +0.49 | -2.17 | -2.51 | -2.54 |
| in the cost: edge of wide vessels (20.5 um) | -1.83 | -1.56 | -1.48 | -1.45 | -1.31 | -1.74 | -1.01 | -1.47 | -1.88 | -1.64 |
| in the cost: V over W (0.940) | +1.27 | +1.38 | +0.59 | +1.71 | +1.20 | +0.52 | +1.63 | +1.73 | +1.26 | +1.53 |
| floor level (0.141 W) | -1.58 | -1.18 | -1.03 | -0.75 | -1.04 | -1.21 | -1.29 | -1.17 | -1.30 | -1.24 |
| floor grain (0.042 W) | -2.40 | -1.07 | -1.39 | -1.18 | -1.15 | -1.30 | -2.38 | -1.47 | -1.41 | -1.28 |

- **D17 against I1: mixed, not decided.** Treated alike (`ne`), D17 is nearer in the brightness of ridges (-0.74
  against -1.23), the judge's beading (-0.15 against +1.16), the closed share and the cut; I1 in the width of
  ridges (1.9 against 2.4 um too narrow) and the free ends (-0.28 against -1.10). Nothing separates them by a
  margin that the planted cases would allow one to read.
- **On the tracer's layouts the ridges are too narrow at the preset's smoothing under every form** (1.4 to 2.7 um,
  5 to 11 SE), as on OCTAGON's (1.4 to 1.9 um) and unlike the hand layouts of the Giarratano regions (+0.2 um
  under `vl`). Section 5 shows that this is the kind of layout: the same regions laid out by the tracer give
  ridges that are narrower than laid out by hand.
- Every form leaves the capillaries of the check scans too dim (0.3 to 2.1 SD), the edge of wide vessels 2.0 to
  3.7 um too sharp, V over W 0.5 to 1.7 SD too high, and the floor between the lines too low and too smooth
  (level -0.8 to -1.6 SD, grain -1.1 to -2.4 SD, with 1.2 to 3.2 SD too many black pixels): section 7.
- The grain of ROSE-1's wide vessels is 0.116 on the check scans and 0.097 on the fit scans: the statistic that
  should part the CV, the depth and the limit differs between two halves of one data set by more than the
  fits move it. No number should rest on it alone.

### 4.3 Triton, the 12 OCTAGON check eyes (tracer layouts; one seed a form)

| statistic (real mean) | spec | vl | fit W-D17 | fit W-I1 | fit W-light | fit LN-D17 | fit8 W-D17 | fit8 W-I1 | ne W-D17 | ne W-I1 |
|---|---|---|---|---|---|---|---|---|---|---|
| width of ridges (20.6 um) | -1.90 (-7.8) | -1.37 (-5.8) | +0.24 (+0.9) | +0.89 (+3.2) | +0.57 (+2.2) | +0.39 (+1.6) | +0.37 (+1.5) | +1.12 (+5.0) | -1.88 (-8.1) | -1.76 (-7.0) |
| closed share (0.164) | -0.87 (-3.1) | -1.88 (-6.0) | -2.09 (-7.1) | -2.57 (-8.8) | -1.15 (-4.3) | -1.90 (-6.0) | -2.13 (-6.8) | -2.05 (-6.4) | -1.37 (-4.9) | -1.48 (-4.8) |
| free ends per mm (24.0) | +2.15 (+8.8) | +3.10 (+12.7) | +3.50 (+10.2) | +3.67 (+10.7) | -0.14 (-0.4) | +3.04 (+8.8) | +3.47 (+9.2) | +2.41 (+9.3) | +2.60 (+9.4) | +2.49 (+10.1) |
| beading along strands (0.181) | +2.93 | +4.66 | +4.81 | +6.31 | +1.48 | +5.33 | +5.44 | +4.51 | +3.31 | +3.59 |
| bead correlation at 1 px (0.315) | +3.42 | +2.57 | +4.35 | +5.68 | +5.95 | +5.53 | +5.16 | +5.65 | +3.69 | +2.87 |
| cut for 15 mm/mm2 (0.330 W) | -0.29 (-2.0) | -0.77 (-5.0) | -1.80 (-9.8) | -2.52 (-11.7) | +0.31 (+2.0) | -1.80 (-10.4) | -2.01 (-13.1) | -1.05 (-6.4) | -0.54 (-3.6) | -0.25 (-1.7) |
| dimmest tenth of ridges over V (0.383) | +0.13 | -0.23 | -1.57 | -1.49 | +0.46 | -1.54 | -1.59 | -0.93 | -0.56 | +0.05 |
| in the cost: ridges over V (0.502) | +0.49 | +1.23 | +1.10 | +0.37 | +0.45 | +1.37 | +1.15 | +1.02 | +0.75 | +0.75 |
| in the cost: judge's beading (0.158) | -0.35 | +1.67 | -0.68 | -0.58 | -1.78 | +0.06 | -0.35 | -1.07 | -0.70 | +0.08 |
| in the cost: grain of wide vessels (0.060) | +0.79 | +1.29 | +0.19 | +0.30 | +0.62 | +1.26 | +0.15 | +1.15 | -0.01 | +0.25 |
| in the cost: edge of wide vessels (20.4 um) | -1.91 | -1.80 | -1.02 | -0.62 | -0.93 | -1.05 | -0.87 | -0.50 | -1.87 | -1.71 |
| in the cost: V over W (0.999) | -1.06 | -0.80 | +0.95 | +1.14 | +0.40 | -0.08 | +0.76 | +0.92 | -0.31 | -0.30 |

- **What every form misses alike is larger than what sets the forms apart.** At equal length of line the
  rendered beds are too open (closed share 0.05 to 0.12 for 0.16), have 2 to 4 SD too many free ends (28 to 31 per
  mm for 24) and bead 3 to 6 SD too much by the continuity measure, with too high a correlation: statistics of
  the lines' continuity on a tracer's layout whose lumens step from stretch to stretch. The judge's beading,
  which is in the cost, is met: the two measures of beading do not agree on what "as beaded as real" is.
- **D17 against I1: no difference that twelve eyes carry.** Treated alike (`ne`) they differ by under 0.3 SD
  in the width of ridges, the closed share, the free ends and the beading along strands; I1 is nearer in the
  judge's beading (+0.08 against -0.70), the bead correlation (+2.87 against +3.69) and the dimmest tenth of
  ridges (+0.05 against -0.56), D17 in the grain of wide vessels (-0.01 against +0.25).
- **The smoothing**: at the preset's the ridges are 1.6 to 1.9 um too narrow under every form and the edge of
  wide vessels 3.4 to 3.7 um too sharp; with D17's fitted +0.13 to +0.15 px the ridges are right. But the fits
  that take it need a CV of 0.42 to 0.55 for the judge's beading and then miss the cut for 15 mm/mm2 by 1 to 2.5 SD
  and the dimmest tenth of ridges by 0.9 to 1.6 SD (lines broken into bright beads), where the variant at the
  raw range's CV (0.28 to 0.30) has both right. Smoothing after the merge with a higher CV is not what the
  real pictures do.
- The light's form with its fitted tail under a capillary (0.21) is the nearest in the free ends, the closed
  share and the beading along strands and the farthest in the judge's beading and the bead correlation.
- The specification's preset as it stands is as near as any fitted form except in the widths (ridges -1.9 um,
  edge -3.7 um) and V over W (-1.06 SD, -8.1 SE).

### 4.4 The same choice on planted truths, on scans (the yardstick for 4.2 and 4.3)

The planted truths of the Triton, rendered on the 12 OCTAGON check layouts, against each form's fit to them
(`out/choose__octagon__self_w__A__planted.md`, `__B__planted.md`; miss in SDs between real eyes, in SEs of the 12 pairs):

| statistic kept out | A (truth D17): fit of W-D17 | A: fit of W-I1 | A: fit of LN-D17 | B (truth I1): fit of W-D17 | B: fit of W-I1 | B: fit of LN-D17 |
|---|---|---|---|---|---|---|
| width of ridges | -0.42 (-8.0) | +0.40 (+6.3) | +0.03 (+0.4) | -0.81 (-10.6) | +0.07 (+1.0) | -0.08 (-1.3) |
| closed share | -0.04 (-0.3) | +0.43 (+2.1) | +0.10 (+0.6) | +0.10 (+0.6) | +0.63 (+5.6) | +0.22 (+1.6) |
| free ends per mm | +0.74 (+6.6) | +0.08 (+0.5) | +0.19 (+1.3) | +1.28 (+5.0) | -0.40 (-1.9) | +0.65 (+3.2) |
| beading along strands | -0.02 (-0.1) | -0.38 (-1.5) | +0.37 (+1.3) | +0.67 (+3.7) | -1.57 (-6.1) | +0.98 (+6.1) |
| bead correlation at 1 px | -1.46 (-4.2) | +0.45 (+1.5) | -0.11 (-0.3) | -1.50 (-3.9) | -0.84 (-2.2) | -0.07 (-0.2) |
| cut for 15 mm/mm2 | -0.01 (-0.1) | -0.46 (-7.6) | -0.40 (-6.5) | -0.93 (-9.7) | +0.59 (+6.7) | -1.07 (-12.8) |
| dimmest tenth of ridges over V | -0.22 (-2.0) | -0.58 (-4.2) | -0.54 (-5.9) | -0.64 (-5.2) | +0.33 (+2.5) | -0.64 (-4.5) |

With a D17 truth the right form's fit is the nearer in five of the seven statistics and the farther in free
ends and bead correlation. With an I1 truth the right form's own fit misses its truth by 1.5 SD in the beading
and by 0.6 SD in the closed share and the cut, the wrong form's by 0.8 to 1.3 SD in width, cut and free ends: no
winner. **On scans too the choice does not return a planted form reliably, and a form's own fit misses its
own truth by up to 1.5 SD in a statistic kept out.** Against that yardstick: on the real check eyes D17 and I1
differ by 0.8 SD at most when treated alike (not decided), while every form misses the closed share
by 1.4 to 2.6 SD, the free ends by 2.2 to 3.7 SD and the beading along strands by 3 to 6 SD: more than a fit's
imprecision explains, so misses of the model or of the layouts, shared by all forms.

### 4.5 PLEX Elite, 6 AROMA check scans (tracer layouts; one seed a form)

Miss in SD (in SE of the six pairs): ridges over V (0.519): spec -3.43 (-19), vl -2.84 (-18), the fitted forms +0.5 to +1.9.
Judge's beading (0.170): spec +4.65, vl +3.51, fitted -0.3 to -3.4. Width of ridges (22.4 um): spec -5.3 (-6.7 um), vl -5.1,
fitted -3.0 to -3.6 (-3.7 to -4.5 um). Free ends per mm (19.8): spec and vl -6.5, fitted -7.5 to -8.2 (10 to 11 per mm
rendered). Gaps per run (0.449): -7.7 to -10 under every label. Dimmest tenth of ridges over V (0.393): spec -3.0,
fitted +1.3 to +3.3. Closed share (0.074): every label within 0.4 SD. D17 and I1 agree to 0.2 SD in every statistic.
**Nothing fits the PLEX Elite's check scans**: the presets as they stand are 3 SD too dim and 4 SD too beaded;
the fitted forms, with the constant on the edge of the box, are too bright, 4 um too narrow in their ridges
and far too continuous (half the free ends). The layouts are not good enough for this device (one depth in
a slab that holds three beds); the fit of section 3.3 is a record of that, not a set of numbers.

### 4.6 The verdict on the forms

- **Log-normal against Weibull (D4 against I2)**: decided for I2 where pictures can speak. AngioVue: highest cost
  in every fit, told from a Weibull truth in planted cases by cost and by the statistics kept out; PLEX Elite:
  highest cost again. Triton: the pictures cannot tell (P = 3 makes the two laws alike).
- **D17 against I1**: **the pictures do not decide**, and the planted cases say they cannot at this precision
  (sections 2 and 4.4). What was seen, for the record and not as a verdict: Giarratano check regions lean to I1
  (4.1); ROSE-1 check scans are mixed (4.2); OCTAGON check eyes and AROMA check scans show nothing (4.3, 4.5).
- **The form that follows the light**: not chosen. Its cost is no lower (AngioVue 5.0 to 5.2 against 3.0 to 7.0;
  Triton 0.95 to 1.57 against 0.46 to 1.32), it runs to the edges of its boxes on the Triton and the PLEX Elite, it
  leaves V over W 1.1 to 1.3 SD high on ROSE-1, and neither of its tail numbers is pinned. One thing it does that
  no other form does: on OCTAGON's check eyes its tail under capillaries brings the free ends to the real
  number (-0.14 SD where the others have +2.2 to +3.7). A lead for the continuity that every other form
  misses, not a form to adopt.
- **One fit answered differently for D17 and I1, and the check parts took it back.** With the correlation along
  depth held at the raw volume's 14 um, the AngioVue's fit scans accept D17 (cost +0.6) and reject I1 (cost +5.8,
  through the grain of wide vessels). Rendered on the check parts (`d14` in the choose files): on the regions
  both get worse than with 0 um (judge's beading -1.31 SD under D17, -0.48 under I1; cut +0.83 and +0.55), and on
  ROSE-1's check scans, whose wide vessels are grainier (0.116 against 0.097), 14 um brings I1's grain NEARER to
  real (-1.27 SD for -2.54) as well as D17's (-1.80 for -2.51). So that preference was the fit scans' grain of
  wide vessels and nothing more.

## 5. What every fitted number depends on

### 5.1 Hand layouts against the tracer's layouts (the AngioVue test that the Triton and PLEX fits hang on)

Two surfaces fitted separately cannot say whether the kinds agree (a region's cost pins the constant to a
factor of four). So the comparison was made directly: the SAME 21 Giarratano fit regions, the SAME numbers
and seeds, laid out by hand and by the tracer, both with lumens from ridge widths (`out/kind_bias__giarratano__self_w.md`;
tracer - hand, three labels, range; SDs between real regions; SEs of the 21 pairs):

| statistic | tracer - hand | in SD | in SE | hand against real (SD) | tracer against real (SD) |
|---|---|---|---|---|---|
| width of ridges | -1.25 to -1.35 um | -1.3 to -1.4 | -6.6 to -7.2 | +0.07 to +0.97 | -0.33 to -1.32 |
| ridges over W | -0.033 to -0.042 | -1.0 to -1.2 | -3.9 to -5.7 | -0.13 to -1.22 | -1.18 to -2.17 |
| judge's beading | +0.010 to +0.011 | +0.5 to +0.6 | +4.5 to +4.6 | -0.25 to +0.40 | +0.24 to +0.97 |
| bead correlation at 1 px | -0.035 to -0.042 | -1.1 to -1.3 | -4.7 to -6.5 | +1.30 to +3.39 | +0.15 to +2.28 |
| closed share at equal length | -0.017 to -0.037 | -0.3 to -0.6 | -3.1 to -4.1 | -0.16 to +0.34 | -0.21 to -0.42 |
| cut for 15 mm/mm2 | -0.018 to -0.023 W | -0.3 | -4.5 to -5.3 | -0.43 to +0.23 | -0.69 to -0.09 |
| floor level | -0.015 to -0.019 W | -0.6 to -0.7 | -6.3 to -7.6 | -0.30 to -0.49 | -1.00 to -1.08 |

**The two kinds of layout do not agree**, each row at 3 to 7 SE. The tracer draws 20.8 mm/mm2 where the hand drew
26.8: every line has fewer neighbours under its beam. **A fit on tracer layouts is therefore biased, by this
much**:
- it asks for **1.3 um of ridge width** that a hand layout does not ask for: +0.07 px of smoothing (0.2 px are
  3.5 um), or 2.2 um of beam;
- it asks for **brighter ridges by 0.035 to 0.04 W**, which on scans is what 0.8 to 1.8 um of lumen give: a constant
  that is **low by a factor of 1.3 to 2**;
- it asks for 0.01 less beading: a CV lower by a few hundredths.

Carried over to the fits above (an assumption: measured on 21 AngioVue regions, applied to scans and to another
device): of the Triton's fitted +0.13 px about +0.07 px is the tracer's; the AngioVue's constant from ROSE-1's
tracer layouts (0.18 to 0.23) stands for 0.24 to 0.46, the published 0.32 inside; the Triton's (0.46 to 0.68) for 0.6
and more, above the published 0.50. **So the tracer-layout fits of the Triton (and of the PLEX Elite) may be
believed for the law, the CV at the preset's smoothing and the order of the constant, not for the smoothing
and not for the constant to better than a factor of 2.**

ROSE-1's own hand layouts (thick strokes by area, 10.3 mm/mm2 of line) cannot carry a fit of the bed, but on four
fit scans they show one thing (`out/kind_bias__rose1__hand.md`): **with the hand's strokes, whose width changes
along a vessel, the edge of wide vessels is 1.6 to 2.0 um softer than with the tracer's pieces of one width, and
within 0.2 to 0.8 SD of real.** How a wide vessel is laid out moves the edge by as much as the whole miss of
section 3.

### 5.2 The lumen given to a traced line

Every thin lumen + 1 um, same numbers and seeds: on the regions ridges over W +0.016, cut +0.02 W, width +0.2 um,
beading along strands -0.011; on four ROSE-1 scans ridges over V +0.019 (D17) and +0.034 (I1), free ends -1.4 to -1.8
per mm, judge's beading -0.003. One unit of ln B is 1.3 to 1.4 SD of ROSE-1's ridges over V, so **the overlap
constant moves by a factor of 1.3 to 1.7 per um of assumed lumen** (stage 1: 0.11 per um at 0.32). One lumen of
6.5 um for every thin line (stage 1's first layouts) instead of lumens from ridge widths: ridges 2.6 to 2.7 um
narrower, 5.7 more free ends per mm, bead correlation -0.10: worth more than any choice of form.

### 5.3 What the soft edge of wide vessels is taken for (smoothing, beam, or the layout of the wide vessel)

- **Smoothing after the merge** (`smooth_px`). On ROSE-1's surfaces +0.1 px is +1.1 um of edge (+0.6 SD) at the price
  of 3.5 to 4.4 SD of the judge's beading and 2.5 to 3.4 SD of the grain of wide vessels: the edge cannot be bought
  with it, and the fit does not buy it (AngioVue +0.0 to +0.13 px; Triton +0.13 to +0.21 px with a CV that then
  leaves the raw range and breaks the cut and the dimmest tenth of ridges on the check eyes).
- **The beam** (in front of the speckle; D5: 8.6 um). Probed, not fitted (`out/beam_probe__*.md`). AngioVue regions on
  hand layouts: no more width is wanted (ridges 22.4 um for 21.1 already), and a wider beam costs beading too
  (refuted there). Triton, 5 eyes on tracer layouts: the real width of ridges is reached at about 12.5 um of beam
  for 0.009 of the judge's beading and 0.004 of the grain of wide vessels, where +0.13 px of smoothing costs 0.021
  and 0.020: **the same width for 0.4 of the beading and a fifth of the grain.** After taking off the tracer's
  1.3 um the Triton's missing width is 0.5 um, about 1 um of beam.
- **The layout of the wide vessel** (5.1): pieces of one lumen against strokes of changing width: 1.6 to 2.0 um.

So the declared fit's use of the edge of wide vessels to pin `smooth_px` does not stand, and **the CV depends on
that choice**: smoothing free, CV 0.54 to 0.90 (AngioVue) and 0.42 to 0.55 (Triton); smoothing at the preset's,
0.50 to 0.52 and 0.28 to 0.30, inside the raw ranges.

### 5.4 The correlation along depth, the limit, the kind of fit

- `speckle_depth_um` held at the raw volume's value instead of the pictures' minimum (0): AngioVue, 14 um: D17 costs
  0.6 to 0.9 more and takes CV 0.37 [0.31, 0.44] and B 0.27; I1 costs 5.0 to 5.8 more (grain of wide vessels +2.0 SD,
  V over W +1.9 SD). Triton, 4.2 um: nothing changes (CV 0.30 to 0.31). That difference between D17 and I1 rested
  on the noisiest statistic and did not survive the check parts (section 4.6): the pictures say nothing firm
  about the correlation along depth.
- `looks_max` free instead of 8: the AngioVue's D17 goes to 4 (the edge of the box; cost 4.7 for 6.9) and its CV
  from 0.90 to 0.66; nothing of that is carried by the check regions (section 4.1).
- The grain of ROSE-1's wide vessels, on which CV, depth and limit are told apart, is 0.097 on the fit scans and
  0.116 on the check scans.

## 6. Held against what was known before

| | AngioVue 3 mm | Triton 3 mm |
|---|---|---|
| published overlap constant | 0.32 | 0.50 |
| fitted here, D17 with I2 (limit held; variant) | 0.20 [0.09, 0.42]; 0.23 [0.12, 0.43] | 0.68 [0.38, 0.80]; 0.59 [0.40, 0.80] |
| fitted here, I1 with I2 (limit held; variant) | 0.18 [0.10, 0.35]; 0.19 [0.11, 0.40] | 0.46 [0.20, 0.80]; 0.48 [0.29, 0.77] |
| the renderer update on probe networks (I1 with I2) | 0.14 (falling from 0.32) | 0.40 |
| raw data's range of the CV for the estimator | 0.37 to 0.77 (one pair, split spectrum; 0.46 eleven bands, 0.56 four) | 0.25 to 0.39 (ratio, four repeats) |
| fitted CV, D17 / I1, smoothing free (limit held) | 0.90 (box) [0.36, 0.90] / 0.54 [0.32, 0.83] | 0.48 [0.33, 0.60] / 0.42 [0.31, 0.60] |
| fitted CV, D17 / I1, smoothing at the preset's (variant) | 0.52 [0.32, 0.60] / 0.50 [0.30, 0.55] | 0.30 [0.23, 0.36] / 0.28 [0.20, 0.35] |
| the renderer update's CV (I1 with I2) | 0.60 | 0.41 or more |
| P by the pictures | 1 (other values cost 1.2 to 4.9 more, except I1 with the smoothing free) | not decided (3 lower than 1 by 0.4 to 0.9 with the smoothing free; level with 1 in the variant) |

- **Published constants.** Both lie inside the intervals of D17 and of I1 on their devices. On the AngioVue the
  point estimates are lower (0.18 to 0.23 for 0.32) under BOTH counts of looks; on the Triton they straddle it
  (0.46 to 0.68 for 0.50). The intervals are a factor of 2 either way, and the constant moves with the lumen
  given to a traced line (section 5): these pictures neither confirm nor replace a published constant.
- **The renderer update's fit on probe networks.** Its AngioVue constant for I1 (0.14) is inside the intervals of
  I1 here (0.18 [0.10, 0.35]; 0.19 [0.11, 0.40]). Its CV (0.60) is inside the interval of I1 with the smoothing
  free (0.54 [0.32, 0.83]) and just above that of I1 with the smoothing at the preset's (0.50 [0.30, 0.55]). `vl` as
  it stands is within 3 SE of the Giarratano check regions in every statistic of the table of 4.1. **But the reading of its fall, "I1 paid back with the constant",
  is not borne out on real layouts**: D17's point value is as low there (0.20 to 0.23; its interval holds 0.32
  as I1's does). Real AngioVue
  capillaries are brighter against the plateau than a 6.5 um lumen under 0.32 gives, whichever count of looks;
  what is paid back is the lumen of a traced or drawn capillary, or the constant itself. On the Triton its
  constant (0.40) is inside the intervals of I1 as well; its CV (0.41) is inside the interval with the smoothing
  free (0.42 [0.31, 0.60]) and above the one with the smoothing at the preset's (0.28 [0.20, 0.35]), as it is above
  the raw range; there D17 does ask for the larger constant (0.59 to 0.68 against 0.46
  to 0.48), as the planted twins do.
- **The raw data's ranges of the CV.** With the smoothing at the preset's the fitted CVs sit inside the raw
  ranges on both devices (AngioVue 0.50 to 0.52; Triton 0.28 to 0.30). With the smoothing free they leave them
  upward on the Triton (0.42 to 0.55 against 0.25 to 0.39) and, under D17 with the limit held, on the AngioVue
  (the edge of the box, 0.90): the fit wants to leave the range exactly when it buys the soft edge of wide
  vessels with smoothing.
- **Beading against grain.** The update found real capillaries to bead more for the grain of wide vessels
  than the model does on probe networks (AngioVue 1.78 against 1.58). **On real layouts the two halves of ROSE-1
  answer differently, so the finding is neither confirmed nor refuted there.** Fit scans: real 0.177 / 0.097 =
  1.8, and nine of the eleven fits of the table of 3.1 leave the grain of the wide vessels 0.6 to 1.75 SD too
  high with the beading 0.1 to 0.9 SD under the real one (the update's direction). Check scans: real 0.174 /
  0.116 = 1.5, and the renderings have 1.5 to 2.0 under every label (the opposite direction, or none). The grain
  of the wide vessels differs between the two halves by 2 SDs between scans, more than the miss; why the
  halves differ was not looked at. On the Triton the fits of D17 and I1 meet both within 0.6 SD on the fit
  eyes; on the check eyes (real 0.158 / 0.060 = 2.6) the beading is 0.7 SD under to 0.1 over and the grain 0.0
  to 0.3 over, with I1 at the limit held 1.1 under and 1.2 over: the update's direction, small (stage 1's first
  look had seen the opposite miss with one lumen for every line).

## 7. The floor between the lines

**Question.** With real layouts: what does the real floor need, place by place as the slab thickens, and does
the model's own black point, or a mask on weak signal, make the growth of grain that the renderer update put
into `scale_per_um`?
**Run** (`code/floor.py`; `out/floor__rose1__self_w.md`, `out/floor__octagon__self_w.md`; 6 fit scans each, form I1 with the
limit held, one seed). Places, the same pixels for the real picture and every rendering (the zone and its
centre from the real picture; thickness by the renderer's profile round the zone): **core** of the pit (no
tissue of the slab, no vessel); **slope** inside the zone from 0.7 of its radius (12 to 80 % of the slab, no
vessel); **edge** outside the zone up to 1.6 radii and **ring** (0.5 to 1.4 mm, the whole slab), both only
BETWEEN the lines: 25 um and more from every line of the layout, 30 um from a wide vessel. Mean and SD over each
picture's own W; black = share of pixels at grey 0 or 1.
Variants of the noise: none; the specification's family (3.9) with version 1's numbers, and with three times
the cells per um; the update's `vl` (fewer cells, a scale that grows, `scale_per_um`), and `vl` with the growth
off; a cut that leaves a quarter of a cell's values above zero where the family leaves half (a mask on weak
signal, or a black point inside the noise), with the cells rescaled; the display's own black point (noise
lifted by 0.03 V, black point 0.03 V).

| mean, SD, black | core | slope | edge, between lines | ring, between lines | SD slope / core | SD ring / core |
|---|---|---|---|---|---|---|
| **AngioVue (ROSE-1), real** | 0.030, 0.041, 0.38 | 0.087, 0.068, 0.06 | 0.118, 0.078, 0.02 | 0.121, 0.088, 0.03 | **1.65** | **2.12** |
| no noise (the lines alone) | 0.001, 0.006, 0.99 | 0.000, 0.000, 1.00 | 0.000, 0.002, 0.99 | 0.001, 0.004, 0.98 | | |
| 3.9, version 1's numbers | 0.025, 0.035, 0.44 | 0.049, 0.041, 0.12 | 0.066, 0.041, 0.02 | 0.068, 0.041, 0.01 | 1.17 | 1.18 |
| 3.9, cells per um x 3 | 0.025, 0.035, 0.43 | 0.073, 0.044, 0.03 | 0.096, 0.043, 0.00 | 0.099, 0.042, 0.00 | 1.27 | 1.21 |
| cut 0.25 (mask or black point in the noise) | 0.027, 0.037, 0.42 | 0.050, 0.042, 0.13 | 0.066, 0.042, 0.03 | 0.068, 0.042, 0.02 | 1.13 | 1.13 |
| cut 0.25, cells per um x 3 | 0.028, 0.037, 0.42 | 0.074, 0.045, 0.03 | 0.096, 0.043, 0.00 | 0.099, 0.043, 0.00 | 1.22 | 1.16 |
| the display's black point | 0.026, 0.035, 0.44 | 0.051, 0.042, 0.12 | 0.068, 0.043, 0.02 | 0.070, 0.042, 0.01 | 1.19 | 1.19 |
| `vl` with the growth off | 0.025, 0.035, 0.44 | 0.037, 0.038, 0.24 | 0.048, 0.040, 0.11 | 0.049, 0.039, 0.10 | 1.09 | 1.13 |
| `vl` (scale_per_um 0.016) | 0.025, 0.035, 0.44 | 0.069, 0.074, 0.20 | 0.120, 0.097, 0.07 | 0.131, 0.102, 0.06 | 2.12 | 2.92 |
| **Triton (OCTAGON), real** | 0.027, 0.039, 0.41 | 0.069, 0.067, 0.16 | 0.097, 0.078, 0.10 | 0.144, 0.098, 0.04 | **1.74** | **2.53** |
| no noise (the lines alone) | 0.001, 0.004, 0.97 | 0.003, 0.006, 0.82 | 0.006, 0.010, 0.67 | 0.010, 0.015, 0.57 | | |
| 3.9, version 1's numbers | 0.022, 0.037, 0.46 | 0.085, 0.069, 0.11 | 0.124, 0.073, 0.02 | 0.129, 0.070, 0.01 | 1.86 | 1.91 |
| 3.9, cells per um x 3 | 0.023, 0.038, 0.46 | 0.133, 0.077, 0.02 | 0.180, 0.075, 0.00 | 0.185, 0.072, 0.00 | 2.04 | 1.92 |
| cut 0.25 | 0.024, 0.039, 0.45 | 0.084, 0.070, 0.13 | 0.123, 0.074, 0.03 | 0.128, 0.071, 0.02 | 1.79 | 1.82 |
| cut 0.25, cells per um x 3 | 0.025, 0.040, 0.45 | 0.133, 0.078, 0.03 | 0.180, 0.075, 0.00 | 0.185, 0.073, 0.00 | 1.95 | 1.82 |
| the display's black point | 0.023, 0.038, 0.47 | 0.087, 0.072, 0.11 | 0.128, 0.075, 0.02 | 0.133, 0.073, 0.01 | 1.89 | 1.93 |
| `vl` with the growth off | 0.022, 0.037, 0.47 | 0.072, 0.065, 0.16 | 0.107, 0.071, 0.04 | 0.111, 0.069, 0.03 | 1.78 | 1.88 |
| `vl` (scale_per_um 0.008) | 0.022, 0.037, 0.47 | 0.100, 0.096, 0.14 | 0.184, 0.123, 0.03 | 0.200, 0.125, 0.02 | 2.63 | 3.40 |

1. **What the real floor needs.** The lines of a real layout leave nothing between them: 25 um from every line
   a rendering without noise is black (0.001 W on the AngioVue; 0.010 W on the Triton with its +0.2 px of
   smoothing). So all of the real level between the lines (0.12 W and 0.14 W in the ring) and all of its spread
   (0.088 and 0.098 W) has to come from the floor's model, or from vessels that no layout holds. Against the
   thickness the real level goes 0.03, 0.09, 0.12, 0.12 W (AngioVue) and 0.03, 0.07, 0.10, 0.14 W (Triton), its SD
   0.041, 0.068, 0.078, 0.088 and 0.039, 0.067, 0.078, 0.098, and its black share 0.38, 0.06, 0.02, 0.03 and 0.41, 0.16,
   0.10, 0.04: the SD of the full slab is 2.1 and 2.5 times that of the pit's core.
2. **A cut does not make the growth, in the specification's family.** A mask on weak signal (it thins the
   cells) and a black point (it moves the cut) are the same operation there: a Laplace value has an
   exponential upper tail, and both multiply that tail by a constant, so the shown value depends on (cells x
   share above the cut) alone. The rows say it: "cut 0.25" and "the display's black point" are the family's
   own rows to within 0.004 W. With one scale the SD of the ring is 1.1 to 1.2 times the core's on the
   AngioVue and 1.8 to 1.9 times on the Triton, whatever the cut and the number of cells; more cells raise the
   level and empty the black share and leave the SD where it is.
3. **A scale that grows does make it, and overshoots.** `vl` gives 2.9 times (real 2.1) and 3.4 times (real 2.5);
   between the lines of the Triton's ring it is 0.200 +- 0.125 W for a real 0.144 +- 0.098, and on the AngioVue's
   vessel-free slope it has 0.20 of black pixels for a real 0.06. It was fitted on networks to the measure of
   the whole ring (level 0.18 W there, which it meets on real layouts too: 0.181 for 0.176), not to the places
   between the lines.
4. **The two devices differ in where the growth is.** On the Triton the family with one scale is right where
   there is tissue and no vessel (the slope: 0.085 +- 0.069 for a real 0.069 +- 0.067; SD ratio 1.86 for 1.74), and
   short only between the lines of the ring (SD 0.070 for 0.098). So there the growth of grain from pit to
   ring is not a growth of the noise with the thickness: it sits where the vessels are. Hypothesis, as stage
   1 and the raw volume's note on I4 had it: the dim tail of the bed and capillaries that neither hand nor
   tracer draws. On the AngioVue the family is too smooth already on the vessel-free slope (SD 0.041 to 0.044
   for 0.068; ratio 1.2 for 1.65): there the noise itself needs a spread that grows with the tissue, or another
   law of a cell than one with an exponential tail (the raw volume's mask made its growth on voxels whose law
   is wide, CV 0.65 to 1.5; not tried here).
5. **For the specification**: `scale_per_um` is no law of the instrument, and a cut cannot replace it in the
   family of 3.9. On the AngioVue something does have to grow with the tissue where there is no vessel; the
   update's 0.016 does it too strongly (the ring's SD a sixth too high, its ratio to the pit's a third, three
   times the black pixels on the slope). On the Triton the family with one scale is right on vessel-free
   tissue, and `scale_per_um` there stands in for what lies between the lines of the ring and is not in a
   layout: with it the measure of the whole ring is met (level 0.181 for 0.176, grain 0.048 for 0.054) and the
   places between the lines are 0.06 W too bright; without it the ring's measure falls to 0.133 and 0.034. It
   should be kept only as long as the networks lack that content, and not be called noise. Nothing was fitted
   here: one seed, six scans, one form.

## 8. As it would enter the specification

Kinds of evidence: **F** fitted here on pictures (the data named), **R** from the raw volume (the amendment of
19:05), **P** published, **K** kept as the specification has it because these pictures do not decide it.
`out/presets_fitted.json` holds every fit with its intervals.

### 8.1 Decisions

| decision | entry | evidence |
|---|---|---|
| D4, law of a look | **the mean of P Weibull variates (I2) replaces the log-normal law** | R; F on the AngioVue (the log-normal form has the highest cost in every fit, 9.3 against 3.0 to 5.0 and 4.3 against 2.4 to 3.2, and is told from a Weibull truth in planted cases). On the Triton the pictures cannot tell the two laws (planted cost 0.13, 0.24) |
| D17, count of looks of a thin lumen | **open: D17 and I1 both stay candidates, each with its own numbers; the form that follows the light is not adopted** | F: the cost does not tell D17 from I1 on any device (planted); the statistics kept out do not return a planted form on regions or on scans. Directions that must not be read as a verdict: I1 is nearer on the Giarratano check regions; ROSE-1's check scans are mixed; OCTAGON's show nothing; with 14 um along depth the AngioVue's fit scans prefer D17 and its check parts take that back (4.6). The light's form fits no better, runs to the edges of its boxes (Triton CV 0.60 and B 0.20; AngioVue B 0.11 to 0.17) and leaves V over W 1.1 to 1.3 SD high on ROSE-1; its tail under a capillary is not pinned (interval 0 to 0.4) |
| D3, overlap law | **kept; the published constants stay** | P; F does not contradict them (below) |
| D5, beam 8.6 um | kept for the AngioVue; **open for the Triton** | probe (not a fit): the Triton's ridges take their real width at about 12.5 um of beam on tracer layouts, about 10 um after the tracer's 1.3 um is taken off |
| `looks_max` | **8, K: a number of the device's output that these pictures do not decide** | F: interval = its box on both devices; planted 8 came back as 10 to 13 |
| `speckle_depth_um` | **K / R: not decided by pictures** | F: interval = its box; minimum at 0. With the raw volume's 14 um the AngioVue's D17 fits its fit scans nearly as well (cost + 0.6 to 0.9) with a CV of 0.37 to 0.42 and I1 does not (cost + 5.0 to 5.8); on the check parts that difference is gone (4.6). 4.2 um on the Triton changes nothing |
| `smooth_px` | **the presets' values stay (0.50 and 0.55); it is not to be fitted on the edge of wide vessels** | F: sections 3 and 5.3 |
| D8, the tail's weight by calibre | **R only; not fitted here** | acts in a superficial picture only under the light's form, where its two numbers are not pinned; the deep slab was not rendered |
| the floor, `scale_per_um` | **no law of the instrument; a cut does not replace it in the family of 3.9. AngioVue: something must grow with the tissue, 0.016 is too strong. Triton: the family with one scale is right on vessel-free tissue; `scale_per_um` stands in for content between the lines that layouts lack** | F: section 7 (six scans a device, one seed: a finding, not a fit) |

### 8.2 The numbers, per device and export

**`angiovue_3mm`, exports `rose1` and `giarratano`** (fitted on 10 of the 20 fit scans of the ROSE-1 training folder,
tracer layouts, numbers only, and on Giarratano regions 1 to 21, hand layouts; checked on regions 22 to 30 and on
the 10 ROSE-1 check scans):

| field | with D17 | with I1 | status |
|---|---|---|---|
| law, `speckle_pairs` | I2, P = 1 | I2, P = 1 | F: P 2 or 3 cost 1.2 to 4.9 more (under I1 only at the preset's smoothing) |
| `speckle_cv` | **0.52** [0.32, 0.60] | **0.50** [0.30, 0.55] | F, variant (smoothing at the preset's); inside the raw range 0.37 to 0.77. With the smoothing free: at the edge of the box (0.90) and 0.54 [0.32, 0.83]. With 14 um along depth: 0.37 [0.31, 0.44] |
| `overlap_b` | 0.23 [0.12, 0.43] fitted; **0.32 (published) stays** | 0.19 [0.11, 0.40] fitted; **0.32 stays** | F on tracer layouts, which read the constant low by a factor of 1.3 to 2: 0.24 to 0.46 after that. Moves by a factor of 1.3 to 1.7 per um of the lumen given to a traced line |
| `looks_max` | 8 | 8 | K (free, D17 goes to 4, the edge of the box) |
| `speckle_depth_um` | 0 or the raw volume's (then CV 0.37) | 0 | K / R |
| `smooth_px` | 0.50 | 0.50 | K: on hand layouts the ridges are right at the preset's under I1 (+0.2 um as `vl` stands, -0.25 um fitted) and 0.9 um narrow under D17 |

**`triton_3mm`, export `octagon`** (fitted on 10 of the 24 OCTAGON fit eyes, tracer layouts; checked on the 12 check
eyes):

| field | with D17 | with I1 | status |
|---|---|---|---|
| law, `speckle_pairs` | I2, P = 3 | I2, P = 3 | R; the pictures do not decide P (3 lower than 1 by 0.4 to 0.9 with the smoothing free, level in the variant) nor the law |
| `speckle_cv` | **0.30** [0.23, 0.36] | **0.28** [0.20, 0.35] | F, variant; inside the raw range 0.25 to 0.39. With the smoothing free (+0.15 to +0.20 px): 0.48 [0.33, 0.60] and 0.42 [0.31, 0.60], above the raw range, and the check eyes then lose the cut and the dimmest tenth of ridges |
| `overlap_b` | 0.59 [0.40, 0.80] fitted; **0.50 (published) stays** | 0.48 [0.29, 0.77] fitted; **0.50 stays** | F on tracer layouts (low by a factor of 1.3 to 2 if the AngioVue's bias carries over) |
| `looks_max` | 8 | 8 | K |
| `speckle_depth_um` | 0 to 4 | 0 to 4 | K / R: no effect |
| `smooth_px` | 0.55 | 0.55 | K: the tracer layouts ask for + 0.13 px, of which + 0.07 px is the tracer's; the rest is better given to the beam (probe) |

**`plex_3mm`, export `aroma`**: no entry. Six fit scans on tracer layouts with one depth; under every form the
constant and the CV lie on the lower edges of their boxes (0.20; 0.15 to 0.23) and nothing fits the check scans
(sections 3.3, 4.5). The preset keeps what it has (published 0.55; the update's numbers), marked as not fitted
on real layouts. What carries over: the log-normal law has the highest cost there too.

### 8.3 What a preset must not claim

1. That the pictures chose its count of looks.
2. That `looks_max`, `speckle_depth_um` or the tail's weight were fitted on pictures.
3. That `smooth_px` is pinned by the edge of wide vessels, or by the width of ridges on a tracer's layout
   (which is 1.3 um narrower than on a hand layout of the same region).
4. That its overlap constant is a constant of the device to better than a factor of 2: it moves by a factor
   of 1.3 to 1.7 per um of the lumen given to a traced capillary, and by 1.3 to 2 with the kind of layout.
5. That its CV was fitted free of the smoothing: 0.1 to 0.25 of CV hangs on what the soft edge is taken for.
6. That it gives the continuity of a real bed on a tracer's layout: at equal length of line every form is too
   open on the Triton (closed share 0.05 to 0.12 for 0.16) with 2 to 4 SD too many free ends.
7. That "as beaded as real" is one thing: the judge's beading (in the cost) is met where the beading along
   strands is 3 to 6 SD too high (Triton) or right (ROSE-1).
8. That the grain of wide vessels is known to 0.02: ROSE-1's is 0.097 on the fit scans and 0.116 on the check scans.
9. That `scale_per_um` is physics, or that a mask or a black point would do its work in the family of 3.9.

## 9. Still open, and what would close it

1. **D17 or I1.** Not decided by en face pictures with these layouts, and by the planted cases not decidable
   by them: the fits of the two differ by 0.6 to 1.2 um of ridge width, and 0.05 px of smoothing or 1 um of
   beam is as much. It needs either a width that is known beforehand (the point response of the device, from
   the makers or from a line phantom) or a raw volume of a commercial band in which a capillary's signal can
   be followed through depth. The one fit that answered differently for the two (14 um along depth: D17 yes, I1
   no) rested on the grain of wide vessels of the fit scans, and the check parts took it back (4.6).
2. **The width that is missing on tracer layouts** (ROSE-1 1.4 to 2.7 um, OCTAGON 1.6 to 1.9 um at the preset's
   smoothing). 1.3 um of it is the tracer's layout (measured on the AngioVue's regions). The rest: beam or
   smoothing; the beam is the cheaper place on the Triton (probe). A fit with the beam free, on hand layouts
   or on tracer layouts corrected for their bias, is stage 3's.
3. **The edge of wide vessels** (2 to 4 um too sharp under every form on the AngioVue and, at the preset's
   smoothing, on the Triton; 4 to 6 um on the PLEX Elite): the layout of a wide vessel as pieces
   of one lumen (ROSE-1's hand strokes give 1.6 to 2.0 um more), a wide lumen's own soft edge, or blur. Not
   separated.
4. **Beading of capillaries against grain of wide vessels on the AngioVue.** On ROSE-1's fit scans nearly every
   fit leaves capillaries too smooth for wide vessels that are too grainy (the renderer update's finding on
   networks), and no number of the model gives both. On the check scans, whose wide vessels are grainier (0.116
   against 0.097), that miss is gone or turned round (section 6). Why the two halves differ was not looked at;
   until it is, this is no finding on the device. What both halves share under nearly every label:
   capillaries too dim (ridges over V 0.3 to 2.1 SD low on the check scans) and wide vessels with too sharp an
   edge. Not explained.
5. **What every form misses alike on the Triton's check eyes**: beds too open at equal length, 2 to 4 SD too
   many free ends, runs a fifth too short, beading along strands 3 to 6 SD too high while the judge's beading
   is met. Layout (lumens that step from stretch to stretch; capillaries the tracer does not find) or
   instrument (a tail under capillaries, which the light's form has and which brings the free ends to the
   real number)? Not separated.
6. **The correlation along depth and the limit of looks**: the pictures do not pin them (planted). A design
   four times as large would halve the surfaces' share of the intervals; the grain of wide vessels would
   still differ by 0.02 between two halves of ROSE-1.
7. **The floor on the AngioVue**: what law of a cell gives a spread that grows with the tissue where there is
   no vessel (a cut does not, in the family of 3.9). And on both devices: what between the lines of the ring is
   vessel.
8. **PLEX Elite**: see section 3.3; six scans.

## 10. Not done

- No fit used more than 10 scans of a device (10 of 20 ROSE-1 fit scans, 10 of 24 OCTAGON fit eyes, 6 of 73 AROMA fit
  scans); the other fit scans were not rendered. The surfaces are polynomials through 80 renderings a form
  on scans (504 on regions): their noise is in every interval, and at the planted points the surface of the
  grain of wide vessels read 1.1 to 1.5 SD high four times of four (a response that bends more than its
  polynomial).
- The deep slab: nothing rendered; the tail that D8 casts into the slab below was not held against a deep
  picture; the tail's weight by calibre was not fitted.
- The beam was probed (two runs), not fitted; no fit has it as a free number.
- The planted test of the choice was run on the Giarratano check regions and the OCTAGON check eyes, not on
  ROSE-1's check scans and not for the PLEX Elite. No planted truths were made for the PLEX Elite at all.
- P was a free number with three levels in every fit; no separate run tested a planted P other than the
  start value.
- The lumen nuisance on scans was probed on 4 ROSE-1 scans at the fitted numbers, not carried through a fit.
  The tracer's bias was measured on the AngioVue's regions only and carried to scans and to the Triton by
  assumption.
- The floor: variants compared, nothing fitted; one seed; no mask with another law of a cell than Laplace.
- Two real acquisitions of one eye were not compared; the spread between acquisitions in every table is
  the model's.
- The makers' lateral resolutions (15 um, 20 um) are from memory and were not looked up.
- The fit code has no unit test of the bootstrap's coverage beyond the two planted truths per device and
  `test_surface.py`.

## 11. Files

All under `octa/forms/fit/` unless they begin with `octa/`.

- `log.md`: the running log (question, run, numbers, reading; UTC).
- `fit_answer.md`: this text. `out/presets_fitted.json`: every fit with its intervals, and the notes beside them.
- `code/`: `fitlib.py` (forms, boxes, the cost statistics, the design), `run_design.py` (renderings at the design
  points and the planted truths), `surface.py` (surfaces, cost, minimum, bootstrap), `fit_device.py` (the joint
  fit of a device), `tables.py`, `make_check_forms.py`, `run_check.py`, `choose.py` (check parts), `kind_bias.py`
  (two kinds of layout, or two lumens, at the same numbers), `sens.py`, `beam_probe.py`, `floor.py`, `aroma_prep.py`,
  `real_stats.py`, `presets.py` with `presets_notes.json`, `sheet.py`, `diag_surface.py`, `show_choose.py`; tests
  `test_fit.py`, `test_surface.py`; `probe_time.py`, `probe_measure.py`; `run.sh`, `spool.sh` with `jobs.txt` and
  `spool.log` (the queue: one job at a time, nice 15, one thread), `queue1.sh` (the first queue, replaced).
- `out/`: `test_fit.json`, `test_surface.json`, `colleague_tests_run.log`, `colleague_tests_before/`;
  `design__SET__KIND.jsonl` (Giarratano, OCTAGON, AROMA); `real__octagon.jsonl`, `real__aroma.jsonl`;
  `fit__DEVICE__TAG.json` and `.log` (tags `real`, `real_l8`, `real_noedge`, `A`, `B`, `A_l8`, `B_l8`, `real_noedge_d14`,
  `real_l8_d14`, `real_noedge_d4`, `regions_A_cvB`, `regions_B_cvB`, `A_first`); `tables__DEVICE.md`;
  `check_forms__DEVICE.json` (the numbers behind every label); `check__SET__KIND*.jsonl`;
  `choose__SET__KIND__TARGET*.md` and `.json` (every statistic and every pair of forms on the check parts);
  `kind_bias__SET__*.md` and `.json`; `sensitivities.json`; `beam_probe__SET__KIND.md`, `.json`, `.jsonl`;
  `floor__SET__KIND.md` and `.json`; `width_curve_plex.json`; `answer_part_*.md` (the parts of this text as they
  were written).
- `sheets/check_forms.png`: Giarratano check regions 22 to 25 and parts of two OCTAGON check eyes beside the
  renderings of their layouts under the specification's preset and the three fitted forms. No ROSE-1 picture.
- Added beside the colleague's layouts with the colleague's rule, nothing of the colleague's changed:
  `octa/forms/out/layouts/giarratano/*__self_w.npz` (30; the tracer's layouts of the regions with lumens from ridge
  widths; made by the colleague's `width_lumens.py apply giarratano self`, which also wrote
  `octa/forms/out/width_lumens_giarratano__self.json`) and `octa/forms/out/layouts/aroma/*__self_w.npz` (12 scans).
  The colleague's `out/test_forms_quick.json` and `out/test_layouts.json` were written again by the test runs
  (same checks; the copies from before are in `out/colleague_tests_before/`).
- **Everything that read ROSE-1 wrote under `octa/restricted/forms/fit/` and nowhere else as rows per scan**:
  `design__rose1__self_w.jsonl` (statistics of renderings of 10 fit scans), `real__rose1.jsonl` (statistics of the 30
  real training scans), `check__rose1__self_w.jsonl` (renderings of the 10 check scans),
  `check__rose1__self_w__kind.jsonl`, `check__rose1__hand__kind.jsonl` (4 fit scans), `floor__rose1__self_w.jsonl`
  (6 fit scans), and the `.log` files of those runs (progress lines). They hold numbers per scan; no image and
  no per-pixel array was written anywhere. In `octa/forms/fit/` ROSE-1 appears as means over scans and fitted
  numbers only (`fit__angiovue_3mm__*.json`, `choose__rose1__*.md`, `kind_bias__rose1__*.md`, `floor__rose1__self_w.md`,
  `tables__angiovue_3mm.md`, this text, the log). The ROSE-1 test folder, Giarratano's regions 31 to 55 and OCTA-500
  were not opened.
