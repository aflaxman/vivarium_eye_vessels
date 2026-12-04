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
  AngioVue / Triton at 3 mm, 8 looks seen, saturated flow, no motion. PLEX Elite was run at the end only, on eye 6001 ((27)).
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

### (20) The deep slab: its two beds thinned; what removal leaves of a projection (second agent)

Hypotheses: (f, deep) the deep slab holds more line than a real one; (new) the removal of projections cuts
the deep lines where superficial flow lies over them.
Run: TD90 and TD80 (the beds 2 and 3 thinned without blind ends: 89 % and 74 % of their length, 41 and 35 of
47 mm/mm2 in the ring; `code/thin_kept.py`), VLB, lobules 6001. `code/deep_under.py` on 12 OCTAGON eyes: the
brightness of deep crest pixels by the superficial brightness at the same pixel. VLR: what removal leaves
of the projection added to the deep flow in situ.
Result, deep slab (AngioVue; real ROSE-1 / Triton; real OCTAGON):

| quantity | real | VLB (47 mm/mm2) | 41 mm/mm2 | 35 mm/mm2 |
|---|---|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.423 / 0.458 | 0.488 / 0.510 | 0.473 / 0.492 | 0.447 / 0.467 |
| length of line at 0.2; 0.4 W | 24.4; 16.1 / 26.1; 17.7 | 26.5; 19.9 / 26.2; 20.9 | 26.0; 19.0 / 25.4; 19.8 | 25.1; 17.2 / 24.1; 18.2 |
| rater's closed share | 0.049 / 0.192 | 0.630 / 0.695 | 0.521 / 0.573 | 0.335 / 0.328 |
| closed share at 15 mm/mm2 | 0.042 / 0.065 | 0.075 / 0.046 | 0.061 / 0.062 | 0.066 / 0.069 |
| beading | 0.251 / 0.210 | 0.203 / 0.190 | 0.206 / 0.196 | 0.217 / 0.203 |
| tracer: free ends per mm; links | 8.5; 0.64 / 6.1; 0.77 | 3.4; 0.87 / 3.3; 0.85 | 4.0; 0.85 / 3.7; 0.82 | 5.0; 0.84 / 4.6; 0.78 |
| alignment between strands | 0.060 / 0.115 | -0.187 / -0.173 | -0.178 / -0.210 | -0.209 / -0.208 |

Real deep crests are brighter under a bright superficial pixel (0.604 W) than under a dark one (0.536 W),
rank correlation +0.14; in the chain 0.61 and 0.61, correlation 0.00. VLR makes the deep slab worse (AngioVue:
closed share at 15 mm/mm2 0.106 to 0.149, cut 0.498 to 0.516; Triton 0.211 to 0.276, 0.526 to 0.545).
Verdict: **(f, deep) partly confirmed; the removal hypothesis refuted.** With three quarters of its length
the deep slab has the real brightness of its lines and the real curve of length against the cut on both
devices; on Triton the rater's number and the tracer's drawing come within one to two SDs of OCTAGON, on the
AngioVue half of the way. One network and one probe: a direction. The alignment does not move. Removal does
not cut deep lines: its left-over adds a tenth to a deep line under superficial flow (the specification's
known miss of the correlation of the two slabs is the same thing), and adding it in full is no remedy.

### (21) Five frames against one, and a pixel from frame to frame (second agent)

Run: seeds 1 to 5 of A0, VLB and D20 under VLB, lobules 6001, both devices, exactly registered
(`code/run_average.py`, `code/average_table.py`).
Published: five registered frames have 32 % fewer skeleton end points and a 14 % longer mean branch than one
(Schmidt 2019, AngioVue superficial; binarisation not described: only the relative change can be used); a
capillary centre-line pixel varies by 33 % between frames and a large vessel by 16 % (Yu 2023, AngioVue, slab
of the whole retina, after registration); real Triton pairs: the mean of two frames has 0.68 (0.3 W) and
0.77 (0.4 W) of the free ends per mm of one (the colleague, Cardiff).
Result, superficial slab unless said (AngioVue / Triton):

| | A0 | VLB | VLB without drawn vessels under 20 um |
|---|---|---|---|
| free ends per mm2 of the line set, five against one, at 0.3 W | -42 % / -42 % | -31 % / -37 % | -35 % / -42 % |
| the same at 0.4 W | -30 % / -25 % | -23 % / -21 % | -21 % / -18 % |
| free ends per mm2 of the tracer's drawing | -24 % / -45 % | -39 % / -53 % | -46 % / -62 % |
| mean stretch between forks or ends, line set at 0.4 W | +6 % / +7 % | +16 % / +13 % | +24 % / +18 % |
| free ends per mm, mean of two over one, at 0.3; 0.4 W | 0.77; 0.78 / 0.68; 0.83 | 0.76; 0.83 / 0.75; 0.84 | 0.69; 0.83 / 0.71; 0.85 |
| CV between frames: capillary centre lines; wide vessels | 0.157; 0.123 / 0.147; 0.077 | 0.219; 0.122 / 0.198; 0.071 | 0.239; 0.128 / 0.224; 0.073 |
| the same in the slab of both complexes, AngioVue (published 0.33; 0.16) | 0.145; 0.124 | 0.185; 0.120 | 0.197; 0.123 |

Verdict: **averaging does not tell the models apart; the variation between frames is near and not
decided.** Every model loses a fifth to a half of its free ends in five frames and has the real effect of
a second frame; the longer stretches (+14 % published) are there with the changed instrument (+13 to
+24 %). Between frames a capillary pixel of the model varies by 0.19 to 0.24 where 0.33 is published (the
chain as specified 0.15), a wide vessel by 0.12 where 0.16 is; the ratio of the two goes from 1.2 to 1.5 to
1.6 of the published 2.1. Real frames are registered ones: an error of half a pixel across a line of 20 um
lowers its centre pixel by a fifth without beading it, which is the size of what is missing (not tested).

### (22) Two acquisitions of one eye (second agent)

Run: seeds 1 and 2 of every paired variant through the colleague's pair measures (`out/pairs_table.md`); then
the second acquisition warped by a smooth random displacement that the colleague's registration cannot take
out (`code/pairs_warp.py`; a rigid shift is undone by it: `code/pairs_shift.py`), Triton, lobules 6001.
Result, superficial (real: Cardiff, weeks apart / AROMA, a minute apart):

| | wide vessels apart after registration (um) | length at 0.4 W with no line of the other at 0.25 W | correlation of the beading | of the pictures | whole stretches absent | unmatched along stretches after the best move |
|---|---|---|---|---|---|---|
| real | 8 to 10 | 0.31 / 0.23 | 0.24 / 0.19 | 0.50 / 0.53 | 0.052 / 0.024 | 0.148 / 0.072 |
| A0, no warp / RMS 1 px / 1.5 px | 3.7 / 7.6 / 11.3 | 0.097 / 0.236 / 0.380 | 0.46 / 0.27 / 0.15 | 0.89 / 0.61 / 0.45 | 0 / 0 / 0.035 | 0.038 / 0.047 / 0.080 |
| VL without drawn vessels under 20 um | 2.1 / 7.2 / 12.4 | 0.149 / 0.270 / 0.409 | 0.46 / 0.29 / 0.15 | 0.84 / 0.60 / 0.46 | 0 / 0 / 0.013 | 0.054 / 0.058 / 0.089 |

Without a warp, eye 6001, medians of three designs (AngioVue / Triton): unmatched length 0.10 / 0.10 (A0),
0.13 / 0.12 (VL), 0.14 / 0.14 (VLB), 0.18 / 0.15 (VL on the probe); correlation of the beading 0.41 / 0.46,
0.36 / 0.41, 0.36 / 0.39, 0.42 / 0.46.
Verdict: **what real pairs do not share is, in these measures, the error of their registration.** At the
real distance between the wide vessels a rendered pair has the real unmatched length, the real correlation
of the beading and of the pictures, with the chain as specified as with the changed one: the pairs do not
tell the models apart. Left over: whole stretches of 60 um and more absent from the other acquisition, 2 %
a minute apart and 5 % weeks apart in real pairs, 0 to 1 % in the model. That is the size of what a
mechanism that hides whole segments may carry.

### (23) e: sampling alone (first agent's script, run by the second)

Run: `code/sampling_e.py`: a rendered Triton picture against itself at every second pixel, as the colleague
did with real 3 mm scans (which then have the measures of the real 6 mm scans of the same eyes).
Result (before to after; real OCTAGON: free ends per mm at 0.4 W 36.0 to 27.8, length at 0.4 W 11.3 to 10.5,
closed share at 0.3 W 0.320 to 0.217, grain of the floor 0.055 to 0.026): D20 under VLB, three designs: 39.2
to 29.7, 46.2 to 31.8, 37.3 to 30.2; 11.1 to 10.6, 10.6 to 10.3, 9.6 to 9.2; 0.364 to 0.236, 0.306 to 0.223,
0.231 to 0.115; 0.055 to 0.028. A0 (lobules): 18.1 to 13.8; 16.5 to 16.0; 0.771 to 0.663; 0.055 to 0.031.
Verdict: **refuted as a cause of the open look**: coarser sampling takes a quarter of the free ends per mm
and a third of the closed ground, in the model as in real scans. On the probe the numbers before and after
are the real ones.

### (24) The other eyes (second agent)

Run: A0, VLB and D20 under VLB on the eyes 6002 to 6004 of the three designs, both devices, one acquisition
each (`code/batch7.sh`); with eye 6001 twelve networks per device.
Result: section 5. The pattern of eye 6001 holds, and eye 6001 is the most closed of the four under every
model (its cut that leaves 15 mm/mm2 under VLB is 0.377 W, the median of the twelve 0.341). Superficial,
medians of the twelve networks (AngioVue, real ROSE-1 / Triton, real OCTAGON):

| quantity | real | A0 | VLB | D20 under VLB |
|---|---|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.326 / 0.341 | 0.408 / 0.397 | 0.341 / 0.362 | 0.289 / 0.308 |
| rater's closed share | 0.008 / 0.018 | 0.440 / 0.301 | 0.130 / 0.163 | 0.004 / 0.007 |
| closed share at 15 mm/mm2 | 0.089 / 0.158 | 0.403 / 0.364 | 0.284 / 0.290 | 0.168 / 0.159 |
| links at 14 mm/mm2 | 0.312 / 0.311 | 0.426 / 0.436 | 0.430 / 0.420 | 0.220 / 0.215 |
| largest piece at 15 mm/mm2 | 0.110 / 0.096 | 0.173 / 0.202 | 0.178 / 0.183 | 0.066 / 0.061 |
| free ends per mm at 0.4 W | 29.7 / 35.8 | 18.6 / 21.1 | 28.7 / 25.7 | 45.7 / 42.0 |
| beading | 0.197 / 0.181 | 0.161 / 0.148 | 0.184 / 0.164 | 0.214 / 0.199 |
| tracer: free ends per mm | 10.1 / 10.4 | 3.2 / 4.7 | 9.4 / 9.9 | 12.3 / 14.3 |
| grain of the floor (W) | 0.042 / 0.055 | 0.031 / 0.056 | 0.028 / 0.056 | 0.025 / 0.056 |

Verdict: **the instrument's part and the network's part separate more cleanly on four eyes than on one.**
The changed instrument alone gives the real brightness of the lines, the real length of line at every cut
on the AngioVue (21.8 / 17.1 / 11.8 / 7.6 mm/mm2 at 0.2 to 0.5 W against 21.3 / 16.4 / 11.6 / 7.6) and the
tracer's free ends; it leaves the closed shares, the links and the largest piece where they were. The probe
at 20 um takes those to or past the real values and overshoots what was right (lines a tenth too dim,
half again too many free ends at 0.4 W on the AngioVue, beading a tenth high). The grain of the AngioVue
floor is low in every column: that eye 6001 had the real grain as specified was that eye.

### (25) Both network probes at once, at 15 um (second agent)

Hypothesis: the real slab is the network without the bed of the nerve fibre layer and without the drawn
vessels under 15 um: between the networks as delivered and the probe at 20 um.
Run: FD15 under VLB, lobules and sprouts of eye 6001, both devices, then the same and round 1 units on all four eyes (`code/batch9.sh` to `code/batch13.sh`) (`out/combinations.md` has eye 6001 beside every
other combination; `out/each_alone.md` every mechanism alone).
Result, eye 6001, median of the two designs (real / VLB / D20 / F and D15 / F and D20):

| superficial | AngioVue | Triton |
|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.326 / 0.377 / 0.326 / 0.309 / 0.299 | 0.341 / 0.393 / 0.339 / 0.324 / - |
| rater's closed share | 0.008 / 0.144 / 0.008 / 0.010 / 0.001 | 0.018 / 0.215 / 0.019 / 0.011 / - |
| closed share at 15 mm/mm2 | 0.089 / 0.261 / 0.170 / 0.092 / 0.057 | 0.158 / 0.297 / 0.190 / 0.125 / - |
| links at 14 mm/mm2 | 0.312 / 0.394 / 0.239 / 0.213 / 0.157 | 0.311 / 0.401 / 0.217 / 0.232 / - |
| largest piece at 15 mm/mm2 | 0.110 / 0.176 / 0.061 / 0.063 / 0.036 | 0.096 / 0.144 / 0.063 / 0.049 / - |
| beading | 0.197 / 0.177 / 0.214 / 0.203 / 0.224 | 0.181 / 0.157 / 0.196 / 0.184 / - |
| tracer: free ends per mm; links | 10.1; 0.53 / 7.8; 0.68 / 10.8; 0.54 / 12.6; 0.46 / 12.8; 0.43 | 10.4; 0.59 / 7.5; 0.71 / 10.8; 0.58 / 12.4; 0.52 / - |
| length of line at 0.5 W (mm/mm2) | 7.6 / 8.3 / 5.0 / 5.3 / 4.2 | 6.5 / 9.0 / 5.5 / 5.8 / - |
| floor level; grain (W) | 0.141; 0.042 / 0.166; 0.048 / 0.133; 0.024 / 0.136; 0.036 / 0.126; 0.028 | 0.178; 0.055 / 0.191; 0.056 / 0.165; 0.055 / 0.165; 0.052 / - |

The twelve networks, medians (real / VLB / D20 / F and D15; section 5 has every row):

| superficial | AngioVue | Triton |
|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.326 / 0.341 / 0.289 / 0.287 | 0.341 / 0.362 / 0.308 / 0.306 |
| rater's closed share | 0.008 / 0.130 / 0.004 / 0.008 | 0.018 / 0.163 / 0.007 / 0.011 |
| closed share with the brightness matched | 0.010 / 0.082 / 0.020 / 0.018 | 0.030 / 0.114 / 0.038 / 0.030 |
| closed share at 15 mm/mm2 | 0.089 / 0.284 / 0.168 / 0.109 | 0.158 / 0.290 / 0.159 / 0.115 |
| links at 14 mm/mm2 | 0.312 / 0.430 / 0.220 / 0.222 | 0.311 / 0.420 / 0.215 / 0.230 |
| largest piece at 15 mm/mm2 | 0.110 / 0.178 / 0.066 / 0.074 | 0.096 / 0.183 / 0.061 / 0.057 |
| beading | 0.197 / 0.184 / 0.214 / 0.205 | 0.181 / 0.164 / 0.199 / 0.189 |
| tracer: free ends per mm | 10.1 / 9.4 / 12.3 / 13.6 | 10.4 / 9.9 / 14.3 / 14.8 |
| floor level; grain (W) | 0.141; 0.042 / 0.138; 0.028 / 0.114; 0.025 / 0.108; 0.025 | 0.178; 0.055 / 0.171; 0.056 / 0.150; 0.056 / 0.145; 0.052 |
| alignment between strands | 0.187 / -0.037 / 0.077 / 0.065 | 0.094 / -0.077 / -0.063 / 0.058 |

Verdict: **partly confirmed: the closest single combination found for the closed shares; it takes too
much, and it is no design.** On eye 6001 both closed shares, the brightness of the lines, the beading and
the floor are the real ones on both devices. On the twelve networks the closed shares stay real and the
beading near, but the slab then holds too little: its lines are a tenth too dim against white, its floor
is low and the tracer finds 14 to 15 free ends per mm against 10. One thing is left in every eye: the
bright lines hang together less than real ones (links 0.22 to 0.23 against 0.31; largest piece 0.06 to
0.07 against 0.10 to 0.11). A real slab has more bright line than the probe leaves and fewer closed figures
than the networks as delivered make: fewer vessels that stand out than the node tables hold, and those
wider and longer than twigs of 15 to 20 um. That is the thin-twigs count from the other side.

### (26) The two changes of the instrument in the common renderer: the port, checked (second agent)

Hypothesis: the changes I1 and I2 are a small patch of the common renderer, and the patched renderer gives
what the chain of this part gives.
Run: `code/render_vl/make_patch.py` makes the patch `code/render_vl/octa_render_vl.patch` (77 lines added,
13 removed) and the patched copy `code/render_vl/octa_render.py` from the snapshot
`octa/round3/render_v1/octa_render.py` (the same bytes as `octa/round2/judging/render/octa_render.py` at
14:38). `code/render_vl/port_check.py`: the form "all" without the stand-in loss (`loss_number=0`), seed 1,
with the renderer as it is and with the patch, on lobules and sprouts 6001, both devices, measured exactly
as `code/run_models.py` measures the chain of this part (`out/port__<device>.jsonl`, `out/port_table.md`).
Result (medians of the two networks; renderer / chain of this part):

| superficial | real A / T | as it is / A0, AngioVue | patched / VL, AngioVue | as it is / A0, Triton | patched / VL, Triton |
|---|---|---|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.326 / 0.341 | 0.441 / 0.437 | 0.374 / 0.379 | 0.424 / 0.426 | 0.391 / 0.391 |
| rater's closed share | 0.008 / 0.018 | 0.582 / 0.573 | 0.159 / 0.148 | 0.463 / 0.461 | 0.218 / 0.232 |
| closed share at 15 mm/mm2 | 0.089 / 0.158 | 0.320 / 0.366 | 0.290 / 0.273 | 0.347 / 0.349 | 0.301 / 0.298 |
| links at 14 mm/mm2 | 0.312 / 0.311 | 0.398 / 0.396 | 0.390 / 0.395 | 0.426 / 0.406 | 0.401 / 0.404 |
| beading | 0.197 / 0.181 | 0.155 / 0.156 | 0.176 / 0.172 | 0.145 / 0.143 | 0.153 / 0.154 |
| tracer: free ends per mm | 10.1 / 10.4 | 2.5 / 2.5 | 6.4 / 6.1 | 3.7 / 3.8 | 5.7 / 5.8 |
| floor level; grain (W) | 0.141; 0.042 / 0.178; 0.055 | 0.211; 0.047 / 0.215; 0.056 | 0.181; 0.034 / 0.188; 0.048 | 0.221; 0.056 / 0.226; 0.059 | 0.208; 0.053 / 0.212; 0.059 |
| judge: ridges over V | 0.556 / 0.513 | 0.607 / 0.611 | 0.538 / 0.537 | 0.559 / 0.562 | 0.533 / 0.533 |
| judge: grain of wide vessels | 0.098 / 0.062 | 0.116 / 0.114 | 0.115 / 0.109 | 0.070 / 0.075 | 0.056 / 0.052 |

| deep | real A / T | as it is / A0, AngioVue | patched / VL, AngioVue | as it is / A0, Triton | patched / VL, Triton |
|---|---|---|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.423 / 0.458 | 0.551 / 0.551 | 0.498 / 0.497 | 0.555 / 0.554 | 0.528 / 0.524 |
| rater's closed share | 0.049 / 0.192 | 0.738 / 0.793 | 0.702 / 0.713 | 0.751 / 0.774 | 0.746 / 0.764 |
| closed share at 15 mm/mm2 | 0.042 / 0.065 | 0.226 / 0.246 | 0.070 / 0.076 | 0.243 / 0.251 | 0.154 / 0.165 |
| beading | 0.251 / 0.210 | 0.166 / 0.163 | 0.194 / 0.189 | 0.162 / 0.162 | 0.176 / 0.176 |
| tracer: free ends per mm | 8.5 / 6.1 | 1.6 / 1.6 | 2.2 / 2.3 | 1.5 / 1.6 | 2.0 / 1.9 |

Labels: the share of the centre-line pixels that `visible_<slab>` holds is 0.914 / 0.870 (superficial / deep)
before and 0.914 / 0.874 after on the AngioVue, 0.916 / 0.874 and 0.915 / 0.880 on Triton (on the centre lines
of capillaries 0.830 / 0.771 to 0.830 / 0.775 and 0.837 / 0.776 to 0.835 / 0.781). The unit V (the plateau
gain) goes from 1.741 to 1.960 on the AngioVue and from 1.479 to 1.536 on Triton. Cost: scene 24 to 37 s
as before; one acquisition 5 to 6 s (AngioVue) and 2 to 3 s (Triton) where it took 2 and 1 to 2 s, of
which 1.3 s once per process for the table of the law; labels 1 s.
Verdict: **confirmed.** The renderer as it is equals the chain as specified of this part and the patched
renderer equals VL, row by row, superficial and deep, on both devices (the floors are each program's own:
the renderer's calibrated one, this part's specified one). The patch moves no label by more than half a
per cent of the centre lines. The trains (I3) are not in the patch; what they add is the difference
between VL and VLB: little above, and in the deep slab the closed share at equal length on Triton (0.165
to 0.040 on these two networks; real 0.065) and a tenth of the rater's number.

### (27) PLEX Elite, a first look (second agent)

Hypothesis: the same two changes of the instrument and the same probe do on the third device what they do
on the other two.
Run: A0, VLB and D20 under VLB with the chain of this part on lobules and sprouts 6001 (`plex_3mm`: 300
pixels, one volume, three pairs of repeats, CV of a look 0.30 as specified and 0.35 changed, overlap
constant 0.55); the common renderer as it is and with the patch on lobules 6001. Real: AROMA 3 mm (108
scans; in no test). One acquisition each.
Result. The chain of this part has not the display of this export (the specification's local background
and row offsets are the renderer's: its floor is 0.16 to 0.22 W against the real 0.072), so only what is
read at equal length of line can be compared there (real / A0 / VLB / D20 under VLB, superficial): closed
share at 15 mm/mm2 0.089 / 0.269 / 0.209 / 0.082; links at 14 mm/mm2 0.301 / 0.405 / 0.397 / 0.285; largest
piece 0.116 / 0.144 / 0.195 / 0.068; beading 0.204 / 0.168 / 0.180 / 0.199; free ends per mm at the cut that
leaves 15 mm/mm2 19.5 / 20.1 / 20.5 / 22.4.
The common renderer has the display (lobules 6001; real / as it is / with the patch):

| quantity | superficial | deep |
|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.302 / 0.324 / 0.290 | 0.260 / 0.341 / 0.300 |
| rater's closed share | 0.002 / 0.052 / 0.004 | 0.001 / 0.055 / 0.009 |
| closed share at 15 mm/mm2 | 0.089 / 0.303 / 0.252 | 0.056 / 0.298 / 0.171 |
| links at 14 mm/mm2 | 0.301 / 0.377 / 0.366 | 0.165 / 0.278 / 0.252 |
| beading | 0.204 / 0.211 / 0.219 | 0.327 / 0.279 / 0.307 |
| tracer: free ends per mm | 13.8 / 10.9 / 15.9 | 16.1 / 5.0 / 8.4 |
| floor level; grain (W) | 0.072; 0.021 / 0.081; 0.029 / 0.071; 0.037 | 0.052; 0.020 / 0.026; 0.000 / 0.031; 0.000 |

Verdict: **the same pattern, on one network: a direction, not a table.** With the patch the renderer's
PLEX picture has the real rater's share in both slabs (0.004 and 0.009 against 0.002 and 0.001; before
0.05) and its deep slab comes halfway in the closed share at equal length and in the tracer's free ends;
the superficial closed share at equal length and the links stay where the network puts them, and the
probe takes them to the real values (0.082 against 0.089; 0.285 against 0.301). The start value 0.35 for
the CV of a look gives a beading of 0.219 against 0.204 in the superficial slab of the renderer (0.211
before): fit step 2 has to set it; 0.30 to 0.35 is the range.

## 4. Instrument, network, or both: the table of the two-by-two

`code/shares2.py VLB D20` (`out/shares2_VLB_D20.md`; eye 6001; median over the networks that have all four
renderings). Columns: the chain as specified on the network as delivered (A0); the instrument changed, the
network as delivered (VLB); the chain as specified on the network without its drawn vessels under 20 um
(D20_A0); both (D20_VLB). A share is the step from A0 towards the real value over the whole gap; above 1 it
has passed the real value; it is not given where the gap is under half the SD between real eyes. No row
is added to another.

### angiovue_3mm, superficial (networks: lobules_6001_3, sprouts_6001_3, units_6001_3; real: ROSE-1 training folders)

| target | quantity | real | A0 | VLB | D20_A0 | D20_VLB | share of the gap: instrument alone / network alone / both |
|---|---|---|---|---|---|---|---|
| 1 | cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.433 | 0.377 | 0.390 | 0.326 | +0.53 / +0.40 / +1.00 |
| 1 | length of line at 0.2 W (mm/mm2) | 21.3 (1.7) | 25.4 | 23.5 | 24.2 | 22.3 | +0.46 / +0.29 / +0.77 |
| 1 | length of line at 0.3 W | 16.4 (2.1) | 23.5 | 19.6 | 21.5 | 16.9 | +0.55 / +0.28 / +0.93 |
| 1 | length of line at 0.4 W | 11.6 (1.9) | 17.1 | 13.5 | 14.2 | 10.1 | +0.65 / +0.52 / +1.27 |
| 1 | length of line at 0.5 W | 7.6 (1.3) | 10.9 | 8.3 | 7.5 | 5.0 | +0.77 / +1.02 / +1.75 |
| 2 | closed share, the rater's rule (enlarged twice, 0.4 W) | 0.008 (0.006) | 0.568 | 0.144 | 0.245 | 0.008 | +0.76 / +0.58 / +1.00 |
| 2 | closed share at the rater's cut with the brightness of the lines matched | 0.010 (0.007) | 0.062 | 0.063 | 0.028 | 0.018 | -0.03 / +0.65 / +0.84 |
| 3 | free ends per mm at the cut that leaves 15 mm/mm2 | 20.0 (1.5) | 21.7 | 22.5 | 23.1 | 23.7 | -0.51 / -0.90 / -1.24 |
| 3 | free ends per mm at the cut that leaves 10 mm/mm2 | 34.3 (2.4) | 33.5 | 34.3 | 42.8 | 45.1 | (no gap) |
| 3 | free ends per mm at 0.4 W | 29.7 (4.2) | 16.5 | 26.2 | 26.1 | 44.8 | +0.74 / +0.73 / +2.15 |
| 4 | closed share at the cut that leaves 15 mm/mm2 | 0.089 (0.035) | 0.380 | 0.261 | 0.306 | 0.170 | +0.41 / +0.26 / +0.72 |
| 4 | the same after a 3 x 3 closing | 0.536 (0.062) | 0.653 | 0.621 | 0.576 | 0.534 | +0.28 / +0.66 / +1.01 |
| 5 | length in links at 14 mm/mm2 | 0.312 (0.026) | 0.410 | 0.394 | 0.220 | 0.239 | +0.16 / +1.94 / +1.74 |
| 5 | length in spurs at 14 mm/mm2 | 0.368 (0.022) | 0.320 | 0.317 | 0.386 | 0.367 | -0.07 / +1.36 / +0.97 |
| 5 | length in islands at 14 mm/mm2 | 0.323 (0.031) | 0.270 | 0.289 | 0.389 | 0.407 | +0.36 / +2.26 / +2.60 |
| 5 | largest piece, share of length, at 15 mm/mm2 | 0.110 (0.042) | 0.183 | 0.176 | 0.119 | 0.061 | +0.09 / +0.87 / +1.67 |
| 5 | brightness in a gap over the runs beside it, at 14 mm/mm2 | 0.612 (0.010) | 0.717 | 0.667 | 0.709 | 0.643 | +0.48 / +0.08 / +0.71 |
| 6 | beading: SD over the mean brightness | 0.197 (0.011) | 0.158 | 0.177 | 0.179 | 0.214 | +0.49 / +0.55 / +1.44 |
| 6 | beading: autocorrelation at 1 px | 0.337 (0.019) | 0.309 | 0.312 | 0.296 | 0.310 | +0.11 / -0.47 / +0.05 |
| 6 | beading: autocorrelation at 2 px | -0.214 (0.020) | -0.190 | -0.199 | -0.204 | -0.201 | +0.37 / +0.57 / +0.48 |
| 7 | SD of the mean brightness between lines (W) | 0.151 (0.010) | 0.119 | 0.132 | 0.120 | 0.137 | +0.40 / +0.03 / +0.57 |
| 7 | SD along a line, slow, above the leak (W) | 0.000 (0.007) | 0.000 | 0.000 | 0.000 | 0.000 | (no gap) |
| 7 | mean brightness of a strand: 10th percentile over median | 0.733 (0.041) | 0.817 | 0.764 | 0.844 | 0.823 | +0.64 / -0.33 / -0.06 |
| 7 | mean brightness of a strand: 90th percentile over median | 1.626 (0.137) | 1.400 | 1.445 | 1.403 | 1.569 | +0.20 / +0.01 / +0.75 |
| 8 | floor level (W) | 0.141 (0.016) | 0.186 | 0.166 | 0.147 | 0.133 | +0.44 / +0.87 / +1.18 |
| 8 | grain of the floor (W) | 0.042 (0.006) | 0.044 | 0.048 | 0.030 | 0.024 | (no gap) |
| 8 | share of black pixels | 0.010 (0.002) | 0.003 | 0.004 | 0.005 | 0.005 | +0.04 / +0.23 / +0.30 |
| 8 | specks per mm2 at 0.4 W | 103 (16) | 52 | 118 | 72 | 159 | +1.30 / +0.38 / +2.11 |
| 9 | tracer (0.25 W): free ends per mm | 10.09 (4.35) | 2.83 | 7.83 | 3.31 | 10.77 | +0.69 / +0.07 / +1.09 |
| 9 | tracer: share of the length in links | 0.534 (0.100) | 0.851 | 0.680 | 0.824 | 0.537 | +0.54 / +0.08 / +0.99 |
| 9 | tracer: length (mm/mm2) | 18.9 (2.0) | 24.9 | 22.0 | 23.5 | 19.9 | +0.48 / +0.23 / +0.84 |
| 12 | alignment between strands, 300 um blocks, 0.3 W | 0.187 (0.105) | -0.119 | -0.149 | -0.098 | -0.136 | -0.10 / +0.07 / -0.05 |
| 12 | closed cell at 0.3 W: diameter (um) | 40.5 (5.6) | 36.9 | 41.7 | 38.6 | 35.2 | +1.32 / +0.46 / -0.48 |

### angiovue_3mm, deep (networks: lobules_6001_3, sprouts_6001_3, units_6001_3; real: ROSE-1 training folders)

| target | quantity | real | A0 | VLB | D20_A0 | D20_VLB | share of the gap: instrument alone / network alone / both |
|---|---|---|---|---|---|---|---|
| 1 | cut that leaves 15 mm/mm2 of line (W) | 0.423 (0.038) | 0.546 | 0.484 | 0.546 | 0.481 | +0.51 / -0.00 / +0.53 |
| 1 | length of line at 0.2 W (mm/mm2) | 24.4 (0.9) | 26.9 | 26.5 | 26.9 | 26.4 | +0.15 / -0.01 / +0.20 |
| 1 | length of line at 0.3 W | 20.4 (1.6) | 26.3 | 24.3 | 26.4 | 24.4 | +0.32 / -0.02 / +0.31 |
| 1 | length of line at 0.4 W | 16.1 (1.8) | 23.9 | 19.9 | 23.9 | 19.9 | +0.50 / -0.01 / +0.51 |
| 1 | length of line at 0.5 W | 11.6 (1.7) | 17.9 | 14.0 | 18.0 | 13.8 | +0.63 / -0.00 / +0.65 |
| 2 | closed share, the rater's rule (enlarged twice, 0.4 W) | 0.049 (0.038) | 0.770 | 0.545 | 0.772 | 0.549 | +0.31 / -0.00 / +0.31 |
| 2 | closed share at the rater's cut with the brightness of the lines matched | 0.070 (0.018) | 0.345 | 0.160 | 0.349 | 0.164 | +0.67 / -0.01 / +0.66 |
| 3 | free ends per mm at the cut that leaves 15 mm/mm2 | 28.4 (1.8) | 25.7 | 25.0 | 25.9 | 24.9 | -0.27 / +0.05 / -0.31 |
| 3 | free ends per mm at the cut that leaves 10 mm/mm2 | 49.8 (2.6) | 48.3 | 49.8 | 48.3 | 49.9 | +0.98 / -0.05 / +1.07 |
| 3 | free ends per mm at 0.4 W | 24.8 (5.9) | 4.5 | 12.5 | 4.5 | 12.7 | +0.39 / -0.00 / +0.40 |
| 4 | closed share at the cut that leaves 15 mm/mm2 | 0.042 (0.012) | 0.226 | 0.075 | 0.230 | 0.076 | +0.82 / -0.02 / +0.81 |
| 4 | the same after a 3 x 3 closing | 0.616 (0.075) | 0.552 | 0.617 | 0.556 | 0.617 | +1.01 / +0.07 / +1.02 |
| 5 | largest piece, share of length, at 15 mm/mm2 | 0.039 (0.026) | 0.115 | 0.049 | 0.117 | 0.051 | +0.87 / -0.03 / +0.85 |
| 6 | beading: SD over the mean brightness | 0.251 (0.017) | 0.164 | 0.203 | 0.165 | 0.203 | +0.45 / +0.01 / +0.45 |
| 6 | beading: autocorrelation at 1 px | 0.277 (0.022) | 0.274 | 0.284 | 0.273 | 0.289 | (no gap) |
| 6 | beading: autocorrelation at 2 px | -0.227 (0.013) | -0.195 | -0.202 | -0.199 | -0.195 | +0.22 / +0.13 / +0.01 |
| 7 | SD of the mean brightness between lines (W) | 0.101 (0.011) | 0.070 | 0.084 | 0.069 | 0.084 | +0.46 / -0.03 / +0.45 |
| 7 | SD along a line, slow, above the leak (W) | 0.000 (0.000) | 0.000 | 0.000 | 0.000 | 0.000 | (no gap) |
| 7 | mean brightness of a strand: 10th percentile over median | 0.791 (0.028) | 0.876 | 0.823 | 0.873 | 0.835 | +0.63 / +0.03 / +0.48 |
| 7 | mean brightness of a strand: 90th percentile over median | 1.231 (0.048) | 1.131 | 1.171 | 1.128 | 1.164 | +0.40 / -0.03 / +0.33 |
| 8 | floor level (W) | 0.190 (0.014) | 0.265 | 0.248 | 0.259 | 0.243 | +0.23 / +0.07 / +0.30 |
| 8 | grain of the floor (W) | 0.052 (0.007) | 0.053 | 0.051 | 0.053 | 0.051 | (no gap) |
| 8 | share of black pixels | 0.007 (0.002) | 0.000 | 0.000 | 0.000 | 0.000 | +0.00 / +0.01 / +0.01 |
| 8 | specks per mm2 at 0.4 W | 88 (22) | 9 | 55 | 9 | 55 | +0.59 / -0.01 / +0.58 |
| 9 | tracer (0.25 W): free ends per mm | 8.50 (1.68) | 1.80 | 3.35 | 1.73 | 3.31 | +0.23 / -0.01 / +0.22 |
| 9 | tracer: share of the length in links | 0.637 (0.063) | 0.929 | 0.858 | 0.932 | 0.856 | +0.24 / -0.01 / +0.25 |
| 9 | tracer: length (mm/mm2) | 22.4 (1.3) | 26.6 | 25.8 | 26.7 | 25.7 | +0.19 / -0.02 / +0.21 |
| 12 | alignment between strands, 300 um blocks, 0.3 W | 0.060 (0.104) | -0.168 | -0.187 | -0.196 | -0.179 | -0.08 / -0.13 / -0.05 |
| 12 | closed cell at 0.3 W: diameter (um) | 35.2 (2.6) | 36.9 | 38.6 | 36.9 | 38.6 | -0.96 / -0.00 / -0.96 |

### triton_3mm, superficial (networks: lobules_6001_3, sprouts_6001_3, units_6001_3; real: OCTAGON)

| target | quantity | real | A0 | VLB | D20_A0 | D20_VLB | share of the gap: instrument alone / network alone / both |
|---|---|---|---|---|---|---|---|
| 1 | cut that leaves 15 mm/mm2 of line (W) | 0.341 (0.025) | 0.423 | 0.393 | 0.379 | 0.339 | +0.36 / +0.53 / +1.03 |
| 1 | length of line at 0.2 W (mm/mm2) | 23.1 (1.1) | 25.1 | 24.2 | 24.7 | 23.2 | +0.46 / +0.24 / +0.95 |
| 1 | length of line at 0.3 W | 17.5 (1.5) | 22.7 | 20.3 | 21.0 | 17.8 | +0.45 / +0.31 / +0.94 |
| 1 | length of line at 0.4 W | 11.4 (1.6) | 16.5 | 14.6 | 13.3 | 10.6 | +0.38 / +0.64 / +1.17 |
| 1 | length of line at 0.5 W | 6.5 (1.3) | 10.3 | 9.0 | 6.5 | 5.5 | +0.35 / +1.02 / +1.29 |
| 2 | closed share, the rater's rule (enlarged twice, 0.4 W) | 0.018 (0.018) | 0.441 | 0.215 | 0.112 | 0.019 | +0.53 / +0.78 / +1.00 |
| 2 | closed share at the rater's cut with the brightness of the lines matched | 0.030 (0.021) | 0.089 | 0.106 | 0.049 | 0.038 | -0.28 / +0.69 / +0.87 |
| 3 | free ends per mm at the cut that leaves 15 mm/mm2 | 24.7 (1.8) | 21.7 | 23.0 | 23.9 | 24.7 | +0.41 / +0.72 / +0.99 |
| 3 | free ends per mm at the cut that leaves 10 mm/mm2 | 40.0 (2.6) | 31.9 | 33.5 | 41.6 | 43.4 | +0.20 / +1.21 / +1.43 |
| 3 | free ends per mm at 0.4 W | 35.8 (4.8) | 18.1 | 23.9 | 29.1 | 39.2 | +0.33 / +0.62 / +1.19 |
| 4 | closed share at the cut that leaves 15 mm/mm2 | 0.158 (0.045) | 0.352 | 0.297 | 0.288 | 0.190 | +0.28 / +0.33 / +0.83 |
| 4 | the same after a 3 x 3 closing | 0.550 (0.052) | 0.622 | 0.617 | 0.583 | 0.563 | +0.07 / +0.54 / +0.82 |
| 5 | length in links at 14 mm/mm2 | 0.311 (0.029) | 0.407 | 0.401 | 0.234 | 0.217 | +0.07 / +1.79 / +1.97 |
| 5 | length in spurs at 14 mm/mm2 | 0.334 (0.026) | 0.325 | 0.312 | 0.390 | 0.371 | (no gap) |
| 5 | length in islands at 14 mm/mm2 | 0.355 (0.039) | 0.264 | 0.286 | 0.397 | 0.412 | +0.24 / +1.46 / +1.63 |
| 5 | largest piece, share of length, at 15 mm/mm2 | 0.096 (0.045) | 0.205 | 0.144 | 0.067 | 0.063 | +0.56 / +1.26 / +1.30 |
| 5 | brightness in a gap over the runs beside it, at 14 mm/mm2 | 0.657 (0.013) | 0.720 | 0.687 | 0.708 | 0.647 | +0.52 / +0.18 / +1.16 |
| 6 | beading: SD over the mean brightness | 0.181 (0.008) | 0.143 | 0.157 | 0.168 | 0.196 | +0.37 / +0.67 / +1.42 |
| 6 | beading: autocorrelation at 1 px | 0.317 (0.018) | 0.307 | 0.310 | 0.332 | 0.318 | (no gap) |
| 6 | beading: autocorrelation at 2 px | -0.198 (0.016) | -0.208 | -0.210 | -0.196 | -0.213 | -0.18 / +1.29 / -0.48 |
| 7 | SD of the mean brightness between lines (W) | 0.127 (0.011) | 0.134 | 0.142 | 0.126 | 0.132 | -1.39 / +1.28 / +0.26 |
| 7 | SD along a line, slow, above the leak (W) | 0.000 (0.009) | 0.000 | 0.000 | 0.000 | 0.000 | (no gap) |
| 7 | mean brightness of a strand: 10th percentile over median | 0.768 (0.028) | 0.793 | 0.732 | 0.815 | 0.797 | +2.36 / -0.81 / -0.15 |
| 7 | mean brightness of a strand: 90th percentile over median | 1.538 (0.099) | 1.419 | 1.501 | 1.409 | 1.532 | +0.69 / -0.08 / +0.96 |
| 8 | floor level (W) | 0.178 (0.014) | 0.205 | 0.191 | 0.176 | 0.165 | +0.52 / +1.07 / +1.45 |
| 8 | grain of the floor (W) | 0.055 (0.003) | 0.056 | 0.056 | 0.056 | 0.055 | (no gap) |
| 8 | share of black pixels | 0.011 (0.004) | 0.009 | 0.009 | 0.012 | 0.012 | +0.05 / +1.13 / +1.27 |
| 8 | specks per mm2 at 0.4 W | 138 (22) | 76 | 106 | 100 | 142 | +0.49 / +0.38 / +1.08 |
| 9 | tracer (0.25 W): free ends per mm | 10.39 (2.15) | 4.00 | 7.47 | 5.41 | 10.77 | +0.54 / +0.22 / +1.06 |
| 9 | tracer: share of the length in links | 0.589 (0.060) | 0.810 | 0.711 | 0.751 | 0.579 | +0.45 / +0.27 / +1.05 |
| 9 | tracer: length (mm/mm2) | 20.5 (1.3) | 24.4 | 22.6 | 23.4 | 20.7 | +0.46 / +0.26 / +0.95 |
| 12 | alignment between strands, 300 um blocks, 0.3 W | 0.094 (0.128) | -0.084 | -0.034 | 0.055 | -0.078 | +0.28 / +0.78 / +0.03 |
| 12 | closed cell at 0.3 W: diameter (um) | 41.0 (3.4) | 39.6 | 41.0 | 39.6 | 36.6 | (no gap) |

### triton_3mm, deep (networks: lobules_6001_3, sprouts_6001_3, units_6001_3; real: OCTAGON)

| target | quantity | real | A0 | VLB | D20_A0 | D20_VLB | share of the gap: instrument alone / network alone / both |
|---|---|---|---|---|---|---|---|
| 1 | cut that leaves 15 mm/mm2 of line (W) | 0.458 (0.041) | 0.553 | 0.501 | 0.552 | 0.498 | +0.54 / +0.01 / +0.57 |
| 1 | length of line at 0.2 W (mm/mm2) | 26.1 (1.2) | 27.0 | 26.2 | 26.9 | 26.0 | +0.91 / +0.18 / +1.14 |
| 1 | length of line at 0.3 W | 22.6 (2.0) | 26.5 | 24.7 | 26.5 | 24.5 | +0.46 / +0.01 / +0.50 |
| 1 | length of line at 0.4 W | 17.7 (2.1) | 24.2 | 20.8 | 24.2 | 20.7 | +0.52 / +0.00 / +0.54 |
| 1 | length of line at 0.5 W | 13.2 (1.9) | 18.4 | 15.1 | 18.3 | 14.9 | +0.64 / +0.03 / +0.67 |
| 2 | closed share, the rater's rule (enlarged twice, 0.4 W) | 0.192 (0.090) | 0.751 | 0.598 | 0.753 | 0.581 | +0.27 / -0.00 / +0.30 |
| 2 | closed share at the rater's cut with the brightness of the lines matched | 0.209 (0.036) | 0.540 | 0.320 | 0.551 | 0.334 | +0.66 / -0.03 / +0.62 |
| 3 | free ends per mm at the cut that leaves 15 mm/mm2 | 26.2 (2.5) | 25.4 | 24.5 | 25.2 | 23.9 | (no gap) |
| 3 | free ends per mm at the cut that leaves 10 mm/mm2 | 47.8 (3.6) | 46.8 | 46.8 | 46.4 | 46.1 | (no gap) |
| 3 | free ends per mm at 0.4 W | 18.5 (6.5) | 5.1 | 11.5 | 5.1 | 11.7 | +0.48 / +0.00 / +0.49 |
| 4 | closed share at the cut that leaves 15 mm/mm2 | 0.065 (0.037) | 0.224 | 0.046 | 0.232 | 0.050 | +1.12 / -0.05 / +1.09 |
| 4 | the same after a 3 x 3 closing | 0.427 (0.051) | 0.470 | 0.580 | 0.512 | 0.582 | -2.59 / -0.99 / -2.63 |
| 5 | largest piece, share of length, at 15 mm/mm2 | 0.078 (0.053) | 0.093 | 0.059 | 0.075 | 0.066 | (no gap) |
| 6 | beading: SD over the mean brightness | 0.210 (0.015) | 0.163 | 0.190 | 0.161 | 0.194 | +0.58 / -0.06 / +0.65 |
| 6 | beading: autocorrelation at 1 px | 0.281 (0.019) | 0.328 | 0.352 | 0.334 | 0.344 | -0.51 / -0.13 / -0.34 |
| 6 | beading: autocorrelation at 2 px | -0.209 (0.013) | -0.202 | -0.197 | -0.194 | -0.210 | -0.72 / -1.02 / +1.17 |
| 7 | SD of the mean brightness between lines (W) | 0.104 (0.010) | 0.075 | 0.083 | 0.074 | 0.084 | +0.27 / -0.03 / +0.31 |
| 7 | SD along a line, slow, above the leak (W) | 0.000 (0.000) | 0.000 | 0.000 | 0.000 | 0.000 | (no gap) |
| 7 | mean brightness of a strand: 10th percentile over median | 0.758 (0.041) | 0.862 | 0.830 | 0.866 | 0.830 | +0.31 / -0.04 / +0.31 |
| 7 | mean brightness of a strand: 90th percentile over median | 1.215 (0.050) | 1.167 | 1.171 | 1.159 | 1.201 | +0.09 / -0.18 / +0.71 |
| 8 | floor level (W) | 0.241 (0.019) | 0.251 | 0.227 | 0.245 | 0.221 | +2.45 / +0.55 / +3.02 |
| 8 | grain of the floor (W) | 0.061 (0.005) | 0.053 | 0.053 | 0.052 | 0.053 | +0.03 / -0.08 / -0.03 |
| 8 | share of black pixels | 0.000 (0.000) | 0.002 | 0.003 | 0.003 | 0.003 | -0.29 / -0.39 / -0.52 |
| 8 | specks per mm2 at 0.4 W | 96 (37) | 6 | 33 | 7 | 35 | +0.30 / +0.01 / +0.33 |
| 9 | tracer (0.25 W): free ends per mm | 6.07 (2.44) | 1.66 | 3.34 | 1.59 | 3.09 | +0.38 / -0.02 / +0.32 |
| 9 | tracer: share of the length in links | 0.768 (0.075) | 0.919 | 0.848 | 0.921 | 0.854 | +0.47 / -0.01 / +0.43 |
| 9 | tracer: length (mm/mm2) | 24.7 (1.7) | 26.8 | 25.6 | 26.7 | 25.4 | +0.59 / +0.03 / +0.64 |
| 12 | alignment between strands, 300 um blocks, 0.3 W | 0.115 (0.105) | -0.188 | -0.173 | -0.185 | -0.192 | +0.05 / +0.01 / -0.01 |
| 12 | closed cell at 0.3 W: diameter (um) | 35.1 (2.3) | 39.6 | 42.3 | 39.6 | 42.3 | -0.61 / -0.00 / -0.61 |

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

### angiovue_3mm, superficial

| target | quantity | real: ROSE-1 training folders (n 30) | A0 (n 12) | VLB (n 12) | D20_VLB (n 12) | FD15_VLB (n 12) | FD15_VLB against ROSE-1 training folders |
|---|---|---|---|---|---|---|---|
| 1 | cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.408 (0.019) | 0.341 (0.022) | 0.289 (0.024) | 0.287 (0.020) | meets |
| 1 | length of line at 0.2 W (mm/mm2) | 21.3 (1.7) | 24.0 (1.4) | 21.8 (1.5) | 20.2 (1.7) | 19.9 (1.6) | meets |
| 1 | length of line at 0.3 W | 16.4 (2.1) | 21.4 (1.7) | 17.1 (1.4) | 14.3 (1.4) | 14.3 (1.1) | meets |
| 1 | length of line at 0.4 W | 11.6 (1.9) | 15.5 (1.2) | 11.8 (0.8) | 8.7 (0.7) | 8.9 (0.4) | near |
| 1 | length of line at 0.5 W | 7.6 (1.3) | 9.7 (0.6) | 7.6 (0.4) | 4.8 (0.3) | 5.3 (0.3) | near |
| 2 | closed share, the rater's rule (enlarged twice, 0.4 W) | 0.008 (0.006) | 0.440 (0.084) | 0.130 (0.029) | 0.004 (0.003) | 0.008 (0.005) | meets |
| 2 | closed share at the rater's cut with the brightness of the lines matched | 0.010 (0.007) | 0.085 (0.034) | 0.082 (0.039) | 0.020 (0.011) | 0.018 (0.014) | near |
| 3 | free ends per mm at the cut that leaves 15 mm/mm2 | 20.0 (1.5) | 21.0 (3.7) | 21.5 (3.4) | 20.8 (4.5) | 20.9 (4.9) | meets |
| 3 | free ends per mm at the cut that leaves 10 mm/mm2 | 34.3 (2.4) | 32.8 (3.6) | 33.9 (3.6) | 42.5 (5.6) | 40.9 (5.8) | misses |
| 3 | free ends per mm at 0.4 W | 29.7 (4.2) | 18.6 (2.5) | 28.7 (3.0) | 45.7 (4.7) | 44.2 (5.4) | misses |
| 4 | closed share at the cut that leaves 15 mm/mm2 | 0.089 (0.035) | 0.403 (0.034) | 0.284 (0.032) | 0.168 (0.031) | 0.109 (0.041) | meets |
| 4 | the same after a 3 x 3 closing | 0.536 (0.062) | 0.634 (0.028) | 0.601 (0.035) | 0.516 (0.030) | 0.534 (0.062) | meets |
| 5 | length in links at 14 mm/mm2 | 0.312 (0.026) | 0.426 (0.041) | 0.430 (0.044) | 0.220 (0.023) | 0.222 (0.019) | misses |
| 5 | length in spurs at 14 mm/mm2 | 0.368 (0.022) | 0.321 (0.014) | 0.317 (0.014) | 0.375 (0.034) | 0.373 (0.035) | meets |
| 5 | length in islands at 14 mm/mm2 | 0.323 (0.031) | 0.248 (0.036) | 0.260 (0.035) | 0.391 (0.039) | 0.392 (0.027) | misses |
| 5 | largest piece, share of length, at 15 mm/mm2 | 0.110 (0.042) | 0.173 (0.084) | 0.178 (0.060) | 0.066 (0.020) | 0.074 (0.043) | meets |
| 5 | brightness in a gap over the runs beside it, at 14 mm/mm2 | 0.612 (0.010) | 0.709 (0.014) | 0.643 (0.018) | 0.624 (0.014) | 0.619 (0.011) | meets |
| 6 | beading: SD over the mean brightness | 0.197 (0.011) | 0.161 (0.004) | 0.184 (0.006) | 0.214 (0.006) | 0.205 (0.006) | meets |
| 6 | beading: autocorrelation at 1 px | 0.337 (0.019) | 0.298 (0.019) | 0.297 (0.017) | 0.311 (0.026) | 0.293 (0.025) | misses |
| 6 | beading: autocorrelation at 2 px | -0.214 (0.020) | -0.193 (0.010) | -0.199 (0.010) | -0.200 (0.021) | -0.200 (0.015) | meets |
| 7 | SD of the mean brightness between lines (W) | 0.151 (0.010) | 0.133 (0.010) | 0.147 (0.010) | 0.150 (0.016) | 0.166 (0.012) | near |
| 7 | SD along a line, slow, above the leak (W) | 0.000 (0.007) | 0.000 (0.011) | 0.000 (0.016) | 0.000 (0.000) | 0.000 (0.005) | meets |
| 7 | mean brightness of a strand: 10th percentile over median | 0.733 (0.041) | 0.795 (0.029) | 0.733 (0.044) | 0.799 (0.033) | 0.793 (0.038) | near |
| 7 | mean brightness of a strand: 90th percentile over median | 1.626 (0.137) | 1.458 (0.051) | 1.544 (0.074) | 1.765 (0.225) | 1.886 (0.118) | near |
| 8 | floor level (W) | 0.141 (0.016) | 0.154 (0.036) | 0.138 (0.026) | 0.114 (0.020) | 0.108 (0.018) | misses |
| 8 | grain of the floor (W) | 0.042 (0.006) | 0.031 (0.015) | 0.028 (0.011) | 0.025 (0.007) | 0.025 (0.007) | misses |
| 8 | share of black pixels | 0.010 (0.002) | 0.004 (0.002) | 0.005 (0.002) | 0.006 (0.002) | 0.006 (0.002) | near |
| 8 | specks per mm2 at 0.4 W | 103 (16) | 54 (9) | 129 (21) | 152 (25) | 165 (32) | misses |
| 9 | tracer (0.25 W): free ends per mm | 10.09 (4.35) | 3.24 (0.63) | 9.41 (1.78) | 12.34 (2.28) | 13.57 (1.89) | meets |
| 9 | tracer: share of the length in links | 0.534 (0.100) | 0.842 (0.032) | 0.628 (0.041) | 0.435 (0.074) | 0.412 (0.035) | near |
| 9 | tracer: length (mm/mm2) | 18.9 (2.0) | 23.3 (1.6) | 19.6 (1.6) | 17.4 (1.7) | 17.3 (1.4) | meets |
| 12 | alignment between strands, 300 um blocks, 0.3 W | 0.187 (0.105) | -0.098 (0.077) | -0.037 (0.107) | 0.077 (0.140) | 0.065 (0.106) | near |
| 12 | closed cell at 0.3 W: diameter (um) | 40.5 (5.6) | 40.9 (4.2) | 42.4 (3.4) | 34.3 (3.1) | 33.4 (3.2) | near |
| - | judge: capillary ridges over V | - | 0.573 (0.033) | 0.525 (0.027) | 0.459 (0.025) | 0.458 (0.020) | - |
| - | judge: beading of ridges, CV | - | 0.155 (0.004) | 0.176 (0.006) | 0.196 (0.009) | 0.191 (0.008) | - |
| - | judge: grain of wide vessels, CV | - | 0.115 (0.009) | 0.106 (0.010) | 0.107 (0.011) | 0.111 (0.008) | - |
| - | judge: skeleton (mm/mm2) | - | 22.6 (3.1) | 15.5 (2.3) | 11.6 (2.5) | 10.6 (1.5) | - |
| - | judge: median grey over V | - | 0.285 (0.048) | 0.231 (0.033) | 0.180 (0.034) | 0.164 (0.029) | - |

### angiovue_3mm, deep

| target | quantity | real: ROSE-1 training folders (n 30) | A0 (n 12) | VLB (n 12) | D20_VLB (n 12) | FD15_VLB (n 12) | FD15_VLB against ROSE-1 training folders |
|---|---|---|---|---|---|---|---|
| 1 | cut that leaves 15 mm/mm2 of line (W) | 0.423 (0.038) | 0.536 (0.017) | 0.461 (0.019) | 0.462 (0.020) | 0.462 (0.020) | near |
| 1 | length of line at 0.2 W (mm/mm2) | 24.4 (0.9) | 27.0 (1.0) | 26.5 (1.0) | 26.4 (1.0) | 26.5 (1.0) | near |
| 1 | length of line at 0.3 W | 20.4 (1.6) | 26.2 (1.4) | 23.9 (1.4) | 23.8 (1.4) | 23.8 (1.4) | misses |
| 1 | length of line at 0.4 W | 16.1 (1.8) | 23.4 (1.6) | 18.7 (1.3) | 18.8 (1.3) | 18.7 (1.3) | near |
| 1 | length of line at 0.5 W | 11.6 (1.7) | 17.2 (1.2) | 12.6 (0.9) | 12.7 (0.9) | 12.7 (1.0) | meets |
| 2 | closed share, the rater's rule (enlarged twice, 0.4 W) | 0.049 (0.038) | 0.774 (0.029) | 0.454 (0.154) | 0.443 (0.153) | 0.442 (0.151) | misses |
| 2 | closed share at the rater's cut with the brightness of the lines matched | 0.070 (0.018) | 0.421 (0.062) | 0.146 (0.039) | 0.141 (0.036) | 0.140 (0.035) | misses |
| 3 | free ends per mm at the cut that leaves 15 mm/mm2 | 28.4 (1.8) | 25.1 (3.6) | 24.8 (3.3) | 24.7 (3.3) | 24.6 (3.2) | misses |
| 3 | free ends per mm at the cut that leaves 10 mm/mm2 | 49.8 (2.6) | 46.2 (5.4) | 48.2 (4.7) | 48.0 (4.8) | 48.0 (4.9) | meets |
| 3 | free ends per mm at 0.4 W | 24.8 (5.9) | 4.7 (1.1) | 13.8 (2.0) | 13.8 (2.1) | 13.7 (2.2) | near |
| 4 | closed share at the cut that leaves 15 mm/mm2 | 0.042 (0.012) | 0.276 (0.048) | 0.075 (0.022) | 0.075 (0.022) | 0.074 (0.022) | misses |
| 4 | the same after a 3 x 3 closing | 0.616 (0.075) | 0.573 (0.033) | 0.583 (0.044) | 0.587 (0.046) | 0.583 (0.047) | meets |
| 5 | length in links at 14 mm/mm2 | 0.146 (0.029) | - | 0.197 (0.061) | 0.202 (0.059) | 0.197 (0.061) | near |
| 5 | length in spurs at 14 mm/mm2 | 0.373 (0.025) | - | 0.423 (0.025) | 0.430 (0.026) | 0.430 (0.027) | misses |
| 5 | length in islands at 14 mm/mm2 | 0.478 (0.042) | - | 0.354 (0.067) | 0.349 (0.065) | 0.351 (0.063) | misses |
| 5 | largest piece, share of length, at 15 mm/mm2 | 0.039 (0.026) | 0.087 (0.034) | 0.050 (0.015) | 0.051 (0.018) | 0.055 (0.019) | meets |
| 5 | brightness in a gap over the runs beside it, at 14 mm/mm2 | 0.581 (0.020) | - | 0.655 (0.016) | 0.656 (0.017) | 0.655 (0.017) | misses |
| 6 | beading: SD over the mean brightness | 0.251 (0.017) | 0.170 (0.006) | 0.208 (0.005) | 0.208 (0.005) | 0.208 (0.005) | misses |
| 6 | beading: autocorrelation at 1 px | 0.277 (0.022) | 0.279 (0.018) | 0.283 (0.013) | 0.285 (0.014) | 0.286 (0.014) | meets |
| 6 | beading: autocorrelation at 2 px | -0.227 (0.013) | -0.203 (0.011) | -0.204 (0.015) | -0.204 (0.016) | -0.202 (0.016) | near |
| 7 | SD of the mean brightness between lines (W) | 0.101 (0.011) | 0.069 (0.010) | 0.083 (0.009) | 0.083 (0.009) | 0.084 (0.011) | near |
| 7 | SD along a line, slow, above the leak (W) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | meets |
| 7 | mean brightness of a strand: 10th percentile over median | 0.791 (0.028) | 0.866 (0.024) | 0.825 (0.026) | 0.830 (0.025) | 0.827 (0.029) | near |
| 7 | mean brightness of a strand: 90th percentile over median | 1.231 (0.048) | 1.141 (0.023) | 1.196 (0.026) | 1.199 (0.032) | 1.193 (0.033) | meets |
| 8 | floor level (W) | 0.190 (0.014) | 0.248 (0.018) | 0.233 (0.012) | 0.228 (0.014) | 0.229 (0.013) | misses |
| 8 | grain of the floor (W) | 0.052 (0.007) | 0.055 (0.008) | 0.052 (0.003) | 0.052 (0.003) | 0.052 (0.003) | meets |
| 8 | share of black pixels | 0.007 (0.002) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | misses |
| 8 | specks per mm2 at 0.4 W | 88 (22) | 11 (8) | 57 (14) | 57 (15) | 57 (15) | near |
| 9 | tracer (0.25 W): free ends per mm | 8.50 (1.68) | 1.80 (0.50) | 3.76 (0.84) | 3.69 (0.85) | 3.74 (0.86) | misses |
| 9 | tracer: share of the length in links | 0.637 (0.063) | 0.924 (0.013) | 0.851 (0.019) | 0.853 (0.022) | 0.856 (0.024) | misses |
| 9 | tracer: length (mm/mm2) | 22.4 (1.3) | 26.7 (1.2) | 25.6 (1.2) | 25.5 (1.2) | 25.6 (1.2) | misses |
| 12 | alignment between strands, 300 um blocks, 0.3 W | 0.060 (0.104) | -0.179 (0.040) | -0.187 (0.023) | -0.189 (0.029) | -0.185 (0.026) | misses |
| 12 | closed cell at 0.3 W: diameter (um) | 35.2 (2.6) | 37.8 (2.3) | 38.6 (1.7) | 39.4 (1.7) | 38.6 (1.7) | near |
| - | judge: capillary ridges over V | - | 0.695 (0.024) | 0.624 (0.023) | 0.611 (0.022) | 0.620 (0.020) | - |
| - | judge: beading of ridges, CV | - | 0.159 (0.004) | 0.185 (0.007) | 0.186 (0.006) | 0.187 (0.006) | - |
| - | judge: grain of wide vessels, CV | - | - | - | - | - | - |
| - | judge: skeleton (mm/mm2) | - | 28.5 (1.8) | 22.6 (2.1) | 22.7 (2.2) | 23.0 (2.2) | - |
| - | judge: median grey over V | - | 0.367 (0.030) | 0.297 (0.017) | 0.297 (0.020) | 0.299 (0.021) | - |

### triton_3mm, superficial

| target | quantity | real: OCTAGON (n 36) | real: Cardiff (n 88) | A0 (n 12) | VLB (n 12) | D20_VLB (n 12) | FD15_VLB (n 12) | FD15_VLB against OCTAGON |
|---|---|---|---|---|---|---|---|---|
| 1 | cut that leaves 15 mm/mm2 of line (W) | 0.341 (0.025) | 0.478 (0.039) | 0.397 (0.018) | 0.362 (0.021) | 0.308 (0.021) | 0.306 (0.017) | near |
| 1 | length of line at 0.2 W (mm/mm2) | 23.1 (1.1) | 25.5 (1.6) | 24.3 (1.2) | 22.8 (1.3) | 21.7 (1.5) | 21.4 (1.3) | near |
| 1 | length of line at 0.3 W | 17.5 (1.5) | 22.8 (1.7) | 20.8 (1.6) | 18.0 (1.4) | 15.5 (1.5) | 15.3 (1.1) | near |
| 1 | length of line at 0.4 W | 11.4 (1.6) | 18.6 (1.7) | 14.8 (1.1) | 12.8 (0.9) | 9.5 (0.9) | 9.7 (0.5) | near |
| 1 | length of line at 0.5 W | 6.5 (1.3) | 14.1 (1.7) | 9.2 (0.5) | 8.2 (0.5) | 5.1 (0.4) | 5.8 (0.3) | meets |
| 2 | closed share, the rater's rule (enlarged twice, 0.4 W) | 0.018 (0.018) | 0.320 (0.111) | 0.301 (0.072) | 0.163 (0.045) | 0.007 (0.010) | 0.011 (0.006) | meets |
| 2 | closed share at the rater's cut with the brightness of the lines matched | 0.030 (0.021) | 0.030 (0.029) | 0.136 (0.044) | 0.114 (0.039) | 0.038 (0.016) | 0.030 (0.017) | meets |
| 3 | free ends per mm at the cut that leaves 15 mm/mm2 | 24.7 (1.8) | 25.6 (2.1) | 21.2 (3.8) | 21.5 (3.3) | 22.9 (3.4) | 22.8 (3.6) | near |
| 3 | free ends per mm at the cut that leaves 10 mm/mm2 | 40.0 (2.6) | 42.9 (2.6) | 30.8 (4.1) | 32.3 (4.1) | 42.0 (5.3) | 39.3 (6.0) | meets |
| 3 | free ends per mm at 0.4 W | 35.8 (4.8) | 15.0 (5.4) | 21.1 (3.1) | 25.7 (3.1) | 42.0 (5.3) | 39.2 (6.0) | meets |
| 4 | closed share at the cut that leaves 15 mm/mm2 | 0.158 (0.045) | 0.129 (0.044) | 0.364 (0.033) | 0.290 (0.028) | 0.159 (0.030) | 0.115 (0.037) | meets |
| 4 | the same after a 3 x 3 closing | 0.550 (0.052) | 0.565 (0.063) | 0.607 (0.041) | 0.578 (0.034) | 0.545 (0.037) | 0.564 (0.032) | meets |
| 5 | length in links at 14 mm/mm2 | 0.311 (0.029) | 0.257 (0.044) | 0.436 (0.042) | 0.420 (0.040) | 0.215 (0.021) | 0.230 (0.040) | misses |
| 5 | length in spurs at 14 mm/mm2 | 0.334 (0.026) | 0.363 (0.024) | 0.315 (0.024) | 0.314 (0.020) | 0.385 (0.041) | 0.376 (0.028) | near |
| 5 | length in islands at 14 mm/mm2 | 0.355 (0.039) | 0.391 (0.045) | 0.248 (0.028) | 0.261 (0.036) | 0.393 (0.056) | 0.383 (0.051) | meets |
| 5 | largest piece, share of length, at 15 mm/mm2 | 0.096 (0.045) | 0.060 (0.025) | 0.202 (0.026) | 0.183 (0.048) | 0.061 (0.018) | 0.057 (0.026) | meets |
| 5 | brightness in a gap over the runs beside it, at 14 mm/mm2 | 0.657 (0.013) | 0.650 (0.015) | 0.714 (0.018) | 0.660 (0.021) | 0.635 (0.017) | 0.634 (0.016) | near |
| 6 | beading: SD over the mean brightness | 0.181 (0.008) | 0.177 (0.020) | 0.148 (0.005) | 0.164 (0.005) | 0.199 (0.007) | 0.189 (0.004) | near |
| 6 | beading: autocorrelation at 1 px | 0.317 (0.018) | 0.307 (0.025) | 0.322 (0.021) | 0.324 (0.016) | 0.333 (0.028) | 0.325 (0.023) | meets |
| 6 | beading: autocorrelation at 2 px | -0.198 (0.016) | -0.202 (0.016) | -0.190 (0.011) | -0.203 (0.010) | -0.208 (0.016) | -0.204 (0.014) | meets |
| 7 | SD of the mean brightness between lines (W) | 0.127 (0.011) | 0.117 (0.011) | 0.143 (0.008) | 0.153 (0.008) | 0.145 (0.012) | 0.166 (0.012) | misses |
| 7 | SD along a line, slow, above the leak (W) | 0.000 (0.009) | 0.000 (0.004) | 0.000 (0.011) | 0.000 (0.014) | 0.000 (0.000) | 0.000 (0.000) | meets |
| 7 | mean brightness of a strand: 10th percentile over median | 0.768 (0.028) | 0.786 (0.040) | 0.775 (0.032) | 0.724 (0.034) | 0.786 (0.033) | 0.780 (0.042) | meets |
| 7 | mean brightness of a strand: 90th percentile over median | 1.538 (0.099) | 1.288 (0.056) | 1.502 (0.069) | 1.543 (0.069) | 1.616 (0.209) | 1.911 (0.115) | misses |
| 8 | floor level (W) | 0.178 (0.014) | 0.227 (0.038) | 0.181 (0.026) | 0.171 (0.020) | 0.150 (0.015) | 0.145 (0.014) | misses |
| 8 | grain of the floor (W) | 0.055 (0.003) | 0.070 (0.010) | 0.056 (0.002) | 0.056 (0.002) | 0.056 (0.003) | 0.052 (0.003) | meets |
| 8 | share of black pixels | 0.011 (0.004) | 0.010 (0.061) | 0.012 (0.003) | 0.013 (0.003) | 0.016 (0.003) | 0.016 (0.003) | near |
| 8 | specks per mm2 at 0.4 W | 138 (22) | 65 (25) | 80 (11) | 118 (16) | 145 (20) | 144 (25) | meets |
| 9 | tracer (0.25 W): free ends per mm | 10.39 (2.15) | 5.45 (3.61) | 4.65 (1.22) | 9.92 (1.82) | 14.25 (2.66) | 14.79 (2.11) | misses |
| 9 | tracer: share of the length in links | 0.589 (0.060) | 0.779 (0.098) | 0.793 (0.033) | 0.654 (0.049) | 0.461 (0.075) | 0.460 (0.048) | misses |
| 9 | tracer: length (mm/mm2) | 20.5 (1.3) | 24.4 (1.7) | 23.1 (1.4) | 20.6 (1.5) | 18.7 (1.6) | 18.5 (1.3) | near |
| 12 | alignment between strands, 300 um blocks, 0.3 W | 0.094 (0.128) | 0.133 (0.092) | -0.072 (0.084) | -0.077 (0.077) | -0.063 (0.097) | 0.058 (0.101) | meets |
| 12 | closed cell at 0.3 W: diameter (um) | 41.0 (3.4) | 38.1 (2.1) | 43.0 (4.3) | 44.2 (2.8) | 38.1 (2.3) | 36.6 (3.7) | near |
| - | judge: capillary ridges over V | - | - | 0.544 (0.017) | 0.540 (0.014) | 0.480 (0.012) | 0.471 (0.015) | - |
| - | judge: beading of ridges, CV | - | - | 0.137 (0.005) | 0.149 (0.005) | 0.166 (0.006) | 0.163 (0.006) | - |
| - | judge: grain of wide vessels, CV | - | - | 0.068 (0.010) | 0.056 (0.010) | 0.063 (0.011) | 0.064 (0.017) | - |
| - | judge: skeleton (mm/mm2) | - | - | 21.5 (2.7) | 17.3 (2.0) | 13.3 (2.0) | 11.4 (1.4) | - |
| - | judge: median grey over V | - | - | 0.289 (0.033) | 0.257 (0.026) | 0.220 (0.022) | 0.207 (0.019) | - |

### triton_3mm, deep

| target | quantity | real: OCTAGON (n 36) | A0 (n 12) | VLB (n 12) | D20_VLB (n 12) | FD15_VLB (n 12) | FD15_VLB against OCTAGON |
|---|---|---|---|---|---|---|---|
| 1 | cut that leaves 15 mm/mm2 of line (W) | 0.458 (0.041) | 0.533 (0.020) | 0.479 (0.022) | 0.480 (0.020) | 0.479 (0.021) | meets |
| 1 | length of line at 0.2 W (mm/mm2) | 26.1 (1.2) | 26.9 (1.1) | 25.9 (1.0) | 25.8 (1.2) | 25.8 (1.1) | meets |
| 1 | length of line at 0.3 W | 22.6 (2.0) | 26.3 (1.5) | 23.7 (1.4) | 23.6 (1.4) | 23.6 (1.4) | meets |
| 1 | length of line at 0.4 W | 17.7 (2.1) | 23.5 (1.7) | 19.5 (1.4) | 19.5 (1.3) | 19.5 (1.4) | meets |
| 1 | length of line at 0.5 W | 13.2 (1.9) | 17.1 (1.3) | 13.9 (1.0) | 13.9 (1.0) | 13.8 (1.0) | meets |
| 2 | closed share, the rater's rule (enlarged twice, 0.4 W) | 0.192 (0.090) | 0.754 (0.029) | 0.514 (0.167) | 0.508 (0.163) | 0.537 (0.164) | misses |
| 2 | closed share at the rater's cut with the brightness of the lines matched | 0.209 (0.036) | 0.594 (0.055) | 0.321 (0.063) | 0.334 (0.065) | 0.336 (0.070) | misses |
| 3 | free ends per mm at the cut that leaves 15 mm/mm2 | 26.2 (2.5) | 25.0 (3.8) | 23.8 (3.2) | 23.5 (3.1) | 23.7 (3.1) | meets |
| 3 | free ends per mm at the cut that leaves 10 mm/mm2 | 47.8 (3.6) | 45.8 (5.0) | 45.7 (4.8) | 45.3 (4.6) | 45.3 (4.6) | meets |
| 3 | free ends per mm at 0.4 W | 18.5 (6.5) | 5.9 (1.3) | 12.0 (1.9) | 12.1 (1.8) | 12.3 (1.8) | meets |
| 4 | closed share at the cut that leaves 15 mm/mm2 | 0.065 (0.037) | 0.260 (0.047) | 0.083 (0.029) | 0.076 (0.026) | 0.084 (0.028) | meets |
| 4 | the same after a 3 x 3 closing | 0.427 (0.051) | 0.507 (0.037) | 0.529 (0.059) | 0.555 (0.075) | 0.550 (0.061) | misses |
| 5 | length in links at 14 mm/mm2 | 0.205 (0.039) | - | 0.269 (0.058) | 0.281 (0.055) | 0.285 (0.051) | misses |
| 5 | length in spurs at 14 mm/mm2 | 0.370 (0.026) | - | 0.436 (0.029) | 0.437 (0.031) | 0.430 (0.028) | misses |
| 5 | length in islands at 14 mm/mm2 | 0.416 (0.037) | - | 0.279 (0.060) | 0.286 (0.060) | 0.286 (0.056) | misses |
| 5 | largest piece, share of length, at 15 mm/mm2 | 0.078 (0.053) | 0.093 (0.036) | 0.049 (0.023) | 0.049 (0.035) | 0.044 (0.028) | meets |
| 5 | brightness in a gap over the runs beside it, at 14 mm/mm2 | 0.622 (0.017) | - | 0.650 (0.018) | 0.656 (0.017) | 0.648 (0.017) | near |
| 6 | beading: SD over the mean brightness | 0.210 (0.015) | 0.168 (0.005) | 0.197 (0.005) | 0.196 (0.005) | 0.196 (0.005) | meets |
| 6 | beading: autocorrelation at 1 px | 0.281 (0.019) | 0.336 (0.017) | 0.351 (0.016) | 0.347 (0.012) | 0.344 (0.016) | misses |
| 6 | beading: autocorrelation at 2 px | -0.209 (0.013) | -0.204 (0.012) | -0.210 (0.015) | -0.208 (0.012) | -0.204 (0.011) | meets |
| 7 | SD of the mean brightness between lines (W) | 0.104 (0.010) | 0.076 (0.009) | 0.086 (0.009) | 0.085 (0.010) | 0.086 (0.011) | near |
| 7 | SD along a line, slow, above the leak (W) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | meets |
| 7 | mean brightness of a strand: 10th percentile over median | 0.758 (0.041) | 0.854 (0.025) | 0.820 (0.022) | 0.828 (0.027) | 0.831 (0.030) | near |
| 7 | mean brightness of a strand: 90th percentile over median | 1.215 (0.050) | 1.162 (0.027) | 1.184 (0.034) | 1.199 (0.033) | 1.183 (0.037) | meets |
| 8 | floor level (W) | 0.241 (0.019) | 0.229 (0.022) | 0.208 (0.017) | 0.202 (0.017) | 0.205 (0.017) | near |
| 8 | grain of the floor (W) | 0.061 (0.005) | 0.053 (0.004) | 0.053 (0.003) | 0.052 (0.003) | 0.053 (0.003) | near |
| 8 | share of black pixels | 0.000 (0.000) | 0.003 (0.001) | 0.004 (0.001) | 0.004 (0.001) | 0.004 (0.001) | misses |
| 8 | specks per mm2 at 0.4 W | 96 (37) | 7 (8) | 34 (11) | 35 (10) | 34 (11) | near |
| 9 | tracer (0.25 W): free ends per mm | 6.07 (2.44) | 1.83 (0.42) | 3.68 (0.90) | 3.62 (0.81) | 3.58 (0.89) | near |
| 9 | tracer: share of the length in links | 0.768 (0.075) | 0.918 (0.014) | 0.842 (0.029) | 0.839 (0.028) | 0.841 (0.027) | meets |
| 9 | tracer: length (mm/mm2) | 24.7 (1.7) | 26.6 (1.3) | 25.1 (1.3) | 25.0 (1.3) | 25.0 (1.3) | meets |
| 12 | alignment between strands, 300 um blocks, 0.3 W | 0.115 (0.105) | -0.187 (0.038) | -0.174 (0.029) | -0.177 (0.031) | -0.170 (0.025) | misses |
| 12 | closed cell at 0.3 W: diameter (um) | 35.1 (2.3) | 40.9 (2.5) | 43.0 (2.4) | 43.0 (2.2) | 42.3 (2.3) | misses |
| - | judge: capillary ridges over V | - | 0.649 (0.012) | 0.618 (0.014) | 0.624 (0.012) | 0.617 (0.013) | - |
| - | judge: beading of ridges, CV | - | 0.147 (0.004) | 0.162 (0.005) | 0.163 (0.004) | 0.163 (0.005) | - |
| - | judge: grain of wide vessels, CV | - | - | - | - | - | - |
| - | judge: skeleton (mm/mm2) | - | 28.2 (2.3) | 23.3 (2.1) | 23.4 (2.1) | 23.4 (2.2) | - |
| - | judge: median grey over V | - | 0.347 (0.030) | 0.290 (0.023) | 0.291 (0.023) | 0.294 (0.023) | - |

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
   acquisition per network; two devices (PLEX Elite on one eye and one seed only), no 6 mm preset; saturated flow, no motion; the probes leave segments out of
   the drawing and are no designs (a wide vessel then ends where its thin continuation was taken); the
   hand tracings have one depth and one capillary lumen; the CV of a look rests on an assumed number of
   independent bands; the judgement of sheets by eye is that of an AI vision model. Nothing here was seen
   by a blind panel. The thin-twigs counts and the reading's numbers are colleagues' work, used as they
   report them.

## 11. Sheets

All under `sheets/` (made by `code/sheets2.py 6001 VLB D20_VLB FD15_VLB`; pictures of eye 6001; one acquisition
each; no ROSE picture is read or drawn; real pictures: OCTAGON, one healthy eye, and two Giarratano regions of
the development part). The sheets of 14:19 with four columns are kept under `work/sheets_before_1527/`.

| File | What it shows |
|---|---|
| `triton_lobules_6001.png`, `triton_sprouts_6001.png`, `triton_units_6001.png` | Triton geometry, 1.9 mm of the field, superficial row and deep row. Columns: a real OCTAGON scan; the chain as specified (A0); the instrument changed (VLB); VLB on the slab without its drawn vessels under 20 um (probe); VLB on the slab without the bed of the nerve fibre layer and without its drawn vessels under 15 um (the closest probe, (25)) |
| `angiovue_lobules_6001.png`, `angiovue_sprouts_6001.png`, `angiovue_units_6001.png` | AngioVue geometry, regions of 0.9 mm beside the fovea, the same columns: two superficial rows with a real Giarratano region each, one deep row (renderings only: there is no open real deep slab of this device on disk) |
| `tracings_triton_<design>_6001.png`, `tracings_angiovue_<design>_6001.png` | the same pictures drawn by the common tracer (the colleague's `tracer.py`: centre lines at 0.25 of the white level, nothing removed), free ends in red |

What an AI vision model sees on them (the writer's own look at the Triton sheet of lobules at 15:27 and at
the sheets of 14:19; no panel). Superficial, Triton: A0 is a mesh of smooth wires of every calibre; VLB is
the same mesh, grainier; the two probes show a few wide vessels over a dotted bed whose capillaries are
chains of dots, as the real scan does, and the probe at 15 um keeps more of the middle-sized vessels than
the one at 20 um. Things that remain off in the probes: their wide vessels end where a thin continuation
was taken (that is the probe, not a model of an eye); the wide vessels of the real scan are fewer, thicker,
brighter against their bed and taper into side branches that can be followed; the real avascular zone is
smaller and the real bed shows rows beside it. Deep: every rendered column is a crisp bright net of closed
polygons, a little more broken with the instrument changed; the real deep slab is dimmer, dotted and lumpy
on a brighter floor, with clusters. The deep slab is where the pictures still differ at a glance. Superficial,
AngioVue regions beside the fovea (the sheet of lobules, looked at at 15:28): the lines of the two real
regions are broad and lumpy, two to three pixels wide, with thick bright wide vessels; every rendered
column has thin sharp lines, and the arcs that the design draws round the fovea show as arcs. The probes
thin the wires out and leave a dotted bed, but the texture of this export (its interpolation and its
brightness: the colleague's finding on the display of the Giarratano regions) is not that of the preset;
that was not measured here. Looks at
the size of pixels that led to experiments are under `work/` (`look_pixels_*.png`, `look_cut_*.png`): they
are working pictures, not sheets.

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

## 13. For the renderer: what to do exactly (`octa/round2/judging/render/octa_render.py`)

The coordinator's note of 12:28 asks for this as the end of the report. Everything here was run ((26));
paths without a root are under this part.

### 13.1 Apply the patch (I1 and I2)

In the renderer's folder: `patch octa_render.py < .../continuity/model/code/render_vl/octa_render_vl.patch`,
or take the patched copy `code/render_vl/octa_render.py`. The patch was made against the snapshot
`octa/round3/render_v1/octa_render.py`, which had the same bytes as the renderer's own file at 14:38 UTC;
`code/render_vl/make_patch.py` makes it again and stops if the file has changed where it patches. 77 lines
added, 13 removed. What it does, in the order of the file (line numbers of the snapshot):

| where | what |
|---|---|
| line 55 | `from scipy.special import gamma as gamma_fn` |
| `Device`, line 116 | new field `speckle_pairs: int = 0`; 0 keeps the log-normal look, so the experiment mode (E3, E6) and any device that does not set it are as before |
| `DEVICES`, lines 161, 171, 181 | `speckle_cv=0.60, speckle_pairs=1` (`angiovue_3mm`); `speckle_cv=0.35, speckle_pairs=3` (`triton_3mm` and `plex_3mm`) |
| before `looks_gain`, line 205 | `weibull_shape`, `LookLaw` (copies of lines 97 to 128 of `code/chainm.py`) and `look_law(cv, pairs)`, which keeps one table per (cv, pairs) |
| `looks_gain`, `plateau_gain`, lines 205 to 229 | a third argument `pairs=0`; from 1 on the expected largest of n looks is that of the law (`LookLaw.gain`; for an array of looks a table in eighths of a look, as before) |
| `_occupancy`, line 530 | `per_um = np.maximum(1.0 / DZ_UM, 1.0 / np.maximum(2.0 * h, 1e-9))` in place of the sum of the two terms (I1) |
| `_looks_speckle`, lines 882 to 905 | with `speckle_pairs` from 1 on: `xi[seen] = look_law(cv, pairs).quantile(N(z)[seen] ** (1 / n[seen]))`; the normals, their correlation along the fast axis and the streams are untouched (what `chainm.project_law`, lines 131 to 153, does) |
| `_expected`, line 954; `render`, lines 988 and 993 | pass `dev.speckle_pairs`; `render(dev=...)` refuses another `speckle_pairs` than the scene's |

Nothing else changes: the scene, the flow response, the floor, the tails and their removal, the display,
the definitions of the labels.

### 13.2 Call it without the stand-in loss

```python
scene = R.build_scene(R.load_network(PREFIX), DEVICE, loss_number=0)
shot = R.render(scene, seed=SEED, form="all")        # shot.images["superficial" | "deep" | "all"]
labels = R.labels(scene, shot)
```

The form "loss" and the numbers 0.6525 (AngioVue) and 0.2859 (Triton) go: no experiment of this part needs
a capillary to be lost, and with the patch the form "all" is the picture. No weight per segment is handed
over: the evidence carries no mechanism of that kind (section 6).

### 13.3 Parameters per device, start values

| | `angiovue_3mm` | `triton_3mm` | `plex_3mm` |
|---|---|---|---|
| `speckle_pairs` (new): pairs of repeats behind one look | 1 | 3 | 3 |
| `speckle_cv` | 0.60 (was 0.45) | 0.35 (was 0.30) | 0.35 (was 0.30) |
| looks of a lumen | one per 5 um of height and at least one (1.3 for 6.5 um; was 2.3) | the same | the same |
| `overlap_b`, `looks_max`, `speckle_corr`, `smooth_px`, `volumes` | 0.32, 8, 0.15, 0.5, 2: unchanged | 0.50, 8, 0.15, 0.55, 1: unchanged | 0.55, 8, 0.5, 0.58, 1: unchanged |
| `loss_number` | 0 (was 0.6525) | 0 (was 0.2859) | 0 |
| the unit V (plateau gain; follows from the two above) | 1.960 signal units (was 1.741) | 1.536 (was 1.479) | 1.536 (was 1.479) |
| `white` | 1.243 V kept for now; fit again last | per picture, as before | 0.8546 V kept; fit again last |
| `noise_inner`, `noise_outer` (in V) | kept; the grain of the floor in the ring is then 0.034 W against 0.042: fit on the ring (I4) | kept (0.053 against 0.055 W) | kept |
| trains (I3) | off (not in the patch) | off | off |

To run again after the patch: the renderer's `calibrate.py` (white and floor, on the statistics that its
`LOG.md` names, with the loss at 0) and `test_render.py` (its expectations of the gain and of the looks of
a capillary change with the patch; this part did not run it). For `plex_3mm` the patch was run on one network ((27)): with its own display the renderer then has the real rater's share in both slabs (0.004 and 0.009 against 0.002 and 0.001; 0.05 before) and a beading of 0.219 against 0.204 in the superficial slab, so the CV of its look is to be fitted between 0.30 and 0.35.

### 13.4 Cost per picture

Scene: 24 to 37 s, as before. One acquisition (three slabs): 5 to 6 s on the AngioVue (two volumes) and 2
to 3 s on Triton, where it took 2 s and 1 to 2 s; 1.3 s of that once per process and device for the table
of the law (16 MB). Labels: 1 s. No other memory.

### 13.5 Which targets of real pictures it then meets and misses

On the networks as delivered. The patched renderer was measured on lobules and sprouts of eye 6001 ((26):
it equals the chain VL of this part row by row); the twelve networks were measured with the chain of this
part with trains (VLB, section 5), which differs from the patch only by the trains, a small term in the
superficial slab. Real: ROSE-1 (AngioVue) and OCTAGON (Triton).

| | quantity | patched renderer, eye 6001 (A / T) | twelve networks, VLB (A / T) | real (A / T) |
|---|---|---|---|---|
| meets (within one SD between real eyes on the twelve) | brightness of the lines: cut that leaves 15 mm/mm2 (W) | 0.374 / 0.391 | 0.341 / 0.362 | 0.326 / 0.341 |
| | length of line at 0.2, 0.3, 0.4, 0.5 W (mm/mm2), AngioVue | - | 21.8, 17.1, 11.8, 7.6 | 21.3, 16.4, 11.6, 7.6 |
| | free ends per mm at 0.4 W, AngioVue | - | 28.7 | 29.7 |
| | judge: capillary ridges over V | 0.538 / 0.533 | 0.525 / 0.540 | 0.556 / 0.513 |
| | judge: median grey over V, AngioVue | - | 0.231 | 0.235 |
| | grain of the floor, Triton (W) | 0.053 | 0.056 | 0.055 |
| near | tracer: free ends per mm | 6.4 / 5.7 | 9.4 / 9.9 (with trains) | 10.1 / 10.4 |
| | beading | 0.176 / 0.153 | 0.184 / 0.164 | 0.197 / 0.181 |
| | judge: grain of wide vessels | 0.115 / 0.056 | 0.106 / 0.056 | 0.098 / 0.062 |
| | length of line at 0.4 and 0.5 W, Triton | - | 12.8, 8.2 | 11.4, 6.5 |
| misses: the network's part (N1, N2) | rater's closed share | 0.159 / 0.218 | 0.130 / 0.163 | 0.008 / 0.018 |
| | closed share at equal length (15 mm/mm2) | 0.290 / 0.301 | 0.284 / 0.290 | 0.089 / 0.158 |
| | links at 14 mm/mm2; largest piece at 15 mm/mm2 | 0.390 / 0.401; - | 0.430 / 0.420; 0.178 / 0.183 | 0.312 / 0.311; 0.110 / 0.096 |
| misses: the floor of the AngioVue in the ring (I4) | grain of the floor (W) | 0.034 | 0.028 | 0.042 |
| misses: the deep slab | rater's closed share | 0.702 / 0.746 | 0.454 / 0.514 (with trains) | 0.049 / 0.192 |
| | closed share at equal length | 0.070 / 0.154 | 0.075 / 0.083 (with trains) | 0.042 / 0.065 |
| | beading | 0.194 / 0.176 | 0.208 / 0.197 | 0.251 / 0.210 |
| | tracer: free ends per mm | 2.2 / 2.0 | 3.8 / 3.7 | 8.5 / 6.1 |
| | alignment between strands (superficial; deep) | - | -0.04 / -0.08; -0.19 / -0.17 | 0.19 / 0.09; 0.06 / 0.12 |

Before the patch the same renderer has (eye 6001, A / T): cut 0.441 / 0.424, rater's closed share 0.582 /
0.463, closed share at equal length 0.320 / 0.347, beading 0.155 / 0.145, tracer's free ends 2.5 / 3.7,
ridges over V 0.607 / 0.559.

On a slab with less in it (the closest probe of this part with trains: without the bed of the nerve
fibre layer and without the drawn vessels under 15 um, (25); twelve networks, A / T) both closed shares
meet the real values (0.008 / 0.011; 0.109 / 0.115) and the beading is near (0.205 / 0.189); the lines are
then a tenth too dim (0.287 / 0.306 W), the floor is low (0.108 / 0.145 W), the tracer finds 14 to 15 free
ends per mm, and the links (0.22 / 0.23 against 0.31) and the largest piece stay low.

### 13.6 Trains (I3), if their cost is accepted

Not in the patch. To port from `code/chainm.py`: `Scene.train_factors` (line 342), `Scene.moving` (line
313) and the lines of `Scene.signals` (line 379) that form the pairs, with `rbc.arcs` (`code/rbc.py`, line
277: which piece lies where on which vessel). They need the painted entries per segment (voxel, share of
lumen, segment and place along it, sorted by voxel: `chainm.Scene._paint_entries`, line 216), which the
renderer's `_occupancy` does not keep. Start values: spacing 20 um (SD 8), cell 9 um, 1.3 mm/s, single
file up to a lumen of 8 um and none from 12 um, 1 / 3 / 3 pairs, repeats 5.0 / 3.7 / 3.5 ms apart. Cost in
the code of this part: 23 to 26 s per acquisition against 10 to 11 s (AngioVue), 15 to 20 s against 5 to
7 s (Triton), and one uint8 array of cells x fine pixels per repeat (0.07 GB each). What they buy: in the
superficial slab 0.01 to 0.14 of the gaps and one free end per mm in the tracer's drawing; in the deep slab
the closed share at equal length on Triton (0.165 to 0.040 on eye 6001; real 0.065), a tenth of the rater's
number (0.71 to 0.59, 0.76 to 0.65) and one more free end per mm (2.3 to 3.1, 1.9 to 3.3).

### 13.7 What the renderer cannot mend

The network's part: N1 and N2 of section 8. Until the networks change, a picture of what a slab with less
in it looks like can be had as a form of the scene, for looking and measuring only (it is the probe of
(25), no design: a wide vessel ends where its thin continuation was taken, and its labels are those of
the probe):

```python
seg = net.segments
out = ((seg["role"] == 0) & (2000 * seg["radius"] < 15)) | ((seg["bed"] == 0) & (seg["role"] != 0))
scene = R.build_scene(net, DEVICE, weights={"probe": 1.0 - out.to_numpy(float)})
shot = R.render(scene, seed=SEED, form="probe")
```

(`role` 0: a drawn vessel of the trees; `bed` 0: the bed of the nerve fibre layer; the networks of the
designs carry both columns.) Run through the patched renderer on lobules and sprouts 6001
(`port_check.py ... vlprobe`; medians; real in brackets):

| superficial | AngioVue | Triton |
|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.313 (0.326) | 0.327 (0.341) |
| rater's closed share | 0.010 (0.008) | 0.013 (0.018) |
| closed share at 15 mm/mm2 | 0.111 (0.089) | 0.175 (0.158) |
| beading | 0.197 (0.197) | 0.171 (0.181) |
| tracer: free ends per mm | 10.8 (10.1) | 9.9 (10.4) |
| floor level; grain (W) | 0.132; 0.023 (0.141; 0.042) | 0.168; 0.046 (0.178; 0.055) |
| links at 14 mm/mm2; largest piece at 15 mm/mm2 | 0.225; 0.074 (0.312; 0.110) | 0.248; 0.055 (0.311; 0.096) |

All but the last two rows are within one SD between real eyes. `visible_superficial` then holds 0.71 to
0.76 of the centre lines (0.90 to 0.93 in the form "all"): the pieces left out are not visible, as the
definition has it. The scene costs what it cost; one acquisition 3 s.
