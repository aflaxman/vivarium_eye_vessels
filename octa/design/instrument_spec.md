# The OCTA instrument model: the specification

Final form, 3 December 2026. Written from two designs ("physics": a thin volume; "export": layers in the
plane of the exported picture), the reports of the measuring judge and of the engineering judge, a blind
panel, five experiments made while writing version 1, an attack on version 1 that found 27 faults, and the
experiments made to answer it. It says what is to be built in `vivarium_eye_vessels`, in a form that can
be implemented without the designs at hand. Version 1 is kept beside this file as
`design/instrument_spec_v1.md`.

Evidence, all under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging_instrument/`:
`measure.md` (both prototypes against real exports, one code, twelve networks), `engineering.md` (both
prototypes on fifteen unseen networks), `panel.md` (the panel, scored), `spec_work/LOG.md` (the experiments
E1, E3, E4, E5 and E6 of version 1; the number E2 was not used), `spec_attack.md` with
`attack_work/LOG.md` (the attack and its experiments X0 to X16), `spec_answers.md` (what became of each
fault) with `answer_work/LOG.md` (the running log of the experiments A1 to A10 of this version; scripts in
`answer_work/scripts/`, numbers in `answer_work/out/`). The experiments are small: a chain of a few
hundred lines on networks of the designs, measured with the measuring judge's code. They decide between
alternatives; they are not a validation of the instrument, and sections 8 and 11 say what they did not
measure. The network that the instrument is given is specified in `design/capillaries_spec.md`, version
2 (written 06:52 on 3 December, 172,875 bytes, md5 b8fdffc680a9d5591edd17c0da925373); it has not changed
since version 1 of this text was checked against it.

Words used throughout. **Thin volume**: the prototype in `design/physics`. **Export prototype**: the one in
`design/export`. **Network**: nodes and segments of one field of one eye in exchange format version 1.
**Surfaces**: the layer boundaries of that eye as functions of place. **Preset**: one device, scan pattern
and export software, as numbers. **Scene**: one network and its surfaces seen by one preset; everything that
does not depend on a single scan. **Acquisition**: one scan of a scene. **Shot**: what an acquisition
returns. **Slab**: the part of the retina between two surfaces that a device projects into one picture.
**Cell**: one of the depth cells of 5 um into which the instrument divides every A-scan. **Look**: one
independent reading of the fluctuating signal of moving blood; a lumen has one look and one more for every
5 um of its height (3.2, 3.7). **V**: the grey level of the plateau of wide vessels in a picture, as the
measuring judge reads it; brightness "over V" is relative to it. **Development part**: of a real data set
that the evaluation harness also tests on, the part it does not test on (4.3). **Not run** marks whatever
no experiment of either version has run; for each such item the text says what, if anything, an
experiment showed instead.

Lengths are um unless mm is written; depths are below the inner limiting membrane (ILM) of the layer model at
the same (x, y);
the frame is the engine's (fovea at the origin, disc at positive x, +y superior). A picture has +y at the
top and positive x at the right.

Real pictures are named by their data set: ROSE-1 (Optovue AngioVue 3 mm; restricted: Ma et al. 2021,
doi:10.5281/zenodo.12775880), OCTAGON (Topcon Triton, CC BY-NC 4.0), AROMA (Zeiss PLEX Elite 9000, CC BY
4.0), the Edmond controls (taken to be AngioVue HD 6 mm; CC0), the Edinburgh regions of Giarratano et al.
(AngioVue 3 mm, CC BY 4.0). No UT-FSOCTA picture was read for this specification. A real number of ROSE-1
or of the Edinburgh regions is of all pictures of the set where it is quoted from the judges or the
designers, and of the development part where this version measured it; each place says which (4.3, 8.1).

### What changed from version 1

The attack's faults by number (`spec_attack.md`), what was done, and where. "Run" names the experiment of
this version that the change rests on.

| Fault | Change | Section | Run |
|---|---|---|---|
| 1 first checkpoint cannot run, windows too narrow | a synthetic network that the test builds, windows for the mean of four seeds; the cached networks through an adapter, with checksums; both measured again on the final chain | 2.3, 9 (T-A18), 10.1 | A7 |
| 2 trunks in the deep slab | an A-scan sees the first `looks_max` looks of blood; labels follow the picture; two new targets | 3.7, 3.9, 6.2, 8.3 (I22), T-A10, T-A19 | A1, A4 |
| 3 `visible` in the deep slab | the rule compares the expected picture value (signal times the gain of the looks seen) with the noise, and the width is limited by the noise level | 6.4 | A5 |
| 4 thin and deep policy labels are quotas | a level per rule instead of a length; the spread between pictures is a target; the share inside the thick label is measured, not set; ring from 250 um | 6.5, 8.5 (V4), T-L10 | not run |
| 5 tail of a capillary too strong | the tail is the weight times a second speckled projection of the cells above | 3.8, T-A11 | A4 |
| 6 plateau rises with calibre | the limit on the looks makes V one unit; a new target (plateau against width), met on no device by the chain alone and said so | 3.7, 3.11, 8.3 (I23), R6 | A1, A3, A4 |
| 7 no ceiling on Triton; grain against beading | a white per picture, no `ceiling` field; start values of speckle and overlap constant per preset; the miss on the one-volume devices stated | 3.4, 3.7, 3.11, R6 | A4 |
| 8 slab gain on noise and residue | the gain of a slab multiplies its in situ flow only | 3.9, 3.11, T-A11, T-A14 | A4 |
| 9 K as a straight line in the thickness | checked by a run: the straight line is nearer to the real zone than the proposed saturating law; kept, with the ring as an explicit statistic of the fit | 3.9, 4.3 step 5 | A4 |
| 10 speckle setting moves the plateau | V follows the speckle of the acquisition; `display_gain_sd` per preset | 3.7, 3.11, 5.3, T-A16 | arithmetic |
| 11 brightness steps with depth modulo 5 um | looks by the height of the lumen, shared out over its cells | 3.2, 3.7, T-A9 | A1, A2 |
| 12 Triton and PLEX noise start values off | the chain's numbers are in the tables with stars; the display is fitted before the noise | 3.9, 4.3 | A4 |
| 13 two-volume breaks cannot be fitted | strips of the merged picture; raises fitted before events | 3.5, 4.3 step 7, T-A13 | A6 |
| 14 what `labels` needs is not in `Shot` | the scene keeps two fine maps per slab; `Shot.clean` defined; labels timed | 1.1, 1.2, 6.4, 3.14, T-A17 | - |
| 15 cost and resumption of a data set | a row per scan, a closing step, several processes, one npz per scan; totals | 7.2, 7.3, 3.14 | timings of A4 |
| 16 ten tests | each reworded with a tolerance that a right chain meets | 9 | A1, A5, A7, A9, A10 |
| 17 behaviours left open | seeds, slab names, axes of the noise, edges of filters, `amount`, grids, length of a line | 1.3, 2.1, 3.9, 3.11, 5.3, 6.1, 6.3 | - |
| 18 Dataset Rules not carried over | format version, checked dictionary, README from the run, version rule, no path | 7.4, T-DS5 | - |
| 19 spread on four eyes; fits on test parts | V1 on thirty eyes; fits and their targets on the development parts only; the new tables use the ROSE-1 training folder | 4.3, 5.3, 8.1, T-F1, R18 | - |
| 20 the gains are not the judge's measurement | start values, fitted on ridges; the judge's pairs reported as a check that one gain cannot meet | 3.9, 4.3 step 3 | - |
| 21 scikit-image is a requirement | `skeletonize`; no hand-written thinning | 1.1, 6.3 | - |
| 22 two sources | `flow_v_ref` is assumed; Gao's floor | 3.3, 3.9, 8.2 (B6) | - |
| 23 harness split, pixel, identifiers | whole eyes on either side of the cut; Triton is resampled; eye digits | 7.3, T-DS2 | - |
| 24 margin | border of 8 pitches plus 3 beam sigmas | 2.1 | - |
| 25 two sentences about fields | Q9 corrected; fields per preset | 7.1, 12 | - |
| 26 centring and side of the eye | a fixation offset per scene and left eyes | 7.1, T-DS6 | - |
| 27 the test for real pictures | also a list of allowed picture files and no large array literals | 9 (T-M4) | - |

Found while answering, beyond the 27 faults:

- The ramp at the edge of a lumen covered too much for lumens under half a fine pixel (up to 1.75 times
  the area at 0.2 fine pixels); the attack's own check had not placed a vessel where that shows. The rule
  is capped at the width of the lumen (3.2, T-R1; A10).
- On Triton the plateau of a wide vessel rises with its width in real pictures (+0.005 to +0.012 V per
  10 um), where AngioVue and PLEX Elite fall; the attack reported the fall only (3.11; A3).
- Two remedies of the attack were tested and not taken as proposed: the saturating law of K (fault 9)
  is further from the real zone than the straight line it would replace (3.9; A4), and the share of the
  thin label inside the thick one is not 0.62 by construction, because the public length of the thick
  label is a skeleton length (fault 4; 6.5).
- The seed of a scan in a data set was a 32-bit word; it is a 64-bit word now, and the seeds and names of
  the command are defined so that a scan does not depend on the order of a command's lists (7.1).

## 0. The decisions, each with its source and its evidence

| # | Decision | Taken from | Evidence that decided |
|---|---|---|---|
| D1 | A thin volume: every A-scan is a stack of depth cells of 5 um; a slab is cut from the cells between two surfaces; all slabs of an acquisition come from the same cells | thin volume | Engineering judge: it took the layer descriptions of all three capillary designs unchanged, each device cuts its own slabs, slabs share their background (correlation 0.99 against 0.002), a volume exists. The export prototype sorts a segment into one slab by the depth of its axis against two flat depths: up to 40 % of the wide-vessel length leaves the superficial slab 6 mm from the fovea. What came with it in version 1, "a wide vessel shows in every slab its lumen reaches", was a fault once the export prototype's removal rule was laid on it (attack 2: grey 201 on the trunks of the Triton 6 mm deep slab against 73 beside them; real 70 against 78); D17 closes it |
| D2 | Organisation: a scene once per eye and preset, a cheap acquisition per scan, a shot that records what acted where | export | Engineering judge: 2.2 against 19.3 CPU s per 3 mm acquisition; three quarters of the thin volume's time is geometry computed again for every scan. E3: the chain of this specification costs 5 s per acquisition and 0.4 GB at 3 mm in a first, unoptimised form |
| D3 | The overlap law sits in the plane of each cell: s = m / (B (1 - o) + o), o the share of the beam that lies over lumen in that cell and m the same share weighted by flow. No axial dilution of a lumen by a gate | export (its law), in the cells of D1 | Measuring judge: the thin volume is dark because a capillary fills a third of its 18 um gate (a lone 6 um capillary reads 0.23 of the plateau; real ridges need about 0.45); the export prototype's law agrees with Su, comes within 0.5 um of Mo's mean and gives the real ridge brightness for lumens of 4.5 to 6.5 um. E1: with Su's B the thin volume's law needs a gate of 5 to 6.5 um, the size of the lumen, which is this law |
| D4 | Speckle is drawn per cell and A-scan and multiplies the flow signal before the maximum over the cells of a slab; a cell has the looks of D17 | thin volume (speckle per voxel); the export prototype has the same idea as an option that every one of its presets switches off | E3, on three networks: the law of D3 without it gives ridges at 0.68 to 0.69 V (real 0.556); with a speckle of CV 0.45 per cell 0.52, with the real dim tail of ridges, beading and grain of wide vessels near at once. A2 and A7, the same networks in the final chain: ridges 0.543 to 0.548 V, dimmest tenth 0.415 to 0.443 (0.407), beading 0.154 to 0.161 (0.177), grain 0.113 to 0.117 (0.098). The thin volume has the beading and not the grain (0.144), the export prototype the grain and not the beading (0.116). E4: Mo's widening inside the rendered eye falls from +8.6 to +6.0 um in the superficial slab (published +5.7). Version 1 held that one speckle of 0.45 serves three devices; that rested on a display ceiling that Triton does not have (attack 7). The start values are 0.45 on AngioVue and 0.30 on the one-volume devices, where no value gives the real grain and the real beading together (A4; risk R6) |
| D5 | Constants of the law: beam 8.6 um FWHM on every device; the overlap constant B is a number of the preset: Su's table on AngioVue (0.32 at 3 mm) and, as a start, at the pitch of every 6 mm preset; start values of 0.50 and 0.55 on Triton and PLEX Elite at 3 mm, which fit step 2 may move | export (its AngioVue numbers, which are Su's); the export prototype fits 0.60 for Triton, the thin volume 0.26, 0.75 and 0.60 | Su 2016 Table 2. A2, A4: with B 0.32 capillary ridges stand at 0.54 to 0.55 V on AngioVue 3 mm (real 0.556). Version 1 wrote "no device has a fitted B" on E6's Triton and PLEX numbers, which had the ceiling and the designs' slow speeds. In the final chain with saturated flow T3 at speckle 0.45 and B 0.32 has ridges at 0.578 V and a grain of 0.118 (real 0.513 and 0.062); at 0.30 and 0.50: 0.525 and 0.079, with dimmest tenth, median and skeleton near (A4; table in 3.7). Measuring judge: Triton capillary ridges are 1.4 um too narrow with the export prototype's beam and 1.4 um too wide with the thin volume's 11.8 um; the blur that is left goes into one fitted number after the law (D11) |
| D6 | Flow response switched on: weight 1 - exp(-alpha tau v / v_ref) per segment with the speed of the red cells; a segment without a speed is saturated, one with speed 0 gives no signal | thin volume | Both judges: the export prototype reads no speeds and draws an unperfused capillary at full brightness; disease then cannot be rendered. E3: with it and the designs' own speeds the superficial skeleton falls from 17.8 to 20.9 to 16.2 to 16.7 mm/mm2 (ROSE-1: 13.8) |
| D7 | Static noise: the export prototype's families and fitted numbers (the largest of K values with Laplace or normal tails, cut at zero), drawn once per acquisition for two depth zones that the slabs share; K grows as a straight line with the thickness of the zone at each place, read from the surfaces; the mean follows the reflectance by Gao's line with its floor | numbers and family: export; noise that slabs share and a thickness from the layer model: thin volume; the way the two are joined: new | Measuring judge: share of black pixels in the zone 0.32 (export) against 0.83 (thin volume), real 0.40; mean and SD of the zone near in both. Engineering judge: the core of the zone is black in every thin-volume picture; the export prototype's slabs do not share their background. A4, first run of the law in this chain, A3 on two eyes with real surfaces: zone mean 0.036 and 0.034 V, SD 0.041 and 0.042, black share 0.31 and 0.36 (training folder: 0.025, 0.034, 0.37); near on A6, T3 and T6 too, not on P3. The straight line was attacked (9) and kept after a run against the proposed saturating law, which fills the zone with noise (black share 0.13 to 0.26) |
| D8 | Replicas: the tail of the vessels above a slab is a share w of a second speckled projection of the cells above it; removal by the "resolved" rule with a residue | export; version 1's own formula for the grain of the tail is dropped | Measuring judge: without removal the export prototype has the real correlation between slabs (0.35 against 0.32; thin volume 0.62) and both have the copy within 1.4 SD. Attack 5: version 1's formula made the copy of a capillary 0.82 to 0.91 of the capillary and the slabs correlate at 0.57 to 0.71 without removal. A4: without removal 0.25 to 0.28 at 3 mm and 0.44 on A6 (real 0.32), grey on wide vessels 116 of V 184 (real 120 of 189); with removal the copy of wide superficial vessels is -0.08 to 0.00 on A3, T3, T6 (real -0.06 to -0.005). Panel: both prototypes draw the trunks as smooth grey bands in the deep slab; here the tail has the grain of the vessel that casts it, which no panel has seen |
| D9 | Motion: residual events per volume, each a short run of B-scans with an offset that is held for a few lines, and on its first line a bright line, a dark line or nothing; on a device that merges two volumes also strips of the merged picture, displaced in both volumes alike; the picture is sampled line by line at the displaced places and the labels with it | events, held offsets and two volumes: thin volume; sampling, the formula of a bright line and labels: export; strips: new | Measuring judge: thin volume within two standard errors of the real rate in 9 of 12 cases, export in 8; the export prototype has no event along columns (real AngioVue: 0.33 per picture); neither has the real mix of bright lines, dark lines and breaks. Attack 13 (X6): a held offset in one of two merged volumes is a ghost at half weight, not a break: 8 of 222 planted ends found, 0.03 breaks per picture along rows against the real 0.20 (training folder; 0.23 on all scans). A6: with strips 69 % of the ends of 2 px or more are found, 0.44 and 0.315 breaks per picture at rates of 0.4 and 0.3. Engineering judge: labels follow displaced B-scans to 0.14 px in the export prototype and are 3.9 px off in the thin volume |
| D10 | Display: the export prototype's chain (black, white, grey levels, JPEG), with three additions: a factor per slab on its in situ flow, set in the composition; a white per picture where the device has one (Triton); for PLEX Elite a local background subtraction | chain: export; local background: thin volume, at about half its amount; flow factor and white per picture: new, from measurements of the judges, the attack and this session | Measuring judge: a real deep export is shown about 1.25 times brighter than the same structures in the combined slab (39 ROSE-1 scans), while the zones of the two have the same level (0.114 V): a factor on the flow, not on the slab (attack 8; A4: deep zone 0.12 V against 0.137 with the factor on the whole slab). Attack 7 (X13): real OCTAGON pictures run evenly to grey 255 and clip there, with V and the 99th percentile at 239 in each: a white per picture, not version 1's ceiling at 240, which left a hump of 0.91 % of the pixels at 238 to 241 (real 0.26 %). E6: PLEX Elite with a local background of 0.35 times a Gaussian of 60 um has the real share of black pixels without the zone noise (0.21 against 0.20); with it 0.09 (A4): to be fitted together. A4: the same subtraction gives the fall of the plateau with width that real PLEX pictures have |
| D11 | One Gaussian of sigma `smooth_px` after the merge stands for all blur beyond the bench beam | export | Measuring judge: edges of wide vessels near in both prototypes on five of six devices; whole-picture autocorrelation nearer in the export prototype on every device |
| D12 | Labels are made in the geometry that was acquired, on the grid of the exported picture and on the fine grid; a lumen label in every slab the lumen reaches; "visible" where the picture is expected to show the vessel: the noise-free signal times the gain of the looks seen, against the noise level of the slab at that place | label module: export; slab membership by lumen: thin volume; the gain of the looks in the rule: new | Engineering judge: offset 0.14 px against 3.9 px under displaced B-scans; the export prototype's "visible" against a threshold detector Dice 0.94 in both slabs, the thin volume's 0.86 and 0.49; in the thin volume 51 % of bright wide-vessel pixels have no lumen label 6 mm from the fovea. Attack 3: version 1's rule 0.81 to 0.86 in the deep slab. A5: the rule of 6.4 0.931 to 0.946 there and 0.946 to 0.949 in the superficial slab |
| D13 | Randomiser returns the settings of one acquisition and leaves the preset alone; `amount`, `population`, `only` | export | Engineering judge: one scene serves every acquisition and labels need nothing new; AngioVue spread about right in 7 of 9 statistics. Its faults (a seed is not the same scan at every setting; PLEX brightness six times too wide; no events along columns) are repaired in section 5 |
| D14 | Presets are one frozen dataclass in the code with the evidence beside each number; pictures and labels on the export grid; new devices by replacing fields | thin volume | Engineering judge: the export prototype's presets exist twice (a JSON file silently replaces 23 to 35 of 84 values) |
| D15 | No reflectance per layer anywhere in the chain | export | Engineering judge: the thin volume's ten layer reflectances are assumed, and its fitted B, noise exponent (3, 0.5 and 0 for three devices) and mask levels cannot be told apart from them. Measuring judge: on a common display scale deep and superficial capillaries are equally bright (0.53 and 0.556 V), so no bed needs another law |
| D16 | Slab rules are data of the preset, cut from surfaces. AngioVue: the published default (Lavia 2019). PLEX Elite: the published Zeiss rule. Triton: the cut of AngioVue, not the published offsets | rules as data and the first two rules: thin volume; Triton's cut: export (which cuts every device as AngioVue) | Measuring judge: with the published Triton rule the thin volume's deep slab is nearly empty (density 0.02 against 0.40 in OCTAGON), the export prototype's, which holds the intermediate bed, is near (0.46); the real PLEX Elite deep slab is nearly empty (0.07), which the Zeiss rule gives and AngioVue's cut does not. E6 on three networks: Triton with AngioVue's cut has both slabs near (deep density 0.39 to 0.45, skeleton 20.7 to 22.9 against 20.7 mm/mm2); with the published offsets (one network) the deep slab has density 0.20 and skeleton 12.4 at the display gain that fits its ridges. PLEX Elite with the Zeiss rule has the real deep slab (density 0.07 to 0.11, 99th percentile 124 to 138 against 0.068 and 125); with AngioVue's cut (one network) 0.27 and 170. The Triton decision goes against a published number: question 2 to the owner |
| D17 | Looks: a lumen has one look and one more for every 5 um of its height, shared out over the cells it touches; an A-scan sees the first `looks_max` looks of blood, counted from the top (8; 12 on A6), and nothing deeper in blood | new in this version, in the cells of D1 and under the speckle of D4; it takes the place of "every touched cell is a look" (E3) and of the shadow that both designs assumed | Attack 11: the brightness of a capillary stepped by 12 to 25 % with its depth modulo 5 um; A1: 3 % with looks by height, the mean unchanged within 1 %. Attack 6: the plateau rose with calibre (0.94 to 1.21 of the plateau gain from 30 to 100 um); A1: 0.95, then 1.00 from 40 um on. Attack 2: trunks at full brightness in deeper slabs; A1: a slab that begins 50 um under the ILM reads 0 over a wide vessel where version 1 read 0.84 to 1.08; A4 at 6 mm: A6 deep without removal 0.63 V on wide vessels (real 0.63; version 1 0.96), T6 deep with removal grey 67 on them and 67 beside (real 70 and 78; version 1 201 and 73). A rival, an exponential fall with the blood above, undoes the calibration of D4 (capillary over plateau 0.42 to 0.57 or 0.62) and was rejected |
| D18 | Every fit of a preset and every target a fit aims at uses the development parts of the sets that the harness tests on: the ROSE-1 training folder, the Edinburgh regions 1 to 30, OCTA-500 not at all; label rules the training parts proper | the coordinator's note of 3 December and the attack (19), independently | A network trained on pictures from a preset that was fitted on statistics of the test pictures has seen the test part. Version 1 named all 39 ROSE-1 scans and all 55 regions. The medians of the training folder differ little from those of all scans (ridges 0.563 against 0.556), so nothing decided so far moves |
| D19 | A data set is written eye by eye: a row per scan written last, any number of processes with disjoint eyes, a closing step that writes the tables, the harness folders with whole eyes on either side of the harness's cut, and a README from the run; the package's Dataset Rules hold | organisation: new (attack 15, 23); rules: `retina/dataset.py` (attack 18) | 100 to 160 CPU hours per 10,000 scans at 3 mm and 325 to 555 at 6 mm (A4 timings), which one process with a table "written last" cannot carry; `eval/code/simset.py` takes the last tenth of the sorted identifiers as its validation part |

Where a row names two designs, the parts are separate things and each is taken whole; nothing is an average
of two designs.

## 1. What is built

### 1.1 Modules and public functions

All under `src/vivarium_eye_vessels/octa/`; a name that begins with `vnv/` is under
`src/vivarium_eye_vessels/vnv/`. Type hints on everything, black at 94. Dependencies, all of them declared
requirements of the package already (`setup.py`): numpy, scipy, pandas with pyarrow, Pillow (PNG and JPEG
files only; no drawing with it), scikit-image (`skeletonize`: thinning of line labels, and the measures).

| Module | Holds |
|---|---|
| `presets.py` | `Preset` and its parts, the six presets, the evidence of every number, `preset()`, `overlap_b`, `looks_gain`, `plateau_gain` |
| `surfaces.py` | the surfaces of an eye as the instrument reads them; slab bounds |
| `raster.py` | occupancy and looks of the cells, strokes and lines on the fine grid (numpy only) |
| `scene.py` | `Scene`, `build_scene`, `check_network`, `legacy_network` |
| `acquire.py` | `Acquisition`, `Shot`, `acquire`: the chain of section 3 |
| `randomise.py` | `draw`: the settings of one acquisition for training data |
| `labels.py` | `labels`, `LABELS` (the data dictionary of section 6), `POLICY_EVIDENCE` |
| `dataset.py` | `write_dataset`, `finish_dataset`, the data dictionary of a data set and its check, the command `octa_dataset` |
| `vnv/octa_measures.py` | the targets of section 8 as functions of a picture (a port of the measuring judge's `measures.py` with its self-tests) |
| `vnv/octa_report.py` | the command `vnv_octa_report`: targets, bench and spread, real against rendered |
| `vnv/octa_fit.py` | the fits of section 4; reads real exports from the cache directory, refuses the test parts of the harness (4.3), and is skipped where the sets are absent |

Public names; everything else is private to its module:

```
# presets.py
@dataclass(frozen=True)
class SlabRule:
    top: tuple[str, float]          # surface name, offset in um (positive is deeper)
    bottom: tuple[str, float]
    removal: bool                   # the device removes projections from this slab
    gain: float                     # factor on the in situ flow of this slab; not on its noise or tails (3.9)

@dataclass(frozen=True)
class Noise:                        # static noise of one depth zone (3.9); levels in units of V
    top: tuple[str, float]          # surface name, offset in um
    bottom: tuple[str, float]
    family: str                     # "laplace" or "normal"
    scale: float
    offset: float
    cells_min: float                # K where the zone has no thickness
    cells_per_um: float             # growth of K with the thickness of the zone
    corr_fast_px: float             # along a picture row (along a B-scan of volume 0)
    corr_slow_px: float             # along a picture column (across the B-scans of volume 0)

@dataclass(frozen=True)
class Motion:                       # residual motion (3.5, 3.10)
    event_rate: float               # mean number of events per volume
    strip_rate: tuple[float, float] # mean number of strips of the merged picture: along rows, along columns
    bright_share: float             # share of the events that begin with a bright line
    dark_share: float               # share that begin with a dark line; the rest have no line
    bright_strength: tuple[float, float]
    dark_gain: tuple[float, float]
    offset_um: float
    hold_lines: tuple[int, int]
    raise_share: float
    raise_mean: float
    blink_lines: tuple[int, int]

@dataclass(frozen=True)
class Display:                      # (3.11); levels in units of V
    black: float
    white: float                    # the level shown at grey 255; not read where white_percentile is set
    white_percentile: float | None  # a white per picture: this percentile of the superficial picture ...
    white_grey: int                 # ... is shown at this grey level
    gamma: float
    levels: int
    jpeg_quality: int | None
    local_background: tuple[float, float]   # amount, sigma in um; (0, 0) = none
    row_offset_removal: float

@dataclass(frozen=True)
class Preset: ...                   # the fields of section 4.1

PRESETS: dict[str, Preset]          # angiovue_3mm, angiovue_6mm_hd, triton_3mm, triton_6mm, plex_3mm, plex_6mm
EVIDENCE: dict[str, dict[str, str]] # preset name -> field name -> kind (P, D, F, A, E), source, data set
def preset(name: str, **changes: Any) -> Preset
def overlap_b(pitch_um: float) -> float                     # Su 2016, Table 2, against the sampling step (3.4)
def looks_gain(speckle_cv: float, looks: float) -> float    # expected largest of `looks` looks (3.7)
def plateau_gain(preset: Preset, speckle: float = 1.0) -> float   # looks_gain(speckle_cv x speckle, looks_max): the unit V

# surfaces.py
SURFACES: tuple[str, ...]           # "ILM", "NFL_GCL", "GCL_IPL", "IPL_INL", "INL_OPL", "OPL_ONL", "HFL_ONL",
                                    # "ELM", "EZ", "RPE", "BM", and the derived "ZEISS_OPL", "ZEISS_IPL"
class Surfaces:
    def boundary(self, name: str, x_mm: np.ndarray, y_mm: np.ndarray) -> np.ndarray   # um below the ILM
    def describe(self) -> dict[str, Any]
def from_layer_grid(grid: dict[str, np.ndarray]) -> Surfaces    # the PREFIX_layers.npz of the exchange format
def flat(depths_um: dict[str, float]) -> Surfaces               # constant surfaces: tests, networks without a layer file
def slab_bounds(surfaces: Surfaces, rule: SlabRule, x_mm: np.ndarray,
                y_mm: np.ndarray) -> tuple[np.ndarray, np.ndarray]                   # top, bottom in um; bottom >= top

# scene.py
@dataclass(frozen=True)
class Scene: ...                    # 1.2
def check_network(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None
def legacy_network(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any],
                   depths_um: dict[str, float] | None = None,
                   layer_grid: dict[str, np.ndarray] | None = None
                   ) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], Surfaces]   # 2.3
def build_scene(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any], surfaces: Surfaces,
                preset: Preset, centre: tuple[float, float] | None = None) -> Scene

# acquire.py
@dataclass(frozen=True)
class Acquisition: ...              # the settings of one scan (section 5.1); Acquisition() is the nominal scan
QUIET: Acquisition                  # no noise, speckle, motion, tails or processing
@dataclass(frozen=True)
class Shot:
    images: dict[str, np.ndarray]   # slab -> uint8 picture on the export grid
    linear: dict[str, np.ndarray]   # slab -> float32 on the export grid, in units of V, before the display curve
    clean: dict[str, np.ndarray]    # slab -> float32 on the export grid: the noise-free signal C_S of 3.7
                                    # (1 = free flow), in the acquired geometry, merged and smoothed as the picture
    raw: dict[str, np.ndarray]      # slab with removal -> the same slab before removal, uint8
    record: dict[str, Any]          # settings, events, displacement of every B-scan of every volume,
                                    # the reflectance map, counts (section 3.12)
def acquire(scene: Scene, seed: int, acquisition: Acquisition | None = None,
            slabs: Sequence[str] | None = None) -> Shot

# randomise.py
def draw(preset: Preset, seed: int, amount: float = 1.0, population: str = "healthy",
         only: Sequence[str] | None = None) -> Acquisition

# labels.py
LABELS: dict[str, dict[str, str]]           # name -> dtype, unit, definition, slabs
POLICY_EVIDENCE: dict[str, dict[str, str]]  # fitted number of a policy rule -> value, data set, citation, count, tag
def labels(scene: Scene, shot: Shot, slabs: Sequence[str] | None = None, fine: bool = False,
           policies: bool = True) -> dict[str, np.ndarray]

# dataset.py
FORMAT_VERSION: int                         # 1: file names, columns, units, pixel values of a data set (section 7)
TABLES: dict[str, ...]                      # scans.parquet and eyes.parquet: column, type, unit, meaning
PICTURES: dict[str, ...]                    # every kind of picture file: folder, type, what a value means
def other_files(...) -> dict[str, str]      # every other file of a data set, by pattern, with one line each
def check_dictionary(out: Path) -> None     # raises if the tree and the dictionary do not describe each other
def write_dataset(out: Path, eyes: Sequence[int], presets: Sequence[str],
                  fields: Sequence[str | tuple[float, float]],   # "fovea", "disc", "temporal" or (x, y) in mm
                  scans_per_scene: int = 1, amount: float = 1.0, population: str = "healthy",
                  seed: int = 0, slabs: Sequence[str] | None = None,       # None: every slab of each preset
                  networks: Path | None = None, legacy_networks: bool = False, keep_networks: bool = False,
                  harness: bool = True, fine_labels: bool = False, png_labels: bool = False,
                  fixation: bool = True, mirror: bool = True, eye_digits: int | None = None,
                  params: dict[str, Any] | None = None, finish: bool = True) -> None
def finish_dataset(out: Path) -> None       # the closing step: tables, harness folders, README, check
```

`preset(name, **changes)` returns the named preset with the given fields replaced and raises `ValueError`
for a name that `PRESETS` does not have, for a field that `Preset` does not have, for a value of another
kind than the default, and for a tuple of another length, as `plexus.parameters` does. `Acquisition` is a
frozen dataclass, so a misspelt setting cannot pass (in the export prototype it passes without a word).

### 1.2 Scene, acquisition, preset

A **preset** is numbers and names only (section 4): the scan pattern, the constants of the law, speckle and
looks, noise, tails and removal, motion rates, the slab rules, the display. It holds no array and reads no
file.

A **scene** is built once for a network, its surfaces, a preset and a field centre, and is never changed:

- the grids: the A-scan grid (`a_scans` x `b_scans` over `field_mm`), the fine grid (four fine pixels per
  A-scan in each axis and a margin of 8 A-scans on every side), the depth axis (cells of 5 um from
  `z_top` to `z_bottom`, 3.1);
- per cell, on the fine grid and as uint8: the occupancy, the moving occupancy and the looks (3.2);
- per slab of the preset the top and bottom on the A-scan grid, and per noise zone its thickness (3.9);
- the tables of the segments in the field with their flow weights, read only;
- what the labels need of the network (section 6), made on first use;
- counts: segments in the field, segments outside the depth axis (always 0, see 3.1), segments without a
  speed, segments with speed 0, and per slab the lumen area fraction, with a warning in `scene.notes` when a
  slab holds less than 0.02 (both prototypes render a nearly empty Zeiss deep slab without a word).

A scene may keep two things per fast axis and beam width, for at most two beam widths, the older one
dropped: (a) the cells of the undisplaced scan at the A-scans (signal, lumen share and looks: S, O and Phi
of 3.6), and (b) per slab the two fine maps that the labels need (6.4: the largest noise-free signal that
is seen in the slab, and the looks that are seen in it), and for a slab that does not begin at the ILM the
same two maps of the cells above its top (in every preset of this text those are the maps of its
superficial slab, which ends where the deep slab begins). A displaced B-scan reads (b) shifted by its
offset, so `labels` does not repeat the beam step. Nothing else is cached, and no result may depend on
whether a cache was used (tested). The nominal beam is always one of the two. Sizes of (a) and (b)
together for one beam width, as float32: 0.18 GB (A3), 0.34 GB (A6), 0.11 GB (T6), 0.30 GB (P6). Nothing
is written beside the code.

An **acquisition** is one scan: `acquire(scene, seed, acquisition)` runs the chain of section 3 and returns a
`Shot`. `Acquisition()` is the nominal scan of the device (median signal strength, the preset's own motion
rates, no blink, no defocus, no shadow); `QUIET` gives the display of the noise-free signal.

### 1.3 What is deterministic, and what a seed fixes

1. `build_scene` is a function of its arguments. The network tables and the surfaces are the same before and
   after (tested by a hash of the tables).
2. `acquire(scene, seed, acquisition, slabs)` is a function of its arguments: the same call gives the same
   arrays, byte for byte, in the same numerical environment, in a fresh process and after other work in the
   same process (both prototypes hold this: 101 and 82 arrays). JPEG bytes (Triton) are compared on one
   environment only; `shot.linear` and the picture before the JPEG step carry the test elsewhere.
3. **A seed is a whole number from 0 up**, checked as `retina.dataset` checks it: what `operator.index`
   accepts and is not a `bool`, of any size. `acquire`, `draw` and `write_dataset` raise `ValueError` for a
   negative seed and for anything else (1.5; also 3.0: a float cannot say which whole number was meant
   from 2^53 on). 2^64 + 5 is accepted and is a seed of its own, not the seed 5 (`SeedSequence` takes the
   whole number).
4. Every random field has a generator of its own, `numpy.random.default_rng(numpy.random.SeedSequence([seed,
   STREAMS[name], volume, index]))`, where `STREAMS` is a table of stream numbers in `acquire.py` that are
   never reused and `index` is the absolute number of the depth cell plus 1000 (cell 0 begins at the ILM of
   the layer model; the sum is never negative) or 0. Streams: `plan`, `strips`, `speckle`, `tail`, `noise`
   (index: the number of the zone), `texture`, `floaters`, `randomise`. No stream is named by a hash of
   text (the export prototype sums character codes), and no field is drawn for "the volume as a whole":
   the speckle of cell k does not depend on how many cells the scene has (in the thin volume a taller
   volume gives another picture for the same seed).
5. A seed fixes: the motion plan of every volume and the strips, the speckle of every cell, the noise of
   every zone, the texture of motion lines, the places of shadows. Switching one of them off, or asking for
   fewer slabs, leaves the others as they were. One slab alone gives the picture it gives together with
   the others; on a device with a white per picture (3.11) the superficial slab is then computed for the
   white and not returned.
6. Different seeds are independent: correlation of the background of two seeds below 0.02 in absolute value
   on a field without vessels, of the speckle on wide vessels below 0.08 (T-A4).
7. `randomise.draw(preset, seed, amount, population, only)` draws every number it could need, in a fixed
   order, before it uses any; so a seed means the same scan at every `amount` and for both populations, only
   weaker or with fewer of its events (tested; the export prototype promises this and fails it for 32 and 39
   of 200 seeds).
8. Neither `numpy.random`'s global generator nor the engine's is read or advanced.

## 2. Input

### 2.1 The network

Exchange format version 1 of `capillaries_spec.md`, section 1.3: `nodes`, `segments`, `meta` and the layer
grid, as `retina.interchange.load` and `retina.capillaries.network` return them. Read, and only these:

| Table | Column or key | Use |
|---|---|---|
| nodes | `x`, `y` (mm) | place |
| nodes | `depth` (mm below the ILM of the layer model at (x, y), of the centre of the lumen; may be negative) | cells, slabs |
| segments | `a`, `b` | end nodes |
| segments | `radius` (mm, of the lumen) | occupancy, looks, labels |
| segments | `kind` (1 artery, 2 vein, 3 capillary) | labels |
| segments | `bed` (0 to 3; 4 between beds) | labels |
| segments | `role` (index into `meta["roles"]`; 0 kept vessel, 1 pathway vessel of the node table) | large-vessel labels |
| segments | `speed` (mm/s, mean over the lumen; NaN if not solved) | flow response |
| segments | `strand` (the vessel between two junctions; -1 for roles 0 and 1) | policy labels that keep or drop a whole vessel |
| segments | `tree_segment` (for roles 0 and 1 the row of the node table the piece lies on) | the same, for the drawn vessels |
| meta | `format_version` (must be 1), `field` (`centre`, `side`, `margin`) | checks |
| meta | `avascular_zone["outline_mm"]` (a closed polygon, or null) | zone label |
| meta | `flow["cell_free_layer_um"]`; where it is absent, 0.9 um and a note in `scene.notes` (section 12, Q12) | speed of the red cells (3.3) |
| meta | `seed`, `anat`, `traits` | copied into the record of a shot |

Columns that the instrument does not know are ignored; a `kind`, `bed` or `role` outside the lists above is
refused.

`check_network` raises `ValueError` with a message that names the entry, before any memory is taken, for:
a missing column or key of the table above (`flow` and `traits` excepted); a coordinate, depth or radius
that is not finite; a radius of 0 or less, or above 0.2 mm (a table in um); a depth outside -0.3 to 1.5 mm
(a table in um); a negative speed (the format has none: `speed` is an absolute value); `format_version`
other than 1; an empty segment table. `build_scene` calls it first, then raises when the field with its
border is not inside `meta["field"]` (centre, side and margin), so a field outside the network cannot give
a picture of noise without a word. The **border** is 8 pitches plus 3 sigmas of the nominal beam (11
um): the fine grid reaches 8 A-scans beyond the field (6 for the largest displacement of a B-scan, 3.5,
and the rest for the beam with its travel, whose filter ends at 4 sigmas), and a lumen that reaches into
the grid from just outside has to be in the tables. That is 86 um (T3),
90 (A3), 91 (P3), 107 (P6), 131 (A6) and 161 um (T6). (Version 1 checked 0.1 mm, which leaves the outer 20
to 50 um of the grid of A6 and T6 empty for a displaced B-scan to read.)

The seventeen cases of the engineering judge's `tools/edge_cases.py`, and where each is decided:

| Case | What happens | Decided in |
|---|---|---|
| baseline | accepted | - |
| seed -1; seed 1.5 | `ValueError` | `acquire` (and `draw`, `write_dataset`): 1.3, point 3 |
| seed 2^64 + 5 | accepted; a seed of its own | the same |
| field outside the network (centre 30 mm away) | `ValueError` | `build_scene` |
| segment table without rows; one node with x = NaN; radius 0; negative radius; signed speed; kind 7; bed 9; no `speed` column; no `bed` column; depth in micrometres | `ValueError` naming the entry | `check_network` |
| an acquisition setting that does not exist | `TypeError` | the constructor of `Acquisition` (a frozen dataclass) |
| a slab that the preset does not have | `ValueError` naming the slab and the slabs of the preset | `acquire` and `labels` |

Accepted on purpose: unknown columns, a missing `flow` entry of the meta, NaN speeds.

What is required of the network (the list with the state of each requirement is in section 12):

- complete to the border above (86 to 161 um) beyond the field on every side (the format gives 0.4 mm);
- straight pieces no longer than 15 um (the format gives 10 and 12 um), so that a piece lies in one or two
  cells and in one B-scan;
- `radius` is the lumen. Whether the instrument should draw the lumen or the column of red cells is the
  setting `scatter_inset_um` (3.2);
- `speed` for every segment, at the level that is measured in people (red cells in capillaries at 1.0 to 1.6
  mm/s); the instrument dims what is slow (3.3);
- `depth` consistent with the surfaces: the same ILM, everything that moves a bed in depth already in
  `depth`.

### 2.2 The surfaces

An object with `boundary(name, x_mm, y_mm)` in um below the ILM of the layer model (the thin volume's
interface, which took all three capillary designs). `from_layer_grid` reads the arrays of
`PREFIX_layers.npz` (`x`, `y` on a 20 um grid over field and margin, and eleven surfaces in mm) and
interpolates bilinearly; `flat` gives constant surfaces for tests and for delivered networks that have no
layer file. There is no maker from the layer model itself: the inner surface depends on the vessels of the
field, and the layer grid that `capillaries.network` returns has it. Names and what is read:

| Name | Array of the layer file | Read by |
|---|---|---|
| `ILM` | `z_ilm`: the inner surface, 0 nearly everywhere and negative where a drawn vessel rises above the layer model | top of every slab that begins at the ILM; top of the depth axis |
| `NFL_GCL`, `GCL_IPL` | `z_nfl_gcl`, `z_gcl_ipl` | nothing in the chain; reports |
| `IPL_INL` | `z_ipl_inl` | AngioVue and Triton slabs |
| `INL_OPL` | `z_inl_opl` | optional AngioVue slabs "intermediate" and "deep_plexus" |
| `OPL_ONL` | `z_opl_onl` | AngioVue and Triton slabs; bottom of the depth axis |
| `HFL_ONL`, `ELM`, `EZ` | `z_hfl_onl`, `z_elm`, `z_ez` | nothing in the chain |
| `RPE` | `z_rpe`: the surface that a device fits to the pigment epithelium | Zeiss rule; slab "retina" |
| `BM` | `z_bm`: Bruch's membrane | nothing in the chain |
| `ZEISS_OPL` | `RPE` - 110 um | Zeiss slabs |
| `ZEISS_IPL` | 0.7 x `ZEISS_OPL` | Zeiss slabs |

The three things that version 2 of the capillary specification asks of the instrument (its 1.3) are done:
the boundaries are read from the file and from nowhere else; the depth axis takes its ends from the file
(3.1); a slab that begins at the ILM begins at `z_ilm`. No reflectance is read (D15). A layer file without
one of the arrays `z_ilm`, `z_ipl_inl`, `z_inl_opl`, `z_opl_onl`, `z_rpe`, `z_bm` (a file of version 1 of
that specification, whose `z_rpe` was Bruch's membrane) is refused with a message that names the array. A
name that the surfaces do not have raises `ValueError`; a surface that is not finite somewhere in field
and margin raises.

### 2.3 Networks from before the exchange format had a version

The designs' networks as the measuring judge cached them (`judging_instrument/work/nets/`: nodes `x`, `y`,
`depth`; segments `a`, `b`, `radius`, `kind`, `bed`, `flow`, `speed`; a JSON with `seed`, `field`, `anat`,
`avascular_zone_outline_deg_mm`, `bed_coding`, `source`; no layer file) are what the first checkpoint and
the early work packages run on. `check_network` refuses them as they are (no `role`, `strand`,
`tree_segment`, `format_version`, `avascular_zone`). `legacy_network(nodes, segments, meta, depths_um, layer_grid)`
returns copies of the tables that it accepts, and surfaces:

- segments: `role` = 0 where `kind` is 1 or 2 and 9 where `kind` is 3 (a `role` column that exists is of
  a design's own list and is kept as `role_legacy`); `strand` = -1 and `tree_segment` = -1 on every row.
  Other columns are left alone.
- meta: `format_version` = 1; `roles` = the thirteen names of the capillary specification;
  `avascular_zone` = `{"outline_mm": polygon}` with the polygon of `avascular_zone_outline_mm` where the
  JSON has that key, else made from `avascular_zone_outline_deg_mm` (pairs of an angle in degrees, from +x
  towards +y, and a radius in mm about `anat["fovea"]`), or `{"outline_mm": None}` where both are absent;
  `legacy` = True. No `flow` entry is made (the cell-free layer is then 0.9 um, with the note of 2.1).
- surfaces without a layer grid: `flat(depths_um)`; the default is the measuring judge's cut, in um: ILM
  0, NFL_GCL 30, GCL_IPL 62, IPL_INL 111, INL_OPL 130, OPL_ONL 181, HFL_ONL 230, ELM 270, EZ 290, RPE 310, BM
  330. With it the AngioVue and Triton slabs are cut at 102 and 190 um and the Zeiss slabs at 140 and 200
  um, between the depth ranges of the bed-coded networks.
- surfaces with a layer grid of before version 2 of the capillary specification (the files of the units
  design: `x`, `y`, `z_nfl_gcl`, `z_gcl_ipl`, `z_ipl_inl`, `z_inl_opl`, `z_opl_onl`, and a `z_rpe` that is
  Bruch's membrane): `from_layer_grid` of the grid completed with `z_ilm` = 0, `z_bm` = its `z_rpe`, and
  `z_rpe` = `z_bm` - 0.25 x (80 + 9 exp(-(r / 0.5)^2)) um, r the distance from `anat["fovea"]` in mm (the
  formula of the capillary specification, 2.1). `HFL_ONL`, `ELM` and `EZ` are not in such a file; nothing
  in the chain reads them, and asking for one raises.

A scene built from such a network has `scene.notes` say so. `labels` makes every label for it but the
policy labels of 6.5, which keep or drop a whole vessel and need `strand` and `tree_segment`: with
`policies=True` it raises for a legacy scene, with a message that names the reason. The data set command
reads such networks only with `--legacy-networks` (section 7). The adapter is part of work package 4 and is
removed from the package when the capillary model is in it.

## 3. The chain

Twelve steps. Steps 1 to 3 are done once per scene, the rest per acquisition. Each step names the design it
comes from. "E3 chain" means that the step is as it ran in the experiments E3, E5 and E6 of version 1
(`spec_work/scripts/e3_core_chain.py`, 220 lines). "Final chain" means the E3 chain with the changes that
the attack led to, as it ran in the experiments A1 to A7 of this version
(`answer_work/scripts/chain2.py` on top of `chain_attack.py`, the attacker's copy of the E3 chain, which
gives E3's stored numbers to every digit; `a4_compose.py` is the whole composition). What is written in
this section has produced the numbers quoted for it, except where a paragraph says "not run". One formula
is not the one that produced them: the ramp at the edge of a lumen is capped at the width of the lumen
(3.2), which acts below half a fine pixel only and moved no number of the one run that had such lumens
(A10). Every Gaussian filter of this text is the separable filter of `scipy.ndimage.gaussian_filter`
with its default truncation at 4 sigmas (a kernel of int(4 sigma + 0.5) samples to either side), as the
reference scripts have it; what happens at the edge of an array is said at each place (zero outside the
grid in 3.4, the edge value repeated in 3.8, 3.11 and 6.4, wrapped in 3.9). Columns of
the parameter tables: A3 `angiovue_3mm`, A6 `angiovue_6mm_hd`, T3 `triton_3mm`, T6 `triton_6mm`, P3
`plex_3mm`, P6 `plex_6mm`. Kind of a number: P published, D derived from published numbers, F fitted on
real pictures (section 4.3 says on which and how), E start value from an experiment of this session, to be
fitted, A assumed. **Every preset has run in the final chain (A4), each on one or two networks with two or
three noise seeds and saturated flow; none is fitted.** The start values of the six presets are not one
set of numbers any more: version 1 carried the speckle and the overlap constant of AngioVue to every
device, and that did not survive (3.7).

| # | Step | From |
|---|---|---|
| 1 | grids and depth axis | thin volume (depth cells), export (fine grid) |
| 2 | occupancy and looks of the cells | E3 chain; the idea of an exact lumen coverage on a fine grid is the export prototype's; the looks are new (final chain) |
| 3 | flow weight of a segment | thin volume |
| 4 | beam and overlap law, cell by cell | export (the law), in the cells of the thin volume |
| 5 | scan plan: events of each volume, strips of the merged picture | thin volume, with the export prototype's kinds of lines; strips new (A6) |
| 6 | sampling at the A-scans, B-scan by B-scan | export |
| 7 | the looks an A-scan sees, speckle, maximum over the cells of a slab | thin volume (speckle per voxel), E3 chain; looks seen new (final chain) |
| 8 | tails; lines and blinks of a volume; merging; smoothing | export |
| 9 | static noise; composition; removal of projections | export; zones and thickness new |
| 10 | bright lines of bulk motion | export |
| 11 | display and export | export, with a flow gain per slab, a white per picture where the device has one, local background |
| 12 | the record | export |

### 3.1 Grids and depth axis

- Pitch p = 1000 x `field_mm` / `a_scans` (um). All presets are square (`b_scans` = `a_scans`); another
  shape raises. Column j of a picture has x = cx - field/2 + (j + 0.5) p, row i has y = cy + field/2 -
  (i + 0.5) p, with (cx, cy) the `centre` given to `build_scene` or else `meta["field"]["centre"]`.
- Fine grid: fine pixel f = p / 4; side N = 4 (`a_scans` + 16) fine pixels; the field begins at fine pixel 32
  in both axes. A-scan (i, j) has its centre on the corner shared by the fine rows 32 + 4 i + 1 and
  32 + 4 i + 2 and the fine columns 32 + 4 j + 1 and 32 + 4 j + 2; **the value of a fine map at an A-scan is
  the mean of those four fine pixels**: that is how the picture reads every map of the chain. (A soft label
  is reduced otherwise, by the mean of all 16 fine pixels of the A-scan's block; both are centred on the
  A-scan: 6.1. The export prototype took the third fine pixel for the picture, which put its labels 1/8
  pixel off.) Fine rows and columns "of the field" are counted from the first fine pixel of the field:
  fine row R of the field is row 32 + R of the scene's grid, and it belongs to the A-scan row floor(R / 4).
- Volumes: volume 0 has its fast axis along x, its B-scans are the rows; volume 1, on the devices that merge
  two volumes, has its fast axis along y, its B-scans are the columns.
- Depth axis: cells of `DZ_UM` = 5 um; cell k covers the depths [5 k, 5 k + 5) um below the ILM of the layer
  model and has its centre at z_k = 5 k + 2.5; k may be negative. The scene holds the cells k_top to
  k_bottom - 1 with k_top = floor(min(least `ILM` - 10, least depth - radius) / 5) and k_bottom =
  ceil(max(greatest `OPL_ONL` + 20, deepest slab bottom, greatest depth + radius) / 5), over the segments and
  the A-scans of field and margin. So every lumen lies inside the axis and none is dropped (the thin volume
  keeps 45 um above and 205 um below the ILM and silently loses what lies deeper, 15 to 21 % of the deep bed
  of a disc field by the capillary specification; the export prototype loses segments below its deep slab).
  More than 200 cells raise (a table in the wrong unit). 5 um is a constant of the model, not a setting: the
  speckle of step 7 is calibrated for it.

### 3.2 Occupancy and looks of the cells

Three arrays of uint8 per scene on the fine grid, `cover[k, r, c]`, `moving[k, r, c]` and `looks[k, r, c]`:
the share of the fine pixel (r, c), times 255, that lies over lumen in cell k; the same weighted by the flow
of the vessel; and the looks, times 100, that the lumen under the fine pixel has in cell k.

For every segment with end nodes a and b (plane positions A, B in fine pixels, depths z_a, z_b in um), drawn
radius r_um = 1000 x `radius` - `scatter_inset_um` (a segment with r_um <= 0.2 is not drawn and is counted)
and r = r_um / f, and for every fine pixel centre q in the bounding box of the segment grown by r + 1:

    t    = clip((q - A) . (B - A) / |B - A|^2, 0, 1)        (0 where A = B)
    d    = |q - A - t (B - A)|                              distance to the axis, fine pixels
    cov  = clip(r - d + 0.5, 0, min(1, 2 r))                the edge is a ramp one fine pixel wide; a lumen
                                                            narrower than a fine pixel covers at most its width
    z    = z_a + t (z_b - z_a)                              depth of the axis under q, um
    h    = sqrt(max(r_um^2 - (d f)^2, 0))                   half height of the lumen under q, um
    for the cells k = floor((z - h) / 5) ... floor((z + h) / 5), both included, where cov > 0:
        h_k  = length of the part of [z - h, z + h] that lies in [5 k, 5 k + 5)      height of lumen in the cell, um
        phi  = h_k (1 / 5 + 1 / (2 h))   if h > 10^-6,  else 1                       looks of the lumen in the cell
        cover[k, q]  = max(cover[k, q],  round(255 cov))
        moving[k, q] = max(moving[k, q], round(255 cov w))  w: flow weight of the segment (3.3)
        looks[k, q]  = max(looks[k, q],  min(255, round(100 phi)))

Vessels that overlap in a cell do not add: the larger value stands, in each array by itself. This is
plain numpy; no drawing library is used (the export prototype's lumens depended on a correction of 0.31 and
0.40 drawing pixels measured on one Pillow). `cover` and `moving` are as in the E3 chain, checked there
against the export prototype on the same network without speckle: capillary ridges 0.688 against 0.704 V,
median 0.397 against 0.406 V, density 0.554 against 0.563, wide vessels 45.1 um in both.

**Looks.** A look is one independent reading of the fluctuating decorrelation of moving blood (3.7). Under a
fine pixel a lumen of height 2 h has 1 + 2 h / 5 um looks, shared out over the cells it touches by the height
of lumen in each: the phi of its cells sum to 1 + 2 h / 5 whatever the place of the lumen in the raster of
cells (a cell that holds the whole lumen has all of them; phi is never above 2). A capillary of 6.5 um has
2.3 looks under its axis, a vessel of 35 um has 8. Version 1 gave every touched cell one whole look; the
brightness of a capillary then stepped with its depth modulo 5 um (the attack's fault 11). A1, parallel
capillaries at depths of 60 + u um, 8 seeds, ridge over the plateau of a 60 um vessel, least to greatest
over u:

| Lumen | One look per touched cell (version 1) | Looks by height |
|---|---|---|
| 5.0 um | 0.311 to 0.389 (ratio 1.25) | 0.364 to 0.374 (1.03) |
| 6.5 um | 0.403 to 0.452 (1.12) | 0.407 to 0.421 (1.03) |
| 8.0 um | 0.461 to 0.499 (1.08) | 0.457 to 0.478 (1.05) |

The means are the same within 1 % (0.373 and 0.369, 0.418 and 0.414, 0.473 and 0.469), so the calibration
of E3 is not moved; the step that is left, 3 to 5 %, comes from the two end cells of a lumen, whose signal
is a little lower.

`scatter_inset_um` (preset, default 0 on every device): the lumen is drawn as the network gives it, as both
prototypes do. With 0.9 um (the red-cell column) E3 gives, on one network, capillary ridges at 0.452 V, a
median of 0.206 V and a skeleton of 13.7 mm/mm2 in the superficial slab against 0.518, 0.270 and 20.9 with
the lumen (ROSE-1: 0.556, 0.235, 13.8). The evidence does not decide which column scatters; the simpler
reading, the lumen, is the default, and the choice is question 3 to the owner.

**Accuracy of the ramp**, which a test has to allow for (A10, `a10_ramp.py`: a straight vessel moved
across itself to 16 places within a fine pixel, at angles from 0 to 45 degrees; sum of `cover` over the
true area 2 r L). Along an axis of the grid the rule is the exact share of every fine pixel, at every
radius. At other angles a single placement is off by up to the amount of the table, and the mean over
the 16 places by much less:

| Radius, fine pixels | One placement | Mean over the places of one angle |
|---|---|---|
| 0.2 to 0.3 | 0.71 to 1.23 | 0.97 to 1.00 |
| 0.3 to 1 | 0.90 to 1.12 | 0.993 to 1.012 |
| 1 to 2 | 0.964 to 1.048 | 0.996 to 1.005 |
| 2 to 4 | 0.975 to 1.020 | 0.998 to 1.002 |
| 4 to 12 | 0.989 to 1.011 | 0.999 to 1.001 |

A radius of half a fine pixel is a lumen of 2.3 to 2.5 um at 3 mm and of 3.0 (P6), 3.75 (A6) and 4.7 um
(T6) at 6 mm.
The cap `min(1, 2 r)` is new in this text. The E3 chain and every run up to A9 had `clip(r - d + 0.5, 0,
1)`, which is the same from half a fine pixel on and below it covers too much: a vessel along an axis
whose axis lies on the centres of a row of fine pixels reads (r + 0.5) / 2 r of its area, 1.06 at 0.45
fine pixels, 1.33 at 0.3 and 1.75 at 0.2 (means over the places 1.005, 1.07, 1.23). The attacker's X15
did not see that (it moved the vessel along itself), and its numbers at 45 degrees hold a loss at the
corners of its window. In the runs of this text only T6 had lumens under half a fine pixel (20 % of the
segments of the 6 mm network, radius 2.12 to 2.34 um); rendered again with the cap, no statistic of its
tables moves by more than 0.001 V, 0.0004 in a CV or a density, or 0.01 mm/mm2 (A10). The cap matters
for the red-cell column (`scatter_inset_um` 0.9 leaves radii of 1.2 um: 0.26 fine pixels on T6).

### 3.3 Flow weight of a segment (thin volume)

    v_red = speed x (r / max(r - c, 0.0005))^2      r = radius (mm), c = meta["flow"]["cell_free_layer_um"] / 1000
    w     = 1 - exp(-`flow_alpha_per_ms` x `interscan_ms` x v_red / `flow_v_ref`)

`speed` is the network's mean over the lumen (mm/s), v_red the speed of the red-cell column by the rule of
the capillary specification. A segment whose speed is NaN has w = 1 and is counted in `scene.counts`; a
speed of exactly 0 gives w = 0, no signal, and the label `no_flow` (section 6). `flow_alpha_per_ms` = 0
switches the response off (w = 1 everywhere).

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind, source |
|---|---|---|---|---|---|---|---|
| `flow_alpha_per_ms` | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | P: Hwang 2023, decay rate of the signal of the superficial and intermediate capillaries, about 2 per ms |
| `flow_v_ref` (mm/s) | 1.3 | 1.3 | 1.3 | 1.3 | 1.3 | 1.3 | A: the speed at which a capillary is taken to have that decay rate. 1.3 mm/s is an adaptive-optics speed of red cells from another study (depth and flow file, row 33) that the thin-volume designer paired with Hwang's rate; the research file finds no published link from decay rate to mm/s |
| `interscan_ms` | 5.0 | 5.0 | 3.7 | 3.7 | 3.5 | 3.5 | P for AngioVue (about 5 ms), D for the others (A-scan rate and pattern) |

A vessel whose red cells move at 0.1 mm/s reads 0.54 of its saturated signal on A3 and 0.42 on P3; at 1 mm/s
1.00. The measuring judge's bench gave 0.56 and 0.43 to 0.45 for the thin volume, which takes the speed as
the network gives it. The conversion matters: in a capillary of 6 um the red cells are twice as fast as the
mean over the lumen. The response acts on slow vessels only: with red-cell speeds at the published level
(1.0 to 1.6 mm/s) it is saturated in nearly every capillary.

### 3.4 Beam and overlap law, cell by cell (export prototype's law, E3 chain)

For each volume and each cell that holds lumen:

    sigma  = hypot(`beam_fwhm_um`, defocus_um) / 2.3548 / f                  fine pixels
    s_fast = hypot(sigma, `scan_duty` x 4 / sqrt(12))                        along the fast axis of the volume
    o = G(cover[k] / 255),  m = G(moving[k] / 255),  l = G(cover[k] / 255 x looks[k] / 100)
                                                                             G: Gaussian, sigma across and s_fast
                                                                             along the fast axis, zero outside the grid
    s[k] = m / (B (1 - o) + o)                                               0 where o = 0

o is the share of the beam that lies over lumen in the cell, s the decorrelation signal of the cell relative
to free flow; with every flow weight 1 this is the law of Su 2016, s = o / (B (1 - o) + o). l / o is the
mean number of looks of the lumen that the beam covers in the cell (3.6 takes the quotient at the A-scan).
The travel of the beam during an A-scan is a box of `scan_duty` pitches, replaced by a Gaussian of the same
variance. **Nothing in this step depends on depth**: a lumen is not diluted by an axial gate, and there is
no reflectance of a layer. B = `overlap_b` of the preset.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind, source |
|---|---|---|---|---|---|---|---|
| `beam_fwhm_um` | 8.6 | 8.6 | 8.6 | 8.6 | 8.6 | 8.6 | P: Su 2016 (bench beam of an AngioVue); carried to the other devices, whose beams are not published (A) |
| `overlap_b` | 0.32 | 0.41 | 0.50 | 0.52 | 0.55 | 0.33 | A3: P, Su 2016 Table 2. A6, T6, P6: D, the function `overlap_b(p)` = 0.32 + 0.027 max(0, p - 11.5), not above 0.63, at the pitch of the preset (Su: 0.32, 0.47, 0.63 at steps of 11.5, 17.4, 23.0 um). T3, P3: E, start values from A4 (3.7); Su's table gives 0.32 for both |
| `scan_duty` | 0.85 | 0.85 | 0.85 | 0.85 | 0.85 | 0.85 | A (thin volume); the export prototype has 1.0; as run in E3, E6 and A1 to A7 |

Why here and with these constants (the question the task put). The two prototypes have one family of laws
and differ in what a capillary is diluted by. Bench and real brightness cannot both hold with a gate:

- Bench, E1, on the thin volume's code with Su's B and beam: Mo's widening weighted to Mo's lumens is +5.0 to
  +5.5 um for gates of 10 to 5 um (published +5.7, two standard errors 0.4); Su's ratios for channels of 8,
  12, 24, 32 um are 0.71, 0.79, 0.90, 0.93 (published 0.768, 0.837, 0.934, 0.945). The bench does not choose
  the gate. The brightness of a lone capillary does: 6.5 um reads 0.34 of the plateau behind a gate of 10 um,
  0.44 at 6.5 um, 0.49 at 5 um, and real ridges need about 0.45. So the gate would have to be as short as the
  lumen, which is the law without a gate; on cells of 5 um a gate of 6.5 um cannot even be represented (its
  weights give 0.80 or 0.53 of the signal depending on where the lumen lies in its cell).
- The law without a gate on phantoms, measured by the measuring judge on the export prototype: Mo +6.2 to
  +6.6 um with a slope of -0.15 to -0.17 um per um of lumen; Su 0.709, 0.809, 0.917, 0.948 before the
  smoothing of the export and 0.614, 0.721, 0.875, 0.924 after it.
- In a rendered eye, E4, read as Mo read (the judge's `insitu`): this chain +6.0 um in the superficial slab
  (slope -0.36; apparent width 20.0 um, SD 5.6, smallest 11.0; Mo: 19.9, 5.9, 11) and +7.8 um in Mo's slab of
  both complexes; the thin volume +5.1 and +5.4, the export prototype +8.8 and +11.3, this chain without
  speckle +8.6 and +12.5.
- Real brightness: steps 4 and 7 together, E3 and E6 (tables in 3.7).

Not met by this step, as by neither prototype: Su's fall of the plateau with the sampling step (0.892 and
0.838 at 17.4 and 23.0 um; all variants 0.93 to 0.99); Mo's independence of the widening from the lumen;
Su's thin channels 4 to 8 % low after smoothing.

### 3.5 Scan plan (thin volume's events, export prototype's kinds; strips new)

For each volume, from its own stream (`plan`), with L its number of B-scans and M the `motion` setting of the
acquisition (1 at nominal):

    n ~ Poisson(`event_rate` x M)
    for each event, always in this order:
        line   = uniform integer in [2, L - 2)
        u      = uniform(0, 1): bright if u < `bright_share`, dark if u < `bright_share` + `dark_share`, else neither
        s      = uniform(`bright_strength`);  g = uniform(`dark_gain`)
        width  = 2 with probability 1/6, else 1                      lines that the bright or dark line covers
        step   = (uniform(-1, 1), uniform(-1, 1)) x `offset_um` x M   displacement of the eye, um
        hold   = uniform integer in [`hold_lines`[0], `hold_lines`[1]]
        offset[line : line + hold] += step;  bright[line : line + width] = max(.., s);  gain[line : line + width] *= g
    raise[l] = Exponential(`raise_mean`) with probability `raise_share` x min(M, 1 / `raise_share`), else 0, for every line l
    blinks (acquisition setting `blinks`, volume 0 only): each a band of uniform integer [`blink_lines`] lines
        from a uniform start in [0, L - 4)

For the merged picture, from the stream `strips`, for the rows (axis 0) and for the columns (axis 1):

    n ~ Poisson(`strip_rate`[axis] x M)
    for each strip: line, step and hold as above (no line, no gain)
        strip[axis][line : line + hold] += step

Every variate of an event is drawn whether it is used or not. The A-scan (i, j) of volume v reads its
cells at the place shifted by the offset of its B-scan in that volume plus strip[0][i] plus strip[1][j];
the sum is rounded to whole fine pixels and limited to 24 fine pixels per axis.

An **event** is what tracking and re-scanning leave behind in one volume: a displacement that lasts a few
B-scans and, in some, a B-scan whose repeats were decorrelated by the movement (bright) or that lost signal
(dark). On a device with one volume its held offset leaves a break at its start and one at its end. On a
device that merges two volumes by their mean it does not: the displaced lines of one volume lie as a
ghost at half weight over the undisplaced lines of the other. A **strip** is a run of lines of the merged
picture that is displaced in both volumes alike, which is what a failed registration of the two volumes
leaves; it has a break at each end and no doubling. On a device with one volume a strip along rows would
be an event without a line, so there `strip_rate` is (0, 0).

Why strips (the attack's fault 13, X6, and A6 of this session; the measuring judge's detector on nominal
pictures of `mesh_2001_3`): with the events of version 1 alone A3 had 0.03 and 0.01 breaks per picture
along rows and columns where real pictures have 0.20 and 0.23 (training folder; all 39 scans: 0.23 and
0.18); of the 222 ends of 111 planted held offsets the detector found 8, and reaching the real rate would
have taken four to five doublings of the vessels in every picture. With strips at rates of 0.4 and 0.3
per picture the detector finds 0.44 and 0.315 breaks per picture: 69 % of the ends of strips of 2 pixels
or more and 35 % of the smaller ones (one volume, P3: 38 % of the ends from 2 pixels on). The bright
lines are untouched (0.085 and 0.095 per picture; real 0.10 and 0.07).

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `event_rate` (per volume) | 0.35 | 0.45 | 1.0 | 1.4 | 0.95 | 0.9 | E: A3 as run in X6 and A6 (bright lines 0.085 and 0.095 per picture, real 0.10 and 0.07); P3 and P6 from X6 (0.6 gave 0.365 breaks per picture against the real 0.58 and 0.54); T3, T6, A6 as version 1, not met (below) |
| `strip_rate` (rows, columns per picture) | 0.18, 0.22 | 0.11, 0.20 | 0, 0 | 0, 0 | 0, 0 | 0, 0 | E: A3 from A6 (the rates run, 0.4 and 0.3, scaled by the real break rates of the training folder over the 0.44 and 0.315 found); A6 the same scale on its real 0.12 and 0.21, not run |
| `bright_share` | 0.3 | 0.5 | 0.7 | 0.8 | 0 | 0 | E, as run in X6 at 3 mm |
| `dark_share` | 0 | 0.05 | 0.15 | 0.25 | 0 | 0 | E, as run in X6 at 3 mm |
| `bright_strength` | 0.3 to 0.9 | 0.3 to 0.9 | 0.15 to 1.0 | 0.15 to 0.85 | - | - | F by the export designer (OCTAGON) for Triton; A for AngioVue |
| `dark_gain` | 0.6 to 0.9 | 0.6 to 0.9 | 0.6 to 0.9 | 0.6 to 0.9 | - | - | A (the export prototype's band gain) |
| `offset_um` | 30 | 30 | 12 | 12 | 30 | 30 | A (thin volume 30; export 12 for Triton); a break is found by the detector from 2 pixels on |
| `hold_lines` | 2 to 11 | 2 to 11 | 2 to 11 | 2 to 11 | 2 to 11 | 2 to 11 | A (thin volume) |
| `raise_share`, `raise_mean` | 0, 0 | 0, 0 | 0.3, 0.02 | 0.8, 0.02 | 0, 0 | 0, 0 | F by the export designer (0.03; his rows vary twice too much, 0.021 against 0.010 of the variance, hence 0.02); not met (below) |
| `blink_lines` | 3 to 12 | 3 to 12 | 3 to 12 | 3 to 12 | 3 to 12 | 3 to 12 | A (export) |

Where a share is 0 its range is not read; the preset then holds the values of A3.

Targets of the fit (measuring judge's detector, events per picture, mean over the real pictures; A3 on the
training folder of ROSE-1):

| Set | Pictures | Rows: all; bright; dark; breaks | Columns: all; bright; dark; breaks |
|---|---|---|---|
| A3 (ROSE-1, training folder) | 30 | 0.30; 0.10; 0.00; 0.20 | 0.30; 0.07; 0.00; 0.23 |
| A6 (Edmond) | 80 | 0.34; 0.17; 0.05; 0.12 | 0.51; 0.30; 0.00; 0.21 |
| T3 (OCTAGON) | 36 | 0.97; 0.78; 0.17; 0.17 | 0.06; 0.03; 0.00; 0.03 |
| T6 (OCTAGON) | 36 | 1.31; 1.19; 0.42; 0.06 | 0.03; 0.00; 0.00; 0.03 |
| P3 (AROMA) | 109 | 0.58; 0.00; 0.00; 0.58 | 0.06; 0.01; 0.00; 0.06 |
| P6 (AROMA) | 95 | 0.54; 0.00; 0.00; 0.54 | 0.00; 0.00; 0.00; 0.00 |

**Not met on Triton**, and the reason the fit has an order (4.3, step 7): in X6 the T3 start values gave
1.40 bright lines per picture against the real 0.78, of which only 0.66 were events of the plan; the other
0.74 were rows of the small raises, which the detector counts as bright lines too. One count has two
sources, so the raises are fitted first, with events off, and the events on what the detector finds beyond
them. Dark lines 0.29 (real 0.17), breaks 0.19 (0.17). The T3 and T6 numbers of the table are version 1's
and are known to give too many bright lines.

Left out on purpose: events that begin inside a B-scan (lines of part of the width). The panel named
full-width hairlines as a fault, but the detector counts whole rows on real pictures too and nothing
measures how many real lines are partial. The simpler rule stands; see risk R9.

### 3.6 Sampling (export)

The A-scan (i, j) of a volume takes the three maps of each cell, s[k], o[k] and l[k] of 3.4, at its place
shifted as 3.5 says, by the rule of 3.1 (the mean of four fine pixels). This gives, in the geometry that
the volume acquired, the noise-free signal S_v[k, i, j], the lumen share O_v[k, i, j] and the looks
Phi_v[k, i, j] = (sampled l) / (sampled o) where the sampled o is above 10^-6, else 0. Reference
algorithm: compute the three maps on the whole fine grid, then sample. An implementation may keep the
sampled cells of the undisplaced scan per fast axis and beam width (1.2) and compute the maps again only in
the bands of fine rows or columns that displaced lines need; a test requires the same arrays.

### 3.7 The looks an A-scan sees, speckle, projection (thin volume's place for the speckle; final chain)

For each volume v and A-scan, from the top cell down (k rising):

    b[k]     = O_v[k] x Phi_v[k]                              looks of blood in cell k under the beam
    above[k] = sum of b over the cells above k
    n[k]     = Phi_v[k] x clip((`looks_max` - above[k]) / b[k], 0, 1)     where b[k] > 0, else 0

    xi_v[k]  = exp(sd q - sd^2 / 2),   q = N^-1(N(z)^(1 / n[k])),   sd^2 = ln(1 + c^2),   c = `speckle_cv` x speckle setting
               N: the standard normal distribution function; q = z where n[k] = 1; no value where n[k] = 0;
               in float64, with N(z)^(1 / n) kept inside (0, 1 - 10^-16]
    z: standard normal, independent between cells and between volumes; along the fast axis an AR(1) series
       z_m = rho z_(m-1) + sqrt(1 - rho^2) e_m, z_0 = e_0, rho = `speckle_corr`; independent along the slow axis
    F_v,S = max over the cells k of slab S with n[k] > 0 of S_v[k] xi_v[k]           flow of the slab
    C_v,S = max over the same cells of S_v[k]                                        the same without speckle
    N_v,S = min(`looks_max`, sum over the same cells of n[k])                        looks seen in the slab (for 6.4)

A cell belongs to slab S at an A-scan if top_S <= z_k < bottom_S there (3.9 gives the bounds). A slab whose
top is defined from the ILM begins at the inner surface `z_ilm` of the layer file, which bulges over a
vessel that rises above the layer model (the capillary specification, 3.4 rules 5 and 6), and takes every
cell above that surface too, so that no lumen can lie above every slab. Where a slab has no cell that is
seen, F, C and N are 0. If `speckle_depth_um` > 0, z is first smoothed along depth with a Gaussian of that
FWHM, computed from the normals of the absolute cell numbers and divided by the root of the sum of the
squared weights; the default is 0 on every device. (E3's code started the series with z_0 = sqrt(1 -
rho^2) e_0 and divided the field by its standard deviation over the volume; the form above is stationary
and does not let a cell depend on the size of the volume. The difference is below what any test here
resolves.)

**What this says.** xi is the largest of n independent log-normal looks of mean 1: N(z)^(1 / n) is the
distribution function of the largest of n uniform numbers, for whole and for fractional n. The speckle
stands for the fluctuation of the decorrelation estimate of one resolution cell (few repeats, few red
cells), and the projection takes the largest cell. So a lumen reads, on average, `looks_gain(c, n)` times
its noise-free signal, where n is the number of its looks that the A-scan sees: 1.29 for a capillary of
6.5 um (2.3 looks), 1.74 for anything with 8 looks or more when `looks_max` is 8 (c = 0.45). That, not the
law of 3.4, sets a capillary against a wide vessel.

**An A-scan sees the first `looks_max` looks of blood**, counted from the top, each lumen by the share
of the beam it fills. Deeper in blood nothing is read: neither the lower part of a wide lumen nor a
vessel under it. The picture this stands for is that the reflectance falls under blood until the device
no longer reports a decorrelation; the form (a sharp limit, counted in looks) is the simplest that does
what the evidence asks, and it is a model of an effect like the speckle itself (risk R6). The evidence:

- Version 1 had no limit, and the plateau of a wide vessel rose with its calibre (the attack's fault 6): the
  axis of a straight vessel over the plateau gain read 0.94, 1.01, 1.10, 1.17, 1.21 at 30, 40, 60, 80, 100
  um. With the limit at 8 looks it reads 0.95, 1.00, 1.00, 1.00, 1.00 (A1, 8 seeds). V is then one unit
  whatever calibres a field holds: on the 6 mm network AngioVue HD has V at grey 184 and its 99th
  percentile at 200 (12 looks seen; 183 and 206 with 8), against the real 189 and 202; version 1 had 209
  to 216 and 221 to 225.
- Version 1 showed the lower part of a trunk at full brightness in every deeper slab that its lumen
  reaches (the attack's fault 2). On a phantom, a slab that begins 50 um under the ILM read 0.84, 1.00,
  1.08 of the plateau over vessels of 60, 80, 100 um; with the limit it reads 0 (A1). On the 6 mm network
  with real surfaces (A4; version 1: the attacker's X10): AngioVue HD, deep slab without removal, on wide
  superficial vessels 0.63 V (real 0.63 V, which is the tail weight; version 1 0.96 V); Triton
  6 mm, deep slab with removal, grey 67 on wide vessels against 67 beside them (real 70 against 78;
  version 1 201 against 73).
- A rival form was run and rejected (A1): a signal that falls as exp(-blood above / 25 or 50 um) also
  stops the rise and dims the trunks below, but it takes from wide vessels the looks that set them
  against capillaries (a 6.5 um capillary over the plateau goes from 0.42 to 0.62 and 0.57).

**Plateau gain.** `looks_gain(c, n)` is the expected largest of n looks:

    looks_gain(c, n) = mean over m = 0 ... 200000 of exp(sd N^-1(u_m^(1 / n)) - sd^2 / 2),  u_m = (m + 0.5) / 200001

At c = 0.45: 1.000, 1.239, 1.288, 1.383, 1.487, 1.741, 1.893, 2.003 for n = 1, 2, 2.3, 3, 4, 8, 12, 16; at
n = 8: 1.000, 1.427, 1.479, 1.741, 2.005 for c = 0, 0.27, 0.30, 0.45, 0.60. The **plateau gain of an
acquisition** is `plateau_gain(preset, speckle setting)` = `looks_gain`(`speckle_cv` x speckle setting,
`looks_max`). It is the unit "V" in which the preset gives noise, black and white: every vessel with at
least `looks_max` looks reads one V on average after projection (A1: 0.995 to 1.005 from 40 um on). It
follows the speckle setting of the acquisition, so that the setting changes the grain of a picture and
not the brightness of its wide vessels (5.3).

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `speckle_cv` | 0.45 | 0.45 | 0.30 | 0.30 | 0.30 | 0.30 | E: A2 and A4, below; F in fit step 2 |
| `looks_max` | 8 | 12 | 8 | 8 | 8 | 8 | E: A1, A2, A4, below; F in fit step 2 |
| `speckle_corr` | 0.15 | 0.15 | 0.15 | 0.15 | 0.5 | 0.1 | F by the export designer on the grain of wide vessels along rows (its autocorrelation at 1 px); as run in A4 on every preset. The first checkpoint does not see a wrong value (A7: 0.5 in place of 0.15 passes); T-A9 (c) tests it, and fit step 2 sets it |
| `speckle_depth_um` | 0 | 0 | 0 | 0 | 0 | 0 | E: see below |

Evidence 1: the core alone, A3, three bed-coded networks (mesh / units / growth), no static noise, the
measuring judge's code. Version 1 is E3 run again (A2: 2 seeds, E3's display, which puts the 99th
percentile of each picture at grey 209); the final chain is the mean of 16 seeds behind the display of
3.11 (A7, the runs of the first checkpoint). Real: ROSE-1, all 39 scans (the judges' numbers; the
training folder alone gives 0.563, 0.410, 0.176, 0.099 and 0.239 for the first five rows).

| Quantity, superficial slab | Real | Version 1 (one look per cell, no limit) | Final chain (looks by height, 8 seen) |
|---|---|---|---|
| capillary ridges / V | 0.556 | 0.519 / 0.523 / 0.517 | 0.543 / 0.547 / 0.548 |
| dimmest tenth of the ridges | 0.407 | 0.412 / 0.390 / 0.421 | 0.434 / 0.415 / 0.443 |
| beading, CV along a ridge | 0.177 | 0.161 / 0.161 / 0.155 | 0.158 / 0.161 / 0.154 |
| grain of wide vessels, CV | 0.098 | 0.106 / 0.109 / 0.106 | 0.113 / 0.117 / 0.116 |
| median grey / V | 0.235 | 0.266 / 0.234 / 0.246 | 0.276 / 0.246 / 0.262 |
| wide vessels at half height, um | 42.2 | 43.1 / 42.0 / 42.5 | 43.7 / 42.7 / 43.1 |
| ridge at half height, um | 20.9 | 19.6 / 20.7 / 20.0 | 19.7 / 20.8 / 20.1 |

So on networks the two changes leave E3's calibration where it was: the ridges rise by 0.03 V, towards
the real number, because V is no longer lifted by the widest vessels; beading and widths do not move;
the grain of wide vessels is 0.007 higher.

Evidence 2: the whole composition (3.8 to 3.11) at the start values of every preset, on networks of the
units design with their own depths and layer files (3 mm presets: eyes 2001 / 57; 6 mm presets: eye 2001),
saturated flow, three noise seeds each (A4, `a4_compose.py ... start`). Real: median over the pictures of
the set, for A3 over the training folder of ROSE-1. A star marks a rendered value that is not near by the
rule of 8.1.

| Quantity | A3 real | A3 chain | A6 real | A6 chain | T3 real | T3 chain | T6 real | T6 chain | P3 real | P3 chain | P6 real | P6 chain |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| capillary ridges / V | 0.563 | 0.549 / 0.611 | 0.492 | 0.503 | 0.513 | 0.525 / 0.581* | 0.512 | 0.556 | 0.514 | 0.565 / 0.572 | 0.718 | 0.693 |
| dimmest tenth of the ridges / V | 0.410 | 0.420 / 0.455 | 0.361 | 0.343 | 0.390 | 0.395 / 0.423 | 0.384 | 0.377 | 0.385 | 0.399 / 0.411 | 0.586 | 0.544 |
| beading, CV along a ridge | 0.176 | 0.156* / 0.152* | 0.164 | 0.158 | 0.159 | 0.141* / 0.136* | 0.151 | 0.137 | 0.171 | 0.152* / 0.147* | 0.173 | 0.164 |
| grain of wide vessels, CV | 0.099 | 0.112 / 0.115 | 0.086 | 0.101 | 0.062 | 0.079 / 0.060 | 0.053 | 0.079* | 0.076 | 0.107* / 0.102 | 0.107 | 0.142* |
| gap beside a ridge / V | 0.135 | 0.126 / 0.143 | 0.139 | 0.142 | 0.159 | 0.147 / 0.162 | 0.189 | 0.188 | 0.073 | 0.129* / 0.135* | 0.264 | 0.313* |
| wide vessels at half height, um | 42.7 | 42.6 / 40.0 | 64.9 | 66.3 | 42.5 | 41.2 / 41.2 | 78.0 | 81.5 | 44.0 | 41.1 / 40.7 | 57.0 | 58.4 |
| ridge at half height, um | 20.9 | 20.0 / 20.7 | 30.1 | 27.6 | 20.0 | 19.4 / 19.9 | 33.0 | 35.0 | 22.4 | 22.2 / 22.8 | 22.7 | 22.7 |
| plateau V, grey | 197 | 189 / 185 | 189 | 184 | 239 | 224 / 235 | 238 | 226 | 206 | 185 / 190 | 171 | 158 |
| 99th percentile, grey | 210 | 209 / 196 | 202 | 200 | 239 | 240 / 239 | 236 | 240 | 215 | 200 / 186* | 195 | 191 |
| autocorrelation along rows at 1 px | 0.734 | 0.783 / 0.764 | 0.725 | 0.752 | 0.760 | 0.795 / 0.775 | 0.667 | 0.732 | 0.761 | 0.773 / 0.749 | 0.511 | 0.597* |

Read with the stars: the widths are near on every preset, and so are the ridges but for one eye of T3;
the beading is 0.02 low on every 3 mm preset; the grain of wide vessels is near on A3, A6 and T3 and 0.03
high on T6, P3 and P6; the gap beside a ridge is twice too bright on P3 (3.9 has its zone). Nothing here
is fitted, and the eye decides as much as the instrument: the two eyes of a 3 mm column differ by up to
0.06 V in the ridges.

**One speckle for every device did not survive.** Version 1 wrote `speckle_cv` 0.45 and Su's B into all six
presets, on the evidence of E6, where a ceiling of the display at grey 240 had made Triton's wide vessels
smooth. Real Triton pictures have no such ceiling (3.11). Without it, and with what else the attack found
repaired, the one-volume devices at 0.45 have wide vessels about twice as grainy as real ones at the
speckle that gives the real beading. T3 on `units_2001_3`, real in brackets (A4, 2 to 3 seeds):

| `speckle_cv`, `overlap_b`, `looks_max` | Ridges (0.513) | Dimmest tenth (0.390) | Beading (0.159) | Grain (0.062) | Median (0.262) | Skeleton (15.7) |
|---|---|---|---|---|---|---|
| 0.45, 0.32, 8 (version 1's numbers) | 0.578 | 0.422 | 0.164 | 0.118 | 0.272 | 18.4 |
| 0.30, 0.32, 8 | 0.589 | 0.453 | 0.132 | 0.087 | 0.299 | 21.3 |
| 0.35, 0.32, 16 | 0.571 | 0.435 | 0.142 | 0.094 | 0.286 | 19.9 |
| 0.30, 0.50, 8 (the start values) | 0.525 | 0.395 | 0.141 | 0.079 | 0.255 | 17.3 |

Less speckle (a device with four repeats averages more) lowers grain and beading together and makes
capillaries too bright; a larger overlap constant brings them down again. So the start values of the
one-volume devices are `speckle_cv` 0.30 with B 0.50 (T3) and 0.55 (P3), and 0.30 with Su's B at 6 mm (T6,
P6, as run). **No setting that was run has the real grain and the real beading of a one-volume device at
once**: at the start values the beading is 0.01 to 0.02 low on all four, and the grain is near on T3
alone and 0.03 high on T6, P3 and P6 (table above). The chain has one source for both, and real
capillaries bead more than the speckle of their device accounts for. This is open (risk R6); fit step 2
reports the three misses and does not pretend to close them. Three forms of an extra beading of
capillaries were tried and rejected: more speckle variance on capillary cells raises their brightness by
0.10 V, and random gaps do not change the beading (E5); a lumen that differs from piece to piece along a
capillary (SD of the logarithm 0.13 and 0.25) leaves the beading at 0.158 to 0.159 and brightens the
ridges (A8).

**The looks seen are a start value per preset too.** A3 is near at 8 looks; on the 6 mm network A6 at 8
looks has ridges at 0.54 V (real 0.492) and a grain of 0.112 (0.086), at 12 looks 0.50 and 0.100, so A6
starts at 12. That one instrument should see 8 looks in one scan pattern and 12 in another is not
explained and is a warning (R6).

What these runs do not show. (i) Flow is saturated in A4; with the designs' own speeds, which are four to
seven times below the published ones, the flow response dims capillaries by a further 0.03 V and empties
the slabs (E3, E6; R2). (ii) Speckle correlated over 18 um of depth fits ridges and beading of A3 better in
E3 (0.557 to 0.561 V, 0.177 to 0.182) and the grain of wide vessels worse (0.134 to 0.146); independent
cells are the simpler choice and are kept. (iii) In real exports the plateau of a wide vessel changes
with its width and the chain's does not; 3.11 has the numbers.

### 3.8 Tails, lines of a volume, merging, smoothing (export)

For a slab whose top is not defined from the ILM, per volume:

    T_v,S = `tail_weight` x tails setting x max over the cells k above top_S with n[k] > 0 of S_v[k] xi'_v[k]

xi' is a second speckle of the same law and the same looks n[k] as xi (3.7), from the stream `tail`; one
field per volume serves every slab. The tail under a vessel is therefore `tail_weight` times a picture
value that the vessel could have had: a copy of a capillary is `tail_weight` of a capillary, a copy of a
trunk `tail_weight` of a trunk, each with a grain of its own. `tail_weight` is the brightness of the copy
of a wide vessel as a share of the vessel's own plateau. (Version 1 had `tail_weight` x plateau gain x
noise-free signal above x a grain, which makes the copy of a capillary 0.82 to 0.91 of the capillary,
because a capillary's own picture value has the gain of 2.3 looks and not of 8: the attack's fault 5.)

No further shadow is drawn under a vessel: what an A-scan does not see under blood (3.7) is the shadow of
this model, and under a wide vessel the deeper slab holds the tail and nothing else.

Then, per volume: F and T of a line are multiplied by the gain of its dark line, and are 0 in a blink band.
Volumes are merged by their mean (F_S, T_S, C_S). Each merged map is smoothed with a Gaussian of
`smooth_px` pixels (edges repeated). `smooth_px` stands for all blur beyond the bench beam: the optics of a
living eye, registration and merging, the interpolation of the export.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `tail_weight` | 0.61 | 0.61 | 0.61 | 0.61 | 0.61 | 0.61 | F by the export designer on the Edmond controls (80 pairs without removal; quartiles 0.52 to 0.66), carried to the other devices; as run in A4 |
| `smooth_px` | 0.5 | 0.5 | 0.55 | 0.55 | 0.58 | 0.42 | F by the export designer on the edge of wide vessels and the width of ridges; as run in E3, E6 and A4 |

Evidence (deep slab without removal; real: Edmond, AngioVue HD 6 mm): copy of wide vessels and correlation
with the superficial slab outside the zone are 0.48 and 0.32 in real pictures; the export prototype has
0.29 and 0.35, the thin volume 0.66 and 0.62 (measuring judge); version 1 of this chain 0.80 and 0.68 at
6 mm and 0.57 for the correlation at 3 mm (the attacker's X10 and X4); the final chain is in the table of
3.9. The panel found the trunks in the deep slabs of both prototypes smooth and grey (12 export tiles
and 4 thin-volume tiles of 24); here the tail has the grain of the vessel that casts it, which no panel
has seen.

### 3.9 Slabs, static noise, composition, removal

**Slabs** (D16). Bounds on the A-scan grid from `surfaces.slab_bounds`: top = surface + offset, bottom =
surface + offset, bottom raised to the top where it would lie above it. Offsets are um, positive downward;
`ILM` is `z_ilm`.

| Preset | Slab | Top | Bottom | Removal | Flow gain | Source |
|---|---|---|---|---|---|---|
| A3, A6 | `superficial` | ILM | IPL_INL - 9 | no | 1.0 | Lavia 2019, default of the AngioVue software |
| | `deep` | IPL_INL - 9 | OPL_ONL + 9 | yes (A6: no) | 1.25 | the same; gain: below |
| | `all` | ILM | OPL_ONL + 9 | no | 1.05 | both complexes; gain: below |
| T3, T6 | `superficial` | ILM | IPL_INL - 9 | no | 1.0 | AngioVue's cut (D16). Published and not used: ILM + 2.6 to IPL_INL + 15.6 |
| | `deep` | IPL_INL - 9 | OPL_ONL + 9 | yes | 1.25 | published and not used: IPL_INL + 15.6 to + 70.2; gain: E6 |
| | `all` | ILM | OPL_ONL + 9 | no | 1.05 | as AngioVue's; rendered in A4, and no real Triton picture of this slab was measured |
| P3, P6 | `superficial` | ILM | ZEISS_IPL | no | 1.0 | Zeiss rule (AROMA record) |
| | `deep` | ZEISS_IPL | ZEISS_OPL | yes | 1.0 | the same; gain: E6 |
| | `all` | ILM | ZEISS_OPL | no | 1.0 | both slabs; rendered in A4, and no real picture of this slab was measured (AROMA exports `retina`) |
| | `retina` | ILM | RPE | no | 1.0 | whole retina, as AROMA exports it; not run in either version |

A6 has `removal` off for `deep` because the only real pictures of that device and slab (Edmond) were
exported without it; `preset("angiovue_6mm_hd", ...)` with the rule replaced gives the other. Optional slabs
that any preset may be given by replacing `slabs`: `intermediate` (IPL_INL - 9 to INL_OPL + 6) and
`deep_plexus` (INL_OPL + 6 to OPL_ONL + 9), Lavia's custom split.

**The flow gain of a slab** multiplies the in situ flow of the slab in the composition below, and nothing
else: not its noise, not its tails. Evidence that the real factor is of this kind (39 ROSE-1 scans,
measuring judge's files): the avascular zone of the deep picture and of the picture of both complexes have
the same level (mean 0.114 and 0.114 V, SD 0.078 and 0.075), which a gain of 1.25 on one whole slab and
1.05 on the other would not leave; and the export designer fitted the deep noise and the removal residue
on deep pictures as exported, so a gain on the whole slab counts it twice. Version 1 multiplied the whole
slab, in the display: the deep zone came out at 0.137 V (real 0.114) and wide superficial vessels at grey
95 in the deep slab (real 63) (the attack's fault 8, X4); with the gain on the flow alone the same run
gives 0.110 and 84, and A4 below 0.12 and 67. The values 1.25 and 1.05 are start values (E): the measuring
judge found (4.5 of `measure.md`) that where the deep slab is the brighter the combined picture shows grey
50, 90, 130, 170 as 39, 71, 105, 142, and where the superficial is, as 51, 93, 139, 183. That is a deep
slab 1.20 to 1.28 times the combined one, where 1.25 / 1.05 gives 1.19, and a superficial factor that runs
from 1.02 to 1.08 with the grey level, which no single gain can be (the attack's fault 20). Fit step 3 sets
both gains on capillary ridges alone and reports these pairs as a check that is not expected to close.

Evidence for the slab rules, deep slab, real against the version 1 chain (E6; mesh / units / growth; flat
cuts; flow response on the designs' slow speeds): T3 ridges 0.624 against 0.632 / 0.667 / 0.651 V, density
0.401 against 0.386 / 0.454 / 0.392, skeleton 20.7 against 22.1 / 22.9 / 20.7 mm/mm2. P3 ridges 0.382
against 0.395 / 0.414 / 0.413, density 0.068 against 0.068 / 0.106 / 0.090, skeleton 2.9 against 4.3 / 5.7 /
5.3, 99th percentile 125 against 124 / 138 / 132. With the published Triton offsets: density 0.196,
skeleton 12.4, median 0.067 at a gain of 1.65. With the slabs cut from real surfaces the Zeiss rule dips
under the deep bed inside 0.9 mm (at 0.5 mm the cut lies at 101 to 121 um and INL/OPL at 77 to 98 um), so
that 20 to 21 % of the deep bed of a 3 mm field is in the superficial slab only (the attacker's X9); this
helps the picture (P3 deep density 0.063 and skeleton 3.2 with real surfaces against 0.093 and 4.8 with
E6's flat cut; real 0.068 and 2.9). The final chain on real surfaces is in the table at the end of this
section.

**Static noise** (export prototype's law and numbers; the zones are new). Each preset has two zones,
`noise[0]` with the bounds of its superficial slab and `noise[1]` with those of its deep slab. For a zone
Z, once per acquisition, on the A-scan grid of the picture (array axis 0: rows, axis 1: columns):

    z   = standard normal field, Gaussian-filtered with sigma `corr_fast_px` along the rows of the picture (array
          axis 1: along a B-scan of volume 0) and `corr_slow_px` along its columns (array axis 0: across those
          B-scans), wrapped at the edges, divided by its standard deviation
    u_Z = clip(N(z), 1e-9, 1 - 1e-9)                    N: the standard normal distribution function
    K_Z = `cells_min` + `cells_per_um` x thickness of Z at the A-scan (um)

A slab S takes from every zone Z, with psi = 1 where S contains Z at the A-scan (also where Z has no
thickness there) and else the share of Z's thickness that lies in S:

    x     = Q(u_Z^(1 / (psi K_Z)))              Q: quantile of the family; nothing where psi K_Z = 0
            laplace: -ln(2 (1 - u)) for u >= 0.5, ln(2 u) below;  normal: N^-1(u)
    N_S,Z = max(0, (`offset` + `scale` x) x plateau gain of the acquisition x g x background setting)
    N_S   = largest N_S,Z over the zones;  0 in a blink band
    g     = max(0.55, 1 + 2.164 Lr)             Lr: log10 of the reflectance at the A-scan (section 5.2)

x is distributed as the largest of psi K independent values of the family: the projection over psi K
resolution cells of static tissue. Because a zone has one field, the slab of both complexes shows the noise
of the two single slabs where each is the larger, and a slab that holds part of a zone shows a weaker
version of the same field. g is the law of Gao 2016 for the mean (Da = 5.60e-5 S - 0.0391, S = 800 log10 R +
const; 0.0207 at the mean S of 1067), with the floor that the paper has below S of about 900 (research
file, row 8): g stays at its value at S = 900, 0.55. (Version 1 took the line to zero: the noise was then
exactly 0 at a reflectance 0.46 decades down while the flow was still at full strength, which tilt,
vignette and floaters reach.) The fall of the relative spread of the background with signal strength,
which the same paper gives (target B7), is not built: both prototypes miss it, a second gain for the
spread would be a new construction on a law that is cut at zero, and the simpler form, one gain, is kept.

| Zone | Field | A3 | A6 | T3 | T6 | P3 | P6 |
|---|---|---|---|---|---|---|---|
| inner | `family` | laplace | laplace | laplace | laplace | normal | normal |
| | `scale`, `offset` | 0.0381, 0 | 0.0422, 0 | 0.062, 0 | 0.0602, 0 | 0.0549, 0.1333 | 0.124, 0.2878 |
| | `cells_min` | 1.91 | 1.19 | 0.68 | 1.14 | 1 | 1 |
| | `cells_per_um` | 0.046 | 0.053 | 0.058 | 0.054 | 0 | 0 |
| | `corr_fast_px`, `corr_slow_px` | 0.6, 0.6 | 0.75, 0.75 | 0.55, 0.55 | 0.55, 0.55 | 0.85, 0.6 | 0.4, 0.3 |
| outer | `family` | laplace | laplace | laplace | laplace | normal | normal |
| | `scale`, `offset` | 0.0586, 0 | 0.0571, 0 | 0.0366, 0 | 0.0376, 0 | 0.0413, 0.0776 | 0.0902, 0.2016 |
| | `cells_min` | 5.94 | 4.32 | 14 | 14 | 1 | 1 |
| | `cells_per_um` | 0.036 | 0.038 | 0 | 0 | 0 | 0 |
| | `corr_fast_px`, `corr_slow_px` | 0.55, 0.55 | 0.7, 0.7 | 0.55, 0.55 | 0.55, 0.55 | 0.7, 0.5 | 0.4, 0.3 |

All F by the export designer, per slab of his prototype, on the avascular zone of real pictures (mean, SD,
share of black pixels and its fall towards the edge of the zone, skewness, two autocorrelations): A3 on
ROSE-1 (all 39 scans) and UT-FSOCTA, A6 on the Edmond controls, T on OCTAGON, P on AROMA; P3 from his
variant with an unsharp mask, which is the one that has a local background as this chain has.
`cells_per_um` is D: his cells in tissue less his cells in the pit, over the nominal thickness of the zone
outside the pit (102 um inner, 88 um outer). They are start values for fit step 5; the numbers of the
real zone and of the chain at these start values are in the table at the end of this section.

**K is a straight line in the thickness, and stays one.** The export designer fitted his numbers with a
profile of his own, which reaches the tissue value of K at 1.5 zone radii (0.34 to 0.46 mm); in the layer
model the inner zone is 15 to 29 um thick at 0.3 mm and reaches its 102 um only at 1.0 mm, so the straight
line gives K 2.6 to 3.3 at 0.3 mm where his profile has 5.5 to 6.3 (the attack's fault 9, X9). The attack
proposed a saturating law, K = `cells_min` + (cells in tissue - `cells_min`) (1 - exp(-thickness / h)).
Both were run against the two real statistics that exist (A4, A3 on two eyes with real surfaces, two
seeds; real, all 39 ROSE-1 scans: zone mean 0.024 V, SD 0.033, share of black pixels 0.40, and share of
black pixels of the whole picture 0.019; the training folder alone: 0.025, 0.034, 0.37 and 0.018):

| Law of K | Zone: mean; SD; black (eyes 2001 / 57) | Black share of the picture |
|---|---|---|
| straight line (this specification) | 0.037 / 0.036; 0.042 / 0.044; 0.30 / 0.35 | 0.016 / 0.025 |
| saturating, h = 12 um | 0.054 / 0.044; 0.046 / 0.047; 0.13 / 0.26 | 0.007 / 0.013 |
| saturating, h = 12 um, from a floor of 6 um (eye 2001) | 0.045; 0.044; 0.22 | 0.009 |
| saturating, h = 20 um, from a floor of 4 um (eye 2001) | 0.044; 0.044; 0.22 | 0.010 |

The saturating law fills the zone itself with noise, because in the layer model the slab is already 5 to
16 um thick inside the zone; and the export prototype, which has the fitted profile, has too few black
pixels in the whole picture (0.011 against 0.019, measuring judge). So the straight line is kept, the fit
of step 5 gets the ring round the zone and the whole picture as explicit statistics, and the saturating
form (a third number per zone) is the next thing to try if core and ring cannot be met together.

**Composition and removal** (export prototype's "resolved" rule), with rho = `removal_residue` and gain_S
the flow gain of the slab:

    slab from the ILM:               L_S = max(gain_S F_S, N_S)
    slab below, removal off:         L_S = max(gain_S F_S, T_S, N_S)
    slab below, removal on:          kept = F_S where F_S > rho T_S, else 0
                                     L_S  = max(gain_S kept, rho T_S, N_S);  raw_S = max(gain_S F_S, T_S, N_S)

In situ flow survives where it stands out from the tail above it, and the tail is left at a share rho.
`shot.raw[S]` is the display of raw_S. Masks for the labels: `replica` = T_S > max(gain_S F_S, N_S) and
T_S > 0; `replica_left` = rho T_S > max(gain_S kept, N_S) and T_S > 0; `removed_flow` = gain_S F_S > N_S and
kept = 0 and F_S > 0.2 x the plateau gain of the acquisition.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `removal_residue` | 0.55 | 0.55 | 0.48 | 0.48 | 0.26 | 0.26 | F by the export designer on the grey level over wide superficial vessels in the deep slab; as run in A4 |

The rule and its numbers come from the export prototype, where a vessel lies in one slab only. They hold
here because of the limit on the looks (3.7): under a trunk the deeper slab has the tail and nothing in
situ, as in his chain. Without the limit no residue mends the trunks (the attack's fault 2).

**The zone and the deep slab of the final chain** (A4, as the table of 3.7: start values, networks of the
units design with their own surfaces, saturated flow, three seeds; real medians, A3 on the training
folder; a star: not near by the rule of 8.1). The avascular zone and the black pixels of the superficial
picture:

| Quantity | A3 real | A3 chain | A6 real | A6 chain | T3 real | T3 chain | T6 real | T6 chain | P3 real | P3 chain | P6 real | P6 chain |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| zone: mean / V | 0.025 | 0.036 / 0.034 | 0.021 | 0.033 | 0.027 | 0.044 / 0.035 | 0.042 | 0.053 | 0.108 | 0.118 / 0.114 | 0.234 | 0.250 |
| zone: SD / V | 0.034 | 0.041 / 0.042 | 0.039 | 0.042 | 0.040 | 0.056 / 0.049 | 0.061 | 0.058 | 0.048 | 0.069* / 0.066* | 0.093 | 0.114 |
| zone: share of black pixels | 0.373 | 0.309 / 0.362 | 0.526 | 0.400 | 0.335 | 0.279 / 0.316 | 0.264 | 0.224 | 0.008 | 0.059* / 0.060* | 0.011 | 0.025 |
| share of black pixels of the picture | 0.018 | 0.016 / 0.025 | 0.021 | 0.008* | 0.018 | 0.023 / 0.029* | 0.010 | 0.009 | 0.201 | 0.089* / 0.082* | 0.035 | 0.003* |

The deep slab, with the device's removal of projections (A6: without, as its real pictures are):

| Quantity | A3 real | A3 chain | A6 real | A6 chain | T3 real | T3 chain | T6 real | T6 chain | P3 real | P3 chain | P6 real | P6 chain |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| capillary ridges / V | 0.677 | 0.681 / 0.711 | 0.563 | 0.536 | 0.624 | 0.630 / 0.670 | 0.568 | 0.507* | 0.382 | 0.419 / 0.409 | 0.482 | 0.493 |
| 99th percentile, grey | 206 | 194 / 196 | 193 | 154* | 215 | 215 / 233 | 203 | 178* | 125 | 125 / 126 | 127 | 122 |
| beading of the ridges, CV | 0.189 | 0.164* / 0.158* | 0.192 | 0.156* | 0.174 | 0.151* / 0.147* | 0.198 | 0.169* | 0.215 | 0.199 / 0.202 | 0.232 | 0.230 |
| zone: mean / V | 0.116 | 0.119 / 0.117 | 0.112 | 0.103 | 0.073 | 0.097* / 0.099* | 0.085 | 0.101 | 0.063 | 0.067 / 0.064 | 0.155 | 0.170 |
| zone: SD / V | 0.078 | 0.077 / 0.076 | 0.099 | 0.075 | 0.028 | 0.048* / 0.048* | 0.048 | 0.055 | 0.043 | 0.048 / 0.047 | 0.085 | 0.098 |
| correlation with the superficial slab | 0.175 | 0.047 / 0.073 | 0.320 | 0.437 | 0.269 | 0.034* / 0.061* | 0.241 | 0.027* | -0.017 | 0.064* / 0.062* | 0.009 | -0.021 |
| copy of wide superficial vessels | -0.062 | -0.072 / -0.017 | 0.482 | 0.420 | -0.005 | -0.084 / -0.062 | -0.048 | 0.004 | -0.018 | -0.016 / -0.070* | 0.089 | -0.103* |
| grey on wide superficial vessels | 60 | 67 / 75 | 120 | 116 | 85 | 70 / 80 | 70 | 67 | 27 | 24 / 22 | 55 | 30* |
| grey beside them | 71 | 77 / 77 | 55 | 59 | 86 | 83 / 89 | 78 | 67* | 31 | 26 / 32 | 47 | 39 |
| density, fixed rule | 0.420 | 0.518 / 0.532 | 0.346 | 0.458 | 0.401 | 0.459 / 0.485 | 0.409 | 0.327 | 0.068 | 0.088 / 0.086 | 0.229 | 0.157 |
| skeleton, mm/mm2 | 21.7 | 26.7 / 26.5 | 11.4 | 16.8 | 20.7 | 24.6 / 25.2 | 13.1 | 9.7 | 2.9 | 4.8 / 4.5 | 11.7 | 8.8 |

Read with the stars. Faults 2, 5 and 8 of the attack are closed in these numbers: the grey level on wide
superficial vessels in the deep slab is near on every preset but P6, the copy on every preset but P6 and
one eye of P3, and without removal A6 has the tail weight and no more (grey 116 of V 184 against 120 of
189). What is not near:

- the residue on P6: grey 30 on wide vessels against 55 and a copy of -0.10 against +0.09; its
  `removal_residue` of 0.26 is carried from P3 and is too small there, as the measuring judge found for the
  export prototype (-0.21): the residue is fitted per preset (step 6);
- the correlation of the two slabs after removal on Triton (0.03 to 0.06 against 0.24 to 0.27) and, less,
  on A3: the rule leaves less in common than the devices do;
- the beading of the deep ridges on AngioVue and Triton, 0.02 to 0.04 too smooth;
- the zone of T3's deep slab (0.10 V against 0.07, SD 0.05 against 0.03), the SD and the black share of
  P3's superficial zone, and the black share of the whole picture on A6, P3 and P6 (P3: 0.09 against 0.20):
  the noise numbers of these presets were fitted behind another display (the attack's fault 12), which
  is why the display is fitted before the noise (4.3, steps 4 and 5);
- the fullness of the deep slabs of AngioVue (density 0.46 to 0.53 against 0.35 to 0.42) and their
  skeleton, with saturated flow: R2, and never a number the instrument is fitted on.

### 3.10 Bright lines of bulk motion (export)

With G the plateau gain of the acquisition:

    rise  = mean over the volumes of clip((bright + raise of the B-scan) x texture_v, 0, 1)
            texture_v: log-normal, mean 1, CV 0.35, independent per A-scan
    tau_S = min(1, thickness of slab S at the A-scan / 50 um)
    L_S  <- L_S + rise x tau_S x (G - L_S)    where L_S < G, outside blink bands

Movement of the eye between the repeats of a B-scan decorrelates static tissue: every value below that of
free flow rises towards it by the share that the event drew. A line of one of two merged volumes shows at
half strength. The rise fades where the slab is thin (the pit). Applied after smoothing, so a line is one
pixel sharp. 50 um and the CV of the texture are assumed (the export prototype used a fixed profile of the
pit and a gamma law of the same CV).

### 3.11 Display and export (export prototype's chain; a white per picture where the device has one)

With d = L_S / G (the picture in units of V; G the plateau gain of the acquisition), in this order:

    d <- d x display_gain setting
    d <- max(d - `row_offset_removal` x processing x (m_i - trend_i), 0)     m_i: mean of row i; trend: m smoothed
                                                                             with a Gaussian of 15 rows
    d <- max(d - a x processing x Gauss(d, sigma_um / p), 0)                 (a, sigma_um) = `local_background`
    b  = `black` + black_shift setting
    w  = `white`                                                             where `white_percentile` is None
       = b + (q - b) x 255 / `white_grey`   otherwise; q: the `white_percentile` of d of the superficial
                                            slab of this shot, at this point of the chain (all its pixels)
    v  = clip((d - b) / (w - b), 0, 1)^`gamma`
    v  = round(v (`levels` - 1)) / (`levels` - 1)                            if `levels` < 256
    grey = round(255 v), uint8
    resize to `export_pixels` (bicubic) if it differs from `a_scans`; JPEG at `jpeg_quality` and back if set

Both Gaussians (the trend of the row means and the local background) repeat the edge value (mode
"nearest", as E6 ran). `shot.linear[S]` is d after the first line. The flow gain of a slab is not here
any more: it is in the composition (3.9). The white of a shot, w, is in its record. As run (A4, Triton,
where b is 0 and nothing is subtracted) w is the 99th percentile of the superficial picture x 255 / 240;
the form with b is the same rule for a black that is not 0, and is not run.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `white` | 1.30 | 1.36 | - | - | 1.08 | 1.55 | E for A3, P3 (E3, E6: 99th percentile of the superficial slab at the real grey level); A6 and P6 F by the export designer in his chain, as run in A4 |
| `white_percentile`, `white_grey` | - | - | 99, 240 | 99, 240 | - | - | F: in all 36 OCTAGON pictures of each field the plateau and the 99th percentile lie at grey 239 (238 to 241); E: the percentile that is scaled (X13b, A4) |
| `black` | 0 | 0 | 0 | 0 | 0 | 0.045 | F by the export designer (P6); P3: 0 with the local background |
| `gamma` | 1 | 1 | 1 | 1 | 1 | 1 | A: a straight display; nothing in the pictures settles a bend (measuring judge, limits) |
| `levels` | 84 | 84 | 256 | 256 | 256 | 256 | F: grey levels used by ROSE-1 and Edmond pictures (export designer) |
| `jpeg_quality` | - | - | 75 | 75 | - | - | F: read from OCTAGON's files (export designer) |
| `local_background` | 0, 0 | 0, 0 | 0, 0 | 0, 0 | 0.35, 60 | 0, 0 | E: E6 (P3). The thin volume has 0.6 and 0.3 with 60 um; real P6 pictures have 3.5 % black pixels against 20 % at 3 mm, so P6 starts without (but see the plateau against the width, below) |
| `row_offset_removal` | 0 | 0 | 0 | 0 | 0.65 | 0.9 | F by the export designer on the share of the variance in whole rows (AROMA: 0.0003 and 0.0000) |
| `export_pixels` | 304 | 400 | 320 | 320 | 300 | 500 | the real pictures of each set have the acquisition grid |

**Triton: a white per picture, no ceiling.** Version 1 read "plateau and 99th percentile at grey 239 in
every OCTAGON picture" as a ceiling of the display at grey 240. Real pictures run evenly up to 255 and
clip there: each picture is scaled to its own bright end (the attack's fault 7, X13 and X13b; OCTAGON 3 mm
superficial, 36 pictures, against the chain with the same signal and noise, JPEG 75):

| | Per mille of pixels at grey 226 / 236 / 240 / 246 / 255 | 238 to 241 | above 241 |
|---|---|---|---|
| real | 0.72 / 0.66 / 0.66 / 0.56 / 2.19 | 0.26 % | 0.89 % |
| ceiling at 240 (version 1) | 1.28 / 2.09 / 2.24 / 1.51 / 1.70 | 0.91 % | 1.81 % |
| white per picture (99th percentile at 240, clipping at 255) | 0.47 / 0.50 / 0.45 / 0.45 / 3.46 | 0.18 % | 0.88 % |

The ceiling was what had made Triton's wide vessels smooth in E5 and E6 (it clipped their grain); without
it their grain is the chain's own, and that is what 3.7 reports. One thing is still off behind the white
per picture: in real pictures V equals the 99th percentile; in the chain V lies below it by as much as
the wide vessels are too grainy (T3 in the table of 3.7).

**Local background on PLEX Elite**, E6, P3: share of black pixels 0.000 without, 0.21 with 0.35 x a Gaussian
of 60 um (real 0.20), 0.36 with 0.6; gap beside a ridge 0.120, 0.07 to 0.10, 0.036 V (real 0.073). That was
without the zone noise; with the noise numbers of the table the black share is half the real one (3.9),
which fit steps 4 and 5 have to mend together. Panel: real PLEX tiles are contrast-enhanced with 11 to
17 % black pixels.

**The plateau of a wide vessel against its width** (new target; the attack's fault 6). Read with the
measuring judge's wide-vessel measure per 100 um piece: plateau over V of the picture, regressed on the
width at half height, alone and with the distance of the piece from the centre of the picture held
(A3 of this session; open sets whole, ROSE-1 training folder only):

| Real set | Pictures, pieces | Per 10 um of width | With the place held |
|---|---|---|---|
| Edmond (AngioVue HD 6 mm) | 80; 6,422 | -0.027 +- 0.001 | -0.028 +- 0.001 |
| ROSE-1, training folder (AngioVue 3 mm) | 30; 515 | -0.015 +- 0.002 | -0.010 +- 0.002 |
| AROMA 6 mm (PLEX Elite) | 95; 9,900 | -0.015 +- 0.0004 | -0.014 +- 0.0005 |
| AROMA 3 mm (PLEX Elite) | 109; 1,524 | -0.030 +- 0.003 | -0.031 +- 0.003 |
| OCTAGON 6 mm (Triton) | 36; 1,662 | +0.005 +- 0.001 | +0.005 +- 0.001 |
| OCTAGON 3 mm (Triton) | 36; 877 | +0.012 +- 0.001 | +0.012 +- 0.001 |

So in real exports a wider vessel is dimmer on AngioVue and PLEX Elite and a little brighter on Triton,
and the place in the picture does not explain it (only on ROSE-1 a third of the fall is a fall towards
the rim: 0.05 V per mm from the centre). The final chain, same reading on the rendered pictures of A4:

| Preset | Pieces | Plateau over V per 10 um of width |
|---|---|---|
| A3, `units_2001_3` | 138 | -0.0314 +- 0.0130 |
| A6, `units_2001_6` | 317 | +0.0010 +- 0.0006 |
| T3, `units_2001_3` | 116 | -0.0346 +- 0.0128 |
| T6, `units_2001_6` | 167 | +0.0019 +- 0.0007 |
| P3, `units_2001_3` | 69 | -0.0512 +- 0.0135 |
| P6, `units_2001_6` | 558 | -0.0007 +- 0.0005 |

At 6 mm the chain is flat (version 1: +0.009 to +0.013, which is Triton's sign and about its size, by a
mechanism that also put the trunks into the deep slab). At 3 mm the rendered slope is -0.03 to -0.05 with
a standard error of 0.013, on 69 to 138 pieces of the same few vessels behind all three presets: one
network cannot tell it from zero or from the real numbers, and the eight eyes of the report have to
(work package 11). Two things follow. On PLEX Elite the fall is what a local background
subtraction does, since a Gaussian of 60 um takes more from the middle of a wide vessel than of a narrow
one: P6 with 0.2 x a Gaussian of 72 um reads -0.0088 +- 0.0011 against -0.0028 without (A4, at a speckle
of 0.45; the arithmetic gives -0.010 for that amount), and the black share of the picture becomes 0.028
(real 0.035; 0.003 without) while V falls behind the fixed white; so the slope is a statistic of fit step
4, and P6's `local_background` is expected to come out above 0. On AngioVue nothing in the chain gives
the fall, and on Triton nothing gives the rise: **not met**, risk R6.

Dropped from the designs: the thin volume's row noise for PLEX Elite (its rows carry 0.016 and 0.050 of the
variance against 0.0003 and 0.0004 real, and its detector finds 0.5 line events per picture without any
motion); the export prototype's `tissue` terms of the PLEX background (they "only reproduce the observation"
that gaps are darker than the pit, which the local background does); version 1's ceiling and its gain
per slab in the display.

### 3.12 The record of a shot

`shot.record` holds: the name of the preset and the fields that were replaced; the seed; the settings of the
acquisition; the plateau gain of the acquisition and the white of the shot; per volume the fast axis, the
list of events (line, kind, strength or gain, width, step in um, hold), the displacement of every B-scan in
fine pixels and in um, the blink bands; the strips (axis, line, step, hold); the reflectance map Lr and its
parts; the maps `rise` (bright lines), `line_gain` (dark lines), `blink`, `displacement_um` (largest over
the volumes, strips included), `doubling_um` (two volumes: distance between the places the two volumes
took for an A-scan), `replica`, `replica_left`, `removed_flow` per slab; and counts: the lumen area
fraction of each slab, the share of the lumen that lies in none of the slabs asked for, the share of the
lumen of each slab that no A-scan sees (3.7), segments without a speed, segments with speed 0.

### 3.13 Not modelled

Axial shape of the signal and any volume export (the cells exist; a volume would need an axial point-spread
function and layer reflectances, both unmeasured); any shadow beyond "an A-scan sees the first `looks_max`
looks of blood" (static tissue under a vessel keeps its noise); the change of the plateau of a wide vessel
with its width on AngioVue and Triton (3.11); a source of capillary beading other than the speckle (3.7);
loss of capillaries with signal strength (neither prototype has the published fall of density of 0.4 to
0.5 % per unit of the signal strength index); the device's own registration of two volumes (the merge is a
mean; its failures are the strips of 3.5); segmentation errors of the slab surfaces; the slab icon that the
AngioVue export stamps into ROSE-1 pictures (rows 273 to 296, columns 7 to 21: the harness masks it out).
What is left of the raster of cells: the brightness of a capillary still varies by 3 to 5 % with its depth
modulo 5 um (3.2).

### 3.14 Cost

Timed in A4 (the final chain as scripts: unoptimised numpy, one core of a machine that other jobs share;
the peak is of the whole process with the judge's measures loaded):

| Preset, network | Cells | Occupancy and looks (s) | Beam and law (s) | One acquisition of three slabs (s) | Peak of the process (GB) |
|---|---|---|---|---|---|
| A3, `units_2001_3` | 44 | 16 | 7.2 | 3.9 | 0.72 |
| A3, `units_57_3` | 46 | 19 | 6.4 | 3.4 | 0.74 |
| A6, `units_2001_6` | 55 | 61 | 14.4 | 9.7 | 1.30 |
| T3, `units_2001_3` | 44 | 12 | 3.2 | 1.7 | 0.59 |
| T3, `units_57_3` | 46 | 17 | 3.2 | 2.7 | 0.61 |
| T6, `units_2001_6` | 55 | 77 | 3.9 | 3.4 | 0.72 |
| P3, `units_2001_3` | 44 | 18 | 2.8 | 2.3 | 0.54 |
| P3, `units_57_3` | 46 | 23 | 3.2 | 2.1 | 0.54 |
| P6, `units_2001_6` | 55 | 96 | 17.2 | 9.8 | 1.31 |

The 3 mm networks have 86,000 to 92,000 segments drawn, the 6 mm network 336,000 to 347,000 (by the
grid of the preset). Occupancy is a loop over segments and is three quarters of a scene; it has to be
vectorised over segments (work package 2), which should take a 6 mm scene from over a minute to
seconds. The beam step is three Gaussian filters per cell
and volume. An acquisition is cheap, as D2 wants. Not timed: displaced sampling (X6: about 0.1 s more per
picture), the labels, the randomiser. The labels were two thirds of a scan in the export prototype (7.8 of
11 to 15 CPU s at 3 mm; 11 to 28 s at 6 mm, engineering judge); here the scene keeps the fine maps they
need (1.2), and T-A17 times them and prints the number that belongs in this section.

Memory: three uint8 arrays of cells x fine pixels (0.07 GB each at A3, 0.15 GB at A6, 0.23 GB at P6), one
cell's fine maps alive at a time in the beam step, and the caches of 1.2. The limit of 2 GB per process
holds on every preset at the fovea (55 cells; largest run 1.35 GB), so four processes at 6 mm need 5.4 GB.
It does not hold for a 6 mm field on the disc as dense arrays (134 cells: 0.57 GB each on P6). Most cells
of most fine pixels are empty, so an implementation may keep each cell's arrays cropped to the box that
holds its lumen, or sparse; no result may depend on how they are stored, and a scene whose dense arrays
would pass 1.2 GB has to be stored that way.

**A data set of 10,000 scans** (the attack's fault 15; eye 8 s as timed there, network 5 to 10 s at 3 mm by
the capillary specification and taken as four times that at 6 mm, scene and acquisition from the table,
labels from the export prototype until T-A17 has measured them):

| | 3 mm | 6 mm |
|---|---|---|
| eye, network, scene, one acquisition, labels: seconds per scan with one scan per scene | 8 + 5 to 10 + 15 to 26 + 2 to 4 + 6 to 10 = 36 to 58 | 8 + 20 to 40 + 75 to 114 + 3 to 10 + 11 to 28 = 117 to 200 |
| CPU hours per 10,000 scans, one scan per scene | 100 to 160 | 325 to 555 |
| the same with four scans per scene | 40 to 70 | 110 to 220 |
| days in four processes (7.2), one scan per scene | 1.0 to 1.7 | 3.4 to 5.8 |
| files; size | about 8 per scan and 9 in the harness folders: 170,000; of the order of 15 GB | the same count; of the order of 30 GB |

One scan per scene, the default, buys a new eye for every picture at the price of eye, network and scene;
several scans per scene vary the instrument on the same anatomy at a tenth of the cost per picture.

## 4. Device presets

### 4.1 The record

`Preset` is a frozen dataclass (thin volume). Its fields, in the order of the chain:

| Field | Type | Read in |
|---|---|---|
| `name`, `device` | str | record; `device` is the name the harness knows (section 7) |
| `field_mm`, `a_scans`, `b_scans`, `export_pixels` | float, int, int, int | 3.1, 3.11 |
| `volumes`, `repeats`, `interscan_ms` | int, int, float | 3.1, 3.3; `repeats` is recorded and not read |
| `beam_fwhm_um`, `scan_duty`, `overlap_b` | float | 3.4 |
| `scatter_inset_um` | float | 3.2 |
| `flow_alpha_per_ms`, `flow_v_ref`, `flow_coupling` | float | 3.3, 5.2 |
| `speckle_cv`, `speckle_corr`, `speckle_depth_um`, `looks_max` | float | 3.7 |
| `tail_weight`, `removal_residue`, `smooth_px` | float | 3.8, 3.9 |
| `slabs` | mapping of name to `SlabRule` | 3.9, 3.11 |
| `noise` | (`Noise`, `Noise`) | 3.9 |
| `motion` | `Motion` | 3.5 |
| `display` | `Display` | 3.11 |
| `display_gain_sd` | float | 5.3 |

About 75 numbers. `EVIDENCE[name][field]` gives for each its kind (P, D, F, E, A), its source or data set
with the count of pictures and, for a fitted number, the statistic it was fitted on. A preset reads no
file: the export prototype's JSON beside the code silently replaced 23 to 35 of 84 values (engineering
judge).

### 4.2 The six presets: pattern

| | A3 | A6 | T3 | T6 | P3 | P6 |
|---|---|---|---|---|---|---|
| `name` | `angiovue_3mm` | `angiovue_6mm_hd` | `triton_3mm` | `triton_6mm` | `plex_3mm` | `plex_6mm` |
| `device` | `optovue_rtvue_xr` | `optovue_rtvue_xr` | `topcon_triton` | `topcon_triton` | `zeiss_plex_elite` | `zeiss_plex_elite` |
| `field_mm` | 3 | 6 | 3 | 6 | 3 | 6 |
| `a_scans` = `b_scans` = `export_pixels` | 304 | 400 | 320 | 320 | 300 | 500 |
| pitch (um) | 9.87 | 15.0 | 9.375 | 18.75 | 10.0 | 12.0 |
| `volumes` | 2 | 2 | 1 | 1 | 1 | 1 |
| `repeats` | 2 | 2 | 4 | 4 | 4 | 2 |
| `interscan_ms` | 5.0 | 5.0 | 3.7 | 3.7 | 3.5 | 3.5 |
| `flow_coupling` | 0 | 0 | 0 | 0 | 1 | 1 |
| real pictures a fit may read (4.3) | ROSE-1 training folder, 30 scans, three slabs (restricted); Edinburgh regions 1 to 30 | Edmond controls, 80 and 79 | OCTAGON, 36 eyes, two slabs | OCTAGON, 36 eyes | AROMA graded Good, 109 scans, three slabs | AROMA graded Good, 95 |

Patterns and repeats: Li 2018 Table 1, Munk 2017, Lim 2018, Kraker 2020, Kamalipour 2021, as the research
file confirmed them (AngioVue 70 kHz, two repeats, two volumes with crossed fast axes; Triton 100 kHz, four
repeats); the repeats of PLEX Elite at 6 mm were not found (A). The pixel grids are those of the real
pictures on disk. The Edmond pictures do not name their device; both designers and the measuring judge take
them for AngioVue HD 6 mm. `flow_coupling`: 0 for the ratio algorithms of Optovue and Topcon, 1 for the
difference algorithm of Zeiss; both designs have these values.

All other numbers of the six presets are in the tables of section 3. For a real export on another grid
(the Zeiss software writes 1,024 x 1,024) `preset("plex_3mm", export_pixels=1024)`; pictures and labels
are then both on that grid.

### 4.3 On which pictures a number is fitted, and how the fit is repeated

**Development parts only.** A network that is trained on pictures from a preset that was fitted on
statistics of the test pictures has seen the test part, however faintly. So every fit of a preset, and
every target that a fit aims at, uses of the sets that are in the harness (`eval/protocol.md`, section 2;
`eval/splits.json`) the development parts only: the ROSE-1 training folder (30 scans: the harness's
training and validation parts), the Edinburgh regions 1 to 30, and OCTA-500 not at all. The label rules of
6.5 stay with the training parts proper (ROSE-1 01 to 25, regions 1 to 21, OCTA-500 10301 to 10440).
OCTAGON, AROMA and the Edmond controls are in no test and are used whole. `vnv/octa_fit.py` holds the list
of the files of each set that a fit may read and raises for any other file of a set that is in the
harness, whatever the caller passes (T-F1). **Every real number of AngioVue 3 mm that this text quotes
without saying otherwise was measured by the judges and the designers on all 39 ROSE-1 scans and all 55
Edinburgh regions, 9 and 25 of which are test parts.** Such numbers are start values and descriptions;
before a number of A3 is frozen, its statistic is measured again on the development parts (work package
9), and the tables of section 8 are then written again from that measurement. The one real AngioVue 3 mm
number that this version measured itself (the plateau against the width, 3.11) is of the training folder
alone. This leak was found by the attack and by the coordinator independently; it is closed here and
named under the risks (R18).

Every fit is a function of `vnv/octa_fit.py` and a step of the command `vnv_octa_fit PRESET --steps ...`.
It renders the fit eyes (seeds 9000 to 9007 of the capillary model, which no panel and no report of
section 8 uses; one field at the fovea each), measures real and rendered pictures with the same functions
of `vnv/octa_measures.py`, and writes `octa_fit_<preset>.json`: the numbers, each statistic before and
after, the data set, its citation and the count of pictures. A person then changes the preset in
`presets.py` and its line in `EVIDENCE`. Steps in this order; a later step leaves earlier numbers alone,
except where the table says "then ... again":

| Step | Numbers | Statistic matched (median over pictures) | How |
|---|---|---|---|
| 1 | `smooth_px` | width at half height of capillary ridges; 10 to 90 % edge of wide vessels (superficial slab) | search of one number on the two misses in real SDs |
| 2 | `speckle_cv`, `looks_max`, `speckle_corr`, `display.white` (or nothing, where the white is per picture); on the one-volume devices also `overlap_b` | capillary ridges over V; beading of capillary ridges (CV along the course); grain of wide vessels (CV along the centre line) and its autocorrelation at 1 px; 99th percentile of grey | grid over `speckle_cv` from 0.25 to 0.60 in steps of 0.05 and `looks_max` 6, 8, 12, 16 (and `overlap_b` 0.32 to 0.63 in steps of 0.05), least sum of the three squared misses in real SDs; `white` solved after each rendering (it is a scale). All three misses are reported: on the one-volume devices they cannot all be closed (3.7) |
| 3 | `SlabRule.gain` of the deep and of the combined slab | brightness of capillary ridges of the deep and of the combined slab over that of the superficial slab of the same scan | closed form after one rendering. Reported as a check, not fitted on: the grey level of the combined picture where one slab is the brighter (A3: 3.9) |
| 4 | `display.local_background`, `row_offset_removal`, `black` | share of black pixels of the picture and gap beside a ridge; plateau of wide vessels against their width (3.11); share of the variance in whole rows; 5th percentile of grey | grid; then `white` of step 2 again |
| 5 | the seven numbers of each noise zone | inside the avascular zone of the superficial and of the deep picture: mean, SD and share of black pixels; the share of black pixels in a ring from 1 to 2 inscribed radii of the zone and in the whole picture; skewness; autocorrelation at 1 px along rows and columns | least squares in real SDs from the start values. If core and ring cannot be met together, the law of K gets a saturating form (3.9) |
| 6 | `tail_weight`; `removal_residue` | copy of wide superficial vessels in the deep slab, grey level on them and beside them, and correlation of the two slabs outside the zone: without removal (Edmond) for the weight, with removal for the residue | one number each, by bisection |
| 7 | `motion` | first, with events and strips off, `raise_share` and `raise_mean` on the share of the variance in whole rows and on the bright lines that the detector finds from the raises alone; then `event_rate`, the shares and `strip_rate` on the line events per picture along rows and along columns, by kind, beyond those; from at least 200 nominal acquisitions | the raises by a search of two numbers; the rates by iteration (render, count, scale each rate by real over found), because the detector finds a share of what is planted that differs by kind and device (3.5) |

The display (steps 2 and 4) is fitted before the noise (step 5): the noise numbers are levels in units of
V behind a display, and version 1's start values were off by a known factor where the display had changed
under them (the attack's fault 12).

Two rules for every fit.

- A number of the instrument is fitted only on a statistic that the instrument decides: widths, edges,
  grain, beading, ridge brightness, the zone's noise, rows, lines, copies. **Vessel density, skeleton
  length, median grey, distance to the nearest vessel and the area of the zone are never fitted on**: they
  depend on network and instrument together (measuring judge: they move by 3 to 20 real SDs with the
  instrument and by 0.4 to 2 with the capillary design), they are the targets of the pair (section 8), and
  an instrument fitted on them would hide what the network gets wrong. (Ridge brightness over V is the
  instrument's as long as the lumens are the network's and are not fitted with it.)
- The same code reads real and rendered pictures, with the same field mask.

Which preset rests on what today:

| Preset | Run in the final chain (A2, A4, A5 to A7) | Not run |
|---|---|---|
| A3 | the core on three bed-coded networks (A2) and as the first checkpoint (A7); the whole composition with the start values on two eyes with real surfaces (A4); `visible` (A5); motion with strips (A6) | the policy labels, the randomiser, reflectance, blinks; nothing is fitted on the development parts |
| T3 | the whole composition on two eyes, with four pairs of speckle and B (A4) | motion in the final chain (the attacker's X6 ran version 1's), labels, JPEG against real files |
| P3 | the whole composition on two eyes, two pairs of speckle and B, with and without local background (A4) | row offsets against real pictures, motion in the final chain, labels |
| A6, T6, P6 | the whole composition on one 6 mm network with real surfaces, two settings each (A4) | everything else |

### 4.4 Restricted pictures: nothing but numbers

- No array, histogram, profile, texture or patch of a real picture is in the code, in a preset, in a test or
  in a fit report. A fit report holds statistics of a set (median, quartiles, count), never one entry per
  picture (the export designer's working files held three histograms for every real picture, 117 of them of
  ROSE-1: not to be repeated).
- Numbers measured on ROSE-1 that the presets and labels hold or will hold: for A3 `smooth_px`,
  `speckle_cv`, `speckle_corr`, `looks_max`, `white`, `levels`, the fourteen noise numbers,
  `removal_residue`, the gains of the deep and of the combined slab, the motion rates, `display_gain_sd`;
  for the labels the cut, levels and ring of the ROSE-1 policies (section 6). Each carries in `EVIDENCE`
  or in `labels.POLICY_EVIDENCE` the words "ROSE-1 (Ma et al. 2021, doi:10.5281/zenodo.12775880)", the
  part of the set ("training folder") and the count of pictures. Publishing them is within the terms of
  the data set (numbers, with a citation).
- The package never downloads ROSE. `vnv/octa_fit.py` and `vnv/octa_report.py` read real exports from
  `~/.cache/vivarium_eye_vessels` or `VEV_DATA_DIR`, with an image library only, and execute nothing found
  there; tests that need a set are skipped where it is absent.
- A sheet that shows a real picture is written only where the user names a directory, and the code refuses
  a directory inside the repository or the package.
- UT-FSOCTA: no picture of it was read for this specification. The export designer fitted the noise of A3 on
  ROSE-1 and UT-FSOCTA together, so those fourteen start values rest on both; when step 5 is repeated it
  uses the ROSE-1 training folder alone.
- OCTAGON is CC BY-NC 4.0 and AROMA CC BY 4.0. The Triton presets hold numbers fitted on OCTAGON.

### 4.5 Another device

`preset(name, **changes)` or a new entry of `PRESETS`. The law (3.2 to 3.4), the flow response and the tail
weight are carried; pattern and slab rule come from the maker's documents; steps 1, 2, 4, 5 and 7 need real
exports of the device. A preset without them takes the numbers of the nearest device (two volumes and two
repeats: A3; one volume and four repeats: T3) and says "carried from ..." in `EVIDENCE`. Because the noise
is given per zone and not per slab of the software, a device with other slabs needs no new noise (the
reason the engineering judge gave for the thin volume's form).

## 5. Randomisation

### 5.1 The settings of an acquisition

    @dataclass(frozen=True)
    class Acquisition:
        signal: float = 0.0          # log10 of the reflectance of the scan relative to the median scan
        display_gain: float = 1.0    # factor before the display curve
        black_shift: float = 0.0     # added to display.black, units of V
        speckle: float = 1.0         # factor on speckle_cv
        background: float = 1.0      # factor on the static noise
        defocus_um: float = 0.0      # added in quadrature to the beam
        tilt: float = 0.0            # loss of reflectance from one edge to the other, log10
        tilt_angle: float = 0.0      # radians
        vignette: float = 0.0        # loss of reflectance in the corners, log10
        floaters: int = 0            # shadows of opacities
        blinks: int = 0              # bands of B-scans without signal
        motion: float = 1.0          # factor on the rates of events and strips and on their offsets
        tails: float = 1.0           # factor on tail_weight
        processing: float = 1.0      # factor on row-offset removal and local background

`QUIET` = `Acquisition(speckle=0, background=0, motion=0, tails=0, processing=0)`.

### 5.2 Reflectance (export)

With u, v the place of an A-scan in the field from -1 to 1, and Lr the log10 of the reflectance there:

    Lr = signal - vignette x clip((u^2 + v^2) / 2, 0, 1)^2
                - tilt x clip((u cos a + v sin a + 1) / 2, 0, 1)
                + least over the floaters of -depth x exp(-((p / length)^2 + (q / width)^2) / 2)

where p, q are u, v turned by the angle of the floater about its centre; each floater has a centre uniform
in (-0.9, 0.9)^2, a length uniform in (0.1, 0.6), a width in (0.04, 0.2), an angle in (0, pi) and a depth in
(0.15, 0.7), from its own stream. Sizes and shapes are assumed (export).

Lr acts twice. The static noise is multiplied by g = max(0.55, 1 + 2.164 Lr) (3.9). The flow F and the
tail T of every volume are multiplied, before the merge, by

    clip((Lr + 1) / 0.5, 0, 1) x 10^(`flow_coupling` x (Lr - signal))

The first factor: flow is lost where the reflectance falls to the mask level, a decade below the median
scan (export; assumed). The second: with a difference algorithm (PLEX Elite) the flow signal follows the
local reflectance, but not the level of the whole scan, which the device's display evens out. This last
point is new and untested; it answers the engineering judge's finding that the export prototype's PLEX
pictures vary six times too much in brightness (median grey 122 with an SD of 32 against 43 with an SD of
5 in 137 real pictures), because there the signal strength of the scan scaled the whole picture.

Not met: a scan of low signal strength should lose capillaries (published: 0.4 to 0.5 % of vessel density
per unit of the signal strength index). Here, as in both prototypes, a lower `signal` lowers the noise
alone. Target T-S of section 8.

### 5.3 `draw(preset, seed, amount, population, only)`

Returns an `Acquisition`; the preset is not touched, so one scene serves every acquisition of an eye
(export). One generator, `default_rng(SeedSequence([seed, STREAMS["randomise"]]))`. **All variates are
drawn first, in the order of the table, each by one call that takes a fixed number of values from the
generator** (uniform or standard normal; a Poisson or gamma number is made from one uniform by the inverse
of its distribution function). Then they are used. `amount` enters every setting in one of three ways, and
the table says which: a rate is applied as `u < rate x amount`; a size that is added is `amount x size`; a
factor is `factor^amount`. So a seed is the same scan at every `amount` and in both populations, only
weaker or with fewer of its artifacts, an artifact that a seed has at `amount` 0.5 it has at 1, and
`amount` 0 is the nominal scan (the export prototype promises this and breaks it for 32 and 39 of 200
seeds, because its Poisson and gamma calls take a varying number of values).

| Setting | Drawn as | How `amount` enters | Source |
|---|---|---|---|
| `signal` | normal, SD 0.10, cut at -0.35 and +0.20 | times `amount` | Gao 2016: signal strength 900 to 1220 round 1067 |
| `display_gain` | log-normal, SD of the logarithm `display_gain_sd` of the preset: 0.034 (A3, A6), 0 (T3, T6: the white is per picture, 3.11), 0.063 (P3, P6) | to the power `amount` | F (export designer): plateau of wide vessels between pictures of one device, SD of the logarithm 0.034 (ROSE-1, all 39 scans), 0.063 (AROMA), 0.013 (OCTAGON) |
| `speckle` | log-normal, SD of the logarithm 0.10 | to the power `amount` | F (export designer): grain of wide vessels between pictures, 0.075 (ROSE-1) to 0.136 (AROMA) |
| `background` | log-normal, SD of the logarithm 0.15 | to the power `amount` | A, new, untested: the engineering judge found zone level and share of black pixels to vary too little on Triton (0.55 and 0.60 of the real SD) |
| `black_shift` | normal, SD 0.01 V | times `amount` | A, new, untested: the same finding |
| `defocus_um` | with the rate of the population: uniform 3 to 10 um, one in six uniform 10 to 20 um | the rate | rates below; size assumed (export) |
| `tilt`, `tilt_angle` | with the rate: uniform 0.05 to 0.30; angle uniform | the rate | rates below; size assumed |
| `vignette` | fields above 4 mm only: with probability 0.3 uniform 0 to 0.2 | the rate | A |
| `floaters` | Poisson with mean -ln(1 - rate x `amount`) | in the mean | rates below; shapes assumed |
| `blinks` | 1 with probability 0.099 | the rate | Abu-Yaghi 2022: blink artifact in 9.9 % of scans |
| `motion` | gamma with shape 1.5 and mean 1 | times `amount` | F (export designer): counts of bright lines in OCTAGON are over-dispersed (mean 0.56, variance 0.91 at 6 mm) |
| `tails` | 1 + (normal with SD 0.11), not below 0 | the deviation from 1 times `amount` | F (export designer): Edmond, 80 pairs, quartiles 0.52 and 0.66 round 0.61 |
| `processing` | 1 | - | not varied |

**The speckle setting does not move the plateau.** The picture is in units of V of its own acquisition:
it is divided by `plateau_gain(preset, speckle)` (3.7, 3.11), so that a scan with more speckle has grainier
vessels and the same plateau. In version 1 the plateau gain came from the preset alone, and a setting that
the export design had made for a speckle of mean 1 moved the brightness of wide vessels behind a fixed
white: an SD of the logarithm of 0.045 from this setting alone and 0.067 with `display_gain`, against the
real 0.034, 0.013 and 0.063 that the table quotes (the attack's fault 10; arithmetic checked: the plateau
gain of 8 looks is 1.60, 1.74, 1.92 at speckle 0.82, 1, 1.22 x 0.45).

Rates of scans with the artifact: `population="healthy"` defocus 0.022, tilt 0.039, floaters 0.039 (Abu-Yaghi
2022, Table 1: 181 healthy eyes, Triton 4.5 mm); `population="clinic"`, fields up to 4 mm: 0.190, 0.073,
0.153; above 4 mm: 0.271, 0.368, 0.326 (grades above 0 in AROMA: 137 scans of 3 mm, 144 of 6 mm, patients
and controls). The default is "healthy". `amount` lies in 0 to 1 (else `ValueError`); 0 gives `Acquisition()`
with `motion` 0. `only` keeps the named settings and leaves the others at their nominal value; a name that
`Acquisition` does not have raises.

What is varied beyond the export prototype: the level of the background and the black level (both
untested). What is repaired: the order of the draws; events in both volumes and strips (3.5), where the
prototype drew none along columns in 180 pictures; the brightness of PLEX scans (5.2); the plateau under
the speckle setting. The fixation offset and the side of the eye are drawn by the data set command, not
here (section 7): they belong to the scene.

Target for the spread, V1 (engineering judge's method, with the eyes counted as the real pictures are):
one randomised acquisition at `amount` 1 of each of at least 30 eyes of the capillary model (the report
eyes; as many as there are real pictures of the device where that is fewer); the SD of each of nine
statistics over the rendered pictures divided by the SD over the real pictures of the device lies between
0.67 and 1.5: median grey, 99th percentile, mean grey and share of black pixels in the core of the zone,
sharpness (gradient over contrast), share of the power beyond 0.25 cycles per pixel, banding of rows, line
events per picture along rows and along columns. Version 1 asked for 60 acquisitions on "at least four
eyes"; the real SD of most of the nine holds what differs between eyes, and four eyes estimate that with
three degrees of freedom (a 95 % range of 0.27 to 1.77 for a ratio of SDs), so the target would have
passed or failed by the draw of the eyes (with a true ratio of 1 it lies in 0.67 to 1.5 in 63 % of
the trials). With 30 eyes and 36 to 109 real pictures it does so in 97 to 99 % of the trials. The export
prototype was about right in seven of the nine on A3 and in two of the first seven on T3 and on P3
(engineering judge). Nothing of this was run in this chain.

## 6. Labels

`labels(scene, shot, slabs, fine, policies)` returns a dictionary of arrays on the grid of the exported
picture and, with `fine=True`, each soft or boolean label also on the fine grid of the field (4 `a_scans` a
side, key `<name>_fine`). Everything comes from the network and from the record of the shot; nothing is
detected in the picture. `LABELS` holds, for each name, dtype, unit, definition and the slabs it exists
for; the data set writes it as `labels.json`. Module, grids and the geometry are the export prototype's;
slab membership by lumen is the thin volume's.

### 6.1 Geometry: how a label follows displaced B-scans

A label is first a map on the fine grid of the field (3.1: 4 `a_scans` a side, counted from the first fine
pixel of the field) in the coordinates of the eye. It is then taken through the scan, as the picture was:
fine row R belongs to the picture row floor(R / 4) and fine column C to the picture column floor(C / 4);
in volume 0 the map is read at the place shifted by the offset of the B-scan floor(R / 4) and by the
strips of row floor(R / 4) and column floor(C / 4), in volume 1 by the offset of the B-scan floor(C / 4)
and the same strips. Then:

- a soft label (a share between 0 and 1) of a device with two volumes is the mean of the two displaced
  maps;
- a line or a stroke is drawn in the geometry of volume 0 alone (lines do not average), and `doubling_um`
  says where the two volumes disagree (it is 0 inside a strip, which displaces both alike);
- reduction to the picture grid: the mean of each block of 4 x 4 fine pixels, bilinear resampling if
  `export_pixels` differs from `a_scans`; a boolean label is that mean at or above one half; a line is
  drawn on the picture grid directly (6.3).

The picture and a label are reduced differently on purpose, and both are centred on the A-scan: the
picture reads the beam-blurred signal at the centre of the A-scan (the mean of the four fine pixels
round it, 3.1); a soft label is the share of the whole pixel, the mean of its 16 fine pixels. Neither
is offset against the other (the export prototype's 1/8 pixel came from reading the third fine pixel).

Requirement (engineering judge's registration tool: correlation of the noise-free picture with a label at
shifts of -6 to 6 pixels, peak refined by a parabola): every label lies within 0.2 pixel of the picture, in
displaced B-scans as elsewhere. The export prototype reaches 0.14, the thin volume is 3.9 pixels off in
displaced rows and 0.5 off for every line.

### 6.2 Exact labels

| Name | Type | Definition |
|---|---|---|
| `lumen_<slab>` | float32, 0 to 1 | share of the pixel that lies over lumen in a cell of the slab: the largest `cover[k]` / 255 over the cells of the slab, the same occupancy and the same bounds as the picture (so a vessel is in the label of every slab its lumen reaches, and of no other) |
| `lumen_artery`, `lumen_vein`, `lumen_capillary` | float32 | the same for the segments of one `kind`, over all depths |
| `bed_<n>`, n = 0 to 4 | float32 | the same for the segments of one `bed` |
| `no_flow` | float32 | the same for the segments whose speed is exactly 0 |
| `calibre` | float32, um | lumen diameter of the widest vessel whose lumen covers the pixel centre; 0 outside every lumen |
| `centreline_<slab>` | float32, um | one-pixel lines along the axes of the vessels whose lumen reaches the slab; the value is the lumen diameter (the largest where lines meet), 0 elsewhere |
| `centreline_kind` | uint8 | 1, 2, 3 on the same lines (the widest vessel wins), 0 elsewhere |
| `zone_<slab>` | bool | the avascular zone of the slab: with free = `lumen_<slab>` below 0.25 on the fine grid, the part of free that stays connected to the foveal centre (`meta["anat"]["fovea"]`) when free is eroded by 15 um, grown back by 15 um inside free. All false when the fovea is not in the field |
| `zone_outline` | bool | the inside of the polygon `meta["avascular_zone"]["outline_mm"]` (the network's own label of the zone: the terminal ring); all false when the network gives none |

`lumen_<slab>` is geometry, not what the picture shows: the lower part of a wide vessel that lies in a
deeper slab is in the lumen label of that slab, although an A-scan does not see it there (3.7).
`visible_<slab>` and the policy labels follow the picture.

### 6.3 Lines

A centre line is drawn piece by piece. Both ends of a piece (at most 15 um, so at most two pixels) are
taken to the picture through the offset of the B-scan and the strips each falls in; the pixels are those
that hold the points of the straight line between them at steps of a quarter pixel. When all pieces are
drawn, the mask is thinned to lines one pixel wide with `skimage.morphology.skeletonize` (the routine the
package's `vnv/structure.py`, the measures and the harness use; version 1 had a thinning written by hand
on the false premise that scikit-image is no requirement of the package); the values are kept on the
pixels that remain. A stroke of width w is the set of pixels whose centre lies within w / 2 of such a line
before thinning.

The **length** of a line label is counted as the engineering judge's `line_length_px` counts it: a step
between 4-neighbours is 1 pixel, a diagonal step sqrt(2); the length of a pixel label is that of its
skeleton; a stroke width is area over length. Public and rendered labels are measured by this one
function (`vnv/octa_measures.py`).

### 6.4 What a grader of the picture would draw

For slab S, on the fine grid of the field, in the acquired geometry, with the beam of the shot (defocus
included), from the two fine maps per slab and volume that the scene keeps (1.2):

    c_v,S   = largest s[k] over the cells of the slab that the A-scan sees (n[k] > 0, 3.7)
    n_v,S   = min(`looks_max`, sum of n[k] over those cells)                 the looks seen in the slab
    e_S     = mean over the volumes of c_v,S x looks_gain(c, n_v,S) / plateau gain of the acquisition,
              each volume read through its offsets and the strips, then smoothed with a Gaussian of
              4 `smooth_px` fine pixels (edges repeated)
    a_S     = the same for the cells above the top of the slab (slabs that do not begin at the ILM)
    theta_S = largest over the zones of (`offset` + `scale` Q(0.975^(1 / (psi K_Z)))) x g x background setting,
              not below (b + (white - b) / 255) / display_gain setting       (one grey level above black)
    ridge   = e_S at the nearest fine pixel of a centre line of the slab (the lines of `centreline_<slab>`,
              drawn on the fine grid in the acquired geometry, before thinning); tail = a_S at that same pixel
    seen    = gain_S x ridge >= theta_S;  in a slab with removal also ridge > rho x `tail_weight` x tails x tail
    visible_<slab> = seen and gain_S x e_S >= max(theta_S, 0.5 x gain_S x ridge)

e_S is the picture value that the flow of the slab is expected to have without noise, in units of V: the
noise-free signal times the gain of the largest of the looks that the A-scan sees there (c is the speckle
of the acquisition, `speckle_cv` x speckle setting; `looks_gain` of 3.7), before the flow gain gain_S of
the slab (3.9). theta_S is the level that the static noise of the slab stays below in 97.5 % of the draws
at that place, for the reflectance of this scan (the noise threshold of Gao 2016, as the export prototype
uses it, here per place instead of one number per slab); white is the white of the shot. A vessel is
drawn if its ridge is expected to stand above that level and, where the device removes projections, above
what removal compares it with; and it is drawn as wide as its expected cross-section is at half height,
but nowhere below the noise level.

Version 1 compared the noise-free signal itself, without the gain of the looks, with a noise level given
in units of the plateau, and drew a vessel at half height also where the noise stands above half the ridge
(the attack's fault 3). Measured against a threshold detector over 20 noise seeds (a pixel is above the
noise when it exceeds the 97.5th percentile of the same slab rendered without vessels in at least half of
the scans; A3, final chain with zone noise, tails and removal; A5):

| | Version 1's rule: Dice; centre-line pixels above the noise and not labelled | This rule |
|---|---|---|
| superficial: `mesh_2001_3` / `units_2001_3` / `mesh_2001_3` with the flow response on the design's slow speeds | 0.947 / 0.950 / 0.941; 0.1 / 0.1 / 2.1 % | 0.946 / 0.949 / 0.947; 0.0 / 0.0 / 0.0 % |
| deep: the same three | 0.887 / 0.885 / 0.821; 14.9 / 15.3 / 24.2 % | 0.946 / 0.945 / 0.931; 2.3 / 2.6 / 2.6 % |

The engineering judge had the export prototype's rule at Dice 0.94 in both slabs and the thin volume's
single number of 0.08 V at 0.86 and 0.49. The width clause is worth 0.01 to 0.02 in the deep slab (0.936 /
0.934 / 0.913 without it). The label is made on the fine grid and reduced as 6.1 says; A5 made it on the
picture grid, with the thickness of the zones from a profile about the fovea (its networks have no layer
file) and with nominal settings.

What the rule does not follow: the two subtractions of the display (the row offsets and the local
background of PLEX Elite, 3.11), which lower the picture under and beside a vessel after the composition.
A5 ran A3, which has neither. On P3 the label is expected to be a little wider than what the picture
shows; that is not run (R11), and T-L3 is to be repeated on `plex_3mm` when work package 8 has the labels.

| Name | Type | Definition |
|---|---|---|
| `visible_<slab>` | bool | as above |
| `visible_kind_<slab>` | uint8 | at a visible pixel the `kind` of the piece whose centre line is nearest (the wider piece between equals); 0 elsewhere. Arteries and veins come from the pieces themselves, not from a guess by the nearer lumen (the export prototype labels 13 % of vein pixels as artery) |
| `zone_visible_<slab>` | bool | the rule of `zone_<slab>` on the pixels that are not visible, with an erosion of 30 um (on a picture an opening narrower than the meshes are wide is closed by eye) |

### 6.5 Labels by the policies of the public data sets

Four folders of the harness (section 7) and the numbers each has to meet. The harness requires that
whatever in such a rule is fitted to real labels is fitted on the **training parts only** (Giarratano
files 1 to 21, ROSE-1 train folder 01 to 25, OCTA-500 eyes 10301 to 10440), and that a rule changed after
it has been scored on real pictures gets a new tag. The fractions below are of the training parts
(protocol, section 6); lengths, strokes and the ring were measured by the engineering judge on all
pictures of each set and have to be measured again on the training parts before a rule is frozen
(`vnv_octa_fit --labels`, which refuses a file of a validation or test part: 4.3). A vessel is kept or
dropped whole: for roles 0 and 1 the pieces of one `tree_segment`, for the others the pieces of one
`strand`; its **level** is the mean, over its pieces in the field, of gain_S x ridge / theta_S (6.4): how
far the vessel is expected to stand above the noise of this picture.

| Label | Slab | Rule | Fitted numbers | Public numbers to meet |
|---|---|---|---|---|
| `policy_all` | superficial | every visible vessel as pixels: seen and gain_S x e_S >= max(theta_S, `all_level` x gain_S x ridge) | `all_level` (start 0.7) so that the stroke (area over length) is 1.6 px | Giarratano: fraction 0.434; 28.0 mm/mm2; stroke 1.64 px |
| `policy_large` | all | vessels of role 0 (kept vessels of the node table) with a median lumen diameter of at least `large_um`; their centre lines drawn 2.3 px wide | `large_um` (start 19.8, the cut of Kreitner et al.) so that the length is 2.8 mm/mm2 | OCTA-500 3 mm: fraction 0.066; 2.82 mm/mm2; stroke 2.35 px |
| `policy_thick` | superficial | vessels of kinds 1 and 2 that are seen in the slab, with a median diameter of at least `thick_um`: seen and e_S >= `thick_level` x ridge | `thick_um` so that the length is 5.8 mm/mm2; `thick_level` so that the stroke is 2.55 px | ROSE-1 thick: fraction 0.156; 5.80 mm/mm2 (length of its skeleton); stroke 2.55 px |
| `policy_thin` | superficial | one-pixel centre lines of (a) the thick vessels and (b) every other seen vessel of the slab whose level is at least `thin_level` | `thin_level` (start 2.0) so that the mean length of part (b) over the fit eyes is the public mean length of the thin label outside the thick label | ROSE-1 thin: fraction 0.082; 9.36 mm/mm2 (quartiles 7.65 to 12.3); 48 to 50 % of its pixels inside the thick label, so about 4.7 mm/mm2 inside and 4.7 outside |
| `policy_deep` | deep | one-pixel centre lines of the seen vessels of the deep slab that lie within `deep_ring_um` outside `zone_visible_deep` and whose level is at least `deep_level` | `deep_ring_um` (start 250), `deep_level` (start 1.5) so that the mean length over the fit eyes is the public mean and the three percentiles of the distance are met | ROSE-1 deep: fraction 0.009; 1.10 mm/mm2; 225 to 1,582 labelled pixels per picture (mean 828); 5th, 50th, 95th percentile of the distance from the picture centre 25, 47, 63 px |

`policy_rose` is `policy_thick` or `policy_thin`. Pathway vessels (role 1: the drawn twigs below the cut of
the capillary specification) are not large vessels; in `policy_thick` they count by their lumen like any
other.

**A level, not a quota.** Version 1 took vessels for the thin and the deep label "until the length is" a
fixed number, so every picture had the same length of label whatever it showed: in a dim scan the rule
reached down to capillaries that it left out of a bright one (the attack's fault 4). A grader has a level.
With one level per rule the length of the label differs from picture to picture as the pictures do, and
the fit sets the level so that the mean over the fit eyes is the public mean. Target V4 holds the
spread: the public thin label has quartiles of 7.65 and 12.3 mm/mm2, the deep label 225 to 1,582 pixels.

**The thick vessels in the thin label.** The public thin label has half of its pixels inside the thick
label. If the skeleton length of the public thick label (5.80 mm/mm2) were all centre line, part (a) alone
would be 5.8 of 9.4 mm/mm2, a share of 0.62; but a skeleton of a pixel mask carries spurs and staircases
(up to 8 % by the judge's note), so the true centre-line length of those vessels is shorter, by how much
is not known. The rule keeps all thick vessels in the thin label, fits part (b) on what lies outside, and
the share inside is a target that is measured, not set: T-L10, 0.4 to 0.6. If the fit of work package 9
finds it above 0.6, the rule is wrong for the wide vessels and is changed there, with a new tag (risk
R11); nothing is tuned to hide it. The start value of `deep_ring_um` was 400 in version 1, which reaches
0.7 to 0.8 mm from the centre where the public 95th percentile is 0.62 mm.

Where this comes from and what is new. The engineering judge measured both prototypes' policy labels: the
lengths are near, the strokes a pixel too wide (every pixel fraction 34 to 65 % above the public one in the
export prototype), the thin label lacks the centre lines of the wide vessels, the deep label of the export
prototype is the widest deep vessels anywhere and not a ring (distances 60, 121, 179 px), the thin volume
has no deep label. The levels, the choice of capillaries by how far they stand above the noise instead of
by lumen "whatever the picture shows", the wide vessels' lines in the thin label and the ring are the
remedies; **none of the policy rules has run**, in either version. The numbers of the ROSE-1 policies are
measured on restricted labels and carry the citation of 4.4.

### 6.6 Where each artifact acted

On the picture grid, from the record of the shot: `replica_<slab>`, `replica_left_<slab>`,
`removed_flow_<slab>` (bool), `bright_lines` (float32: the rise of 3.10), `dark_lines` (float32: the gain of
3.8, 1 where none), `blink` (bool), `displacement_um` (float32: the largest displacement over the volumes,
strips included), `doubling_um` (float32) and `reflectance_log10` (float32).

## 7. The data set command

    octa_dataset OUT --eyes 0-99 --presets angiovue_3mm,plex_3mm --fields fovea
                 [--scans-per-scene 1] [--amount 1.0] [--population healthy] [--seed 0]
                 [--slabs superficial,deep,all] [--networks DIR [--legacy-networks]] [--keep-networks]
                 [--fine-labels] [--png-labels] [--no-harness] [--no-fixation] [--no-mirror]
                 [--eye-digits N] [--params FILE] [--no-finish]
    octa_dataset OUT --finish

also `python -m vivarium_eye_vessels.octa.dataset`, and `write_dataset(...)` and `finish_dataset(out)`
(1.1). The rules of the package's vessel data set (`retina/dataset.py`; Dataset Rules of `CLAUDE.md`) hold
for this command too; 7.4 says how.

### 7.1 What a run does

For every eye: grow it (`plexus.run`, `geometry.vessel_nodes`; an eye that `retina.dataset.unfinished`
does not pass is refused), make its plan once (`capillaries.eye_plan`), and for every field its network
(`capillaries.network`, which returns nodes, segments, meta and layer grid). With `--networks DIR` the four
files of each `<eye>_<field>` prefix in that directory are read with `retina.interchange.load` instead, so
the command works on delivered networks before the capillary model is in the package; with
`--legacy-networks` the three files of 2.3 are read through `scene.legacy_network`, and `--no-harness` is
then implied (no policy labels). For every preset one scene; for every scan `draw(preset, s, amount,
population)` and `acquire(scene, s, ...)`; then `labels`.

**Seeds and names.** Every random number of the command comes from `numpy.random.SeedSequence([seed,
DATASET_STREAMS[name], eye, f0, f1, f2, ...])`, with `DATASET_STREAMS` a table of stream numbers in
`dataset.py` (`scan`, `fixation`, `side`) and (f0, f1, f2) the code of the field: (0, 0, 0) for `fovea`,
(1, 0, 0) for `disc`, (2, 0, 0) for `temporal`, and (3, x + 1,000,000, y + 1,000,000) for a centre given in
mm, x and y in whole micrometres (a centre is rounded to micrometres when it is read). The seed of a scan
is s = `SeedSequence([seed, scan stream, eye, f0, f1, f2, number of the preset, number of the
scan]).generate_state(1, numpy.uint64)[0]`; the number of a preset is its place in `PRESETS` (0
`angiovue_3mm` to 5 `plex_6mm`; a preset changed through `--params` keeps the number of its name), and
scans are numbered from 0. So a scan does not depend on which other eyes, fields or presets a command
names, or in which order. (Version 1 took a 32-bit word, which gives two of 10,000 scans the same seed
with a probability of about 1 %.) The name of a field in identifiers and file names is `fovea`, `disc`,
`temporal`, or for a centre `c<x>_<y>` with the signed whole micrometres, as in `c+1500_-0250`.

**Fields.** A field is `fovea`, `disc`, `temporal` or `x,y` in mm; its side is the `field_mm` of the preset.
What each preset accepts: `fovea` every preset; `disc` every preset (the capillary specification builds 4.5
and 6 mm on the disc; a 3 mm field lies inside); `temporal`, the capillary specification's field at
(-4.24, 4.24), the 3 mm presets only (at 6 mm its corners lie outside what `capillaries.check_field`
accepts); a named field that the preset does not accept is a usage error before an eye is grown. For `x,y`
the answer is `capillaries.check_field` for the grown eye: its `ValueError` ends the run for that eye with
a message that names eye and field. Fields away from the fovea are accepted and untested (risk R10).

**Fixation and side.** Real pictures are not centred on the fovea to the pixel, and half of them are left
eyes: the centre of the avascular zone lies 118 to 185 um (medians of six sets; quartiles 71 to 321 um)
from the centre of the picture (measuring judge's files). So, per scene (eye, field, preset), the centre of
the field is the named centre plus a fixation offset from the stream `fixation` (`SeedSequence([seed,
fixation stream, eye, f0, f1, f2, number of the preset])`): two normal numbers with SD `FIXATION_SD_MM` =
0.12 mm, x first (median distance 0.14 mm), each clipped to +- 0.3 mm; the network is asked for at that
centre, so `check_field` and the border of 2.1 see the field that is acquired (with `--networks` the
network exists already: each axis is clipped to +- (its margin less the border of 2.1) instead, and the
offset is 0 where that is negative). And per eye, with probability one half (stream `side`:
`SeedSequence([seed, side stream, eye])`, one uniform number below 0.5), the eye is written as a left eye:
every picture and every label array of the eye is flipped left to right as it is written. The row of a
scan records
`centre_x_mm`, `centre_y_mm`, `fixation_x_mm`, `fixation_y_mm` and `mirrored`; places in the row and in the
record are in the engine's frame, before the flip. `--no-fixation` and `--no-mirror` switch each off
(tests; training on the engine's frame). The harness does not see either (it trains on random windows
with flips and quarter turns); a whole-picture task does. Both are assumed in size and form (A).

`--params` names a YAML file with overrides for the engine, the capillary model and presets (`presets:
{angiovue_3mm: {speckle_cv: 0.4}}`); an unknown name raises. Its content is copied into `dataset.json`;
its path is not.

### 7.2 Work in pieces: rows, several processes, the closing step

The unit of work is an eye, and nothing that two eyes write has the same name. So several processes with
disjoint `--eyes` may fill one `OUT` at the same time (four processes on four cores; 3.14 for the memory).

- The first process writes `OUT/run.json` before any eye is grown (under a temporary name, then renamed):
  format version, package version, the settings that every scan of the data set must share (the presets
  used, each with all its numbers and with the names of those that `--params` replaced; the fields of
  view; slabs; scans per scene; amount; population; seed; fixation; mirror; the options of the labels; the
  content of the params file; eye digits) and their digest (SHA-256 of that list as JSON with sorted
  keys). The eyes are not part of it. `OUT` must not exist, be empty, or hold a `run.json` with the same
  digest (the run is then taken up again, or another process is filling it); anything else is a usage
  error, as is an `OUT` that cannot take files (as `retina.dataset.prepared_directory`).
- A scan is finished when its row `OUT/scans/<id>.json` exists; the row is written last, after every file
  of the scan, by writing a temporary name and renaming. A scan whose row exists is skipped; files of a
  scan without a row are written again. The row holds what `scans.parquet` will hold: id, eye, field,
  centre, fixation, mirrored, preset, seed, the settings of the acquisition, the events and strips, the
  counts of the scene and of the shot, the digest of the run, and the seconds each step took.
- The closing step, `octa_dataset OUT --finish` or `finish_dataset(out)`, is run by the command at the end
  of a run (not with `--no-finish`, which is what parallel processes pass) and may be run again at any
  time: it reads `run.json` and all rows, refuses rows of another digest, and writes from them everything
  that is shared: `scans.parquet`, `eyes.parquet`, `dataset.json`, `labels.json`, the harness folders,
  `README.md`, `DATA_DICTIONARY.md`; then it runs `check_dictionary`. It reads no network and renders
  nothing, so it takes seconds.

### 7.3 The tree

    OUT/
      run.json                     the settings of the run and their digest
      dataset.json                 format version, package version (7.4), the command with placeholders,
                                   every preset used with all fields and its EVIDENCE, POLICY_EVIDENCE,
                                   seeds, counts, the split of each harness folder, the note on restricted data
      labels.json                  the data dictionary of the labels (LABELS)
      README.md, DATA_DICTIONARY.md  (7.4)
      scans.parquet                one row per scan (the rows of scans/)
      eyes.parquet                 one row per eye: seed, mirrored, landmarks and traits, counts of its networks
      scans/<id>.json              the row of one scan, written last
      images/<slab>/<id>.png       8-bit grey picture
      raw/<slab>/<id>.png          the same slab before removal of projections, where the preset removes
      labels/<id>.npz              every label of the scan on the picture grid (compressed; keys are the names
                                   of LABELS; bool as uint8 0 / 1)
      labels_fine/<id>.npz         the `_fine` labels, with --fine-labels
      labels_png/<name>/<id>.png   boolean and uint8 labels as pictures (0 / 255 or the value), with --png-labels
      networks/<eye>_<field>...    the four files of the network, with --keep-networks
      harness/<preset>__svc/           \
      harness/<preset>__inner_retina/   } one folder per slab, in the layout of the harness
      harness/<preset>__dvc/           /

`<id>` is `e<eye>_f<field>_p<preset number>_s<scan, 3 digits>` (the name of the field and the number of
the preset as 7.1 defines them; more than 1,000 scans per scene are a usage error), the eye padded with
zeros to
`--eye-digits` (default: the digits of the largest eye of the first command, at least 5; recorded in
`run.json`; a later command whose eyes need more digits is a usage error), so that identifiers sort by
eye whatever the size of a seed. One npz per scan instead of a file per label: about 8 files per scan
besides the harness folders, where version 1 had about 57.

**The harness folders** (evaluation protocol, section 6; layout `octa-simset-1`), written by the closing
step. Each holds

    meta.json
    images/<id>.png              one en face picture per sample
    labels/all/<id>.png          every visible vessel, as pixels               (Giarratano policy)
    labels/large/<id>.png        large vessels only, as strokes                (OCTA-500 policy)
    labels/thick/<id>.png        the wider vessels as pixels                   (ROSE-1 thick_gt)
    labels/thin/<id>.png         centre lines, one pixel wide                  (ROSE-1 thin_gt)

with labels of the size of their picture, vessel where the value is above 127, the same stems in every
folder, and only the label folders of the tests the set is meant for:

| Folder | `slab` in meta.json | Picture | Label folders | Test of the harness |
|---|---|---|---|---|
| `<preset>__svc` | `svc` | slab `superficial` | `all` = `policy_all`, `thick` = `policy_thick`, `thin` = `policy_thin` | `giarratano`, `rose1_svc` |
| `<preset>__inner_retina` | `inner_retina` | slab `all` | `large` = `policy_large` | `octa500_3m` |
| `<preset>__dvc` | `dvc` | slab `deep` | `thin` = `policy_deep` | `rose1_dvc` |

`meta.json` has the keys `layout` ("octa-simset-1"), `name` (`vevocta_<first eight hex digits of the
digest of the run>_<preset>_<slab>`: the short name that the harness puts into its file names and tables;
it holds no name of a directory),
`pixel_size_um` (1000 `field_mm` / `export_pixels`), `device` (the preset's), `slab`, and `labels` (for each
folder one sentence on how the label was made, with the fitted numbers of 6.5 and the tag of the rule).

**Whole eyes on either side of the harness's cut.** The harness sorts the identifiers, takes the last
n_val = max(1, n // 10) of the n pictures for its threshold and trains on the rest
(`eval/code/simset.py`). Identifiers sort by eye, but the cut falls between two eyes only by luck (25 eyes
with 2 scans: the 23rd eye is on both sides). The closing step therefore chooses what goes into a harness
folder: the validation eyes are the last K = max(1, floor(E / 10 + 0.5)) of the E eyes; with v_all their
pictures and t_all the pictures of the other eyes, it writes v = min(v_all, floor(t_all / 9)) pictures
of the validation eyes and t = min(t_all, 9 v + 9) pictures of the others, leaving out the last scans
of the last eyes of each side. Then (t + v) // 10 = v and the cut lies between the two groups. A data
set with fewer than 9 pictures of training eyes gets no harness folder, with a note. `dataset.json`
lists, per folder, the training eyes, the validation eyes and the identifiers left out.

Pixel size: the harness resamples a set whose pixel is more than 5 % from the 9.87 um of its four tests.
`angiovue_3mm` (9.87 um) and `plex_3mm` (10.0 um) are used as they are; `triton_3mm` (9.375 um, 5.015 %
away) and the 6 mm presets are resampled by the harness. Pictures must be at least 96 px on a side.

The command does not call the harness (it is not part of the package). A test of the package checks the
folders against the rules above; the engineering judge's sets from both prototypes passed
`evaluate_simulated.py --check-only` after two things were added from outside, the wide vessels' centre
lines in `labels/thin` and a deep label, and both are part of the labels here.

### 7.4 The rules of a data set of the package, carried over

- **Format version.** `octa.dataset.FORMAT_VERSION` = 1 covers file names, columns, units, pixel values,
  the names and definitions of the labels and the layout of the tree. A change to any of them is a new
  version, and the dictionary changes with it. `run.json`, `dataset.json` and the README name it.
- **One data dictionary, checked.** `TABLES` (the columns of `scans.parquet` and `eyes.parquet`: name,
  type, unit, meaning), `PICTURES` (every kind of picture file: folder, type, what a pixel value means),
  `LABELS` (`labels.py`) and `other_files()` are the one source of `DATA_DICTIONARY.md` and
  `labels.json`. `check_dictionary(out)` refuses a data set in which a table has a column, an npz a key or
  a directory a file that the dictionary does not describe, or the reverse; the closing step then leaves
  the data set without a README and raises. That holds for the files that the run wrote; a file that
  something else put into the directory is named in a note.
- **A README computed from the run.** Every number in it is computed from the rows or from constants of
  the modules. It says what the pictures are: simulated en face OCTA pictures of healthy eyes of a model,
  which presets, how many eyes and scans, the pixel sizes, the slab rules; for every fitted number of
  the presets and label rules used the real set it was fitted on, with its licence and citation (from
  `EVIDENCE` and `POLICY_EVIDENCE`; for ROSE the words of 4.4). And what they are not: not pictures of a
  device and not of a person; no disease; one capillary model and one instrument model whose known misses
  are listed (the list of 8.6, as text of the module); labels that are exact for the model, not gradings;
  not validated by ophthalmologists or trained graders.
- **Version.** `network.package_version()` without its local part; where `network.runs_as_installed()` is
  false the README and `dataset.json` say that the version is not that of the code that ran. No address
  of a repository and no commit.
- **No path of the machine.** The command is recorded as `octa_dataset OUTPUT_DIRECTORY --eyes ...`,
  with `OUTPUT_DIRECTORY`, `NETWORKS_DIRECTORY` and `PARAMS_FILE` in place of paths, as `vessel_dataset`
  writes it.
- **What a recipient computes with is tested as written.** The formulas and lines of code of the README
  are run by a test, and the units and codes of the dictionary are read from its sentences and held
  against the files (T-DS5).
- The command reads no real picture and writes none.

`setup.py` gets the entry points `octa_dataset`, `vnv_octa_report` and `vnv_octa_fit`; the package gains no
data file (presets are code), so `PACKAGE_DATA` and `MANIFEST.in` do not change; every dependency of 1.1
is a declared requirement already.

## 8. Targets

There is no composite realism score and none is to be added: every number below is a diagnostic with its
own definition, and realism is judged by a blind panel (8.7). A target measured on real pictures is
measured on rendered pictures by the same code: `vnv/octa_measures.py`, a port of the measuring judge's
`measures.py` with its 74 checks on synthetic pictures. `vnv_octa_report` prints the tables of this
section for eight eyes of the capillary model and the real sets that are in the cache.

### 8.1 Definitions and tolerance

V is the plateau of wide vessels of the superficial picture of a scan (median along the centre lines of
connected bright structures at least 3.2 px and 35 um wide and 250 um long); every brightness is a share
of V, also in deeper slabs. Capillary ridges: centre lines of thin bright lines (Hessian at 1 px, curvature
below -0.05 V per px2, at least 60 um long, away from wide vessels and the zone). Beading: coefficient of
variation of the brightness along a ridge. Grain: the same along the centre line of a wide vessel over
pieces of 240 um after a straight line is taken off. Gap: the darkest value within 60 um beside a ridge.
Fixed rule: a pixel is vessel if the picture smoothed by 0.5 px is above 0.35 V; from that mask the density,
the length of the skeleton per area, the distance of background pixels to the nearest vessel and the area
of the avascular zone. Copy: (deep on a wide superficial vessel - deep beside it) / (superficial on it -
superficial beside it); "on" is the cores of the wide vessels of the superficial picture, "beside" the
pixels 40 to 100 um from their outline, and the two grey levels of the deep slab are targets of their own.
Plateau against width: over the 100 um pieces of the wide vessels of a set, the slope of the plateau of a
piece over V of its picture against its width at half height, per 10 um. Ring: the pixels between 1 and 2
inscribed radii of the zone from its centre. Line event: a row or column that is brighter or darker than
its neighbours by more than 5 robust SDs and 0.03 V in more than 65 % of its pixels, or a break in the
correlation of consecutive lines by more than 6 robust SDs and 0.15. The full definitions are sections 1.4
and 7.1 of `measure.md`.

**Tolerance**, one rule for every target on real pictures (the judge's "near"): the median over the rendered
pictures of at least eight eyes lies within two robust SDs of the real pictures (quartile range / 1.349,
and at least 5 % of the real median) or within 10 % of the real median. A rate of line events is near if
it lies within two standard errors of the difference from the real mean. Bench targets carry their own
tolerance.

**Which real pictures.** OCTAGON, AROMA (graded Good) and the Edmond controls whole; of ROSE-1 the training
folder (30 scans) and of the Edinburgh regions the first 30, as 4.3 says. The tables that the two judges
measured (the first tables of 8.3 and 8.4) are over all 39 ROSE-1 scans and all 55 regions and say so;
the tables of the final chain (3.7, 3.9) have the training folder. The medians of the two differ little
(ridges 0.556 and 0.563, beading 0.177 and 0.176, density 0.314 and 0.326, share of black pixels of the
zone 0.397 and 0.373, deep ridges 0.667 and 0.677; most in the correlation of the two slabs, 0.148 and
0.175), so no judgement of this text hangs on which is quoted; the rule is kept all the same.

**Which rendered pictures.** "Thin" and "export" are the two prototypes on the designs' networks (measuring
judge). The chain of version 1 (E3, E6) is no longer the chain of this specification, and its numbers are
left out of the tables below; where a sentence still quotes it, it says "version 1 chain". The final
chain at its start values (A4: one or two eyes, three seeds, saturated flow; not the eight eyes that the
tolerance asks for) is in the tables of 3.7 and 3.9 and below. A dash: not run.

### 8.2 Bench (phantoms; no real picture)

The column "Chain" is the version 1 chain; the bench has not been run in the final chain (work package
5 runs B1 to B5, which the looks do not change for a lone vessel but for its plateau).

| # | Target | Published | Tolerance | Thin | Export | Chain |
|---|---|---|---|---|---|---|
| B1 | Mo 2016: width between the steepest points (picture enlarged eight times) less the lumen, weighted to Mo's lumens | +5.7 um | +/- 0.8 um | phantoms +5.0 to +5.5 (E1: its code with Su's constants and gates of 5 to 10 um); in the eye +5.1 | phantoms +6.2 to +6.6; in the eye +8.8 | in the eye +6.0 (both complexes: +7.8) |
| B2 | the same, slope against the lumen | none found | at most 0.1 um per um | -0.30 to -0.38 (E1) | -0.15 to -0.17 on phantoms | -0.36 (both complexes -0.69). **Neither prototype; not the chain** |
| B3 | Su 2016: channels of 8, 12, 24, 32 um against 64 um | 0.768, 0.837, 0.934, 0.945 | +/- 0.05 | 0.710, 0.791, 0.898, 0.934 | 0.614, 0.721, 0.875, 0.924 | - (the law is the export prototype's: 0.709, 0.809, 0.917, 0.948 before smoothing). Thin channels 4 to 8 % low in both |
| B4 | Su 2016: plateau at sampling steps of 17.4 and 23.0 um | 0.892, 0.838 | +/- 0.05 | 0.988, 0.983 | 0.969, 0.935 | -. **Neither prototype** |
| B5 | Yao 2021: Otsu width less lumen, 30 to 75 um, 10 um sampling | +4.7 um (4.0 to 5.4) | within 1 um | +3.8 clean, -1.0 with noise | +7.9, +7.7 | -. **Neither prototype** |
| B6 | Gao 2016: mean background against signal strength (S 767 to 1217 over S 1067) | 0.55, 0.59, 0.80, 1.20, 1.41: the line of the paper with its floor below S of about 900 (the line alone gives 0.19 at S 767; version 1 had that as the target) | +/- 0.05 | 0.20 to 0.27 at the low end, 1.21 to 1.34 at the high end | the line without the floor | the line with the floor, by construction (3.9) |
| B7 | Gao 2016: SD over mean of the background at S 917, 1067, 1217 | 0.59, 0.39, 0.31 | +/- 0.1 | falling, but 0.76 to 1.66 at S 917 and 0.48 to 0.94 at S 1217 | 0.64 to 0.70, flat | flat by construction. **Neither prototype; not the chain** |
| B8 | flow response: a vessel whose red cells move at 0, 0.1, 0.3, 1 mm/s over the same vessel saturated (A3) | 0, 0.54, 0.90, 1.00 (the rule of 3.3) | +/- 0.03 | 0, 0.56, 0.92, 1.00 | 1.0 at every speed (reads none) | the rule itself |

### 8.3 What the instrument decides

The fits of 4.3 work on these and on nothing else. First the judges' measurement of the two prototypes,
superficial slab at 3 mm. Real: median (quartiles) over all 39 ROSE-1 scans, 36 OCTAGON eyes, 109 AROMA
scans.

| # | Quantity | A3 real (ROSE-1, all 39) | thin / export | T3 real (OCTAGON) | thin / export | P3 real (AROMA) | thin / export |
|---|---|---|---|---|---|---|---|
| I1 | wide vessels, width at half height (um) | 42.2 (40.9 to 44.7) | 41.9 / 44.1 | 42.5 (41.3 to 47.3) | 40.9 / 42.8 | 44.0 (41.0 to 49.8) | 41.2 / 47.0 |
| I2 | wide vessels, edge 10 to 90 % (um) | 20.2 (19.4 to 21.6) | 20.8 / 21.3 | 19.4 (18.4 to 20.4) | 20.2 / 18.7 | 21.9 (20.1 to 23.4) | 20.7 / 20.6 |
| I3 | grain of wide vessels (CV) | 0.098 (0.092 to 0.107) | 0.144 / 0.097 | 0.062 (0.056 to 0.071) | 0.082 / 0.070 | 0.076 (0.066 to 0.086) | 0.137 / 0.083 |
| I4 | capillary ridges, width at half height (um) | 20.9 | 20.7 / 19.7 | 20.0 | 21.4 / 18.6 | 22.4 | 23.6 / 21.6 |
| I5 | capillary ridges over V | 0.556 (0.512 to 0.575) | 0.450 / 0.702 | 0.513 (0.494 to 0.525) | 0.485 / 0.590 | 0.514 (0.488 to 0.536) | 0.531 / 0.652 |
| I6 | dimmest tenth of the ridges over V | 0.407 | 0.261 / 0.577 | 0.390 | 0.303 / 0.476 | 0.385 | 0.298 / 0.536 |
| I7 | beading of the ridges (CV) | 0.177 | 0.173 / 0.116 | 0.159 | 0.119 / 0.124 | 0.171 | 0.182 / 0.106 |
| I8 | gap beside a ridge over V | 0.135 (0.126 to 0.143) | 0.072 / 0.161 | 0.159 (0.149 to 0.168) | 0.126 / 0.168 | 0.073 (0.066 to 0.079) | 0.073 / 0.114 |
| I9 | avascular zone: mean and SD over V; share of black pixels | 0.024, 0.033; 0.397 | 0.005, 0.021; 0.833 / 0.037, 0.045; 0.322 | 0.027, 0.040; 0.335 | 0.034, 0.040; 0.216 / 0.028, 0.040; 0.351 | 0.108, 0.048; 0.008 | 0.100, 0.066; 0.069 / 0.102, 0.077; 0.119 |
| I10 | share of black pixels of the picture | 0.019 | 0.032 / 0.011 | 0.018 | 0.005 / 0.016 | 0.201 | 0.104 / 0.154 |
| I11 | autocorrelation along rows at 1 px | 0.735 | 0.824 / 0.756 | 0.760 | 0.854 / 0.774 | 0.761 | 0.822 / 0.794 |
| I12 | share of the variance in whole rows | 0.0045 | 0.0040 / 0.0052 | 0.0100 | 0.0053 / 0.0207 | 0.0003 | 0.0164 / 0.0012 |
| I13 | line events per picture, rows; columns | 0.31; 0.33 | 0.39; 1.00 / 0.33; 0.39 | 0.97; 0.06 | 0.33; 0.39 / 2.11; 0.06 | 0.58; 0.06 | 0.50; 0.06 / 0.33; 0.00 |
| I14 | of the row events: bright; breaks | 0.08; 0.23 | 0.33; 0.06 / 0.28; 0.06 | 0.78; 0.17 | 0.33; 0.00 / 1.28; 0.83 | 0.00; 0.58 | 0.06; 0.44 / 0.00; 0.33 |

The deep slab, with the device's removal of projections (A6: without):

| # | Quantity | A3 real | thin / export | T3 real | thin / export | P3 real | thin / export |
|---|---|---|---|---|---|---|---|
| I15 | capillary ridges over V | 0.667 | 0.480 / 0.694 | 0.624 | 0.305 / 0.582 | 0.382 | 0.336 / 0.656 |
| I16 | 99th percentile (grey) | 203 | 128 / 184 | 215 | 95 / 202 | 125 | 88 / 174 |
| I17 | beading of the ridges (CV) | 0.190 | 0.147 / 0.119 | 0.174 | 0.139 / 0.129 | 0.215 | 0.188 / 0.112 |
| I18 | (ridge - gap) / ridge | 0.708 | 0.578 / 0.636 | - | - | - | - |
| I19 | correlation with the superficial slab outside the zone | 0.148 (0.042 to 0.224) | 0.085 / 0.100 | 0.269 | 0.276 / 0.127 | -0.017 | 0.066 / 0.041 |
| I20 | copy of wide superficial vessels | -0.051 (-0.122 to 0.080) | 0.006 / 0.022 | -0.005 | 0.121 / 0.047 | -0.018 | 0.007 / -0.044 |
| I21 | without removal (Edmond, 6 mm): copy; correlation | 0.482; 0.320 | 0.659; 0.618 / 0.291; 0.350 | | | | |

Two targets that version 1 did not have (the attack's faults 2 and 6):

| # | Quantity | A3 | A6 | T3 | T6 | P3 | P6 |
|---|---|---|---|---|---|---|---|
| I22 | grey level of the deep slab on wide superficial vessels; beside them (with removal; A6 without). Real | 60; 71 | 120; 55 | 85; 86 | 70; 78 | 27; 31 | 55; 47 |
| | final chain (3.9) | 67 to 75; 77 | 116; 59 | 70 to 80; 83 to 89 | 67; 67 | 22 to 24; 26 to 32 | 30; 39 |
| I23 | plateau of wide vessels against their width, V per 10 um. Real (3.11) | -0.015 | -0.027 | +0.012 | +0.005 | -0.030 | -0.015 |
| | final chain (3.11) | not readable on one network | +0.001 | not readable | +0.002 | not readable | -0.001 |

**The final chain against these targets**, at the start values of the six presets: the tables of 3.7
(I1 to I8 and I11: widths, grain, ridges, dimmest tenth, beading, gap, autocorrelation, with V and the 99th
percentile) and of 3.9 (I9 and I10: the zone and the black pixels; I15 to I17, I19 to I22: the deep slab),
each with the real median beside it and a star where the rendered value is not near. In short: near on
every preset: I1, I4 (widths); near on all but one or two: I5, I6 (ridges), I9 on AngioVue and Triton,
I20, I22; not near on several: I7 (beading: 0.02 low at 3 mm), I3 (grain: high on T6, P3, P6), I8 on the
PLEX presets, I10, I19 on Triton, I23 on AngioVue and Triton. Not run in the final chain: I2 (edges),
I12 to I14 (rows and line events: A6 ran the breaks of A3 alone), I18.

### 8.4 What network and instrument decide together

Never fitted on (4.3). ROSE-1 is not a sample of healthy young eyes and the two real AngioVue sets differ by
a factor of 1.6, so the first row is a range, not a point. The column "Version 1 chain" is E3 (A3, flow
response off unless said) and E6 (T3, P3, flow response on with the designs' slow speeds).

| # | Quantity | Real | Thin | Export | Version 1 chain |
|---|---|---|---|---|---|
| N1 | A3 superficial: median grey over V | 0.235 (ROSE-1); 0.323 (Edinburgh regions) | 0.144 | 0.389 | 0.24 to 0.27; with the flow response on slow speeds 0.20 to 0.21 |
| N2 | A3 superficial: density by the fixed rule | 0.314 (0.269 to 0.339); 0.472 | 0.213 | 0.548 | 0.38 to 0.40; 0.34 to 0.35 |
| N3 | A3 superficial: skeleton (mm/mm2) | 13.8 (11.0 to 15.0); 22.3 | 8.1 | 25.1 | 17.8 to 20.9; 16.2 to 16.7 |
| N4 | A3 superficial: area of the zone by the fixed rule (mm2) | 0.510 (0.367 to 0.597) | 0.888 | 0.292 | 0.26 to 0.30; 0.28 to 0.40 |
| N5 | A3 both complexes: median over V; density; skeleton | 0.335; 0.488; 22.7 | 0.352; 0.504; 22.2 | 0.646; 0.813; 27.9 | 0.44 to 0.46; 0.66 to 0.68; 29 to 31. With the flow response 0.39 to 0.42; 0.57 to 0.62 |
| N6 | A3 deep: density; skeleton | 0.402; 20.3 | 0.235; 11.7 | 0.589; 27.8 | - |
| N7 | T3 superficial: median over V; density; skeleton | 0.262; 0.335; 15.7 | 0.193; 0.227; 9.0 | 0.308; 0.463; 25.3 | 0.21 to 0.23; 0.36 to 0.37; 16.3 to 17.6. Flow response off: 0.30; 0.45; 22.5 |
| N8 | T3 deep: median over V; density; skeleton | 0.287; 0.401; 20.7 | 0.081; 0.019; 1.0 | 0.312; 0.460; 27.1 | 0.23 to 0.29; 0.39 to 0.45; 20.7 to 22.9 |
| N9 | P3 superficial: median over V; density; skeleton | 0.205; 0.283; 12.0 | 0.137; 0.169; 6.4 | 0.364; 0.523; 26.1 | 0.22 to 0.24; 0.31 to 0.34; 13.3 to 14.6 |
| N10 | P3 deep: density; skeleton; area of the zone (mm2) | 0.068; 2.9; 1.33 | 0.017; 0.7; 7.0 | 0.536; 27.7; 0.49 | 0.07 to 0.11; 4.3 to 5.7; 0.67 to 0.91 |
| T-S | fall of vessel density with the signal strength of the scan | 0.4 to 0.5 % per unit of the signal strength index (research file) | none | none | none: **neither prototype, not the chain** |

The final chain at its start values (A4; eyes 2001 / 57 at 3 mm, eye 2001 at 6 mm; saturated flow; real:
A3 on the training folder), superficial slab:

| Quantity | A3 real | A3 chain | A6 real | A6 chain | T3 real | T3 chain | T6 real | T6 chain | P3 real | P3 chain | P6 real | P6 chain |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| median grey / V | 0.239 | 0.243 / 0.265 | 0.243 | 0.250 | 0.262 | 0.255 / 0.265 | 0.275 | 0.278 | 0.205 | 0.282* / 0.280* | 0.455 | 0.450 |
| density, fixed rule | 0.326 | 0.399 / 0.421 | 0.291 | 0.317 | 0.335 | 0.369 / 0.393* | 0.334 | 0.348 | 0.283 | 0.395* / 0.393* | 0.677 | 0.728 |
| skeleton, mm/mm2 | 14.0 | 19.1 / 21.0* | 8.1 | 9.8 | 15.7 | 17.3 / 19.7* | 9.4 | 8.8 | 12.0 | 17.5* / 18.1* | 30.4 | 31.5 |
| area of the zone, mm2 | 0.51 | 0.48 / 0.78 | 0.56 | 0.62 | 0.32 | 0.50* / 0.79* | 0.95 | 0.63 | 0.28 | 0.29 / 0.51* | 0.20 | 0.07 |

and the slab of both complexes of A3:

| Quantity | A3 real | A3 chain |
|---|---|---|
| median grey / V | 0.345 | 0.487* / 0.514* |
| density, fixed rule | 0.506 | 0.716* / 0.723* |
| skeleton, mm/mm2 | 23.8 | 29.6 / 28.5 |

With saturated flow the 3 mm slabs of the final chain are 10 to 40 % too full by the fixed rule on every
device, and the slab of both complexes by 40 %, as in version 1 (R2); the 6 mm slabs are near (A6, T6, P6
within 10 % in density), and P6, which version 1 could not explain (ridges 0.59 against 0.72, density
0.50 against 0.68), is near on ridges, median, density and skeleton: its wide vessels no longer lift V.
The area of the zone by the fixed rule follows the eye more than the instrument (0.48 and 0.78 mm2 on the
two eyes of A3).

The 6 mm presets, real medians of the superficial slab (the targets of the final chain's columns in 3.7):

| Quantity | A6 (Edmond) | T6 (OCTAGON) | P6 (AROMA) |
|---|---|---|---|
| ridges over V; dimmest tenth | 0.492; 0.361 | 0.512; 0.384 | 0.718; 0.586 |
| beading; grain of wide vessels | 0.164; 0.086 | 0.151; 0.053 | 0.173; 0.107 |
| wide vessels and ridges at half height (um) | 64.9; 30.1 | 78.0; 33.0 | 57.0; 22.7 |
| median over V; density; skeleton | 0.243; 0.291; 8.1 | 0.275; 0.334; 9.4 | 0.455; 0.677; 30.4 |
| line events, rows; columns | 0.34; 0.51 | 1.31; 0.03 | 0.54; 0.00 |

### 8.5 Spread and labels

- V1: the nine ratios of 5.3 between 0.67 and 1.5, per preset, on one randomised scan of each of at least
  30 eyes. Not run.
- V2: labels within 0.2 pixel of the picture (6.1). Thin volume: 3.9 px in displaced rows; export: 0.14.
  Not run in this chain; the reduction rules of 6.1 are symmetric about the A-scan by construction.
- V3: `visible` against a threshold detector over 20 noise seeds: Dice at least 0.90 in the superficial and
  in the deep slab. Thin volume 0.86 and 0.49; export 0.94 and 0.94; version 1's rule in the final chain
  0.94 to 0.95 and 0.82 to 0.89; the rule of 6.4 0.946 to 0.949 and 0.931 to 0.946 (A5: A3, three
  configurations, the label on the picture grid). **Met** where it was run.
- V4: each policy label of 6.5 on the eight eyes: pixel fraction within the quartiles of the public labels
  of the training part, mean length within 15 %, stroke within 0.2 px, the ring of the deep label within
  10 px at its three percentiles; the length of `policy_thin` outside `policy_thick` and inside it each
  within 15 % of the public 4.7 mm/mm2; and the spread between pictures: the SD over the pictures of the
  length of `policy_thin` and of the pixel count of `policy_deep` within 0.67 to 1.5 of the public SD.
  **Neither prototype, and not run in this chain**: every fraction of the export prototype is 34 to 65 %
  above the public one, the thin volume has no deep label, the export prototype's is not a ring.
- V5: of the visible pixels that are more than half artery lumen at least 95 % are labelled artery, and
  the same for veins. Thin volume 78 % and 80 %; export 94 % and 82 %. Not run.

### 8.6 What is not met, in one list

What neither prototype met, and where the final chain stands on each (A4 unless said):

1. Capillaries against wide vessels and the fullness of a slab at once (I5, I6, N1, N2, N7, N9): the ridges
   are near on five presets and at the edge on T3; the 3 mm slabs are too full with saturated flow.
   **Open** (R2).
2. Beading of capillaries and grain of wide vessels together (I3, I7): the thin volume has the first, the
   export prototype the second. The final chain is at the edge on both on AngioVue (beading 0.02 low at
   3 mm), and on no one-volume preset has both. **Open** (R6).
3. The slab of both complexes together with the single slabs (N5). **Open.**
4. The deep slab of Triton and of PLEX Elite by one rule (N8, N10): met with a slab rule per device (D16);
   the deep slabs of AngioVue and Triton are still too full.
5. Share of black pixels of the picture (I10): near on A3, T3, T6; half the real share on P3, far too few
   on A6 and P6. **Open** (fit steps 4 and 5).
6. Texture of the deep slab: its beading is 0.02 to 0.04 low on AngioVue and Triton (I17); I18 not run.
7. The mix of bright lines, dark lines and breaks (I13, I14): the breaks of a merged device are in reach
   with strips (A6); Triton's start values give too many bright lines (X6). **Open** (fit step 7).
8. Bench: B2, B4, B5, B7. **Open, and nothing here mends them.**
9. T-S: loss of capillaries with signal strength. **Open.**
10. The public label numbers (V4). **Not run.**
11. The panel (8.7).

New in this version, found by the attack:

12. The plateau of a wide vessel against its width (I23): the chain is flat; real AngioVue and PLEX fall,
    real Triton rises. On PLEX a local background gives the fall; on AngioVue and Triton **open** (R6).
13. The correlation of the deep with the superficial slab after removal on Triton (I19: 0.03 to 0.06
    against 0.24 to 0.27). **Open.**
14. The removal residue of P6 (I22: grey 30 against 55 on wide vessels). **Open** (fit step 6).

### 8.7 The blind panel

Scored in `panel.md`: 72 tiles (24 real, 24 of each prototype; two devices, two slabs, three capillary
designs), three AI vision raters. Mean probability of being real: real 90.2, thin volume 6.4, export 4.9;
scored above 50: 72 of 72, 0 of 72, 0 of 72 ratings. By slab (real / thin volume / export): superficial
92.0 / 7.8 / 5.5; deep 88.4 / 5.1 / 4.4. By device and slab: Triton superficial 93.4 / 11.3 / 8.0, Triton
deep 92.2 / 6.1 / 6.2, PLEX superficial 90.5 / 4.2 / 2.9, PLEX deep 84.7 / 4.2 / 2.7. Paired on the same
network, the thin volume is 1.5 points above the export prototype (SD 1.9; 19 of 24 pairs), which rests on
one rater.

What it supports: neither prototype passes for real on any device, slab or design, and the raters see it
at once; the faults they name are, for the picture: a bed too dim or missing (thin volume, 23 of 24 tiles)
or too bright and dense (export, 12), stripe noise (thin volume on PLEX, 12), full-width hairlines (11 and
5), pearls on wide vessels (9 and 6), smooth grey ghosts of trunks in the deep slab (4 and 12); for the
vessels: closed cells (14 and 23), which is the network's. What it does not support: a choice between the
two prototypes (1.5 points on a scale where both stand at 5), any statement about ophthalmologists or
trained graders, about AngioVue (no tile, its real pictures being restricted), or about this chain, which
no panel has seen. A next panel needs tiles of the chain on networks of the capillary specification, the
restricted device shown to raters only if the terms allow it, and a control that separates network from
instrument (a real network cannot be had; so: one network through both the chain and one prototype).

## 9. Tests

Codable invariants. Files: `tests/test_octa_<module>.py`, `tests/test_vnv_octa_measures.py`,
`tests/test_vnv_octa_fit.py`. Tests that need real pictures or networks from outside the package are
skipped where those are absent; none downloads anything. "Synthetic network" is a hand-made pair of
tables with a flat `Surfaces` object. Every tolerance below was either measured on a right chain in this
session (the run is named) or follows from counting; version 1 had ten tests that a right implementation
fails or that cannot be coded as worded (the attack's fault 16), and each is reworded here.

**presets**
- T-P1 Every preset is frozen. `preset()` raises `ValueError` naming the entry for an unknown preset, an
  unknown field, a value of another kind, a tuple of another length.
- T-P2 Every field of every preset has an entry in `EVIDENCE` with a kind in P, D, F, E, A; an F or E entry
  names a data set or an experiment and a statistic; an entry that names ROSE holds the DOI and the part of
  the set; `flow_v_ref` is A on every preset.
- T-P3 A preset holds only str, int, float, bool, None, pairs of numbers and the four records; importing
  `octa` opens no file.
- T-P4 `looks_gain(c, 8)` is 1.000, 1.427, 1.479, 1.741, 2.005 (+/- 0.002) at c = 0, 0.27, 0.30, 0.45, 0.60;
  `looks_gain(0.45, n)` is 1.000, 1.239, 1.288, 1.383, 1.487, 1.893, 2.003 at n = 1, 2, 2.3, 3, 4, 12, 16;
  `plateau_gain(preset, s)` equals `looks_gain(speckle_cv x s, looks_max)`.
- T-P5 `overlap_b` (the function) is 0.32 up to 11.5 um, 0.47 +/- 0.01 at 17.4, 0.63 at 23.0 and above.

**surfaces**
- T-S1 `from_layer_grid` returns the arrays at the grid points and is bilinear between; it refuses a grid
  without one of the six arrays it needs, by name. `flat` returns its constants at every place.
- T-S2 `slab_bounds`: bottom at or below top everywhere; `ZEISS_OPL` = `RPE` - 110; `ZEISS_IPL` = 0.7
  `ZEISS_OPL`; a slab from the ILM begins at `z_ilm`.

**raster**
- T-R1 A long straight vessel, moved across itself to 16 places within a fine pixel, at 0, 15, 30 and 45
  degrees; the sum of the largest `cover` over the cells, taken over 200 whole columns of fine pixels,
  against the true area (200 x 2 r / cos of the angle). Along an axis of the grid within 1.5 % at every
  place for a radius from 0.2 fine pixels and within 0.5 % from 0.6 (the rule is exact there; what is
  left is the rounding to uint8). At the other angles the mean over the 16 places within 1.5 % for every
  radius from 0.3 fine pixels, and a single place within 13 % from 0.3 to 1 fine pixel, 5 % from 1 to 2,
  2.5 % from 2 to 4 and 1.5 % above (A10: 0.90 to 1.12, 0.964 to 1.048, 0.975 to 1.020, 0.989 to 1.011).
  The test sums over whole columns, not over a square window, whose corners cut a slanted strip.
- T-R2 Under its axis a level vessel at depth z with radius r occupies exactly the cells floor((z - r) / 5)
  to floor((z + r) / 5), and its looks in those cells sum to 1 + 2 r / 5 within 0.01 per cell, at twenty
  depths z = 60 + u; a sloped one follows its axis.
- T-R3 Two crossing vessels in one cell give the larger coverage and the larger looks, not the sums.
  T-R4 `raster.py` imports numpy alone. (There is no T-R5: lines are thinned by scikit-image, T-L5.)

**scene**
- T-C1 Each of the seventeen cases of the table in 2.1 is decided where the table says: `check_network`
  raises `ValueError` naming the entry for its ten cases before more than 50 MB is taken; `build_scene`
  for the field outside the network; `acquire` for the two bad seeds and the unknown slab; the constructor
  of `Acquisition` for the unknown setting; the baseline and the seed 2^64 + 5 give pictures, and that
  seed's picture differs from the picture of seed 5.
- T-C2 A field whose border (2.1) is not inside `meta["field"]` raises; one that lies just inside does not.
  T-C3 The tables hash the same before and after `build_scene`, `acquire` and `labels`.
- T-C4 A vessel at -40 um and one at 400 um are both inside the depth axis; the first is in the
  superficial picture and label.
- T-C5 A slab with a lumen fraction below 0.02 gives a note. T-C6 Unknown columns are ignored; an unknown
  `kind`, `bed` or `role` is refused.
- T-C7 (slow) A 3 mm scene of 90,000 segments stays under 0.9 GB, a 6 mm scene of 370,000 under 2 GB (A4:
  0.55 to 0.76 and 0.74 to 1.35 GB for the whole process with one acquisition and the measures).
- T-C8 A network in the form of 2.3 is refused by `check_network` and accepted after `legacy_network`; the
  tables given to the adapter are not changed; `labels(..., policies=True)` raises for the scene.

**acquire**
- T-A1 The same call gives the same arrays; in a fresh process the same digests of `linear` and of every
  picture that is not a JPEG.
- T-A2 One slab asked alone equals the same slab asked with others, also on a preset with a white per
  picture. A scene with a deeper depth axis (one vessel added far below every slab) gives the same
  superficial picture. With `motion` 0 instead of 1, every line without an event or strip is unchanged.
- T-A3 With and without the scene's cache the arrays are the same. On `angiovue_3mm`, counted from after
  the third of 30 randomised acquisitions (when two beam widths are cached), the cache holds at most two
  beam widths and the process grows by less than 50 MB.
- T-A4 Two seeds: correlation of the background on an empty field below 0.02 in absolute value; of the
  speckle on a wide vessel of at least 2,000 pixels below 0.08 (its standard error is 0.014 to 0.022).
- T-A5 `QUIET` gives the display of the clean signal: grey 0 at every pixel that lies further from every
  lumen than four sigmas of the beam along its wider axis plus four sigmas of `smooth_px` plus one pixel
  (where the two filters end), and `shot.linear[S]` of that acquisition equals the flow gain of the slab
  times `shot.clean[S]`.
- T-A6 The law: on the fine grid, without travel of the beam, the axis of a long straight vessel of radius
  r reads o / (B (1 - o) + o) with o = erf(r / (sigma sqrt 2)), within 0.02 (0.84 for 6.5 um, 8.6 um, 0.32);
  the centre of a channel of 64 um reads 1 within 0.01. With `scan_duty` 0.85 the noise-free picture of
  a thin line across the fast axis is wider than that of one along it, by the difference of the two
  sigmas of 3.4 within 5 %.
- T-A7 B3 of 8.2 through the noise-free chain: 24 and 32 um within 0.05 of the published ratios; 8 and 12
  um reported.
- T-A8 Flow: speed 0 gives no signal, NaN the saturated signal, a red-cell speed of 0.1 mm/s 0.54 +/- 0.01
  of it on A3.
- T-A9 Looks (A1). (a) The mean along the axis of a level vessel of 40, 60 and 100 um, its top 6, 7, 8, 9
  and 10 um under the ILM, is the plateau gain within 2 % with `looks_max` 8 (measured 0.995 to 1.005 of
  it); with `looks_max` infinite it is `looks_gain(c, 1 + d / 5)` for a diameter d within 3 % (A1: within
  1.1 % from 40 to 100 um). (b) Twenty parallel capillaries of 6.5 um at depths of 60 + u um, u = 0, 0.25
  ... 4.75, 8 seeds: the greatest mean over the least is at most 1.06 (measured 1.03; one look per
  touched cell gives 1.12). (c) In a cell with one look the autocorrelation of the speckle at
  one A-scan is `speckle_corr` +/- 0.03 along the fast axis and 0 +/- 0.03 along the slow one.
- T-A10 A vessel of 20 um whose lumen reaches two slabs is in both pictures. Of a level vessel of 80 um
  whose top lies 6 um under the ILM, a slab that begins 50 um under the ILM shows nothing without tails
  (below 0.02 V over its axis; A1: 0.000, version 1: 1.00) and `tail_weight` V within 5 % with them; a
  capillary under that vessel is in no picture. The record's share of lumen outside the slabs asked for is
  right for a vessel below them.
- T-A11 Tails, read on the linear signal before any gain. A wide vessel above an empty deep slab: the raw
  deep slab reads `tail_weight` V over it (mean within 5 %) and `removal_residue` times that after
  removal; `replica` marks it. A lone capillary above an empty deep slab: the mean of its copy is
  `tail_weight` times the mean of its own picture value within 5 % (version 1: 1.3 to 1.5 times too
  much). A deep capillary under a vessel of 20 um is kept where its flow is above the residue of the tail
  and removed, and marked, where below.
- T-A12 Noise on an empty field: mean and SD of each slab equal those of the law for the K of the place
  within 3 %; the share of zeros is tested where the zone has no thickness (K = `cells_min`; 0.5^K for
  the Laplace family, 26.6 % at 1.91) within 3 % of itself (in tissue the share is 1 % and varies by 3 %
  of itself between fields: no test there); the noise of `all` is nowhere below that of `superficial` or
  `deep`; with `signal` -0.1 the mean is 1 - 0.2164 of the nominal within 2 %, with -0.3 it is 0.55 of it.
- T-A13 Motion with a fixed plan: the lines that differ from the picture without motion are those of the
  events and strips; a bright line of strength s raises a pixel of value L by s tau (V - L) on average; a
  displaced line shows a vessel shifted by the planted offset within a quarter pixel. On a preset with two
  volumes: a strip shifts the vessel in the merged picture by its offset (one vessel, not two), with
  `doubling_um` 0; an event of one volume shows the vessel twice at half weight; events along columns
  occur at the rate of the preset (200 seeds, within three standard errors) and a line shows at half
  strength.
- T-A14 Display: monotone in the linear value; at most `levels` grey values; `export_pixels` gives the
  shape of pictures and labels. The gain of a slab scales its flow and nothing else: on an empty field the
  picture of a slab is the same for every gain; with `background` 0 and `tails` 0 the linear picture is
  proportional to the gain. On a preset with a white per picture the `white_percentile` of the superficial
  picture lies at `white_grey` +/- 1 before the JPEG step, and `display_gain` changes no picture.
- T-A15 A blink band is zero in volume 0. T-A16 Reflectance: a tilt lowers the noise on one side by the
  factor g, not below 0.55; flow is zero where Lr <= -1; on PLEX Elite `signal` -0.2 leaves a wide vessel's
  brightness within 1 % while a floater dims it; the plateau of a wide vessel is the same within 1 % at
  the speckle settings 0.8 and 1.25 (mean of 8 seeds).
- T-A17 (slow, as a warning; prints its three numbers, which go into 3.14) A 3 mm scene of 90,000 segments
  is built in 40 s, acquired in 10 s and labelled in 15 s on one core.
- T-A18 The first checkpoint, in two parts; each statistic is the mean over four seeds of the superficial
  picture of `angiovue_3mm` (`speckle_cv` 0.45, `looks_max` 8, flow response off, flat surfaces,
  `Acquisition(background=0, tails=0, motion=0)`), measured with `vnv/octa_measures.py`.
  (a) Always run: the synthetic network of 10.1, which the test builds. Capillary ridges 0.441 to 0.465 V,
  beading 0.158 to 0.178, grain of wide vessels 0.101 to 0.125, ridges 17.7 to 18.9 um and wide vessels
  62.0 to 65.0 um wide at half height (A7, 24 seeds: 0.453, 0.168, 0.113, 18.3, 63.5; SD between single
  seeds 0.004, 0.002, 0.004). What this part catches and what it does not (A7, eleven wrong chains, each
  as the mean of four seeds): it fails a speckle of 0.35 or 0.55 (ridges 0.477 and 0.429), no limit on
  the looks (0.413), version 1's chain (0.416), B 0.60 (0.360), a smoothing of 0.8 px (0.345), one volume
  in place of two (beading 0.214) and, only just, a beam of 11.8 um (ridges 0.438). It passes one whole
  look per touched cell with eight cells seen, no travel of the beam and a speckle correlation of 0.5:
  T-A9 (b), T-A6 and T-A9 (c) are the tests of those.
  (b) Needs the three cached networks of 10.1, else skipped: through `legacy_network`, on each of them
  ridges 0.530 to 0.562 V, beading 0.147 to 0.169, grain 0.100 to 0.128, and a median of 0.265 to 0.288 V
  (mesh), 0.235 to 0.256 (units), 0.251 to 0.273 (growth) (A7, 16 seeds each).
- T-A19 (needs the 6 mm network of 10.1 with its layer file, else skipped; mean of two seeds) The trunks
  are not in the deep slab: on `angiovue_6mm_hd` the deep slab without removal reads 0.55 to 0.70 V on wide
  superficial vessels (A4: 0.62 to 0.63; real 0.63; version 1: 0.96); on `triton_6mm` the copy of wide
  superficial vessels in the deep slab with removal lies between -0.2 and +0.2 (A4: 0.00 to +0.03; real
  -0.05; version 1: +0.75).

**randomise**
- T-D1 The same seed gives the same settings; the generator is in the same state after `draw` whatever
  `amount`, `population` and `only` are.
- T-D2 For 200 seeds every artifact present at `amount` 0.5 is present at 1, and every one present for
  "healthy" is present for "clinic". T-D3 `amount` 0 gives the nominal settings with `motion` 0 (every
  factor 1, every added size 0); outside 0 to 1, and an unknown name in `only`, raise.
- T-D4 Over 2,000 seeds the rates of defocus, tilt, floaters and blinks are those of the table within
  three standard errors.

**labels**
- T-L1 Registration (6.1) with 20 planted events of 30 um and 5 strips, on a preset with one volume and on
  one with two: every label within 0.2 px of the noise-free picture, in displaced lines and in the others.
- T-L2 `lumen_<slab>` is the block mean of the occupancy of the slab; a wide vessel whose axis lies below
  the superficial slab and whose lumen reaches it has a lumen label on at least 99 % of the pixels where
  the noise-free superficial picture is above 0.6 V.
- T-L3 (needs the cached networks of 10.1, else skipped) V3 of 8.5: Dice of `visible` against the
  threshold detector over 20 noise seeds at least 0.90 in the superficial and in the deep slab of
  `angiovue_3mm` (A5, with the label made on the picture grid: 0.946 to 0.949 and 0.931 to 0.946).
  T-L4 V5 of 8.5.
- T-L5 Centre lines are one pixel wide (no 2 x 2 block is set), connected along a vessel, and their
  length by the count of 6.3 is within 8 % of the true length for straight and curved synthetic vessels.
- T-L6 On a synthetic ring `zone_<slab>` is the inside of the ring less its lumen, within one pixel;
  `zone_outline` is the inside of the polygon.
- T-L7 The picture lines that differ between a shot with motion and the same shot without are exactly
  those that `bright_lines`, `dark_lines`, `blink` or `displacement_um` mark.
- T-L8 Every array has an entry in `LABELS` with its dtype, and every entry an array.
- T-L9 A segment with speed 0 is absent from the noise-free picture and present in `lumen_*` and
  `no_flow`.
- T-L10 (needs networks of the capillary model: a legacy network has no vessels to keep or drop) V4 of
  8.5; the share of the pixels of `policy_thin` that lie inside `policy_thick` is 0.4 to 0.6 (public
  0.48 to 0.50); two pictures of one scene with `signal` 0 and -0.2 differ in the length of `policy_thin`
  (a level, not a quota).

**dataset**
- T-DS1 A run on two synthetic networks through `--networks`, one preset, two scans, writes the tree of
  section 7 with equal stems and equal picture sizes; a second call writes nothing; a run into a fresh
  directory gives the same bytes (preset without JPEG). Two runs with disjoint `--eyes` and `--no-finish`
  into one directory, then `--finish`, give the same tables as one run.
- T-DS2 Each harness folder has `meta.json` with the six keys and allowed values, pictures and labels of
  one size, labels of 0 and 255, and only the label folders of its row of the table. For 25 eyes with 2
  scans, and for 7 eyes with 3, no eye has pictures on both sides of the harness's cut (the last
  max(1, n // 10) sorted identifiers), and identifiers sort by eye for the eyes 5, 50 and 100000.
- T-DS3 With an empty data directory and no network the run succeeds: no real picture is read.
- T-DS4 `tests/test_packaging.py`: the three entry points exist and every import is a declared
  requirement.
- T-DS5 `check_dictionary` passes on a fresh data set and raises when a column is added to a row, a key to
  an npz or a file to a folder; the README names the format version and the package version without a
  local part, holds no path of the machine and no address of a repository; its lines of code run; a
  killed run (rows missing for the last scans) is taken up again and ends with the same data set.
- T-DS6 Fixation and side: over 200 scenes the offsets have an SD of 0.12 mm +/- 0.02 per axis and none
  beyond 0.3 mm; `mirrored` is true for 40 to 60 % of 200 eyes; a mirrored eye's files are the flipped
  files of the same eye with `--no-mirror`; a label still lies within 0.2 px of its picture.

**fit**
- T-F1 `vnv/octa_fit.py` raises for a list of real files that holds a file of a test part of the harness
  (a ROSE-1 test folder, an Edinburgh region above 30, any OCTA-500 file), and `--labels` for one of a
  validation part as well; the test uses file names only and needs no data.

**measures**
- T-M1 The 74 checks of the judge's `test_measures.py`. T-M2 The line detector finds every planted bright
  line of a share of 0.4, and 8 of 10 breaks of 2 px.
- T-M3 No function of `octa_measures` takes an argument that says whether a picture is real or rendered,
  and none branches on a file name: a picture, a pixel size, a mask, and for a deeper slab the reference of
  its superficial picture (V, zone) are all it is given; the mask of the slab icon is chosen by the
  caller, by device, for real and rendered pictures alike.
- T-M4 No picture of a real data set is in the repository: the tree is searched for files with the digests
  of the cached sets (where the cache exists); every picture file in the repository (png, jpg, tif, bmp,
  gif, npy, npz) must be on a list of named files in the test, with a line that says what it is; and no
  file under `octa/`, `vnv/octa_*` or their tests holds a literal array of more than 64 numbers.

## 10. Work packages

### 10.1 The networks to build and check on, until the capillary model is in the package

Three things, in the order of how much they can be relied on. All paths are under
`scratchpad/octa/design/`, a scratch directory that a restart or a clean-up can clear: **before work
package 5 starts, the files of (b) and (c) are copied into the cache directory**
(`~/.cache/vivarium_eye_vessels/octa_gate/`, or `VEV_DATA_DIR`), and the tests look for them there
(risk R19).

**(a) The synthetic network of the first checkpoint**, which a test builds; it needs no file. Lengths in
mm, angles in degrees from +x towards +y. The reference is `gate_network()` in
`judging_instrument/answer_work/scripts/a7_gate.py`.

- Capillaries (radius 0.00325, depth 0.030, kind 3, bed 0, role 9): two families of parallel straight
  lines, at 20 and at 110 degrees, 0.120 apart, the lines of a family at the signed distances (m + 0.5) x
  0.120 from the origin along the normal (-sin, cos) of its direction, m = -24 ... 23. Nodes along a line
  every 0.010 from -2.8 to +2.8, counted from the foot of the perpendicular from the origin. A piece
  between two consecutive nodes is kept when both nodes lie in the square |x|, |y| <= 1.9 and its middle
  lies at least 0.30 from the origin.
- Wide vessels (radius 0.030, depth 0.040, role 0, bed 1; kinds 1, 2, 1): three straight lines, through
  (0, 0.95) at 8 degrees, through (0, -0.85) at -6 degrees and through (-1.0, 0) at 96 degrees; nodes
  every 0.010 from -2.8 to +2.8 along each, counted from the named point; a piece is kept when both nodes
  lie in the square.
- `speed` NaN, `strand` and `tree_segment` -1; meta: `format_version` 1, `field` centre (0, 0), side 3.0,
  margin 0.4, `anat` with `fovea` (0, 0), `avascular_zone` with a circle of radius 0.30 as `outline_mm`;
  flat surfaces at the depths of 2.3. 24,722 pieces.

**(b) Three networks of the designs as the measuring judge cached them** (`judging_instrument/work/nets/`;
bed-coded depths; three files each, no layer file; read through `legacy_network`, 2.3). MD5 of nodes,
segments and JSON:

| Network | `_nodes.parquet` | `_segments.parquet` | `.json` |
|---|---|---|---|
| `mesh_2001_3` | 520ab22e607ce6aeeb6bb0f3a88aa129 | 4ea9fc2ade4453fa9e54472edd079ad0 | 072e2d223043118e5d4994668c0c3f91 |
| `units_2001_3` | cb2e96ab07df798ad74ffce1809522ed | 7cfc93f9ee5e2a0dc23e86ed2979f22a | e44cc774b792dd32ffdc3093065b6f89 |
| `growth_2001_3` | e43b912e21d9102c686d26c1ab23ec73 | ce3d335d656be60798d868e9da9ee2d0 | e6954524dd3c86adcfaf9d4af1cda4a9 |

**(c) Networks of the units design with their own depths and a layer file** (`units/networks/`; four files
each; the layer file is of before version 2 of the capillary specification; read through
`legacy_network(..., layer_grid=...)`, 2.3): `2001_fovea6mm` for the 6 mm check (T-A19; layers
df4e7523caaee8520751a3aa658259c5, nodes 2250d727a7929e38448651f93db6c0c4, segments
b88fdca02e168d0b4c730ae20864955e, JSON 65fc53738c9b018348a2dcd0aa5c048e), and `2001_fovea3mm` and
`57_fovea3mm`, on which the tables of 3.7 and 3.9 were made.

None of the three is a network of the capillary specification. Work packages 9 and 11 need those.

### 10.2 The packages

In an order that can be built. "After" names what has to exist; packages without a common "after" can be
built at the same time.

| # | Package | Files | Input | Output | Tests | After |
|---|---|---|---|---|---|---|
| 0 | Measures | `vnv/octa_measures.py`, `tests/test_vnv_octa_measures.py` | the judge's `measures.py`, `measure_run.py`, `insitu.py`, `bench.py`, `test_measures.py`, the engineering judge's `label_measures.py` and the piece reader of `answer_work/scripts/pieces_lib.py` (copied, same definitions); 8.1 | the functions of 8.1, the tolerance rule, phantoms | T-M1 to T-M4 | - |
| 1 | Presets and surfaces | `octa/presets.py`, `octa/surfaces.py`, tests | the tables of sections 3 and 4; 2.2 | six presets with `EVIDENCE`; `overlap_b`, `looks_gain`, `plateau_gain`; `Surfaces`, `slab_bounds` | T-P1 to T-P5, T-S1, T-S2 | - |
| 2 | Raster | `octa/raster.py`, tests | 3.2, 6.3; `answer_work/scripts/chain2.py` (`occupancy_looks` with `cap=True`) as the reference, `a10_ramp.py` for T-R1 | occupancy and looks by cell, vectorised over segments; coverage by kind and bed; lines, strokes | T-R1 to T-R4 | - |
| 3 | Randomiser | `octa/randomise.py`, tests | 5.1, 5.3 | `Acquisition`, `QUIET`, `draw` | T-D1 to T-D4 | 1 |
| 4 | Scene | `octa/scene.py`, tests | 2.1, 2.3, 3.1, 3.3 | `check_network`, `legacy_network`, `build_scene`, counts, notes, the two caches | T-C1 to T-C8 | 1, 2 |
| 5 | Core of the acquisition | `octa/acquire.py`, tests | 3.4, 3.6 without offsets, 3.7, merging and smoothing of 3.8, 3.11, 3.12; `chain2.py` (`signals_looks`, `seen_looks`, `project_looks`) as the reference | `acquire`, `Shot`; the first checkpoint; the bench B1 to B5 once, reported | T-A1 to T-A10, T-A14, T-A17, T-A18 | 4 |
| 6 | Noise, tails, removal, reflectance | `octa/acquire.py` | 3.8, 3.9, 5.2; `a4_compose.py` as the reference | the full composition; `shot.raw`; closes with the 6 mm check | T-A11, T-A12, T-A16, T-A19 | 5 |
| 7 | Motion | `octa/acquire.py` | 3.5, 3.6 with offsets, 3.10; `a6_motion_strip.py` as the reference for strips | events, strips, displaced sampling, lines, blinks | T-A13, T-A15, T-A3 | 5 |
| 8 | Labels | `octa/labels.py`, tests | section 6; `a5_visible.py` as the reference for 6.4 | `labels`, `LABELS`; policy rules with start values | T-L1 to T-L9 | 5; T-L1 and T-L7 need 7 |
| 9 | Fit of the presets and of the label rules | `vnv/octa_fit.py`, command `vnv_octa_fit`, test | 4.3; real sets in the cache, development parts only; fit eyes | fitted presets with `EVIDENCE`, fit reports; first A3, T3, P3, then the 6 mm presets; the numbers of 6.5 on the training parts; the real numbers of A3 measured again on the development parts | T-F1, T-L10; the tables of 3.7, 3.9 and 8.3 as the result | 0, 6, 7, 8, the capillary model |
| 10 | Data set command | `octa/dataset.py`, `setup.py`, tests | section 7; `retina/dataset.py` for the rules of 7.4 | `octa_dataset`, the tree, the closing step, the harness folders, README and dictionary | T-DS1 to T-DS6 | 3, 8 |
| 11 | Report and validation | `vnv/octa_report.py`, command `vnv_octa_report`, `docs/validation.md`, `docs/model.md`, `CLAUDE.md`, `README.rst` | section 8; eight eyes of the capillary model (thirty for V1); real sets | the tables of section 8 real against rendered on eight eyes; the spread V1; a blind panel; the harness in its development mode on the three sets | - | 9, 10 |

At once: 0, 1, 2. Then 3 and 4. Then 5, the checkpoint: if T-A18 (a) is not met, nothing after it is
started; (b) is run as soon as the networks are in the cache. Then 6, 7 and 8 side by side (6 and 7 both
edit `acquire.py`: one person, or two with the composition of 3.9 and the plan of 3.5 as separate
functions). 10 can start with 8. 9 and 11 wait for the capillary model.

What the packages depend on from outside: package 9 on the real sets being in the cache directory (ROSE-1
on request from its authors, the others public); packages 9 and 11 on networks of the capillary
specification with the layer file of its version 2; package 11 on the harness, which lives outside the
package; packages 5, 6 and 8 on the files of 10.1 (b) and (c) for three of their tests, which are skipped
without them.

Fallbacks, decided now so that a failing step does not stop the build:

- If the noise by zones (3.9) cannot be fitted to the core of the zone and to the ring together (step 5),
  K gets the saturating form with a third number per zone; if that fails too, the export prototype's form
  is taken (one field per slab of the software, with its fitted numbers and a profile in zone radii), at
  the price of slabs that do not share their noise.
- If the white per picture or the local background fail on more real pictures, the display falls back to
  the export prototype's per-device white and black.
- If fit step 2 cannot bring ridges, beading and grain of a one-volume device within tolerance together
  (it is not expected to: 3.7), the preset is frozen at the least sum of squared misses, the three misses
  are written into `EVIDENCE`, and the data set's README says so. The build does not wait for a new
  mechanism.
- If T-L10 finds the thin label more than 0.6 inside the thick one, the thin rule is changed in work
  package 9 with a new tag (6.5).

## 11. Open risks, and questions for the owner

### Risks

- R1. **The chain has run as scripts, in pieces, and nothing is fitted.** Run in the final chain: the core
  on three networks and on the synthetic one (A2, A7); the whole composition of slabs, noise, tails,
  removal and display for all six presets on two eyes and one 6 mm network with real surfaces (A4);
  `visible` (A5); strips of the merged picture (A6). The capped ramp of 3.2 ran on one preset (A10); every
  other run had the ramp of version 1, which is the same for every lumen of those runs. Not run: the
  policy labels, labels on the fine grid and their registration, the randomiser, reflectance and blinks,
  the bench in the final chain, fields away from the fovea, the data set command, the slab `retina`, and
  anything on a network of the capillary specification, which does not exist yet. The checkpoint of
  package 5, the 6 mm check of package 6 and the fallbacks of section 10 are the answer.
- R2. **Slabs are too full once speeds are right.** With saturated flow, which published speeds give, the
  3 mm slabs of the final chain are 10 to 40 % too full by the fixed rule on every device (A3 density
  0.40 to 0.42 against 0.33 on the training folder, skeleton 19 to 21 against 14.0 mm/mm2; T3 0.37 to 0.39
  against 0.335; P3 0.39 against 0.28), and the slab of both complexes by 40 %. Version 1's best-looking
  runs used the flow response on speeds four to seven times below the published ones. The red-cell column
  (`scatter_inset_um` 0.9) brought density and skeleton to ROSE-1 in E3 and left the ridges too dim. The
  instrument must not be fitted on these numbers (4.3); the cure may be the network's.
- R3. **The real target is a range.** Two real AngioVue 3 mm sets differ by 1.6 in skeleton length, and
  ROSE-1 is not a healthy young sample. "Near ROSE-1" is not "right" (question 1).
- R4. **The Triton slab rule goes against a published number** (D16, question 2). If the published offsets
  are what OCTAGON's device used, the fault is elsewhere: in the depth of the intermediate bed, or in a
  deep bed that is too sparse.
- R5. **PLEX Elite is the least supported device.** P3 at its start values has a gap beside a ridge twice
  too bright, half the real share of black pixels and a slab 40 % too full: its local background, its
  noise floor and its white have to be fitted together (steps 4 and 5). P6's removal residue is too small
  (grey 30 against 55 on wide vessels). Its slab rule hangs on `z_rpe`, whose place in the layer model is
  assumed, and inside 0.9 mm the rule cuts below the deep bed (which helps the picture). P6 itself, which
  version 1 could not explain, is near on ridges, median, density and skeleton now.
- R6. **Speckle and looks are a model of an effect, and three things show its limits.** (a) On the
  one-volume devices no setting gives the real grain of wide vessels and the real beading of capillaries
  together; at 3 mm the beading is 0.02 low on every device. Real capillaries bead more than the speckle
  of their device accounts for, and the chain has no second source: more speckle on capillary cells and
  random gaps were tried in E5, a lumen that varies from piece to piece in A8, and none works. (b) The
  plateau of a wide vessel against its width is flat in the chain; in real exports it falls on AngioVue
  (-0.015 to -0.027 V per 10 um) and rises on Triton (+0.005 to +0.012). On PLEX Elite the fall is what
  the local background subtraction does; for the other two nothing in the chain gives it. (c) The
  constants are no longer one set: A3 is near with 8 looks seen and A6 with 12, on one instrument; T3
  and P3 start with an overlap constant of 0.50 and 0.55 where Su's bench has 0.32. An axial point-spread
  function, a threshold of the device on weak decorrelation, or the granularity of red cells could give
  the same statistics by another road. The cell of 5 um and the look of 5 um are part of the calibration.
- R7. **Bench targets B2, B4, B5 and B7 are not met** and nothing here mends them; the bench has not been
  run again in the final chain.
- R8. **A scan of low signal does not lose capillaries** (T-S).
- R9. **Motion.** Strips of the merged picture are new and have run once, on A3 (A6); every rate is a start
  value; Triton's start values give 1.4 bright lines per picture against 0.78, because the small raises
  are counted as lines; lines of part of the width are left out; the panel's objection to hairlines may
  stand.
- R10. **Fields away from the fovea** are untested: on a disc field the nerve fibre layer is up to 440 um
  thick (134 cells for a PLEX `retina` slab: 0.22 GB for each of the three arrays at 3 mm and 0.57 GB at
  6 mm, which breaks the limit of 2 GB unless the arrays are stored sparsely, 3.14), devices cut their
  slabs differently on the nerve head, and 18 to 38 % of the kept vessel length of a temporal field has
  its lower wall at the limit of the inner retina (capillary specification, 3.4): there the limit on the
  looks decides what of an arcade vessel a picture shows, and no real picture of such a field was
  measured. `temporal` is offered for the 3 mm presets only.
- R11. **Labels.** `visible` meets its target where it was run (A3, three configurations, on the picture
  grid); the rule does not follow the local background of PLEX Elite, and on P3 it has not run (6.4). The
  policy rules have not run; the share of the thin label inside the thick one may come out above 0.6
  (6.5); lengths and strokes of the public labels have not been measured on the training parts alone.
- R12. **The panel.** Both prototypes stand at 5 % against 90 %. Closed cells, named on 14 and 23 of 24
  tiles, are the network's and no instrument cures them. This chain has not been before a panel.
- R13. [Left out of this copy: a passage written for the owner of the project.]
- R14. **Cost.** 100 to 160 CPU hours per 10,000 scans at 3 mm and 325 to 555 at 6 mm with one scan per
  scene, three quarters of it eye, network and scene; the labels are not timed (the estimate is the export
  prototype's); the occupancy loop has to be vectorised. Four processes at 6 mm need 5.4 GB.
- R15. **JPEG bytes** depend on the library; tests compare before that step.
- R16. **A straight display curve is assumed.** If a device bends it, the lumen that a real ridge
  brightness stands for shifts with it; nothing in the pictures settles this (measuring judge).
- R17. **The capillary specification** is at its version 2 and nothing of it is built. Its flow targets (F3
  to F5) are shown in a rig, not in a prototype, and never through an instrument. Section 12 lists what
  does not fit yet.
- R18. **A leak that was found and closed.** Version 1 would have fitted the AngioVue 3 mm preset on all 39
  ROSE-1 scans and all 55 Edinburgh regions, 9 and 25 of which are test parts of the harness. Fits and
  their targets are now of the development parts only, the fit code refuses other files (T-F1), and the
  tables of this version that compare the final chain with ROSE-1 use the training folder. The real
  AngioVue numbers that the judges and designers measured on all scans are still quoted where their
  reports are quoted, marked as such; they are start values. The fourteen noise numbers of A3 were fitted
  by the export designer on all 39 scans (and UT-FSOCTA); they are start values until step 5 has run on
  the training folder.
- R19. **The networks of three tests are in a scratch directory.** The first checkpoint's synthetic part
  needs no file. Its second part, the 6 mm check and the test of `visible` need the files of 10.1 (b) and
  (c), about 50 MB with checksums there, which a restart can clear. This session could write under the
  scratch folder only; whoever starts work package 5 copies them into the cache directory first.
- R20. **Start values are single runs.** One or two eyes, two or three seeds, one network at 6 mm; the
  tolerance of 8.1 asks for eight eyes. A star in the tables of 3.7 and 3.9 is an indication, not a
  verdict; the two eyes of a 3 mm column differ by 0.06 V in the ridges.
- R21. **Fixation offset and side of the eye** (7.1) are assumed in size and form, and the left eye is a
  flip of the finished picture.

### Questions that only the owner can answer

1. **Which real pictures define a healthy slab?** ROSE-1 (14 mm/mm2 of skeleton, restricted, not a healthy
   young sample) or the Edinburgh regions (22.3)? It decides whether the pair is too full.
2. **Triton slabs.** By OCTAGON's pictures the intermediate bed is in the deep slab, against the published
   offsets (cut 15.6 um below IPL/INL), which put it in the superficial slab. This specification follows the
   pictures. Is that acceptable, and which slabs and labels should the data set carry: device slabs, beds,
   or both? (The capillary specification asks the same from its side: its question 4.)
3. **What scatters: the lumen or the red-cell column?** Default: the lumen as the network gives it. With
   the column the slabs have ROSE-1's density and dimmer capillaries (R2). It is tied to the capillary
   specification's question 5 (which lumen) and question 2 (whether the instrument should be given solved
   speeds as they are; this specification takes them as they are).
4. **Which devices first?** `angiovue_3mm` has the pixel of all four tests of the harness, is the one
   preset whose constants are the published ones, and misses least. Are Triton and PLEX Elite, and the
   6 mm fields, needed for the first data set, with the misses of R5 and R6 written into its README?
5. **The next panel:** human graders or AI raters again?
6. **Licences.** [Left out of this copy: a passage written for the owner of the project.]
7. **Is a volume wanted?** The cells exist; an exported volume would need an axial point-spread function
   and reflectances that nobody has measured for this model.
8. **Training data: which population and how much artifact?** The default is `population="healthy"`,
   `amount=1`; and are the fixation offset and the left eyes of 7.1 wanted by default?
9. **The ROSE-1 deep label** marks a ring round the zone and nothing else. Should the data set imitate it
   (`policy_deep`, needed to score on that test) or carry only what is visible?
10. **Grain against beading (R6 a).** The chain cannot give a one-volume device its smooth wide vessels and
    its beaded capillaries at once. Accept the miss, as the fallback of section 10 does, or spend a design
    round on a second source of capillary beading before Triton and PLEX presets are frozen?
11. **Constants per device (R6 c).** The start values now fit the overlap constant and the looks seen per
    preset. Is that acceptable for devices whose bench numbers nobody has published, or should a preset
    without published constants carry them from AngioVue and its misses be reported?
12. **Where do the networks of 10.1 live?** They are in a scratch directory; the cache directory is the
    proposal (R19).

## 12. What the instrument requires of the network and of the layer model

Each requirement, and whether `capillaries_spec.md` meets it. That file is still the version 2 against
which version 1 of this text was checked (06:52 on 3 December, md5 b8fdffc680a9d5591edd17c0da925373), so
the interface of section 2 stands; what changed here is the instrument's side (rows Q3, Q9, Q22 to Q25).
"Met" means that the specification says it; nothing of that specification is built yet.

| # | Requirement | State |
|---|---|---|
| Q1 | Four objects in exchange format version 1: nodes (`x`, `y`, `depth`), segments (`a`, `b`, `radius`, `kind`, `bed`, `role`, `speed`, `strand`, `tree_segment`), meta, layer grid; `interchange.load` and `capillaries.network` return them | **Met** (1.1, 1.3) |
| Q2 | Units: mm for places, depths and radii, mm/s for speeds; finite values; `interchange.validate` refuses others | **Met** (1.3); the instrument checks again (2.1) |
| Q3 | The network complete to the border of 2.1 beyond the field on every side (86 to 161 um by preset; version 1 asked 0.1 mm, which was too little for A6 and T6), the same in every field of the eye | **Met**: margin 0.4 mm, "complete and the same in every field" |
| Q4 | Straight pieces of at most 15 um | **Met**: 12 um for drawn vessels, 10 um for the others |
| Q5 | `radius` is the lumen, one meaning for every vessel | **Met** as a format. Which lumen is right for pictures (6.5 um chosen for the speed of red cells; histology 6.9 to 8.3) is its question 5 and this specification's question 3 |
| Q6 | `depth` of the centre of the lumen below the ILM of the layer model, with everything that moves a vessel in depth already in it; negative values allowed and said | **Met** (1.3; version 1 said it only in 3.4) |
| Q7 | A lumen never left without a slab: an inner surface over vessels that rise above the layer model | **Met**: `z_ilm` (new in version 2; a minimal shape, assumed, that nobody has rendered) |
| Q8 | The surfaces `z_ipl_inl`, `z_inl_opl`, `z_opl_onl` on a grid over field and margin | **Met** (20 um grid) |
| Q9 | The surface that a device fits to the pigment epithelium, apart from Bruch's membrane, for the Zeiss rule | **Met** in form: `z_rpe` and `z_bm` (version 1 of that specification had Bruch's membrane under the name `z_rpe`). Its place, 20 to 22 um above Bruch's membrane (a quarter of the distance from the external limiting membrane), is assumed (its question 4). With it the Zeiss deep slab holds the deep bed between 1 and 3 mm from the fovea (its target K1: 0.999 in the rig; with Bruch's membrane in its place 0.40). Inside 0.9 mm the cut, 0.7 x (`z_rpe` - 110 um), lies below the deep bed (at 0.5 mm the cut is at 101 to 121 um and INL/OPL at 77 to 98 um), so that 20 to 21 % of the deep bed of a 3 mm field is in the Zeiss superficial slab only (attacker's X9). The pictures are the better for it (3.9); K1, which is measured from 1 mm on, does not see it. Version 1 of this text said the deep bed lies wholly in the Zeiss deep slab, which is wrong for the centre |
| Q10 | The beds where each device's slab rule expects them, with a target | **Met** for the deep bed (its target K1, at least 0.95 in the deep slab of each rule; rig 0.999 to 1). **Not met** for the Triton as this specification cuts it: K1 lists the published Topcon rule, which this specification does not use (D16); with AngioVue's cut the deep bed is in the deep slab as well. No target says where the intermediate bed lies, and E6 shows that this decides the Triton and PLEX pictures |
| Q11 | `speed` on every piece, as the mean over the lumen, NaN where not solved, 0 only where there is no flow | **Met** (1.3) |
| Q12 | The thickness of the cell-free layer under a fixed key of the JSON | **Not met as written**: the rule and a parameter `cell_free_layer` (0.9 um) are named, the key is not. The instrument reads `meta["flow"]["cell_free_layer_um"]` and, where it is absent, takes 0.9 um and says so in `scene.notes` |
| Q13 | Red-cell speeds at the published level, and few capillaries nearly at rest: the flow response dims what is slow, and a network that is slow all over is dimmed all over (the designs' prototypes: 0.54 to 0.99 mm/s; four to seven times too slow by the measuring judge's reading) | **Specified, not shown**: targets F3 (1.0 to 1.6 mm/s), F4 (SD over mean at most 0.90 or 0.95) and F5 (at most 6 % of the length below a tenth of the mean); in the rig F4 is 0.86 to 0.92 and F5 5.7 to 7.2 %, on single beds with ideal ties; no prototype meets them, and none was looked at through an instrument |
| Q14 | `kind` and `bed` defined by what a vessel is, not by its lumen | **Met** (by `role`) |
| Q15 | A way to tell kept vessels from pathway vessels and from capillaries, for the large-vessel labels | **Met**: `role` 0, 1, 2 to 12. Whether large-vessel labels may leave out pathway vessels is its question 1 |
| Q16 | A name for a whole vessel, stable between fields, for labels that keep or drop a vessel whole | **Met** for roles 2 to 12 (`strand`); for roles 0 and 1 `strand` is -1 and the instrument uses `tree_segment` |
| Q17 | The avascular zone as a closed polygon whenever a field holds a piece of the terminal ring | **Met** (2.4, item 5; version 1 gave an open chain when a field cut the ring) |
| Q18 | Field centre, side and margin, landmarks (fovea) and traits in the JSON | **Met** |
| Q19 | Fields on the disc and in the periphery without steps in depth | **Met** as specified (the step of 118 to 151 um at the edge of the disc of version 1 is gone); untested through an instrument (R10) |
| Q20 | No reflectance of layers | **Not required** any more (D15); the layer model need not give one |
| Q21 | Networks that exist: packages 9 and 11 need eyes of the specification, with fit eyes kept apart from the eyes of reports and panels | **Not met yet**: nothing of the capillary specification is built; until then the instrument is built and checked on the designs' networks |
| Q22 | (was implied by version 1: no lumen of a wide vessel in a slab below the one that shows it) | **Not required any more.** The capillary specification lets the lower wall of a drawn vessel come within 6 um of INL/OPL (its 3.4, rule 5), 30 to 45 um below AngioVue's cut: of the length of drawn vessels from 35 um on, 18 % has lumen in the deep slab of a 6 mm field and 96 % in the temporal field (X9). Version 1 showed that lumen at full brightness in the deep slab; with the limit on the looks (3.7) an A-scan does not see it there, and nothing is asked of the network |
| Q23 | The network of a field at any centre, so that the fixation offset of 7.1 can be acquired with the border of 2.1 | **Met** for `fovea` and `disc`: `capillaries.network(state, nodes, centre, side)` takes any centre that `check_field` accepts. **Not met** for `temporal` with a 6 mm preset: the corners of that field lie outside what `check_field` accepts, so the instrument offers `temporal` for the 3 mm presets only |
| Q24 | Networks to build and check the instrument on now | **Not met** by the capillary specification (nothing is built). Met from this side by the adapter of 2.3 and the files of 10.1, which are in a scratch directory (R19) |
| Q25 | A source of variation along a capillary | **Not asked.** The network has one lumen per vessel between two junctions (its 5.3), and rendered capillaries bead 0.02 less than real ones at 3 mm (R6). A lumen that varies from piece to piece does not mend that (A8), so nothing is asked of the network |

**What still does not fit**, in one list:

1. The key of the cell-free layer in the JSON (Q12): the instrument reads `meta["flow"]["cell_free_layer_um"]`
   and takes 0.9 um with a note where it is absent; the capillary specification names the rule and not the
   key.
2. The Triton rule (Q10): its target K1 is stated for the published Topcon offsets, which this specification
   does not use (D16); and no target says where the intermediate bed lies, which decides the Triton and
   PLEX pictures.
3. The Zeiss rule near the fovea (Q9): K1 is measured between 1 and 3 mm, the rule cuts below the deep bed
   inside 0.9 mm.
4. Speeds (Q13): specified at the published level, shown in a rig only; the instrument's slabs are too full
   when capillaries are saturated (R2).
5. The `temporal` field for 6 mm presets (Q23).
6. No network of the specification exists (Q21, Q24).

In the other direction, version 2 of the capillary specification asks three things of the instrument (its
1.3), and risk 24 there says that the instrument prototype cannot read what it writes. All three are in
this specification: the boundaries are read from the layer file (2.2), the depth axis takes its ends from
it (3.1), and a slab from the ILM begins at `z_ilm` (3.7).
