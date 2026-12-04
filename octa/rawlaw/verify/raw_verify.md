# Independent verification of `rawlaw/raw_answer.md`

3 December 2026, 18:11 to 19:03 UTC. Work folder `rawlaw/verify/` (`code/`, `out/`, `sheets/`, `log.md`). The
colleague's files were read and not changed. Nothing of the colleague's code is imported: the volume was read again
(three passes of 78, 34 and 106 s), the repeats aligned, the bands split and the estimates computed by `code/vlib.py`,
whose measures returned planted answers first (`code/vtest_synth.py`, 33 checks, all pass; two more planted cases
in `vq1b.py` and `vq4.py`). Depths and widths use the colleague's assumed scales (1.74 um per depth sample in
tissue, 5.35 um per A-line, 11.4 um per place).

## 1. The verdict in brief

**The measurements are sound. Three of the readings drawn from them do not follow.**

- Every number of the colleague's that I derived again came out again, mostly to the second decimal, from other
  code, other voxels and other choices: the law of one look, its CVs, the pairs that share a scan, the box of the
  model's cell, the correlation of a look along depth, the gain of the largest value over a lumen, the tail by
  calibre and its own grain, the slabs of static tissue. None hangs on the channel, the alignment of the repeats,
  the cropping, or which of two independent selections chose the voxels. The classes were not cut by the look
  that is described.
- **Does not follow from the raw volume: "keep D17, do not replace it by I1".** The measure behind it (the largest
  value over a stretch against one value) does not see a lumen: the same stretch gives the same gain in vessels of
  19 and of 47 um, in the tail 80 um under a vessel, and more in static tissue. On volumes built by the model's own
  laws it returns the same numbers under D17 and under I1. And a capillary's number hangs on a stretch chosen by
  hand: read at the height of a capillary's lumen (5 to 8 um) the same data give I1's number (1.1 to 1.5 draws),
  read at the 9 to 16 um that the answer chose they give D17's (1.6 to 2.5). The verdict may still be right for
  this instrument, for a reason the answer does not give: in a synthetic of mine (a pointer, not a measurement) a
  thin lumen reads 0.75 to 0.79 of the plateau when blood is five times as bright as the tissue beside it, as in
  this volume (D17: 0.69 to 0.78), and 0.57 to 0.67 when it is as bright as the tissue (I1: 0.52 to 0.68). The
  choice between D17 and I1 then turns on the brightness of blood against tissue and on the split of the
  spectrum: two things the model does not hold and a clinical device may have otherwise. It is open.
- **Does not stand as worded: "`scale_per_um` is not an instrument law (the data allow -0.002 to 0 per um)".**
  True for a plain projection of unmasked static tissue (reproduced). With a mask on weak signal, which is part of
  an instrument, the grain of the same floor can grow with the thickness: with a mask at 10 dB, which keeps a
  tenth to a quarter of the voxels, 1.3 times from 20 to 80 um with four bands and 1.9 times from 20 to 150 um with
  the full spectrum; a mask at 6 dB, which keeps half, does not do it with four bands.
- **Wrong as a general number: "the CV of a four-repeat device is 0.69 of its one-pair CV, not 0.58".** That is
  the three neighbouring pairs. With all six pairs of four repeats it is 0.55 to 0.61, which is the 0.58 the model
  part assumed. Which pairs a device uses is not known.
- What can go into the specification on this evidence: the form of the law of one look (Weibull, not log-normal),
  with all numbers fitted again afterwards, and a tail weight that rises with the calibre (tested here against
  the alternative of a tail spread sideways). What cannot yet: the choice between D17 and I1, the dropping of
  `scale_per_um`.

## 2. What I derived again (the three findings that would change the specification most)

### 2.1 The law of one look (D4 against I2)

Classes of my own (`code/vsel.py`). Wide vessels: the footprint is taken from the **tail** (four-band
decorrelation on the bright outer band, 150 um and more under the lumen: other voxels than the lumen's); the top
of the lumen per A-scan from the two neighbouring places alone (class Wn) or from the other pair (2,3) of the
place alone (class Wb); voxels 5 to 14 um under the top. The same top rule finds nothing in the avascular core
(0 of 1,159 A-scans). Wn: 4,692 A-scans, 28,152 voxels, 17.7 dB. The colleague's values in brackets.

| Estimator, one pair, one voxel | Mean | CV | Under half | Under a quarter | KS: Weibull / log-normal / gamma / closed speckle law |
|---|---|---|---|---|---|
| full spectrum | 0.2090 (0.2132) | 1.064 (1.049) | 0.459 (0.454) | 0.334 (0.327) | 0.105 / 0.224 / 0.099 / 0.015 (0.104 / 0.221 / 0.099 / 0.007) |
| 4 bands, the colleague's layout written anew | 0.2004 (0.2055) | 0.559 (0.553) | 0.201 (0.198) | 0.064 (0.063) | 0.006 / 0.075 / 0.034 (0.008 / 0.074 / 0.033) |
| 4 Hann bands side by side (my layout) | 0.1892 | 0.568 | 0.209 | 0.068 | 0.007 / 0.077 / 0.034 |
| 11 bands | 0.2028 (0.2072) | 0.455 (0.456) | 0.128 (0.128) | 0.024 (0.026) | 0.018 / 0.047 / 0.020; mean of two Weibull 0.011 (0.016 / 0.047 / 0.022; 0.010) |
| intensity ratio | 0.604 (0.610) | 0.468 (0.461) | 0.189 (0.184) | 0.089 (0.085) | none under 0.10 |
| amplitude ratio | 0.421 (0.427) | 0.587 (0.579) | 0.245 (0.241) | 0.119 (0.115) | 0.055 / 0.121 / 0.077 |
| complex difference, **no phase removal** | 10.5 noise amplitudes (9.7) | 0.610 (0.651); within voxel 0.541 (0.587) | 0.212 (0.228) | 0.062 (0.066) | gamma 0.011, mean of two Weibull 0.007, log-normal 0.059 (0.009, 0.009, 0.053) |

- **Other voxels.** Top from the other pair of the place (Wb): 4 bands 0.197, CV 0.570, Weibull 0.013, log-normal
  0.081. Only vessels of 25 um and more (Wn25): 0.2023, 0.554, 0.005, 0.073. Vessels that the colleague's mask does
  not hold (533 A-scans): 0.187, 0.589, 0.014, 0.086. By depth in the lumen: rows 1-2 under the top 0.178 and CV
  0.61; rows 3-8 0.201 and 0.56; rows 9-14 0.215 and 0.53.
- **What a cut would have done.** The same voxels picked by the look itself (>= 0.15): CV 0.34, nothing under half
  the mean. The colleague's classes show no such cut; the rule was kept.
- **Pairs.** Two that share a scan correlate with 0.282, 0.299, 0.301, 0.189 (full, 4 bands, 11 bands, intensity
  ratio; the colleague 0.274, 0.294, 0.291, 0.175); two that share none with 0.02 to 0.08. CV of the mean of the
  three neighbouring pairs 0.728, 0.387, 0.316, 0.306 (0.714, 0.381, 0.315, 0.299): worth 2.0 to 2.3 independent
  pairs. Complex difference: 0.403 and 0.213; three pairs 0.460 (0.472). **All six pairs of four repeats** (not in
  the answer): 0.644, 0.342, 0.255 (intensity ratio), 0.336 (amplitude ratio), which is 0.61, 0.61, 0.55, 0.57 of
  one pair and worth 2.7 to 3.4 independent pairs; complex difference 0.415 (0.68 of one pair: the brightness of
  the blood does not average out).
- **Law of the mean of three pairs,** 4 bands: mean of two Weibull 0.004, three 0.012, one 0.018, gamma 0.023,
  log-normal 0.046 (0.007, 0.011, 0.019, 0.021, 0.045). Of all six pairs (CV 0.342): mean of two Weibull 0.009,
  three 0.015, one 0.018, gamma 0.026, log-normal 0.047.
- **Band layouts** (CV; effective bands): 2 bands of a half 0.77; 3 of a third 0.63; 4 of a quarter 0.56 (3.7);
  6 and 8 overlapping quarters 0.48 and 0.46; 11 overlapping quarters 0.455 (5.7); 11 bands of an eighth 0.37
  (8.9). A single Weibull variate or the mean of two is the nearest law in every layout; the log-normal is the
  farthest in every layout (0.046 to 0.135).
- **What it hangs on: nothing I changed.** Channel 0 in place of channel 1: full spectrum 0.2103, CV 1.056, closed
  law 0.012. Both channels added: the same. Repeats not aligned along depth: 0.2101, 1.059, 0.013. Tomogram
  cropped to 240 samples before the split: 4 bands 0.2004, 0.559, Weibull 0.006. The dark file has no fixed
  pattern (its mean over A-lines lies 100 dB under its power), so the background handling is only a noise level.
- **The complex difference does not hang on the bulk phase in blood.** Two independent fields have the same
  |C2 - C1| whatever phase lies between them. Computed without any phase removal: the table's row. With a random
  phase offset and slope put on every A-scan and repeat: 0.606, 0.538, three pairs 0.456. The colleague's stated
  limit for this row ("the bulk phase could be removed only to a floor of 0.06") does not touch it.
- **From voxels to the model's cell** (within-voxel CV of box means, depth rows x A-lines): full spectrum 1.050,
  0.908 (2x1), 0.802 (3x1), 0.657 (5x1), 0.801 (1x2), 0.526 (3x3); 4 bands 0.539, 0.530, 0.519, 0.491, 0.408,
  0.330 (the colleague: 1.054, 0.922, 0.816, 0.676, 0.796, 0.527; 0.551, 0.546, 0.534, 0.511, 0.419, 0.348). The
  cell (3 x 1) holds 1.72 full-spectrum values and 1.08 four-band values (1.67, 1.06). New here, the law of the
  cell with one pair and with three pairs together (the colleague's "not done"): 4 bands, one pair: CV 0.543,
  Weibull 0.010, log-normal 0.070; three pairs: CV 0.375, mean of two Weibull 0.010, log-normal 0.052, and 0.7 %
  under a quarter of the mean where a log-normal has 0.01 %. 11 bands, three pairs: CV 0.308, mean of three
  Weibull 0.014, gamma 0.020, log-normal 0.037.

Reading: Q1 on wide lumens stands. The lower the CV, the less the form matters: at 0.31 the log-normal is 0.02
further off than the best law, at 0.56 it is 0.07 further off, at 1.06 it is 0.21 further off.

### 2.2 Looks against height, and the correlation of a look along depth (D17, I1, D1)

**The correlation along depth is reproduced** (`out/vq2.json`, F). Full spectrum 0.53, 0.154, 0.032: a new value
per 4.2 um (the colleague 4.2). Four bands 0.954, 0.844, 0.711, 0.580, 0.461: 18.8 um (18.2). Eleven bands 20.8 um
(20.3). Bands of a half and a third: 9.4 and 13.8 um. My four Hann bands: 28 um. It is the same under the vessel
(17.1 um) and in static tissue (16.5 um): a property of the band, not of blood.

**The gains over a lumen are reproduced** (the colleague's calibre bins and ridge pixels, my tops and estimates):
1.428, 1.631, 1.788, 1.873 for 19.4, 28.9, 37.5, 47.0 um with four bands, worth 2.6, 4.2, 6.3, 7.9 draws (the
colleague: 1.43, 1.65, 1.76, 1.84; 2.6, 4.5, 5.9, 7.3). With other estimators over the 37.5 um lumen: 1.59 (11
bands), 1.63 (4 Hann bands), 3.39 (full spectrum). So "1.76 against the specification's 1.74" is this one layout.

**But the gain is a function of the length of the stretch, not of the lumen** (sheet `v_checks.png`, panel a):

| Stretch from one row under the top | 5 um | 9 um | 16 um | 23 um | 30 um | 38 um | 47 um |
|---|---|---|---|---|---|---|---|
| vessels of 19.4 um | 1.05 | 1.18 | 1.36 | 1.48 | 1.57 | 1.67 | 1.78 |
| vessels of 28.9 um | 1.07 | 1.19 | 1.42 | 1.55 | 1.63 | 1.72 | 1.83 |
| vessels of 37.5 um | 1.06 | 1.19 | 1.42 | 1.57 | 1.68 | 1.79 | 1.87 |
| vessels of 47.0 um | 1.08 | 1.23 | 1.42 | 1.57 | 1.69 | 1.78 | 1.87 |
| under the vessels, from 78 um under the top (tail) | 1.12 | 1.24 | 1.42 | 1.56 | 1.66 | 1.75 | 1.82 |
| static tissue (avascular core), against its own single value | 1.07 | 1.27 | 1.69 | 2.09 | 2.39 | 2.65 | 2.87 |

A vessel of 19 um gives a stretch of 47 um a gain of 1.78, one of 47 um gives 1.87. The "looks of a lumen by its
height" (2.6 to 7.9 draws) lie on the diagonal of this table: the stretch was set equal to the en face calibre. Read as
draws, a stretch of L holds 0.4 + L / 6.9 um with four bands (1.1, 1.6, 2.5, 3.5, 4.5, 5.8, 7.1): at the height of
a capillary's lumen (5 to 8 um) that is 1.1 to 1.5 (I1 says 1.3), at the 9 to 16 um that the answer chose 1.6 to
2.5 (D17 says 2.3). The ratio "capillary over wide vessel" follows the choice. A stretch of that length over a whole
lumen of 37.5 or 47 um: 0.56 to 0.59 at 5 um, 0.64 to 0.67 at 9 um, 0.75 to 0.79 at 16 um, 0.83 to 0.87 at 23 um
(my stretches lie under the top of wide vessels, since the tissue does not matter; the colleague's own capillary
values give 0.61 to 0.64 at 5 um). The rules: 0.57 (I1 with I2), 0.71 (D17 with I2), 0.74 (the specification). So
the same data are on I1's side at one stretch and on D17's at another, and no stretch was measured: the answer
calls its 9 to 16 um "lumen and response" and an upper bound. The colleague's file
`out/q2_capillary_max.json` already holds the same fact: its static control has gains of 1.21, 1.38, 1.68, 1.94
where the capillary has 1.13, 1.25, 1.43, 1.57.

**Step 2 (e): the measures on volumes built by the model's own laws** (`code/vmodel.py`, `out/vmodel.json`: 5 um
cells, looks shared out by height, a cell reads the largest of its looks, 150,000 A-scans per case):

| Law, rule | Lumen | Looks | Independent values by the variance of the mean | Draws under the largest value | Largest value over the noise-free flow signal |
|---|---|---|---|---|---|
| log-normal 0.45, D17 / I1 | 6.5 um | 2.3 / 1.3 | 2.16 / 2.14 | 1.49 / 1.49 | 1.288 / 1.088 |
| | 20 um | 5 / 4 | 4.01 / 4.01 | 4.00 / 3.98 | 1.568 / 1.487 |
| | 40 um | 9 / 8 | 8.01 / 8.00 | 8.02 / 7.92 | 1.785 / 1.741 |
| Weibull 0.60, D17 / I1 | 6.5 um | 2.3 / 1.3 | 2.14 / 2.11 | 1.49 / 1.49 | 1.396 / 1.125 |
| | 20 um | 5 / 4 | 4.01 / 4.00 | 4.01 / 3.99 | 1.756 / 1.657 |
| | 40 um | 9 / 8 | 7.99 / 7.99 | 8.06 / 8.08 | 2.010 / 1.962 |

Both of the colleague's measures of looks return the same under D17 and under I1, at every height. (The reason:
both count in units of one cell's value, and under D17 one cell already holds its share of the extra look.) What
the rules differ in is the last column, the brightness against the noise-free flow signal; the raw volume does not
hold that signal for a capillary. The ratio capillary over wide vessel, measured as the answer measured it (gain
against one value): 0.654 (D17) and 0.657 (I1) with the log-normal law, 0.609 and 0.613 with the Weibull law. The
answer compared its measured 0.68 to 0.81 with 0.74, 0.71 and 0.57: those are the rules' brightness ratios, which
the measure does not return on model volumes. The comparison is fair only if one voxel of the data is exactly one
look of the model, and then it turns on the stretch that stands for a capillary (above).
The measure of the law does tell the laws apart (KS to a Weibull / a log-normal: 0.06 / 0.005 on log-normal volumes,
0.002 / 0.074 on Weibull volumes), so the result on Q1 is not touched.

**A pointer, synthetic only** (`code/vq5.py`, `out/vq5.json`): what speckle through this instrument gives for the
brightness of a thin lumen against a wide one under a largest-value projection over a slab of 150 um, when nothing
else is in the way. The lumen replaces the tissue, fills the beam across and has no tail; the tissue is static at
30 dB. Brightness over the plateau of a 47 um lumen:

| Lumen height | 5 um | 7 um | 9 um | 14 um | 21 um | 30 um |
|---|---|---|---|---|---|---|
| synthetic, 4 bands, blood 5 times as bright as tissue | 0.75 | 0.78 | 0.79 | 0.84 | 0.89 | 0.94 |
| synthetic, full spectrum, blood 5 times as bright | 0.65 | 0.70 | 0.72 | 0.80 | 0.87 | 0.93 |
| synthetic, 4 bands, blood as bright as tissue | 0.57 | 0.62 | 0.67 | 0.76 | 0.85 | 0.92 |
| synthetic, full spectrum, blood as bright as tissue | 0.59 | 0.63 | 0.66 | 0.77 | 0.85 | 0.92 |
| the specification: log-normal 0.45, D17 | 0.72 | 0.75 | 0.78 | 0.84 | 0.91 | 0.97 |
| Weibull 0.60, D17 | 0.69 | 0.72 | 0.76 | 0.83 | 0.90 | 0.97 |
| log-normal 0.45, I1 | 0.58 | 0.64 | 0.68 | 0.78 | 0.86 | 0.94 |
| Weibull 0.60, I1 | 0.52 | 0.59 | 0.65 | 0.76 | 0.86 | 0.93 |

With bright blood the response of a band (22 um) spreads the lumen's signal over more depth than the lumen has,
and D17's numbers are the near ones; with blood as bright as tissue I1's are. In this volume the blood of wide
vessels is 5 to 10 times as bright as the tissue under and beside it (structure 90 to 200 against 9 to 30). So the
answer's verdict may be right here, but through the reflectance of blood (which D15 keeps out of the model) and the
width of the bands, and a real capillary does not fill the beam across. A hypothesis; one synthetic.

**Step 2 (d): the calibre.** The en face calibre is good enough; better than the answer's own check suggests.
Aligned on my tops, the structure and the un-normalised moving power (mean squared amplitude difference) fall at
about 26, 31, 38 and 45 um under the top for the bins of 19.4, 28.9, 37.5 and 47.0 um (`out/vq2h.json`); inside the
lumen the moving power over the structure is 0.42 to 0.49 (0.429 for independent fields). The answer's "extent at
half height, 0.6 to 0.9 of the calibre" understates the lumen because the plateau rises with depth inside it
(structure 110 to 200 in the widest bin), so half height is reached late. My first algorithm made the same
mistake (24, 33, 37, 30 um); the profiles are the evidence. The same numbers support the lateral scale: with
10.7 um per A-line the lumens would be twice as wide as they are high.

### 2.3 The static floor over a slab (`scale_per_um`), and the tail by calibre

**Slabs of static tissue are reproduced** (avascular core of my own, 150 um about the thinnest point, 1,159
A-scans; level, grain = mean and SD over A-scans of the largest value of one pair):

| Thickness | 4 bands, plain | (the colleague) | 4 bands, voxels under 10 dB set to zero | Full spectrum, plain | Full spectrum, under 10 dB set to zero |
|---|---|---|---|---|---|
| 20 um | 0.190, 0.110 | 0.179, 0.106 | 0.066, 0.082 | 0.455, 0.240 | 0.063, 0.104 |
| 40 um | 0.287, 0.104 | 0.270, 0.104 | 0.077, 0.087 | 0.630, 0.188 | 0.071, 0.109 |
| 60 um | 0.332, 0.096 | 0.315, 0.098 | 0.094, 0.097 | 0.704, 0.156 | 0.086, 0.124 |
| 80 um | 0.361, 0.093 | 0.347, 0.094 | 0.121, 0.108 | 0.750, 0.135 | 0.113, 0.146 |
| 100 um | 0.371, 0.090 | 0.364, 0.090 | 0.167, 0.106 | 0.773, 0.122 | 0.169, 0.172 |
| 120 um | 0.375, 0.088 | 0.373, 0.088 | 0.188, 0.102 | 0.789, 0.114 | 0.220, 0.184 |
| 150 um | 0.378, 0.088 | 0.376, 0.088 | 0.202, 0.102 | 0.800, 0.108 | 0.280, 0.199 |

Plain: the level doubles and the grain falls by 20 % (the colleague: 17 %). With a mask at 10 dB (it keeps 9 to
25 % of the voxels) the grain **grows**: 1.32 times from 20 to 80 um with four bands (+0.5 % per um), 1.91 times
from 20 to 150 um with the full spectrum (+0.7 % per um). A mask at 6 dB (41 to 55 % kept) leaves the four-band
grain flat to 40 um and then falling, and makes the full-spectrum grain rise to 60 um (0.200 to 0.223). This is the
mechanism of the colleague's black point (a cut makes zeros, more tissue fills them), found one step earlier, in
the instrument. The renderer update's real figure (ring 1.8 times the pit's core) is inside what a mask gives here.

**The tail by calibre is reproduced on the axis** (four bands, my tail map, share of the lumen's excess over the
outer band under the bed, 0.0598): 0.48, 0.55, 0.68, 0.86 for 19.4, 28.9, 37.5, 47.0 um with the colleague's ridge
and calibre (SE 0.03 to 0.07; the colleague 0.50, 0.49, 0.70, 0.84); 0.34, 0.56, 0.74, 0.83 with a mask and width
of my own from the inner slab; 0.41, 0.43, 0.53, 0.59 over the colleague's whole mask (0.48, 0.48, 0.62, 0.69).
Ridge pixels chosen by the tail itself would have given 0.73, 0.71, 0.75, 0.90: a cut hides the trend, and the
colleague avoided it. **The tail has its own grain** (change from pair (0,1) to (2,3) of the lumen against the
same change under it, 3,371 A-scans, planted 1 / 0 / 0.5 returned 1.00 / 0.02 / 0.51): 0.013 and -0.006 (full
spectrum, 50 to 80 and 80 to 150 um under the top), 0.028 and 0.007 (four bands), -0.03 and -0.01 on the outer
band; SE 0.017. **Weak, or spread sideways?** A tail that is spread sideways has the same low axis value as a
weak one, so I tested it (`code/vq6.py`; planted: a top-hat of weight 0.6 blurred until its axis value is 0.50
returns 0.60). For vessels that cross the B-scans, so that the fast axis runs across them (29, 52, 116, 56 ridge
pixels): the tail is as wide as the vessel and no wider (21, 25, 30, 35 um at half height for 19.4, 28.9, 37.5,
47.0 um), and its integral across the vessel over the calibre is 0.47, 0.48, 0.61, 0.71. So the tail of a narrow
vessel is weak, not spread, and the weight does rise with the calibre: 0.43 to 0.89 on the axis, 0.47 to 0.71 over
the whole vessel (the colleague's whole-mask values: 0.48, 0.48, 0.62, 0.69). Beside the two narrow bins the
outer band reads 0.01 to 0.02 under the level under the bed (shares of -0.10 to -0.15 at 27 to 32 um from the
ridge); I did not look into why.

## 3. The other refutation attempts

- **(a) Cut classes.** None found. Two independent selections of mine and the colleague's give the same law
  (2.1). Where the choice does decide the number is the capillary class: with the neighbouring places and the
  other pair as judges, the look of pair (0,1) reads 0.67, 0.75, 0.83, 0.89 of the wide lumen at thresholds of
  0.08, 0.12, 0.16, 0.20, with CV 0.71, 0.66, 0.63, 0.61 (`out/vq3.json`, K). The answer's "scaled by 0.88 to
  0.92" and "a moving share of 0.3 to 0.4" describe the threshold. My class is cruder than the colleague's: at
  0.16 and 0.20 the same rule passes static voxels of the core at 37 % and 25 % of the rate of the bed.
- **(b) One look and the model's cell.** Holds for a full-spectrum device with 5 um cells only roughly (a cell is
  1.7 values), for a split in four it holds per cell (1.08 values) but cells are not independent of each other
  (a new value per 19 um): the answer says both. The translation of pairs to repeats depends on the pairs used
  (three neighbouring: 0.69; all six: 0.55 to 0.61).
- **(c) Corrections, cropping, channel.** No finding in the lumen hangs on them (2.1). In static tissue one number
  of mine seemed to differ and does not (`code/vq4.py`, `vq4b.py`). On the bright outer band of the core my
  four-band reading kept falling with the signal (0.048, 0.044, 0.036, 0.029 at 19.5 to 28.5 dB) where the answer
  has a floor of 0.050 to 0.044. The cause is the signal by which the voxels are sorted. I had sorted them by the
  voxel's own signal in the other two repeats, which in static tissue is the same speckle grain; sorted by the
  mean signal of the neighbouring places, as the colleague did, the floor is there: 0.053, 0.052, 0.052, 0.053 at
  16.5 to 25.5 dB (the answer: 0.059, 0.050, 0.048, 0.046), and 0.063 to 0.065 under the bed (0.062 to 0.066). The
  bed's share is 0.011 to 0.012, 5 to 6 % of full flow, in my class (the answer: 7 to 9 %). Lines lifted by bulk
  motion add 0.006 to 0.008 to every one of these readings; the answer's levels hold them.
- **(d) Calibre.** Good enough (2.2).
- **(e) The model's own laws.** The measures of looks cannot tell D17 from I1 (2.2); the measure of the law can
  tell D4 from I2.
- **The proposals together** (`out/vmodel.json`). The answer proposes the Weibull law, the looks of D17 and a
  correlation along depth, each by itself. Together, for 8 looks seen: plateau gain 1.74 (specification), 1.96
  (Weibull 0.60), 1.72 (and a correlation of 11 um), 1.56 (18 um); capillary over plateau 0.74, 0.71, 0.73, 0.79
  with D17 and 0.63, 0.58, 0.58, 0.62 with I1. So the unit V and the capillary's brightness both move with
  `speckle_depth_um`; the three have to be fitted together.
- **Scales.** The spectrum spans 125 bins above -30 dB, 0.42 of the transform (the answer's "0.43"; its "43 to 45
  bins at half power" beside it is 0.14 and only shares the digits). The pit is 2.3 to 2.4 times as wide in
  A-lines as in places, so a place is 2.3 times an A-line: this fits 5.35 x 11.4 um and equally the inventory's
  10.7 x 22.9 um, and it contradicts the authors' export aspect (2.4, 11.4, 11.4), which the answer quotes for the
  place only. What separates 5.35 from 10.7 um is the absolute size (pit, avascular zone) and the lumens being as
  high as they are wide (2.2). Still an assumption; the preprint would settle it.
- **Q5, from repeat to repeat** (`code/vpass3.py`, `vq7.py`; a third pass of 106 s; planted levels, change and
  line share returned: CV 0.194 and 0.219 for 0.196 and 0.218, ratio from the floor 2.32 for 2.29, line share
  0.043 for 0.05). Single-pair projections over the inner slab, pairs (0,1) and (2,3), pixels chosen from the rows
  before and after; level / CV between the pairs, the colleague's in brackets:

  | Projection of one pair | Wide-vessel axis | Capillary pixels | Between | Ratio capillary : wide | From the level between |
  |---|---|---|---|---|---|
  | largest, 4 bands | 0.453 / 0.202 (0.462 / 0.195) | 0.368 / 0.228 (0.382 / 0.218) | 0.320 / 0.255 (0.326 / 0.244) | 1.13 (1.12) | 2.58 (2.26) |
  | mean, 4 bands | 0.187 / 0.206 (0.187 / 0.195) | 0.133 / 0.245 (0.136 / 0.227) | 0.100 / 0.304 (0.101 / 0.280) | 1.19 (1.16) | 2.21 (2.10) |
  | largest, full spectrum | 0.844 / 0.109 (0.855 / 0.094) | 0.767 / 0.160 (0.781 / 0.149) | 0.707 / 0.208 (0.698 / 0.215) | 1.46 (1.58) | 3.05 (2.72) |
  | mean, full spectrum | 0.184 / 0.185 (0.185 / 0.175) | 0.131 / 0.245 (0.131 / 0.232) | 0.100 / 0.301 (0.096 / 0.294) | 1.32 (1.32) | 2.55 (2.37) |

  The absolute change is the same for both kinds of pixel (SD 0.091 and 0.084, largest of 4 bands; the colleague
  0.090 and 0.083). Reproduced. The ratio "from the level between" is fragile: a capillary pixel stands 0.047
  above that level in a single-pair picture, so 0.006 in a level moves the ratio by 0.3 (2.2 to 3.1 here, 2.1 to
  2.7 in the answer). Share of the scan line in the variance of one pair's picture: 0.031 (capillary pixels) and
  0.052 (between) for the largest value, 0.10 and 0.21 for the mean (the colleague: 0.026, 0.055; 0.10, 0.21); on
  the 359 wide-axis pixels my estimate has too few pixels per line to count (0.06 and 0.17 against 0.01 and 0.04).
  Lines lifted as a whole: 24 of 720 pairs in 21 of 240 places, at 0.157 against 0.061 (the colleague: 27 in 23,
  0.141 against 0.055); correlation of the level with the axial step -0.06 (-0.05). The lateral step was not
  derived again.
- **Repeats.** Amplitude correlation of neighbouring B-scans 0.93 within a place, 0.71 across: four repeats per
  place. Axial step between neighbouring repeats: median 0.47 samples, 90th percentile 1.11, largest 1.94 (the
  answer: 0.47, 1.10, 1.94).

## 4. The table of the answer, row by row

| Row | Verdict | Evidence, and the narrower wording where one is needed |
|---|---|---|
| D4, form of the speckle | stands, narrower | Log-normal: no (reproduced in every class, layout and box). Per A-scan: looks of neighbouring A-lines correlate with 0.16 (two hold 1.72 values). Narrower: drop "scaled by 0.88 to 0.92"; say "the best-seen capillary voxels read 0.83 to 0.92 of a wide lumen with CV 0.60 to 0.63; the factor follows the threshold of the class (0.67 to 0.89)" |
| I2, law of one look | stands, narrower | One pair: reproduced (Weibull 0.006; closed law 0.011 to 0.015). Narrower on P: "three neighbouring pairs are worth 2.1, all six pairs 2.7 to 3.4; P = 1 to 3 by the pairs a device uses". A gamma variate and the mean of three Weibull variates cannot be told apart at these CVs (0.002 to 0.004 on planted samples) |
| CV 0.60 (AngioVue) | stands, narrower | 0.56 (4 bands), 0.455 (11) reproduced. The range by the split is wider than "0.44 to 0.63": 0.37 (11 bands of an eighth) to 0.77 (2 bands) |
| CV 0.35 (Triton) | stands, narrower | 0.468 and 0.306 (intensity ratio), 0.587 and 0.392 (amplitude ratio) reproduced. With all six pairs 0.255 and 0.336: the range is 0.25 to 0.39 |
| CV 0.35 (PLEX Elite) | stands | 0.610 one pair, 0.541 within voxel, 0.460 three pairs, 0.415 all six pairs, without any phase removal. The stated limit (bulk phase) does not apply in blood; what does: the brightness of blood differs between voxels (CV of the four-repeat intensity 0.81), which a device's normalisation would change |
| Pairs of a place | stands, narrower | 0.28 to 0.30 and 0.02 to 0.08 reproduced. "0.69, not 0.58" holds for the three neighbouring pairs; all six pairs give 0.55 to 0.61 |
| D1, cells of 5 um | stands | 4.2, 18.8, 20.8 um reproduced; scaling with the band 9.4 and 13.8 um on the volume itself. Rider: a correlation along depth lowers the plateau gain (1.96 to 1.72 at 11 um), so it cannot be added alone |
| D17, looks of a lumen | **does not follow** | The numbers are right (1.43 to 1.87; 2.6 to 7.9 draws). The reading does not follow from them: the measure is a function of the stretch, the same in any vessel, in the tail and in static tissue; on model volumes it returns the same under D17 and I1; a capillary's count is I1's at the height of its lumen (1.1 to 1.5 draws at 5 to 8 um) and D17's at the 9 to 16 um that were chosen. A synthetic says which stretch is right depends on how bright blood is against tissue (2.2). What stands: "under a wide vessel a stretch of L holds 0.4 + L / 6.9 um draws of a four-band look, whatever the calibre" |
| I1, looks by height | **does not follow** | "By the variance I1's form holds": the measure gives 2.16 / 2.14, 4.01 / 4.01, 8.01 / 8.00 under D17 / I1, so it shows neither. "Do not replace D17 by I1 under the maximum", and "the data give dim capillaries through the law, not through fewer looks": not shown by the raw volume; open (with bright blood and a split in four the synthetic is on D17's side, with blood as bright as tissue on I1's) |
| `looks_max` = 8 | stands, narrower | No limit in blood: reproduced (moving power over structure 0.42 to 0.49 through the lumen; the structure rises inside it). Narrower: "6 to 7 draws for a lumen of 37 to 47 um" is the stretch function; in a slab the number is set by the slab's depth under the top of the vessel and by the band, not by the lumen |
| Tails (D8) | stands | Own grain: reproduced. Weight by calibre: reproduced on the axis (0.48, 0.55, 0.68, 0.86) and, for vessels that cross the B-scans, as the integral across the vessel over the calibre (0.47, 0.48, 0.61, 0.71); the tail is as wide as the vessel, so it is weak and not spread sideways. To say beside the number: the axis values are higher than the whole-vessel values for wide vessels. Under a capillary: not derived again |
| I3, trains | stands as "nothing follows" | Not derived again. The bounds (0.1 in CV, 7 %) rest on a capillary class whose CV runs from 0.61 to 0.71 with its threshold: do not quote them |
| I4 and D7, static noise | stands | Level of the largest value by thickness: reproduced (0.19 to 0.38). The floor by the mean signal of the neighbourhood: reproduced (0.052 to 0.053; the answer 0.044 to 0.050); under the bed 0.063 to 0.065; the bed's share 5 to 6 % in my class (the answer 7 to 9 %). To add: by the voxel's own signal the reading keeps falling (0.029 at 28.5 dB), and the lifted lines are 0.006 to 0.008 of every level |
| `scale_per_um` | **does not stand as worded** | Plain projection: reproduced (grain 0.110 to 0.088). But "not an instrument law, -0.002 to 0 per um" leaves out the instrument's mask: with voxels under 10 dB set to zero the grain grows by 0.5 to 0.7 % per um (1.3 to 1.9 times); a milder mask (6 dB) does not do it with four bands. Wording: "static tissue alone does not give it; a cut does, the device's mask on weak signal or the display's black point" |
| `speckle_corr` | stands | Looks 5.35 um apart correlate with 0.16; the value under a largest-value projection was not derived again |
| D6, flow response | stands for wide lumens | 0.2073, 0.2073, 0.2102 at 5, 10, 15 ms. Capillaries not derived again; their class holds the well-seen ones by construction |
| D3, overlap law | stands as "not tested" | The "moving share of 0.3 to 0.4" follows the class threshold |
| D9, bright lines | stands | 24 of 720 pairs in 21 places lifted by more than 4 robust SD (0.157 against 0.061); not with the axial step (-0.06). That they go with the lateral step, and the lateral steps themselves, were not derived again. Line share 0.03 to 0.05 (largest) and 0.10 to 0.21 (mean) reproduced for capillary and in-between pixels |
| D15, no reflectance | stands, with a hypothesis against one half | In blood: channel 0, 3.5 dB weaker, reads the same (0.2103 against 0.2090). In static tissue the reading falls with the signal. Against "keep for the flow term" (hypothesis, one synthetic, 2.2): the brightness of a thin lumen under a split spectrum depends on how bright blood is against the tissue beside it (at 7 um 0.78 of the plateau with blood five times as bright, 0.62 with blood as bright) |
| Frame-to-frame 2.1 | the numbers stand; the reading is a hypothesis | Ratios 1.13, 1.19, 1.46, 1.32 (the answer 1.12, 1.16, 1.58, 1.32); equal absolute change (0.091 and 0.084). "Counted from the level between capillaries" 2.2 to 3.1 (2.1 to 2.7): a fragile number (0.006 in a level moves it by 0.3). That the published 2.1 is such a number was not checked, as the answer says |

## 5. Faults

| # | Severity | Fault | Evidence | Remedy |
|---|---|---|---|---|
| 1 | A | "Keep D17; do not replace D17 by I1 under the maximum" (rows D17 and I1, the summary, Q2 "which rule fits") | Section 2.2: one curve against the stretch for every calibre, the tail and static tissue; identical returns of both measures on D17 and I1 volumes; the ratio capillary over wide vessel runs from 0.56 to 0.87 with the stretch that stands for the capillary (5 to 23 um), across the rules' 0.57, 0.71 and 0.74; the stretch was assumed, not measured | Withdraw both verdicts as findings of the raw volume; write "the raw volume does not decide between D17 and I1". Decide on the en face targets, or on a synthetic through an instrument (lumens of 5 to 8 um that do not fill the beam, the device's split, its static floor, blood as bright against tissue as the device sees it) read as brightness against a wide vessel; `code/vq5.py` is a first step of that |
| 2 | B | "`scale_per_um` is not a law of the instrument; the data allow -0.002 to 0 per um" | Section 2.3: with a mask at 10 dB the grain grows 1.32 times (four bands, 20 to 80 um; +0.005 per um) and 1.91 times (full spectrum, 20 to 150 um; +0.007 per um); with a mask at 6 dB it does not (four bands). The range holds only for an instrument without a mask | Reword as in section 4; test on real exports with the model's own mask and black point before the number is dropped or kept |
| 3 | B | "The CV of a four-repeat device is 0.69 of its one-pair CV, not 0.58"; "P = 1 to 2 for four repeats"; "range 0.30 to 0.39" | All six pairs: 0.61, 0.61, 0.55, 0.57 of one pair; worth 2.7 to 3.4 pairs; intensity ratio 0.255 | State the pairs assumed; give both |
| 4 | D | "A floor of 0.044 to 0.050 from 20 dB on" does not say by which signal | Reproduced by the mean signal of the neighbourhood (0.052 to 0.053). By the voxel's own signal there is no floor down to 0.029 at 28.5 dB. Lifted lines are 0.006 to 0.008 of each level | Say "by the mean signal of the neighbourhood, lifted lines included"; a model that draws static noise per voxel needs the other curve |
| 5 | C | "A capillary voxel's law is the wide-lumen law scaled by 0.88 to 0.92"; "a moving share of 0.3 to 0.4" | The factor runs from 0.67 to 0.89 with the threshold of the class | Quote as "best-seen voxels"; use no factor from it |
| 6 | D | Tail weight "1 - exp(-h / 32 um)" is fitted on axis values | The alternative (a tail spread sideways) was tested and is not it. Over the whole vessel the weight is 0.47, 0.48, 0.61, 0.71, on the axis 0.43, 0.58, 0.70, 0.89 (vessels across the B-scans) | Fit the function on whole-vessel values if the model lays the weight on the whole footprint (it then needs h0 of about 35 to 40 um) |
| 7 | C | "D17's numbers reproduce the measured gains (1.76 against 1.74)" | 1.59 with 11 bands, 1.63 with 4 Hann bands, 3.39 with the full spectrum | Say "with this split of four" wherever the agreement is quoted; it is said in the table, not in the summary |
| 8 | C | The three proposals (law, looks, correlation along depth) are each weighed alone | Together: plateau gain 1.96, 1.72, 1.56 for 0, 11, 18 um of correlation; capillary over plateau 0.71 to 0.79 (D17), 0.58 to 0.62 (I1) | Fit `speckle_cv`, `looks_max`, `overlap_b` and `speckle_depth_um` together |
| 9 | C | I3's bounds; the reading of the published 2.1 | A synthetic reference and a class set by a threshold; a published definition that was not read; the ratio from the floor moves from 2.2 to 3.1 with the classes | Keep as hypotheses; quote the ratio from the floor with its spread |
| 10 | D | "Range 0.44 to 0.63" for one pair with a split spectrum | 0.37 to 0.77 for splits worth 9 to 2 bands | Give the range with the number of bands |
| 11 | D | "Moving power at half height, 0.6 to 0.9 of the calibre" | The falling edge lies at 26, 31, 38, 45 um for 19.4 to 47.0 um | Replace the check by the falling edge; it supports the calibre |
| 12 | D | PLEX row: "moderate: the bulk phase could be removed only to a floor of 0.06" | The law in blood is the same with no phase removal and with a random phase put on | Name the brightness of the blood as the limit |
| 13 | D | "The spectrum fills 0.43 of the transform (width 43 to 45 bins at half power)"; the display aspect quoted for the place only | 125 bins above -30 dB are the 0.42; 43 bins are 0.14. The authors' aspect gives 11.4 um for the A-line too, which the pit's shape rules out | One clause each |

## 6. Before the specification is changed on the strength of this

1. **May go in:** I2's form for the law of one look (a Weibull variate, or the mean of two or three, at the CV of
   the estimator) in place of the log-normal law. It holds at the voxel and at the model's cell, with one pair and
   with three, in every layout and class tried. With it the plateau gain moves (1.74 to 1.96 at 0.60 and 8 looks),
   so `speckle_cv`, `looks_max` and `overlap_b` are fitted again in the same step.
2. **Must not go in as decided by the raw volume:** D17 kept against I1. Record it as open. The same for
   "capillaries get dim through the law, not through fewer looks". The synthetic of 2.2 says the answer turns on
   the brightness of blood against tissue and on the width of the bands; find both for the device (or fit the
   looks on the en face targets) before choosing.
3. **`speckle_depth_um` for split-spectrum presets:** the correlation along depth is real and follows the band
   width. Its value for a device is a fitted number (the split is not public), and it has to be fitted together
   with item 1 (fault 8).
4. **`scale_per_um`:** do not drop it. Write beside it that a cut produces it. Test whether the model's own mask
   and black point, with `scale_per_um` = 0, give the real ring-over-core figure of 1.8; only then decide.
5. **`tail_weight`:** may become a function of the calibre. Start values from this eye: 0.47, 0.48, 0.61, 0.71
   over the whole vessel and 0.43 to 0.89 on the axis for 19 to 47 um, 150 um and more under the vessel; about 1
   just under the lumen (not derived again). The present 0.61 was fitted on AngioVue pictures; fit the function on
   pictures again.
6. **Four-repeat presets:** state which pairs the preset stands for; the ranges are 0.25 to 0.39 (a ratio) and
   0.41 to 0.46 (a complex difference, six or three pairs).
7. **Read the preprint** (the colleague had HTTP 429): the scan geometry settles the lateral scale, on which every
   calibre, the beam of 8.4 um and the 32 um of the tail's function depend; and the licence of the data record, whose field
   came back empty.
8. Everything is one eye on one custom system with 8 to 13 dB in the inner retina. The forms carry; no number
   here is a preset's number.

## 7. Limits of this verification

- About 55 minutes of work, three passes over the volume. Derived again: Q1 (law, CVs, pairs, bands, cell, complex
  difference in blood), Q2 (correlation along depth, gains, heights), Q3 for wide vessels (share by calibre on the
  axis and across the vessel, own grain), Q4 (slabs; the outer band by signal), Q5 (change between pairs, line
  share, lifted lines). **Not derived again:** the bulk-phase removal and anything of the complex difference in
  static tissue; the authors' correction; the static reading by signal in the inner layers; the colleague's
  capillary classes and everything under a capillary; the lateral motion; Q6; the grain along the fast axis under
  a largest-value projection. Those are judged from the colleague's files.
- One eye, and my wide-vessel class is largely the same vessels (4,495 of my 5,543 footprint A-scans lie in the
  colleague's mask). An independent rule, not an independent sample.
- For the calibre bins I used the colleague's calibre and ridge, so that numbers can be held side by side; my own
  width was used for the tail only.
- My tops of the lumen jitter by about 4 rows (7 um) between the two ways of finding them; short stretches
  anchored at the top hold edge voxels (the gain of one row is 0.88).
- The model volumes of step 2 (e) are my reading of sections 3.2 and 3.7: flow signal 1, no overlap law, no static
  noise, `looks_max` only in the part on the proposals together. The reference code `chainm.py` was not run.
- The mask on weak signal (6 and 10 dB on the four-repeat intensity) is mine; no device's mask is known to me.
- The compact volumes of pass 1 hold the four-band value as its root in steps of 1/255 (used for the tail map, the
  capillary class and the outer band by signal; not for any law).
- The scales are the colleague's assumptions. I opened no paper and no web page; no clinical data set was opened.
- The intermediates (compact volumes, complex A-scans, 0.3 GB) were deleted at the end; pass 1 and pass 2 make
  them again in two minutes (`code/vpass1.py`, `vsel.py`, `vpass2.py`).

## 8. Files

`code/`: `vlib.py` (reading, alignment, bands, estimators, synthetic place, measures), `vtest_synth.py` (planted
answers), `vpass1.py`, `vsel.py`, `vpass2.py` (the two passes and the choice of classes), `vq1.py`, `vq1b.py` (Q1),
`vq2.py`, `vq2h.py` (Q2, Q4 slabs, the cell), `vq3.py` (tail by calibre, capillary class by threshold), `vq4.py`,
`vq4b.py` (own grain of the tail, outer band by signal), `vq5.py` (six pairs; the synthetic pointer on thin lumens), `vq6.py` (the tail across vessels), `vpass3.py` and `vq7.py` (Q5),
`vmodel.py` (step 2 e), `vsheet.py`, `vrun.sh`.
`out/`: `vtest_synth.json`, `vq1.json`, `vq1b.json`, `vq2.json`, `vq2h.json`, `vq3.json`, `vq4.json`, `vq4b.json`, `vq5.json`, `vq6.json`, `vq7.json`,
`vmodel.json`, `vscale.json`, the logs, `sel.npz`, `enface.npz` and `enface_pairs.npz` (classes, maps, single-pair projections). `sheets/v_checks.png`.
`log.md`: the running log.

Data: Jie T, Ruiz Lopera S, Bouma BE, Uribe-Patarroyo N. OCTA mini-dataset: phase-unstable fovea. figshare 2026,
https://doi.org/10.6084/m9.figshare.30334420.v1 (the record states no licence; the project inventory first recorded MIT, which is the licence of
the authors' code: corrected 3 December; the notice stays with
the authors' code in `data/_repos/cindy-jth__FC-OCTA/LICENSE`). Sources opened by me: none beyond the project's
own files (the specification sections 0, 3.2, 3.7; `model_answer.md` I1 and I2; `update_draft.md` section 4; the
authors' `RunFCOCTA.m` for the use of the display aspect, read as text).
