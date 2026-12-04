# Verification of the model part's answer: why a real capillary bed looks open and a rendered one closed

Part `verify` of the continuity work, 3 December 2026, 15:43 to 16:50 UTC. Everything of this part is under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/continuity/verify/`
(`code/`, `out/`, `sheets/`, `work/`, the running log `log.md`). This file is the report that the task asks
for under the name `report.md`; it is named `verify_answer.md` because the harness refuses a subagent's file of
the other name. What was verified: the answer `continuity/model/model_answer.md` with its code and result
files, on top of the colleague's measures (`continuity/real/`). Nothing of the other parts was changed. One
agent wrote this (an AI model); where a picture was judged by eye, that eye is an AI model's. No ROSE picture
was drawn or written anywhere; numbers measured on ROSE-1 are from its training folders only (Ma et al. 2021,
doi:10.5281/zenodo.12775880). No web request was made.

## 0. In brief

**Verdict.** The main line of the answer stands: the open look of a real bed needs the display of the export,
an instrument that breaks and dims a capillary more than the specified chain does, and a superficial slab that
holds less than the networks hold; no experiment shows capillaries that are lost. The two instrument changes
of the patch (I1 looks by height, I2 the law of a look) can be applied to the AngioVue and Triton presets as
start values of a fit. They should not be applied to PLEX Elite as they are, the table of the answer should
not be read as what a model that can be built achieves, and the patch and the text have to be mended first
as section 6 lists.

**What stands** (each checked with my own code or by running theirs):
- The measures return what is planted (gaps, beading, closed cells, noise), in my code and in the
  colleague's; real and rendered pictures go through the same steps; no test part was read.
- The rater's closed share of twenty pictures is the stored one to three digits. Free ends per mm agree to
  5 to 15 % (r 0.996 to 0.998). 52 cells of the closing table are what the result files hold.
- On an eye that the model part never rendered (6006) the patch moves 13 of 18 or 19 superficial quantities
  towards the real values on Triton and on the AngioVue and 12 to 14 of 17 deep ones; 0 to 3 move away.
- Nothing that the core chain had right (experiment E3) gets worse by more than one SD between real eyes on
  the networks as delivered.
- The patch applies to the renderer as it stands and is the delivered copy byte for byte. Cost: one
  acquisition 2.1 to 4.2 s against 0.7 to 1.6 s; scene and labels as before.
- Leaving out the bed of the nerve fibre layer and the drawn vessels under 15 um brings the closed shares
  of the unseen eye to the real values on Triton (0.011 against 0.018; 0.154 against 0.158).
- At equal distance between the wide vessels a rendered pair has the real unmatched share (reproduced).
- The law of one look has the form the answer gives on a real complex volume: with one pair of repeats and
  four bands the estimate of a flow voxel has a CV of 0.61 to 0.64 and the spread of the ratio of two
  estimates of the Weibull law, not of a log-normal one (2.6).

**What does not stand:**
1. On the device that was held out (PLEX Elite) the patch at its start values makes 10 of 17 superficial
   quantities worse. "The same pattern" is not what two networks of an unseen eye show.
2. The verdict column of the returned table is that of a probe that cannot be built and that spoils what
   E3 had fitted; its "instrument changed" rows are with red-cell trains, which the patch does not hold.
3. "No number of either is tuned to a picture": the log derives the CV of a look from pictures first. For
   the AngioVue the value then holds on real data (2.6); for Triton and PLEX Elite 0.35 follows from nothing
   those devices do (three pairs of four scans give 0.41 with four bands and 0.86 without a split spectrum).
4. A lone capillary is 22 % (AngioVue) and 13 % (Triton) dimmer against the plateau of a wide vessel after
   the patch. On the networks as delivered the extra vessels hide that; on a slab without them the capillary
   ridges are 2.0 to 2.5 SD too dim. The overlap constant is then a fitted number, which the answer says in
   one clause only.
5. "Not a loss of capillaries" and "flux by segment refuted" are not decided by these experiments; two
   acquisitions cannot tell a missing capillary from a moved one.
6. Shares of the gap in the rater's number are shares of a switch; only the shares at equal length of line
   say something.
7. Four numbers are wrong or taken uncorrected (section 5, faults 8 to 11).

## 1. The measures

### 1.1 Read

`real/code/cont_measures.py`, `tracer.py`, `pictures.py`, `run_measure.py`, the rater's rule
(`rater_logs/rater_2_log.md`, entry 8), `model/code/run_models.py`, `chainm.py`. The colleague's own tests run
here with the output in my folder: 58 of 58 (`out/colleague_test_cont_measures.json`). The stored results of
the model part's tests all pass (`test_rbc` 36, `test_looks` 10, `test_orient` 23, `test_nlf` 11,
`test_closed_parts` 6, `test_cross_dim` 4); `test_chainm.json` holds 25 checks, not the 32 the answer names.

### 1.2 Planted answers (`code/synth.py`, `code/test_vm.py`, `code/planted_noise.py`; `out/test_vm.json`, `out/planted_noise.json`)

My own measures (`code/vm.py`, written from the definitions in words; a second definition of lines by
threshold and thinning) and the colleague's on the same synthetic pictures. 71 of 73 checks pass; the two
that fail are a finding (noise, below).

| planted | answer | colleague's code | mine |
|---|---|---|---|
| closed net (meshes of 80 um): closed share at 0.4 W | 0.78 (pixels inside the net over all dark pixels) | equal to 0.003 | equal to 0.003 |
| the same by the rater's rule (enlarged twice) | the same | within 0.02 | within 0.02 (Pillow cubic and spline) |
| one pixel taken out of every wall | 0 | 0.000 | 0.000 |
| one-pixel gaps with probability 0.002 to 0.04 per wall pixel | 0.782 to 0.735, from the graph of the cells, no pixel labelling | within 0.01 | within 0.01 |
| the same at 0.08 | 0.283 | 0.262 | 0.262 |
| 38 gaps of 1, 2, 3, 4, 6 px in a coarse net (200 um): free ends | 76 | 76, 76 to 77, 76 to 77, 76 to 80, 76 to 80 | 76 each at 0.4 W |
| length of line there | 70.7 to 72.4 mm | within 1 % | within 1 % |
| closed net: free ends | 0 | 0.00 per mm | 0 |
| beading 0.1, 0.2, 0.3 of the signal, white along the line | 0.063, 0.126, 0.189 after the half-pixel smoothing and the running mean | 0.061, 0.118, 0.177 | 0.060, 0.119, 0.177 |
| floor noise of SD 0.03, 0.05 W | - | grain reads 0.025, 0.037 W | - |

Limits that the planted pictures show (the same on real and rendered pictures, but they decide what a number
means):
- **In a bed of real mesh size the free ends count dips of one to three pixels and are blind to a missing
  wall.** The same gaps in a net of 80 um meshes (8.5 px): of 140 planted ends the colleague's code counts
  112 (1 px), 84 (2 px), 53 (3 px), 32 (4 px), 7 (6 px); mine 122, 93, 78, 42, 17. What is left of a wall
  beside a long gap is a stub of a pixel or two and is taken off as a twig, by rule.
- **Noise breaks crests where the picture does not dip.** With a floor noise of 0.05 W on the coarse net the
  colleague's code counts 93 free ends at 0.4 W where 76 are planted (+22 %), mine 143, the threshold
  definition 76. A real grain of 0.042 to 0.055 W is a white noise of about 0.056 to 0.073 W, so free ends at
  a cut are a fifth or more too many where the floor is as grainy as a real one; the AngioVue renderings have
  a floor that is too clean (grain 0.025 to 0.031 W against 0.042), so part of what is left between real and
  rendered free ends there is this.
- **The tracer's number is not made by floor noise** (closed net under a floor of 0.14 to 0.18 W with noise
  of 0.04 to 0.073 W: 0.2 to 0.8 free ends per mm; real pictures 10). But 32 to 60 % of the tracer's free
  ends of a real picture are the two ends of a piece of up to four pixels (A0 16 to 34 %, VLB 32 to 47 %;
  `out/repro_table.md`): the number is half a count of specks.
- **The rater's number is a switch.** One net, lines at 0.55 W, beading planted 0.15 / 0.20 / 0.25 / 0.30:
  0.78 / 0.67 / 0.15 / 0.015. Lines at 0.50 W: 0.47 / 0.03 / 0.002 / 0. Lines at 0.45 W under a floor noise of
  0.04 W: 0.026 (0.81 without the noise). A step of 0.05 W in the level of the lines or of 0.05 in their
  beading throws it. This is the colleague's finding from the other side; it also means that a "share of the
  gap" in this number says which change was made first.
- A smooth line turned against the pixel grid by 10 to 45 degrees reads a beading of 0.02 to 0.04 in both
  codes (sampling).

### 1.3 The same steps for real and rendered pictures

Real exports are on their native grids (OCTAGON 320, ROSE-1 304, AROMA 300, Cardiff 320 px; no resampling in
`realdata.read_grey`, colour files turned to grey once); the renderings have the same pixel counts. White is
the 99th percentile of each picture on both sides, the cuts are the same, the ring comes from the same rule
on the superficial picture, the slab icon of AngioVue exports is masked on both sides, the rater's rule
enlarges both with the same cubic kernel. No asymmetry found.

### 1.4 Test parts

No key of a ROSE-1 test folder is in any result file of the real or the model part; Giarratano keys are 1 to
30 everywhere (the tracer's cut was searched on 1 to 21); no OCTA-500. One leak of numbers: the "judge's
reference" quoted for the AngioVue (ridges over V 0.556, grain of wide vessels 0.098, skeleton 13.8, median
grey 0.235) are medians over all 39 ROSE-1 scans of the judge's file, nine of them test folders (the
coordinator's note of 08:10 names this leak). Over the 30 training scans of the same file: 0.563, 0.099, 14.0,
0.239 (`code/e3_regress.py`). No verdict changes.

## 2. Reproduction with my own code

### 2.1 Ten real and ten rendered pictures (`code/repro.py`, `out/repro_table.md`)

Five OCTAGON eyes, five ROSE-1 training scans (numbers only), ten of the model part's pictures (A0, VLB,
FD15_VLB). Medians, mine / stored:

| group (n) | rater's closed share | closed share at the cut that leaves 15 mm/mm2 | free ends per mm at 0.4 W (mine / stored / by threshold and thinning) | tracer's free ends per mm |
|---|---|---|---|---|
| real OCTAGON (5) | 0.017 / 0.017 | 0.138 / 0.173 | 38.0 / 36.7 / 31.5 | 13.2 / 11.8 |
| real ROSE-1 training (5) | 0.006 / 0.006 | 0.054 / 0.117 | 30.4 / 28.9 / 25.6 | 11.8 / 10.7 |
| A0, Triton (2) | 0.382 / 0.382 | 0.289 / 0.351 | 24.4 / 22.3 / 16.0 | 5.6 / 4.8 |
| VLB, Triton (2) | 0.173 / 0.173 | 0.231 / 0.263 | 28.9 / 27.5 / 22.1 | 10.5 / 9.7 |
| closest probe, Triton (1) | 0.012 / 0.012 | 0.054 / 0.142 | 38.5 / 37.8 / 32.1 | 13.9 / 12.2 |
| A0, AngioVue (2) | 0.495 / 0.495 | 0.328 / 0.382 | 19.0 / 17.0 / 11.5 | 3.2 / 2.7 |
| VLB, AngioVue (2) | 0.133 / 0.133 | 0.235 / 0.272 | 28.8 / 27.3 / 22.5 | 9.4 / 7.9 |
| closest probe, AngioVue (1) | 0.012 / 0.012 | 0.051 / 0.079 | 45.6 / 44.6 / 39.9 | 13.6 / 12.0 |

The rater's share agrees on all twenty to three digits (largest difference 0.000; with 8-neighbour ground it
is about half, with the same order). Cut that leaves 15 mm/mm2: mine 3 % higher, r 0.999. Free ends at 0.4
W: mine 5 % higher, r 0.998. Tracer: mine 15 % higher, r 0.996. The order real > VLB > A0 and probe >= real
holds in every column and under the second definition of a line.

The closed share at equal length is the one number that answers to small things: mine is 0.70 of the stored
one at the median because my cut is 3 % higher on a curve that falls steeply. Computed on every picture at
the stored cut itself (`code/equal_length_direct.py`; 36 OCTAGON, 30 ROSE-1 training, twelve networks of four
variants) it is, direct / tabulated: OCTAGON 0.157 / 0.158, ROSE-1 0.076 / 0.089, A0 0.361 and 0.407 / 0.364 and
0.403, VLB 0.281 and 0.302 / 0.290 and 0.284, closest probe 0.091 and 0.106 / 0.115 and 0.109. The superficial
rows stand. **Deep A0 is 0.163 and 0.151, not the tabulated 0.260 and 0.276** (the curve is read by a straight
line between 0.5 and 0.6 W); VLB 0.068 and 0.059 against 0.083 and 0.075, real 0.059 and 0.037 against 0.065
and 0.042. The share of the deep gap that the instrument closes stays 0.8 to 0.9.

### 2.2 The closing table (`code/table_check.py`)

52 cells of section 5 of the answer (A0, VLB, D20_VLB, FD15_VLB; six quantities; both devices and slabs)
recomputed from `model/out/models__<device>.jsonl` with my own lines: every one agrees to the printed digit,
twelve networks each.

### 2.3 Two acquisitions of one eye (`code/reg.py`, `code/test_reg.py`, `code/pairs_v.py`, `code/row_jitter.py`)

My registration (shift, affine and quadratic field from block correlations; a local refinement) finds a
planted shift, rotation and scale to 0.02 to 0.03 px; after a planted smooth warp of RMS 1 px it leaves 0.88
px of true error and its block residual says so (median 0.63, p90 1.24); nothing displaced: 0.04 px.

| pair | block residual after the quadratic field: median; p90 (px) | wide centre lines apart (um) | line of A at 0.4 W with no line of B at 0.25 W within 15 um | the same after local refinement | bands of 4 rows displaced along the row: robust SD (px); share over 1 px |
|---|---|---|---|---|---|
| Cardiff 1 (two sessions) | 0.92; 3.33 | 12.1 | 0.248 | 0.219 | 1.08; 0.43 |
| Cardiff 2 | 0.64; 1.09 | 7.6 | 0.114 | 0.109 | 0.64; 0.12 |
| Cardiff 3 | 0.32; 1.19 | 6.0 | 0.094 | 0.079 | 0.24; 0.015 |
| rendered A0 / VLB, nothing displaced | 0.04; 0.08 | 2.8 | 0.017 / 0.030 | 0.017 / 0.030 | 0.03 to 0.04; 0 |
| rendered, the model part's warp (1 px per axis) | 0.77 to 0.82; 1.43 | 7.1 to 7.5 | 0.093 / 0.118 | 0.047 / 0.062 | - |
| rendered, that warp at 1.5 px | 1.25; 2.26 | 9.5 to 9.9 | 0.187 / 0.203 | 0.102 / 0.118 | - |

- The model answer's number is reproduced: at equal distance between the wide vessels a rendered pair has
  the real unmatched share (7.6 um: 0.114 real, 0.093 to 0.118 rendered).
- The error is not a smooth warp. Single scan lines are displaced: bands of four rows by 0.24 to 1.08 px
  along the row, bands of columns along the column by 0.10 to 0.24 px, rendered pairs by 0.03 to 0.04 px either
  way. A local refinement halves the unmatched share of the warped rendered pairs and leaves that of the real
  pairs.
- In the pair that is nearly free of it (Cardiff 3) 7.9 % stays unmatched where the model's two seeds have
  1.7 % (A0) and 3.0 % (VLB). One pair; it points the same way as the published variation between frames.
- Stretches of 60 um and more: 4.0 %, 1.2 %, 0.9 % of their length is "missing as a whole" as B lies and none
  after the best of 25 places within 19 um, but by that search another tissue (B moved by 150 um) is found in
  99 to 100 % of the cases too.
- Looked at (`sheets/pairs_cardiff_1.png`): session A of pair 1 is a grainy scan; the "lines" that B lacks
  are crests of noise beside smooth capillaries of B.

**Is the registration good enough to say that a capillary is missing rather than moved? No.** After a smooth
registration scan lines are still off by 0.2 to 1.1 px, a tenth of the blocks by 1.1 to 3.3 px against a reach
of 1.6 px; the search that takes this out makes the test blind in a bed this dense; and a noisy session
supplies lines that are none. The pairs say, weakly, that real acquisitions differ more than the model's two.
They say nothing about single capillaries, in either direction.

### 2.4 The effect of the best model on an unseen eye (`code/holdout.py`, `code/holdout_table.py`, `out/holdout_table.md`)

Eye 6006, lobules and sprouts, never rendered by the model part. The renderer as it is and with the patch,
form "all" without the stand-in loss, one acquisition. Each quantity is counted "better" if its distance to
the real median falls by more than a quarter of an SD between real eyes. No sum is made; the counts say how
many rows moved which way.

| device, slab | better | same | worse (which) |
|---|---|---|---|
| Triton, superficial | 13 | 5 | 1 (grain of wide vessels 0.072 -> 0.081; real 0.062) |
| Triton, deep | 12 | 3 | 2 (floor level, grain of the floor) |
| AngioVue, superficial | 13 | 2 | 3 (grain of the floor, alignment, width of ridges 20.3 -> 20.0 um; real 20.9) |
| AngioVue, deep | 14 | 3 | 0 |
| PLEX Elite, superficial (held-out device) | 5 | 2 | 10 |
| PLEX Elite, deep | 10 | 2 | 5 |

Superficial slab, lobules and sprouts 6006 (real median, SD between real eyes):

| quantity | Triton: as it is -> patched (real) | AngioVue (real) | PLEX Elite (real) |
|---|---|---|---|
| cut that leaves 15 mm/mm2 (W) | 0.406, 0.409 -> 0.371, 0.375 (0.341, 0.025) | 0.423, 0.425 -> 0.354, 0.366 (0.326, 0.042) | 0.313, 0.310 -> 0.281, 0.279 (0.302, 0.026) |
| rater's closed share | 0.368, 0.346 -> 0.149, 0.157 (0.018) | 0.497, 0.474 -> 0.108, 0.127 (0.008) | 0.037, 0.042 -> 0.013, 0.022 (0.002) |
| closed share at the cut for 15 mm/mm2 | 0.348, 0.325 -> 0.295, 0.289 (0.158) | 0.377, 0.327 -> 0.318, 0.298 (0.089) | 0.370, 0.265 -> 0.266, 0.275 (0.089) |
| tracer's free ends per mm | 3.3, 4.2 -> 5.9, 7.0 (10.4, 2.2) | 1.9, 3.0 -> 6.0, 7.0 (10.1, 4.4) | 12.3, 13.3 -> 16.1, 18.0 (13.8, 3.0) |
| judge: capillary ridges over V | 0.548, 0.538 -> 0.521, 0.513 (0.513) | 0.588, 0.590 -> 0.525, 0.532 (0.563) | 0.500, 0.506 -> 0.471, 0.483 (0.514, 0.037) |
| judge: beading of ridges | 0.137, 0.137 -> 0.146, 0.150 (0.159) | 0.159, 0.153 -> 0.183, 0.170 (0.176) | 0.180, 0.183 -> 0.191, 0.186 (0.171, 0.007) |
| judge: median grey over V | 0.291, 0.322 -> 0.270, 0.293 (0.262) | 0.305, 0.364 -> 0.250, 0.287 (0.239) | 0.189, 0.211 -> 0.155, 0.179 (0.205, 0.028) |
| judge: skeleton (mm/mm2) | 22.7, 24.3 -> 19.0, 19.8 (15.7) | 24.5, 27.7 -> 18.4, 20.1 (14.0) | 12.8, 12.4 -> 10.2, 10.0 (12.0, 2.0) |

On the two devices it was made on, the patch does on an unseen eye what the answer says. On PLEX Elite the
renderer was already right in the brightness, the amount of line, the beading and the tracer's drawing; the
patch at its start values takes all of them past the real value and improves the closed shares only.

The probe of section 13.7 of the answer on lobules 6006 (patched renderer): Triton rater's share 0.011 (0.018),
closed share at 15 mm/mm2 0.154 (0.158), tracer 9.0 (10.4): at the real values; ridges over V 0.460 (0.513, SD
0.021), median grey 0.210 (0.262, SD 0.016), floor 0.141 W (0.178, SD 0.014): 2.5 to 3 SD low. AngioVue: rater
0.004, closed share 0.157 (0.089), ridges 0.453 (0.563, SD 0.050), width of ridges 18.5 um (20.9, SD 0.7).

Looked at (`sheets/holdout_triton_lobules_6006.png`, an AI model's eye): the patched picture is the same mesh
of smooth wires as before, grainier; the probe is a few wide vessels over a dotted bed, the nearest to the
real scan in texture and darker than it. The real scan carries a bright displaced scan line.

### 2.5 What the trains add (`code/build_holdout.py`, `code/holdout_trains.py`, `out/holdout_trains.jsonl`)

Lobules 6006 with the flow solved again inside this part (geometry equal to the stored tables), the model
part's own chain, one acquisition:

| | A0 | VL (the patch) | VLB (with trains) | closest probe | real |
|---|---|---|---|---|---|
| Triton superficial: tracer's free ends per mm | 3.8 | 6.1 | 8.7 | 13.6 | 10.4 |
| Triton superficial: closed share at 15 mm/mm2, direct | 0.341 | 0.304 | 0.244 | 0.069 | 0.157 (0.047) |
| Triton deep: rater's closed share | 0.854 | 0.795 | 0.469 | - | 0.192 |
| Triton deep: closed share at 15 mm/mm2, direct | 0.260 | 0.193 | 0.112 | - | 0.059 (0.038) |
| AngioVue superficial: tracer's free ends per mm | 2.5 | 6.1 | 7.7 | 12.2 | 10.1 |
| AngioVue deep: rater's closed share | 0.870 | 0.684 | 0.451 | - | 0.049 |
| one acquisition (s), Triton / AngioVue | 6 / 9 | 7 / 10 | 15 / 20 | 15 / 20 | |

The chain agrees with the patched renderer on this eye (VL: cut 0.367 against 0.371, tracer 6.1 against 5.9).
The rows of the answer's table that read "instrument changed" are VLB. The patch that is delivered is VL:
without the trains the tracer finds 6 to 7 free ends per mm, not 9 to 10, and the deep slab at a fixed share
of white stays at 0.7 to 0.8 on this network (0.54 to 0.79 with the patched renderer on the two networks of
2.4).

### 2.6 The law of one look against a real complex volume (`code/h5c.py`, `code/mgh_look.py`, `out/mgh_look.json`)

Asked by the coordinator's note of 16:02; beyond the task as written. The raw complex volume of a healthy fovea
of a custom swept-source system (figshare 30334420; no licence stated, the "MIT" first written here is the licence of the authors' code,
corrected 3 December; 240 positions x 4 repeats about 5 ms apart, 448
A-lines, 300 depth samples; read in pieces through the HDF5 library that PyTables brings, because neither h5py
nor PyTables reads its compound type). Not an AngioVue or a Triton: this tests the form of the law, not a
preset's number. Per voxel the amplitude-decorrelation estimate of the pairs (1,2) and (3,4), which share no
scan, with the full spectrum and with four bands cut from the transform along depth; repeats aligned in depth
by one sub-pixel shift per B-scan. A voxel is "flow" where the smoothed decorrelation is at least 0.15 in the
position before and in the position after (23 um away: other speckle, the same vessel where it runs across the
B-scans); its own estimates are not used to class it. 188,850 flow voxels in 80 positions; the same on 44 other
positions with a stricter signal threshold (15,599 voxels) in brackets.

| one pair of repeats, flow voxels | measured | log-normal of the same CV | the model part's law (Weibull) of the same CV | speckle Monte Carlo, pure flow |
|---|---|---|---|---|
| four bands: CV of one estimate | 0.61 (0.64) | - | - | 0.52 (0.60 with static power twice the moving) |
| four bands: log of the ratio of the two estimates of a voxel, SD | 1.08 (1.14) | 0.80 (0.83) | 1.08 (1.14) | 0.92 |
| its kurtosis | 3.92 (3.96) | 3.0 | 4.18 | 4.30 |
| share of the ratios beyond a factor 3 | 0.281 (0.304) | 0.168 (0.184) | 0.274 (0.295) | 0.204 |
| full spectrum: CV of one estimate | 1.27 (1.23) | - | - | 1.04 (1.20) |
| full spectrum: SD of the log ratio | 2.97 (2.89) | 1.39 | 2.29 | 2.87 |

The ratio of two estimates of one voxel does not depend on the level of the voxel, so it tests the form of the
law without knowing which voxel is a capillary. With four bands the real estimate of one pair has the CV that
the answer gives (0.60) and the form of its law (the Weibull law's log ratio to the second digit), not that of
a log-normal variate. So I2 holds in form on real complex data, for a device that takes one pair and splits
the spectrum in four.

Three pairs of four scans share scans: two pairs with a scan in common correlate with 0.27 within a voxel.
The CV of the mean of the three is then 0.41 with four bands (0.355 if they were independent; the answer's
0.35 takes them as independent) and 0.86 with the full spectrum. So the value for a device with four repeats
is 0.41 if it splits the spectrum in four and about twice that if it does not; what Triton and PLEX Elite do
between the voxel and the export is not known, and 0.35 is a start value without a derivation.

Limits: one eye, one volume, a research system; the "flow" class is a mix of lumen and wall voxels (mean
decorrelation 0.13 to 0.15 where pure flow gives 0.215); static voxels read 0.05 (bulk motion and noise are
not taken out beyond the shift in depth) and that floor is in the flow class too; the bands are four cosine
windows over an uneven spectrum. Not done: over how many micrometres of depth the decorrelation of a
capillary extends (the looks of I1), and the ratio of the variation between frames of capillaries to that of
large vessels (one volume only).

## 3. The answer

### 3.1 Does each share follow from an experiment that isolates it?

- The two-by-two of section 4 (chain as specified, instrument alone, network alone, both) isolates the two
  sides, and the closing table is what the files hold. The conclusion "both, and they are different things"
  follows.
- The shares in the rater's number (0.57 to 0.78 / 0.57 to 0.80 / 1.00) are shares of a switch (1.2): they add
  to more than one, and the brightness of the lines, on which the switch hangs, is to be fitted again (3.4).
  The shares to read are those at equal length of line: instrument 0.39 to 0.43 on eye 6001 with trains; on
  eye 6006 the patch alone closes 0.17 (AngioVue) and 0.25 (Triton) of that gap, with trains 0.53 (Triton).
- Within the instrument, the law of a look was not isolated at its own CV without the looks by height. At
  the specified CV the law makes the picture more closed (rater's share 0.68 against 0.57): what closes the
  gap in step "V" is the larger speckle (0.60 against 0.45), which the law's short upper end allows without
  too grainy wide vessels. That is a sound reason and it is not the one the summary gives ("far more low
  values").
- "Flux by segment refuted" rests on networks whose flow is twice as uneven as measured and on a test on
  real tracings that cannot see a link that no picture shows (and in which cross pieces are under 0.3 W in
  8.5 % of their pixels against 5.7 % for rows). With 2.3 above: not decided; bounded at a few per cent.
- "The capillary bed stays as dense as it is" (N3) rests on one thinned bed of 10 mm/mm2. Nothing between 10
  and 24 to 33 mm/mm2 was rendered.

### 3.2 Are the numbers from the literature the checked ones?

Against `reading_check/claims_checked.json` and the verified tables: Schmidt 2019 (-32 % end points, +14 %
mean branch at five frames; Q1-01), Yu 2023 (33 % and 16 %; Q1-16, with its conditions), spacing 19.5 to 20.5
um, SD 7.2 to 8.6, share 0.41 to 0.48 (Q3-15), Ding 2026 (SD over mean 0.65; 8 of 439 tubes, corrected to
"preliminary", which the answer keeps as a lower bound; Q4-01, Q4-02), the logit law of Ding 2025 with 0.088
and 1.47 and the rat constant 0.964 (target N1 of the flow reading), Jia 2017 (17.9 um; 0, 4, 9, 12 % in the
inner ring; Q5-08, Q5-09), repeats 2 / 4 / 4: all as checked. Three things are not:
- Section 6 says the published ratio of the variation between frames of capillaries to that of large
  vessels (2.1) "is theirs". Experiment 21 of the same answer measures 1.5 to 1.6 (0.185 over 0.120).
- The thin-twigs numbers are taken as first reported, after their own verification had corrected them
  (`octa/twigs/verify/verify_answer.md`, 14:59): 25.4 rows of 15 um and more cut the 1.2 mm circle, not 27.6;
  the 9 and 7 pairs of the abstracts are no counts on a circle; that real vessels are "wider" is not
  established (the renderer does not widen a vessel from 25 um up).
- The judge's AngioVue references include the test folders (1.4).

What that verification adds in favour of N1: real pictures hold as many lines of 20 um and more of apparent
width as rendered ones, but those of 20 to 26 um are as dim and as crooked as the bed; the long straight
vessels of 12 to 20 um of the renderings are not in real pictures, bright or dim. So the other reading of
the probe (the instrument draws thin vessels too bright) is answered by the course of the lines, not by
their brightness, and N1 is a matter of the network.

### 3.3 Is the best model better on targets it was not tuned on?

- An unseen eye: yes on Triton and AngioVue (2.4).
- A held-out device: no. PLEX Elite, superficial: 10 of 17 quantities worse, 5 better (2.4). The answer ran
  one network there and called it "the same pattern".
- Averaging: experiment 21 does not tell the models apart, as the answer says. The variation of a capillary
  pixel between frames stays at 0.19 to 0.24 against 0.33.
- A real layout (experiment 17, hand tracings through the chain): the closed share at equal length is 0.062
  against 0.051. I did not run it again; I read its code. It is the strongest single test of the instrument
  in the answer, and it holds for a layout with one lumen and no floor of its own.

### 3.4 Does it make worse what fitted before (E3)?

`code/e3_regress.py`, the judge's quantities, medians over the networks (real: training folders only).

| AngioVue, superficial | real (SD) | A0 | VLB | D20_VLB | FD15_VLB |
|---|---|---|---|---|---|
| capillary ridges over V | 0.563 (0.050) | 0.573 | 0.526 | 0.459 | 0.458 |
| dimmest tenth of ridges over V | 0.410 (0.044) | 0.445 | 0.382 | 0.360 | 0.353 |
| beading of ridges | 0.176 (0.007) | 0.155 | 0.176 | 0.196 | 0.191 |
| lag-one correlation of the beading | +0.014 (0.029) | -0.044 | -0.065 | -0.091 | -0.065 |
| grain of wide vessels | 0.099 (0.025) | 0.115 | 0.107 | 0.107 | 0.111 |
| median grey over V | 0.239 (0.030) | 0.285 | 0.242 | 0.180 | 0.164 |
| skeleton (mm/mm2) | 14.0 (3.0) | 22.6 | 15.8 | 11.6 | 10.6 |
| width of ridges (um) | 20.9 (0.7) | 20.1 | 20.0 | 19.3 | 18.9 |
| width of wide vessels (um) | 42.7 (5.5) | 39.8 | 39.9 | 39.4 | 39.7 |

Triton superficial: ridges 0.513 (0.021) / 0.544 / 0.540 / 0.480 / 0.471; brightest tenth 0.731 (0.029) / 0.831 /
0.818; beading 0.159 (0.008) / 0.137 / 0.149 / 0.166 / 0.163; width of ridges 20.0 (1.0) / 19.3 / 19.5 / 19.0 / 18.8.

- On the networks as delivered the changed instrument makes nothing of E3 worse by more than one SD and
  makes beading, median grey, density and skeleton better. Two things it does not mend: real lines bead with
  a slightly positive correlation from pixel to pixel and the model's with a negative one, more so after the
  change (2.7 SD); the brightest tenth of Triton ridges is 3 SD too bright before and after.
- **The capillary itself gets dimmer than E3 had fitted.** From the patched module: the expected largest of
  the looks of a 6.5 um capillary over the plateau of a wide vessel is 0.574 on the AngioVue where the
  specified chain has 0.740 (0.78 of it); Triton 0.701 against 0.809 (0.87). A 12 um lumen: 0.724 against
  0.820; 20 um: 0.845 against 0.900. Everything after the looks is linear in the expectation, so a lone
  capillary is 22 % and 13 % dimmer against a wide vessel, and the drawn vessels of 12 to 20 um stand out
  12 to 17 % more against a capillary than before. On the networks as delivered the median ridge moves by 8
  % only: the ridges there include the drawn vessels of 10 to 20 um, and the judge keeps a ridge by a
  curvature that is set against V, so lines that get dim leave the set (the skeleton falls from 22.6 to 15.8
  instead). On a slab without the extra vessels the ridges are
  0.458 against 0.563 (2.1 SD), 0.471 against 0.513 on Triton (2.0 SD), their width 1.6 to 1.9 um short (2.3
  to 2.8 SD). E3's finding that the published overlap constant gives the real brightness of a capillary
  does not hold with I1 and I2: `overlap_b` becomes a fitted number, and the network changes N1 and N2 cannot
  be judged by anything read at a fixed share of white until it is fitted.
- The widths are in no table of the answer.

## 4. The changes proposed

| change | can it be built as written | cost | picture and labels |
|---|---|---|---|
| I1 looks by height | yes, one line, in the patch. Side effect not named: a lumen now reaches the 8 looks of `looks_max` at 40 um, not at 35, so vessels of 35 to 40 um no longer stop the beam. The renderer's test of this fails: under the axis of a 40 um vessel the deep slab holds up to 0.74 V | none | `visible_<slab>` keeps its share |
| I2 law of a look | yes, in the patch. `looks_gain` and `plateau_gain` got a third argument with the default "log-normal": a caller that does not pass it gets 2.005 for 1.960 (AngioVue) and 1.566 for 1.536 without a word; the renderer's own test file is such a caller | 1.3 s once per process; an acquisition 2.1 to 4.2 s against 0.7 to 1.6 s | the share of `visible` centre lines is unchanged (0.92 to 0.95; PLEX 0.83). Of the pixels called visible the picture is under 0.4 W at 13 to 16 % after against 5 to 9 % before (capillaries 16 to 21 % against 6 to 12 %), under 0.25 W at 0.1 to 0.4 % (PLEX 9 to 11 % against 6 to 7 %). A label drawn through a gap is what a grader draws; a second label `shown_<slab>` is named and not built |
| I3 trains | not from the patch: the renderer does not keep the painted entries per segment that the reference code needs. The text and `chainm.py` agree (read line by line) | an acquisition 15 to 20 s against 6 to 10 s in the reference code; 0.07 GB per repeat | the rule for the expected ridge is given (times 1 - 0.075 w) |
| I4 floor on the ring, I5 white per export | statistics for a fit, no code | none | - |
| N1 drawn vessels | no: a requirement with tests, for the owner of the trees. The probe that stands in for it cuts wide vessels off where their continuation was taken | - | the probe's labels are the probe's |
| N2 bed of the nerve fibre layer | yes: the capillary specification already has the rule; the networks do not follow it | - | - |
| N3 | nothing to build; weakly supported (3.1) | - | - |
| N4, N5 | N4 has a tested reference (`rbc.py`); N5 is a requirement | - | - |
| N6 deep bed | open | - | - |

The renderer's own quick tests (`work/patch_check/`): 73 of 73 as it is, 67 of 73 with the patch. Of the six
that fail, four are expectations that the patch changes on purpose (looks of 6.5 and of 35 um, the plateau
gain, the gain of a capillary), one is the stand-in loss that goes, and one is the change of behaviour at the
limit of the looks named above. The answer says the tests were not run.

The CV of a look (see also 2.6, the same on real data). My Monte Carlo (`code/mc_check.py`): one pair, four independent bands, static power twice
the moving: 0.603; pure blood 0.518; five bands 0.47 to 0.54; six 0.43 to 0.49; eleven 0.31 to 0.36. Four
scans as a device takes them (three pairs that share scans): 0.42 with four bands (three independent pairs
0.37); with one band, which is what a method without a split spectrum has: 0.70 to 0.85. The model log of
12:50 reaches 0.58 from pictures first ("the law asks for its own CV: 0.45 / 0.78") and then takes the Monte
Carlo value for four bands. For the AngioVue the value stands (eleven overlapping bands of a quarter of the spectrum
are worth about four; the real volume gives 0.61 to 0.64 for four bands). For Triton and PLEX Elite 0.35 has
no derivation and is a number to fit.

## 5. Faults

Severity: A the answer does not follow; B wrong number; C weak evidence; D minor.

| # | severity | fault | evidence | remedy |
|---|---|---|---|---|
| 1 | A | "The same two changes do on the third device what they do on the other two" (experiment 27) | eye 6006, two networks, PLEX Elite superficial: 10 of 17 quantities worse, 5 better (cut 0.31 -> 0.28, real 0.302; ridges over V 0.50 -> 0.48, real 0.514; beading of ridges 0.18 -> 0.19, real 0.171; tracer 12.8 -> 17.0, real 13.8) | leave `plex_3mm` as it is until its CV (and overlap constant) are fitted on AROMA with I1 in; start from 0.30 |
| 2 | A | The returned table's verdict column and "best model" | superficial verdicts are those of FD15_VLB, a probe that cannot be built; on it capillary ridges are 2.0 to 2.5 SD too dim, ridges 2.3 to 3.4 SD too narrow, median grey 2.5 to 3.4 SD low. "Instrument changed" rows are with trains; the patch alone gives a tracer's 5.9 to 7.0 free ends per mm (table: 9.4 and 9.9) and a deep rater's share of 0.54 to 0.80 (table: 0.45 and 0.51) | three columns: the patch, the patch with trains, the probe (named as such); verdicts for the first two only |
| 3 | C | "No number of either is tuned to a picture"; 0.35 for three pairs | model log 12:50: 0.45 / 0.78 = 0.58, then the Monte Carlo's 0.60. The real volume backs 0.60 for one pair and four bands (0.61 to 0.64) and the form of the law. For four scans it gives 0.41 with four bands (pairs that share a scan correlate with 0.27) and 0.86 with the full spectrum, which is what Triton and PLEX Elite have; my Monte Carlo 0.42 and 0.70 to 0.85 | name `speckle_cv` a fitted number per export for Triton and PLEX Elite; fit it with `overlap_b` on beading, grain of wide vessels and brightness of ridges, training parts only; say that the pairs of one place are not independent |
| 4 | C | The brightness of a capillary after the patch | gains of the patched module: capillary over plateau 0.574 against 0.740 (AngioVue), 0.701 against 0.809 (Triton); ridges over V on slabs without the extra vessels 0.458 against 0.563 and 0.471 against 0.513 | fit `overlap_b` again as part of the change, not after; until then judge N1 and N2 only at equal length of line or with the brightness matched; report ridge widths |
| 5 | C | Shares of the gap in the rater's number | planted: 0.05 W of line level or 0.05 of beading takes the number from 0.7 to 0.1; the shares add to 1.1 to 1.6 | quote shares only for quantities read at equal length of line |
| 6 | C | "None is a loss of capillaries"; "flux by segment refuted" | the flow of the networks is twice as uneven as measured; the test on tracings is blind to an unseen link; pairs cannot tell missing from moved (2.3) | say "not shown; at most a few per cent of the well-seen length"; keep N4 and N5 open |
| 7 | C | Experiment 22: "what real pairs do not share is the error of their registration" | reproduced at equal distance of the wide vessels; but the error is a jitter of scan lines (0.24 to 1.08 px), not a smooth warp; after local refinement real pairs keep 0.08 to 0.22 and warped rendered pairs fall to 0.05 to 0.06; the best pair has 2.6 times the unmatched share of VLB's two seeds | verdict "not decided"; if a model of it is wanted, displace scan lines |
| 8 | B | Deep A0, closed share at equal length: 0.276 and 0.260 | computed at the cut itself: 0.151 and 0.163 (twelve networks); the tabulated value is a straight line over 0.1 W | compute at the cut; the share of the gap closed is then 0.81 and 0.91 |
| 9 | B | Judge's AngioVue references 0.556, 0.098, 13.8, 0.235 | medians over 39 scans with the nine test folders; training folders: 0.563, 0.099, 14.0, 0.239 | replace; filter `train_` where the judge's file is read |
| 10 | B | Section 6: the published ratio 2.1 "is theirs" | experiment 21 of the answer: 0.185 over 0.120 = 1.5; published 0.33 over 0.16 | strike; it is already under "unexplained" |
| 11 | B | Thin-twigs numbers | 27.6 rows of 15 um and more on the 1.2 mm circle is 25.4; "9 pairs" and "7 pairs" are no counts on a circle; "wider" not established (`octa/twigs/verify/verify_answer.md`) | take the verified numbers; drop "and wider" from N1 |
| 12 | C | N3: the capillary bed stays as dense as it is | one probe at 10 mm/mm2 after a cascade of blind ends; nothing between 10 and 24 mm/mm2 | thin the superficial bed without blind ends to 15 and 20 mm/mm2 (as the deep probe did) before stating it |
| 13 | D | The patch: default of the third argument of the gain functions | `plateau_gain(dev.speckle_cv, dev.looks_max)` gives 2.0049 for 1.9599; the renderer's test calls it so | make the pairs a required argument, or pass the device |
| 14 | D | The patch: limit of the looks | test "an A-scan sees the first 8 looks" fails: deep slab under a 40 um vessel up to 0.74 V | decide where the beam is to stop (lumens of 35 um as before, or 40 um) and set `looks_max` or the test accordingly |
| 15 | D | The tracer's free ends as "free ends" | 32 to 60 % of them in real pictures are ends of pieces of up to four pixels; in a net of 80 um meshes a gap of 6 px leaves 7 of 136 ends | give specks and ends of longer pieces apart |
| 16 | D | `test_chainm.py` "32 of 32" | the stored `out/test_chainm.json` holds 25 checks | store the run that is cited |

## 6. Before the instrument is changed

1. Apply I1 and I2 to `angiovue_3mm` and `triton_3mm` with the pairs made a required argument (fault 13) and
   the limit of the looks decided (fault 14); change the four tests whose expectation the patch moves on
   purpose; run `test_render.py` and `calibrate.py`.
2. Fit `speckle_cv` and `overlap_b` together in the same step, on beading, grain of wide vessels and
   brightness of ridges (training parts; the corrected references of fault 9). Do not fit the white first.
3. Leave `plex_3mm` unpatched until it is fitted there.
4. Decide on the trains knowing what they carry: 2 to 3 free ends per mm in the tracer's drawing and the
   deep slab at a fixed share of white, for twice the time of an acquisition. Without them the patch does
   not reach the tracer's and the deep rows of the answer's table.
5. Read the network side as a direction with one firm part: fewer long straight vessels of 12 to 20 um in
   the macula (the twig verification, by course) and a bed of the nerve fibre layer by the specification's
   own rule. The probe is no model; N3 and N6 are open.

## 7. Limits of this verification

- One hour on a machine shared with three other jobs. One acquisition per rendering; the unseen eye is one
  eye (6006) of two designs; three real pairs, all Cardiff (one sampling, weeks apart); ten real pictures for
  the reproduction by my own centre lines (all 66 for the closed share at the stored cut).
- My centre lines follow the colleague's definition (written again from its words after my first version
  failed my own test); the second definition (threshold and thinning) is mine alone. Both agree with the
  stored numbers in order and to 5 to 15 % in size.
- Not run again: the hand tracings through the chain (17), the averages of five frames (21), the flow
  solves and the division law (2), the measures of orientation and of noise by level (11, 12), the full
  `test_render.py` and `calibrate.py`. Their code was read where it bears on a finding.
- The published numbers were held against the colleagues' checked files, not against the papers.
- The colleague's finding on the display (two exports of one instrument differ as much as real from
  rendered) was not measured again; my planted test shows only that the rater's number hangs on the level
  of the lines against white.
- The coordinator's note of 16:02 was read at 16:37. Of what it proposes, the law of one look was held
  against the real volume (2.6); the looks of a lumen (I1) and the variation between frames were not.
- Every look at a sheet is an AI model's; nothing here was seen by a clinician or a panel.

## 8. Files

- `log.md`: every question, run and result with the time of the clock.
- Measures and their tests: `code/vm.py`, `code/synth.py`, `code/test_vm.py`, `code/planted_noise.py`
  (`out/test_vm.json`, `out/planted_noise.json`, `out/colleague_test_cont_measures.json`).
- Reproduction: `code/repro.py`, `code/repro_summary.py` (`out/repro.jsonl`, `out/repro_table.md`),
  `code/equal_length_direct.py` (`out/equal_length_direct.json`), `code/table_check.py` (`out/table_check.json`).
- Pairs: `code/reg.py`, `code/test_reg.py`, `code/pairs_v.py`, `code/row_jitter.py` (`out/test_reg.json`,
  `out/pairs_v.json`, `out/row_jitter.json`, `sheets/pairs_cardiff_1.png` to `_3.png`).
- The patch and the unseen eye: `work/patch_check/asis/` and `patched/` (renderer copies and their
  `test_quick.log`), `code/holdout.py`, `code/holdout_table.py` (`out/holdout.jsonl`, `out/holdout_table.md`),
  `code/build_holdout.py`, `code/holdout_trains.py` (`out/holdout_trains.jsonl`), pictures under `work/holdout/`
  and `work/holdout_chain/`, `sheets/holdout_triton_lobules_6006.png`.
- E3 and the estimate: `code/e3_regress.py` (`out/e3_regress.json`), `code/mc_check.py` (`out/mc_check.json`),
  `code/h5c.py`, `code/mgh_look.py` (`out/mgh_look.json`, `out/mgh_look_other_positions_snr30.json`).
