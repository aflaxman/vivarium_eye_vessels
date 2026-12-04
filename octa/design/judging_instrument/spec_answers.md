# The attack on the instrument specification, answered

Written 3 December 2026, 08:33 to 10:30 UTC. It answers `judging_instrument/spec_attack.md` (27 faults)
and says what was changed in `design/instrument_spec.md`. The specification as the attack found it is
kept as `design/instrument_spec_v1.md` (1,681 lines, md5 1348238855b523ae84156cc9fbf1f7a6). All paths are
under `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/`.

## 1. In short

All 27 faults are real. For 25 the specification was changed as the fault asks, or further. Two remedies
that the attack proposed were tested and not taken as proposed: the saturating law for the noise cells
(fault 9), which a run shows to be further from the real pictures than the rule it would replace, and
the claim that the thin label lies 62 % inside the thick one "by construction" (part of fault 4), which
rests on reading a skeleton length as a centre-line length. No target was weakened. Three targets are
stated as not met by the chosen chain, in the specification and under its risks:

- the plateau of a wide vessel against its width (new target I23): flat in the chain; real AngioVue
  falls, real Triton rises (R6 b);
- the grain of wide vessels and the beading of capillaries together on the one-volume devices (I3, I7;
  R6 a);
- the correlation of the deep with the superficial slab after removal on Triton (I19).

The attack says of its remedies that they "were run once each and are sketches". So every change to the
chain went into the text only after it had run here; what was changed without a run (the policy labels,
the data set command, the fixation offset) is marked "not run" or "assumed" at its place.
`answer_work/scripts/chain2.py` is the final chain as a script, on top
of an unchanged copy of the attacker's chain (which gives the stored numbers of version 1's experiments
to every digit); `a4_compose.py` is the whole composition on networks with real surfaces. The running
log, with every hypothesis before its run and the result after it, is `answer_work/LOG.md`: experiments
A1 to A10; seven hypotheses confirmed (HA1, HA3 to HA7, and HA8, which came up on the way), two refuted
(HA2, and that a lumen which varies along a capillary gives the missing beading, A8). Numbers are in
`answer_work/out/`.

What the runs are and are not: one or two eyes, two or three noise seeds (16 to 24 for the checkpoint),
one network at 6 mm, saturated flow, start values, nothing fitted. They decide between alternatives; they
do not validate the instrument. The policy labels, the randomiser, the reflectance terms and the data set
command have not run in either version, and the text says so at each place.

## 2. The faults in one table

"Run" names the experiment of this session that the change rests on; "read" means that the attack's
stored numbers or the cited code were read again and agree with what the attack reports.

| # | Fault | Checked by | Verdict | What was done | Where |
|---|---|---|---|---|---|
| 1 | first checkpoint cannot run; windows too narrow | read (tables, X12), run A7 | real | an adapter for the cached networks; a synthetic network that the test builds; windows for the mean of four seeds, measured on the final chain; checksums and a place for the files | 2.3, T-A18, T-C8, 10.1, R19 |
| 2 | trunks in the deep slab | read (X9, X10), run A1, A4 | real | an A-scan sees the first `looks_max` looks of blood and nothing deeper in blood | D17, 3.7, 3.8, 3.9, 6.2, I22, T-A10, T-A19 |
| 3 | `visible` in the deep slab | read (X14), run A5 | real | the rule uses the expected picture value (signal times the gain of the looks seen) and limits the width by the noise level | 6.4, V3, T-L3 |
| 4 | thin and deep policy labels are quotas | read (protocol, `engineering.md` 3.3, the judge's label code) | real for the quota; the "0.62 by construction" is an upper bound, not a fact | a level per rule; spread between pictures as a target; ring from 250 um; the share inside the thick label stays a measured target | 6.5, V4, T-L10 |
| 5 | tail of a capillary too strong | read (X1, X4), run A4 | real | the tail is the weight times a second speckled projection of the cells above | 3.8, T-A11 |
| 6 | plateau rises with calibre; V not one unit | read (X3, X11), run A1, A3, A4 | real | the limit on the looks ends the rise and makes V one unit; new target "plateau against width", stated as not met on AngioVue and Triton | 3.7, 3.11, I23, 3.13, 8.6, R6 |
| 7 | no ceiling on Triton; grain against beading | read (X13, X13b), run A4 | real | a white per picture, no `ceiling` field; speckle and overlap constant are start values per preset; the miss is stated | D4, D5, 3.4, 3.7, 3.11, R6, question 10 |
| 8 | slab gain on noise and residue | read (X4, the judge's zone numbers), run A4 | real | the gain of a slab multiplies its in situ flow in the composition and nothing else | 3.9, 3.11, T-A11, T-A14 |
| 9 | K as a straight line in the thickness | read (X9), run A4 | the description is real; the remedy makes the zone worse | straight line kept; the ring round the zone and the whole picture are explicit statistics of the fit; the saturating form is the named fallback | 3.9, 4.3 step 5, 10.2 |
| 10 | speckle setting moves the plateau | run A9 (the attacker's X15 c again) | real | V follows the speckle of the acquisition; `display_gain_sd` per preset | 3.7, 3.11, 5.3, T-A16 |
| 11 | brightness steps with depth modulo 5 um | read (X1), run A1, A2 | real | looks by the height of the lumen, shared out over its cells | 3.2, 3.7, T-A9, 3.13 |
| 12 | Triton and PLEX noise start values off | read (X4, X10), run A4 | real | the chain's numbers stand beside the real ones with a star where they are not near; the display is fitted before the noise | 3.9, 4.3 |
| 13 | two-volume breaks cannot be fitted | read (X6), run A6 | real | strips of the merged picture; raises fitted before events | D9, 3.5, 4.3 step 7, T-A13 |
| 14 | what `labels` needs is not in `Shot` | reading | real | the scene keeps the fine maps the labels need; `Shot.clean` defined; labels timed by T-A17 | 1.1, 1.2, 6.4, 3.14 |
| 15 | cost and resumption of a data set | read (X16), timings of A4 | real | a row per scan, a closing step, several processes, one npz per scan; totals | 7.2, 7.3, 3.14, D19 |
| 16 | ten tests | run A1, A5, A7, A9, A10; reading | real, all ten | each reworded with a tolerance that a right chain meets; T-R1 on a corrected measurement | 9 |
| 17 | behaviours left open | reading | real, all six | one rule each | 1.3, 2.1, 3.1, 3.9, 3.11, 5.3, 6.1, 6.3 |
| 18 | Dataset Rules not carried over | read (`retina/dataset.py`, `CLAUDE.md`) | real | format version, checked dictionary, README from the run, version rule, no path | 7.4, T-DS5 |
| 19 | spread on four eyes; fits on test parts | arithmetic (scipy); read (protocol, the coordinator's note) | real | V1 on thirty eyes; fits and their targets on the development parts; the new tables use the ROSE-1 training folder | D18, 4.3, 5.3, 8.1, T-F1, R18 |
| 20 | the gains are not the judge's measurement | read (`measure.md` 4.5) | real | start values, fitted on ridges; the judge's pairs reported as a check that one gain cannot meet | 3.9, 4.3 step 3 |
| 21 | scikit-image is a requirement | read (`setup.py`) | real | `skeletonize`; no hand-written thinning; T-R5 dropped | 1.1, 6.3 |
| 22 | two sources | read (research file, rows 8 and 31) | real | `flow_v_ref` is kind A; Gao's floor at 0.55; B6 corrected | 3.3, 3.9, 8.2, T-P2 |
| 23 | harness: split, pixel, identifiers | read (`eval/code/simset.py`) | real | whole eyes on either side of the cut; Triton is resampled; eye digits | 7.3, T-DS2 |
| 24 | margin | arithmetic | real | border of 8 pitches plus 3 beam sigmas | 2.1, Q3 |
| 25 | two sentences about fields | read (X9, capillary specification 5.3) | real | Q9 corrected; fields per preset | 7.1, 12 |
| 26 | centring and side of the eye | read (the judge's files) | real | a fixation offset per scene and left eyes, both recorded | 7.1, T-DS6, R21 |
| 27 | the test for real pictures | reading | real | also a list of allowed picture files and no large array literals | T-M4 |

## 3. Fault by fault

### 1. The first checkpoint cannot load its networks, and its windows are narrower than the noise between seeds

Checked. Listed the cached tables: columns and JSON keys are as the attack says; `check_network` of
version 1 refuses them. Read `attack_work/x12_checkpoint.json`. Then A7 (`scripts/a7_gate.py`).

Changed.
- Section 2.3 specifies `scene.legacy_network(nodes, segments, meta, depths_um, layer_grid)`: what it
  adds to the tables and the JSON, the flat surfaces it makes (the measuring judge's cut), and how it
  completes a layer file of before version 2 of the capillary specification. Policy labels are refused
  for such a scene. T-C8 tests it. It belongs to work package 4.
- T-A18 has two parts. (a) is always run: a synthetic network that the test builds (two families of
  capillary lines and three wide vessels, 24,722 pieces; written out in 10.1 so that it can be coded
  from the text; reference `gate_network()` in `a7_gate.py`). (b) runs on the three cached networks
  through the adapter and is skipped without them.
- Every window is for the mean of four seeds and was measured on the final chain: (a) 24 seeds: ridges
  0.4530 V (SD between single seeds 0.0036), beading 0.1679 (0.0021), grain 0.1128 (0.0044), ridge
  18.3 um and wide vessels 63.5 um at half height; (b) 16 seeds per network: ridges 0.543 to 0.548 V,
  beading 0.154 to 0.161, grain 0.113 to 0.117. The attack's windows were for version 1's chain and do
  not carry over (its ridges were at 0.52 V).
- The files: 10.1 lists them with MD5 sums and says that they are copied into the cache directory
  before work package 5 starts (R19, question 12). I could write under `judging_instrument/` only, so the
  copy is not made.

What the gate catches and what it does not (A7, eleven wrong chains on the synthetic network, each as
the mean of four seeds): it fails a speckle of 0.35 and of 0.55, no limit on the looks, version 1's
chain, B 0.60, a smoothing of 0.8 px, one volume in place of two and, only just, a beam of 11.8 um
(ridges 0.438 against a window from 0.441). It passes one look per touched cell with eight cells seen,
no travel of the beam and a speckle correlation of 0.5; T-A9 (b), T-A6 and T-A9 (c) test those. T-A18
says so.

### 2. Trunks in the deep slab at full brightness

Checked. Read X9 and X10 of the attack (grey 201 on the trunks of the Triton 6 mm deep slab against 73
beside them). Reproduced on a phantom (A1): a slab that begins 50 um under the ILM reads 0.84, 1.00 and
1.08 of the plateau over vessels of 60, 80 and 100 um.

Changed. Decision D17: a lumen has one look and one more for every 5 um of its height, and an A-scan sees
the first `looks_max` looks of blood, counted from the top, and nothing deeper in blood (3.7). This is
neither of the attack's two remedies. Its remedy (i), an exponential fall with the blood above, was run
and rejected: with 25 and 50 um it also dims the trunks below, but it takes from wide vessels the looks
that set them against capillaries (a capillary of 6.5 um over the plateau goes from 0.42 to 0.62 and
0.57), which undoes the calibration of D4. Its remedy (ii) is not needed.

Evidence (A1, A4). Phantom: the deeper slab reads 0 over the three vessels. On the 6 mm network with real
surfaces: AngioVue HD, deep slab without removal, on wide superficial vessels 116 of V 184 = 0.63 V
(real 120 of 189 = 0.63 V; version 1 0.96 V); Triton 6 mm, deep slab with removal, grey 67 on them and 67
beside (real 70 and 78; version 1 201 and 73), copy +0.004 (real -0.05; version 1 +0.75).

Also changed: 3.8 says that there is no further shadow; 3.9 says why the export prototype's removal rule
holds here; 6.2 says that `lumen_<slab>` is geometry and that `visible` and the policy labels follow the
picture; the target I22 (grey level of the deep slab on and beside wide superficial vessels, six presets)
is new; T-A10 and T-A19 test it, the second on the 6 mm network before work package 6 closes. The
question to the capillary specification ("may a drawn lumen lie below the cut?") is withdrawn (Q22):
nothing is asked of the network.

Left. The form (a sharp limit, counted in looks) is a model of an effect, as the speckle is; `looks_max`
is 8 on five presets and 12 on AngioVue HD, which one instrument should not need (R6 c).

### 3. `visible` misses a tenth of the deep centre lines

Checked. Read X14. Ran it again in the final chain (A5, `scripts/a5_visible.py`, 20 noise seeds, A3,
three configurations): version 1's rule has Dice 0.887, 0.885 and 0.821 in the deep slab, with 14.9, 15.3
and 24.2 % of the centre-line pixels above the noise and not labelled.

Changed (6.4). e_S = noise-free signal times `looks_gain` of the looks that the A-scan sees in the slab,
over the plateau gain; seen = gain_S x ridge >= theta (and, with removal, above what removal compares it
with); visible = seen and gain_S x e_S >= max(theta, half the ridge). This is the attack's remedy with the
looks seen in place of the cells filled.

Evidence. Deep slab 0.946, 0.945, 0.931 (2.3 to 2.6 % missed); superficial 0.946, 0.949, 0.947. The
target V3 (0.90 in both slabs) is kept, because it is met where it was run. The width clause alone is
worth 0.01 to 0.02.

Left. A5 made the label on the picture grid, on A3, with nominal settings. The rule does not follow the
local background subtraction of PLEX Elite; that is said in 6.4 and R11, and T-L3 is to be repeated on
`plex_3mm`.

### 4. `policy_thin` and `policy_deep` are quotas

Checked by reading: the rules of version 1, the public numbers in `engineering.md` 3.3 and in the
protocol, and the judge's `label_measures.py`.

Real: a rule that takes vessels "until the length is" a number gives every picture the same length.
Changed (6.5): each rule has a level (`thin_level`, start 2.0; `deep_level`, start 1.5), the mean over a
vessel of gain x ridge / theta; the fit sets the level so that the mean length over the fit eyes is the
public mean; V4 gains the spread between pictures (0.67 to 1.5 of the public SD); `deep_ring_um` starts
at 250.

Not as the attack has it: "its share inside `policy_thick` is 5.80 / 9.4 = 0.62 by construction". The
5.80 mm/mm2 is the length of the skeleton of the public thick mask, which carries spurs and staircases
(up to 8 % by the judge's note); the centre-line length of the same vessels is shorter by an amount that
nobody has measured. So 0.62 is an upper bound. The target T-L10 (0.4 to 0.6; public 0.48 to 0.50) is
kept as a target that is measured, not set, and the thin rule fits its part outside the thick label on
the public length outside (4.7 mm/mm2). If the fit finds the share above 0.6, the rule is changed there
with a new tag (10.2, R11). The attack's alternative, "set T-L10 to what the rule gives", would have
weakened a target and is not taken.

Not run. No policy rule has run in either version; 6.5 and R11 say so.

### 5. The tail of a capillary is 0.82 to 0.91 of the capillary

Checked. Read X1 and X4; the arithmetic is right (`plateau_gain` of 8 looks on a capillary that has 2.3).

Changed (3.8): T = `tail_weight` x tails x the largest, over the seen cells above the slab, of the signal
times a second speckle of its own stream, with the same looks. T-A11 checks a lone capillary (its copy is
`tail_weight` of its own picture value within 5 %).

Evidence (A4). Correlation of the deep with the superficial slab without removal: 0.25 to 0.28 at 3 mm
(version 1: 0.57) and 0.44 on AngioVue HD (version 1: 0.68; real 0.32). With removal on A3: copy -0.07
and -0.02 (training folder -0.06), grey 67 and 75 on wide superficial vessels (60).

Left. With removal the two slabs have less in common than real ones on Triton (0.03 to 0.06 against 0.24
to 0.27): 8.6, point 13.

### 6. The plateau rises with calibre; V is not one unit

Checked. Reproduced X3 exactly (A1: 0.936, 1.009, 1.100, 1.167, 1.208 of the plateau gain at 30 to 100
um). Measured the real pictures again (A3, `scripts/a3_plateau_place.py`; open sets whole, of ROSE-1 the
training folder, numbers only), with the place of every piece: the attack's three slopes are confirmed
(-0.027, -0.015, -0.030 V per 10 um), and holding the distance from the picture centre changes none of
them. My hypothesis that the fall is a fall towards the rim (HA2) is refuted.

Two things the attack did not have. ROSE-1 (training folder) falls by 0.015 (0.010 with the place held).
And OCTAGON rises: +0.005 at 6 mm and +0.012 at 3 mm. So the sign is the device's, and a law of blood
cannot give both.

Changed. With the limit on the looks the chain is flat: the axis reads 0.95 at 30 um and 0.995 to 1.005
from 40 um on (A1), and on rendered 6 mm pictures the slope is +0.001, +0.002 and -0.001 (A4). V is then
one unit: AngioVue HD has V at grey 184 (real 189; version 1 209 to 216). The attack's stopgap (define V
as a 40 um vessel and scale the white of the 6 mm presets) is not needed. The target "plateau against
width" is added (I23), with the real numbers of six sets.

Not met, and said so (3.11, 3.13, 8.6 point 12, R6 b). On PLEX Elite a local background subtraction gives
the fall (P6 with 0.2 x a Gaussian of 72 um: -0.0088 against -0.0028 without; the fit of step 4 gets the
slope as a statistic). On AngioVue nothing in the chain gives the fall and on Triton nothing gives the
rise. At 3 mm the rendered slope cannot be read on one network (standard error 0.013).

### 7. Triton has no ceiling at 240; grain and beading cannot both be met

Checked. Read X13 and X13b (the three rows of the attack's table are in its JSON). Ran T3 with four
settings in the final chain (A4).

Changed. `Display.ceiling` is gone; `white_percentile` and `white_grey` (99, 240 on Triton) give a white
per picture from the superficial slab, with clipping at 255 (3.11); 1.3 says that one slab asked alone
then computes the superficial slab for its white. `speckle_cv`, `overlap_b` and `looks_max` are start
values per preset: 0.45 on AngioVue; 0.30 on the one-volume devices with B 0.50 (T3) and 0.55 (P3).

Not met, and said so in D4, D5, the tables of 3.7, 8.6 point 2, R6 a and question 10: no setting that was
run gives a one-volume device its real grain and its real beading at once. T3 at (0.45, 0.32): grain
0.118 against 0.062; at (0.30, 0.50): ridges 0.525 (0.513), beading 0.141 (0.159), grain 0.079. Three
forms of an extra beading of capillaries were tried and rejected (two in version 1; a lumen that varies
from piece to piece in A8: beading 0.158 to 0.159 at SDs of 0, 0.13 and 0.25). The fallback of 10.2
freezes such a preset at the least sum of squared misses and writes the misses into `EVIDENCE` and into
the README of a data set.

### 8. The slab gain multiplies noise and residue

Checked. Read X4 and the judge's zone numbers (deep and combined zone both at 0.114 V on real A3).

Changed (3.9): L = max(gain x kept flow, rho x tail, noise); the display has no gain per slab. T-A11
reads the linear signal before any gain; T-A14 says that the gain scales the flow and nothing else.

Evidence (A4, A3 on two eyes): deep zone 0.119 and 0.117 V (training folder 0.116; version 1 0.137),
grey 67 and 75 on wide superficial vessels in the deep slab (60; version 1 95).

### 9. K as a straight line in the thickness

Checked. Read `attack_work/x9_surfaces.json`: the thicknesses and the K values are as reported. Then ran
both laws (A4, A3 on two eyes with real surfaces, two seeds).

The description is right; the remedy is not taken. Zone of the superficial slab, mean, SD and share of
black pixels, and the share of black pixels of the whole picture (real, all 39 scans: 0.024, 0.033, 0.40;
0.019):

| Law | Zone, eyes 2001 / 57 | Picture |
|---|---|---|
| straight line | 0.037 / 0.036; 0.042 / 0.044; 0.30 / 0.35 | 0.016 / 0.025 |
| saturating, h = 12 um (the attack's form) | 0.054 / 0.044; 0.046 / 0.047; 0.13 / 0.26 | 0.007 / 0.013 |
| saturating from a floor of 6 um; h = 20 from 4 um (eye 2001) | 0.045, 0.044, 0.22; 0.044, 0.044, 0.22 | 0.009; 0.010 |

The saturating law fills the zone itself with noise, because the slab is already 5 to 16 um thick inside
the zone of the layer model. The straight line is kept (D7, 3.9). What the fault asks for is in the fit:
step 5 has the share of black pixels in a ring from 1 to 2 inscribed radii and in the whole picture as
statistics, and the saturating form with a third number is the first fallback (10.2).

### 10. The `speckle` setting moves the plateau

Checked. Ran the attacker's check again (A9): plateau gain 1.599, 1.741, 1.916 at 0.82, 1 and 1.22;
SD of the logarithm 0.045 from the setting alone and 0.067 with `display_gain`.

Changed. `plateau_gain(preset, speckle)` = `looks_gain(speckle_cv x speckle, looks_max)`: the unit V
follows the acquisition (3.7, 3.11), so the setting changes the grain and not the plateau. `display_gain_sd`
is a number of the preset: 0.034 (AngioVue), 0 (Triton, whose white is per picture), 0.063 (PLEX Elite).
T-A16 holds the plateau within 1 % at the settings 0.8 and 1.25.

### 11. The brightness of a capillary steps with its depth modulo 5 um

Checked. Reproduced X1 (A1): 6.5 um reads 0.403 to 0.452 of the plateau by its depth (ratio 1.12), 5.0 um
0.311 to 0.389 (1.25), 8 um 1.08.

Changed (3.2, 3.7). A third array `looks`: per fine pixel the lumen has phi = h_k (1/5 + 1/(2h)) looks in
cell k, which sum to 1 + 2h/5 wherever the lumen lies; the speckle of a cell is the largest of a
fractional number of looks. Ratios 1.03, 1.03 and 1.05; the means are those of version 1 within 1 %, and
on three networks ridges, beading and widths do not move (A2). T-A9 (b) pins the step at 1.06; 3.13 says
that 3 to 5 % are left.

### 12. Start values of the Triton and PLEX noise are off

Checked. Read X4 and X10. A4 gives the same picture in the final chain: T3 superficial zone 0.044 V, SD
0.056 (real 0.027, 0.040); T3 deep zone 0.097 and 0.048 (0.073, 0.028); P3 share of black pixels of the
picture 0.09 (0.20).

Changed. The tables of 3.9 hold the chain's numbers beside the real ones, with a star where they are not
near, so nobody takes a start value for tested. The fit has the display (steps 2 and 4) before the noise
(step 5), and says why.

### 13. Two-volume breaks cannot be fitted; on Triton the raises are counted as lines

Checked. Read X6 in its JSON: 8 of 222 ends found on A3; 60 of 156 on P3; on T3 1.40 bright lines of
which 0.66 are events. Then A6 (`scripts/a6_motion_strip.py`, 200 pictures).

Changed. `Motion.strip_rate` (rows, columns): strips of the merged picture, displaced in both volumes
alike, with `doubling_um` 0; events per volume stay as the rarer ghost (3.5, D9). Fit step 7 fits the
raises first with events off, then the rates by iteration, because the detector finds a share of what is
planted. T-A13 tests a strip and a one-volume event.

Evidence. With strips at 0.4 and 0.3 per picture the detector finds 0.44 and 0.315 breaks per picture:
69 % of the ends of strips of 2 px or more, 35 % of the smaller ones. Start values for A3: 0.18 and 0.22
(scaled to the break rates of the training folder, 0.20 and 0.23).

Left. Triton's start values still give too many bright lines; 3.5 says so.

### 14. What `labels` needs is not in `Shot`

Real. Changed: the scene may keep, per fast axis and beam width, two fine maps per slab (the largest
noise-free signal that is seen and the looks that are seen) and the same for the cells above a slab that
does not begin at the ILM (1.2); a displaced B-scan reads them shifted. `Shot.clean` is defined (the
noise-free signal of the slab on the export grid, in the acquired geometry, merged and smoothed as the
picture). 3.14 says that the labels are not timed and that T-A17 times them and prints the number.

### 15. A data set of 10,000 scans

Checked. Read X16; timed the final chain in A4 (occupancy with looks 12 to 23 s at 3 mm and 61 to 96 s at
6 mm; beam and law 3 to 7 s and 4 to 17 s; one acquisition of three slabs 1.7 to 3.9 s and 3.4 to 9.8 s;
peak 0.54 to 0.74 GB and 0.72 to 1.33 GB).

Changed (7.2, 7.3, 3.14, D19). The unit of work is an eye; a row per scan (`scans/<id>.json`) is written
last; several processes with disjoint eyes fill one directory; a closing step that can be run again
writes the tables, the harness folders and the README; one npz of labels per scan (about 8 files per
scan where version 1 had about 57). Totals: 100 to 160 CPU hours per 10,000 scans at 3 mm and 325 to 555
at 6 mm with one scan per scene. Vectorising the occupancy is in work package 2.

### 16. Ten tests

All ten are real. Each was reworded, with a tolerance that was measured on a right chain or follows from
counting:

- T-R1. The attack's numbers were checked by running its script again (A9), and the check itself has two
  faults: at angle 0 it moves the vessel along itself, so it never puts the axis of a vessel on the
  centres of a row of fine pixels, and at 45 degrees it loses the corners of its window. Measured
  properly (A10, `scripts/a10_ramp.py`), the ramp of version 1 covers up to 1.75 times the area of a
  lumen of 0.2 fine pixels and 1.33 times at 0.3. The rule is now capped at the width of the lumen
  (3.2), which is exact along an axis at every radius; T-R1 has the measured tolerances by band of
  radius. The one run that had lumens under half a fine pixel (T6, 20 % of its segments) was rendered
  again with the cap: no statistic moves by more than 0.001 V.
- T-A12. Confirmed by the same script: in tissue the share of zeros is 1.03 % and 78 of 200 fields are
  further than 3 % from the mean. The test reads the zeros where the zone has no thickness (26.6 %, SD
  between fields 0.9 %) and mean and SD anywhere.
- T-A9. Reworded on the looks: the plateau gain within 2 % for level vessels of 40 to 100 um (A1: 0.995
  to 1.005), the step with depth at most 1.06, the speckle correlation in a cell with one look.
- T-A11 against T-A14: with fault 8. T-L3: with fault 3. T-L10: with fault 4.
- T-C1 names for each of the seventeen cases the function that decides it (table in 2.1).
- T-M3: "no function takes an argument that says whether a picture is real or rendered".
- T-A3: counted on `angiovue_3mm` from after the third of 30 randomised acquisitions; 50 MB.
- T-A4: 0.08 on a wide vessel of at least 2,000 pixels.

### 17. Behaviours left open

(a) 1.3, point 3: a seed is what `operator.index` accepts and is not a `bool`; -1 and 1.5 raise
`ValueError`; 2^64 + 5 is a seed of its own. An unknown slab raises in `acquire` and `labels` (2.1).
(b) 3.9 names the axes of the noise ("along a B-scan of volume 0", "across those B-scans", with the
array axis). (c) 3.11: both Gaussians repeat the edge value, as E6 ran; and every Gaussian of the text is
scipy's with its truncation at 4 sigmas (section 3, head). (d) 5.3 says for every setting how `amount`
enters. (e) 3.1 and 6.1: the picture reads the mean of four fine pixels, a soft label the mean of the 16
of its block, both centred; rows "of the field" are counted from the first fine pixel of the field.
(f) 6.3: the length of a line label counts a diagonal step as sqrt 2.

### 18. The Dataset Rules of the package

Read `retina/dataset.py` and the rules in `CLAUDE.md`. Section 7.4 carries each over: `FORMAT_VERSION`;
`TABLES`, `PICTURES`, `LABELS` and `other_files()` as the one source of the dictionary, with
`check_dictionary`; a README computed from the run that says what the pictures are and are not; the
version without its local part and a sentence where it is not the code that ran; the command recorded
with placeholders in place of paths. T-DS5 tests them.

### 19. The spread on four eyes; presets fitted on test parts

Both real. V1 is now one randomised scan of each of at least 30 eyes. With four eyes a true ratio of 1
lies in 0.67 to 1.5 in 63 % of the trials; with 30 eyes and 36 to 109 real pictures in 97 to 99 %
(computed with scipy's F distribution).

Test parts (the attack and the coordinator's note agree, and so do I): every fit of a preset and every
target a fit aims at uses the development parts only (ROSE-1 training folder, 30 scans; Edinburgh regions
1 to 30; OCTA-500 not at all); label rules the training parts proper; `vnv/octa_fit.py` refuses other
files (T-F1); the leak is named as found and closed (R18). The tables that this version made (3.7, 3.9,
8.4, 3.5, 3.11) have the training folder as their real column for A3; `scripts/tables.py` wrote them
from the judge's stored per-picture numbers. The numbers that the judges and designers measured on all
39 scans are still quoted where their reports are quoted, marked as such; they are start values, and
work package 9 measures them again. The two sets of medians differ little (ridges 0.556 and 0.563).

### 20. The gains 1.25 and 1.05

Read `measure.md` 4.5: as the attack says. They are start values (kind E); fit step 3 sets them on
capillary ridges, and the judge's pairs are reported as a check that a single gain is not expected to
meet (3.9).

### 21 to 27

- 21. `setup.py` lists scikit-image. `skimage.morphology.skeletonize` thins the lines (6.3); T-R5 is
  dropped.
- 22. `flow_v_ref` is kind A with its true origin (3.3), and T-P2 requires A. g = max(0.55, 1 + 2.164 Lr)
  (3.9); B6 is the line with the floor.
- 23. The closing step puts whole eyes on either side of the harness's cut and lists them (7.3): with v
  validation pictures and t others it writes t = min(t_all, 9 v + 9), so that (t + v) // 10 = v.
  `triton_3mm` is said to be resampled. Identifiers are padded to the digits of the largest eye.
- 24. The border is 8 pitches plus 3 beam sigmas: 86 to 161 um by preset (2.1).
- 25. Q9 says what holds inside 0.9 mm; `temporal` is offered for the 3 mm presets only (7.1, Q23).
- 26. A fixation offset per scene (normal, SD 0.12 mm per axis, clipped at 0.3 mm) and left eyes with
  probability one half, both recorded in the row and both switchable (7.1, T-DS6). Size and form are
  assumed (R21, question 8).
- 27. T-M4 also requires every picture file of the repository to be on a named list and forbids array
  literals of more than 64 numbers in the instrument's code and tests.

## 4. Found while answering, beyond the 27 faults

- The ramp at the edge of a lumen (fault 16, T-R1 above): a fault of the chain that the attack's check
  could not see. Capped; measured; one run repeated.
- Triton's plateau rises with width (fault 6 above).
- The seed of a scan in a data set was a 32-bit word, which gives two of 10,000 scans the same seed with
  a probability of about 1 %. It is a 64-bit word now, and seeds and names are defined so that a scan
  does not depend on which other eyes, fields or presets a command names (7.1).
- Version 1's cache sizes, its sentence "both use the mean of four", and the unstated truncation of its
  Gaussian filters were wrong or open; corrected in 1.2, 3.1 and the head of section 3.

## 5. The capillary specification

`design/capillaries_spec.md` is still version 2 (06:52, md5 b8fdffc680a9d5591edd17c0da925373), the
version that the specification was already checked against. So there is no new interface to bring in.
What changed is on the instrument's side (section 12: Q3 the border; Q9 the Zeiss cut near the fovea;
Q22 no longer required; Q23 the field at any centre; Q24 networks to build on; Q25 not asked). What
still does not fit, as section 12 lists it:

1. the key of the cell-free layer in the JSON (the instrument reads `meta["flow"]["cell_free_layer_um"]`
   and takes 0.9 um with a note where it is absent);
2. its target K1 is stated for the published Topcon offsets, which the instrument does not use, and no
   target says where the intermediate bed lies;
3. the Zeiss rule cuts below the deep bed inside 0.9 mm, where K1 does not look;
4. speeds at the published level are specified and shown in a rig only; with them the 3 mm slabs are 10
   to 40 % too full;
5. the `temporal` field cannot be had for a 6 mm preset;
6. no network of that specification exists.

## 6. The last reading, as the engineer who has to build it

Read from the first line after the faults were answered. What was unclear and is fixed:

- 1.1: `write_dataset` did not have the options of the command (`slabs`, `legacy_networks`,
  `keep_networks`, `png_labels`, `fixation`, `mirror`, `eye_digits`), and its `fields` had no type one
  could pass.
- 1.2: which fine maps the scene keeps for the labels (also those of the cells above a slab), and their
  sizes.
- 2.1: why the border is what it is (the filter ends at 4 sigmas inside the grid).
- 3, head: the Gaussian filter and its truncation; that the capped ramp is the one formula that is not
  the one that ran.
- 3.2: the ramp, its accuracy by radius, and what the earlier rule did.
- 3.5: the strip rates of A3 are those of the training folder.
- 3.7: the guard of the fractional looks in float64; the `speckle_corr` row said "untested" where A4 ran
  it on every preset.
- 3.9: the slabs `all` were rendered and `retina` was not; which scans the real zone numbers of the
  comparison of the two laws are of.
- 3.11: the white per picture where black is not 0.
- 4.3: a cross reference (3.9, not 3.11).
- 5.1: `motion` is a factor on the strips too.
- 6.4: the floor of the noise level under a display gain; which centre lines; what the rule does not
  follow.
- 7.1 to 7.3: the seeds and names of the command; the clipping of the fixation offset; identifiers; what
  `run.json` holds and how its digest is made; the name of a harness set (no name of a directory).
- 9: T-A5 (zero where the two filters end, not "three sigmas"), T-A9, T-R1; T-A18 says which wrong
  chains the checkpoint catches and which it lets through.

## 7. What is still open

In the specification under 8.6 and section 11. The ones that the attack raised and that are not closed:

1. the plateau against the width on AngioVue and Triton (I23; R6 b);
2. grain against beading on Triton and PLEX Elite, and the beading 0.02 low at 3 mm on every device
   (R6 a; question 10);
3. constants per device: `looks_max` 8 and 12 on one instrument, B 0.50 and 0.55 where Su's bench has
   0.32 (R6 c; question 11);
4. the policy labels have not run; the share of the thin label inside the thick one may come out above
   0.6 (R11);
5. Triton's bright lines (R9), its slab correlation after removal, and the residue of P6 (8.6);
6. the 3 mm slabs are 10 to 40 % too full with saturated flow (R2), which the instrument must not be
   fitted on;
7. the networks of three tests are in a scratch directory (R19; question 12);
8. nothing is fitted on the development parts yet, and every start value is a single run (R18, R20).

## 8. What was read and written

Real pictures: only OCTAGON, AROMA and the Edmond controls were opened, and of ROSE-1 the 30 scans of the
training folder, for one measurement (A3), with `python -I -B`; numbers of the set only were stored
(`out/a3_plateau_place_angiovue_3mm.json`: slopes, medians by class of width, counts). For the tables of
the specification `scripts/tables.py` read the measuring judge's stored numbers of the real sets, of
ROSE-1 those of the 30 training scans, and stored medians, quartiles and counts (`out/real_development.json`).
No picture of a real set was written anywhere, and no UT-FSOCTA file was read. The pictures under
`answer_work/out/a4/` are rendered. Written: `design/instrument_spec.md`, `design/instrument_spec_v1.md`
(the copy), this file, and `judging_instrument/answer_work/` (the log, 16 scripts, the parts of the
specification with `build_spec.py`, which assembles them, and the numbers). Nothing in the repository or
in a designer's folder was changed. One process at a time; the largest took 1.35 GB.
