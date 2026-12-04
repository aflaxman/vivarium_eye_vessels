# Log of the check (stage 3 of 3) of octa/forms: forms and fitted numbers of the instrument

Written by the checking agent (an AI model). Clock: UTC, 3 to 4 December 2026. Nothing of the colleagues'
files is changed; everything of mine is under octa/forms/verify/. No ROSE-1 picture, label or per-pixel array
is read by my code (ROSE-1 enters only as the colleagues' rows of numbers under octa/restricted/forms/fit/).
Never opened: Giarratano 31 to 55, the ROSE-1 test folder, OCTA-500.

## 23:50 start
- No NOTE_FROM_THE_COORDINATOR_* in octa/forms/ or octa/forms/verify/.
- Read: NOTE_instrument_amendment_1905.md (with its additions of 20:33 and 22:00), the fit's short answer,
  its section 8 (for the specification) and its method, fitlib.py, run_check.py, make_check_forms.py,
  check_forms__angiovue_3mm.json and __triton_3mm.json, the tool's forms.py, layouts.py, stats.py, cases.py.
- First things seen in the files, to be followed up:
  (1) the log-normal form has 3 free numbers (CV, constant, smoothing), the Weibull forms 6 (CV, constant,
      depth, smoothing, limit, P): "highest cost in every fit" compares forms of unequal freedom;
  (2) the planted truths A and B are both Weibull; no log-normal truth went through the fit;
  (3) the "ne" variant (smoothing held, edge out of the cost): LN-D17 4.32 against W-D17 2.77, W-I1 3.16,
      W-light 2.37 on the AngioVue; on the Triton LN-D17 2.45 against 1.29, 1.32, 0.53.

## 23:57 my own statistics return planted answers (code/mystats.py, code/test_mystats.py -> out/planted_mystats.json)
Question: does my measuring code (numpy, scipy, skimage; nothing of the colleagues', the continuity measures
or the judge) return what is planted? Pictures drawn by my own generator at 10 um a pixel.
- Width of ridges (Gaussian lines, planted 15 / 20 / 25 / 30 um; after the pixel 16.5 / 21.1 / 25.9 / 30.8;
  expected with the measure's own smoothing of 0.5 px 20.2 / 24.2 / 28.5 / 32.9): returned 18.3 / 24.18 /
  28.49 / 32.28. A step of 4.8 um in the picture comes back as 4.3 um between 20 and 25, 5.9 between 15 and 20.
- Beading (brightness swinging by 0, 10, 20, 30 % with a period of 6 px; expected 0, 0.0673, 0.1346, 0.2019):
  returned 0.000, 0.0662, 0.1323, 0.1983; correlation at one pixel 0.495 for 0.5.
- Brightness of ridges over the white and over the plateau of a wide bar (expected 0.298, 0.480, 0.663):
  returned 0.302 / 0.305, 0.487 / 0.492, 0.671 / 0.678.
- Free ends at equal length (20 bright segments, 10 dim ones that the cut must drop): 40 ends on 9.87 mm/mm2:
  5.88 per mm (planted 6.17 at the asked 9.41 mm/mm2; the cut cannot split a line of even brightness).
- Closed share: a closed grid 0.65, half of the walls broken 0.18, all broken 0.00.
Reading: the measures return planted widths, beading and brightness to 1 to 3 % (the width of a line of 15 um
reads 2 um low, which is under two pixels), and order planted continuity. They are other definitions than the
judge's and the continuity measures', so my numbers are not theirs; the same code is used on real and rendered.

## 00:00 Giarratano check regions 22 to 30 with my statistics (code/run_mine.py, analyse_mine.py)
Question: with my own statistics, on the hand layouts (hand_w) of the nine check regions, rendered by the
colleagues' tool at the colleagues' numbers (fit/out/check_forms__angiovue_3mm.json; exactly the calls of
fit/code/run_check.py), does the choice come out again: (1) the law of I2 over the log-normal law, (2) no
decision between D17 and I1, (3) the light's form not adopted?
Run: `run.sh run_mine.py giarratano hand_w seeds=4 labels=spec,vl,ne:*,fit8:*,fit:*,d14:*` (13 labels, 468
renderings, 66 s) -> out/mine__giarratano__hand_w.jsonl, .md, .json. No coordinator's note before the run.
Result against the real regions (miss; in SE of the nine pairs), real means: ridges over W 0.453, width of
ridges 22.4 um, beading 0.177, cut for 15 mm/mm2 0.347 W, free ends 27.3 per mm, closed share 0.028:

| label | ridges over W | width (um) | beading | cut | ends per mm |
|---|---|---|---|---|---|
| spec (LN 0.45, B 0.32) | -0.010 (-0.8) | -0.64 (-2.7) | -0.018 (-1.0) | +0.016 (+1.4) | -1.4 (-1.0) |
| vl (I1 0.60, B 0.14) | +0.003 (+0.4) | +0.40 (+2.1) | -0.013 (-0.7) | +0.020 (+2.2) | -0.2 (-0.1) |
| ne:W-D17 (0.52, B 0.23) | +0.025 (+3.0) | -0.34 (-1.6) | -0.036 (-2.0) | +0.043 (+6.7) | -1.7 (-1.4) |
| ne:W-I1 (0.50, B 0.19) | +0.013 (+1.4) | +0.04 (+0.2) | -0.027 (-1.6) | +0.032 (+4.0) | -0.9 (-0.7) |
| ne:LN-D17 (0.50, B 0.16) | +0.024 (+2.7) | +0.03 (+0.2) | -0.026 (-1.5) | +0.040 (+5.5) | -1.7 (-1.6) |
| ne:W-light | +0.060 (+8.2) | -0.06 (-0.3) | -0.028 (-1.5) | +0.071 (+7.4) | -1.6 (-1.5) |
| fit8:W-D17 (+0.10 px) | -0.038 (-2.5) | +0.96 (+5.5) | -0.002 (-0.1) | -0.014 (-0.9) | -0.9 (-0.6) |
| fit8:W-I1 (+0.02 px) | +0.005 (+0.5) | +0.30 (+1.6) | -0.023 (-1.4) | +0.026 (+2.8) | -1.0 (-0.8) |
| fit:W-D17 (+0.13 px) | +0.011 (+1.3) | +1.04 (+5.5) | -0.039 (-2.1) | +0.023 (+3.9) | -3.9 (-3.9) |

Closed share: +0.03 to +0.06 under every label at 1.1 to 1.5 SE; my closed share is no measure here (the
nine-region mean of one label goes 0.108, 0.048, 0.097, 0.044 from seed to seed).
Planted (the rendering of a label with seed 4 stands in for the real regions, seeds 1 to 3 are the candidates):
truth ne:W-D17 -> itself within 1.0 SE in brightness, width, beading, cut (ends +4.2 SE, see below); ne:W-I1
rejected by brightness (-0.011, -3.9 SE); ne:LN-D17 not rejected (largest 2.8 SE, ends). Truth ne:W-I1 -> itself
within 2.1 SE (ends +2.9); ne:W-D17 rejected by width (-0.46 um, -3.7 SE). Truth ne:LN-D17 -> itself within 1.9
SE; ne:W-D17 rejected by width only (-0.52 um, -3.7 SE), ne:W-I1 by brightness (-4.8 SE).
Seed to seed, the nine-region mean of one label moves by (SD, pooled over the labels): brightness 0.0023,
width 0.10 um, beading 0.008, cut 0.004, ends 0.59 per mm, closed share 0.033. For ends and closed share that
is as much as or more than the SE of the nine pairs: the regions share something of a seed (the floor's
field is the same array in every region of 91 px), so an "SE of the pairs" understates their noise. The
colleagues' own statistics on the same regions: seed SD of the nine-region mean 0.36 ends per mm, 0.018 closed
share (ne:W-D17 0.128, 0.133, 0.093 by seed; every label is lowest at seed 3).
Reading.
(1) The law does NOT come out again on the hand-layout regions: the log-normal form at its own fitted numbers
    lies between the two Weibull forms in every statistic, and the specification's preset as it stands is
    within 3 SE in every statistic of mine. A planted log-normal truth is told from W-D17 only by 0.5 um of
    width.
(2) D17 against I1: at the fitted numbers the two differ by 0.38 um of width and 0.012 of brightness, and my
    statistics tell planted ones apart at 3.7 to 3.9 SE; against the real regions I1 is nearer in every
    statistic but by less than what both miss alike (cut +4 to +7 SE). "Not decided, regions lean to I1"
    comes out again.
(3) The light's form: ridges 0.060 too bright (+8.2 SE), cut +7.4 SE: not adopted comes out again.
(4) The declared fits of D17 (+0.10 to +0.13 px of smoothing) render ridges 1.0 um too wide (5.5 SE): the
    regions do not bear that smoothing; comes out again.

## 00:02 The assumptions of a layout, varied, on the same regions (variants of run_mine.py; tag variants)
Run: seeds=2, labels spec, vl, ne:W-D17, ne:W-I1, ne:LN-D17, fit8:W-D17, fit8:W-I1; thin lumens -1 / +1 um, the
axis of every line at 30 / 70 um, a tenth of the thin stretches removed at random / the dimmest
(out/mine__giarratano__hand_w__variants.*).
Result (miss against real; in SE):
- lumen -1 um: brightness -0.025 for every form (ne:W-D17 0.000, ne:W-I1 -0.012, ne:LN-D17 +0.006, all within
  1 SE); width ne:W-D17 -0.56 um (-2.4 SE), ne:W-I1 -0.15, ne:LN-D17 -0.21; cut +0.9 to +3.1 SE.
- lumen +1 um: every fitted form too bright (+0.038 to +0.051, 5.2 to 7.1 SE) and the cut +6.7 to +8.3 SE;
  width ne:W-D17 -0.07 um (-0.3 SE), ne:W-I1 +0.28 (+1.5), ne:LN-D17 +0.39 (+2.0).
- depth 30 or 70 um: nothing moves by more than 0.15 um or 0.003.
- a tenth of the lines removed: brightness -0.011 to -0.015 and cut -0.012 to -0.016 (nearer to real), free
  ends 0.5 to 1.5 per mm fewer (ne:W-D17 -3.3 / -3.7 SE, ne:LN-D17 -3.4 / -3.6, ne:W-I1 -2.0 / -2.4); width
  unmoved.
Reading. One micrometre of lumen moves the brightness by twice what parts D17 from I1 and turns "I1 nearer"
round in the width (with +1 um D17's ridges are the right ones); the depth of a line does nothing; missing
lines do not change the order of the forms. Under no variant is the log-normal form farther from the real
regions than both Weibull forms by more than 1 SE. So: "not decided" survives every variant; "the regions
lean to I1" does not survive +1 um of lumen; a preference for the Weibull law is seen under none.

## 00:04 The fit's own cost on the check parts (code/check_cost.py -> out/check_cost.md, .json)
Question: the law was chosen by the cost on the FIT parts ("the log-normal form has the highest cost in every
fit"). The fit rendered every fitted form on the check parts too. What is the same cost there?
Run: the fit's rows as they are (restricted/forms/fit/check__rose1__self_w.jsonl and real__rose1.jsonl, numbers
only, means over scans written; fit/out/check__giarratano__hand_w.jsonl; check__octagon__self_w.jsonl;
check__aroma__self_w.jsonl), the fit's recipe (squared mean miss in SD between the real pictures of the fit
part, summed over the cost statistics), a bootstrap over the check pictures (2000 draws).
Result, AngioVue (10 ROSE-1 check scans + 9 Giarratano check regions; cost | without the edge of wide vessels):
fit:LN-D17 5.52 | 2.47; fit:W-light 6.25 | 4.52; ne:W-light 6.31 | 3.06; fit:W-I1 9.29 | 7.19; fit:W-D17 10.67 | 8.48;
spec 10.89 | 7.54; ne:W-D17 12.80 | 9.28; fit8:W-I1 14.08 | 11.91; ne:W-I1 14.81 | 12.13; fit8:W-D17 17.68 | 16.67;
vl 19.59 | 17.15. (No ne:LN-D17 was rendered on the ROSE-1 check scans; on the regions it has 0.17, the lowest.)
ROSE-1 alone: LN 5.32, W-D17 7.93, W-I1 8.18, ne:W-D17 11.98, ne:W-I1 14.32. Regions alone: LN 0.20, W-I1 1.11,
W-D17 2.74, ne:W-I1 0.49, ne:W-D17 0.83.
Share of bootstrap draws in which the log-normal fit has the lower cost: against fit:W-D17 0.86, fit:W-I1 0.75,
fit8:W-D17 1.00, fit8:W-I1 0.91, ne:W-D17 0.79, ne:W-I1 0.91 (regions alone 0.92 to 1.00; ROSE-1 alone 0.67 to 1.00).
The specification's preset as it stands against the proposal's fits: lower than ne:W-D17 in 0.58 of the draws,
than ne:W-I1 in 0.72.
Where it comes from: on the fit scans the log-normal form paid for the grain of wide vessels (+1.75 SD); the
check scans' wide vessels are grainier (0.116 against 0.097, the fit's own remark), and there the log-normal
form's grain is right (+0.41 SD) and the Weibull forms' too low (-1.2 to -2.5 SD).
Triton (12 OCTAGON check eyes): fit:W-I1 2.24, fit8:W-D17 2.81, fit:W-D17 3.64, ne:W-I1 3.64, fit:LN-D17 4.57,
ne:W-D17 4.63, spec 5.76, vl 9.83; without the edge ne:W-I1 0.72, ne:W-D17 1.14, spec 2.12, fit:LN-D17 3.47 (spec lower
than ne:W-D17 in 0.09 of the draws, than ne:W-I1 in 0.01). PLEX Elite (6 scans): fit:W-I1 3.1, the others 7 to 39.
Reading. On the AngioVue the order of the laws turns round out of sample: by the fit's own cost and the
fit's own renderings the log-normal form is the LOWEST on the check parts, not the highest. "Fitted here on
the AngioVue" is therefore no evidence for the law of I2; the law rests on the raw volume alone. The
proposal's AngioVue numbers are not better on the check parts than the specification's preset as it stands.
On the Triton the variant's numbers do hold out of sample (without the edge they are the lowest).
Also seen in the files: the proposal of section 8.2 (the fitted CV WITH the published constant) is a pair of
numbers that no fit returned and that was never rendered on a check part; queued (labels prop:*).

## 00:08 OCTAGON check eyes (Triton, tracer layouts self_w) with my statistics
Run: `run.sh run_mine.py octagon self_w seeds=1 labels=spec,vl,ne:W-D17@2,ne:W-I1@2,ne:LN-D17,fit8:W-D17,fit8:W-I1,fit:LN-D17`
(12 check eyes, 380 s) -> out/mine__octagon__self_w.*; planted: seed 2 of ne:W-D17 and of ne:W-I1 as the truth.
No coordinator's note before the run.
Result against the real eyes (real: ridges over V* 0.406, width 22.6 um, beading 0.127, cut 0.327 W, free ends
29.5 per mm, closed share 0.064; miss, in SE of the twelve pairs):

| label | ridges over V* | width (um) | beading | cut | ends per mm | closed share |
|---|---|---|---|---|---|---|
| spec (LN 0.30, B 0.50) | -0.020 (-6.6) | -1.53 (-5.7) | +0.005 (+1.5) | -0.006 (-1.6) | +3.1 (+6.9) | -0.014 (-2.1) |
| vl (I1 0.41, B 0.40) | -0.031 (-9.6) | -1.32 (-4.8) | +0.023 (+7.6) | -0.019 (-4.7) | +4.9 (+10.5) | -0.023 (-2.9) |
| ne:W-D17 (0.30, B 0.59) | -0.033 (-10.5) | -1.59 (-5.9) | +0.004 (+1.2) | -0.013 (-3.3) | +4.4 (+9.6) | -0.013 (-2.2) |
| ne:W-I1 (0.28, B 0.48) | -0.023 (-8.1) | -1.46 (-5.3) | +0.009 (+2.4) | -0.007 (-2.0) | +3.9 (+8.6) | -0.024 (-3.7) |
| ne:LN-D17 (0.34, B 0.65) | -0.048 (-13.3) | -1.55 (-5.6) | +0.017 (+4.7) | -0.030 (-7.1) | +5.9 (+11.3) | -0.021 (-3.0) |
| fit8:W-D17 (0.48, +0.15 px) | -0.073 (-18.3) | -0.57 (-2.1) | +0.025 (+5.4) | -0.046 (-9.6) | +6.3 (+15.2) | -0.033 (-4.1) |
| fit8:W-I1 (0.42, +0.20 px) | -0.047 (-14.0) | +0.01 (0.0) | +0.024 (+5.8) | -0.023 (-5.3) | +4.5 (+10.7) | -0.028 (-3.7) |

Planted: truth ne:W-D17 -> itself within 2.1 SE in all eight statistics; ne:W-I1 rejected (brightness +0.010,
14 SE; cut 9.8 SE; width +0.13 um, 3.5 SE); spec rejected (brightness 13.5 SE, ends -5.2 SE). Truth ne:W-I1 ->
itself within 2.3 SE; ne:W-D17 rejected (brightness -9.8 SE, width -0.15 um, -4.9 SE); spec differs by 0.004 of
brightness over V* (5.1 SE) and nothing else over 2.8 SE.
Reading. (1) D17 against I1: the two differ by 0.010 of brightness, 0.13 um, 0.005 of beading, 0.4 ends per mm;
both miss the real eyes by 1.5 um of width, 4 ends per mm and 0.02 to 0.03 of brightness. Nothing decides:
comes out again. (2) What every form misses alike comes out again with other measures: ridges 1.3 to 1.6 um
too narrow at the preset's smoothing, 3 to 6 too many free ends per mm (7 to 15 SE), the bed too open
(closed share 0.03 to 0.05 for 0.064). (3) The fits with the smoothing free (fit8) close the width and lose
brightness, cut and ends: the preference for the variant comes out again on the Triton. (4) In my
statistics of thin vessels the specification's preset as it stands is as near as the variant's numbers
(they are nearly the same picture: CV 0.30 for 0.28 to 0.30, constant 0.50 for 0.48 to 0.59). My statistics hold
nothing of wide vessels (no grain, no edge), which is where the fit's cost prefers the variant (00:04).
(5) My brightness of ridges has the other sign than the fit's `ridge_over_V` on the same eyes (theirs: +0.75 SD
too bright under ne; mine: 0.02 to 0.03 too dim): the two measures take other populations of ridge (mine every
crest over 0.15 W, the judge's a brighter set). I did not resolve it; "capillaries too dim / too bright by so
much" is therefore a statement about a measure, and with it the fitted constant.

## 00:09 The proposal as section 8.2 writes it: the fitted CV WITH the published constant
Question: section 8.2 and presets_fitted.json ("entry_for_the_specification") give speckle_cv 0.52 / 0.50 and say
overlap_b 0.32 "stays". The CV was fitted together with a constant of 0.23 / 0.19. Was the pair (0.52, 0.32) or
(0.50, 0.32) ever rendered? Not in any fit or check file. Rendered here on the nine Giarratano check regions
(labels prop:*, out/extra_forms__angiovue_3mm.json, three seeds; `theirs=1` adds the fit's own cost statistics
by fitlib.cost_measure; my renderings of ne:* and spec return the fit's check numbers exactly: 0.83, 0.49, 0.17,
1.95, so the rendering path is theirs).
Result, the fit's statistics (miss in SD of the fit part; cost; width of ridges, in SE of the nine pairs):
prop:W-D17 ridges over W -0.97, beading -0.45, cost 1.14, width -1.35 um (-6.5 SE); prop:W-I1 -1.48, +0.07, cost 2.19,
width -0.91 um (-4.4 SE); for comparison ne:W-D17 0.83 and -0.87 um, ne:W-I1 0.49 and -0.24 um, ne:LN-D17 0.17 and
-0.20 um, spec 1.95 and -1.36 um. My statistics: prop:W-D17 brightness -0.003, width -0.64 um (-2.8 SE), beading
-0.029; prop:W-I1 -0.024, -0.42 um, -0.020; spec -0.010, -0.64 um, -0.018.
Reading. With the published constant the ridges of the regions are 0.9 (I1) to 1.35 um (D17) too narrow at the
preset's smoothing by the fit's own width statistic, as under the specification as it stands (-1.36 um).
"On hand layouts the ridges are right at the preset's under I1" holds at the fitted constant (0.19) only. The
pair written into 8.2 is a point that no fit returned; on these regions W-D17 at (0.52, 0.32) and the
specification's log-normal preset at (0.45, 0.32) are the same picture to my statistics.

## 00:10 PLEX Elite: is what is said of it carried by more than one eye?
From the fit's rows (design__aroma__self_w.jsonl, real__aroma.jsonl) and the split's eye codes (counted, none
printed). The six fit scans are six different eye codes of three code patterns, the six check scans six others;
whether two codes are one person cannot be read from the codes (as stage 1 said). Per scan: at the three
lowest constants of each scan's design points (0.21 to 0.35) the rendered ridges over V are too dim in 16 of
18 cases under W-D17 (by 0.01 to 0.25) and in 16 of 18 under W-I1; so "the constant runs to the lower edge of
its box" is carried by all six scans, not by one. The six design scans' real ridges over V (0.544, SD 0.040)
are not other than the eighteen other measured scans' (0.518 and 0.519). On the six check scans the fit's own
cost (check_cost.md) has fit:W-I1 3.1, fit:W-D17 7.5, fit:LN-D17 9.4, ne:W-D17 18.5: "the log-normal form has the
highest cost there too" holds on the fit scans and not on the check scans (it is lower than ne:W-D17 and
fit8:W-D17 in every bootstrap draw, higher than fit:W-I1 in every draw). Reading: "no usable numbers" stands
and is carried by six eyes; "what carries over: the log-normal law has the highest cost" does not stand.

## 00:13 Is a fit on a tracer's layout circular? A planted answer (code/circular.py, analyse_circular.py)
Question: the tracer finds the bright lines. Render a hand layout under known numbers, let the tracer lay out
the rendering as it lays out a real picture (layouts.self_layout, then lumens from ridge widths with the same
curve), fit on that layout: do the hand layout's numbers come back?
Run: 21 Giarratano fit regions, hand_w layouts; truth W-D17 at CV 0.52 and B 0.23 (the proposal's fitted pair),
seed 101, the display of the export; both layouts rendered on a grid of 5 CVs (0.32 to 0.72) x 5 constants
(0.115 to 0.46), seed 1; statistics mine; a polynomial of the second degree through the cells of each statistic,
the least sum of squared misses, a bootstrap over the regions (400). 244 s. No coordinator's note before the run.
Result.
- Layouts: the hand's 25.0 mm/mm2, the tracer's on the rendering 21.1 (0.84 of the length; on real regions the
  colleagues have 20.8 for 26.8); mean lumen 9.35 and 9.52 um; share of thin length over 9 um 0.28 and 0.31.
- At the planted numbers the TRUE layout returns the truth picture (brightness -0.003, -1.1 SE; beading -0.006;
  width +0.04 um; ends -0.2 per mm; closed share -0.016, -2.2 SE). The TRACED layout: brightness -0.011
  (traced - true -0.009, -1.6 SE), beading +0.001, cut -0.007 W, width -0.52 um (traced - true -0.55 um, -3.9 SE),
  free ends -1.8 per mm (-4.9 SE), closed share as the true layout.
- The fit (planted CV 0.52, B 0.23): on the true layout CV 0.58 [0.47, 0.66], B 0.180 [0.133, 0.258]; on the traced
  layout CV 0.54 [0.36, 0.66], B 0.190 [0.115, 0.328] (the lower end is the grid's edge). With the cut as a third
  statistic the same to 0.001.
Reading. (1) Not circular in the numbers: the traced layout returns the same CV and constant as the true
layout (0.54 and 0.19 for 0.58 and 0.18), both with the planted pair inside their intervals; the point value of
the constant is soft on either layout (0.78 to 0.83 of the planted one), as the fit colleague says. (2) What
the tracer's choice of lines costs, when the hand layout IS the truth: 0.55 um of ridge width (0.03 px of
smoothing), 1.6 free ends per mm, at most 0.01 W of brightness (a factor of about 1.1 in the constant, not
told from 1). (3) The fit colleague's "tracer minus hand" on REAL regions is 1.25 to 1.35 um and 0.033 to
0.042 W, 2.4 and 4 times as much. So more than half of that difference is not the tracer's selection: it is
two layouts of a real picture of which neither is the truth (the hand draws 6 mm/mm2 of line that the model
then renders as bright as every other line). "A tracer-layout fit reads the constant low by a factor of 1.3 to
2" and "+0.07 px of the smoothing is the tracer's" are upper ends that take the hand layout for the truth; the
planted lower ends are a factor of 1.0 to 1.1 and +0.03 px. The corrections built on them (AngioVue "0.18 to
0.23 stands for 0.24 to 0.46"; Triton "+0.13 px of which +0.07 px"; "about 10 um of beam after the tracer's
1.3 um") widen accordingly: 0.19 to 0.46, +0.03 to +0.07 px, 10 to 11.5 um.
Not done: the same with a truth of I1 (queued last), and on a scan.

## 00:17 The Triton's entry as section 8.2 writes it, on the 12 OCTAGON check eyes (code/prop_cost.py)
Run: `run.sh run_mine.py octagon self_w seeds=1 theirs=1 tag=prop labels=prop:W-D17,prop:W-I1` (CV 0.30 / 0.28, the
published constant 0.50, no correlation along depth, limit 8, P 3, preset smoothing; 230 s); the fit's cost
statistics by fitlib.cost_measure, beside the fit's own check rows -> out/prop_cost__octagon.md.
Result (miss in SD of the fit part: ridges over V, judge's beading, grain of wide vessels, edge, V over W; cost |
without the edge): spec +0.49, -0.35, +0.79, -1.91, -1.06; 5.76 | 2.12. ne:W-D17 (B 0.59, 5.8 um along depth) +0.75,
-0.70, -0.01, -1.87, -0.31; 4.63 | 1.14. ne:W-I1 (B 0.48, 9.2 um) +0.75, +0.08, +0.25, -1.71, -0.30; 3.64 | 0.72.
prop:W-D17 +0.29, -1.37 (-3.5 SE), -0.03, -1.94, -0.50; 6.01 | 2.23. prop:W-I1 +0.36, -1.13 (-2.9 SE), -0.42, -1.87,
+0.07; 5.07 | 1.58. Width of ridges -1.7 to -2.0 um under all of them.
Reading. As written (the fitted CV, the published constant, 0 um along depth) the Triton's entry is no nearer
to the check eyes than the specification's preset as it stands (6.01 and 5.07 for 5.76; without the edge 2.23
and 1.58 for 2.12): what the variant's fit gained (1.14, 0.72) lay in its own constant and its own 6 to 9 um
along depth, which the entry does not carry. "speckle_depth_um 0 to 4 um, no effect" is true of the cost at the
fitted point (1.33 for 1.29 at 4.2 um) and not of the picture: without the 9 um that W-I1's CV of 0.28 was
fitted with, the judge's beading falls by 1.2 SD. A pair of numbers that is entered has to be a pair that
was fitted and checked together.
Seen in the same table: the fit's own in-sample misses at the variant's minimum on the Triton are ridges over
V +1.0 and +0.9 SD (fit__triton_3mm__real_noedge.json), so "inside the interval" is not "at the minimum of each
statistic".

## 00:16 A grain of wide vessels added to my statistics (mystats.wide_grain), planted answer first
Bars of 50 um whose brightness swings by 0, 10, 20 % along their axis (period 6 px; expected 0, 0.070, 0.140):
returned 0.000, 0.0719, 0.1439 (out/planted_mystats.json; the other planted answers unchanged). Queued: the 10
ROSE-1 CHECK scans (training folder) with my statistics and the fit's cost statistics for the labels the fit
did not render there (ne:LN-D17, prop:*): rows per scan under octa/restricted/forms/verify/ only.

## 00:20 Round 3's networks under the forms before and the proposal (code/net_forms.py, analyse_net.py); first two eyes
Question (e): does the proposal make pictures of a NETWORK better or worse than the forms before it, at equal
length of line? Networks octa/round3/combined/networks/eye600N_3mm_fovea through the colleagues' tool
(forms.network_scene, forms.acquire; their test holds it equal to version 1's "all" and version 2's "vl" pixel
for pixel): all (log-normal, D17, the device's numbers, version 1's display); vl (I1 + I2 at Device.vl's numbers
and display); W-D17 / W-I1 "pub" (the entry of section 8.2: fitted CV, published constant; vl's display); "fit"
(the same with the fitted constant). One seed. Measured with the project's measures (stats.measure; continuity
statistics at the cut that leaves 15 mm/mm2) against the fit's rows of the real pictures (OCTAGON: 36 eyes;
AngioVue: the 30 scans of the ROSE-1 training folder, means and SDs only), in real SDs. About 55 s an eye.
First two eyes (6001, 6002); the table of all four follows when they are in. No coordinator's note before the run.

## 00:24 The ten ROSE-1 CHECK scans (training folder) with my statistics and with the fit's cost statistics for the labels the fit did not render there
Run: `run.sh run_mine.py rose1 self_w seeds=1 theirs=1 labels=spec,ne:W-D17,ne:W-I1,ne:LN-D17,fit:LN-D17,prop:W-D17,prop:W-I1` (tracer
layouts self_w of scans 03, 06, ..., 30 of the TRAINING folder; 220 s). Rows per scan, numbers only:
octa/restricted/forms/verify/mine__rose1__self_w.jsonl (the one file of mine that holds anything of ROSE-1 per
scan; no image, no label, no per-pixel array). Means over scans: out/mine__rose1__self_w.md, .json and
out/prop_cost__rose1.md. No coordinator's note before the run.
Control: for spec, ne:W-D17, ne:W-I1 and fit:LN-D17 my renderings give the fit's rows exactly (largest difference
0 in six statistics over ten scans): the labels I add are comparable with the fit's.
Result 1, the fit's cost statistics (miss in SD of the fit part: ridges over V, judge's beading, grain of wide
vessels, edge, V over W; cost | without the edge):
- ne:LN-D17 (the variant's log-normal fit, CV 0.50, B 0.16; NOT rendered by the fit on these scans): -0.21, +1.33, +0.56,
  -1.85, +0.50; 5.80 | 2.37. With the regions' 0.17: AngioVue check parts 5.97 | 2.54.
- prop:W-D17 (0.52 with the published 0.32): -1.52, +0.79, -2.55, -1.85, +1.51; 15.16 | 11.73; width of ridges -2.73 um.
  With the regions' 1.14: 16.30.
- prop:W-I1 (0.50 with 0.32): -2.13, +2.00, -2.65, -1.60, +1.92; 21.80 | 19.23; width -2.39 um. With the regions' 2.19: 23.99.
- for comparison (the fit's rows): spec 8.95 | 5.60; ne:W-D17 11.98 | 8.46; ne:W-I1 14.32 | 11.64; fit:LN-D17 5.32 | 2.27.
Result 2, my statistics (real means: ridges over V* 0.436, width 23.0 um, beading 0.157, grain of wide vessels
0.082, cut 0.306 W, free ends 23.9 per mm; miss, in SE of the ten pairs):

| label | ridges over V* | width (um) | beading | grain of wide vessels | cut | ends per mm |
|---|---|---|---|---|---|---|
| spec | -0.053 (-5.3) | -1.68 (-7.9) | -0.003 (-0.6) | -0.001 (-0.3) | -0.016 (-3.6) | -1.1 (-1.8) |
| ne:W-D17 | -0.016 (-1.7) | -1.43 (-6.7) | -0.012 (-2.4) | -0.015 (-4.0) | +0.006 (+1.7) | -2.7 (-4.2) |
| ne:W-I1 | -0.040 (-4.2) | -1.07 (-4.9) | -0.008 (-1.9) | -0.015 (-4.0) | -0.010 (-2.4) | -1.0 (-1.8) |
| ne:LN-D17 | +0.004 (+0.5) | -1.07 (-4.9) | -0.002 (-0.6) | +0.003 (+0.8) | +0.011 (+3.1) | -3.7 (-5.5) |
| fit:LN-D17 | +0.001 (+0.1) | -0.88 (-4.0) | -0.001 (-0.4) | +0.005 (+1.3) | +0.009 (+2.7) | -3.7 (-5.7) |
| prop:W-D17 | -0.052 (-5.3) | -1.69 (-8.0) | -0.011 (-2.2) | -0.014 (-3.9) | -0.016 (-3.4) | -1.0 (-1.5) |
| prop:W-I1 | -0.085 (-8.1) | -1.43 (-6.6) | -0.004 (-0.7) | -0.014 (-3.8) | -0.036 (-5.2) | +1.5 (+2.5) |

Reading. (1) The fit's finding on its own rows is confirmed by other code: on the check scans the Weibull
forms at CV 0.50 to 0.52 render wide vessels 0.015 too smooth by my grain (4.0 SE), the log-normal forms
are right (within 1.3 SE), and the log-normal fits are the nearest in brightness and beading as well; they
are the farthest in free ends (3.7 too few per mm). The law is not chosen for I2 by these pictures.
(2) Over all 30 training scans the real grain by the judge's measure is 0.103 (SD 0.025; fit scans 0.097, check
scans 0.116); the Weibull forms render 0.093 on the check layouts, the log-normal forms 0.114 to 0.120: the real
value lies between the two laws, and which half of the scans is asked decided the answer both times.
(3) The AngioVue's entry as section 8.2 writes it costs 16.3 (D17) and 24.0 (I1) on the check parts where the
specification as it stands costs 10.9: with the published constant the capillaries are 0.05 to 0.085 of V*
too dim (5 to 8 SE) and the wide vessels too smooth. It is worse than the preset it would replace.
(4) Under every label the ridges of these tracer layouts are 0.9 to 1.7 um too narrow at the preset's
smoothing (4 to 8 SE): the fit's finding comes out again with my width.

## 00:26 The direction the fit did not plant: a LOG-NORMAL truth fitted with the Weibull form (circular.py truth=ln)
Question: the fit planted two Weibull truths and found that the log-normal form does not reach them (cost 1.7
to 2.25). Does the Weibull form reach a log-normal truth?
Run: 21 Giarratano fit regions, hand_w layouts; truth LN-D17 at CV 0.50 and B 0.16 (the variant's log-normal fit),
seed 101; W-D17 on the same (true) layout on a grid of 5 CVs (0.32 to 0.72) x 5 constants (0.08 to 0.32), seed 1;
my statistics; out/circular__ln.md. 106 s.
Result. At the planted numbers the Weibull form is another picture: ridges 0.028 W brighter (9.4 SE), beading
0.022 lower (2.9 SE), cut + 0.024 W (6.4 SE). Fitted, it reaches the log-normal truth: least cost 0.000 (brightness
and beading) and 0.006 (with the cut), at CV 0.66 [0.57, 0.72] and B 0.136 [0.101, 0.199]; at the grid cell next to
that point (CV 0.62, B 0.16) every statistic of mine is within 2.6 SE of the truth (brightness -0.001, beading
-0.006, cut -0.006 W, width +0.02 um, ends +0.6 per mm, closed share -0.018).
Reading. On regions the Weibull form reaches a log-normal truth as well as it reaches a Weibull truth (0.000
both times) and pays with the CV (0.66 for 0.50) and the constant (0.14 for 0.16): thin vessels do not tell the
laws, in either direction of this planting. The fit's "told from a Weibull truth" is the other direction, and
by its own account it is told by the wide vessels of scans (their grain), which is the statistic that
differs between the halves of ROSE-1. Also: a CV does not carry from one law to the other (at the same CV and
constant the Weibull look beads 15 % less and is 0.03 W brighter).
For the first test (truth W-D17): at the fitted point of the true layout (CV 0.58, B 0.18) the cost statistics are
met and the width of ridges is 0.3 to 0.4 um off (6.4 SE at the next cell): a fit that is right in its cost
statistics misses a statistic kept out, as the fit colleague found for his own fits.

## 00:28 Round 3's networks, Triton, four eyes (out/net__triton_3mm.md)
Result (distance from the mean of the 36 real OCTAGON eyes in real SDs; all | vl | W-D17 pub | W-I1 pub | W-D17 fit | W-I1 fit):
- capillary ridges over V (0.510): +0.6 | +2.1 | +2.1 | +1.5 | +1.3 | +1.7
- judge's beading (0.159): -2.7 | -1.3 | -4.0 | -3.8 | -4.0 | -3.6
- beading along strands (0.181): -3.7 | -1.5 | -4.5 | -4.0 | -4.3 | -4.1
- grain of wide vessels (0.062): +0.4 | +0.6 | +0.4 | -1.0 | -0.3 | -0.9
- width of ridges (20.4 um): -1.5 | -0.8 | -1.1 | -0.9 | -1.2 | -1.0
- cut for 15 mm/mm2 (0.339 W): +1.7 | +1.7 | +2.9 | +2.2 | +2.1 | +2.4
- at that cut: closed share (0.144): 0.382 (+5.0) | 0.261 (+2.5) | 0.344 (+4.2) | 0.330 (+3.9) | 0.340 (+4.1) | 0.325 (+3.8)
- at that cut: free ends per mm (24.0): -1.4 | +2.0 | +0.5 | +1.1 | +1.0 | +1.0
- at that cut: depth of a gap (0.649): +3.7 | +2.8 | +5.0 | +4.4 | +4.4 | +4.5
- floor level (0.173 W): +0.5 | +3.6 | +4.1 | +4.0 | +3.7 | +4.1
My beading on the same pictures: 0.100 | 0.114 | 0.093 | 0.092 | 0.093 | 0.093.
Reading. On networks the proposal's numbers (CV 0.30 / 0.28 for vl's 0.41) take back what vl had gained in the
two things it was built for: beading (judge's -1.3 -> -3.6 to -4.0 SD; strands' -1.5 -> -4.0 to -4.5) and the
closure of the bed at equal length (closed share 0.26 -> 0.33 to 0.34 for a real 0.14; depth of gaps +2.8 -> +4.4
to +5.0). They are where version 1's "all" was, or a little worse in beading (-2.7) and a little better in
closure (0.38). What improves against vl: the free ends (+2.0 -> +0.5 to +1.1). The grain of wide vessels stays
within 1 SD under every form. With vl's display the floor is 3.6 to 4.1 SD too high on these networks where
version 1's display has +0.5.
The renderer update had measured the same thing on other networks (round 1 "units", update.md section 2.5): its
form "v" (D17, the law of I2, CV 0.30, the published constant: my "W-D17 pub") gave a judge's beading of 0.126 for
vl's 0.153 and a real 0.159, and a closed share of 0.324 for vl's 0.265 and a real 0.157. Two sets of networks, the
same answer. (The update's final texts, README_final.md and update_final.md, still hold placeholders at 00:28.)

## 00:32 Round 3's networks, AngioVue, four eyes (out/net__angiovue_3mm.md; out/net_table.md holds both devices)
Result (distance from the mean of the 30 scans of the ROSE-1 training folder in real SDs; all | vl | W-D17 pub |
W-I1 pub | W-D17 fit | W-I1 fit):
- capillary ridges over V (0.550): +0.1 | +0.9 | +0.3 | -0.5 | +1.0 | +0.5
- judge's beading (0.176): -2.9 | -2.5 | -4.9 | -3.7 | -5.6 | -4.6
- beading along strands (0.199): -3.4 | -2.8 | -4.4 | -3.5 | -4.7 | -4.2
- grain of wide vessels (0.103): +0.2 | +0.4 | -0.1 | -0.4 | -0.7 | -0.5
- V over W (0.954): +0.5 | +0.5 | +1.1 | +1.8 | +0.8 | +1.2
- width of ridges (20.9 um): -1.4 | +0.6 | -1.3 | -1.1 | -0.4 | 0.0
- cut for 15 mm/mm2 (0.318 W): +1.9 | +2.2 | +2.2 | +1.4 | +3.0 | +2.4
- at that cut: closed share (0.080): 0.394 (+9.0) | 0.335 (+7.3) | 0.416 (+9.7) | 0.365 (+8.2) | 0.397 (+9.1) | 0.342 (+7.5)
- at that cut: free ends per mm (19.9): +0.5 | +1.7 | +1.1 | +1.8 | +1.0 | +1.2
- at that cut: depth of a gap (0.598): +5.0 | +4.4 | +5.3 | +4.4 | +5.9 | +5.2
- at that cut: share of the largest piece (0.110): +4.0 | +1.2 | +3.8 | +2.4 | +3.1 | +1.9
- floor level (0.141 W): +0.6 | +4.2 | +3.6 | +3.1 | +4.3 | +4.3
My beading on the same pictures: 0.119 | 0.128 | 0.106 | 0.109 | 0.103 | 0.110.
Reading. As on the Triton: under the proposal the capillaries of a network bead less than under vl and under
version 1 (judge's -2.5 and -2.9 -> -3.7 to -5.6 SD) and the bed is as closed as it was under version 1 or
more (closed share 0.34 to 0.42 for vl's 0.34 and a real 0.08; the largest piece +1.9 to +3.8 for vl's +1.2).
Nothing is better than under vl by 1 SD; the width of ridges gets worse at the published constant (+0.6 ->
-1.1 and -1.3) and stays right at the fitted one. With vl's display the floor is 3.1 to 4.3 SD too high
where version 1's has +0.6.
So for (e): the proposal's numbers on today's networks spoil the two things vl was made for and gain the
free ends on the Triton. Not said by this: which CV is the instrument's. The fit on real layouts and the fit
on networks disagree by what the networks lack of a real layout's own beading (a hypothesis; stage 1 measured
that 58 to 85 % of the judge's beading of a real layout is there with the speckle off).

## 00:36 The assumptions of a layout, varied, on four OCTAGON check eyes (tag variants; analyse_variants_octagon.py)
Run: `run.sh run_mine.py octagon self_w seeds=1 n=4 labels=spec,ne:W-D17,ne:W-I1 variants=lumen-1,lumen+1,less_random tag=variants`
(eyes 10-19_3_R, 20-29_3_L, 40-49_3_R, 50-59_3_L; 230 s); out/mine__octagon__self_w__variants.md.
Result (miss against the real eyes; spec / ne:W-D17 / ne:W-I1):
- as built: ridges over V* -0.022 / -0.035 / -0.025; width -1.6 / -1.7 / -1.6 um; free ends +3.1 / +4.5 / +3.8 per mm
- thin lumens - 1 um: -0.048 / -0.059 / -0.051; width unchanged; free ends +5.8 / +6.5 / +6.5
- thin lumens + 1 um: +0.015 / +0.002 / -0.002; width -1.6 / -1.7 / -1.5 um; free ends +0.2 / +1.0 / +2.2 (0.3, 1.3, 2.7 SE)
- a tenth of the lines removed: -0.035 / -0.047 / -0.038; free ends +3.2 / +4.6 / +4.2; closed share -0.024 to -0.041
Reading. (1) Nothing decides between D17 and I1 under any variant; which looks nearer turns with the lumen
(as built I1, with + 1 um D17: beading +0.5 SE against +3.9 SE). (2) New, and against a sentence of mine and of
the fit ("every form misses alike"): the Triton's excess of free ends goes with the assumed lumen. With 1 um
more of thin lumen it is gone under the preset and under D17 and my brightness of ridges is met; the ridges
stay 1.6 um too narrow. A lumen 1 um larger is the same, for these statistics, as a constant lower by a factor
of 1.35. (3) But the fit's measure of the brightness of ridges says that at its fitted numbers the capillaries
are already 0.75 SD too BRIGHT on these eyes, where mine says 0.02 to 0.03 too dim: the two measures take other
ridges, and I did not find out which is right. So I do not say the lumen is the cause; I say that the
continuity miss on the Triton is not independent of lumen and constant, and that the sign of the brightness
miss has to be settled before either is fitted. Four eyes, one seed.

## 00:37 The two signs of the brightness of ridges on the OCTAGON check eyes: half resolved from rows already made
No new run. The fit's `ridge_over_V` (the judge's ridges: a brighter set) has the renderings 0.75 SD too bright
under `ne`; my median over every crest above 0.15 W has them 0.02 to 0.03 too dim. Both codes also give the cut
that leaves 15 mm/mm2 of line, and there they agree: mine -0.006 (spec), -0.013 (ne:W-D17), -0.007 W (ne:W-I1); theirs
-0.29, -0.54, -0.25 SD (their table of 22:56). Reading: the brightest ridges of a rendering are too bright and the
bulk of its lines too dim, so the renderings spread the brightness of lines wider than real pictures do; or my
median carries crests of the floor, which is too low in the renderings (the fit's floor level, -1.2 to -1.6
SD). Not separated. Either way a "capillaries too dim by x" depends on which lines are counted, and a
constant fitted on one such statistic carries that choice.

## 00:40 The circular test with a truth of I1 (circular.py truth=i1; out/circular__i1.md), and what the two truths say together
Run: as at 00:13, truth W-I1 at CV 0.50 and B 0.19, seed 101; grid 5 CVs (0.32 to 0.72) x 5 constants (0.095 to 0.38). 258 s.
Result. Layouts 25.0 and 21.0 mm/mm2. At the grid cell next to the planted numbers (CV 0.52, B 0.19): true layout
brightness -0.009 (the cell's CV is 0.02 above the planted one), width +0.01 um, ends -0.1; traced layout minus
true layout: width -0.52 um (-4.2 SE), free ends -1.3 per mm (-3.0 SE), brightness -0.013 W (-2.8 SE), beading +0.025
(+2.2 SE). The fit: true layout CV 0.46 [0.39, 0.54], B 0.211 [0.149, 0.281]; traced layout CV 0.39 [0.32, 0.46], B 0.249
[0.182, 0.322]. The planted CV 0.50 lies outside the traced layout's interval.
Reading of both truths. (1) The constant is not read low on a tracer's layout of a rendering: 0.19 for the true
layout's 0.18 (D17) and 0.25 for 0.21 (I1), a factor of 1.06 and 1.18 HIGH, inside the intervals. The fit's "low by
a factor of 1.3 to 2" is not what a planted truth gives. (2) The CV is read low: by 0.04 (D17) and 0.07 (I1)
against the true layout, 0.11 under the planted value with I1. The fit said "a few hundredths": the direction
is right, the size is larger under I1. (3) At given numbers the traced layout costs 0.5 um of ridge width
both times (not 1.3 um) and 1.3 to 1.6 free ends per mm. (4) For the fits on tracer layouts (Triton, PLEX Elite,
ROSE-1): their CV may be 0.04 to 0.1 low, the same direction as the variant's own planted bias on the Triton
(0.04 and 0.10 low). The Triton's 0.30 then stands for 0.30 to about 0.45, which holds the renderer update's 0.41
from networks: part of the distance between the two fits may be bias of the real-layout fit, not of the
networks. A hypothesis as far as scans and the Triton go: measured on AngioVue regions with two statistics.
Correction of the entry of 00:13: its reading (1) "not circular in the numbers" holds for the D17 truth only; its
widened ranges should read 0.18 to 0.46 (not 0.19) and 10 to 11 um (not 11.5).
Correction of the entry of 00:24: with my rendering of ne:LN-D17 (0.121) the log-normal forms' grain on the check
layouts is 0.114 to 0.121.

## 00:42 State at the end
- Queue: 14 jobs, one after the other (code/spool.sh, code/jobs.txt, code/spool.log), all ended with 0; nice 15, one
  thread, python -I -B; nothing that loads PyTorch. Outside the queue: small tables from rows, and the planted
  test of my statistics twice (a few seconds each) while a job ran.
- No NOTE_FROM_THE_COORDINATOR_* in octa/forms/ or octa/forms/verify/ at 23:50, 00:09, 00:24, 00:29, 00:41.
- Written: about 3 MB, all under octa/forms/verify/ but one file: octa/restricted/forms/verify/mine__rose1__self_w.jsonl
  (rows of numbers per scan for the ten ROSE-1 CHECK scans of the TRAINING folder; no image, no label, no
  per-pixel array). Nothing of the colleagues' was changed. Never opened: Giarratano 31 to 55, the ROSE-1 test
  folder, OCTA-500.
- The answer: verify_answer.md (assembled by code/assemble.py from out/answer_head.md, out/part4_draft.md,
  out/part5_draft.md and the marks of code/marks.py and code/make_marks_e.py, so that the numbers of the network
  section are not copied by hand).
- 00:43: no coordinator's note at the last look (00:42); verify_answer.md assembled for the last time (592 lines, no mark left).
- Seen at the end: a folder octa/forms/content/ made by another experiment from 23:50 on (not mine; not read, not touched). Nothing else under octa/forms/ or octa/restricted/forms/ changed since 23:50 outside my two folders; no __pycache__ in the colleagues' code folders.
