
{{LATE_EXPERIMENTS}}

## 4. Instrument, network, or both: the table of the two-by-two

`code/shares2.py VLB D20` (`out/shares2_VLB_D20.md`; eye 6001; median over the networks that have all four
renderings). Columns: the chain as specified on the network as delivered (A0); the instrument changed, the
network as delivered (VLB); the chain as specified on the network without its drawn vessels under 20 um
(D20_A0); both (D20_VLB). A share is the step from A0 towards the real value over the whole gap; above 1 it
has passed the real value; it is not given where the gap is under half the SD between real eyes. No row
is added to another.

{{TWO_BY_TWO}}

## 5. The colleague's targets on four eyes of each design

`code/final_tables.py A0 VLB D20_VLB FD15_VLB` (`out/final_tables.md`): medians over the twelve networks
(lobules, sprouts and round 1 units; eyes 6001 to 6004; one acquisition each; n is in the head of each
column; SD between networks in brackets). "Chain as specified": A0. "Instrument changed": VLB (looks by
height, the estimate's law of a look, trains). D20_VLB: VLB on the slab without its drawn vessels under
20 um. FD15_VLB: VLB on the slab without the bed of the nerve fibre layer and without its drawn vessels
under 15 um, the closest probe ((25)). The verdict compares the last column with the first real set: meets within
one SD between real eyes, near within two (or within a tenth of the real value), else misses. A row that
"misses" in the last column while the column of VLB is at the real value is a row that the probes
overshoot (see (16)): the length of line at 0.5 W, the free ends at 0.4 W, the links, the tracer's numbers,
the level of the floor. `out/structured_table.md` has the rows of the returned table; `out/plex_tables.md`
the first look at PLEX Elite ((27)), which is not in this table.
The rows of the judge have no real column here; the judge's reference for the AngioVue is 0.556 (ridges over
V), 0.098 (grain of wide vessels), 13.8 mm/mm2 (skeleton) and 0.235 (median grey over V), for Triton 0.513
and 0.062.

{{FINAL_TABLES}}

## 6. The decision

**The combination that reproduces the targets for reasons that the evidence supports** is: the display of
the export (the colleague's finding), an instrument whose capillary has one look by the law of the estimate
(L and V), and a superficial slab that holds what a real one holds (drawn vessels as many as real pictures
show; a bed of the nerve fibre layer only where the layer is thick). Trains of red cells (B) belong to it
as a small term that costs time; they matter in the deep slab.

How far it reproduces them (section 5, (17), (25)): the changed instrument alone gives, on twelve networks
as delivered, the real brightness of the lines, the real amount of line at every cut on the AngioVue and
the real number of free ends in the tracer's drawing, and on a real layout the real closed share. With the
slab emptied of its nerve-fibre bed and its drawn vessels under 15 um it gives both closed shares of real
pictures on both devices. No probe by calibre gives everything at once: each leaves the bright lines less
connected than real ones (links 0.22 against 0.31) and takes a tenth of the brightness of the lines. That
last step is a network that has to be built, not a parameter.

Why each part is supported and not merely fitting:

- **L and V.** No number of either is tuned to a picture. One look for a lumen under the axial resolution
  is what a resolution element is; the law and its CV are those of the estimate that a device with one or
  three pairs of repeats computes ((6): 0.60 and 0.35 for four independent bands). They were then held
  against numbers they were not made for: the grain of wide vessels and the beading come out together
  (which the log-normal law could not do), the published ratio of the frame-to-frame variation of
  capillaries to that of large vessels (Yu 2023: 2.1) is theirs, and a real layout rendered through them has
  the real closed share (17). What stays a fit: the CV per device (0.60 and 0.35 are start values; the
  number of independent bands of a split spectrum, and of Triton's ratio method, is not published).
- **The drawn vessels.** That the trees bring too many vessels of 15 to 25 um towards the fovea is an
  independent count (the thin-twigs experiment on real pictures: 13.7 to 15.5 that stand out on the circle
  of 1.2 mm; 27.6 rows of 15 um and more in the node tables, 48 in all) and agrees with histology and OCTA
  counts of arteriole-venule pairs (9 and 7 pairs: Yu 2010, Bonnin 2015, abstracts). The probe was not
  fitted: its cut at 20 um is the calibre at which the node tables hold about the real count outside 1 mm.
- **The bed of the nerve fibre layer.** In vivo this bed exists where the layer is thicker than 17.9 um
  (Jia 2017); at 0.5 to 1.5 mm from the fovea the rule gives none temporally and 4 to 12 % of the device
  density elsewhere (the reading's derivation). The networks hold 6.3 to 9.3 mm/mm2 there.

**What a fit would have been, and was not taken.** A loss of capillaries without a cause (the renderer's
stand-in): the pictures do not need it. Slow speeds: every run is saturated. More speckle than the estimate
has: not needed (beading on the twelve networks 0.184 as delivered and 0.214 on the probe against 0.197 on
the AngioVue, 0.164 and 0.199 against 0.181 on Triton: the real value lies between the two networks, as
the real slab does). The flux by segment (C) on these networks: it would have fitted
the amount of line and the spread of deep lines with a flow that is twice as uneven as measured.

### What smooths a line that speckle has broken (asked by the coordinator after a look at real and rendered pixels)

Looked at pixel by pixel (`work/look_pixels_triton_superficial_probes.png`), a real Triton capillary is a
chain of dots and the rendered lines are smooth and two pixels wide. Two different things are in that.

First, **most of the smooth lines are not capillaries.** They are the drawn vessels of 10 to 20 um: such a
lumen fills more of the beam than a capillary and has 2.4 to 4 looks; it reads 0.55 V (under 15 um) and
0.69 V (15 to 20 um) on a bed of 0.39 to 0.41 V (the thin-twigs experiment's reading of the judging
renderer) and hardly breaks. With them left out the rendered bed is a field of dotted lines, as the
real one (same file, last panel).

Second, in the chain a capillary itself is smoothed at four places (`code/look_numbers.py`):

| step of the chain | what it does to a capillary pixel | stays or goes |
|---|---|---|
| looks of the lumen (3.2) and the law of a look (3.7), before the maximum | the value of one volume is under half its mean in 2.7 % of the draws (AngioVue: largest of 2.3 log-normal looks of CV 0.45; CV 0.36) and in 0.1 % (Triton, 0.30). With one look by height and the estimate's law: 17.6 % (CV 0.53) and 3.7 % (CV 0.31) | goes (I1, I2) |
| the maximum over the cells of a slab (3.7) | a dip is filled by any other vessel under the same A-scan (the bed of the nerve fibre layer over the superficial bed) | the rule stays; the second bed goes (N2) |
| merging of two volumes by their mean (3.8, AngioVue) | a dip shows only where both volumes dip | stays: the device does it |
| the Gaussian of `smooth_px` (3.8) | takes 36 % (0.5 px), 44 % (0.55 px) and 48 % (0.58 px) of the SD of a pixel-wise fluctuation and makes neighbours alike (correlation 0.26, 0.36, 0.41) | stays: real beading has that correlation at one pixel (0.28 to 0.43; the chain 0.27 to 0.35) |
| the beam (3.4) | nothing: it acts on the noise-free signal, before the speckle | - |
| the display (3.11) | nothing: it is linear up to the white | - |

## 7. What the instrument has to change

Numbering as the chain of the specification (chapter 3). "Kind" as there: P published, D derived, E start
value from an experiment, to be fitted.

**I1. Looks of a lumen (3.2; once per scene).** Replace

    phi = h_k (1 / 5 + 1 / (2 h))         if h > 10^-6, else 1

by

    phi = h_k x max(1 / 5, 1 / (2 h))     if h > 10^-6, else 1

(h_k: height of lumen in cell k under the fine pixel, um; 2 h: height of the whole lumen there). The looks
of a lumen then sum to max(1, 2 h / 5) wherever it lies in the raster of cells: 1.3 for a capillary of
6.5 um (2.3 before), 2.4 for 12 um, 4 for 20 um; from 40 um on the 8 looks that an A-scan sees, as before.
In the text of 3.2 "one look and one more for every 5 um" becomes "one look for every 5 um of its height
and at least one". Source: D (a lumen under the axial resolution is one resolution element); tested in (7)
(no stepping with depth: 1.02 to 1.03; plateau unchanged) and in (17). Cost: none (one line; the `looks`
array keeps its type).

**I2. The law of one look (3.7; per acquisition, before the maximum over the cells of a slab).** Replace

    xi_v[k] = exp(sd q - sd^2 / 2),   q = N^-1(N(z)^(1 / n[k]))

by

    xi_v[k] = Q(N(z)^(1 / n[k]))

Q: the quantile function of the mean of P independent Weibull variates, scaled to mean 1 and to the CV c of
a look (each variate then has the CV c sqrt(P); its shape k solves Gamma(1 + 2/k) / Gamma(1 + 1/k)^2 - 1 =
c^2 P). The normals z, their correlation along the fast axis, the looks n[k] that an A-scan sees, the
maximum over the cells and everything after it stay. `looks_gain(c, n)` becomes the mean of Q(u^(1/n)) over
u, and with it the plateau gain and e_S of 6.4. Reference: `chainm.LookLaw` (a table of the sorted means of
2,000,000 seeded draws, read by linear interpolation) and `chainm.project_law`.

| Parameter | A3 | T3 | P3 | Kind, source |
|---|---|---|---|---|
| `speckle_pairs` (new) P | 1 | 3 | 3 | P: B-scans per place and volume less one (2, 4, 4) |
| `speckle_cv` c | 0.60 (was 0.45) | 0.35 (was 0.30) | 0.35 (was 0.30) | E: the CV of the estimate for four independent bands, (6); the bands are an assumption. Beading on the twelve networks (with trains): 0.184 as delivered and 0.214 on the probe (real 0.197); Triton 0.164 and 0.199 (0.181). The judge's grain of wide vessels 0.106 (0.098) and 0.056 (0.062). Fit step 2 once the slab holds what it should |
| `overlap_b`, `looks_max`, `speckle_corr` | as specified | as specified | as specified | to be fitted again with I1 and I2 in (fit step 2), on the colleague's target 1 (the curve of length of line against the cut) beside the judge's ridges. On the twelve networks as delivered the lines are within one SD between real eyes by the first (0.341 against 0.326; 0.362 against 0.341 W) and near by the second (0.525 against 0.556 V; 0.540 against 0.513); on the probe both are a tenth low (0.289, 0.308 W; 0.459, 0.480 V) |

The 6 mm presets take the P of their device; their CV was not run. Cost: 1.3 s and 16 MB once per (c, P);
an acquisition takes as long as before (10 to 11 s on A3 and 5 to 7 s on T3 in this unoptimised code).

**I3. Red cells in single file (new, between 3.3 and 3.4; per volume and repeat; a switch `trains`,
default on for data sets, off where time counts).** For every vessel of the capillary model (a chain of
pieces between two junctions), from the stream `trains` of the volume: cell centres along the vessel as a
renewal process with gamma spacings (mean `cell_spacing_um` 20, SD `cell_spacing_sd_um` 8), each cell
`cell_length_um` 9 long. At repeat r of a B-scan the train has moved by r x v x `interscan_ms` (v the speed
of the red cells of the vessel, 1.3 mm/s where the network gives none). The moving share of a fine pixel of
the lumen at repeat r is

    m_r = cover x (1 - w + w x [a cell covers the place at repeat r] / 0.4455),
    w   = clip((12 - d) / (12 - 8), 0, 1)                       d: lumen in um; single file up to 8 um

(0.4455: the mean share of the length that cells of this train occupy), blurred by the beam as `moving` is
in 3.4. A pair of repeats sees the mean of its two times, and the signal of the cell of the volume is the
mean over the P pairs:

    s[k] = mean over the pairs of c / (B (1 - o) + c),    c = (G(m_r) + G(m_r+1)) / 2

Plasma between two cells is neither in c nor in the static part. Sources: spacing 19.5 to 20.5 um, SD 7.2
to 8.6, share of the length 0.41 to 0.48 (P: Bedggood 2024, Neriyanuri 2023, Ding 2025); speed 1.3 mm/s
(P; the specification's own `flow_v_ref`); the limits of 8 and 12 um are assumed. Reference:
`chainm.Scene.train_factors`, `Scene.moving`, the lines of `Scene.signals` that form the pairs, and
`rbc.arcs` (which piece lies where on which vessel). Cost: one painting of the moving share and one beam
filter per repeat and cell: 23 to 26 s per acquisition against 10 to 11 s (A3), 15 to 20 s against 5 to 7 s
(T3); one more uint8 array of cells x fine pixels per repeat (0.07 GB each on A3). What it carries: (5).
Labels: the expected ridge of a single-file lumen is 0.925 of the value without trains (0.443 against
0.479 V on a lone capillary of 6.5 um, A3); 6.4 multiplies e_S by 1 - 0.075 w.
Not to be built: trains whose time is that of the scan (11); gaps drawn per voxel (the specification's
E5: the maximum fills them).

**I4. The static noise is fitted on the ring, on a slab that holds the right amount (3.9, fit step 5).**
On eye 6001 with every vessel of the delivered networks in the slab the AngioVue floor has the real grain
(0.044 to 0.048 W against 0.042, SD 0.006 between real eyes); over the twelve networks it is 0.031 as
specified, 0.028 with the instrument changed and 0.025 on the probe, and under the hand tracings 0.03
against 0.048. The numbers of 3.9 were fitted in the avascular zone; the ring between the capillaries of a
real AngioVue picture is grainier than K cells of that noise make it, and the more so the less the slab
holds. Triton keeps the real grain (0.056 against 0.055). Cost: none; it is a statistic for the fit (the
colleague's target 8 in the ring), not a new term.

**I5. One display per export (3.11, fit step 4).** The preset of a device needs a white per export, fitted
on the colleague's target 1. With the instrument changed the twelve networks have the lines of ROSE-1
(0.341 against 0.326 W; SD between real eyes 0.042) and of OCTAGON (0.362 against 0.341; SD 0.025) as they
are delivered, and lines that are a tenth too dim on the probe (0.289, 0.308): the white of these two
exports needs no change now and is fitted last, on the network that is then there. Cardiff (0.478) is the same instrument shown 1.4
times brighter with its wide vessels clipped (its floor 0.227 against 0.178 W and its grain 0.070 against
0.055 are in the same ratio, its beading is the same), and the Giarratano regions (0.411) are an AngioVue
export 1.25 times brighter than ROSE-1.

**What "visible" means then.** Nothing is invisible by rule. `visible_<slab>` of 6.4 keeps its definition
(the expected ridge stands above the level that the static noise stays below in 97.5 % of the draws) with
the looks of I1 and the gain of I2 in e_S; a capillary that one acquisition breaks stays visible, as a
grader draws it (the hand tracing has 1.2 free ends per mm where the tracer finds 6 on the same real
pictures). If a training loss should not punish a line that the acquisition did not show, a second label
is the place for it: `shown_<slab>` = `visible_<slab>` and the acquired picture at the nearest centre-line
pixel at or above theta_S (not built here).

## 8. What the network has to change

**N1. The drawn vessels of the macula.** A 3 mm field must not hold more bright unbroken vessels than a
real picture shows. Now: 7.1 to 7.9 mm/mm2 of drawn vessels in the superficial slab of the ring of 0.5 to
1.4 mm, median lumen 13 to 14.5 um; 15.4 / 31.5 / 37.5 / 48.0 drawn rows cross the circles of 0.6 / 0.8 /
1.0 / 1.2 mm (the thin-twigs experiment's count of the node tables). Asked: the real counts of vessels that
stand out, 4.5 to 5.3 / 8.9 to 10.1 / 11.9 to 12.6 / 13.7 to 15.5 on those circles (the same experiment, on
OCTAGON, AROMA and ROSE-1), with the wider calibres of real vessels (24 to 28 um of apparent width). What
goes beyond that count has to be capillary: a lumen of capillary order and the bed's course, part of the
bed's mesh, or not there. Narrowing the twigs to the first and second order (8.4 to 12.1 um) is not enough
(19). Tests for a design, under the changed instrument, at equal length of line: links at 14 mm/mm2 0.31
(now 0.42 to 0.43 on the twelve networks; on eye 6001 without drawn vessels under 20 um 0.22 to 0.24, under
15 um 0.25 to 0.27, under 12 um 0.32 to 0.36), largest piece at 15 mm/mm2 0.10 to 0.11 (now 0.18), closed
share at 15 mm/mm2 0.09 to 0.16 (now 0.28 to 0.29), free ends per mm at the cut that leaves 10 mm/mm2 34 to
40, length of line at 0.5 W 6.5 to 7.6 mm/mm2, rater's closed share 0.01 to 0.02 (now 0.13 to 0.16).
Taking vessels out by calibre cannot meet all of them: the closest probe ((25): none under 15 um, no bed of
the nerve fibre layer) has both closed shares, the brightness and the beading of real pictures and leaves
the links at 0.21 to 0.23 and the largest piece at 0.05 to 0.06. The vessels that stay have to be fewer,
and longer and wider than the twigs of 15 to 20 um that the node tables bring to the macula.
This is the node table of the eye (the growth engine's trees towards the macula), as the thin-twigs
experiment said from its side; a rule for twigs cannot widen or remove a vessel. It is for the owner.

**N2. The bed of the nerve fibre layer** by the specification's own rule (section 3.6 of the capillary
specification: sheets only where the layer is thick enough): in the ring of 0.5 to 1.4 mm it has to fall
from 6.3 to 9.3 mm/mm2 to about a tenth of its ceiling (2 mm/mm2), none temporally. In the pictures that
is worth: floor level 0.166 to 0.157 W (real 0.141), median grey over V 0.278 to 0.248 (0.235), judge's
skeleton 19.1 to 15.6 mm/mm2 (13.8), rater's closed share 0.138 to 0.092.

**N3. The capillary bed itself stays as dense as it is.** The pictures do not ask for fewer capillaries
(a superficial bed of 10 mm/mm2 shows 13 mm/mm2 of line where real pictures show 21), not for fewer
cross-links (X), not for cross-links at another depth (9), and not for dim cross-links (18).

**N4. What a flow solution has to carry**, for the day the instrument reads it (not before N5):
per segment `haematocrit` (discharge) and `cells_per_mm` (red cells per length of vessel; the instrument's
train and its mean signal read this), `speed` of the red cells (mm/s, signed along the piece), and in the
description the law of division. The law: the logit law fitted on human retinal junctions (Ding 2025); not
the rat law with its standard constant (X0 0.964), which leaves 1.5 to 6 % of the capillary length without
cells where people show about 2 % of tubes without cells as a lower bound of unknown tightness and no empty
branch among 60 junctions. `code/rbc.py` is a reference (36 checks).

**N5. The flow has to be as even as measured before a picture reads it.** SD over mean of the red-cell
flux per segment 1.4 to 1.6 (published 0.65: Ding 2026; 0.63 in the mouse), of the speed 1.2 (0.50); 7 to
13 % of the length nearly at rest. Until then the instrument runs saturated (`flow_alpha_per_ms` 0) and
without densities.

**N6. The deep bed** is open: its strands read as a net of polygons (alignment -0.17 against +0.06 to
+0.21 in real deep slabs) under every instrument model, and no probe of this part touched its layout
(a thinner deep bed: (20)).

## 9. The two solves that disagree on the speed (the coordinator's note of 12:28)

Both are right about what they solved; they differ in the boundary, the region and the statistic.

| | this part (`code/run_flow.py`) | the anatomy judge (`round2/judging/anatomy`) |
|---|---|---|
| boundary conditions | the designs' own (prototype form of 5.4): the flow of every feeding unit is given at the base of its twig, the bases of draining twigs hold venous pressure | the specification's (5.4) as the judge read them: every arterial root receives the demand of the tissue nearest to it, venous roots hold the pressure of the venous tree |
| haematocrit | 0.40 | 0.36 |
| where | capillary vessels of the whole 3 mm field, the bed of the nerve fibre layer included | ring of 0.5 to 1.4 mm, three beds |
| lobules 6001: mean; median (mm/s) | 0.84; 0.48 | 1.08; 0.67 |
| sprouts 6001 | 0.74; 0.47 | 0.94; 0.59 |
| units 6001 | 0.45; 0.25 | 0.65; 0.35 |
| SD over mean | 1.2 to 1.3 | 0.9 to 1.4 |

Mean against median is a factor of 1.6 to 1.8 in both; the rest (1.3 to 1.4) is the boundary and the
region. For the instrument's flow response (3.3, D6) neither matters at the median: a capillary at
0.48 mm/s reads 0.975 of its saturated signal on the AngioVue and one at 0.67 mm/s 0.994. What the response
would act on is the slow end, and that is the same in both solves (7 to 13 % of the length nearly at rest
against a published 2 % as a lower bound) and is the unevenness of N5, not a property of real beds. The
boundary to use is the specification's (the tissue gets what it asks for; its mean is the nearer to the
published 1.18 to 1.49 mm/s), and the response should stay off until the spread is the measured one; this
part's runs with flow scaled every network to a median of 1.3 mm/s.

## 10. What remains unexplained, and limits

1. **The deep slab at a fixed share of white.** With the instrument changed (twelve networks) the deep
   closed share at equal length is 0.075 and 0.083 against 0.042 (ROSE-1) and 0.065 (OCTAGON) and the cut
   that leaves 15 mm/mm2 0.461 and 0.479 against 0.423 and 0.458, but the rater's number is 0.45 and 0.51
   against 0.05 and 0.19, the tracer's free ends 3.8 and 3.7 per mm against 8.5 and 6.1, and the deep
   lines of the AngioVue bead less than real ones (0.208 against 0.251; Triton 0.197 against 0.210). Real
   deep lines differ more from each other (SD 0.10 W against 0.08) with a longer dim end; the flux by
   segment gives that spread and joins the bright lines (2); a deep slab with three quarters of its line
   comes half of the way (20). Candidates not decided here: a flow that is even, the layout and the amount
   of the deep bed, the display of the deep export.
2. **Alignment of the deep strands** (N6: -0.19 and -0.17 against +0.06 and +0.12), and of the superficial
   bed (twelve networks: -0.04 and -0.08 as delivered, +0.08 and -0.06 on the probe, real +0.19 and +0.09;
   on eye 6001 sprouts has -0.17 to -0.02 with the drawn vessels out, where lobules has +0.14).
3. **Which vessels of 15 to 20 um a real slab keeps** (16): a cut by calibre cannot be right at both ends.
4. **The AngioVue floor in the ring** (I4).
5. **Between acquisitions.** At the real error of registration a rendered pair has the real pair measures
   (22); what is left is small: whole stretches of 60 um and more that one acquisition lacks (2 % a minute
   apart, 5 % weeks apart; the model 0 to 1 %), and the variation of a capillary centre-line pixel between
   frames (0.19 to 0.24 against a published 0.33, wide vessels 0.12 against 0.16; (21)).
6. Limits of the work: one eye (6001) for nearly every experiment, four for the closing table, one
   acquisition per network; two devices ({{PLEX_LIMIT}}), no 6 mm preset; saturated flow, no motion; the probes leave segments out of
   the drawing and are no designs (a wide vessel then ends where its thin continuation was taken); the
   hand tracings have one depth and one capillary lumen; the CV of a look rests on an assumed number of
   independent bands; the judgement of sheets by eye is that of an AI vision model. Nothing here was seen
   by a blind panel. The thin-twigs counts and the reading's numbers are colleagues' work, used as they
   report them.

## 11. Sheets

{{SHEETS}}

## 12. Files

- `log.md`: the running log of both agents (every hypothesis, run and result, with the time of the clock).
- `model_answer.md`: this report (made by `code/assemble.py` from `work/answer_parts/`).
- The chain and the models: `code/chainm.py` (the chain with its switches), `code/rbc.py` (red cells at
  branches), `code/run_models.py` (variants, probes, measures), `code/run_flow.py`, `code/run_tracing.py`,
  `code/build_tracing_net.py`, `code/build_twig_nets.py`, `code/run_average.py`, `code/sampling_e.py`,
  `code/pairs_warp.py`, `code/pairs_shift.py`, `code/mc_pair.py`, `code/mc_family.py`, `code/geometry_d.py`.
- New measures with their tests: `code/orient.py`, `code/nlf.py`, `code/closed_parts.py`, `code/cross_dim.py`
  (`code/test_*.py`; results in `out/test_*.json`), `code/deep_under.py`, `code/net_calibre.py`,
  `code/thin_kept.py`, `code/look_numbers.py`.
- Tables: `code/shares.py`, `code/shares2.py`, `code/final_tables.py`, `code/structured_table.py`,
  `code/tables_m.py`, `code/quick_table.py`, `code/tracing_table.py`, `code/average_table.py`,
  `code/pairs_table.py`; sheets: `code/sheets2.py` (`code/sheets_m.py` is the first agent's); queues:
  `code/batch*.sh`.
- For the renderer: `code/render_vl/make_patch.py`, `code/render_vl/octa_render_vl.patch`,
  `code/render_vl/octa_render.py` (the patched copy), `code/render_vl/port_check.py`,
  `code/render_vl/port_table.py`.
- Numbers: `out/models__<device>.jsonl` (every rendering through the colleague's and the judge's measures;
  devices `angiovue_3mm`, `triton_3mm`, `plex_3mm`), `out/pairs__<device>.jsonl`, `out/port__<device>.jsonl`,
  `out/tracing__angiovue_3mm.jsonl`, `out/average__<device>.jsonl`, `out/pairs_warp.jsonl`,
  `out/final_tables.md` and `.json` (section 5), `out/structured_table.md` and `.json` (the rows of the
  returned table), `out/each_alone.md` (A0, L, the law at equal CV, B, C, each alone, eye 6001),
  `out/combinations.md` (eleven combinations, eye 6001), `out/plex_tables.md`, `out/port_table.md`,
  `out/shares.md`, `out/shares2_VLB_D20.md`, `out/tracing_table.md`, `out/pairs_table.md`,
  `out/flow_summary.json`, `out/net_calibre.json`, `out/net_length.json`, `out/sampling_e.json`,
  `out/orient__*.jsonl`, `out/nlf__*.jsonl`, `out/closed_parts__*.jsonl`, `out/cross_dim.json`,
  `out/deep_under.json`, `out/mc_pair.json`, `out/mc_family.json`.
- `work/nets/` (the networks with flow, the tracing networks, the twig-rule network), `work/flow/` (the
  solves), `work/renders/<device>/<variant>/` (pictures; `renderer_asis`, `renderer_vl` and
  `renderer_vlprobe` are the common renderer's), `work/look_*.png` (looks at pixels; not sheets),
  `work/sheets_before_1527/`.

{{RENDERER}}
