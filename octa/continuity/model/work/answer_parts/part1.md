# Why a real capillary bed looks open and a rendered one closed: the model experiments

Part `model` of the continuity work. Everything named here is under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/continuity/model/`
(code in `code/`, numbers in `out/`, caches and renderings in `work/`, sheets in `sheets/`, the running log
`log.md`). This file is the report that the task asks for under the name `report.md`; it is named
`model_answer.md` because the harness refuses the other name.

Two agents wrote this part. The first worked from 11:45 to 13:15 UTC on 3 December and was cut by a restart
of the session; the second (the writer of this file) took over at 13:26 from the files and the log. What
is the first agent's and what is the second's is said at every experiment. Every judgement of a picture "by
eye" in this file is that of an AI vision model, not of an ophthalmologist or a trained grader.

## 1. The answer

**A rendered bed looks closed for three reasons that are different things, and a real one looks open for
their three opposites.** None is a loss of capillaries.

1. **The export's display** decides everything that is read at a fixed share of white (the rater's number
   among it). That is the colleague's finding on real pictures (two exports of one instrument differ as
   much as real from rendered) and it stands here: no experiment of this part changes it, and it is a number
   per export, not per instrument.
2. **The instrument draws a capillary too smooth and too bright.** The specification gives a capillary 2.3
   looks and a log-normal look. A capillary is one resolution element (1.3 looks by the rule "one look per
   5 um of height and at least one"), and the decorrelation estimate of one pair of repeats has far more
   low values than a log-normal variate of its spread. With these two changes a real layout (the hand
   tracings of 24 real regions, rendered through the chain) has the real closed share: 0.04 by the rater's
   rule where the real regions under the tracings have 0.039 and the chain as specified 0.56; 0.06 at equal
   length of line against the real 0.05 and the specified chain's 0.22.
3. **The superficial slab of the networks holds two things that a real slab does not hold, and neither is
   the capillary bed.** (a) The drawn vessels of the trees between 10 and 20 um: 7.1 to 7.9 mm/mm2 of them
   in the ring of 0.5 to 1.4 mm, bright unbroken lines that cross the bed in every direction; a real picture
   shows half as many vessels that stand out (the thin-twigs experiment counted 14 to 16 on the circle of
   1.2 mm where the node tables hold 27.6 rows of 15 um and more and 48 in all; histology counts 9 pairs of
   arterioles and venules round the fovea and OCTA 7). They are what joins the bright lines into closed
   figures. (b) The bed of the nerve fibre layer, 6.3 to 9.3
   mm/mm2 of a second layer of capillaries where the layer is too thin to have one. With the instrument
   changed and the drawn vessels under 20 um left out (a probe, not a design), the rater's closed share of
   the twelve networks (four eyes of three designs) is 0.004 against 0.008 (AngioVue, ROSE-1) and 0.007
   against 0.018 (Triton, OCTAGON), where the chain as specified has 0.44 and 0.30 and the changed
   instrument alone 0.13 and 0.16; the closed share at equal length of line is 0.17 against 0.09 and 0.16
   against 0.16 (as specified 0.40 and 0.36). The probe takes too much: its lines are dimmer than real ones
   (cut that leaves 15 mm/mm2 0.289 against 0.326 and 0.308 against 0.341 W, where the changed instrument on
   the networks as delivered has 0.341 and 0.362), its bright lines hang together less than real ones
   (links 0.22 against 0.31) and the tracer finds 12 to 14 free ends per mm against 10. The closest probe
   found (no bed of the nerve fibre layer, no drawn vessel under 15 um; (25)) has both closed shares of
   real pictures on the twelve networks (0.008 and 0.011; 0.109 and 0.115 at equal length) and the same
   faults. A real slab holds more bright line than the probes leave and fewer closed figures than the
   networks as delivered make: fewer vessels that stand out, and those wider and longer than twigs of 15
   to 20 um.

**On the twelve networks as delivered, the changed instrument alone** (section 5) has, within one SD
between real eyes: the brightness of the superficial lines against white on both devices (cut that leaves
15 mm/mm2 0.341 against 0.326 and 0.362 against 0.341 W; as specified 0.408 and 0.397) and of the deep
lines on Triton (0.479 against 0.458; AngioVue 0.461 against 0.423, at one SD); the curve of length of line
against the cut in the superficial slab of the AngioVue and the deep slab of Triton (within two SDs in the
other two); the tracer's free ends per mm in the superficial slab (9.4 and 9.9 against 10.1 and 10.4; as
specified 3.2 and 4.7); the judge's median grey over V (0.231 against 0.235) and, in the deep slab of
Triton, the closed share at equal length and the beading. It leaves the rater's closed share (0.13 and
0.16), the closed share at equal length (0.28 and 0.29), the links (0.43 and 0.42 against 0.31) and the
largest piece (0.18 against 0.10): how the bright lines hang together, which is the network's.

**Shares** (superficial slab, eye 6001, two designs, both devices; share of the gap between the chain as
specified and the real value that each closes alone, and both together; section 4 has the table):

| what is measured | instrument alone | network alone | both |
|---|---|---|---|
| rater's closed share | 0.57 to 0.78 | 0.57 to 0.80 | 1.00 |
| brightness of the lines against white (cut that leaves 15 mm/mm2) | 0.36 to 0.54 | 0.39 to 0.50 | 1.0 |
| closed share with the display matched | none | 0.63 to 1.0 | 0.7 to 1.1 |
| closed share at equal length of line | 0.39 to 0.43 | 0.17 to 0.33 | 0.66 to 0.83 (all of it once the nerve fibre bed is out too) |
| gaps along a line, tracer's free ends, tracer's links | 0.45 to 0.59 | 0.03 to 0.20 | 0.7 to 1.2 |
| links, largest piece (how the bright lines hang together) | none | all, and past the real value | past the real value |

In the deep slab, which the network probes do not touch, the instrument alone closes (twelve networks;
AngioVue / Triton) 0.86 / 0.91 of the gap in the closed share at equal length (0.276 becomes 0.075, real
0.042; 0.260 becomes 0.083, real 0.065), 0.66 / 0.72 of the gap in the brightness of the lines, 0.47 / 0.69
of the gap in beading and 0.44 / 0.43 of the rater's number.

**Not the cause** (each tested): capillaries that leave the slab (d); sampling (e); red cells as trains in
single file (b): a small term in the superficial slab, a larger one in the deep slab, and nothing in real
pictures depends on the moment of a B-scan; segments without red cells (c): the law of division measured in
people empties none, and the cross pieces of a real bed are as bright as its rows; a superficial capillary
bed that is too dense (f, for the bed itself): one of 10 mm/mm2 is too thin for the pictures; the removal of
projections cutting deep lines: its left-over adds to them. And two things that looked like evidence are
none: what two real acquisitions do not share is, in the colleague's measures, the error of their
registration (a rendered pair warped by as much has the real numbers), and five frames against one take the
same share of free ends from every model.

**Unexplained or open** (section 10): the deep slab at a fixed share of white (rater's share 0.45 and 0.51
against 0.05 and 0.19; a deep slab with three quarters of its line comes half of the way) and the layout of
the deep bed (alignment of its strands -0.18 against +0.06 to +0.12); which vessels a real superficial
slab keeps (every probe by calibre that has the real closed shares takes too much of the bright end: links
0.22 against 0.31, lines a tenth too dim); the floor of the AngioVue in the ring, too clean by a quarter to
four tenths; the
variation of a capillary pixel between frames (0.19 to 0.24 against a published 0.33); whole stretches that
one of two acquisitions lacks (2 to 5 % in real pairs, 0 to 1 % in the model).

## 2. Rules kept, and what the numbers rest on

- Development parts only: Giarratano regions 1 to 30 (the code refuses the others), the training folders of
  ROSE-1 (numbers only; no ROSE picture is drawn or written anywhere by this part), no OCTA-500. OCTAGON,
  Cardiff and AROMA are in no test.
- No composite score. Every quantity stands by itself, real beside rendered, by the colleague's measures as
  they are (`continuity/real/code/`: `cont_measures.py`, `spread.py`, `tracer.py`, `pairs.py`,
  `pairs_local.py`) and the measuring judge's (`measure_code/`). New measures of this part have tests on
  synthetic pictures beside them: `test_rbc.py` (36 of 36 checks), `test_chainm.py` (32 of 32; run again
  at 15:35, after the second agent's change to the composition of the deep slab, which is off unless asked for), `test_looks.py` (10 of 10), `test_orient.py` (23 of 23),
  `test_nlf.py` (11 of 11), `test_closed_parts.py` (6 of 6), `test_cross_dim.py` (4 of 4).
- The chain is the final chain of the specification (chapter 3 as revised: `answer_work/scripts/chain2.py`
  on `chain_attack.py`), called unchanged; `code/chainm.py` builds the scene another way so that
  mechanisms can be switched, and gives the specification's own arrays voxel for voxel and the pictures of
  its experiment A4 pixel for pixel. Start values: speckle 0.45 / 0.30 and overlap constant 0.32 / 0.50 on
  AngioVue / Triton at 3 mm, 8 looks seen, saturated flow, no motion. {{PLEX_RULES}}
- Networks: lobules and sprouts of round 2 and units of round 1, eyes 6001 to 6004, 3 mm fields, rebuilt
  with solved flow (geometry identical to the stored tables). Most experiments are on eye 6001; section 5
  has the four eyes (twelve networks per device). Where a number of eye 6001 and one of the twelve
  networks stand for the same thing, the twelve are the ones to use; eye 6001 is a little more closed than
  the others under every model.
- Names of the models. **A0**: the final chain as specified. **L**: A0 with the looks of a lumen by its
  height. **V**: the law of one look (with L: **VL**). **B**: trains of red cells (**VLB**). **C**: cells
  per length and speed of every vessel from a solved flow with a law of division (**VLBChuman**). Network
  probes: **F** (no bed of the nerve fibre layer), **D12 / D15 / D20** (no drawn vessel under 12 / 15 /
  20 um of lumen), **X** (no cross-links, lobules), **T** (the capillary bed thinned), **TD** (the deep
  beds thinned). A probe leaves segments out of the drawing; what is left out carries no flow of its own
  in these runs, so a probe shows what a slab with less in it looks like and is no design.

## 3. The experiments

Each: hypothesis, what was run, result, verdict. (1) to (10) are the first agent's (log entries 11:45 to
13:15), checked by the second before use; (11) to (27) the second's.

The candidates of the task, each as the model that was run, and where it was decided:

| candidate | as a model, with its numbers and their source | experiments | verdict |
|---|---|---|---|
| a. speckle, noise, display | the chain as specified: a look is log-normal with CV 0.45 (AngioVue) / 0.30 (Triton), a pixel shows the largest of the looks of its cells (2.3 for a capillary of 6.5 um, 8 for a wide vessel), static noise of 3.9, white at 1.30 V or the 99th percentile at grey 240 | (4), (6), (7), (8), (12), (17) | the display: the colleague's finding, kept. Speckle as specified draws a capillary too smooth: confirmed, and mended by two changes (looks by height; the estimate's law with CV 0.60 / 0.35). Noise: right on Triton, too clean in the ring of the AngioVue |
| b. red cells in time | trains per capillary: spacing 20 um (SD 8), cells 9 um, 1.3 mm/s, repeats 5.0 / 3.7 ms apart, 1 / 3 pairs (Bedggood 2024, Neriyanuri 2023, Ding 2025) | (5), (11) | a small term in the superficial slab, a real one in the deep slab; refuted as the cause; nothing in real pictures belongs to the moment of a B-scan |
| c. flux by segment | cells divide at branches by the law measured at 60 human junctions (Ding 2025) or the rat law (Pries and Secomb 2005; refit after Rasmussen 2018); the instrument reads cells per length and speed | (2), (18) | refuted as the cause: the human law empties no vessel, the cross pieces of a real bed are as bright as its rows; on these networks it joins the bright lines |
| d. geometry | vessels that leave the slab (54 exits per mm2) | (9) | refuted |
| e. sampling | every second pixel of a 3 mm picture | (23) | refuted as a cause of the open look; reproduces what the colleague found on real scans |
| f. less in the superficial slab | what the slab holds: 24 to 33 mm/mm2 of capillaries, 6.3 to 9.3 of a bed of the nerve fibre layer (by the rule about 2), 7.1 to 7.9 of drawn vessels (median lumen 13 to 14.5 um) | (13), (14), (15), (16), (19), (20) | confirmed for the drawn vessels of 10 to 20 um (the largest single thing) and for the bed of the nerve fibre layer; refuted for the capillary bed itself; in the deep slab partly |
| new: g, h (the looks of a capillary; the law of a look) | one look per 5 um of height and at least one; a look is the mean of P Weibull variates | (6), (7), (8), (17) | confirmed |

### (1) Networks with solved flow (setup)

Run: `code/build_nets.py`, `code/build_units.py`: twelve networks (lobules, sprouts, units; eyes 6001 to
6004) with the designs' own flow (`make(..., flow=True)`: one haematocrit of 0.40, in vivo viscosity, the
flow of every feeding unit given at the base of its twig, venous pressure at the bases of the draining
twigs). Result: 128,000 to 208,000 segments each; the eight round 2 networks have the stored geometry
exactly; units of eye 2001 equals the stored network with every flow. In lobules 6003, 59 of 174,138
segments carry no flow. A file that the first build wrote into `round2/lobules/cache/` was removed again
(log, 11:57); nothing else outside this part was written.

### (2) H-c: low red-cell flux in some segments (cross-links dim or dark as wholes)

Hypothesis: division of red cells at branches leaves some segments with few cells; if these are the
cross-links, rows appear without free ends.
Run: `code/rbc.py` (division at every diverging junction by a law, viscosity by haematocrit, pressures
solved again, 16 to 28 rounds), `code/test_rbc.py` (36 of 36), `code/run_flow.py` on the twelve networks
with the law measured at 60 human retinal junctions (Ding 2025), the rat law with its standard constant
(X0 0.964) and the refitted one (0.09).
Result (capillary vessels of the 3 mm field, mean of four eyes; `out/flow_summary.json`):

| | lobules | sprouts | units |
|---|---|---|---|
| human law: length without cells | 0.000 | 0.000 | 0.000 |
| human law: cells per length under a tenth / a fifth / a third of the mean | 0.005 / 0.025 / 0.075 | 0.005 / 0.022 / 0.067 | 0.034 / 0.116 / 0.228 |
| rat law, standard constant: length without cells; under a third | 0.015; 0.152 | 0.015; 0.145 | 0.062; 0.315 |
| rat law, refitted: without cells; under a third | 0.001; 0.078 | 0.001; 0.067 | 0.006; 0.192 |
| SD over mean of the red-cell flux, one haematocrit (published 0.65) | 1.42 | 1.38 | 1.58 |

In lobules, whose cross-links can be told from its strands (22 % of the capillary length): cells per length
under a third of the mean in 9.9 % of the cross-link length and 6.8 % of the strand length; median cells
per length over the mean 0.81 (cross-links) against 0.94 (strands).
In pictures (VLBChuman against VLB, AngioVue, three designs): the bed is dimmer (cut that leaves 15 mm/mm2
0.361 against 0.377; real 0.326), and at equal length of line the bright lines join into one piece
(largest piece 0.267 against 0.176; real 0.110; links 0.455 against 0.394; real 0.312). In the deep slab the
spread between lines becomes the real one (SD 0.097 W against 0.084; real 0.101), and the closed share at
equal length gets worse (0.103 against 0.075; real 0.042).
Verdict: **refuted as a cause of the open look; partly confirmed as the spread of brightness between deep
lines.** With the law measured in people no vessel loses its cells; the standard rat constant is what makes
empty vessels. The vessels with few cells are not the cross-links. The networks' flow is twice as uneven
as measured, so their bright vessels are their through-ways and a picture that reads the flux joins them:
right in kind, wrong in size on these networks. See also (18).

### (3) The final chain as a library (check)

Run: `code/chainm.py`, `code/test_chainm.py`. Result: on units 2001 the cover and looks arrays equal those of
the specification's script in every voxel, and the pictures equal those that its experiment A4 stored
(AngioVue: superficial, deep, both; Triton: superficial, deep). With nothing switched on, this is the
specified chain.

### (4) H-a: the chain as it is, with the floor made as real as the specification describes

Hypothesis: display, speckle and the specified floor alone do not close the gap.
Run: A0 on every network (the static noise of 3.9 on, which the earlier E6 chain lacked).
Result (AngioVue, superficial, three designs of eye 6001, real ROSE-1 in brackets): cut that leaves 15
mm/mm2 0.433 (0.326), rater's closed share 0.568 (0.008), closed share at 15 mm/mm2 0.380 (0.089), beading
0.158 (0.197), tracer's free ends 2.8 per mm (10.1); the grain of the floor 0.044 W (0.042). Triton: 0.423
(0.341), 0.441 (0.018), 0.352 (0.158), 0.143 (0.181), 4.0 (10.4), grain 0.056 (0.055).
Verdict: **confirmed.** The specified floor gives the real grain of the floor on Triton and, on eye 6001,
on the AngioVue (over the twelve networks 0.031 W against 0.042: see (15) and I4) and nothing else; the
picture is the closed net the raters saw.

### (5) H-b: red cells in single file, as trains that are new in every volume

Hypothesis: a train of cells per capillary adds a fluctuation that only capillaries have and that the
maximum over depth cells cannot fill.
Run: every vessel of the capillary model carries a train (centres a renewal process with gamma spacings,
mean 20 um, SD 8 um; cells 9 um long; the published share of the length that cells occupy, 0.41 to 0.48,
is 0.4455 by formula and 0.4454 in a simulated train); between the repeats of a B-scan it moves by 1.3 mm/s
times the interscan time (6.5 um on the AngioVue); a pair of repeats sees the mean of its two times; the
signal of a cell of the volume is the mean over the pairs of c / (B (1 - o) + c); two repeats per place and
volume on the AngioVue, four on Triton. Variants B, LB, VLB.
Result: on a lone capillary of 6.5 um without noise the CV along its length rises from 0.190 to 0.265 and
the mean falls from 0.479 to 0.443 V. In a network the trains change a capillary pixel by an SD of 0.23 of
its value in one volume and 0.17 after two volumes are merged; 4.9 % of the capillary pixels fall under
half. In the picture (AngioVue, superficial): beading 0.158 to 0.160, rater's closed share 0.579 to 0.550
under A0; from VL to VLB the shares of the gaps are 0.01 to 0.14. In the deep slab more: closed share at
equal length 0.106 to 0.075 (AngioVue) and 0.142 to 0.046 (Triton; real 0.065), beading 0.191 to 0.203 and
0.177 to 0.190.
Verdict: **refuted as a main cause; a small term above, a real one in the deep slab.** The published
spacing (20 um, cells 9 um long) is the size of the beam along the capillary (8.6 um and the 8.4 um it
travels during an A-scan), a pair sees two times 6.5 um apart, and the law is concave. A voxel is empty at
both times of a pair in a few per cent of the places, as the reading estimated (2 to 8 %).

### (6) What one pair of repeats can know (Monte Carlo)

Run: `code/mc_pair.py`, `code/mc_family.py`: the amplitude-decorrelation estimate of one voxel (static tissue
of power 1, moving cells of power p, M spectral bands of independent speckle, 1 or 3 pairs).
Result: expected decorrelation over its saturated value p / (p + 0.16), the form of Su's law. Fluctuation of
the estimate of one pair: CV 0.60 with 4 independent bands, 0.54 with 5, 0.49 with 6, 0.36 with 11; three
pairs: 0.35, 0.31, 0.28, 0.21. With 4 to 6 bands and one pair the estimate is under half its mean in 16 to
23 % of the draws (a log-normal variate of the same CV: 10 to 17 %) and under a third in 6 to 12 % (1.6 to
4.4 %); its skewness is 0.5 to 0.7 (log-normal 1.5 to 1.8).
What it says: the specification's speckle (0.45 per cell on a device with one pair, 0.30 with three) is the
size that speckle alone gives, so it holds no red-cell term; and its log-normal form lacks the low values.

### (7) H-g: a capillary has too many looks

Hypothesis: the specification gives a lumen "one look and one more for every 5 um of its height" (2.3 for
6.5 um); the "one more" cured a stepping of brightness with depth and no evidence asks for it. A lumen
smaller than the axial resolution is one resolution element.
Run: rule L: phi_k = h_k x max(1/5, 1/(2h)), which sums to max(1, 2h/5) wherever the lumen lies in the
raster of cells (1.3 looks for 6.5 um; a wide vessel keeps its 8). `code/test_looks.py` (the scene of the
specification's A1: capillaries at depths of 60 + u um): the brightness does not step with the depth
(greatest over least 1.02 to 1.03), the plateau of a 60 um vessel stays at 1.00 V, and a capillary is
0.865 (log-normal 0.45) and 0.825 (estimate's law, 0.60) of what it was, as the expected largest of 1.3
against 2.3 looks says (0.846, 0.805).
Result (AngioVue, superficial, three designs; A0 to L; real): cut 0.433 to 0.395 (0.326); rater's closed
share 0.568 to 0.301 (0.008); free ends per mm at 0.4 W 16.5 to 22.7 (29.7); closed share at 15 mm/mm2
0.380 to 0.348 (0.089); beading 0.158 to 0.165; judge's ridges over V 0.61 to 0.55 (0.556). Published
number it was held against: the intensity of capillary centre-line pixels varies by 33 % between frames
and that of large vessels by 16 % (Yu 2023): a ratio of 2.1; the largest of 2.3 against 8 log-normal looks
gives 1.3, of 1.3 against 8 looks 1.5 (2.1 with the law of (8)).
Verdict: **confirmed** as a third to a half of the gaps that are read at a fixed share of white; it does
not move what is read at equal length.

### (8) H-h: the law of one look

Hypothesis: the log-normal look has too few low values.
Run: `chainm.LookLaw`: a look is the mean of P independent Weibull variates (P the pairs of repeats per
place and volume: 1 on the AngioVue, 3 on Triton), scaled to mean 1 and to the CV of the look; it has the
low values and the skewness of (6) (under half 0.160 and 0.187 against the estimate's 0.157 and 0.188;
under a third 0.069 and 0.089 against 0.062 and 0.085).
Result: at the specification's CV (0.45) the law beads less, not more (beading 0.139, grain of wide vessels
0.077 against the real 0.098): the largest of several looks is what a picture shows and the law has a short
upper end. Grain and beading fall short by the same factor (0.78), where the log-normal law could not have
both right. At the estimate's own CV (0.60 for one pair and four independent bands; 0.35 for three pairs),
with L (VL; AngioVue, three designs; real): cut 0.378 (0.326), rater's closed share 0.153 (0.008), closed
share at 15 mm/mm2 0.276 (0.089), beading 0.175 (0.197), tracer's free ends 6.8 (10.1), grain of wide
vessels 0.107 (0.098), ridges over V 0.54 (0.556). Triton (VL): 0.390 (0.341), 0.219 (0.018), 0.314 (0.158),
0.154 (0.181), 6.1 (10.4), grain 0.057 (0.062).
Verdict: **refuted at equal CV, confirmed with the estimate's own CV.** Together with L it is the
instrument's part of the answer; (17) shows it on a real layout.

### (9) H-d: capillaries that leave the slab make the free ends

Run: `code/geometry_d.py` (lobules 6001, AngioVue): 54 places per mm2 of the ring where a vessel goes through
the lower bound of the slab; of the free ends of a picture 10 % (0.3 W), 10 % (0.4 W) and 15 % (tracer) lie
within 30 um of such a place; of all pixels of the line set 15 to 16 %.
Verdict: **refuted**, in the model as in the colleague's real pictures: a vessel that dives does so at a
junction of its bed, where the line goes on.

### (10) What each step of the instrument carries on the networks as delivered (eye 6001, three designs)

Run: `code/shares.py` (`out/shares.md`): A0, L, VL, VLB, VLBChuman, each the one before plus one thing.
Result (AngioVue, superficial; share of the gap between A0 and the real value that L / V / B / C close, and
what is left): cut 0.35 / 0.16 / 0.02 / 0.15, left 0.33; rater's closed share 0.48 / 0.26 / 0.02 / -0.02,
left 0.27; free ends at 0.4 W 0.47 / 0.24 / 0.03 / -0.18, left 0.44; tracer's free ends 0.15 / 0.40 / 0.14 /
0.03, left 0.28; closed share at 15 mm/mm2 0.11 / 0.24 / 0.05 / -0.11, left 0.71; links, largest piece and
alignment: not moved, or moved the wrong way by C.
Verdict: the instrument alone leaves four numbers where they were (closed share at equal length, links,
largest piece, alignment). The first agent read them as the layout of the bed. (14) and (15) show what
they are.

### (11) H-b in time: does the breaking belong to the moment of a B-scan? (second agent; real pictures)

Hypothesis: what the trains of (5) left out is the time of the scan. Successive B-scans are 10 to 15 ms
apart, in which cells move 13 to 20 um, and the slow scan moves over the tissue at 0.6 to 1.0 mm/s, the
speed of the cells themselves: a capillary along the slow axis whose cells run with the scan would be
drawn stretched into dashes. If that mattered, on a device with one volume the lines along the columns
would bead otherwise than the lines along the rows, and their dips would reach across the whole line.
Run: `code/orient.py` on OCTAGON (36 eyes), Cardiff (34) and AROMA 3 mm (30): pieces of the colleague's
strands by direction; beading of the picture as it is; correlation of the fluctuation of the crest pixel
with that of the pixels beside it across the line; dips under 0.6 of the line's running mean and whether
they reach across. `code/test_orient.py`: 23 of 23.
Result (superficial; rows / columns): beading 0.229 / 0.203 (OCTAGON), 0.209 / 0.200 (Cardiff), 0.228 / 0.195
(AROMA); correlation across the line 0.46 / 0.51, 0.42 / 0.48, 0.57 / 0.74; share of dips 0.052 / 0.047,
0.053 / 0.055, 0.073 / 0.063, of which reach across 0.17 / 0.21, 0.19 / 0.22, 0.44 / 0.57. The chain: A0
beading 0.18 / 0.16, across 0.33 / 0.40, dips 0.02 and 0.014; VLB 0.18 / 0.17, across 0.38 / 0.47, dips 0.03.
Verdict: **refuted.** Real lines along the two axes bead alike (rows a tenth more: the opposite of the
prediction); four fifths of the dips of a real Triton line do not reach across it; the small difference
between the axes is the one the chain has already (`speckle_corr`). What breaks a real line is new from
A-scan to A-scan: the estimate, not the cells that happened to be there. Trains in scan time were not
built. The same numbers say that a real line has two to three times the dips of the specified chain's.

### (12) Is the noise of a line a share of its level or an amount? (second agent)

Run: `code/nlf.py` (11 of 11 checks): SD of the picture along pieces of line by the level of the piece.
Result: nearly one amount at every level in real and rendered pictures alike (0.10 to 0.13 W on Triton,
0.11 to 0.15 W on the AngioVue; junctions and crossings are in it). Level by level VLB is within 5 to 10 % of
the real SD, A0 15 to 25 % under it. Real Triton lines sit a tenth of white lower than the chain's (23 %
of the line pixels at 0.3 to 0.4 W against 4 % in A0 and 13 % in VLB), and 12 % of them are above 0.65 W
against 25 % (A0) and 23 % (VLB): rendered pictures hold twice the bright line.
Verdict: not decided by this measure (it does not tell a noise that multiplies from one that is added);
it pointed at the bright lines.

### (13) Which cells are the closed ones, and what the slab holds by calibre (second agent)

Run: `code/closed_parts.py` (6 of 6 checks): the closed share at the cut that leaves 15 mm/mm2 with and
without the help of the vessels that the judge's rule calls wide. `code/net_calibre.py`.
Result: the judge's wide vessels help to enclose 0.06 to 0.08 of the rendered ground and 0.02 to 0.06 of
the real; the cells that capillary lines alone enclose are 0.23 to 0.27 rendered against 0.05 to 0.08 real.
Rendered pictures hold fewer wide vessels by that rule (0.023 of the picture against 0.030 to 0.076). The
thick bands that the eye sees between the closed cells are not in the mask: they are the drawn vessels of
the trees, 7.1 to 7.9 mm/mm2 in the ring of the superficial slab with a median lumen of 13 to 14.5 um
(eye 6001: 3.0 mm/mm2 of 10 to 12 um, 1.8 of 12 to 15, 1.5 of 15 to 20, 2.0 above 20), beside 24 to 33
mm/mm2 of capillaries and 6.3 to 9.3 mm/mm2 of the bed of the nerve fibre layer.

### (14) H-f and H-i: probes of what the superficial slab holds (second agent)

Hypotheses: (f) a slab with less in it looks more open; (i, new) the drawn vessels of 10 to 20 um are what
closes the picture.
Run: F, D20, F and D20, X, T on lobules and sprouts 6001, both devices, instrument model VLB.
Result, AngioVue (median of the two designs; real ROSE-1) and Triton (real OCTAGON):

| quantity | real A / T | VLB | F | D20 | F and D20 |
|---|---|---|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.326 / 0.341 | 0.378 / 0.393 | 0.349 / 0.367 | 0.328 / 0.340 | 0.299 / - |
| rater's closed share | 0.008 / 0.018 | 0.138 / 0.231 | 0.092 / 0.138 | 0.008 / 0.028 | 0.001 / - |
| closed share with the brightness matched | 0.010 / 0.030 | 0.049 / 0.093 | 0.061 / 0.108 | 0.022 / 0.032 | 0.010 / - |
| closed share at 15 mm/mm2 | 0.089 / 0.158 | 0.251 / 0.285 | 0.208 / 0.242 | 0.183 / 0.172 | 0.057 / - |
| links at 14 mm/mm2 | 0.312 / 0.311 | 0.387 / 0.396 | 0.420 / 0.429 | 0.229 / 0.215 | 0.157 / - |
| largest piece at 15 mm/mm2 | 0.110 / 0.096 | 0.149 / 0.133 | 0.171 / 0.159 | 0.072 / 0.052 | 0.036 / - |
| beading | 0.197 / 0.181 | 0.176 / 0.156 | 0.182 / 0.162 | 0.211 / 0.190 | 0.224 / - |
| tracer: free ends per mm; links | 10.1; 0.53 / 10.4; 0.59 | 7.0; 0.70 / 7.3; 0.72 | 8.8; 0.64 / 8.9; 0.67 | 9.9; 0.55 / 10.7; 0.59 | 12.8; 0.43 / - |
| floor level (W) | 0.141 / 0.178 | 0.166 / 0.204 | 0.157 / 0.184 | 0.149 / 0.175 | 0.126 / - |
| judge: median grey over V (A: 0.235); skeleton (A: 13.8) | | 0.278; 19.1 | 0.248; 15.6 | 0.246; 15.5 | 0.199; 11.0 |

X (no cross-links of the design, lobules, AngioVue): rater's closed share 0.116 against 0.131, cut 0.350.
T: the thinning takes far more than its name says (`code/thin_kept.py`: the cascade of blind ends leaves 32 %
and 7 % of the bed's length, 10 and 2 mm/mm2); a superficial bed of 10 mm/mm2 with every drawn vessel
gives 13.1 mm/mm2 of line at 0.2 W and 11.9 in the tracer's drawing where real pictures hold 21.3 and 18.9,
and a floor of 0.073 W against 0.141.
Verdict: **(i) confirmed, and the largest single thing found; (f) confirmed for the bed of the nerve fibre
layer and refuted for the capillary bed itself.** With the drawn vessels under 20 um left out the display
numbers are the real ones on both devices and the tracer draws what it draws on a real picture. The bed
of the nerve fibre layer carries the amounts (floor level, median grey, skeleton, length of line). The
capillary bed of the designs is not too dense for the pictures: a third of it is far too thin. The
design's cross-links do little.

### (15) Instrument, network, or both: the two-by-two (second agent)

Run: the probe D20 under A0, L, VL and VLB (`code/shares2.py`, `out/shares2_VLB_D20.md`).
Result: section 4. In short (lobules 6001, AngioVue): rater's closed share 0.579 (A0), 0.131 (instrument
alone), 0.254 (network alone), 0.008 (both; real 0.008).
Verdict: **both, and they are different things.** The instrument carries the gaps along a line, the
tracer's free ends and the brightness of capillaries; the network carries how the bright lines hang
together; the display numbers need both. One number goes away from the real value when the slab holds
less: the grain of the AngioVue floor (eye 6001: 0.048 with every vessel, 0.024 without the drawn vessels;
the twelve networks: 0.031 as specified, 0.028 with the instrument changed, 0.025 on the probe; real
0.042). Where a slab holds much, the dim lines of a double bed stand in for a floor that is too clean;
on Triton the floor keeps the real grain (0.056 against 0.055).

### (16) The dose (second agent)

Run: D12, D15, D20, F and D20 with VL; lobules 6001 (sprouts: D15 and D20).
Result (AngioVue / Triton; all drawn vessels, none under 12, 15, 20 um; real):

| quantity | all | D12 | D15 | D20 | real |
|---|---|---|---|---|---|
| rater's closed share | 0.143 / 0.213 | 0.063 / 0.079 | 0.029 / 0.055 | 0.011 / 0.022 | 0.008 / 0.018 |
| cut that leaves 15 mm/mm2 (W) | 0.378 / 0.390 | 0.356 / 0.370 | 0.341 / 0.356 | 0.328 / 0.348 | 0.326 / 0.341 |
| closed share at 15 mm/mm2 | 0.276 / 0.283 | 0.208 / 0.252 | 0.187 / 0.188 | 0.190 / 0.224 | 0.089 / 0.158 |
| links at 14 mm/mm2 | 0.402 / 0.422 | 0.360 / 0.317 | 0.271 / 0.248 | 0.242 / 0.219 | 0.312 / 0.311 |
| largest piece at 15 mm/mm2 | 0.109 / 0.144 | 0.071 / 0.123 | 0.070 / 0.049 | 0.057 / 0.043 | 0.110 / 0.096 |
| free ends per mm at the cut that leaves 10 mm/mm2 | 33.7 / 32.9 | 36.7 / 36.3 | 40.3 / 39.9 | 44.7 / 44.7 | 34.3 / 40.0 |
| length of line at 0.5 W (mm/mm2) | 8.4 / 8.8 | 7.3 / 7.5 | 6.3 / 6.5 | 4.8 / 5.2 | 7.6 / 6.5 |
| beading | 0.175 / 0.152 | 0.182 / 0.160 | 0.187 / 0.168 | 0.197 / 0.176 | 0.197 / 0.181 |
| tracer: free ends per mm | 5.5 / 5.5 | 6.5 / 6.4 | 7.5 / 7.2 | 7.9 / 7.9 | 10.1 / 10.4 |

Verdict: monotone in every row. The display numbers ask for the cut at 20 um, the bright end (links,
largest piece, free ends where only 10 mm/mm2 are left, length at 0.5 W) for 12 to 15 um: a real slab
keeps some unbroken bright vessels that a cut by calibre takes. That is what the thin-twigs count says
too: the node tables hold about the real number of vessels that stand out at a cut of 15 to 18 um inside
0.8 mm and at 20 um and more outside it.

### (17) A real layout under the model's instrument: the hand tracings through the chain (second agent)

Hypothesis: if the instrument is right, a real layout rendered through it has the measures of the real
picture under it; if the chain as specified renders a real layout closed, the instrument is at fault
whatever the designs hold.
Run: `code/build_tracing_net.py`: the tracings of the 30 development regions of Giarratano et al. as networks
of one depth (skeleton of the tracing, 24 to 25 mm/mm2 of centre line, capillaries of 6.5 um, wider strokes
as wider lumens), laid as tiles on the pixel grid of the AngioVue preset so that a rendered tile lies pixel
on pixel over the real region. `code/run_tracing.py`: A0, L, VL, two seeds; every tile measured as the
colleague measured the real regions (`out/tracing_table.md`).
Result, the 24 regions beside the fovea, medians (SD between regions; two seeds):

| quantity | real regions | A0 | L | VL |
|---|---|---|---|---|
| rater's closed share | 0.039 (0.035) | 0.556 / 0.571 | 0.326 / 0.358 | 0.041 / 0.043 |
| closed share with the brightness matched | 0.072 (0.038) | 0.30 / 0.28 | 0.22 / 0.19 | 0.088 / 0.087 |
| closed share at 15 mm/mm2 | 0.051 (0.033) | 0.236 / 0.201 | 0.153 / 0.134 | 0.063 / 0.061 |
| cut that leaves 15 mm/mm2 (W) | 0.411 (0.025) | 0.441 | 0.424 | 0.388 |
| length of line at 0.2 / 0.3 / 0.4 / 0.5 W | 24.2 / 20.8 / 15.6 / 10.6 | 24.4 / 23.7 / 18.3 / 10.7 | 24.5 / 22.8 / 16.7 / 9.6 | 24.2 / 20.9 / 14.1 / 8.6 |
| free ends per mm at 0.4 W | 20.7 (2.6) | 13.9 / 12.8 | 18.0 / 17.9 | 28.0 / 25.7 |
| brightness in a gap over the runs beside it | 0.646 | 0.674 | 0.657 | 0.625 |
| tracer: free ends per mm; links | 5.95; 0.733 | 2.2; 0.885 | 2.4; 0.872 | 3.7 to 4.1; 0.80 |
| largest piece at 15 mm/mm2 | 0.325 (0.109) | 0.21 / 0.19 | 0.22 / 0.19 | 0.18 / 0.17 |

Verdict: **confirmed, from the other side.** On a real layout the chain as specified draws a closed net,
and the two changes of the instrument give the real closed share by the rater's rule and at equal length
and the real length of line at 0.3 W. Not to be read from this run: the beading (centre lines from a pixel
skeleton wave by a fraction of a pixel and bead by themselves: 0.21 already under A0), the floor (the
tracing holds what a hand drew at one depth: floor 0.12 W and grain 0.03 against the real 0.19 and 0.048),
the bright end (one lumen for every traced capillary).

### (18) Are the pieces across the rows of a real bed dimmer? (second agent; real pictures)

Run: `code/cross_dim.py` (4 of 4 checks): on the tracings, capillary pixels by their direction against the
main direction of their block of 300 um (41 aligned blocks in 17 regions); brightness from the real
picture.
Result: along the rows 0.502 W, across them 0.481 W; ratio per region 0.99 (SD 0.13); under 0.3 W: 5.7 % of
the row pixels and 8.5 % of the cross pixels. In renderings of the same tracings 1.02 to 1.03.
Verdict: **refuted for what a hand traced**: the cross pieces that are seen are as bright as the rows. A
cross-link that no picture shows was not traced and cannot be seen by this.

### (19) The colleague's lumen rule for twigs as a design-level probe (second agent)

Run: `code/build_twig_nets.py`: `twigs.apply(net, "T1both@20")` on lobules 6001 (taper to the first order at
the tip, cap at the second: 6,196 drawn pieces change, median lumen 13.1 to 10.4 um), rendered with VL and
VLB.
Result: rater's closed share 0.103 (AngioVue; all drawn vessels 0.143, D15 0.029, D20 0.011, real 0.008) and
0.178 (Triton; 0.213, 0.055, 0.022, 0.018); cut 0.374 and 0.388.
Verdict: **narrowing the twigs to the first and second order does a quarter of what taking them out
does.** A twig of 10 um still has two looks and fills the beam: it stays a bright unbroken line.
