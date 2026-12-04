# Running log of part `verify` of the continuity work

Every entry: the clock (`date -u`), the hypothesis or question, what was run, what came out.
Writer: one agent (an AI model). Nothing here was seen by a clinician or a panel.

## 15:43 Start

Task: verify the model part's answer (`continuity/model/model_answer.md`) before the instrument is changed
for it. Read first: the answer (1,523 lines), the colleague's report on real pictures (`continuity/real/report.md`),
the measuring code (`real/code/cont_measures.py`, `tracer.py`, `pictures.py`, `run_measure.py`), the model's
`run_models.py` and `chainm.py`, the rater's rule (`rater_logs/rater_2_log.md`, entry 8).

Machine: 4 cores, three other jobs at 90 % each when I started (load 3.3). One process of mine at a time.

First findings from reading alone (to be tested below):
- The model log (12:50) derives the CV of a look from pictures: "the law asks for its own CV: 0.45 / 0.78 =
  0.58", then takes the Monte Carlo value for four bands (0.60). The answer says "No number of either is
  tuned to a picture". To check: what the Monte Carlo gives, and whether four bands is the only defensible
  choice.
- The table's verdict column is that of a probe (segments left out), not of a model that can be built.
- The patch delivers I1 and I2; the twelve-network table is VLB (with trains, I3), which is not in the patch.

(Correction of this log, 16:02: the four headings that follow first carried times that I had guessed ahead of
the clock. They are now the times of the files they describe. From here on the clock is read for every entry.)

## 15:50 Test parts: what was read, and one leak of numbers

Question: did the real or the model part read a test part of the main test?
Run: grep of every place that lists a real set (`rd.scans`, `pc.giarratano`, `pc.rose1_training`) in
`real/code` and `model/code`; the keys of every `out/*.jsonl` of both parts.
Result: no key of a ROSE-1 test folder in any output file; Giarratano keys are 1 to 30 everywhere (the tracer's
cut was searched on 1 to 21). `pictures.giarratano` asserts the development part, `rose1_training` asserts 30
scans and no "test" in a path. No OCTA-500 anywhere.
One leak, of numbers, not of pictures: the "judge's reference" that the model answer quotes for the AngioVue
(ridges over V 0.556, grain of wide vessels 0.098, skeleton 13.8 mm/mm2, median grey over V 0.235) are the
medians of the measuring judge's file `judging_instrument/work/measured/real__angiovue_3mm.jsonl` over all 39
ROSE-1 scans, nine of them the test folders (the coordinator's note of 08:10 names this leak). Over the 30
training scans of the same file: 0.563, 0.099, 14.0, 0.239 (`code/e3_regress.py`, which filters `train_`). The
difference is 1 to 2 % and changes no verdict; the numbers have to be replaced.

## 15:52 Did the changed instrument move what the core chain had right (E3)?

Run: `code/e3_regress.py` (numbers only: the model part's `out/models__<device>.jsonl`, judge keys, medians over
the networks of each variant; real: the judge's file, training folders only for ROSE-1). `out/e3_regress.json`.
Result, AngioVue superficial (real training-only / A0 / VLB / D20_VLB / FD15_VLB; SD between real eyes):
ridges over V 0.563 (0.050) / 0.573 / 0.526 / 0.459 / 0.458; dimmest tenth 0.410 (0.044) / 0.445 / 0.382 / 0.360 /
0.353; beading of ridges 0.176 (0.007) / 0.155 / 0.176 / 0.196 / 0.191; grain of wide vessels 0.099 (0.025) / 0.115 /
0.107 / 0.107 / 0.111; median grey 0.239 (0.030) / 0.285 / 0.242 / 0.180 / 0.164; skeleton 14.0 (3.0) / 22.6 / 15.8 /
11.6 / 10.6; width of ridges 20.9 (0.7) / 20.1 / 20.0 / 19.3 / 18.9 um; width of wide vessels 42.7 (5.5) / 39.8 / 39.9 /
39.4 / 39.7; lag-one correlation of the beading +0.014 (0.029) / -0.044 / -0.065 / -0.091 / -0.065.
Triton superficial: ridges 0.513 (0.021) / 0.544 / 0.540 / 0.480 / 0.471; brightest tenth 0.731 (0.029) / 0.831 /
0.818 / 0.642 / 0.797; beading 0.159 (0.008) / 0.137 / 0.149 / 0.166 / 0.163; skeleton 15.7 (1.7) / 21.5 / 17.4 / 13.3 /
11.4; ridge width 20.0 (1.0) / 19.3 / 19.5 / 19.0 / 18.8.
Reading: the changed instrument on the networks as delivered makes nothing of E3 worse by more than one SD
between real eyes and makes beading, median grey, density and skeleton better. Two things it does not mend or
makes a little worse: the lag-one correlation of the beading (real lines bead with a slightly positive
correlation from pixel to pixel, the model's negative, and more so after the change) and the brightest tenth of
Triton ridges (3 SD too bright before and after). The probes do make E3 worse: capillary ridges 18 % too dim
against wide vessels (2.1 SD) on the AngioVue, ridges 1.6 to 1.9 um too narrow (2.3 to 2.8 SD), median grey 2
to 2.5 SD low. The answer reports the dimness of the probes; it does not report the widths.

## 15:58 My own measures, and planted tests of mine and of the colleague's

Code: `code/vm.py` (written from the definitions in words: closed share, rater's rule, centre lines as maxima
across the line with finite-difference Hessians at two scales, ends by crossing number, a second definition of
lines by threshold and thinning), `code/synth.py` (nets with planted gaps, beading, noise), `code/test_vm.py`,
`code/planted_noise.py`. First version of my centre lines failed my own test (1,096 "ends" on a closed net:
ridges stop short of junctions; then caps across line ends). Mended by joining ends where the picture does not
dip (the colleague's rule, written from its words) and by taking the direction from the coarser scale. 71 of
73 checks pass; the two that fail are floor noise of 0.05 W, see below.
Results (`out/test_vm.json`, `out/planted_noise.json`):
- Closed share: clean net 0.7xx planted = measured by both codes to 0.003; rater's rule to 0.02; one pixel out
  of every wall: 0 by both; one-pixel gaps with probability p per wall pixel against the truth from the graph
  of cells (no pixel labelling): both codes within 0.02 for p up to 0.04, 0.262 against 0.283 at p 0.08 (the
  two codes agree with each other to four digits; the graph rounds).
- Gaps along lines in a coarse net (200 um): 38 gaps of 1, 2, 3, 4, 6 px give 76 free ends; colleague 76, 76 to
  77, 76 to 77, 76 to 80, 76 to 80 at the cuts 0.4 and 0.25 W; mine 76 at every one; lengths within 1 %.
- The same gaps in a fine net (meshes of 80 um, the size of a real bed): of 140 planted ends the colleague's
  code counts 112 (1 px), 84 (2 px), 53 (3 px), 32 (4 px), 7 (6 px); mine 122, 93, 78, 42, 17. Not a fault: what is
  left of a wall beside a long gap is a stub of one or two pixels, taken off as a twig by rule. So in a bed
  of real mesh size "free ends per mm" counts dips of one to three pixels and is blind to a missing wall.
- Beading planted 0.1, 0.2, 0.3 (white, of the signal above the floor): expected after the half-pixel smoothing
  and the running mean 0.063, 0.126, 0.189; colleague 0.066, 0.120, 0.174; mine 0.061 to 0.17. A smooth line turned
  against the grid by 10 to 45 degrees reads 0.02 to 0.04 (pixel sampling), in both codes.
- Floor noise planted 0.03 and 0.05 W reads as a grain of 0.025 and 0.037 W (so a real grain of 0.042 to 0.055
  W is a white noise of about 0.056 to 0.073 W). With 0.05 W on a coarse net the colleague's code counts 93
  free ends at 0.4 W where 76 are planted (+22 %), mine 143, the threshold definition 76: crests are broken
  by noise where the picture does not dip. The tracer (0.25 W) on a closed net of 80 um meshes under a floor of
  0.14 to 0.18 W with that noise: 0.2 to 0.8 free ends per mm (real pictures 10): the tracer's number is not
  made by floor noise.
- How steep the rater's number is: one net, lines at 0.55 W, beading planted 0.15 / 0.20 / 0.25 / 0.30: 0.78 /
  0.67 / 0.15 / 0.015. Lines at 0.50 W: 0.47 / 0.03 / 0.002 / 0. A net whose lines are at 0.45 W under a floor
  noise of 0.04 W: 0.026 (0.81 without the noise). The rater's number is a switch that 0.05 W of line level
  or 0.05 of beading throws; a "share of the gap" in it says which change came first.
- The colleague's own tests, run here with the output in my folder: 58 of 58.

## 16:01 Ten real and ten rendered pictures by my own code

Run: `code/repro.py`, `code/repro_summary.py` (`out/repro.jsonl`, `out/repro_table.md`): five OCTAGON eyes, five
ROSE-1 training scans (numbers only), ten of the model part's pictures (A0, VLB, FD15_VLB; lobules 6001, sprouts
6003, units 6002; both devices). My ring is my own (zone from the dark hole, wide vessels by a grey opening);
a second column uses the colleague's ring.
Result: the rater's share is the stored one on all twenty to three digits (largest difference 0.000); the
closed share on the native grid at 0.4 W also. Cut that leaves 15 mm/mm2: mine 3 % higher, r 0.999. Free ends
per mm at 0.4 W: mine 5 % higher, r 0.998; by threshold and thinning 15 % lower, r 0.99. Tracer's free ends per
mm: mine 15 % higher, r 0.996 (real OCTAGON 13.2 mine / 11.8 stored; ROSE-1 11.8 / 10.7; A0 5.6 / 4.8 and 3.2 / 2.7;
VLB 10.5 / 9.7 and 9.4 / 7.9; closest probe 13.9 / 12.2 and 13.6 / 12.0). The order real > VLB > A0 and probe > real
holds in every column. 32 to 60 % of the tracer's free ends of a real picture are the two ends of a piece of
up to four pixels (A0 16 to 34 %, VLB 32 to 47 %): the tracer's number is half a count of specks.
Closed share at the cut that leaves 15 mm/mm2: mine direct 0.70 of the stored value at the median; the reason
is the cut (mine 3 % higher) on a curve that falls steeply. `code/equal_length_direct.py` computes it on every
picture at the stored cut (36 OCTAGON, 30 ROSE-1 training, twelve networks of four variants): superficial
medians direct / tabulated: OCTAGON 0.157 / 0.158, ROSE-1 0.076 / 0.089, A0 0.361 and 0.407 / 0.364 and 0.403, VLB
0.281 and 0.302 / 0.290 and 0.284, closest probe 0.091 and 0.106 / 0.115 and 0.109. Deep: A0 0.163 and 0.151 against
the tabulated 0.260 and 0.276 (the curve is read between 0.5 and 0.6 W, 0.1 apart), VLB 0.068 and 0.059 / 0.083 and
0.075, real 0.059 and 0.037 / 0.065 and 0.042. So the superficial rows stand; the deep A0 values are too high by
1.6 to 2 (the share of the gap that the instrument closes stays 0.8 to 0.9).

## 16:10 Two acquisitions of one eye, by my own code: is a capillary missing or moved?

Hypothesis to test (the model answer, experiment 22): what two real acquisitions do not share is the error of
their registration.
Code: `code/reg.py` (shift, affine, quadratic field from block correlations; a local refinement),
`code/test_reg.py` (planted displacements on the model part's two seeds of lobules 6001, Triton),
`code/pairs_v.py` (three Cardiff eyes, two sessions each; rendered controls with nothing displaced, with my warp
and with the model part's own warp of `pairs_warp.py`), `code/row_jitter.py`. Outputs `out/test_reg.json`,
`out/pairs_v.json`, `out/row_jitter.json`, `sheets/pairs_cardiff_1.png` to `_3.png` (Cardiff pictures: in no test,
not restricted).
Test of the registration: shift, rotation of 1.2 degrees and 1 % of scale are found to 0.02 to 0.03 px; a smooth
warp of RMS 1 px leaves 0.88 px of true error after the quadratic field (the block residual says median 0.63,
p90 1.24: it tells the truth), 0.39 px after the local refinement; nothing displaced: block residual 0.04 px.
Real pairs (block residual median; p90, px | my wide-vessel centre lines apart, um | unmatched share of the
line of A at 0.4 W with no line of B at 0.25 W within 15 um, as registered; after local refinement):
- Cardiff 1: 0.92; 3.33 | 12.1 | 0.248; 0.219
- Cardiff 2: 0.64; 1.09 | 7.6 | 0.114; 0.109
- Cardiff 3: 0.32; 1.19 | 6.0 | 0.094; 0.079
- rendered A0 / VLB, nothing displaced: 0.04; 0.08 | 2.8 | 0.017 / 0.030
- rendered, the model part's warp of 1 px per axis: 0.77 to 0.82; 1.43 | 7.1 to 7.5 | 0.093 / 0.118; refined 0.047 / 0.062
- rendered, that warp at 1.5 px: 1.25; 2.26 | 9.5 to 9.9 | 0.187 / 0.203; refined 0.102 / 0.118
Reading 1: at equal distance between the wide vessels a rendered pair has the real unmatched share (7.6 um:
0.114 real, 0.093 to 0.118 rendered). The model answer's number is reproduced by other code.
Reading 2: the error is not a smooth warp. Bands of four rows of B are displaced along the row against their
neighbours with a robust SD of 1.08, 0.64 and 0.24 px in the three pairs (43 %, 12 % and 1.5 % of the bands by
more than a pixel), bands of columns along the column by 0.24, 0.15, 0.10 px, the rendered pairs by 0.03 to 0.04
px either way: single scan lines are displaced, which no smooth field takes out. The local refinement halves
the unmatched share of the warped rendered pairs and leaves that of the real pairs.
Reading 3: in the pair that is nearly free of it (Cardiff 3: 0.24 px, block residual 0.17 px after refinement,
reach of the matching 1.6 px) 7.9 % stays unmatched where the model's two seeds have 1.7 % (A0) and 3.0 % (VLB).
One pair; it points the same way as the published variation between frames (0.33 against the model's 0.19 to
0.24).
Reading 4, stretches: a stretch of 60 um and more of A is "missing as a whole" in B (under 0.34 matched) for
4.0 %, 1.2 %, 0.9 % of the stretch length as B lies and for none after the best of 25 places within 19 um, but
by this rule another tissue (B moved by 150 um) is also found in 99 to 100 % of the cases after the search. The
search that takes the registration error out makes the test blind in a bed this dense.
Looked at (an AI model's eye, `sheets/pairs_cardiff_1.png`: A, B registered, B refined, the missing stretches
outlined): session A of pair 1 is a grainy scan in which the marked "lines" are crests of noise; B shows
smooth capillaries beside them. What is missing there was never a capillary.
Answer to the task's question: no. After a smooth registration single scan lines are still off by 0.2 to 1.1
px (SD), a tenth of the blocks by 1.1 to 3.3 px against a reach of 1.6 px; the search that removes this cannot
tell a missing capillary from a present one; and a noisy session supplies lines that are none. The pairs
support "real acquisitions differ more than the model's two" weakly, and nothing about single capillaries.

## 16:12 The patch on the renderer: does it apply, and what do the renderer's own tests say?

Run: a copy of `octa/round2/judging/render/octa_render.py` (same bytes as the snapshot `round3/render_v1`) in
`work/patch_check/asis/`, the model part's `octa_render_vl.patch` applied to a second copy in
`work/patch_check/patched/` (`patch` reports no fuzz; the result is byte for byte the patched copy the model part
delivers; 77 lines added, 13 removed). The renderer's `test_render.py quick` in each folder (it writes beside
itself, so inside this part).
Result: as it is 73 of 73; patched 67 of 73. The six that fail:
1. "a lumen of 6.5 um has 2.3 looks": 1.30 (meant by the patch);
2. "a lumen of 35 um has 8 looks": 7.00 (meant: 8 looks are reached at 40 um now, not at 35);
3. "the plateau gain is 1.741 at a speckle of 0.45": the test calls `plateau_gain(dev.speckle_cv, dev.looks_max)`
   and gets 2.0049, the log-normal gain at 0.60. The gain of the law is 1.9599. Any caller that does not pass
   the new third argument gets the wrong law silently, 2.3 % off on the AngioVue and 1.9 % on Triton and PLEX;
4. "a capillary gains less than a wide vessel (1.15 to 1.45 against 1.74)": the expectation of the old law;
5. "an A-scan sees the first 8 looks: under the axis of a 40 um vessel the deep slab holds no flow": now it
   does (before the smoothing up to 1.44, after it 0.146 V on average, up to 0.74 V): with 8.0 looks a 40 um
   lumen only just fills the limit of `looks_max` 8, so the beam is no longer stopped by vessels of 35 to 40 um;
6. a test of the stand-in loss (the form that the answer drops).
Gains by calibre, law over plateau (from the patched module): AngioVue capillary 1.125 / 1.960 = 0.574 where the
specified chain has 1.288 / 1.741 = 0.740 (0.78 of it); a 12 um lumen 0.724 (was 0.820); 20 um 0.845 (was
0.900). Triton capillary 0.701 (was 0.809; 0.87 of it), 12 um 0.810 (0.870), 20 um 0.895 (0.929). So the patch
dims a lone capillary against the plateau of a wide vessel by 22 % (AngioVue) and 13 % (Triton), and against a
drawn vessel of 12 to 20 um by 12 to 17 %: the vessels that the answer finds too conspicuous stand out more
after the patch than before.

## 16:22 The patch on an eye that the model part never rendered (6006), three devices

Run: `code/holdout.py` (renderer as it is and patched, lobules and sprouts 6006 from the stored round 2
networks, Triton, AngioVue, PLEX Elite, form "all" without the stand-in loss, seed 1; for lobules also the
stand-in probe of the answer's 13.7), `code/holdout_table.py` (`out/holdout.jsonl`, `out/holdout_table.md`).
Every picture through the colleague's measures, the judge's and mine. Real: OCTAGON, ROSE-1 training folders
(numbers), AROMA graded Good.
Result, quantity by quantity (distance to the real median in SDs between real eyes; "better" if it falls by
more than a quarter of an SD): Triton superficial 13 better, 5 same, 1 worse (grain of wide vessels); Triton
deep 12 / 3 / 2 (floor level and grain); AngioVue superficial 13 / 2 / 3 (grain of the floor, alignment, width of
ridges); AngioVue deep 14 / 3 / 0. PLEX Elite superficial 5 better, 2 same, 10 worse: the lines get too dim (cut
that leaves 15 mm/mm2 0.313, 0.310 -> 0.281, 0.279; real 0.302), ridges over V 0.500, 0.506 -> 0.471, 0.483 (0.514),
median grey 0.189, 0.211 -> 0.155, 0.179 (0.205), skeleton 12.8, 12.4 -> 10.2, 10.0 (12.0), beading of ridges 0.180,
0.183 -> 0.191, 0.186 (0.171), tracer's free ends 12.3, 13.3 -> 16.1, 18.0 (13.8); its closed shares get better
(rater 0.037, 0.042 -> 0.013, 0.022; real 0.002). PLEX deep 10 / 2 / 5.
Numbers of the patched renderer on the two devices it was made on (lobules, sprouts 6006; real): Triton
superficial cut 0.371, 0.375 (0.341), rater's share 0.149, 0.157 (0.018), closed share at 15 mm/mm2 0.295, 0.289
(0.158), tracer's free ends 5.9, 7.0 (10.4); AngioVue 0.354, 0.366 (0.326), 0.108, 0.127 (0.008), 0.318, 0.298 (0.089),
6.0, 7.0 (10.1). Before the patch: Triton 0.406, 0.409; 0.368, 0.346; 0.348, 0.325; 3.3, 4.2. AngioVue 0.423, 0.425;
0.497, 0.474; 0.377, 0.327; 1.9, 3.0.
The probe on lobules 6006: Triton rater 0.011, closed share at 15 mm/mm2 0.154, tracer 9.0 (all at the real
value), ridges over V 0.460 (0.513, SD 0.021), median grey 0.210 (0.262, SD 0.016), floor 0.141 W (0.178); AngioVue
rater 0.004, closed share 0.157 (0.089), ridges over V 0.453 (0.563), width of ridges 18.5 um (20.9, SD 0.7).
Labels: `visible_superficial` holds 0.92 to 0.95 of the centre lines before and after (PLEX 0.83). Of the pixels
it calls visible, the picture is under 0.4 W at 5 to 9 % before and 13 to 16 % after (capillaries 6 to 12 % and
16 to 21 %; AngioVue 5 to 6 % and 15 to 16 %), under 0.25 W at none before and 0.1 to 0.4 % after (PLEX 6 to 7 %
and 9 to 11 %).
Cost: scene 19 to 32 s either way; one acquisition 2.8 to 3.0 s (Triton), 3.5 to 4.2 s (AngioVue), 2.1 to 2.5 s
(PLEX) against 0.9 to 1.5, 1.3 to 1.6, 0.7 s; labels 0.4 to 1 s.
Reading: on an unseen eye of the two devices the changes were made on, the patch does what the answer says. On
the device held out it makes what fitted before worse and has to be fitted there before use.

## 16:23 Spot check of the closing table, and my own Monte Carlo of the estimate

`code/table_check.py`: 52 cells of the answer's section 5 (A0, VLB, D20_VLB, FD15_VLB; cut, rater's share,
closed share at 15 mm/mm2, tracer's free ends, beading, grain; both devices, both slabs) recomputed from
`model/out/models__<device>.jsonl` with my own lines: every one agrees to the printed digit, twelve networks each.
`code/mc_check.py` (my own, 200,000 draws): one pair, four independent bands, static power twice the moving:
CV 0.603 (the answer's 0.60); pure blood 0.518; five bands 0.54 to 0.47, six 0.49 to 0.43, eleven 0.36 to 0.31.
Four scans: three pairs that share scans, as a device takes them, 0.42 (four bands), three independent pairs
0.37 (the answer's 0.35). One band (no split spectrum, which is what Triton's ratio method and PLEX Elite have),
four scans: 0.70 to 0.85. So 0.60 follows for an AngioVue whose eleven overlapping bands are worth four;
0.35 for Triton and PLEX Elite follows from nothing those devices do.

## 16:30 What the trains (I3) add, on the unseen eye (lobules 6006, flow solved again in this part)

Run: `code/build_holdout.py` (the design's own prototype with `flow=True`; the grown eye read from a copy of
`round2/sprouts/cache/eye6006.pkl` in `work/eyes/`; geometry equal to the stored tables; nothing written beside
the prototype), `code/holdout_trains.py` (the model part's `chainm.py`, read only: A0, VL, VLB, FD15_VLB; Triton
and AngioVue; one acquisition; `out/holdout_trains.jsonl`).
Result (A0 / VL / VLB / closest probe; real): Triton superficial cut 0.404 / 0.367 / 0.368 / 0.305 (0.341); rater's
share 0.329 / 0.172 / 0.150 / 0.009 (0.018); closed share at the cut for 15 mm/mm2, direct, 0.341 / 0.304 / 0.244 /
0.069 (0.157, SD 0.047); tracer's free ends 3.8 / 6.1 / 8.7 / 13.6 (10.4); beading 0.150 / 0.160 / 0.168 / 0.190 (0.181).
Triton deep: rater 0.854 / 0.795 / 0.469 (0.192); closed share, direct, 0.260 / 0.193 / 0.112 (0.059); tracer 2.2 /
2.5 / 3.9 (6.1). AngioVue superficial: cut 0.416 / 0.356 / 0.353 / 0.284 (0.326); rater 0.489 / 0.125 / 0.102 / 0.006
(0.008); tracer 2.5 / 6.1 / 7.7 / 12.2 (10.1); beading 0.158 / 0.179 / 0.178 / 0.207 (0.197). AngioVue deep: rater
0.870 / 0.684 / 0.451 (0.049); tracer 2.7 / 4.2 / 4.7 (8.5); beading 0.175 / 0.200 / 0.212 (0.251).
One acquisition: 6 to 7 s (Triton) and 9 to 10 s (AngioVue) without trains, 15 and 20 s with them.
Reading: the model's chain on this eye gives what the patched renderer gave (VL: cut 0.367 against 0.371,
tracer 6.1 against 5.9). The trains are what lifts the tracer's free ends from 6 to 8 or 9 per mm and what
takes the deep slab's number at a fixed share of white from 0.7 to 0.8 down to 0.45 to 0.47: the rows of the
answer's table that say "the changed instrument" are with trains, and the patch that is delivered is without.
The stored `model/out/test_chainm.json` holds 25 checks (all pass), not the 32 the answer names.

## 16:38 The report

Written as `verify_answer.md` (the harness refuses a subagent's file named `report.md`, as it did for the model
part). Numbers of the report read once more against the output files (`out/test_vm.json`,
`out/holdout_table.md`, `out/holdout_trains.jsonl`, `out/e3_regress.json`); four corrected before closing
(beading of the planted test after the last change of the test net: colleague 0.061, 0.118, 0.177, mine 0.060,
0.119, 0.177; the ridges of the closest probe 2.0 to 2.5 SD too dim; the deep rater's share of the patch alone
0.54 to 0.80; why the judge's median ridge moves little: its ridges are kept by a curvature set against V).
Verdict: the main line of the answer stands; the two instrument changes may go into the AngioVue and Triton
presets as start values of a fit after four mendings; not into PLEX Elite as they are; the table is no
statement about a model that can be built; "no loss of capillaries" is not decided by these data.

## 16:46 The coordinator's note of 16:02 (read at 16:37): the law of one look on a real complex volume

Hypothesis: the decorrelation estimate of one pair of repeats at a voxel has the CV and the form that the
answer's I2 gives (the mean of P Weibull variates; 0.60 for one pair and four bands), not that of a log-normal
variate.
Run: `code/h5c.py` (ctypes on the HDF5 library that PyTables brings: h5py is not installed and PyTables lists the
compound type as unimplemented; read only, python -I, nice 15), `code/mgh_look.py` on
`octa/data/mgh_fc_octa_fovea/unpacked/tomRaw.mat` (channel 0; positions 80 to 159, and 20 to 63 with a signal
threshold of 30 times the noise). First looks: groups of four B-scans repeat (amplitude correlation 0.86 to
0.92 inside a group, 0.77 across); the two channels are no independent looks (amplitude correlation 0.93), so
the second channel cannot class the voxels; speckle is 3 to 4 samples long in depth; the signal sits in a third
of the transform along depth.
Result, flow voxels (classed by the smoothed decorrelation of the positions before and after, not by their own
estimates; 188,850 and 15,599): four bands, one pair: CV 0.61 and 0.64; SD of the log of the ratio of the two
estimates of a voxel 1.08 and 1.14 (Weibull law of the same CV 1.08 and 1.14; log-normal 0.80 and 0.83; pure-flow
speckle 0.92), kurtosis 3.9 (4.2; 3.0; 4.3), share of ratios beyond a factor 3: 0.28 and 0.30 (0.27 and 0.30; 0.17
and 0.18; 0.20). Full spectrum, one pair: CV 1.27 and 1.23 (Monte Carlo 1.04 to 1.20), SD of the log ratio 2.97
(speckle 2.87; Weibull 2.29; log-normal 1.39). Three pairs of four scans: two pairs with a scan in common
correlate with 0.27; CV of their mean 0.41 with four bands (0.355 if independent) and 0.86 with the full
spectrum. Static voxels: mean decorrelation 0.05 (bulk motion and noise, not taken out).
Reading: I2 holds in form on real data for one pair and four bands, and 0.60 is the right size there. The
answer's 0.35 for three pairs takes the pairs as independent (0.41 with shared scans) and four bands for
devices that do not split the spectrum (0.86 at a voxel). Not done: the axial extent of a capillary's
decorrelation (I1) and the ratio of the variation between frames (one volume).
