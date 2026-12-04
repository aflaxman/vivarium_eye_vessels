# Running log: fitting the candidate forms on real layouts and choosing (stage 2 of 3)

Folder: `octa/forms/fit/` (code/, out/, sheets/, this log). The colleague's tool (`octa/forms/code/`) is called
and not changed. Everything that reads ROSE-1 writes under `octa/restricted/forms/fit/` and nowhere else; in
this folder ROSE-1 appears as numbers over scans (means, fitted numbers) only. Clock: UTC, 3 December. One
computation at a time, nice 15, one thread.

## 21:29 Start: what was read, what is on disk

- No `NOTE_FROM_THE_COORDINATOR_*` in `octa/forms/`. Machine: load 7.7 to 8.7 on four processors.
- Read: `design/NOTE_instrument_amendment_1905.md` (whole), the colleague's `tool_answer.md`, `log.md` and
  `code/README.md` (whole), `forms.py`, `stats.py`, `cases.py`, `run_planted.py`, `blind.py` (whole), the heads
  and the layout changes of `layouts.py`, `width_lumens.py`; the devices and the numbers of the new forms in
  `code/ref/octa_render_v2.py`; the renderer update's `out/fit_core_*.json` (chosen: AngioVue B 0.14, CV 0.60,
  P 1; Triton 0.40, 0.41, P 3, with P 1 at CV 0.47 costing 2.66 against 2.79; PLEX Elite 0.44, 0.30, P 1) and
  its log on the floor (`LOG.md`, "H2 holds": the family of 3.9 gives floor level 0.082 W and grain 0.022 where
  real AngioVue rings have 0.141 and 0.042; with `scale_per_um` 0.151 and 0.044).
- State of the renderer update: `update_final.md` still holds placeholders (@END@, @VBRIEF@); its
  `README_final.md` says a form "v" was measured beside `vl` and is not a form of the module. I use the fixed
  copy the tool was built on (`code/ref/octa_render_v2.py`, md5 07f75f0f).

## 21:34 The colleague's tests, run again

`code/run.sh test_forms.py quick` (236 s): 44 of 44 checks, 30 comparisons, 0 pixels differ, largest linear
difference 0.0 V. `code/run.sh test_layouts.py`: 9 of 9, the result file equal to the colleague's to the last
digit. (The two result files of the colleague were copied to `out/colleague_tests_before/` first; the log of my
run is `out/colleague_tests_run.log`.) The tool is what its answer says it is.

## 21:38 Times, and what they force

`code/probe_time.py`, `code/probe_measure.py`: a region costs 1.4 s of scene, 0.1 to 0.7 s an acquisition and 0.3 s
a measurement; a scan 17 s of scene, 0.5 to 2 s an acquisition and 3 s a measurement, of which 1.2 s are the bed
statistics of the continuity measures. A new CV with a correlation along depth, or under "follow", costs a
Monte Carlo of the unit V (2.5 to 4.5 s). With about two and a half hours of one shared processor, a fit that
renders every candidate on every scan is out of reach. So:

## 21:44 THE FIT, written down before any fit was made

**Method.** A response surface per set, form and statistic, built once, and everything else done on it.
1. *Design.* Per form a Latin hypercube of M points in the box of its free numbers (below). Every picture
   of the set is rendered at m of the M points (regions: 21 fit regions x 12 points of 84; scans: 10 fit scans
   spread over the fit part x 8 points of 40; the log-normal form, which has fewer free numbers, 8 of 56 and 5
   of 25). Every point is shared by three regions or two scans. One seed per point (1000 + its number).
   W-D17 and W-I1 have the same points. Only the judge's statistics are measured at design points
   (`fitlib.cost_measure`: the lines of `stats.measure` without the bed statistics; equal number for number).
2. *Surface.* For every statistic k: (rendered - real of the same picture) = a_i (one number per picture)
   + a polynomial of the second degree in the free numbers (all squares and products), by least squares.
   The miss of a form at a point theta is the mean of the a_i plus the polynomial, over the SD of the
   statistic between the real pictures of the whole fit part.
3. *Cost.* **cost(theta) = the sum over the statistics of the cost of (miss in SDs between real pictures)^2;
   no weights.** For a device with two sets (AngioVue: ROSE-1 scans and Giarratano regions) the sum runs over
   both sets with the same numbers. Statistics of the cost, chosen now:
   - scans: `ridge_over_V` (brightness of capillary ridges over the plateau), `ridge_beading_cv` (the judge's
     beading), `wide_grain_cv` (grain of wide vessels), `wide_edge_um` (edge of wide vessels: the blur),
     `V_over_W` (plateau over the picture's white);
   - regions: `ridge_over_W`, `ridge_beading_cv`.
   **Kept out of the cost, to test with on the check parts**: `closed_share`, `ridge_fwhm_um`, `ends_per_mm`,
   `bead_cv` (the continuity measure of beading: another code than the judge's), `bead_r1`, `gaps_per_run`,
   `gap_depth`, `cut_15`, `length_0.4`, `ridge_p10_over_V` / `_over_W`, `ridge_beading_r1`, `wide_grain_r1`,
   `wide_fwhm_um`. The floor (`floor_level`, `floor_grain`) is neither: it is the last question.
   Stage 1 found the width of ridges and the closed share to be what tells D17 from I1 at a refitted
   constant: both are kept out, and the blur is pinned by the edge of wide vessels, which needs scans. So a
   region alone does not pin the blur or the correlation along depth; for the AngioVue they come from the
   joint fit with ROSE-1.
4. *Minimum and interval.* The least cost in the box by a random search and a polish; the interval of every
   number from a bootstrap over the pictures (the pictures are drawn again, the surfaces fitted again, the
   minimum found again; 2.5 to 97.5 %). A number whose interval is the box is not decided.
5. *P* (variates behind a look) is a free number with the levels 1, 2, 3. Rule, the renderer update's: the
   estimator's start value (AngioVue 1, Triton 3, PLEX Elite 3) stays unless another P lowers the least cost
   by more than 1.
6. *Planted answers first.* Every design picture is also rendered under two planted truths at points that
   are not design points; the truths stand in for the real pictures and go through the same code. A fit
   that does not return them is not used.

**Forms and their free numbers** (`fitlib.FORMS`, `fitlib.BOX`):

| form | law of a look | looks | free on scans | free on regions |
|---|---|---|---|---|
| W-D17 | mean of P Weibull variates (I2) | D17, limit `looks_max` | cv, B, speckle_depth_um, smooth_px, looks_max, P | cv, B, depth, smooth, P (looks_max 8: not seen on a region) |
| W-I1 | the same | I1, limit `looks_max` | the same | the same |
| W-light | the same | the band's stretch law, no limit, tail down the slab ("follow"); the band's numbers fixed (AngioVue 0.4 + hypot(h, 10.7) / 6.9 um; Triton and PLEX 0.5 + hypot(h, 6) / 2.9 um), no further correlation along depth | cv, B, smooth, P, tail under a capillary (w_cap), a factor on the tail of vessels of 19 um and more (t_wide) | cv, B, smooth, P, w_cap |
| LN-D17 | log-normal (D4), as the specification stands | D17, limit 8, no correlation along depth | cv, B, smooth | cv, B, smooth |

Boxes: AngioVue cv 0.30 to 0.90 (raw data: 0.37 to 0.77), B 0.08 to 0.50 (on its logarithm), depth 0 to 22 um,
smooth_px the preset's + 0 to 0.40, looks_max 4 to 14, w_cap 0 to 0.40, t_wide 0.6 to 1.4; Triton and PLEX Elite cv
0.15 to 0.60 (raw: 0.25 to 0.39 and 0.41 to 0.46), B 0.20 to 0.80, depth 0 to 20 um; log-normal cv 0.25 to 0.75 and 0.12
to 0.50. On regions the lumen of every thin line is shifted by -1.5, 0 or +1.5 um as a further dimension
(a nuisance carried in the surface; the fit is read at 0 and at +-1 um).

**Floor and display**: those of stage 1 (`cases.display_of`: what the renderer update fitted for `vl` and the
export), the same for every form; only `smooth_px` moves.

**Layouts**: Giarratano hand_w (lumens from ridge widths), ROSE-1 self_w, OCTAGON self_w; the tracer's layouts
of the Giarratano regions with lumens from widths (to be made) for hand against self.

**Planted truths** (`run_design.TRUTHS`): AngioVue A = W-D17 at cv 0.55, B 0.27, depth 8 um, smooth + 0.15,
looks_max 8, P 1; B = W-I1 at cv 0.62, B 0.17, depth 13 um, smooth + 0.25, looks_max 8, P 1. Triton A = W-D17 at cv
0.36, B 0.45, depth 6, smooth + 0.15, P 3; B = W-I1 at cv 0.40, B 0.36, depth 10, smooth + 0.22, P 3.

**Tests of what I added** (`code/test_fit.py`, `out/test_fit.json`): 26 of 26. `cost_measure` equals
`stats.measure` in its 15 statistics on a region and a scan under each of the four forms; the unit V with
20,000 draws is within 0.4 % of `forms.unit_v` (1.6808 against 1.6838; 1.4829 against 1.4853); design points
lie in their boxes; W-D17 and W-I1 share theirs.

Running (21:44): `code/queue1.sh`: design runs on Giarratano hand_w (21 regions), ROSE-1 self_w (10 scans), OCTAGON
self_w (10 eyes).

## 21:57 The regions' design is in; what a region's cost statistics are worth (planted, before any real fit)

**Question**: do the surfaces of the 21 fit regions predict regions they have not seen, and does the fit return a
planted CV and constant from the two cost statistics of a region?
**Run**: `run_design.py giarratano hand_w n=21 m=12 mln=8` (550 s; 252 rows per Weibull form, 168 for the
log-normal one, 84 rows of the two truths); `diag_surface.py giarratano hand_w`; `fit_device.py angiovue_3mm
target=A sets=giarratano:hand_w fixed=depth:8,smooth:0.15,pairs:1` and the same for B (regions alone, with the
numbers a region cannot see held at the truth).
**Result.**
- Noise of one rendering against the spread between real regions: two seeds of one region differ by 0.55 to
  0.66 SD in `ridge_over_W` (SD between real regions 0.035), 0.38 to 0.56 SD in `ridge_beading_cv` (0.020), 0.5 to 0.6
  SD in `ridge_fwhm_um` (0.97 um). The whole box moves `ridge_over_W` by 1.2 SD, the beading by 1.6 SD, the width
  by 2.0 SD. Left-out regions (W-D17): first degree leaves 0.91 / 0.69 / 0.68 SD, with squares 0.91 / 0.67 / 0.67,
  with products 0.87 / 0.59 / 0.66: most of what a surface leaves is the noise of one rendering.
- Planted A (W-D17, CV 0.55, B 0.27): W-D17 returns CV 0.58 [0.45, 0.68] and B 0.19 [0.11, 0.44]; W-I1 fits the same
  pictures with CV 0.46 and B 0.23, the log-normal form with CV 0.59 and B 0.14, each at cost 0.
**Reading**: the truth lies inside both intervals, so the code is not wrong, but **the two cost statistics of a
region pin the constant to a factor of four only**, and every form reaches cost 0 on them (two statistics,
two numbers). A region's `ridge_over_W` is a weak statistic: W is the 83rd brightest pixel of a region on a
lattice of 84 grey levels. So for the AngioVue the constant will come from ROSE-1's scans; the regions add
the beading. I do not change the cost statistics after this (they were written down at 21:44); I add rows:
a second batch of 84 points for the regions (`batch=1`), which halves the variance of the surfaces. The degree
of each statistic's surface is now chosen by the error on left-out pictures (rendered rows only: the choice
does not see a target).

## 22:01 Found: stage 1's real statistics of the scans have no edge of wide vessels

`octa/forms/out/real__octagon.jsonl` and `real__rose1.jsonl` were written at 19:50 and 20:10, before `wide_edge_um`
became a statistic (20:20). The edge is in my cost, so the real scans are measured again with the tool as it
stands (`code/real_stats.py` -> `out/real__octagon.jsonl`; ROSE-1: `octa/restricted/forms/fit/real__rose1.jsonl`,
numbers per scan, restricted). The regions have no wide vessels; their file of stage 1 is used.
Queue (`code/spool.sh`, `code/jobs.txt`; one job at a time): ROSE-1 design (running, 137 s a scan), real ROSE-1,
second batch of the regions, AngioVue fits (planted A, planted B, real), OCTAGON design, real OCTAGON, Triton
fits. Written meanwhile and not yet run: `run_check.py`, `choose.py` (check parts), `floor.py`, `aroma_prep.py`.

## 22:05 A planted answer for the fit code alone

`code/test_surface.py` (`out/test_surface.json`): rows made up from known second-degree responses, a picture's own
offset and noise, for a set of 10 scans and a set of 21 regions with the dims of W-D17; the "real" pictures are
the responses at a planted point. 13 of 13: with little noise the joint fit returns CV 0.509 for 0.52, B 0.210 for
0.21, depth 9.0 for 9, smooth 0.221 for 0.22, looks_max 9.3 for 9.5 and the planted P; with the noise of real
renderings every planted number lies in its bootstrap interval. So the surfaces, the joint cost over two
sets, the rule for P and the bootstrap do what they say; what real layouts let them decide is the next entry.

## 22:13 The ROSE-1 design is in; a first joint planted fit for the AngioVue (before the regions' second batch)

**Run**: `run_design.py rose1 self_w n=10 m=8 mln=5` (10 fit scans: 80 rows per Weibull form, 50 for the log-normal
one, 10 rows per truth; 1,000 s; rows under `octa/restricted/forms/fit/`); `real_stats.py rose1` (30 scans);
`fit_device.py angiovue_3mm target=A boot=40 tag=A_first` (ROSE-1 scans and Giarratano regions together: seven
statistics; `out/fit__angiovue_3mm__A_first.json`).
**What the design moves** (seven scans in at the time, SD over the design rows against the SD between real
scans): ridges over V 0.058 against 0.052; judge's beading 0.036 against 0.0068; grain of wide vessels 0.036
against 0.0093; edge of wide vessels 1.8 um against 2.0; V over W 0.07 against 0.043. The real scans are very
alike in beading (0.180 +- 0.007), so one hundredth of beading is one and a half SDs of the cost.
**How good the surfaces are** (error on a left-out scan, in SDs between real scans; W-D17): ridges over V 0.19,
beading 0.69, grain of wide vessels 1.4 (whatever the degree: the noise of one rendering, few wide vessels in
a scan), edge 0.37, V over W 0.51; regions 0.87 and 0.59.
**Planted A** (W-D17: CV 0.55, B 0.27, depth 8 um, smooth + 0.15, looks_max 8, P 1), returned with 95 % intervals:

| form fitted | least cost | CV | B | depth (um) | smooth + | looks_max | P (cost at 1, 2, 3) |
|---|---|---|---|---|---|---|---|
| W-D17 (the planted form) | 0.01 | 0.58 [0.37, 0.78] | 0.28 [0.21, 0.44] | 0.5 [0, 17.6] | 0.10 [0.09, 0.19] | 12.8 [7.5, 13.9] | 1 (0.01, 0.09, 0.29) |
| W-I1 | 0.04 | 0.46 [0.39, 0.60] | 0.27 [0.14, 0.36] | 6.9 [0.4, 10.8] | 0.15 [0.10, 0.17] | 5.7 [4.8, 12.0] | 1 (0.04, 0.02, 0.02) |
| W-light | 0.13 | 0.56 [0.50, 0.81] | 0.38 [0.16, 0.42] | - | 0.10 [0.08, 0.17] | - (w_cap 0.40 at the box, t_wide 0.60 at the box) | 1 (0.13, 0.19, 0.22) |
| LN-D17 | 1.82 | 0.35 [0.34, 0.48] | 0.48 [0.28, 0.50] | - | 0.05 [0.04, 0.15] | - | - |

At the planted point itself the surface of W-D17 misses the planted pictures by +0.9 SD in the beading and
+1.5 SD in the grain of wide vessels of the scans (0.006 and 0.014 in the statistics' own units), under 0.3 SD
in the five others.
**Reading.** (1) The planted constant, blur and CV come back inside their intervals, the constant to a factor
of 1.5 either way, the blur to 0.05 px, the CV to +-0.2. (2) **The correlation along depth and the limit of
looks do not come back**: their intervals are most of their boxes, as stage 1 said they would be (CV, depth
and limit pull the same two statistics, and the grain of wide vessels is the noisiest statistic there is). (3)
**The cost cannot tell the forms**: I1 reaches cost 0.04 on pictures made with D17, with a lower CV and fewer
looks. That is by construction (seven statistics, five or six free numbers); the choice has to come from the
statistics kept out. (4) P: the costs at P 1, 2, 3 differ by 0.3 at most; by the rule the start value stays;
the pictures do not decide P. (5) The log-normal form with three free numbers is the only one that does not
reach the planted pictures (cost 1.8). So beside the fit with every number free I run one with looks_max held
at 8 (and the tail of wide vessels at the raw volume's), which is what a preset would take if the limit is
not decided.
Running: the regions' second batch; then the AngioVue fits (planted A, planted B, real; all free and with the
limit held), then the OCTAGON design.

## 22:26 AngioVue: the planted truths through the whole fit, then the real pictures

**Runs** (after the regions' second batch: 504 rows per Weibull form on 21 regions, 80 on 10 ROSE-1 scans):
`fit_device.py angiovue_3mm target=A|B|real` (every number free; bootstrap 150 / 150 / 200) and the same with
`fixed=lmax:8,twide:1` (tags `A_l8`, `B_l8`, `real_l8`); `tables.py angiovue_3mm` -> `out/tables__angiovue_3mm.md`
(all rows), `out/fit__angiovue_3mm__*.json`.

**Planted** (returned number and 95 % interval; in bold the form that was planted):

| truth | form fitted | cost | CV | B | depth (um) | smooth + (px) | looks_max |
|---|---|---|---|---|---|---|---|
| A: D17, 0.55, 0.27, 8, 0.15, 8 | **W-D17** | 0.01 | 0.58 [0.35, 0.67] | 0.28 [0.20, 0.47] | 0.8 [0, 20.6] | 0.10 [0.07, 0.17] | 12.8 [8.2, 14] |
| | W-I1 | 0.00 | 0.57 [0.33, 0.60] | 0.16 [0.14, 0.38] | 2.4 [0.6, 20.6] | 0.12 [0.09, 0.16] | 10.8 [5.1, 12.6] |
| | W-light | 0.22 | 0.61 [0.49, 0.77] | 0.29 [0.20, 0.42] | - | 0.10 [0.06, 0.16] | - |
| | LN-D17 | 1.71 | 0.38 [0.35, 0.49] | 0.45 [0.30, 0.50] | - | 0.07 [0.03, 0.14] | - |
| A, limit held at 8 | **W-D17** | 0.13 | 0.58 [0.43, 0.90] | 0.29 [0.13, 0.39] | 0.7 [0, 13.3] | 0.15 [0.11, 0.23] | (8) |
| | W-I1 | 0.07 | 0.53 [0.35, 0.66] | 0.18 [0.14, 0.33] | 3.5 [0, 17.8] | 0.14 [0.10, 0.20] | (8) |
| B: I1, 0.62, 0.17, 13, 0.25, 8 | W-D17 | 0.02 | 0.59 [0.52, 0.84] | 0.26 [0.16, 0.39] | 13.8 [1.9, 22] | 0.22 [0.18, 0.28] | 13.3 [7.5, 14] |
| | **W-I1** | 0.11 | 0.59 [0.46, 0.78] | 0.15 [0.12, 0.44] | 12.9 [0, 20.9] | 0.22 [0.18, 0.27] | 11.9 [5.0, 12.5] |
| | W-light | 0.12 | 0.84 [0.75, 0.90] | 0.20 [0.15, 0.29] | - | 0.23 [0.19, 0.26] | - |
| | LN-D17 | 1.85 | 0.67 [0.52, 0.74] | 0.50 [0.26, 0.50] | - | 0.30 [0.18, 0.35] | - |
| B, limit held at 8 | W-D17 | 0.61 | 0.59 [0.54, 0.89] | 0.28 [0.18, 0.49] | 8.8 [0, 16.8] | 0.22 [0.19, 0.30] | (8) |
| | **W-I1** | 0.29 | 0.55 [0.41, 0.83] | 0.20 [0.13, 0.50] | 9.8 [0, 21.6] | 0.20 [0.15, 0.29] | (8) |

P: the costs at P 1, 2, 3 differ by 0.4 at most with every number free (0.01, 0.09, 0.38 for the planted form of A);
the planted P 1 stays by the rule. With the limit held the planted form of A has 0.13, 0.58, 1.66.
**Reading of the planted cases.** What comes back: the constant (inside the interval both times; the interval is
a factor of 1.5 to 2.5 either way), the blur (to 0.05 to 0.1 px; with every number free the planted 0.15 lies
on the edge of the interval and the estimate is 0.05 low), the CV (to +-0.2). What does not: the correlation along
depth (0.8 um returned for 8; intervals of 13 to 21 um), the limit of looks (12.8 for 8, interval [8.2, 14]: the
truth lies a hair outside it). The wrong form reaches the planted pictures as well as the right one (cost 0.00
against 0.01; 0.02 against 0.11): **the cost does not tell D17 from I1, with the limit free or held.** I1 on a
D17 truth takes a constant of 0.16 for 0.27; D17 on an I1 truth 0.26 for 0.17: a factor of 1.6 to 1.7, where stage 1's
matched constant was a factor of 2.0. The log-normal form with three free numbers is told from both (cost 1.7,
1.85). The form that follows the light fits a D17 or I1 truth to 0.1 to 0.2.

**Real pictures** (10 ROSE-1 fit scans, tracer layouts with lumens from widths; 21 Giarratano fit regions, hand
layouts with lumens from widths):

| form | cost | CV | B | depth (um) | smooth + (px) | looks_max | other | P (cost at 1, 2, 3) |
|---|---|---|---|---|---|---|---|---|
| W-D17 | 4.68 | 0.66 [0.38, 0.90] | 0.22 [0.08, 0.39] | 0.3 [0, 22] | 0.13 [0.01, 0.28] | 4 [4, 14] (at the box in 60 % of the draws) | | 1 (4.68, 5.84, 6.21) |
| W-I1 | 3.01 | 0.32 [0.30, 0.90] | 0.27 [0.09, 0.48] | 22 [0, 22] | 0.02 [0, 0.25] | 11.9 [4, 14] | | 3 (4.03, 4.16, 3.01) |
| W-light | 5.01 | 0.75 [0.61, 0.90] | 0.14 [0.08, 0.24] | - | 0.05 [0, 0.14] | - | w_cap 0.18 [0, 0.39]; t_wide 0.71 [0.6, 1.28] | 1 (5.01, 5.01, 5.29) |
| LN-D17 | 9.34 | 0.52 [0.48, 0.65] | 0.15 [0.08, 0.23] | - | 0.01 [0, 0.09] | - | | - |
| W-D17, limit 8 | 6.91 | 0.90 [0.36, 0.90] (the box) | 0.20 [0.09, 0.42] | 0 [0, 22] | 0.10 [0, 0.23] | (8) | | 1 (6.91, 8.93, 11.01) |
| W-I1, limit 8 | 7.00 | 0.54 [0.32, 0.84] | 0.18 [0.10, 0.35] | 0 [0, 22] | 0.02 [0, 0.15] | (8) | | 1 (7.00, 9.68, 6.93) |
| W-light, tail of wide vessels as raw | 5.22 | 0.80 [0.64, 0.90] | 0.11 [0.08, 0.21] | - | 0.07 [0.02, 0.14] | - | w_cap 0.12 [0, 0.37] | 1 (5.22, 5.20, 5.43) |

Misses at the minimum, in SDs between real pictures (ROSE-1: ridges over V, beading, grain of wide vessels, edge
of wide vessels, V over W; Giarratano: ridges over W, beading): W-D17 -0.71, -0.36, +0.70, **-1.37**, -0.33; -0.22,
**-1.24**. W-I1 -0.17, +0.13, +0.05, **-1.52**, +0.49; +0.22, -0.61. W-light -0.01, -0.16, +0.58, **-1.67**, **+1.28**; +0.35,
-0.30. LN-D17 -0.31, -0.85, **+1.75**, **-2.15**, +0.87; +0.05, -0.31.
**Reading.**
1. **No form reaches the real pictures.** The planted truths were reached to 0.0 to 0.3; the real pictures leave
   3.0 to 9.3. What every form misses is the edge of wide vessels: real edges are 2.7 to 4.2 um softer (1.4 to 2.1 SD
   of 2.0 um) although the smoothing is free. The fit does not take the smoothing that the edge asks for
   (+0.0 to +0.13 px fitted; stage 1 saw +0.2 px close the edge on the Triton), because smoothing after the merge
   takes the beading, the brightness of ridges and the grain with it, and those are already short. So **in
   this model the edge of wide vessels and the beading of capillaries cannot both be had**: a miss of the form
   of the blur or of the wide lumen's edge, shared by all four forms, and larger than what sets them apart.
   Hypothesis (to be probed: `code/beam_probe.py`): the softness is in front of the speckle (a wider beam, or
   a lumen whose edge is soft in flow), not behind it.
2. The constant: every interval holds 0.14 to 0.23. The published 0.32 lies inside the intervals of W-D17 and
   W-I1 and outside those of the light's form and the log-normal form. I1 does not ask for a lower constant
   than D17 on real layouts (0.27 and 0.18 against 0.22 and 0.20): the fall to 0.14 that the renderer update
   saw on probe networks is not asked for here.
3. The CV: with D17 0.66 inside the raw range (0.37 to 0.77), and at the edge of the box (0.90: it wants to leave)
   when the limit is held at 8; with I1 0.32 to 0.54 (the lower one below the raw range, with P 3 and the largest
   correlation along depth of the box: another corner of the same valley); the light's form 0.75 to 0.80,
   the top of the raw range. The intervals are most of the box: the pictures pin the CV to +-0.25 at best.
4. Correlation along depth and limit of looks: not decided (intervals are the boxes), as planted cases said.
   The real pictures pull the limit down under D17 (4, the edge of the box; cost 4.7 against 6.9 at 8): what
   they ask for is less grain on wide vessels (+0.7 to +1.4 SD too much) with more beading on capillaries.
5. P: under D17 P 1 is lower than P 2 and 3 by 1.2 to 4.1: the start value stays and is the pictures' own.
   Under I1 P 3 is lower by 1.02 with every number free and by 0.07 with the limit held: not decided.
6. The log-normal form (three free numbers, as the specification stands) is the worst by the cost: 9.3.
Running: the check of the Giarratano regions 22 to 30 (forms fitted to real pictures and to the two truths).

## 22:28 The check of the Giarratano regions 22 to 30: real pictures, and first the planted truths

**Question**: do the statistics that were kept out of the cost tell the forms apart on regions that were not
fitted on? Asked first of planted truths, where the answer is known.
**Run**: `make_check_forms.py angiovue_3mm extra=fit8:real_l8` (`out/check_forms__angiovue_3mm.json`: the numbers of
every label); `run_check.py giarratano hand_w part=check labels=all seeds=3 truth_seeds=11,12` (9 regions, 22
labels, whole of `stats.measure`; 150 s); `choose.py giarratano hand_w target=real|A|B` ->
`out/choose__giarratano__hand_w__real.md`, `__A.md`, `__B.md` (every statistic, every pair of forms).
**Planted** (the planted truth rendered on the check layouts against every form's fit to it; miss in SDs
between real regions, and in SEs of the nine pairs):

| statistic kept out | A (truth D17): fit of W-D17 | A: fit of W-I1 | B (truth I1): fit of W-D17 | B: fit of W-I1 |
|---|---|---|---|---|
| width of ridges | -0.77 SD (-5.6 SE) | +0.46 (+3.3) | -0.83 (-10.2) | -0.20 (-2.3) |
| closed share at equal length | -0.14 (-0.8) | -0.46 (-2.3) | -0.09 (-0.5) | -0.28 (-1.8) |
| free ends per mm | +0.46 (+4.2) | +0.24 (+2.8) | +0.13 (+1.3) | +0.20 (+1.9) |
| beading along strands | +0.14 (+1.1) | -0.04 (-0.2) | -0.12 (-1.3) | -0.11 (-0.9) |
| bead correlation at 1 px | -0.66 (-2.7) | -0.35 (-1.4) | -0.06 (-0.3) | -0.25 (-1.0) |
| cut for 15 mm/mm2 | +0.14 (+4.1) | +0.23 (+7.3) | +0.18 (+4.0) | +0.22 (+4.9) |
| length at 0.4 W | +0.21 (+4.7) | +0.41 (+6.4) | +0.30 (+3.6) | +0.38 (+4.2) |
| dimmest tenth of ridges over W | +0.17 (+1.7) | +0.34 (+4.1) | +0.16 (+1.4) | +0.39 (+2.7) |

**Reading of the planted cases: the choice does not return the planted form.** With a D17 truth the fit of
the right form misses the width of ridges by -0.77 SD and the fit of the wrong form by +0.46 SD; with an I1
truth the wrong form misses by -0.83 and the right one by -0.20. The fits of D17 do have ridges 0.6 to 1.2 um
narrower than the fits of I1 (stage 1's finding), but a fitted blur that is off by 0.05 px, well inside
its interval, moves the width by as much, so the right form's own fit misses the truth at 4 to 10 SE in the
same statistics. The log-normal form is told from a Weibull truth (width -2.1 SD, closed share +1.1 SD, beading
+0.3 to +0.9 SD). So on regions, with this precision of the fit: **the log-normal law can be rejected, D17
against I1 cannot be decided by the statistics kept out.**

**Real pictures** (regions 22 to 30; miss in SD, in SE of the nine pairs; `fit`: every number free; `fit8`: limit
of looks held at 8; `spec`: the specification's preset as it stands; `vl`: the renderer update's as it stands):

| statistic (real mean) | spec | vl | fit W-D17 | fit W-I1 | fit W-light | fit LN-D17 | fit8 W-D17 | fit8 W-I1 |
|---|---|---|---|---|---|---|---|---|
| width of ridges (20.2 um) | -1.41 (-5.4) | +0.22 (+0.9) | +1.31 (+4.8) | -0.58 (-3.2) | +0.68 (+3.3) | +0.11 (+0.5) | +0.98 (+3.8) | +0.17 (+0.7) |
| closed share (0.061) | +1.36 (+3.0) | -0.06 (-0.5) | +0.64 (+2.1) | +0.73 (+2.0) | +0.11 (+1.1) | +0.64 (+2.2) | +0.07 (+0.3) | +0.15 (+1.0) |
| free ends per mm (22.4) | -0.32 (-1.2) | -0.18 (-0.8) | -1.19 (-5.1) | -0.47 (-2.1) | -0.65 (-4.1) | -0.54 (-2.9) | -0.35 (-1.1) | -0.32 (-1.4) |
| beading along strands (0.214) | -0.34 (-0.9) | -0.13 (-0.4) | -0.94 (-2.2) | -1.10 (-3.2) | -0.79 (-2.1) | -0.77 (-2.0) | +0.61 (+1.9) | -0.49 (-1.4) |
| bead correlation at 1 px (0.330) | +0.84 (+1.2) | +0.46 (+0.6) | +3.87 (+4.9) | +1.15 (+1.6) | +0.70 (+0.9) | +0.61 (+0.8) | +2.59 (+3.8) | +1.51 (+1.9) |
| cut for 15 mm/mm2 (0.356 W) | +0.14 (+0.8) | +0.24 (+1.7) | +0.23 (+2.0) | +0.88 (+7.4) | +0.72 (+6.3) | +0.53 (+4.0) | -0.27 (-1.2) | +0.30 (+2.1) |
| length at 0.4 W (13.5) | 0.00 (0.0) | +0.19 (+1.6) | +0.29 (+3.3) | +1.54 (+16.2) | +1.28 (+11.1) | +0.98 (+8.8) | -0.88 (-3.7) | +0.33 (+2.9) |
| in the cost: ridges over W (0.620) | -1.39 (-2.7) | -1.00 (-1.9) | -0.84 (-1.3) | +0.16 (+0.3) | +0.11 (+0.3) | -0.35 (-0.9) | -1.92 (-3.2) | -0.88 (-1.7) |
| in the cost: judge's beading (0.180) | -0.14 (-0.6) | +0.45 (+2.1) | -1.42 (-7.0) | -1.04 (-4.3) | -0.41 (-1.8) | -0.27 (-1.3) | +0.12 (+0.6) | -0.34 (-1.7) |
| floor grain (0.046 W) | -1.63 | -1.15 | -1.93 | -0.95 | -1.41 | -1.56 | -1.22 | -1.55 |

**Reading** (no form is chosen by it; the planted cases forbid that).
1. Two forms are within 3 SE of the real check regions in every statistic above: **the update's `vl` as it
   stands (I1, CV 0.60, B 0.14, preset blur) and I1 fitted with the limit held (CV 0.54, B 0.18, +0.02 px)**.
   Both fits of D17 have ridges 1.0 to 1.3 um too wide and a bead correlation 2.6 to 3.9 SD too high: they
   took +0.10 to +0.13 px of smoothing for the edge of ROSE-1's wide vessels, and the regions do not bear it.
2. The specification's preset as it stands: ridges 1.4 um too narrow and the bed too closed (+0.09, 3.0 SE);
   the rest within 3 SE.
3. The fits with every number free went to corners of the box (D17: limit 4; I1: P 3, CV 0.32, 22 um along
   depth) and are worse on the check regions than the fits with the limit held, in beading (-1.0 to -1.4 SD)
   and in length of line: more free numbers than the pictures pin, fitted to the scans' grain of wide
   vessels, and the regions pay for it.
4. Floor grain: 1 to 2 SD too low under every form (0.036 to 0.041 against 0.046 W): the floor, for later.
Running: a probe of the beam on the regions; then the OCTAGON design.

## 22:31 A probe of the beam on the regions: refuted

**Question**: every form leaves the edge of ROSE-1's wide vessels 2.7 to 4.2 um too sharp, and smoothing after
the merge costs the beading. Is the softness in front of the speckle, in the beam (8.6 um, D5)?
**Run**: `beam_probe.py giarratano hand_w fit:W-D17 seeds=2 beams=8.6,12,16` (21 fit regions; the tool's constant set
for the run, the colleague's file untouched; `out/beam_probe__giarratano__hand_w.md`).
**Result** (real | beam 8.6 | 12 | 16 um): width of ridges 21.1 | 22.4 | 24.5 | 27.1 um; judge's beading 0.169 | 0.146 |
0.136 | 0.126; beading along strands 0.200 | 0.186 | 0.174 | 0.162; bead correlation 0.34 | 0.48 | 0.50 | 0.53; free ends
per mm 21.8 | 16.6 | 15.1 | 14.1.
**Reading**: refuted. A wider beam costs the beading as well and widens the ridges of capillaries by 2 um for
every 3.4 um of beam, and on these layouts the ridges are not too narrow to begin with (22.4 against 21.1 um
under this fit, which carries +0.13 px of smoothing; +0.2 um under `vl` at the preset's blur on the check
regions). So the capillaries of the regions ask for no more blur of either kind, and the soft edge belongs
to the wide vessels alone. **Hypothesis (not tested): a wide lumen has a soft edge of its own** (slow flow near
the wall, where the response is not saturated: D6 holds in the core of a wide lumen, not at its wall); the
specification models a wide lumen as a disc of saturated flow. Consequence for the fit: the edge of wide
vessels is no clean handle on `smooth_px`. I keep the cost as it was written down, and add ONE variant that
was decided after seeing this, to be read beside the declared fit and not in its place: the edge of wide
vessels out of the cost, the smoothing held at the preset's, the limit of looks at 8 (tag `real_noedge`).

## 22:45 AngioVue again without the edge of wide vessels (the variant decided after the fact), and its check

**Run**: `fit_device.py angiovue_3mm target=real fixed=lmax:8,twide:1,smooth:0 drop=wide_edge_um tag=real_noedge` (six
statistics; CV, constant, depth and P free); `run_check.py giarratano hand_w part=check labels=ne:...`; `choose.py`.
**Result.**

| form | cost | CV | B | depth (um) | other | P (cost at 1, 2, 3) |
|---|---|---|---|---|---|---|
| W-D17 | 2.77 | 0.52 [0.32, 0.61] | 0.23 [0.12, 0.43] | 0 [0, 22] | | 1 (2.77, 4.87, 6.92) |
| W-I1 | 3.16 | 0.50 [0.30, 0.55] | 0.19 [0.11, 0.40] | 0 [0, 22] | | 1 (3.16, 8.05, 6.24) |
| W-light | 2.37 | 0.63 [0.53, 0.75] | 0.17 [0.13, 0.24] | - | w_cap 0.34 [0, 0.40] | 1 (2.37, 2.37, 1.72) |
| LN-D17 | 4.32 | 0.50 [0.47, 0.53] | 0.16 [0.11, 0.23] | - | | - |

Misses left (ROSE-1 ridges over V, beading, grain of wide vessels, V over W; Giarratano ridges over W, beading):
W-D17 -0.59, -0.57, +1.01, +0.61; +0.19, -0.81. W-I1 -1.27, -0.46, +0.71, +0.83; -0.22, -0.34. W-light +0.15, +0.37, -0.04,
+1.11; +0.80, -0.57. LN-D17 -0.25, -0.83, +1.66, +0.85; +0.12, -0.28.
On the check regions (miss in SD, in SE): width of ridges W-D17 -0.91 (-3.5), W-I1 -0.25 (-0.9), W-light -0.44 (-2.4),
LN -0.21 (-0.9); closed share +0.84 (+2.2), +0.37 (+1.7), +0.44 (+1.9), +0.68 (+2.3); beading along strands -1.01
(-2.6), -0.65 (-1.8), -1.19 (-3.4), -0.79 (-2.1); judge's beading -0.80 (-3.3), -0.39 (-1.8), -0.51 (-2.2), -0.22 (-1.0);
length at 0.4 W +0.96 (+10.1), +0.55 (+5.4), +1.76 (+9.8), +1.01 (+8.6); cut +0.54 (+4.8), +0.39 (+3.0), +0.95 (+6.6),
+0.53 (+4.1); bead correlation +1.0 (+1.2), +0.9 (+1.1), -0.3, +0.3.
**Reading.** With the smoothing held at the preset's and the edge left out, D17 and I1 take the same CV
(0.52 and 0.50: the middle of the raw range, between the 0.46 of eleven overlapping bands and the 0.56 of four)
and constants of 0.23 and 0.19, both intervals holding 0.14 and 0.32. P 1 is now the pictures' own under both
(P 2 or 3 costs 2 to 5 more). On the check regions I1 is nearer than D17 in every statistic kept out (ridges
0.25 um too narrow against 0.9 um; closed share +0.37 against +0.84 SD), which is the direction the planted
cases give for a D17 fitted to an I1 truth, but only two of D17's misses pass 3 SE beside the length of
line, and the length of line is too long under every form (the layouts' lumens). What every form leaves on
ROSE-1: capillaries a little too dim and too smooth for wide vessels that are too grainy (the renderer
update's finding on probe networks, 1.78 against 1.58, seen again on real layouts: real 0.180 / 0.095 = 1.9).

## 22:48 Triton: planted truths, then OCTAGON

**Runs**: `run_design.py octagon self_w n=10 m=8 mln=5` (10 fit eyes, one per age group and side in turn; 690 s);
`real_stats.py octagon`; `fit_device.py triton_3mm target=A|B|real`, `real` with `fixed=lmax:8,twide:1` (`real_l8`) and the
variant `real_noedge`; `out/tables__triton_3mm.md`, `out/fit__triton_3mm__*.json`. No note from the coordinator
before these fits. Five statistics; one set.
**Planted** (truths with P 3):

| truth | form fitted | cost | CV | B | depth | smooth + | looks_max |
|---|---|---|---|---|---|---|---|
| A: D17, 0.36, 0.45, 6 um, 0.15, 8 | **W-D17** | 0.00 | 0.32 [0.17, 0.36] | 0.53 [0.30, 0.80] | 2.6 [0, 18.3] | 0.11 [0.05, 0.21] | 12.0 [5.6, 13.5] |
| | W-I1 | 0.02 | 0.29 [0.15, 0.35] | 0.52 [0.20, 0.80] | 0 [0, 20] | 0.17 [0.06, 0.21] | 5.7 [4.4, 13.3] |
| | W-light | 0.04 | 0.42 [0.31, 0.48] | 0.55 [0.21, 0.73] | - | 0.10 [0.04, 0.19] | - |
| | LN-D17 | 0.13 | 0.32 [0.26, 0.38] | 0.52 [0.43, 0.71] | - | 0.15 [0.10, 0.21] | - |
| B: I1, 0.40, 0.36, 10 um, 0.22, 8 | W-D17 | 0.02 | 0.38 [0.25, 0.43] | 0.71 [0.32, 0.80] | 5.1 [0, 16.3] | 0.17 [0.09, 0.27] | 10.2 [6.6, 12.7] |
| | **W-I1** | 0.00 | 0.38 [0.19, 0.44] | 0.31 [0.24, 0.80] | 1.0 [0, 20] | 0.21 [0.10, 0.27] | 11.6 [4.5, 13.2] |
| | W-light | 0.01 | 0.55 [0.46, 0.60] | 0.69 [0.27, 0.80] | - | 0.19 [0.12, 0.26] | - |
| | LN-D17 | 0.24 | 0.45 [0.38, 0.49] | 0.58 [0.43, 0.80] | - | 0.23 [0.17, 0.27] | - |

P: costs at 1, 2, 3 within 0.03 of each other for the planted forms: not decided; the start value stays.
At the planted points the surface of the grain of wide vessels reads +1.2 and +1.1 SD high (ROSE-1: +1.5, +1.3):
four truths of four the same way, so it is not noise: a plane or parabola through a response that bends, and
the fit moves depth and limit to make up for it.
**Reading of the planted cases.** As on the AngioVue: constant, smoothing and CV come back inside their
intervals (the CV of A a hair outside: 0.36 against [0.17, 0.36]); depth and limit do not; the wrong count of
looks reaches the pictures as well as the right one and pays with the constant (D17 on an I1 truth: 0.71 for
0.36). **On the Triton the log-normal law is not told from the Weibull law either** (cost 0.13 and 0.24): the mean of
three Weibull variates at a CV of 0.4 is too near a log-normal variate for five statistics of ten scans.

**Real pictures** (10 OCTAGON fit eyes, tracer layouts with lumens from widths):

| form | cost | CV | B | depth (um) | smooth + (px) | looks_max | other | P (cost at 1, 2, 3) |
|---|---|---|---|---|---|---|---|---|
| W-D17 | 1.21 | 0.51 [0.27, 0.60] | 0.63 [0.33, 0.80] | 3.5 [0, 20] | 0.13 [0.04, 0.37] | 9.9 [5.4, 13.8] | | 3 (1.66, 1.90, 1.21) |
| W-I1 | 0.46 | 0.55 [0.32, 0.60] | 0.80 [0.20, 0.80] (the box) | 0 [0, 20] | 0.21 [0.13, 0.36] | 6.0 [4, 12.7] | | 3 (1.29, 1.37, 0.46) |
| W-light | 0.95 | 0.60 [0.56, 0.60] (the box, 90 %) | 0.22 [0.20, 0.40] | - | 0.14 [0.06, 0.27] | - | w_cap 0.21 [0.02, 0.40]; t_wide 0.6 [0.6, 1.18] | 3 (2.04, 1.60, 0.95) |
| LN-D17 | 0.70 | 0.49 [0.44, 0.50] (the box) | 0.53 [0.39, 0.80] | - | 0.14 [0.08, 0.17] | - | | - |
| W-D17, limit 8 | 1.32 | 0.48 [0.33, 0.60] | 0.68 [0.38, 0.80] | 6.1 [0, 20] | 0.15 [0.09, 0.34] | (8) | | 3 (1.74, 1.96, 1.32) |
| W-I1, limit 8 | 0.89 | 0.42 [0.32, 0.60] | 0.46 [0.20, 0.80] | 20 [0, 20] | 0.20 [0.11, 0.40] | (8) | | 3 (1.43, 1.74, 0.89) |
| W-light, tail as raw | 1.57 | 0.60 (the box) | 0.20 (the box) | - | 0.13 [0.05, 0.29] | - | w_cap 0.35 [0, 0.40] | 3 (2.38, 2.00, 1.57) |
| variant, edge out, smoothing at the preset: W-D17 | 1.29 | 0.30 [0.23, 0.36] | 0.59 [0.40, 0.80] | 5.8 [0, 14] | (0) | (8) | | 3 (1.12, 1.48, 1.29) |
| variant: W-I1 | 1.32 | 0.28 [0.20, 0.35] | 0.48 [0.29, 0.77] | 9.2 [0, 18.4] | (0) | (8) | | 3 (1.28, 1.96, 1.32) |
| variant: W-light | 0.53 | 0.56 [0.42, 0.60] | 0.43 [0.23, 0.72] | - | (0) | - | w_cap 0 [0, 0.39] | 3 (0.04, 0.04, 0.53) |
| variant: LN-D17 | 2.45 | 0.34 [0.28, 0.41] | 0.65 [0.40, 0.80] | - | (0) | - | | - |

Misses at the minimum of the declared fit (ridges over V, beading, grain of wide vessels, edge, V over W): W-D17
+0.47, -0.29, +0.49, -0.75, +0.33; W-I1 +0.30, -0.10, +0.15, -0.47, +0.35; W-light -0.10, -0.28, 0.00, -0.92, -0.11; LN-D17
-0.17, -0.05, +0.17, -0.62, +0.51.
**Reading.**
1. Every form reaches the OCTAGON pictures to about half an SD a statistic (cost 0.5 to 1.3; the planted
   truths 0.0 to 0.2). The cost does not tell the forms, and here not the log-normal law either.
2. **The smoothing and the CV are one decision.** With the smoothing free the fit takes +0.13 to +0.21 px
   (stage 1's +0.2 px, now fitted; the edge of wide vessels is still 0.5 to 0.9 SD too sharp) and then needs a CV
   of 0.42 to 0.55, **above the raw range of a ratio with four repeats (0.25 to 0.39)**, to keep the beading that the
   smoothing takes. With the smoothing held at the preset's and the edge out of the cost the CV is 0.28 to
   0.30 [0.20, 0.36]: inside the raw range. The same on the AngioVue (0.54 to 0.90 against 0.50 to 0.52).
3. The constant: 0.46 to 0.68 with D17 or I1 and the limit held (published 0.50; the renderer update 0.40); with
   every number free I1 runs to the edge of the box (0.80, interval = the box). Intervals are a factor of 2
   wide. The light's form asks for 0.20 to 0.43.
4. Depth and limit: not decided. P: 3 is lowest under D17 and I1 (by 0.4 to 0.9: under the rule's 1): stays.
Running: the checks of the scans (12 OCTAGON check eyes, 10 ROSE-1 check scans; eleven labels each).

## 22:56 The check of the 12 OCTAGON check eyes

**Run**: `make_check_forms.py triton_3mm extra=fit8:real_l8,ne:real_noedge`; `run_check.py octagon self_w part=check`
(eleven labels, one seed, whole of `stats.measure`; 410 s); `choose.py octagon self_w target=real` ->
`out/choose__octagon__self_w__real.md` (every statistic, every pair of forms).
**Result** (miss in SDs between real fit eyes; in brackets in SEs of the 12 pairs; `fit` every number free, `fit8`
limit held, `ne` the variant with the edge out and the smoothing at the preset's):

| statistic (real mean) | spec | vl | fit W-D17 | fit W-I1 | fit W-light | fit LN-D17 | fit8 W-D17 | fit8 W-I1 | ne W-D17 | ne W-I1 |
|---|---|---|---|---|---|---|---|---|---|---|
| in the cost: ridges over V (0.502) | +0.49 | +1.23 | +1.10 | +0.37 | +0.45 | +1.37 | +1.15 | +1.02 | +0.75 | +0.75 |
| in the cost: judge's beading (0.158) | -0.35 | +1.67 | -0.68 | -0.58 | -1.78 | +0.06 | -0.35 | -1.07 | -0.70 | +0.08 |
| in the cost: grain of wide vessels (0.060) | +0.79 | +1.29 | +0.19 | +0.30 | +0.62 | +1.26 | +0.15 | +1.15 | -0.01 | +0.25 |
| in the cost: edge of wide vessels (20.4 um) | -1.91 | -1.80 | -1.02 | -0.62 | -0.93 | -1.05 | -0.87 | -0.50 | -1.87 | -1.71 |
| in the cost: V over W (0.999) | -1.06 | -0.80 | +0.95 | +1.14 | +0.40 | -0.08 | +0.76 | +0.92 | -0.31 | -0.30 |
| width of ridges (20.6 um) | -1.90 (-7.8) | -1.37 (-5.8) | +0.24 (+0.9) | +0.89 (+3.2) | +0.57 (+2.2) | +0.39 (+1.6) | +0.37 (+1.5) | +1.12 (+5.0) | -1.88 (-8.1) | -1.76 (-7.0) |
| closed share (0.164) | -0.87 (-3.1) | -1.88 (-6.0) | -2.09 (-7.1) | -2.57 (-8.8) | -1.15 (-4.3) | -1.90 (-6.0) | -2.13 (-6.8) | -2.05 (-6.4) | -1.37 (-4.9) | -1.48 (-4.8) |
| free ends per mm (24.0) | +2.15 (+8.8) | +3.10 (+12.7) | +3.50 (+10.2) | +3.67 (+10.7) | -0.14 (-0.4) | +3.04 (+8.8) | +3.47 (+9.2) | +2.41 (+9.3) | +2.60 (+9.4) | +2.49 (+10.1) |
| beading along strands (0.181) | +2.93 | +4.66 | +4.81 | +6.31 | +1.48 | +5.33 | +5.44 | +4.51 | +3.31 | +3.59 |
| bead correlation at 1 px (0.315) | +3.42 | +2.57 | +4.35 | +5.68 | +5.95 | +5.53 | +5.16 | +5.65 | +3.69 | +2.87 |
| cut for 15 mm/mm2 (0.330 W) | -0.29 (-2.0) | -0.77 (-5.0) | -1.80 (-9.8) | -2.52 (-11.7) | +0.31 (+2.0) | -1.80 (-10.4) | -2.01 (-13.1) | -1.05 (-6.4) | -0.54 (-3.6) | -0.25 (-1.7) |
| dimmest tenth of ridges over V (0.383) | +0.13 | -0.23 | -1.57 | -1.49 | +0.46 | -1.54 | -1.59 | -0.93 | -0.56 | +0.05 |
| floor grain (0.053 W) | -0.38 | -0.36 | -1.08 | -1.77 | -1.22 | -1.37 | -1.64 | -1.21 | -0.23 | +0.05 |

**Reading.**
1. **What every form misses alike is larger than what sets the forms apart**, on the check eyes as in stage 1's
   first look: at equal length of line the rendered beds are too open (closed share 0.05 to 0.12 for 0.16), have
   2 to 4 SD too many free ends (28 to 31 per mm for 24), bead 3 to 6 SD too much by the continuity measure
   (0.21 to 0.23 for 0.181) with too high a correlation, and have runs a fifth too short. These are statistics
   of the lines' continuity on a tracer's layout with lumens that step from stretch to stretch; the judge's
   beading, which is in the cost, is met. The two measures of beading do not agree on what "as beaded as
   real" is: one more thing a preset cannot claim.
2. **D17 against I1: no difference that the check eyes carry.** In the variant, where both are treated alike,
   they differ by under 0.2 SD in the width of ridges, the closed share, the free ends and the beading along
   strands; I1 is nearer in the judge's beading and the dimmest tenth of ridges (+0.08 against -0.70; +0.05
   against -0.56), D17 in the grain of wide vessels. Not decided; stage 1 said six scans would not, and twelve
   do not.
3. **The smoothing**: at the preset's the ridges are 1.6 to 1.9 um too narrow under every form (-7 to -8 SE)
   and the edge of wide vessels 3.4 to 3.7 um too sharp; with the fitted +0.13 to +0.15 px (D17) the ridges are
   right (+0.2 to +0.4 um) and with I1's +0.20 px 0.9 to 1.1 um too wide. So on the Triton the capillaries ask for
   the smoothing as well as the wide vessels: about +0.13 px. But the fits that take it need a CV of 0.42 to
   0.55 for the judge's beading and then miss the cut for 15 mm/mm2 by 1 to 2.5 SD and the dimmest tenth of
   ridges by 0.9 to 1.6 SD (lines broken into bright beads), where the variant at the raw range's CV (0.28 to
   0.30) has both right (cut -0.25 to -0.54 SD; dimmest tenth +0.05 to -0.56). Smoothing after the merge and a
   higher CV is not what the real pictures do. Hypothesis: the blur that is missing sits before the
   speckle is taken (it was refuted for the beam on AngioVue regions, where no more width was needed; it
   was not probed on the Triton).
4. The light's form with its fitted tail under a capillary (0.21) is the nearest in the free ends (-0.14 SD),
   the closed share and the beading along strands, and the farthest in the judge's beading (-1.78) and the
   bead correlation (+5.95): a tail under capillaries closes lines, and the price shows elsewhere.
5. The specification's preset as it stands (log-normal 0.30, B 0.50, preset blur) is as near as any fitted
   form on the check eyes except in the widths (ridges -1.9 um, edge -3.7 um) and V over W (-1.06 SD, -8.1 SE).
Running: the check of the 10 ROSE-1 check scans.

## 23:01 The check of the 10 ROSE-1 check scans

**Run**: `run_check.py rose1 self_w part=check` (eleven labels, one seed; 454 s; rows restricted), `choose.py rose1 self_w
target=real` -> `out/choose__rose1__self_w__real.md` (means over the scans).
**Result** (miss in SD, in SE of the ten pairs; real mean in brackets): width of ridges (20.9 um, SD 0.5): spec -5.4 SD
(-2.7 um), vl -2.8 (-1.4 um), fit W-D17 -1.0, fit W-I1 -4.1, fit8 W-D17 -0.8, fit8 W-I1 -3.0, ne W-D17 -4.8 (-2.4 um), ne W-I1
-3.8 (-1.9 um). Closed share (0.081): every label within 0.8 SD. Free ends per mm (20.1): spec -0.3, vl +0.1, fit W-D17
-2.2, fit W-I1 -0.9, fit8 W-D17 +0.9, fit8 W-I1 -0.1, ne W-D17 -1.1 (-3.0 SE), ne W-I1 -0.3. Beading along strands (0.202): spec
+1.0, vl +1.7, fit8 W-D17 +3.2, fit8 W-I1 +0.7, ne W-D17 -0.3, ne W-I1 +0.6. Cost statistics on the check scans: ridges
over V (0.553) -0.3 to -2.1 under every label; judge's beading (0.174) spec +1.3, vl +3.5, fit W-D17 -1.9, fit W-I1 -1.2,
fit8 W-D17 +2.4, fit8 W-I1 +1.0, ne W-D17 -0.2, ne W-I1 +1.2; grain of wide vessels (0.116 real on the check scans, 0.097
on the fit scans) -0.2 to -2.5; edge (20.5 um) -1.0 to -1.9 everywhere; V over W +0.5 to +1.7 everywhere. Floor level
-0.8 to -1.6 SD, grain -1.1 to -2.4 SD, black share +1.2 to +3.2 SD under every label.
**Reading.** (1) D17 against I1 on ROSE-1: mixed (D17 nearer in brightness, judge's beading, closed share, cut;
I1 in width and free ends); not decided. (2) On the tracer's layouts ridges are 1.4 to 2.7 um too narrow at the
preset's smoothing under every form, as on OCTAGON; on the hand layouts of the Giarratano regions they were
right. The comparison of the two kinds of layout on the same regions is queued. (3) The grain of wide vessels
differs between the fit and check halves of ROSE-1 by 0.019, more than the fits move it: no number may rest
on it alone. (4) The floor is too low and too smooth under every form: last question.
Running: fits with the correlation along depth held at the raw volume's values; the planted test of the
choice on the OCTAGON check eyes; a beam probe on OCTAGON; hand against tracer layouts; the floor; AROMA.

## 23:02 The correlation along depth held at the raw volume's values

**Question**: the pictures leave `speckle_depth_um` open (interval = box, minimum at 0). What do they say of the
raw volume's value, and which CV goes with it?
**Run**: `fit_device.py angiovue_3mm ... fixed=lmax:8,smooth:0,depth:14 drop=wide_edge_um tag=real_noedge_d14` and the same
with the declared cost (`real_l8_d14`); `fit_device.py triton_3mm ... depth:4.2 ... tag=real_noedge_d4`.
**Result** (variant; cost with the depth held against cost with the depth free, which chose 0):
AngioVue, 14 um: W-D17 3.38 against 2.77, CV 0.37 [0.31, 0.44], B 0.27 [0.18, 0.39]; W-I1 8.94 against 3.16, CV 0.37 [0.30, 0.43],
B 0.26 [0.14, 0.36], with the grain of wide vessels +2.0 SD and V over W +1.9 SD. With the declared cost: W-D17 7.78
against 6.91; W-I1 11.99 against 7.00. Triton, 4.2 um: W-D17 1.33 against 1.29 (CV 0.31, B 0.59); W-I1 1.47 against 1.32 (CV
0.30, B 0.46).
**Reading.** On the Triton 4 um along depth changes nothing. On the AngioVue 14 um costs D17 0.6 to 0.9 (not
decided: a preset may carry it, and the CV that goes with it is 0.37 to 0.42, the bottom of the raw range,
with a constant of 0.22 to 0.27) and costs I1 5.0 to 5.8, through the grain of wide vessels and V over W. That
is the one place where the two counts of looks answer differently to a number, and it rests on the
statistic of which the last entry said that nothing should rest on it alone (its real value differs by
0.019 between the fit and the check scans). A hypothesis, then: **if the AngioVue's looks are correlated over
14 um, as the raw volume says a split spectrum makes them, the pictures prefer D17 to I1 at a limit of 8.**

## 23:08 The choice, planted, on the 12 OCTAGON check eyes

**Run**: `run_check.py octagon self_w part=check labels=truth:A,A:W-D17,A:W-I1,A:LN-D17,truth:B,B:... tag=planted` (285 s);
`choose.py octagon self_w target=A|B tag=planted` -> `out/choose__octagon__self_w__A__planted.md`, `__B__planted.md`.
**Result** (the planted truth rendered on the check layouts against each form's fit to it; miss in SDs between
real eyes, in SEs of the 12 pairs):

| statistic kept out | A (truth D17): fit of W-D17 | A: fit of W-I1 | A: fit of LN-D17 | B (truth I1): fit of W-D17 | B: fit of W-I1 | B: fit of LN-D17 |
|---|---|---|---|---|---|---|
| width of ridges | -0.42 (-8.0) | +0.40 (+6.3) | +0.03 (+0.4) | -0.81 (-10.6) | +0.07 (+1.0) | -0.08 (-1.3) |
| closed share | -0.04 (-0.3) | +0.43 (+2.1) | +0.10 (+0.6) | +0.10 (+0.6) | +0.63 (+5.6) | +0.22 (+1.6) |
| free ends per mm | +0.74 (+6.6) | +0.08 (+0.5) | +0.19 (+1.3) | +1.28 (+5.0) | -0.40 (-1.9) | +0.65 (+3.2) |
| beading along strands | -0.02 (-0.1) | -0.38 (-1.5) | +0.37 (+1.3) | +0.67 (+3.7) | -1.57 (-6.1) | +0.98 (+6.1) |
| bead correlation at 1 px | -1.46 (-4.2) | +0.45 (+1.5) | -0.11 (-0.3) | -1.50 (-3.9) | -0.84 (-2.2) | -0.07 (-0.2) |
| cut for 15 mm/mm2 | -0.01 (-0.1) | -0.46 (-7.6) | -0.40 (-6.5) | -0.93 (-9.7) | +0.59 (+6.7) | -1.07 (-12.8) |
| dimmest tenth of ridges over V | -0.22 (-2.0) | -0.58 (-4.2) | -0.54 (-5.9) | -0.64 (-5.2) | +0.33 (+2.5) | -0.64 (-4.5) |
| (in the cost) judge's beading | -0.06 (-0.3) | -0.86 (-4.4) | +0.25 (+1.3) | -0.19 (-0.8) | -1.51 (-8.1) | +0.20 (+0.8) |

**Reading.** With a D17 truth the fit of the right form is the nearer in five of the seven statistics kept
out (cut, dimmest tenth, closed share, beading along strands, and the judge's beading) and the farther in
free ends and bead correlation. With an I1 truth the right form's own fit misses its truth by 1.5 SD in both
measures of beading and by 0.6 SD in the closed share and the cut, the wrong form's by 0.8 to 1.3 SD in width,
cut and free ends: no winner. **So on scans too the choice does not return a planted form reliably, and a
form's own fit can miss its own truth by up to 1.5 SD in a statistic kept out.** That is the yardstick for
the real check eyes: there D17 and I1 differ by under 0.8 SD everywhere when treated alike (not decided),
while every form misses the closed share by 1.4 to 2.6 SD, the free ends by 2.2 to 3.7 SD and the beading along
strands by 3 to 6 SD, which is more than a fit's imprecision explains: those are misses of the model or of the
layouts, shared by all forms.

## 23:10 A probe of the beam on the Triton: width through the beam costs less beading than width through smoothing

**Question**: on OCTAGON's tracer layouts the ridges are 1.6 to 1.9 um too narrow at the preset's smoothing, and
smoothing after the merge buys the width at a price in beading that the CV then has to pay. Does a wider beam
(before the speckle) buy it cheaper?
**Run**: `beam_probe.py octagon self_w ne:W-D17 n=5 seeds=1 beams=8.6,11,14 smooth=0.13` (5 fit eyes; the variant's W-D17:
CV 0.30, B 0.59, preset smoothing; `out/beam_probe__octagon__self_w.md`).
**Result** (mean of 5 eyes):

| statistic | real | beam 8.6 um | 11 um | 14 um | 8.6 um with + 0.13 px of smoothing |
|---|---|---|---|---|---|
| width of ridges (um) | 20.7 | 18.7 | 19.9 | 21.4 | 20.7 |
| edge of wide vessels (um) | 19.7 | 16.2 | 17.0 | 18.2 | 17.7 |
| judge's beading | 0.159 | 0.152 | 0.146 | 0.140 | 0.131 |
| grain of wide vessels | 0.073 | 0.059 | 0.058 | 0.053 | 0.039 |
| beading along strands | 0.180 | 0.205 | 0.200 | 0.195 | 0.198 |
| closed share | 0.110 | 0.086 | 0.088 | 0.078 | 0.067 |
| free ends per mm | 24.4 | 29.3 | 28.6 | 28.1 | 28.0 |
| cut for 15 mm/mm2 (W) | 0.345 | 0.323 | 0.320 | 0.318 | 0.315 |

**Reading.** The real width of ridges is reached with a beam of about 12.5 um (between the columns) or with
+0.13 px of smoothing. Through the beam it costs 0.009 of the judge's beading and 0.004 of the grain of wide
vessels; through smoothing 0.021 and 0.020: **the same width for 0.4 of the beading and a fifth of the grain.**
Either way the edge of wide vessels gains 1.5 um and stays 2 um short. So on the Triton the missing width
is better placed in front of the speckle than behind it, and the CV can then stay in the raw range. A
hypothesis for stage 3, with one fact beside it that I give from memory and did not check: the makers state
a lateral resolution of 15 um for the AngioVue and 20 um for the Triton and the PLEX Elite; if those are 1/e2
widths, 8.6 um FWHM (D5) is the AngioVue's and the Triton's is 11.8 um. On the AngioVue's hand layouts no
more width was wanted (22:31). Whether OCTAGON's missing width is the beam or the tracer's layout is what
the next entry (the same regions laid out by hand and by the tracer) has to say.

## 23:14 Hand layouts against the tracer's layouts of the same regions; the lumen of a thin line; one lumen for all

**Question**: only if a fit on hand layouts and one on the tracer's agree may the tracer-layout fits of the
Triton and the PLEX Elite be believed. Two surfaces fitted separately cannot say (a region's cost pins the
constant to a factor of four), so the comparison is made directly: the SAME 21 fit regions, the SAME numbers
and seeds, laid out by hand (`hand_w`) and by the tracer (`self_w`, made now with the colleague's
`width_lumens.py apply giarratano self`: typical ridge 22.9 um, 30 % of the thin length over 9 um; 30 new layout
files beside the colleague's); likewise every thin lumen + 1 um, and the hand layout with one lumen (`hand`).
**Run**: `run_check.py giarratano hand_w|self_w|hand part=fit labels=fit8:W-D17,fit8:W-I1,vl[,+1um] seeds=3 tag=kind`;
`kind_bias.py giarratano hand_w self_w`, `... hand_w hand`, `... hand_w hand_w suffix=+1um` -> `out/kind_bias__giarratano__*.md`.
(A fault of mine in `kind_bias.py` for the lumen case, two label sets under one key, found by its own traceback
and mended before any number was read.)
**Result** (second kind - first kind, mean over 21 regions; the three labels agree, range given; in brackets SDs
between real regions, and SEs of the 21 pairs):

| statistic | tracer - hand (both with lumens from widths) | thin lumens + 1 um | one lumen of 6.5 um - lumens from widths |
|---|---|---|---|
| width of ridges | **-1.25 to -1.35 um** (-1.3 to -1.4 SD; -6.6 to -7.2 SE) | +0.21 um (+0.2 SD; +3.0 to +3.4 SE) | -2.6 to -2.7 um (-2.7 to -2.8 SD) |
| ridges over W | **-0.033 to -0.042** (-1.0 to -1.2 SD; -3.9 to -5.7 SE) | +0.015 to +0.017 (+0.4 to +0.5 SD) | +0.016 to +0.021 (+0.5 to +0.6 SD) |
| judge's beading | +0.010 to +0.011 (+0.5 to +0.6 SD; +4.5 SE) | -0.003 to -0.006 (-0.2 to -0.3 SD) | +0.009 to +0.019 (+0.4 to +1.0 SD) |
| beading along strands | +0.005 to +0.008 (+0.2 to +0.3 SD) | -0.010 to -0.012 (-0.4 to -0.5 SD; -10 to -19 SE) | +0.004 to +0.007 |
| bead correlation at 1 px | -0.035 to -0.042 (-1.1 to -1.3 SD) | | -0.09 to -0.11 (-2.8 to -3.5 SD) |
| closed share at equal length | -0.017 to -0.037 (-0.3 to -0.6 SD; -3.1 to -4.1 SE) | +0.006 (+0.1 SD) | -0.020 to -0.024 (-0.3 SD) |
| free ends per mm | 0.0 to +1.4 | -0.5 to -0.9 | +5.6 to +5.9 (+1.4 SD) |
| cut for 15 mm/mm2 | -0.018 to -0.023 W (-0.3 SD; -4.5 to -5.3 SE) | +0.019 to +0.024 W (+0.3 SD) | +0.052 to +0.066 W (+0.7 to +0.9 SD) |
| floor level | -0.015 to -0.019 W (-0.6 to -0.7 SD; -6 to -8 SE) | | +0.019 to +0.030 W |

Against the real regions the same forms sit, on hand layouts / on the tracer's: width of ridges +0.07 to +0.16 SD
/ -1.20 to -1.32 SD under I1 and `vl`; ridges over W -0.13 to -0.18 / -1.18 to -1.33 SD; judge's beading -0.25 to +0.40 /
+0.24 to +0.97 SD.
**Reading.**
1. **The two kinds of layout do not agree.** At the same numbers a tracer's layout renders ridges 1.3 um
   narrower, 0.035 to 0.04 W dimmer, 0.01 more beaded, a bed 0.02 to 0.04 less closed and a floor 0.017 W lower
   than the hand layout of the same region, each at 3 to 7 SE. (The tracer draws 20.8 mm/mm2 where the hand drew
   26.8: fewer neighbours under the beam of every line.)
2. **So a fit on tracer layouts is biased, by this much**: it asks for 1.3 um of width that the hand layout
   does not ask for, which is +0.07 px of smoothing (0.2 px are 3.5 um) or +2.2 um of beam; it asks for
   brighter ridges by one SD, which on scans is about what 0.8 um of lumen or a constant lower by a factor
   of 1.3 to 1.4 gives; and it asks for 0.5 SD less beading (a CV lower by a few hundredths). The fits of the
   Triton (and of ROSE-1's scans, which are tracer layouts too) carry these biases: of the Triton's fitted
   +0.13 px, about +0.07 px is the tracer's; its constant (0.46 to 0.68) and the AngioVue's (0.18 to 0.23) are
   LOW by a factor of about 1.3, which moves the AngioVue's to 0.24 to 0.30, beside the published 0.32, and the
   Triton's to 0.6 to 0.9, above the published 0.50. These corrections are measured on 21 AngioVue regions and
   carried over to scans and to another device by assumption.
3. The lumen of a thin line: +1 um makes ridges 0.016 W brighter, 0.2 um wider, the cut 0.02 W higher and the
   beading along strands 0.011 lower; under I1 the regions' cost statistics return a constant 1.7 times as
   large for it (stage 1: 0.11 of the constant per um, a factor of 1.5 at 0.32). So **the constant is known to a
   factor of 1.5 to 1.7 per um of what one assumes for the lumen of a traced capillary.**
4. One lumen for every thin line (stage 1's first layouts) makes ridges 2.6 to 2.7 um narrower and adds 5.7 free
   ends per mm: the lumens from ridge widths are worth more than any choice of form.
Running: ROSE-1 with thin lumens + 1 um and ROSE-1's hand layouts (4 fit scans); then the floor; then AROMA.

## 23:17 ROSE-1: thin lumens + 1 um, and ROSE-1's hand layouts (4 fit scans); what one SD of brightness is worth

**Run**: `run_check.py rose1 self_w part=fit n=4 labels=fit8:W-D17,fit8:W-I1,+1um tag=kind`; `run_check.py rose1 hand ... tag=kind`;
`kind_bias.py rose1 self_w self_w suffix=+1um`, `kind_bias.py rose1 self_w hand` (means in `out/kind_bias__rose1__*.md`; rows
restricted); `sens.py` (`out/sensitivities.json`: slopes of the surfaces at the fits with the limit held).
**Result.**
- Thin lumens + 1 um on the tracer's layouts: ridges over V +0.019 (D17) and +0.034 (I1), which is +0.4 and +0.65 SD;
  judge's beading -0.002 to -0.003; width of ridges +0.07 and +0.26 um; free ends -1.4 to -1.8 per mm; cut +0.016 to +0.020
  W. On ROSE-1's surfaces one unit of ln B is -1.3 to -1.4 SD of the ridges over V (and +3.3 to +3.5 SD of the judge's
  beading), so + 1 um of lumen is a constant larger by a factor of 1.3 to 1.6 (regions under I1: 1.7; stage 1: 1.5).
- Slopes for the smoothing on ROSE-1: + 0.1 px is -3.5 to -4.4 SD of the judge's beading, -2.5 to -3.4 SD of the
  grain of wide vessels and +0.5 to +0.6 SD (+1.1 um) of the edge of wide vessels: the edge cannot be bought.
- ROSE-1's hand layouts (10.3 mm/mm2 of line; thick strokes as vessels with lumens from the stroke's width)
  against the tracer's: edge of wide vessels +1.6 to +2.0 um softer (-0.2 and -0.8 SD from real, where the
  tracer's layouts are at -1.2 and -1.6); ridges 2.4 to 2.6 um wider; judge's beading -0.017 to -0.021 (-2.5 to
  -3.1 SD); V over W -0.12 to -0.14; and at equal length of line nothing can be read (closed share +0.32: a cut
  for 15 mm/mm2 does not exist on a layout that holds 10).
**Reading.** (1) The constant moves by a factor of 1.3 to 1.7 per um of assumed lumen, on scans as on regions.
(2) Correction of 23:14, point 2: the tracer's dimmer ridges (0.035 to 0.04 W) are what 0.8 to 1.8 um of lumen
give on scans, so a tracer-layout fit has its constant low by a factor of 1.3 to 2, not 1.3 to 1.4: the AngioVue's
0.18 to 0.23 then stand for 0.24 to 0.46 (the published 0.32 inside), the Triton's 0.46 to 0.68 for 0.6 and more
(above the published 0.50). (3) **How a wide vessel is laid out moves the edge of wide vessels by as much as
the whole miss**: with the hand's strokes, whose width changes along a vessel, the edge is 1.6 to 2.0 um softer
than with the tracer's pieces of one width, and nearly real. So the "edge too sharp" of every fit is at least
in part the layout of the wide vessels (pieces of one lumen), not the instrument: the edge is no handle on
`smooth_px`, and the hypothesis of 22:31 (a wide lumen's own soft edge) has a rival that needs no new physics.
(4) ROSE-1's hand layouts cannot carry a fit of the bed (too few lines).

## 23:20 The floor between the lines of real layouts, against the thickness of the slab

**Question**: what the real floor needs between the capillaries of a real layout as the slab thickens, and
whether the model's black point or a mask on weak signal makes the growth of grain that the update put into
`scale_per_um`.
**Run**: `floor.py rose1 self_w fit8:W-I1 n=6` (78 s; rows restricted), `floor.py octagon self_w fit8:W-I1 n=6` (87 s);
`out/floor__rose1__self_w.md`, `out/floor__octagon__self_w.md` (all variants, also the grain and the ring's measure).
**Result** (mean, SD over W, black share; core | slope | edge between lines | ring between lines; SD ring / core):
AngioVue real 0.030, 0.041, 0.38 | 0.087, 0.068, 0.06 | 0.118, 0.078, 0.02 | 0.121, 0.088, 0.03; 2.12 (slope / core 1.65). No noise:
0.001 in the ring. Family of 3.9 (version 1): ring 0.068, 0.041; 1.18. With three times the cells: 0.099, 0.042; 1.21. Cut
0.25: 0.068, 0.042; 1.13. Display's black point: 0.070, 0.042; 1.19. `vl` without growth 0.049, 0.039; 1.13. `vl`: 0.131, 0.102; 2.92;
slope 0.069, 0.074 with 0.20 black.
Triton real 0.027, 0.039, 0.41 | 0.069, 0.067, 0.16 | 0.097, 0.078, 0.10 | 0.144, 0.098, 0.04; 2.53 (slope / core 1.74). No noise:
0.010. Family (version 1): slope 0.085, 0.069; ring 0.129, 0.070; 1.91 (slope / core 1.86). Three times the cells: ring 0.185,
0.072. Cut 0.25: 0.128, 0.071; 1.82. Black point: 0.133, 0.073; 1.93. `vl` without growth 0.111, 0.069. `vl`: slope 0.100, 0.096; ring
0.200, 0.125; 3.40. The measure of the whole ring (level, grain): real 0.176, 0.054; `vl` 0.181, 0.048; family 0.133, 0.034.
**Reading.** (1) A cut (mask or black point) changes nothing in the family of 3.9: the rows are the family's own
to within 0.004 W, as the algebra says they must be (an exponential tail times a constant). (2) With one
scale the SD of the full slab is 1.1 to 1.2 times the core's (AngioVue) and 1.8 to 1.9 times (Triton); real 2.1 and
2.5. (3) The update's growing scale makes the growth and overshoots (2.9 and 3.4; between the lines of the
Triton's ring 0.200 +- 0.125 for 0.144 +- 0.098). (4) On the Triton the family is right on the vessel-free slope of
the pit and short only between the lines: the growth there is where the vessels are, not in the noise. On
the AngioVue it is too smooth already on the vessel-free slope. (5) The AngioVue's grain statistic sits on a
lattice of three grey levels (0.000, 0.023, 0.044): the SD is what can be read.
Running: AROMA (PLEX Elite): curve and layouts with lumens from widths, real statistics, design on 6 fit scans.

## 23:27 PLEX Elite (AROMA): layouts with lumens from widths, a design on 6 fit scans, the fits

**Runs**: `aroma_prep.py fit=6 check=6 real=18` (the curve from ridge excess to lumen for the PLEX preset, which the
colleague's script does not make: ridge 12.8 to 29.1 um for lumens of 6.5 to 30 um; layouts `self_w` for 6 fit and 6
check scans, typical ridge 23.5 to 28.2 um, 26 to 32 % of the thin length over 9 um; real statistics of 18 fit and 6
check scans; 36 s); `run_design.py aroma self_w n=6 m=8 mln=5 truths=0` (48 rows per Weibull form; no planted truths:
no time); `fit_device.py plex_3mm target=real` and the two other fits; `out/tables__plex_3mm.md`.
A fault of mine found by this set: with six scans a bootstrap draw can hold no scan that has a grain of wide
vessels (4 of 24 real AROMA scans have none), which made the cost undefined and stopped the fit of the fourth
form. Mended (`surface.coefficients`: such a draw leaves the statistic out) and the three fits run again; the
first three forms' numbers were the same before and after.
**Result.**

| fit | form | cost | CV | B | depth (um) | smooth + | looks_max | P (cost at 1, 2, 3) |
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
| | LN-D17 | 4.06 | 0.21 [0.12, 0.25] | 0.23 [0.20, 0.30] | - | (0) | (8) | - |

Misses of the declared fit (ridges over V, beading, grain of wide vessels, edge, V over W): W-D17 +0.02, -0.04, +0.13,
-1.50, +0.64; W-I1 +0.10, 0.00, -0.04, -1.44, +0.93; W-light +0.11, +0.15, -1.03, -1.09, +1.03; LN-D17 -0.44, -0.96, +1.11, -1.53, +1.38.
**Reading.** **Under every form the constant lies on the lower edge of its box (0.20) and the CV at or near
its lower edge (0.15 to 0.23): the fit wants to leave the box, away from the published 0.55 and the raw
range of 0.41 to 0.46** (the renderer update on networks: 0.44 and 0.30). These are not numbers for a preset. What
the layouts lack for this device, each a hypothesis: the PLEX slab is 140 um deep and holds three beds, and a
layout puts every line at one depth, so that lines which cross in the real picture at different depths are
one lumen here and the real ridges are brighter than any constant in the box gives; the tracer's bias adds
its factor of 1.3 to 2; the display has a local background and a removal of row offsets, which change what
"over V" means; six scans. The log-normal form is the worst again (6.6 against 2.7 to 3.3; 4.1 against 0.9 to 3.0).
D17 against I1: costs within 0.3 of each other. The edge of wide vessels is 4.3 to 6.1 um too sharp here (1.1 to 1.5 SD; the SD between real AROMA scans is 4.0 um, twice the other devices').

## 23:29 The check of 6 AROMA check scans

**Run**: `make_check_forms.py plex_3mm extra=fit8:real_l8,ne:real_noedge`; `run_check.py aroma self_w part=check n=6` (eleven
labels, one seed; 165 s); `choose.py aroma self_w target=real` -> `out/choose__aroma__self_w__real.md`.
**Result** (miss in SD between real fit scans, in SE of the six pairs): ridges over V (0.519): spec -3.43 (-19), vl -2.84
(-18), fitted forms +0.5 to +1.9; judge's beading (0.170): spec +4.65, vl +3.51, fitted -0.3 to -3.4; width of ridges (22.4
um): spec -5.3, vl -5.1, fitted -3.0 to -3.6 (-3.7 to -4.5 um); free ends per mm (19.8): -6.5 (spec, vl), -7.5 to -8.2 (fitted);
gaps per run -7.7 to -10; dimmest tenth of ridges over V: spec -3.0, fitted +1.3 to +3.3; closed share within 0.4 SD.
D17 and I1 agree to 0.2 SD in every statistic.
**Reading**: nothing fits. The presets as they stand are 3 SD too dim and 4 SD too beaded on these layouts; the
fitted forms (constant on the edge of the box) are too bright, 4 um too narrow in their ridges and far too
continuous. For the PLEX Elite the layouts themselves are the fault to mend first (one depth for every line
in a slab of 140 um with three beds; the ridges of this device are 2 um wider than the others' to begin
with); the numbers of 23:27 are a record of that and not for a preset.

## 23:34 The fits with 14 um along depth on the check parts; the sheet

**Question**: at 23:02 the AngioVue's fit scans accepted 14 um along depth under D17 and not under I1. Do the check
parts bear that?
**Run**: `make_check_forms.py angiovue_3mm extra=...,d14:real_noedge_d14`; `run_check.py giarratano hand_w part=check
labels=d14:W-D17,d14:W-I1 seeds=3`; `run_check.py rose1 self_w part=check labels=d14:W-D17,d14:W-I1`; `choose.py` for both
(the tables now hold the `d14` columns); `sheet.py` -> `sheets/check_forms.png`.
**Result** (miss in SD; variant with 0 um -> with 14 um). Regions: judge's beading D17 -0.80 -> -1.31 (-5.4 SE), I1 -0.39 ->
-0.48; width of ridges D17 -0.91 -> -0.99, I1 -0.25 -> -0.81; cut D17 +0.54 -> +0.83, I1 +0.39 -> +0.55; closed share unchanged.
ROSE-1 check scans: ridges over V D17 -0.74 -> -0.15, I1 -1.23 -> -0.89; judge's beading D17 -0.15 -> -1.09, I1 +1.16 -> +1.07;
grain of wide vessels D17 -2.51 -> -1.80, I1 -2.54 -> -1.27; cut D17 +0.15 -> +0.56, I1 -0.27 -> -0.05; width -4.8 -> -5.2 and
-3.8 -> -4.6.
**Reading**: the hypothesis of 23:02 does not survive. On the check scans, whose wide vessels are grainier than
the fit scans' (0.116 against 0.097), 14 um brings I1's grain nearer to real, where on the fit scans it had
pushed it 2 SD too high; on the regions 14 um with the CV that goes with it (0.37) beads too little under
D17. The pictures say nothing firm about the correlation along depth, and nothing about D17 against I1
through it.
**The sheet** (Giarratano check regions 22 to 25, parts of two OCTAGON check eyes; real, layout, the
specification's preset, the three fitted forms). By eye (an AI model's; weak evidence): the three fitted
forms cannot be told apart; in the regions the fat stretches of the layout come out as short bright pieces
and the hand's skeleton as right angles where the real vessel is one curved band; in the OCTAGON eyes the
rendered bed is a field of short beaded pieces where the real one is a finer and more continuous mesh, and
the trunks are right. What separates rendering from real is the layout and the continuity, not the form.

## 23:36 The planted truths through the variant fit (the one whose CVs go into section 8)

**Question**: the CVs I propose come from the variant (edge out of the cost, smoothing held, limit 8). Does that
fit return a planted CV and constant when the smoothing is held at its true value?
**Run**: `fit_device.py angiovue_3mm target=A fixed=lmax:8,smooth:0.15 drop=wide_edge_um tag=A_noedge`, `target=B ... smooth:0.25`,
and the Triton's two (`smooth:0.15`, `smooth:0.22`); forms W-D17, W-I1, LN-D17; bootstrap 150.
**Result** (the planted form's own fit):

| truth | CV planted -> returned | B planted -> returned | depth planted -> returned | cost; of the other count of looks; of LN-D17 |
|---|---|---|---|---|
| AngioVue A (D17) | 0.55 -> 0.58 [0.41, 0.71] | 0.27 -> 0.29 [0.15, 0.44] | 8 -> 0.7 [0, 17.8] | 0.13; 0.07; 2.25 |
| AngioVue B (I1) | 0.62 -> 0.71 [0.53, 0.82] | 0.17 -> 0.46 [0.14, 0.50] | 13 -> 0 [0, 19.5] | 0.16; 0.82; 2.08 |
| Triton A (D17) | 0.36 -> 0.32 [0.20, 0.37] | 0.45 -> 0.67 [0.30, 0.80] | 6 -> 0 [0, 18.3] | 0.02; 0.31; 0.13 |
| Triton B (I1) | 0.40 -> 0.30 [0.24, 0.44] | 0.36 -> 0.52 [0.24, 0.71] | 10 -> 20 [0, 20] | 0.10; 0.11; 0.14 |

P on the AngioVue: 1 is now told from 2 and 3 for a D17 truth (0.13, 1.05, 2.24) and nearly for an I1 truth (0.16, 1.45,
0.77); on the Triton not (within 0.3).
**Reading**: every planted CV and constant lies inside its interval. The CV's point estimate is good to 0.1;
the constant's can be off by a factor of 1.5 to 2.7, because the correlation along depth, which does not come
back, trades against it (AngioVue B: CV 0.71 and B 0.46 at 0 um stand for CV 0.62 and B 0.17 at 13 um). So the
intervals of section 8 are honest and the point values of the constant are soft, which is why the published
constants stay. The cost still does not tell the count of looks (0.07 against 0.13; 0.11 against 0.10), and the
log-normal form is told on the AngioVue only.

## 23:39 The answer, the presets file, the tests once more; state at the end of stage 2

- `fit_answer.md` assembled from its parts (`out/answer_part_*.md`); every number of its fit tables was held once
  more against the fit files at two decimals (eight intervals that I had rounded from three printed digits
  were set to the files' values); `code/presets.py` -> `out/presets_fitted.json` (every fit of the three devices
  with intervals, the notes beside them).
- Tests on the final code: `test_surface.py` 13 of 13, `test_fit.py` 26 of 26. The colleague's `forms.py`, `layouts.py`,
  `stats.py`, `cases.py` have the md5 sums they had at 21:29 (39a65edd, dc3084d5, cd08a2c1, 59a8889f).
- No note from the coordinator in `octa/forms/` before the answer was written. The queue is stopped; nothing is
  running. Written: 8 MB in this folder, 0.6 MB under `octa/restricted/forms/fit/`.
- Corrections made on the way and kept visible above: the tracer's bias on the constant (23:14 said a factor of
  1.3 to 1.4; 23:17 corrected it to 1.3 to 2); the hypothesis of 23:02 on 14 um along depth (taken back at 23:34); the
  hypothesis of 22:31 on a wide lumen's own soft edge (given a rival at 23:17: the layout of the wide vessel).
- **Done**: the colleague's tests; planted truths through the declared fit, the fit with the limit held and
  the variant, on the AngioVue and the Triton; real fits of four forms on three devices; checks on Giarratano
  22 to 30, 10 ROSE-1 check scans, 12 OCTAGON check eyes, 6 AROMA check scans; the planted test of the choice on
  regions and on OCTAGON; hand against tracer layouts, the lumen, one lumen for all; two probes of the beam;
  the floor on two devices; the sheet.
- **Not done** (section 10 of the answer): fits on more than 10 scans a device; the deep slab and the tail by
  calibre; a fit with the beam free; planted truths for the PLEX Elite; the planted choice on ROSE-1; a fit of
  the floor.

## 23:43 Two sentences of the answer made exact on the last reading

- Section 0, point 2: "P = 1 is the pictures' own" on the AngioVue has one exception, which the tables already
  showed and the short text did not: under I1 with the smoothing free P 3 costs 0.1 to 1.0 less. Added there and
  in the notes of `out/presets_fitted.json` (written again).
- Section 6: the renderer update's CVs (AngioVue 0.60, Triton 0.41) are inside the intervals of I1 with the
  smoothing free ([0.32, 0.83]; [0.31, 0.60]) and ABOVE those with the smoothing at the preset's ([0.30, 0.55];
  [0.20, 0.35]); the text had said "inside" without saying which. Its constants (0.14, 0.40) are inside both.
- No note from the coordinator at 23:43. Nothing running.

## 23:46 A statement of the answer corrected: beading against grain does not repeat on ROSE-1's check scans

- **Question.** The answer said in three places that on the AngioVue every form leaves capillaries too smooth
  for wide vessels that are too grainy, "fit and check scans". Is that so on the check scans?
- **Run.** Means over scans from the rows under `octa/restricted/forms/fit/` (`real__rose1.jsonl`,
  `check__rose1__self_w.jsonl`), and the misses at the minimum of every fit (`out/fit__angiovue_3mm__*.json`).
- **Numbers.** Real, 20 fit scans: judge's beading 0.177, grain of wide vessels 0.097, ratio 1.83. Real, 10 check
  scans: 0.174, 0.116, ratio 1.50. SD between fit scans: beading 0.0068, grain 0.0093. Fits at their minimum on
  the fit scans: grain +0.58 to +1.75 SD with beading -0.14 to -0.93 SD in nine of the eleven fits of the table
  (not I1 with every number free, +0.05 and +0.13; not the light's form in the variant, -0.04 and +0.37).
  Rendered on the check scans, thirteen labels: beading 0.161 to 0.198, grain 0.093 to 0.121, ratio 1.52 to 1.96.
- **Reading.** No. On the check scans the renderings bead as much or more for their grain than the real
  pictures do. The two halves of ROSE-1 differ in the grain of their wide vessels by 2 SDs between scans (why
  was not looked at), and the miss of the fit scans is smaller than that. So real layouts neither confirm
  nor refute the renderer update's finding on networks. Sections 0 (point 7), 3.1 (point 5), 6 and 9 (item 4) of the
  answer say so now; the tables were right before and are unchanged.

## 23:47 One more sentence made exact; state at the end

- "I1 does not ask for a lower constant than D17 on the AngioVue's real layouts" is a statement of point
  values (0.18 to 0.27 against 0.20 to 0.23); a factor of 1.6, which the planted twins differ by, fits inside
  either interval. Sections 0 (point 4), 3.1 (point 3) and 6 say so now.
- `fit_answer.md` assembled again from its parts; `out/presets_fitted.json` is the one of 23:42 (its notes did
  not hold the corrected sentences). No note from the coordinator. Nothing running; the queue is stopped
  (`code/stop_spool`). 8 MB written here, 0.6 MB under `octa/restricted/forms/fit/`.
