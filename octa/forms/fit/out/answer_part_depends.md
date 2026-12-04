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
