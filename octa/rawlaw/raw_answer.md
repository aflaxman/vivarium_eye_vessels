# The laws of the instrument model held against a raw complex volume

Experiment `rawlaw`, 3 December 2026, 16:47 to 18:15 UTC. One volume: the MGH FC-OCTA mini-dataset (Jie, Ruiz
Lopera, Bouma, Uribe-Patarroyo; figshare 10.6084/m9.figshare.30334420.v1; the record states no licence: the "MIT" that
the project inventory first recorded is the licence of the authors' code; corrected 3 December), a healthy fovea, custom swept-source system, 240 places x 4 repeats x 448 A-lines x 300 depth samples
x 2 polarisation channels. All estimates were written here (`code/`); the authors' MATLAB was read as text only.
Every measure returned a planted answer on synthetic complex data before it was read on the volume
(`code/test_synth.py`, 35 checks; the planted cases at the head of `code/q23_analyse.py`). Classes of voxels were
never chosen by the look that is described: they come from the places before and after, from the other pair of
repeats, or from anatomy.

This tests the FORM of each law on one custom system. No number here is a preset's number.

Words used. *Look*: the estimate of one voxel from one pair of repeats. *Full spectrum / 4 bands / 11 bands*:
amplitude decorrelation 1 - mean over bands of 2 A1 A2 / (A1^2 + A2^2); my bands are Gaussian, each a quarter of
the spectrum wide; four stand side by side (worth 3.7 independent bands on the volume), eleven overlap (worth 5.6).
*Wide lumen*: 53,389 voxels inside vessels of 25 to 60 um. *Full flow*: 0.2146 = 1 - pi/4, what two independent
speckle fields give. Depths are um in tissue (1.74 um per sample, assumed: see Q0).

## The table: one row per assumption that could be tested

| Assumption | What the model assumes | What the raw data say | What follows for the specification | How sure |
|---|---|---|---|---|
| **D4, form of the speckle** | per cell and A-scan, multiplies the flow signal, before the maximum over a slab, log-normal | Multiplying: yes (a capillary voxel's law is the wide-lumen law scaled by 0.88 to 0.92; KS 0.013 to 0.05 after scaling; CV 0.60 against 0.55). Per A-scan: yes (looks 5.35 um apart correlate with 0.14; grain of a largest-value picture 0.06 at 5.35 um, -0.02 at 10.7 um). Per cell of 5 um: only without a split spectrum (see D1). Log-normal: no, for no normalised estimate (KS 0.05 to 0.22; of the real values under a quarter of the mean it has a third with the full spectrum, an eighth with 4 bands, a twenty-fifth with 11) | keep "per A-scan, multiplying, before the maximum"; change the law (I2); give split-spectrum presets a correlation along depth | firm for this volume; the law of full-spectrum looks is speckle theory and carries to any device |
| **I2, law of one look** | mean of P Weibull variates at CV c; P = 1 for one pair, 3 for four repeats | One pair, 4 bands: one Weibull variate, KS 0.008 (shape 1.88; CV 0.553; under half 0.198, under a quarter 0.063; log-normal 0.138 and 0.008). One pair, full spectrum: exactly the closed law 1 - 2 sqrt(t(1 - t)), t uniform (KS 0.007 unscaled; CV 1.04; 45 % under half the mean); no family of the three is near (KS 0.10 to 0.22). Mean of the 3 pairs of 4 repeats: one Weibull (full spectrum 0.015; intensity ratio 0.019; amplitude ratio 0.007), mean of two (4 bands 0.007; three: 0.011); complex difference: gamma 0.015, log-normal 0.020 | keep the Weibull family; make P a fitted shape, not "repeats less one": 1 for one pair, 1 to 2 for four repeats (the three pairs share scans and are worth 2.1). For an un-normalised complex difference a log-normal or gamma law at its CV is as good | firm on the form; P is a weak parameter (KS differs by 0.01 between P = 1, 2, 3) |
| **CV 0.60** (AngioVue: one pair, split spectrum) | 0.60 | Wide lumen: 0.55 (4 bands), 0.46 (11 overlapping bands). Capillary voxels: 0.60 and 0.52. Noise rows: 0.53 | keep 0.60 as a start value; a number to be fitted, range 0.44 to 0.63 by how many bands the device's split is worth (5.6 to 3.7) and whether the voxel holds static tissue | the range is firm for these two splits; the device's own split is not public |
| **CV 0.35** (Triton: a ratio, 4 repeats) | 0.35 | Intensity ratio 1 - min/max: 0.46 for one pair, 0.30 for the three pairs; amplitude ratio: 0.58 and 0.385. (An amplitude decorrelation without split would be 1.05 and 0.71: the verification's 0.70 to 0.85 belongs to that form, not to a ratio.) | keep; 0.35 lies between the two ratio forms. A number to be fitted, range 0.30 to 0.39; law: one Weibull variate (shape about 3.7 at 0.30), skewed to the left for one pair | firm that a ratio gives such a CV; which ratio the device computes is assumed |
| **CV 0.35** (PLEX Elite: complex difference, 4 repeats) | 0.35 | plain 0.65 for one pair and 0.47 for three (0.59 for one pair with differences between voxels taken out; Rayleigh would be 0.52); it also carries the brightness of the blood | a number to be fitted, range 0.43 to 0.47 at the voxel (0.43: the one-pair value without differences between voxels, times the measured fall for three pairs); 0.35 is low; law gamma or log-normal | moderate: the bulk phase could be removed only to a floor of 0.06 here |
| **Pairs of a place** (the model part took them as independent) | independent | pairs that share a scan correlate with 0.27 to 0.29 (0.18 for the intensity ratio, 0.34 for the complex difference); pairs that share none with 0.02 to 0.08. Three pairs = 2.1 independent ones (CV 0.381 for 0.319) | say so in the text of I2; the CV of a four-repeat device is 0.69 of its one-pair CV, not 0.58 | firm; agrees with the verification (0.27; 0.41) |
| **D1, cells of 5 um** (one look per cell) | every 5 um of depth is a new look | Along depth one look is correlated 0.53, 0.15, 0.03 at 1.7, 3.5, 5.2 um (full spectrum): a new value per 4.2 um. With 4 bands 0.95, 0.83, 0.69, 0.56, 0.44: a new value per 18 um (11 bands: 20 um; complex difference: 7.5 um). The resolution is 5.3 um, a band tomogram is 4.1 times coarser | keep 5 um cells for devices without a split spectrum. For a split-spectrum preset give the looks a correlation along depth: here its full width at half height is 15.7 um, which a Gaussian `speckle_depth_um` of 11 um makes (half the band resolution of 22 um); for a device whose bands have 15 to 20 um that is 7 to 10 um. The specification's own E3 found a correlation over 18 um to fit ridges and beading better | firm here; the scaling with the band width is speckle theory (synthetic: 4.0, 8.9, 12.4, 16.5 um for 1, 1/2, 1/3, 1/4 of the spectrum) and agrees with the volume at the two widths run |
| **D17, looks of a lumen** | 1 + h / 5 um (6.5 um: 2.3; 35 um: 8) | Under the largest-value projection, which is how the model uses looks: a stretch of depth L is worth 1.3, 1.6, 2.3, 3.1 draws at 5, 9, 16, 23 um with 4 bands and 2.2, 3.4, 5.9, 8.4 with the full spectrum, in a capillary as in a wide lumen; a whole lumen 2.6, 4.5, 5.9, 7.3 draws at 19, 29, 37.5, 47 um with 4 bands (h / 6.5 um) and 8.1 to 23.9 with the full spectrum (h / 2 um). A capillary's stretch (lumen plus response) is 9 to 16 um: 1.6 to 2.3 draws with 4 bands | keep D17. Its numbers reproduce the measured gains of the maximum with four bands: largest over a lumen of 37.5 um is 1.76 times one value (the specification's plateau gain for 8 looks: 1.74), and a capillary's gain over a wide vessel's is 0.68 to 0.81 (the specification: 0.74). The length per look is per device: about 6 um with a spectrum split in four, 4.5 um split in three, 2 um without split | moderate: one system; calibre from the en face width; capillary depth known from the neighbours only |
| **I1, looks by height** | max(1, h / 5 um) (6.5 um: 1.3) | By the variance of the mean along depth I1's form holds: independent values in a lumen = 0.2 + h / 4.1 um (full spectrum; 4.9, 7.3, 8.6, 11.6 at 19 to 47 um), 1.55 to 2.26 with 4 bands; a capillary's 9 um hold 1.16 four-band values. Under the maximum it does not (row above): correlated neighbours still raise a maximum | do not replace D17 by I1 under the maximum: with I1 and I2 together a capillary's gain over a wide vessel's is 0.57, with I2 and the looks of D17 0.71, measured 0.68 to 0.81. If capillaries are to be dimmer and more broken, the data give that through the law of the look (I2) and its CV, not through fewer looks | moderate (as D17) |
| **`looks_max` = 8** ("an A-scan sees the first 8 looks of blood and nothing deeper") | a sharp limit inside blood | No limit up to 47 um: the structure at the bottom of the lumen is as strong as at its top (signal over noise 136 against 128), the draws grow straight to 7.3 (4 bands) and 24 (full spectrum). What the limit was built for is in the data all the same: the plateau of a largest-value projection does not rise with the calibre (0.435, 0.444, 0.453, 0.450 from 19 to 50 um), and under a wide vessel there is tail and nothing else. The reason is another: under every wide vessel the estimate stays at the lumen's level, so every wide vessel offers the slab the same number of values | keep the behaviour; describe it as a model of the device's output, not of the light. A test "a slab under a wide vessel reads 0 before the tail is added" is right only together with the tail. With the Weibull law of I2 at 0.60, 8 looks give a plateau gain of 1.96 where lumens of 37 to 47 um have 1.76 to 1.84 (6 to 7 draws): fit `looks_max` again with the law | firm for 1040 nm and vessels up to 50 um; at 840 nm blood absorbs more: not tested; nothing wider than 60 um in this field |
| **The tails** (D8; `tail_weight` 0.61 for every vessel; a second speckle of its own) | a copy at 0.61 of what the vessel could have shown, with its own grain | Own grain: yes (change from pair to pair of the lumen against the same change under it: correlation -0.05 to 0.02 for three estimators; inside the lumen, upper against lower half, 0.04 to 0.25). Weight: not one number. Right under a wide lumen (10 to 40 um) 0.91 to 1.06 of the lumen's excess; on the static bright outer band 150 um and more below: 0.50, 0.49, 0.70, 0.84 for vessels of 19, 29, 37.5, 47 um (axis); 0.48 to 0.69 over the whole vessel; under a capillary 0.23 to 0.26 at most. 1 - exp(-h / 32 um) describes the band values to 0.07 | keep the second speckle. Change the weight to a function of the calibre (start: 1 - exp(-h / 32 um); 0.61 is what vessels of 30 to 40 um do) and, if deep slabs right under trunks matter, of the depth under the vessel. An un-normalised estimate needs the reflectance as well (0.2 to 0.3 of the plateau 20 um under the lumen, 0.04 to 0.11 from 60 um on, and 1.3 to 2.3 times the lumen's mean power on the bright outer band) | firm for the own grain and for the rise with calibre; the two-parameter picture (calibre, depth) is from one eye; the removal step of 3.9 was not tested |
| **I3, red cells in single file** | trains along a capillary, new at every repeat | The test along a capillary could not be made (see Q6). At the voxel: the change of a capillary voxel from pair to pair is what speckle of static tissue plus moving blood gives (within-voxel CV 0.597 against 0.593 with 4 bands; 1.13 against 1.14 full spectrum). What capillary voxels have above speckle (plain CV 0.63 against 0.59) is the same in both pairs of a voxel: voxels that differ, not time | nothing follows for or against the trains; they are not needed to explain one look. An upper bound: a term new at each repeat adds under 0.1 to a CV of 0.6; looks that find no moving cell are under about 7 % | the bound is rough (it leans on a synthetic reference to 0.02 in CV); the question on 10 to 40 um is open |
| **I4 and D7, the static noise** (the largest of K values with Laplace or normal tails; K grows as a straight line with the thickness; the mean follows the reflectance) | level and grain from one scale; more tissue, more K | A static voxel reads by its local signal: 0.155 (4.5 dB), 0.106 (10.5 dB), 0.059 (16.5 dB), then a floor of 0.044 to 0.050 from 20 dB on (4 bands), where noise alone would give 0.004 to 0.02. Its law is wide (CV 0.65 at 4.5 dB to 1.2 to 1.5 from 20 dB on). Under the capillary bed the bright outer band reads 0.062 to 0.066: the bed leaves 7 to 9 % of full flow on all that lies under it. Over a slab the largest value rises from 0.18 (20 um) to 0.38 (150 um), flattening; the mean stays | keep "largest of K, K with the thickness" (the level does rise as a largest of more values). Note beside Gao's line: the raw static reading FALLS as the reflectance rises (0.155 to 0.044); a background that rises with the signal, as the specification takes from Gao, can then only come from the device's mask on weak signal, which was not modelled here. Add to I4: part of the floor in the ring is the dim tail of the bed itself, which has the bed's pattern | firm for the forms; the levels belong to this system (low signal, a source that is not phase-stable) |
| **`scale_per_um`** (the scale of the static noise grows with the thickness) | grain grows with thickness | It does not, in static tissue: the grain (SD over A-scans) of the largest value over a slab falls from 0.106 to 0.088 between 20 and 150 um (-0.15 % per um); of the largest of the 3-pair mean from 0.076 to 0.059; a mean projection loses grain as the root of the thickness. Synthetic static tissue does the same (0.098 to 0.075 from 20 to 200 um) | do not read `scale_per_um` as a law of the instrument; the data allow -0.002 to 0 per um for one. One thing that does give it was tested on the volume: a black point. With 40 % of the 20 um slab black the grain of what is shown is 1.24 times as large at 40 um and 1.12 times at 120 um; with 60 % black 1.5 to 1.6 times from 60 um on (as a straight line +0.001 to +0.005 per um, but it rises in the first 20 to 40 um and then stops). A second candidate, not tested: the thicker slab holds more of the dim signal of the bed | firm for "static tissue does not do it" and for "a black point does part of it"; whether that is what real exports show was not tested |
| **`speckle_corr`** (0.15, 0.5, 0.1 along the fast axis) | fitted | From the beam alone: 0.06 at 5.35 um and 0 at 10.7 um for a largest-value projection (beam 8.4 um FWHM, as the model's 8.6); 0.02 across places | at a pitch of 10 um the speckle of the beam gives 0: whatever a preset needs is interpolation, merging or filtering of the device; say so beside the number | firm |
| **D6, flow response** (saturated in nearly every capillary at 5 ms) | saturated | The mean does not grow with the time between the repeats (5, 10, 15 ms): wide lumen 0.212, 0.212, 0.215; capillary voxels 0.177, 0.179, 0.180 | keep | firm for the capillaries that the neighbours show (the well-seen ones); slow ones may be missing from the class |
| **D3, overlap law** (s = m / (B (1 - o) + o)) | Su's form | Not testable directly (no lumen sizes under 18 um). The same form comes out of synthetic speckle in the ratio p of moving to static power: p / (p + 0.17 to 0.28). Capillary voxels read 0.79 to 0.92 of a wide lumen, which is a moving share of 0.3 to 0.4 of the voxel's signal | keep; nothing against it | weak (synthetic, plus one mean) |
| **D9, bright lines of bulk motion** | events per volume | 27 of 720 pairs (3.75 %) in 23 of 240 places lift the static band more than 4 SD (2.6 times its usual level); they are the pairs with a lateral step (correlation 0.65), not the axial ones (-0.05). Only 1 to 5 % of the variance of a largest-value picture of one pair is a shift of whole scan lines (4 to 21 % of a mean picture) | keep the form (a line as a whole, lateral motion). The rate is this subject without tracking, not a device's | firm for this volume |
| **D15, no reflectance of a layer anywhere** | none | At this signal level the reflectance is in everything that is not blood: static tissue reads 0.155 at 4.5 dB and 0.044 at 28 dB, and a voxel without signal reads full flow (0.212). In blood it is not: lumen 0.213, the dim tissue under wide vessels (5 dB) 0.20, rows of pure noise 0.212 | keep for the flow term; the static term needs the local reflectance (as D7 has it), and any un-normalised preset (PLEX) needs it in the tail | firm for this volume, whose inner retina has 8 to 13 dB in one channel; what a clinical device has there was not measured |
| **Frame-to-frame variation 2.1** (target held against the model's 1.5 to 1.6) | capillary pixels vary 2.1 times as much as wide vessels | Between two pairs that share no scan, per en face pixel: 1.12 (largest, 4 bands), 1.16 (mean), 1.58 (largest, full spectrum). Counted from the level between the capillaries: 2.26, 2.10, 2.72. The absolute change is the same for both (SD 0.083 and 0.090) | no new term for capillaries is asked for by this number; compare with the published one only after the model's display (hypothesis: the 2.1 is the black point) | moderate: pairs of one place, not frames of whole volumes |

## Q0. What the volume is

Files: `code/h5info.py`, `q0_look.py`, `stage1_reduce.py`, `q0_stage1_stats.py`, `stage2_maps.py`, `stage3_vessels.py`,
`q0_levels.py`; `out/q0_look.json`, `out/q0_stage1_stats.json`, `out/q0_levels.json`; sheets `q0_*.png`.

- **File.** `tomRaw` (2, 960, 448, 300) complex single precision, HDF5 with gzip, file order (channel, B-scan,
  A-line, depth). `tomDark` (2, 1, 2048, 300): the blocked-sample measurement.
- **Repeats: verified.** The complex correlation of neighbouring B-scans is 0.84 to 0.93 for three steps and 0.37
  to 0.40 for every fourth: 240 places of four consecutive repeats (B-scans 4y to 4y + 3). Neighbouring places are
  independent speckle: in the bright static outer band the full-spectrum decorrelation between a place and the next
  is 0.28 (0.2146 for independent fields; 0.07 between repeats).
- **Channels.** The two polarisation channels of one receiver (the authors' `nPolChs = 2`). Channel 1 is 3.5 dB
  stronger. Their fields are correlated with 0.895: the same speckle with independent noise, not two looks. Looks
  here are of channel 1 alone, as a device with one detector has them.
- **Depth.** The spectrum along depth fills 0.43 of the transform (width 43 to 45 bins of 300 at half power, 62 to
  64 at a quarter; 49 dB down outside). With a sweep of 100 nm about 1040 nm that is 2.34 um per sample in air, the
  2.4 of the authors' display aspect. **Assumed: 2.4 um per sample in air, 1.74 um in tissue (n = 1.38).** The
  anatomy agrees (fovea, inner limiting membrane to pigment epithelium 110 samples = 191 um; it would be 264 um
  with 2.4 um in tissue). If this is wrong, every depth here scales with it.
- **Across.** **Assumed: 9.2 degrees is the whole field; 0.2975 mm per degree (eye of average length): 2.74 mm**;
  512 A-lines per B-scan (448 in the file) give 5.35 um per A-line, 240 places give 11.4 um per place (the 11.4 of
  the display aspect). The file covers 2.40 x 2.74 mm. The inventory's quotation "estimated at 5.5 x 5.5 mm2" would
  double both; three things are against it: the avascular zone is round and 0.6 to 0.7 mm wide at this scale (1.3
  to 1.5 mm at the other), the retina still thickens 1.15 mm from the pit's centre, and the depth over which a
  vessel's moving signal extends (17 to 33 um) matches the en face calibres at this scale (19 to 47 um). If it is
  wrong, the calibres double; the depth laws do not change.
- **Speckle size** (static bright voxels, channel 1). Along depth the field correlation is 0.932, 0.748, 0.515,
  0.303, 0.151, 0.066 at lags 1 to 6: full width at half height 6.14 samples, so the intensity response has a FWHM
  of 3.07 samples = 5.3 um in tissue (7.4 um in air; the paper: 8.1). One independent value of an intensity-like
  quantity per 4.63 samples (8.1 um). Across: 0.575, 0.161, 0.029 at 1 to 3 A-lines: w0 = 1.34 A-lines = 7.2 um,
  beam FWHM (one pass) 8.4 um, 1/e^2 diameter 14 um (the paper's "13 um"). The beam is the model's (8.6 um).
- **Time between repeats.** About 5 ms by the paper (100 kHz, 512 A-lines). Not in the file; not checked.
- **Noise.** Rows 0 to 24 are above the retina in every B-scan: 74.16 and 73.35 dB in channels 0 and 1, steady over
  the volume, 1.6 to 1.8 dB above the dark measurement. The noise is band-limited along depth exactly as the signal
  is, so it is correlated along depth like speckle; it is independent between A-lines. In the vitreous over the pit
  it is the same down to 10 rows above the retina (0.90 to 1.00 of rows 0 to 24): no pedestal of the bright layers.
- **Signal over noise by layer** (both channels, mean of the 4 repeats, mean over the volume): 22.5 dB in the nerve
  fibre layer, 5.6 to 16 dB through the layers below it down to the outer nuclear layer, 21 to 27 dB from the
  ellipsoid zone to the pigment epithelium. [The values layer by layer are left out of this copy.] Channel 1 alone
  is 1.8 dB higher. This is a low signal for angiography: one pair of repeats does not show a capillary (Q5, Q6).
- **Phase.** Between repeats the phase of an A-line is uniform in its offset and has a slope along depth of SD
  0.034 rad per sample (99th percentile 0.17): the system is phase-unstable, as its title says. A straight line
  per A-line (slope from the peak of the transform of the capped products, then a weighted fit, choroid left out)
  removes it to a floor: the complex decorrelation of bright static tissue is then 0.064 in the avascular core
  where the noise alone gives 0.002; before the removal it is 1.0. The amplitude estimates, which need no phase,
  have a floor of the same size, so most of it is not a phase fault (Q4).
- **Pictures.** `sheets/q0_structure_bscans.png` (three B-scans with the surfaces), `q0_enface_structure.png`,
  `q0_enface_angiogram.png` (complex decorrelation with the noise taken off, box of 3 x 3, 3 pairs, both channels,
  mean over the inner slab: a macular angiogram with a round avascular zone, radial arterioles and venules of 18 to
  60 um, a capillary mesh, and bright lines of bulk motion), `q0_enface_angiogram_plain.png` (the plain 4-band
  amplitude decorrelation: mostly noise outside wide vessels), `q0_enface_outer_tails.png` (the outer nuclear layer,
  which has no vessels: the picture of the vessels above it), `q0_depth_profiles.png`.

## Q1. The law of one look (I2 against D4)

Files: `code/q1_pass.py`, `q1_analyse.py`; `out/q1_one_look.json`; sheet `q1_one_look.png`.

**Classes.** Wide lumen: A-scans of the wide-vessel mask (segmented on the rows before and after), eroded by one
A-line; top of the lumen where the mean of the two neighbouring places first holds 0.45 for four rows; rows 3 under
the top to 0.6 of the calibre; all six pairs of repeats usable. Capillary voxels: 25 um from wide vessels, outside
260 um from the centre, inner slab, 10 dB or more, both neighbouring places at 0.45 or more (class Cn, 101,852
voxels), or both at 0.35 and the other outer pair of the place at 0.5 (class C, 150,688). The same two rules inside
the avascular core pick 7 and 18 voxels (0.0002 of its voxels), so noise does not fill these classes. Static: the
avascular core. Noise: rows 2 to 24.

**One pair, one voxel, wide lumen:**

| Estimator | Mean | CV (with differences between voxels taken out) | Skewness | Under half the mean | Under a quarter | Which law |
|---|---|---|---|---|---|---|
| amplitude decorrelation, full spectrum | 0.2132 | 1.049 (1.038) | 1.16 | 0.454 | 0.327 | the law of speckle: 1 - 2 sqrt(t(1 - t)), t uniform (0.2146, 1.040, 1.15, 0.450, 0.322), KS 0.007 without any scaling. Gamma 0.099, Weibull 0.104, log-normal 0.221 |
| the same, 4 bands | 0.2055 | 0.553 (0.539) | 0.64 | 0.198 | 0.063 | one Weibull variate, KS 0.008 (0.73, 0.195, 0.057); mean of two 0.024; gamma 0.033; log-normal 0.074 (1.77, 0.138, 0.008) |
| the same, 11 bands | 0.2072 | 0.456 (0.438) | 0.62 | 0.128 | 0.026 | mean of two Weibull 0.010; one or three 0.016; gamma 0.022; log-normal 0.047 (1.47, 0.085, 0.001) |
| intensity ratio 1 - min/max | 0.6103 | 0.461 (0.453) | -0.47 | 0.184 | 0.085 | none (0.10 to 0.16): bounded above and skewed to the left; mean 2 - 2 ln 2 |
| amplitude ratio 1 - min/max | 0.427 | 0.579 | 0.14 | 0.241 | 0.115 | not held against the laws for one pair |
| complex difference, plain | 9.7 noise amplitudes | 0.651 (0.587) | 1.54 | 0.228 | 0.066 | gamma or mean of two Weibull 0.009; log-normal 0.053 |
| complex difference over the intensities | 0.797 | 0.709 (0.694) | 0.44 | 0.315 | 0.170 | none under 0.058 |

The ratio of two independent looks of one voxel (which does not depend on the level of the voxel): SD of its
logarithm 0.947 with 4 bands (Weibull of that CV 0.938; log-normal 0.714), 2.93 with the full spectrum (Weibull
1.88; log-normal 1.21); beyond a factor 3 in 22 % and 62 % of the voxels.

**Bands.** 1.05, 0.55, 0.46 for one, four, eleven bands; the within-voxel CVs give 3.71 and 5.62 effective bands.

**Pairs** (CV of the mean of the pairs):

| Estimator | one pair | two that share a scan | two that share none | three (four repeats) | three if they were independent | correlation of two that share a scan / share none |
|---|---|---|---|---|---|---|
| full spectrum | 1.049 | 0.842 | 0.750 | 0.714 | 0.606 | 0.274 / 0.021 |
| 4 bands | 0.553 | 0.445 | 0.400 | 0.381 | 0.319 | 0.294 / 0.048 |
| 11 bands | 0.456 | 0.366 | 0.334 | 0.315 | 0.263 | 0.291 / 0.075 |
| intensity ratio | 0.461 | 0.355 | 0.331 | 0.299 | 0.266 | 0.175 / 0.035 |
| complex difference | 0.651 | 0.531 | 0.502 | 0.472 | 0.376 | 0.341 / 0.188 |

**Neighbouring voxels** (lumen at least 5 samples under the top, calibre 35 um and more; CV of the box mean, depth
samples x A-lines):

| | 1 x 1 | 2 x 1 | 3 x 1 | 5 x 1 | 1 x 2 | 1 x 3 | 3 x 3 | 5 x 3 |
|---|---|---|---|---|---|---|---|---|
| full spectrum | 1.054 | 0.922 | 0.816 | 0.676 | 0.796 | 0.670 | 0.527 | 0.440 |
| 4 bands | 0.551 | 0.546 | 0.534 | 0.511 | 0.419 | 0.358 | 0.348 | 0.335 |

The model's cell (5 um of depth at one A-scan; the beam is the same here) is the 3 x 1 box: it holds 1.67
independent full-spectrum values (CV 0.82) and 1.06 four-band values (0.53). Two A-lines 5.35 um apart hold 1.75.

**Against the verification.** Its Monte Carlo: 0.52 pure blood with four independent bands (here 0.54 to 0.55 with
bands worth 3.7); 0.60 with static power twice the moving (capillary voxels: 0.60); 0.42 for three pairs that share
scans (0.38); 0.70 to 0.85 for one band and four scans (0.71); 0.31 to 0.36 for eleven independent bands (0.44 to
0.46: eleven overlapping bands are worth 5.6, not eleven). Its own first look at this volume (section 2.6: 0.61
with four bands, 1.27 full spectrum, 0.27 between pairs that share a scan, 0.41 and 0.86 for three pairs): its
"flow" class held wall and static voxels, which is why its one-pair values are higher than the pure lumen's.
(The launch note said nobody had opened the volume; that section had.)

**Capillary voxels against wide vessels.** Mean 0.92 (full), 0.88 (4 bands), 0.87 (11 bands) of the wide lumen for
class C and 0.83 for Cn; CV 1.09, 0.60, 0.52 (Cn 1.16, 0.63, 0.55); under half 0.47, 0.23, 0.18; under a quarter
0.34, 0.08, 0.04. After scaling to the same mean the two laws differ by KS 0.013, 0.032, 0.051. So: the look of a
capillary voxel is the wide-vessel look scaled down by about a tenth and a little wider, as a voxel with a static
share must be (synthetic speckle with a moving share of 0.39 of the signal: CV 0.575, under a quarter 0.066). These
are the cores of well-seen capillaries (the neighbours had to show them); a voxel at a capillary's edge reads less.

**Time.** Nothing grows with the time between the two repeats (5, 10, 15 ms): wide lumen 0.212, 0.212, 0.215;
capillary voxels 0.177, 0.179, 0.180; static core 0.138, 0.144, 0.147.

**How it carries over.** The law of a full-spectrum look in blood is speckle theory: it holds on any device. With a
split spectrum the Weibull form and a CV of 1.04 over the root of the effective bands hold; how many bands a
commercial split is worth is not public. The ratio and the complex difference are my readings of "a ratio method"
and "complex optical microangiography"; a device that normalises or averages differently has another CV, which is
why these stay fitted numbers. What a device does between its voxels and its export (interpolation, merging of
volumes, filters) is not in this volume.

## Q2. The looks of a lumen by its height (I1 against D17)

Files: `code/q23_analyse.py`, `q2_cap_pass.py`, `q2_cap_max.py`, `q23_sheets.py`; `out/q2_q3.json`,
`out/q2_capillary_max.json`; sheets `q2_looks_by_calibre.png`, `q2_q3_depth_profiles.png`, `q2_wide_vessels.png`.

**Calibre.** From the en face width at half height (picture of the rows before and after, smoothed by 4.5 um), less
12 um of blur in quadrature: 18 to 60 um, bins 15-25, 25-35, 35-45, 45-60 um (medians 19.4, 28.9, 37.5, 47.0 um;
140, 137, 234, 113 axis A-scans). How good: about 5 um either way; nothing under 15 um can be sized at 5.35 x 11.4
um. The lumen's height is taken as the calibre (round lumen). The only check in depth: the un-normalised moving
power extends over 17, 19, 33, 28 um at half height, 0.6 to 0.9 of the calibre. The lower edge of a lumen cannot be
seen in a normalised estimate at all (Q3).

**Over what depth the flow signal extends.** A normalised estimate: from the top of the lumen to the pigment
epithelium, whatever the calibre (0.19 to 0.23 everywhere under the top; full flow is 0.21). The moving power: the
lumen (above), then 0.18 to 0.30 of the plateau 20 um under it and 0.04 to 0.11 from 60 um on.

**Independent values** (two independent pairs of each voxel; variance of one value over variance of the mean along
depth; planted: 30 independent rows give 30.4, an AR(1) series of 0.6 gives 8.03 for 8.0):

| Calibre (um) | 19.4 | 28.9 | 37.5 | 47.0 | rule |
|---|---|---|---|---|---|
| full spectrum | 4.9 | 7.3 | 8.6 | 11.6 | 0.2 + h / 4.1 um |
| complex difference | 2.7 | 4.0 | 5.8 | 7.2 | h / 6.2 um - 0.4 |
| 4 bands | 1.55 | 1.99 | 2.23 | 2.26 | about 1 + h / 40 um here; one per 18 um in long stretches |
| D17: 1 + h / 5, at most 8 | 4.9 | 6.8 | 8 | 8 | |
| I1: max(1, h / 5), at most 8 | 3.9 | 5.8 | 7.5 | 8 | |

A synthetic lumen without a tail gives the same (2.1, 5.5, 13.0 full-spectrum values in 7, 21, 52 um; 1.1, 1.7, 3.6
four-band values), so this is speckle and the instrument's response, nothing of blood.

**What the largest value is worth** (mean of the largest over the mean of one value, read as a number of
independent draws from the single-voxel law; planted: the largest of 8 exponentials reads 7.8):

| | 5 um | 9 um | 16 um | 23 um | lumen of 19.4 | 28.9 | 37.5 | 47.0 um |
|---|---|---|---|---|---|---|---|---|
| 4 bands, about a capillary | 1.30 | 1.63 | 2.33 | 3.10 | | | | |
| 4 bands, inside wide lumens | 1.31 | 1.67 | 2.45 | 3.30 | 2.6 | 4.5 | 5.9 | 7.3 |
| full spectrum, about a capillary | 2.16 | 3.37 | 5.86 | 8.38 | | | | |
| full spectrum, inside wide lumens | 2.20 | 3.51 | 6.22 | 9.12 | 8.1 | 12.1 | 16.9 | 23.9 |

**Which rule fits.** Two different questions have two answers. For the variance of a mean over the lumen: I1's form
(no extra look; one value per 4.1 um with the full spectrum, one per 18 to 20 um with four bands). For the largest
value over the lumen, which is what the model's projection takes: one and more with the length, D17's form, with a
length per look of 6.5 um (four bands) or 2 to 2.6 um (full spectrum); neighbouring samples that are correlated
still raise a maximum.

**The model's rules against the measured gains** (`code/q2_gain_models.py`, `out/q2_gain_models.json`). Gain of the
largest value, four bands, one pair: lumens of 19.4, 28.9, 37.5, 47.0 um: 1.43, 1.65, 1.76, 1.84; a capillary's stretch
of 9 or 16 um: 1.25, 1.43. The specification's `looks_gain` for 8 looks: 1.74 (log-normal, 0.45); Weibull at 0.60:
1.96; at 0.55: 1.87. Capillary over wide vessel: measured 0.68 (9 um over a 47 um lumen) to 0.81 (16 um over 37.5
um); the specification as written (2.3 against 8 looks, log-normal 0.45) 0.74; I2 with the looks of D17 0.71; I1 and I2
0.57. So the specification's gains were right with the wrong law, and I1 takes the capillary below what is measured.
(Only the lumen is counted here. A slab also takes the tail under a wide vessel, whose values are as high: over the
whole inner slab the largest value of one pair is 0.45 on wide vessels, 2.2 times one value.)

**What a capillary of 5 to 8 um holds.** Its signal stands over 9 to 16 um of depth (lumen and response; moving
power at half height 17 um, an upper bound because its depth is known from the neighbours only). In 9 um: 1.16
independent four-band values and 2.4 full-spectrum values by the variance; under the maximum 1.6 draws (2.3 over
16 um) with four bands and 3.4 (5.9) with the full spectrum. One value at its centre is 0.79 to 0.81 of one value in
a wide lumen; the largest of 9 samples 0.81 to 0.85.

**How it carries over.** The lengths scale with the width of the band. A synthetic lumen of pure flow through the
instrument, one band of 1, 1/2, 1/3, 1/4, 1/6 of the spectrum: a new independent value per 4.0, 8.9, 12.4, 16.5, 25.1 um
and, under the maximum, a draw per 2.0, 3.1, 4.5, 6.0, 9.7 um; the volume gave 4.2 and 18 um, and 2 and 6.5 um, for
1 and 1/4. These are for a resolution of 5.3 um and scale with it. A device that splits a 5 um resolution in three
then has a new value per 12 um and a draw per 4 to 4.5 um under the maximum: the model's 5 um cell is right for
it under the maximum. A device without split and with 6 to 8 um resolution: 5 to 6 um and 2.3 to 3 um. The curve is
speckle theory checked at two points on the volume; the split of a commercial device is assumed.

## Q3. Under a vessel

Files: `code/q23_analyse.py`, `q3_tail_share.py`, `q3_cap_tail.py`; `out/q2_q3.json`, `out/q3_tail_share.json`,
`out/q3_capillary_tail.json`; sheets `q3_tail.png`, `q3_capillary_tail.png`.

- **Size, wide vessels, normalised estimate.** Just under the lumen (10 to 40 um) 0.91 to 1.06 of the lumen's
  excess over static tissue, for every calibre from 19 to 47 um. In the dim layers further down the noise alone
  reads 0.15 to 0.17, so the tail is read on the static bright outer band (24 to 27 dB), 150 to 230 um under the
  vessel: 0.131, 0.139, 0.167, 0.184 (four bands) for 19.4, 28.9, 37.5, 47.0 um, against 0.0626 away from wide
  vessels and 0.20 to 0.22 in the lumen: 0.50, 0.49, 0.70, 0.84 of the lumen's excess on the axis, 0.48 to 0.69 over
  the whole width of the vessel. 1 - exp(-h / 32 um) describes it (RMS error 0.07).
- **Un-normalised estimate.** The moving power follows the reflectance: 0.18 to 0.30 of the plateau 20 um under the
  lumen (the structure is 2.5 to 3.5 times weaker there: the shadow), 0.04 to 0.11 from 60 um on, 0.02 to 0.03 in the outer
  nuclear layer, and 1.3 to 2.3 times the mean power of the lumen on the bright outer band (ellipsoid zone to pigment
  epithelium: 120 to 135 noise powers against 53 to 97 in the lumen).
- **Capillaries.** Against static A-scans matched in depth and signal the excess 30 to 75 um under a capillary is
  0.23 to 0.26 of the excess at the capillary (full spectrum; 0.28 to 0.32 with four bands, whose response is 22 um
  long), and 0.07 to 0.14 in moving power. This is an upper figure: capillaries of deeper beds are in it. Seen from
  the other side, the bright outer band under the capillary bed reads 0.062 to 0.066 where the avascular core's
  reads 0.044 to 0.050: the bed as a whole leaves 7 to 9 % of full flow.
- **The lumen's fluctuation seen again, or new?** New. The change from pair (0,1) to pair (2,3) of the mean over
  the lumen against the same change 10 to 30, 40 to 80, 90 to 150 um under it (vessels of 35 um and more):
  correlation -0.02, -0.02, -0.01 (full spectrum); 0.02, 0.01, -0.03 (four bands); -0.05, -0.04, -0.04 (complex
  difference). The tail's looks along depth are correlated as the lumen's are (a new value per 4.1 and 17 um).
- **From which calibre does a vessel hide what lies under it?** In a normalised estimate every vessel of the mask
  (19 um and more) hides what lies within about 100 um under it: the estimate is at full flow there and a capillary
  cannot add to it. On the outer band a vessel of 19 to 29 um leaves half of the contrast, one of 47 um a sixth. A
  capillary hides nothing (it leaves a quarter of its excess at most). Between 8 and 18 um nothing was measured.
- **The model.** "An A-scan sees the first 8 looks" is not what the light does here: there is flow signal through
  the whole lumen and under it. What the rule produces together with the tail (a plateau that does not rise with
  the calibre; under a wide vessel a deeper slab holds the tail and nothing else) is what the data show. The tail
  of 3.8 has the right kind of grain (its own) and a weight that should rise with the calibre.
- **How it carries over.** The own grain and the rise with calibre are geometry and speckle and should hold
  generally. The numbers are for 1040 nm and this beam; at 840 nm blood attenuates more. A device that masks voxels
  of low structure or weights by it shows less tail right under a vessel than a normalised estimate has. The
  removal of 3.9 was not tested.

## Q4. Static tissue and noise (I4)

Files: `code/q4_static.py`, `q4_pedestal.py`; `out/q4_static.json`; sheet `q4_static_floor.png`.

**By the local signal** (static classes chosen by anatomy alone; channel 1; one pair):

| Local signal over noise | Avascular core: full spectrum | 4 bands | Noise alone (synthetic static tissue, same code) | Outer band under the capillary bed: full spectrum | 4 bands |
|---|---|---|---|---|---|
| 4.5 dB | 0.165 | 0.155 | 0.144 | | |
| 7.5 dB | 0.149 | 0.131 | 0.110 | | |
| 10.5 dB | 0.127 | 0.106 | 0.079 | | |
| 13.5 dB | 0.109 | 0.088 | 0.053 | 0.114 | 0.067 |
| 16.5 dB | 0.087 | 0.059 | 0.033 | 0.099 | 0.066 |
| 19.5 dB | 0.070 | 0.050 | 0.020 | 0.083 | 0.062 |
| 22.5 dB | 0.055 | 0.048 | 0.012 | 0.079 | 0.064 |
| 25.5 dB | 0.051 | 0.046 | 0.007 | 0.076 | 0.063 |
| 28.5 dB | 0.043 | 0.044 | 0.004 | 0.070 | 0.062 |

- Rows without signal read full flow: 0.2118 (full spectrum), 0.2122 (4 bands), CV 1.05 and 0.53. Only a mask on
  the structure keeps them out of a picture.
- Static tissue does not come down to the noise curve; from 20 dB on it stays at a fifth of full flow. As speckle
  that changes between repeats this is a field correlation of 0.93 to 0.97 (from the four-band values). It does not
  grow with the time between the repeats as a drift would, and the axial steps do not predict it. Hypothesis: the
  sweeps of a source that is not phase-stable differ; not tested. A clinical device may have less of it.
- The intensity ratio in static tissue (by the voxel's own signal, measured in the other pair): 0.55 at 4.5 dB, 0.45
  at 10.5 dB, 0.29 at 19.5 dB, 0.21 at 28.5 dB, against 0.61 in blood: a ratio has less contrast between blood and
  static tissue than an amplitude decorrelation (0.165, 0.100, 0.038, 0.022 against 0.213).
- The complex difference of a static voxel: 1.6 to 6.4 noise amplitudes from 0 to 31 dB (noise alone: 1.25),
  against 9.7 in a wide lumen: it grows with the brightness of static tissue.
- **The authors' correction** (written for a bin of voxels as the ensemble: g = 1 - sum|dC|^2 / sum(I1 + I2),
  corrected g (1 + 1/snr), A1C = sqrt(1 - |g|)): on synthetic unchanged speckle it returns 0.00 to 0.05 at every
  signal level where A1C reads 0.68 (at -1.5 dB) to 0.03 (at 31.5 dB): it works as claimed. On the core: 0.53 to
  0.39 at 7.5 dB, 0.35 to 0.28 at 13.5 dB, no change from 20 dB on (0.31 falling to 0.16): it takes off the noise
  and leaves the floor.

**Slabs of static tissue** (avascular core, 1,479 A-scans, from 10 um under the inner limiting membrane; level =
mean over A-scans, grain = SD over A-scans):

| Thickness | Largest of one pair, 4 bands | Mean of one pair | Largest of the 3-pair mean | Largest, one pair, full spectrum | Synthetic static tissue (10 dB), largest of one pair |
|---|---|---|---|---|---|
| 20 um | 0.179, grain 0.106 | 0.106, 0.072 | 0.160, 0.076 | 0.413, 0.240 | 0.207, 0.098 |
| 40 um | 0.270, 0.104 | 0.127, 0.059 | 0.233, 0.073 | 0.593, 0.202 | 0.257, 0.093 |
| 60 um | 0.315, 0.098 | 0.139, 0.052 | 0.266, 0.068 | 0.673, 0.171 | 0.283, 0.089 |
| 80 um | 0.347, 0.094 | 0.147, 0.046 | 0.290, 0.064 | 0.730, 0.143 | 0.304, 0.085 |
| 100 um | 0.364, 0.090 | 0.148, 0.041 | 0.302, 0.062 | 0.760, 0.128 | 0.319, 0.082 |
| 120 um | 0.373, 0.088 | 0.141, 0.037 | 0.308, 0.060 | 0.781, 0.117 | 0.332, 0.080 |
| 150 um | 0.376, 0.088 | 0.127, 0.035 | 0.309, 0.059 | 0.795, 0.110 | 0.347, 0.079 |
| 200 um | (the core is too thin) | | | | 0.363, 0.075 |

**Level only, or grain as well?** Level only. The floor of a largest-value projection doubles from 20 to 150 um and
flattens (+0.09 from 20 to 40 um, +0.08 from 40 to 80 um, +0.03 from 80 to 150 um); its grain falls by 17 % (-0.15 % per um). A mean projection
keeps its level and loses grain as one over the root of the thickness. So `scale_per_um`, a grain that grows with
the thickness, is not a property of static tissue, noise and speckle; per um the data allow -0.002 to 0.

**A black point does part of it** (`code/q4_black_point.py`, `out/q4_black_point.json`; the same slabs of the core,
largest of one pair, a black point taken off and what falls under it set to zero, the black point set so that a
given share of the 20 um slab is black):

| Black share of the 20 um slab | grain at 20 um | 40 um | 60 um | 80 um | 120 um | black share at 40 / 60 um |
|---|---|---|---|---|---|---|
| none | 0.104 | 0.104 | 0.097 | 0.094 | 0.087 | 0 / 0 |
| 0.2 | 0.094 | 0.102 | 0.096 | 0.094 | 0.087 | 0.03 / 0 |
| 0.4 | 0.078 | 0.097 | 0.095 | 0.094 | 0.087 | 0.12 / 0.03 |
| 0.6 | 0.057 | 0.083 | 0.089 | 0.092 | 0.087 | 0.30 / 0.12 |

So where the thin slab is partly black (real pictures: 0.3 to 0.4 of the avascular zone), a thicker slab shows a
grainier floor: 1.1 to 1.25 times at a black share of 0.4, 1.5 to 1.6 times at 0.6. The growth comes in the first 20
to 40 um and then stops; it is not a straight line in the thickness. Whether this is what the real exports do was
not tested. A second candidate, also not tested: the thicker slab holds more of the dim signal that the bed leaves
(7 to 9 % of full flow under it, patterned like the bed).

**How it carries over.** The forms (noise term that falls with the signal, a floor, a largest-value level that
rises with the logarithm of the thickness, a grain that does not rise) are statistics and carry. The levels do not:
this system has 8 to 13 dB in the inner retina and a source that is not phase-stable.

## Q5. From repeat to repeat

Files: `code/q5_repeats.py`, `q7_enface_extras.py`, `q0_stage1_stats.py`; `out/q5_repeats.json`,
`out/q7_enface_extras.json`.

Per en face pixel, single-pair projections over the inner slab, pairs (0,1) and (2,3) (no common scan); level / CV
between the pairs:

| Projection of one pair | Wide-vessel axis | Capillary pixels | Between capillaries | Ratio capillary : wide | The same counted from the level between capillaries |
|---|---|---|---|---|---|
| largest, 4 bands | 0.462 / 0.195 | 0.382 / 0.218 | 0.326 / 0.244 | 1.12 | 2.26 |
| largest of a 3 x 3 box | 0.344 / 0.157 | 0.274 / 0.179 | 0.226 / 0.205 | 1.14 | 2.23 |
| mean, 4 bands | 0.187 / 0.195 | 0.136 / 0.227 | 0.101 / 0.280 | 1.16 | 2.10 |
| largest, full spectrum | 0.855 / 0.094 | 0.781 / 0.149 | 0.698 / 0.215 | 1.58 | 2.72 |
| mean, full spectrum | 0.185 / 0.175 | 0.131 / 0.232 | 0.096 / 0.294 | 1.32 | 2.37 |

("Capillary pixels": the brightest fifth of the picture of the rows before and after, 25 um from wide vessels;
"between": its dimmest fifth.) As measured on the estimate the ratio is 1.1 to 1.6, the model's range; counted from
the floor it is 2.1 to 2.7, the published figure. The absolute change is the same for both kinds of pixel.

- **Scan lines.** Share of the variance of the picture of one pair that is a shift of whole lines: 0.026 (capillary
  pixels), 0.055 (between), 0.010 (wide vessels) for a largest-value projection; 0.10, 0.21, 0.04 for a mean
  projection. So of what breaks a line of this picture, one part in twenty to forty runs along the B-scan (motion
  or sampling); the rest is within the line (speckle, noise, blood).
- **Lifted lines.** 27 of 720 pairs in 23 of 240 places are lifted as a whole (static band at 0.141 against 0.055).
  They go with the lateral step of the pair (correlation 0.65; 70 % of them moved by more than 1.6 um against 3.6 %
  of all pairs), not with the axial one.
- **Bulk motion between neighbouring repeats.** Axial: median 0.82 um, 90th percentile 1.9 um, largest 3.4 um.
  Lateral (in the B-scan): median 0.33 um, 90th percentile 0.89 um, largest 10.7 um; 4.4 % of the repeats were
  moved by a whole A-line. Motion across the B-scans cannot be measured from the pairs.
- **Grain.** Largest-value projection, change between two independent pairs: correlation 0.06 / -0.02 / -0.01 at
  5.35 / 10.7 / 16 um along the fast axis on wide vessels and 0.02 across places. CV over the pixels of wide
  vessels: 0.189 for one pair and 0.133 for two independent pairs (4 bands), 0.096 and 0.068 (full spectrum).
  The plateau does not rise with the calibre (0.435 to 0.453 from 19 to 50 um).
- **How it carries over.** The rates are one subject without tracking. That a lifted line is lateral motion, and
  that the grain of the beam is uncorrelated at a pitch of 10 um, should hold on any device with such a beam.

## Q6. Red cells in single file (I3)

Files: `code/q6_trains.py`; `out/q6_trains.json`.

The data did not allow the test that was asked. A capillary that runs within one B-scan is not seen in the
neighbouring places (11.4 um away and 20 ms later), so it would have to be found in the other pair of its own
place, and one pair does not show a capillary reliably at this signal level (0.274 on capillary pixels against
0.226 between them, with a change of 0.05 from pair to pair). I did not try with weaker criteria.

What could be done is the same question at one voxel. Synthetic tissue with a static and a moving share, through
the instrument: the mean of the four-band estimate is 0.215, 0.202, 0.191, 0.170, 0.150, 0.091 for a moving share of
1, 0.6, 0.5, 0.3, 0.2, 0 of the signal, and the CV 0.52, 0.54, 0.56, 0.60, 0.63, 0.80. The capillary classes sit at a
share of 0.31 to 0.39, and their change from pair to pair is the speckle value there: within-voxel CV 0.597 against
0.593 (four bands), 1.13 against 1.14 (full spectrum), 0.519 against 0.487 (eleven bands; the synthetic's eleven
bands are worth 6.2 and the real ones 5.6, the same gap as in the pure lumen). What the plain CV has above that
(0.63 against 0.59) is the same in both pairs of a voxel: voxels with different static shares.

So at one voxel and 5 ms nothing has to be added to speckle. This bounds the trains' effect on one look (under 0.1
in CV; under about 7 % of looks without a moving cell; both rough) and says nothing about 10 to 40 um along a
capillary. A gap must be longer than the beam plus the travel between the repeats (about 15 um) to give an empty
look, so trains of the published spacing are not excluded.

## Limits

- One volume, one eye, one visit, one custom system at 1040 nm with a source that is not phase-stable. No clinical
  device, no preset number.
- Low signal: 8 to 13 dB in the inner retina in one channel. One pair of repeats does not show a capillary; every
  capillary class leans on the neighbouring places and so holds the well-seen cores of capillaries that cross the
  B-scans. Capillaries that run within a B-scan, and slow ones, are under-represented.
- The scales are assumed: 2.4 um per sample in air (1.74 um in tissue with n = 1.38); 9.2 degrees as the whole
  field (5.35 um per A-line, 11.4 um per place). The preprint could not be opened (HTTP 429, four tries), so its
  numbers are the inventory's quotations; its "5.5 x 5.5 mm2" disagrees with my lateral scale (Q0).
- The time between repeats (5 ms) is the paper's; the file does not hold it.
- The calibre is an en face width less an assumed blur; nothing between 8 and 18 um could be sized; the largest
  vessels are 50 to 60 um. The lumen's height is the calibre by assumption.
- The top of the ellipsoid zone hops to the pigment epithelium at the very centre of the pit (20 samples), so the
  relative depths inside the avascular core are compressed there; the classes of the core are static either way.
- The cropping to 300 samples: the noise is known from 25 rows only (enough: 10^7 samples), the roll-off and any
  depth dependence of the noise beyond the dark file's are not; the choroid is cut at about 100 um; the spectrum
  along depth is known to 1/300 of the transform, which is enough for bands of a quarter. 448 of 512 A-lines.
- The static floor of this system (a fifth of full flow) is in every number of static tissue and of capillary
  voxels; a phase-stable device would have a lower one.
- The estimators are my readings of three published kinds of method, per voxel. What a device does after that is
  not here.
- Compact volumes (Q4 slabs, Q5) hold the amplitude ratio in steps of 1/255 and the four-band value as the root in
  steps of 1/255; means are not affected beyond the third decimal.

## Not done

- The preprint was not read.
- Q6 along a capillary; trains on 10 to 40 um.
- Frames of whole volumes (one volume): the published 2.1 was held against pairs of one place.
- The removal of tails (3.9), the display, the merging of volumes: nothing after the voxel and the plain projection.
- The slab floor of the un-normalised complex difference (its compact volume was deleted to stay under 1 GB), and
  slabs of 200 um (the core is 157 to 226 um thick).
- Vessels of 8 to 18 um; vessels wider than 60 um; a lumen height measured in depth.
- Looks for a box of the model's cell together with several pairs (the two were measured apart).
- The second channel as a device of its own; a combination of the channels.
- The sensitivity of the Q1 laws to my band layout beyond the two layouts run (4 side by side, 11 overlapping).
- Motion across the B-scans; the cause of the static floor.
- No clinical data set was opened (ROSE, OCTA-500, Giarratano: none).

## Files

`code/` (README.md lists every script), `out/` (JSON results; `vol/` compact volumes, `q1_samples.npz`,
`q2_cap_profiles.npz`: intermediates, 0.5 GB), `sheets/` (16 PNG), `log.md` (running log with times).
Sheets asked for: Q0 `q0_structure_bscans.png`, `q0_enface_structure.png`, `q0_enface_angiogram.png` (and the
variants beside it); Q1 `q1_one_look.png`; Q2 `q2_looks_by_calibre.png` (and `q2_q3_depth_profiles.png`,
`q2_wide_vessels.png`); Q3 `q3_tail.png` (and `q3_capillary_tail.png`); Q4 `q4_static_floor.png`.

## Sources opened

- Jie T, Ruiz Lopera S, Bouma BE, Uribe-Patarroyo N. FC-OCTA code, https://github.com/cindy-jth/FC-OCTA (MIT; the
  local clone, read as text): the axes of the file, 4 repeats in consecutive B-scans, 2 polarisation channels, the
  noise rows, the display aspect (2.4, 11.4, 11.4), the kernel, their registration, phase fit and the two metrics.
- figshare record 30334420 through its API, https://api.figshare.com/v2/articles/30334420 (opened 17:55): title,
  authors, one file of 1.95 GB, published 28 April 2026; no acquisition parameters; the licence field came back
  empty (the inventory recorded MIT for the item, which is the licence of the authors' code; corrected 3 December:
  no licence is stated for the data).
- The preprint, https://doi.org/10.64898/2026.09.30.755749: NOT opened (the DOI resolves to bioRxiv, which answered
  HTTP 429 four times). Its numbers above are those quoted in `octa/data/inventory.md`, section 1.16.
- Project files: `octa/data/inventory.md` 1.16 and `inventory_checked.md`; `octa/design/instrument_spec.md` sections
  0, 3.2 to 3.9; `octa/continuity/model/model_answer.md` experiments (6) to (8) and section 7, `chainm.py`;
  `octa/continuity/verify/verify_answer.md` sections 2.6 and 4 to 6, `mc_check.py`;
  `octa/round2/judging/render/update/update_draft.md` section 4.
