# Running log: attack on the instrument specification

Kept for the owner, who asked for a running log of experiments and hypotheses.
Task: find faults in `design/instrument_spec.md` (1681 lines, 140,892 bytes, written 07:12 on 3 December)
before it is implemented. The report goes to `judging_instrument/spec_attack.md`.
Everything I write is under `judging_instrument/attack_work/` (scripts in `scripts/`), apart from the report.
Nothing in the designers' folders, the judges' folders or the repository is changed.

Entries are in the order of the work. H = hypothesis (a suspected fault), X = experiment (something run),
R = reading (something checked against a source). Each H ends as CONFIRMED, REFUTED or OPEN.

## 0. Start (reading)

- 07:14  Read the specification, section 0 and 1 (decisions D1 to D16, modules, determinism rules).
- 07:14 to 07:23  Read in full: `instrument_spec.md` (sections 0 to 12); the author's log `spec_work/LOG.md`;
  the script `spec_work/scripts/e3_core_chain.py` (the reference of work package 2 and of the checkpoint
  T-A18) and the differences of `e5_...py` and `e6_...py` from it; the judge's `measure_code/render_lib.py`
  (how the "bed-coded" networks were made) and `measure_run.py`; `capillaries_spec.md` version 2
  (md5 b8fdffc6..., the one the specification names) sections 1.2, 1.3, 2.1, 2.2, 3.4, 5.3, 5.4;
  `research/imaging_verified.md` in full; `eval/protocol.md` sections 1, 2, 3, 6 and 9.3;
  `measure.md` summary and section 1.

## 1. Hypotheses after the first reading (each is a suspected fault; to be tested or checked)

- H1  (cells) A capillary of 6.5 um touches two depth cells or three, by where it lies in the 5 um raster.
      Speckle is drawn per cell before the maximum, so its brightness should depend on depth modulo 5 um.
      Then (a) the calibration of `speckle_cv` on "bed-coded" networks (beds centred at 14, 62, 115, 157 um)
      may hold for those phases only, (b) a bed that changes depth slowly would show bands. TEST: X1.
- H2  (6 mm) The chain has never run at 6 mm. Su's B rises with the sampling step AND the chain blurs by the
      travel of the beam and by `smooth_px` in pixels: capillaries may be counted down twice. Expect capillary
      ridges far below the real 0.49 to 0.72 V at 6 mm. TEST: X2 (the E6 script with 6 mm settings).
- H3  (plateau) "V" is the expected largest of 8 cells. A vessel of 100 um fills 20 cells, one of 20 um 4:
      the plateau should rise with calibre, so that V of a 6 mm field is not V of a 3 mm field. TEST: X3,
      and if real pictures can be read by calibre, compare.
- H4  (tails) `removal_residue` (0.55, 0.48, 0.26) was fitted behind the export prototype's chain, whose deep
      slab is fuller and whose plateau is not raised by speckle. In this chain rho x tail = 0.34 V under every
      wide vessel may stand out as a band, where real pictures have a copy of -0.05. TEST: X4.
- H5  (noise) The zone noise is composed after smoothing with numbers fitted per slab behind another display;
      never run. Check that the law as written gives the zone statistics it was fitted on. TEST: X5.
- H6  (motion) On a device that merges two volumes by their mean a held offset in one volume is a ghost at
      half weight, not a break. The target for AngioVue is 0.23 breaks per picture along rows; the thin
      volume, which has this mechanism, reached 0.06. The "closed form" fit of rates may have no solution.
      TEST: X6 with the judge's line detector.
- H7  (labels) `visible` compares a signal without the gain of the speckled maximum (capillary about 1.3,
      wide vessel 1.74) with a noise level given in units of the speckled plateau. Unit mismatch. CHECK by
      arithmetic and on a rendering: X7.
- H8  (labels) `labels(scene, shot)` needs the noise-free signal on the FINE grid in the acquired geometry
      with the beam of the shot; `Shot` carries it on the A-scan grid only. Either the function cannot be
      written as specified or it repeats the costly half of the acquisition. CHECK against 1.1, 3.14.
- H9  (raster) cov = clip(r - d + 0.5, 0, 1) conserves area only for r >= 0.5 fine pixel. At T6 a fine pixel
      is 4.7 um; T-R1 asks 1 % from a radius of 2 um. TEST: X8.
- H10 (harness) Sorted identifiers "sort by eye, so no eye is on both sides" of the 90 % cut: not when the
      number of pictures per eye does not divide the cut. And 9.375 um is 5.015 % from 9.87 um. CHECK the
      harness code.
- H11 (policy labels) `policy_thin` = centre lines of all thick vessels (5.8 mm/mm2) plus capillaries up to
      9.4 mm/mm2 puts 62 % of the thin label inside the thick one; the real share is 48 % and T-L10 asks 0.4
      to 0.6. CHECK the judge's numbers.
- H12 (flow) `flow_v_ref` 1.3 mm/s is marked "P: Hwang 2023"; the verified research says Hwang gives a decay
      rate and "no link from decay rate to speed in mm/s". CHECK the research files.
- H13 (display) `row_offset_removal`, `white`, `black` for A6, T6, P6 and the noise numbers are the export
      designer's fits in his chain; here the unit V is raised by the speckle. CHECK what each was fitted on.
- H14 (cost) 10,000 scans: no estimate in the specification; labels not costed; one process only; a parquet
      file "written last" cannot be appended. CHECK and estimate.
- H15 (margin) The fine grid reaches 8 A-scans beyond the field (75 to 150 um), the check of the network
      asks for 0.1 mm. CHECK.

## 2. Experiments

Correction of this log (07:59): the entries below first carried clock times from 07:45 to 09:30 that I had
guessed without reading the clock; they were wrong (the clock read 07:59 when the ninth entry was written).
The entries are now numbered in the order of the work, and a time is given only where I read it with `date`.
Steps 1 to 9 were done between 07:23 and 07:59.

- step 1  Tool. Wrote `scripts/chain.py`: a copy of the functions of `e3_core_chain.py` / `e6_slab_rule_display.py`
  (occupancy, sampling, law, speckle, projection, display) with the device as an argument, plus the steps of
  section 3 that E3 and E6 never ran (zone noise, tails, removal, scan plan, lines, the display of 3.11),
  each written from the text of the specification.
  X0 `scripts/selfcheck.py`: my copy on `mesh_2001_3`, speckle 0.45, seed 1, measured with the judge's
  `measure_run.measure_scan`: white 2.26989 (E3 stored 2.26989), V 192, ridges 0.5216 V, beading 0.1626,
  grain 0.1101, density 0.4044, skeleton 20.96 mm/mm2: every number equal to the stored one to all digits.
  So what I run below is the chain that produced the numbers of the specification. 20 s, one process.
- step 2  X1 `scripts/x1_phase.py` (A3 chain, speckle 0.45, 8 seeds, parallel capillaries at depths 60 + u um;
  numbers in `x1_phase.json`). H1 CONFIRMED in part.
  A lone capillary of 6.5 um reads 0.403 to 0.414 of the plateau where its lumen touches two cells and 0.444
  to 0.452 where it touches three (u = 2.0 to 3.0 um): a step of 10 to 12 % by depth modulo 5 um, with less
  beading where it is brighter (CV 0.18 to 0.19 against 0.20 to 0.21). A capillary of 5.0 um is in ONE cell
  for u = 2.25 to 2.75 and then reads 0.311 against 0.38 to 0.39: a step of 25 %. 8 um: 8 %.
  The noise-free signal is the same at every phase (0.658), so the step is the cell raster and nothing else.
  H1 (a) REFUTED: in the judge's bed-coded networks the phases are spread nearly evenly (shares of
  capillary pieces in 2 / 3 cells 0.65 / 0.34 against 0.66 / 0.33 with the designs' own depths; the one
  exception is the deep bed of mesh, 0.55 / 0.44), so the calibration of 0.45 is not biased by the coding.
  Side result for H3: the plateau of the 60 um vessel is 1.892 in signal units, not the 1.741 that
  `plateau_gain` (8 cells) says: 12 cells. Followed up in X3.
- step 3  R (reading) `export/design.md` sections 1 to 5: the export designer's noise numbers and
  `removal_residue` were fitted on pictures shown WITHOUT a gain per slab (one display scale for all slabs:
  "grey level on large superficial vessels in the deep slab: ROSE-1 67 against 122 without removal").
  The specification multiplies the deep slab of A3 and T3 by 1.25 before the display, noise and residue
  included. To test in X4/X5.
  R judge's real numbers (`work/measured/real__*.jsonl`, numbers only): the avascular zone of the real A3
  deep picture and of the real picture of both complexes have the same level: mean 0.114 and 0.114 V, SD
  0.078 and 0.075, black share 0.028 and 0.030. A gain of 1.25 on one and 1.05 on the other would make
  them differ by 19 %. New hypothesis H16: the "gain per slab" is not a gain on the whole slab.
- step 4  X4 `scripts/x4_compose.py` (the composition of 3.8, 3.9 and 3.11 as written, run for the first time:
  speckled projection, tails with their own grain, merge, smoothing, zone noise from the table, "resolved"
  removal, display with gain per slab, 84 levels, white 1.30; A3 on `mesh_2001_3`, 3 seeds; the pit is put
  back with the export designer's own profile; pictures and numbers in `x4/`). Real = ROSE-1 medians from
  the judge's files. H5 mostly REFUTED for the superficial slab, H4 and H16 CONFIRMED for the deep slab.
  Superficial: zone mean 0.037 V, SD 0.041, black share 0.29 (real 0.024, 0.033, 0.40; export prototype 0.037,
  0.045, 0.32): the zone law carries over. Gap beside a ridge 0.121 V (real 0.135; without the zone noise E3
  had 0.07 to 0.10). Ridges, beading, grain as in E3.
  Deep with removal, as specified / real: zone mean 0.137 / 0.114 V and SD 0.092 / 0.078 (the factor is the
  gain 1.25 on noise numbers that were fitted without it); grey on wide superficial vessels 95 / 63 with 75 /
  70 beside them, copy +0.15 / -0.05; density 0.53 / 0.40, skeleton 29.5 / 20.3 mm/mm2 with saturated flow
  (0.46 and 26.0 with the flow response on the designs' slow speeds); 25 % of the deep picture is the residue
  of tails. Without removal: correlation of the two slabs 0.57 (real, on another device: 0.32; export
  prototype 0.35; thin volume 0.62).
  Why the tail is too strong: T = 0.61 x plateau_gain x (noise-free signal above). A capillary's own picture
  value is its noise-free signal times the gain of the largest of 2 or 3 cells (about 1.38), not 1.74. So the
  copy of a capillary is 0.61 x 1.74 / 1.38 = 0.77 of the capillary, not 0.61.
  Variant "alt" (my remedy, same seeds): tail = 0.61 x a second speckled projection of the cells above, and
  the slab gain on the kept flow only (not on noise and residue): zone 0.110 V and SD 0.074 (real 0.114,
  0.078), correlation with removal 0.115 (real 0.148) and without 0.34 (0.32), density 0.45 saturated and 0.38
  with the flow response (0.40), grey on wide vessels 84 (63).
- step 5  X2 the 6 mm presets for the first time (same script, `mesh_2001_6`, 3 seeds, 53 to 77 s, 0.45 to
  0.68 GB). H2 REFUTED: capillary ridges are not too dim. Superficial, chain saturated / with the flow
  response / real: T6 ridges 0.574 / 0.568 / 0.512 V, beading 0.154 / 0.161 / 0.151, wide vessels 80 / 79 /
  78 um, median 0.284 / 0.239 / 0.275 V, density 0.36 / 0.28 / 0.33, skeleton 9.0 / 6.6 / 9.4;
  A6 ridges 0.468 / 0.450 / 0.492, beading 0.153 / 0.155 / 0.164, grain 0.091 / 0.091 / 0.086, density 0.29 /
  0.24 / 0.29, skeleton 9.0 / 6.9 / 8.1. P6 ridges 0.59 / 0.57 / 0.718, median 0.35 / 0.32 / 0.455, density
  0.50 / 0.39 / 0.68, grain 0.165 / 0.163 / 0.107 (the known miss of P6).
  What is off at 6 mm:
  (a) the plateau. A6: V is grey 216 where the real is 189 and the 99th percentile 225 against 202; P6 188
      against 171. Wide vessels of a 6 mm field fill more than 8 cells (H3).
  (b) T6: 99th percentile 246 to 247, above the ceiling of 240: JPEG rings on the clipped plateau (real 236).
      Grain of wide vessels 0.030 against 0.053: more of the picture is clipped than at 3 mm.
  (c) the zone: T6 mean 0.10 V, SD 0.09, black 0.08 against 0.042, 0.061, 0.26; A6 0.056, 0.063, 0.21 against
      0.021, 0.039, 0.53. The export prototype with the same numbers has 0.022, 0.035, 0.55 on A6. Cause to be
      found (X9): the zone that the judge reads is larger here, so its core reaches where K has risen.
  (d) deep slab with removal on T6: copy of wide superficial vessels +0.68 (real -0.05), grey 186 on them
      against 74 beside. The trunks are in the deep picture at full brightness because their lumen reaches
      below the cut and the "resolved" rule keeps in situ flow. But on these networks the depth of a wide
      vessel is the judge's coding (axis held at 20 to 88 um whatever the radius). To be repeated with real
      depths and surfaces: X9, X10.
  (e) A6 without removal: correlation of the slabs 0.68 to 0.71 (real 0.32; 2.8 robust SDs), copy 0.63 to
      0.65 (real 0.48). With the "alt" tail: 0.51 and 0.67.
- step 6  X9 `scripts/x9_surfaces.py` (no rendering; the slab rules and the noise rule of 3.9 against the layer
  files of the units design, which is the layer model that the capillary specification took over; the outer
  surfaces by the formulas of its version 2; numbers in `x9_surfaces.json`).
  (a) Noise. The superficial zone (ILM to IPL/INL - 9 um) has no thickness out to 0.15 to 0.2 mm, 15 to 29 um
      at 0.3 mm, 42 to 58 um at 0.5 mm, and reaches the nominal 102 um only at 1.0 mm. The export designer's
      fitted profile, on which `cells_min` and `cells_per_um` rest, has the full number of cells from 1.5
      zone radii (0.34 to 0.46 mm). At the edge of the zone the rule of 3.9 gives K 2.6 to 3.3 where his fit
      has 5.5 to 6.3; at 0.4 mm 3.2 to 3.9 against 6.2 to 6.6. H5 CONFIRMED for the ring round the zone: K
      is not a straight line in the thickness that this layer model has.
      The deep zone is never thinner than 9 to 25 um in the pit (its two offsets of 9 um), so its K there is
      6.3 to 6.9 where the fit had 5.94.
  (b) Zeiss rule. Inside 0.9 mm the cut 0.7 (RPE - 110) lies BELOW the deep bed (at 0.5 mm: cut 101 to 121 um,
      INL/OPL 77 to 98 um): 20 to 21 % of the deep bed's length of a 3 mm field is in the superficial slab
      only, 8 to 9 % in both. The capillary specification's target K1 is measured between 1 and 3 mm only.
      Q9 of the instrument specification ("the deep bed lies wholly in the Zeiss deep slab") is wrong for the
      centre. Whether this harms or helps is X10.
  (c) Wide vessels. By the cell rule a drawn vessel of 35 um or more has lumen in the deep slab of AngioVue
      and Triton on 1.6 % of its length in a 3 mm field, 17.8 % in a 6 mm field (47.6 % from 60 um), 96 % in
      the temporal-superior field, 8 to 10 % on the disc field.
  (d) The intermediate bed is in the deep slab by AngioVue's cut (96 % deep only, 4 % both) and in the
      superficial slab by the published Topcon cut: the bed-coded experiments of E6 said the same thing.
      Disc field: greatest OPL/ONL 538 um, Bruch's membrane 667 um: 134 cells for a PLEX `retina` slab; under
      the limit of 200.
- step 7  X10 `scripts/x10_surfaces_render.py`: the chain with slabs cut from the surfaces, the depth axis from
  the file and K from the thickness (what 3.1, 3.7 and 3.9 specify and no experiment had run), on the units
  networks with their own depths; 3 seeds; pictures and numbers in `x10/`.
  6 mm, H "trunks in the deep slab" CONFIRMED with real depths:
  T6 deep slab with removal: grey 201 on wide superficial vessels, 73 beside them, copy +0.75 (real 70, 78,
  -0.05; 4.9 robust SDs). A6 deep slab without removal: 201 on wide vessels of V 209, copy 0.80, correlation
  of the slabs 0.68 (real, Edmond: 120 of V 189, copy 0.48, correlation 0.32). In the real pictures the deep
  slab over a wide vessel reads 0.63 V without removal, which is the tail weight and nothing more: the real
  deep slab holds no in situ signal of the trunks. In the chain it reads 0.96 V.
  Remedy tried ("pr": in situ flow kept only where it is above the flow of the slab above): T6 copy 0.75 ->
  0.32, grey on wide vessels 201 -> 122.
  With real surfaces the zone of the 6 mm presets is near (T6 0.056, 0.061, 0.22 against 0.042, 0.061, 0.26;
  A6 0.030, 0.039, 0.40 against 0.021, 0.039, 0.53): finding (c) of X2 was my flat profile, not the chain.
  3 mm, real surfaces against flat cuts on the same network (units_2001_3, flow response on): nearly the
  same numbers on A3 and T3. P3 with the real Zeiss rule: deep density 0.063 and skeleton 3.2 (flat: 0.093
  and 4.8; real 0.068 and 2.9): the cut that dips under the deep bed near the fovea HELPS. H REFUTED as a
  fault; Q9 is still wrong as a sentence.
  New from these runs (the composition with the numbers of the tables, never run before):
  T3 zone of the superficial slab 0.048 to 0.055 V, SD 0.063 to 0.068 (real 0.027 and 0.040: 2.2 to 3.4
  robust SDs); T3 deep zone 0.133 and 0.068 (real 0.073 and 0.028); 99th percentile of T3 and T6 246 (real
  239 and 236): values above the ceiling after JPEG. P3: black share of the picture 0.09 (real 0.20; E6
  without the zone noise had 0.21), zone SD 0.064 and black 0.058 (real 0.048 and 0.008).
- step 8  X3 `scripts/x3_plateau.py` (straight vessels of 12 to 100 um riding 6 um under the ILM; A3, A6, T6
  chain; speckle 0.45; 6 seeds; `x3_plateau.json`). H3 CONFIRMED.
  The expected largest of n cells is 1.239, 1.383, 1.487, 1.741, 1.893, 2.003, 2.088 for n = 2, 3, 4, 8, 12,
  16, 20 (the table of `plateau_gain` in 3.7 is right for 8). The axis of a vessel reads, over
  `plateau_gain`: 0.94 at 30 um, 1.01 at 40 um, 1.10 at 60 um, 1.17 at 80 um, 1.21 at 100 um (A3; A6 0.86,
  0.99, 1.09, 1.15, 1.21). So "one V" is a vessel of 40 um; the widest vessels of a 6 mm field are a fifth
  brighter, and V of a picture depends on which calibres it holds.
- step 9  X11 `scripts/x11_plateau_real.py` (python -I; open sets only): the same question put to real
  pictures with the judge's own code (`wide_vessel_measures`: per piece of 100 um the width at half height
  and the plateau, over V of the picture). H3 becomes a contradiction with real pictures.
  Plateau over V by class of apparent width 35-50 / 50-65 / 65-80 / 80-100 / 100-140 um:
    real Edmond (AngioVue HD 6 mm, 80 pictures, 6,422 pieces)  1.076 / 1.023 / 0.973 / 0.955 / 0.857
    real AROMA 6 mm (95 pictures, 9,900 pieces)                 1.041 / 1.007 / 0.985 / 0.971 / 0.949
    real AROMA 3 mm (109 pictures, 1,524 pieces)                1.004 / 0.978 / 0.947 / 0.866 / -
    chain A6 (mesh, 3 seeds, 283 pieces)                        -     / 0.944 / 0.962 / 0.961 / 1.052
    chain A6 (units, real surfaces, 292 pieces)                 -     / 0.970 / 0.972 / -     / 1.031
    chain P6 (mesh, 392 pieces)                                 0.932 / 0.932 / 0.958 / -     / 1.070
    chain A6 without speckle (control, 318 pieces)              -     / 0.988 / 0.996 / 0.986 / 1.000
  Slope per 10 um of width: real -0.027 (+-0.0007), -0.015 (+-0.0004), -0.030 (+-0.003) V; chain +0.011,
  +0.009, +0.013 (+-0.0006 to 0.0008); control +0.002. In real exports a wider vessel is DIMMER, in the chain
  it is brighter, and the rise is the speckled maximum of D4 (the control without speckle is flat).
  Consequence seen in X2: A6 V 209 to 216 against 189, 99th percentile 221 to 225 against 202.
- step 10 (finished 08:06 by the clock)  X6 `scripts/x6_motion.py`: the scan plan of 3.5 with the start values of its
  table, displaced sampling of 3.6, lines of 3.8 and 3.10, the composition and display of the superficial
  slab; nominal acquisitions on `mesh_2001_3`; read by the judge's `line_events`. 200, 200 and 150 pictures.
  Events per picture, chain / real (the targets named in 3.5):
    A3 rows: bright 0.085 / 0.08, breaks 0.03 / 0.23, all 0.115 / 0.31; columns: bright 0.08 / 0.15,
       breaks 0.01 / 0.18, all 0.09 / 0.33
    P3 rows: breaks 0.365 / 0.58 (no bright line in either)
    T3 rows: bright 1.40 / 0.78, dark 0.29 / 0.17, breaks 0.19 / 0.17, all 1.64 / 0.97
  H6 CONFIRMED. On A3 (two volumes merged by their mean) 111 held offsets were planted, 64 of them of 2 px
  or more; of their 222 ends the detector found 8 (4 %). On P3 (one volume) it found 60 of the 156 ends of
  the offsets of 2 px or more (38 %). To reach 0.23 breaks per picture on A3 the event rate would have to be
  about seven times the start value, with bright lines then held down by the share: every picture would
  carry four to five held displacements, each a doubling of the vessels over 2 to 11 lines.
  T3: of the 1.40 bright lines only 0.66 are events of the plan; the rest are rows of the small raises
  (`raise_share` 0.3, mean 0.02), which the detector also counts. So "rates in closed form from the counts"
  (4.3, step 7) has two sources for one count.
  My worry that held offsets leave breaks in pairs is NOT supported: P3 pictures with 0 / 1 / 2 / 3+ breaks
  145 / 42 / 9 / 4 of 200; real AROMA 71 / 20 / 15 / 3 of 109 (the real pictures have more pairs, not fewer).
- step 11  Readings (no run).
  R `eval/code/simset.py`, `evaluate_simulated.py`: a set is resampled when abs(pixel / 9.87 - 1) > 0.05.
  9.375 / 9.87 = 0.94985, so `triton_3mm` IS resampled (the specification: "on the border of that rule").
  The split is the first 90 % of the sorted stems. H10 CONFIRMED: with `--scans-per-scene` above 1 or more
  than one field the cut can fall inside an eye, and `e<eye, 5 digits>` sorts wrongly from eye 100000 on.
  R `setup.py` of the package: `scikit-image` IS a declared requirement and `vnv/structure.py` imports
  `skimage.morphology.skeletonize`. Section 6.3 says the package does not have it and has a Zhang-Suen
  thinning written by hand for that reason; the judge's `measures.py`, which work package 0 ports, uses
  `skeletonize` itself.
  R `retina/dataset.py` and the Dataset Rules of CLAUDE.md against section 7: the OCTA data set has no format
  version, no README computed from the run, no rule for the version string, and records "the command line"
  (the existing command writes `vessel_dataset OUTPUT_DIRECTORY ...`, never a local path).
  R `engineering.md` 3.3 for H11: public ROSE-1 thick 5.80 mm/mm2, thin 9.36 mm/mm2, share of the thin label
  inside the thick one 0.50. `policy_thin` holds the centre lines of all thick vessels: 5.80 / 9.4 = 0.62
  at the fitted lengths, outside the 0.4 to 0.6 of T-L10. H11 CONFIRMED (by arithmetic).
  R `physics/design.md` for H12: "alpha; v_ref: 2 per ms at 1.3 mm/s: Hwang 2023, Sec. 3.1; speeds:
  depth_flow_verified, row 33". The 1.3 mm/s is the adaptive-optics speed of another study paired with
  Hwang's decay rate; `research/imaging_verified.md` row 31 and 5.1: "alpha is a decay rate, not a speed",
  "no link from decay rate to speed in mm/s". The table of 3.3 marks it "P: Hwang 2023". H12 CONFIRMED.
  R cost: `plexus.run(2001)` 7.0 CPU s, `geometry.vessel_nodes` 1.1 CPU s (timed here); capillary network of a
  3 mm field 5 to 10 s (its specification); engineering judge: labels are two thirds of a scan in the export
  prototype (7.8 of 11 to 15 CPU s). Section 3.14 has no cost of labels and no total for a data set.
- step 12  X12 `scripts/x12_checkpoint.py`: the first checkpoint T-A18 as worded, 16 seeds on each of the three
  networks, the chain that produced E3's numbers (only the random numbers differ, as they will in a package
  that names its streams as 1.3 requires). Windows: ridges 0.50 to 0.54, beading 0.15 to 0.17, grain 0.10 to
  0.12, median 0.21 to 0.28.
  Grain of wide vessels: SD between seeds 0.008, range 0.097 to 0.131: outside the window in 3, 4 and 2 of 16
  pictures; beading outside in 2 of 16 on growth (0.1496). All four windows met by 13, 12 and 13 of 16
  single pictures: a right implementation passes on all three networks with one seed each in about half of
  the tries. With the mean of two seeds 23 of 24 pass. The test does not say how many seeds.
- step 13  X13 `scripts/x13_ceiling.py` (python -I, OCTAGON, open): the Triton "ceiling at grey 240".
  Real T3 superficial, 36 pictures: share of pixels per grey level 0.70, 0.66, 0.66, 0.60, 0.48 per mille at
  222, 236, 240, 244, 250: flat, falling slowly, no step at 240; 2.19 per mille at 255; 0.89 % of the pixels
  above 241 and 0.26 % from 238 to 241. Chain with ceiling 240 and JPEG 75: 1.29, 2.37, 2.29, 1.86, 1.03 per
  mille: a hump at the ceiling; 0.93 % from 238 to 241. T6 the same (0.22 % against 0.91 %).
  New hypothesis H17, CONFIRMED: the real display has no ceiling at 240. V and the 99th percentile are 239 in
  every picture because each picture is scaled to its own bright end (a white per picture, which 3.11
  drops), and it clips at 255. The ceiling was what made the grain of Triton's wide vessels small in E5 and
  E6 (0.045 to 0.058 against 0.114 without it; real 0.062). Without it the chain has grain / beading =
  0.114 / 0.164 = 0.70 where real Triton has 0.062 / 0.159 = 0.39, PLEX 0.44, AngioVue 0.55.
- step 14 (08:15)  X14 `scripts/x14_visible.py`: the `visible` rule of 6.4 against a threshold detector over 20
  noise seeds, as target V3 and test T-L3 ask (Dice at least 0.90 in both slabs), in this chain with the zone
  noise, tails and removal of the tables; A3; label on the picture grid. H7 CONFIRMED for the deep slab.
  Superficial: Dice 0.951 (mesh, saturated), 0.944 (mesh, flow response), 0.949 (units, flow response).
  Deep: 0.855, 0.809, 0.842. In the deep slab 9.5 to 15 % of the centre-line pixels are above the noise in the
  picture and not labelled: the rule sets a ridge without the gain of the speckled maximum (a capillary: 0.59
  to 0.66 in signal units, 0.75 to 0.85 in the picture) against the 97.5 % level of the deep noise (0.53).
  Remedy tried (ridge times 1.3 before the comparison): centre-line misses 1 %, Dice 0.857 and 0.879; what is
  left is the width: where the noise level is above half the ridge, "as wide as at half height" marks more
  than a threshold finds (labelled pixels above the noise 0.81 to 0.84).
- step 15 (08:17)  X15 `scripts/x15_small_checks.py`.
  (a) H9 CONFIRMED and wider than I thought. The coverage rule of 3.2 over the true area 2 r L, least and
      greatest over 16 places within a fine pixel and the angles 0, 30, 45 degrees: r = 0.43 fine px 0.945
      to 1.129; 0.5: 0.912 to 1.119; 0.69: 0.986 to 1.005; 0.81: 0.958 to 1.049; 1.5: 0.977 to 1.018; 4.0:
      0.978 to 1.000. Exact only along the axes of the grid. T-R1 asks 1 % at 30 and 45 degrees.
  (b) T-A12 asks the share of zeros of the noise within 3 % of the law on one empty field. In tissue (K 6.6)
      that share is 1.03 % and varies by 3.3 % of itself from field to field: 78 of 200 fields are outside.
      Mean and SD vary by 0.4 %: fine. In the pit (K 1.91: 26.6 %) the share varies by 0.9 %: fine.
  (c) The `speckle` setting of the randomiser (SD of the logarithm 0.10) moves the plateau of wide vessels:
      `plateau_gain` 1.60, 1.74, 1.92 at settings 0.82, 1, 1.22; SD of the logarithm of the plateau 0.045
      from this alone, 0.067 with `display_gain`. Real, between pictures: 0.034 (ROSE-1), 0.013 (OCTAGON),
      0.063 (AROMA). In the export design, where this setting comes from, speckle did not move the plateau.
- step 16 (08:19)  Readings and numbers from the judge's files.
  R `engineering/tools/edge_cases.py`: the 17 cases are the baseline, three seeds (-1, 2^64 + 5, 1.5), a field
  outside the network, an empty table, a NaN, radius 0, negative radius, signed speed, kind 7, bed 9, no
  speed column, no bed column, depths in um, an unknown strength, an unknown slab. T-C1 has `check_network`
  refuse "each of the seventeen": the baseline cannot be refused, and seeds, field, settings and slab names
  are not arguments of `check_network`. What `acquire` does with a seed of -1, 1.5 or 2^64 + 5 and with a
  slab name the preset does not have is nowhere said.
  R capillary specification 1.1: its standard fields are 3 and 6 mm at the fovea, 4.5 mm on the disc, 3 mm at
  (-4.24, 4.24); the instrument takes "the side from the preset", so `temporal` with a 6 mm preset is a
  field nobody has checked against `check_field`.
  R judge's files: centre of the avascular zone against the centre of the real picture: median 118 to 185 um
  (quartiles 71 to 321 um) on the six sets. The data set command centres every foveal field on the fovea
  exactly and has every eye with the disc on the same side. The harness trains on random windows with flips
  and quarter turns, so its scores do not see this; whole pictures of the data set do.
  R 6.5: `policy_thin` and `policy_deep` take vessels "until the length is" a fixed number: every picture gets
  the same label length. Real ROSE-1: thin 9.36 mm/mm2 with quartiles 7.65 to 12.3; deep 225 to 1,582 pixels
  per picture.
  Checked and found to hold (no fault): memory at 6 mm (peak 0.45 to 0.68 GB for scene and acquisitions
  without labels); `plateau_gain` table; `overlap_b` table; the 0.54 and 0.42 of the flow response; the zone
  statistics of the superficial slab on A3; the Zeiss rule on real surfaces; the 6 mm ridges.
- step 17 (08:22)  X13b `scripts/x13b_triton_display.py`: T3 superficial with the display of 3.11 and with a
  white per picture (99th percentile at grey 240, clipping at 255), same signal and noise, JPEG 75, two
  networks, 3 seeds. Share of pixels per grey level at 226 / 236 / 240 / 246 / 255 in per mille, share from
  238 to 241, share above 241; then V, 99th percentile, grain of wide vessels, beading:
    real OCTAGON          0.72 / 0.66 / 0.66 / 0.56 / 2.19;  0.26 %;  0.89 %;  239, 239, 0.062, 0.159
    3.11 (ceiling 240)    1.28 / 2.09 / 2.24 / 1.51 / 1.70;  0.91 %;  1.81 %;  237, 246, 0.052, 0.168
    white per picture     0.47 / 0.50 / 0.45 / 0.45 / 3.46;  0.18 %;  0.88 %;  217, 239, 0.112, 0.169
  The white per picture has the real shape of the bright end and the real share above 241; the ceiling has a
  hump that real pictures do not have. Without the ceiling the grain is 0.11 (real 0.062) and V sits 10 %
  under the 99th percentile where the real V equals it: Triton's wide vessels are smoother than the speckled
  maximum makes them, and nothing in the chain says why.
  Looked at one sheet of open pictures (`x10/sheet_triton_6mm_deep.png`: real OCTAGON 6 mm superficial and
  two real deep slabs above; chain superficial, deep as specified, deep with the remedy below): the chain's
  deep slab shows the arcade trunks white; the real deep slabs show nothing or a dark trace where they run.
- 08:22  Writing the report `judging_instrument/spec_attack.md`.
- step 18 (08:28)  X16 `scripts/x16_timing.py`. The cached networks hold the segment columns a, b, radius, kind,
  bed, flow, speed, the node columns x, y, depth, the meta keys seed, field, anat,
  avascular_zone_outline_deg_mm, bed_coding, source, and three files (no layer file): by 2.1 and 2.2 of the
  specification `check_network` and `--networks` refuse them. Largest of 7, 8, 9 cells: 1.692, 1.741, 1.785.
  CPU seconds: A3 on 3 mm: occupancy 9.2, beam and law 6.2 (two volumes, flow weights), one acquisition of
  three slabs without motion and labels 0.72; T6 on 6 mm: occupancy 37.8, beam and law 2.5, acquisition 0.40.
  The md5 of both specifications is unchanged since 07:14 (1348238855..., b8fdffc680...).
- Note on the numbering. The hypotheses of section 1 named tests X5, X7 and X8 that were then done under other
  names: the zone noise (X5) inside X4 and X10, the `visible` rule (X7) as X14, the raster (X8) as X15 (a).
  Experiments run: X0, X1, X2, X3, X4, X6, X9, X10, X11, X12, X13, X13b, X14, X15, X16.

## 3. Outcome of the hypotheses

| H | What | Outcome |
|---|---|---|
| H1 | capillary brightness depends on depth modulo 5 um | confirmed (10 to 25 %); (a) "the calibration is biased by the coding" refuted |
| H2 | capillaries too dim at 6 mm | refuted (ridges 0.47 and 0.57 V against 0.49 and 0.51) |
| H3 | plateau rises with calibre | confirmed, and real pictures have the opposite sign (X11) |
| H4 | the residue stands out behind the gain | confirmed (grey 95 against 63) |
| H5 | the zone noise does not carry over | refuted for the core of the zone on A3; confirmed for the ring (K by thickness) and for Triton and PLEX start values |
| H6 | two-volume breaks are not breaks | confirmed (8 of 222 ends found) |
| H7 | `visible`: unit mismatch | confirmed in the deep slab (Dice 0.81 to 0.86) |
| H8 | `labels` lacks its input | confirmed by reading |
| H9 | raster not exact | confirmed (up to 5 % from 0.8 fine px, 13 % below 0.5) |
| H10 | harness split and pixel rule | confirmed by reading the code |
| H11 | thin inside thick 0.62 | confirmed by arithmetic |
| H12 | `flow_v_ref` is not Hwang's | confirmed by reading |
| H13 | display numbers fitted behind another chain | confirmed (Triton zone, P3 black share, gain on noise) |
| H14 | cost of a data set not stated | confirmed; memory at 6 mm is fine |
| H15 | margin 0.1 mm against a grid of 0.15 mm | confirmed (harmless with the capillary specification's 0.4 mm) |
| H16 | the gain per slab is not a gain on the whole slab | confirmed (real zone of deep and combined slab equal) |
| H17 | no ceiling at 240 on Triton | confirmed (histogram; white per picture has the real shape) |
| - | trunks in the deep slab (arose in X2) | confirmed with real depths (X10): the most serious fault |
| - | held offsets leave breaks in pairs | refuted (X6) |
| - | the Zeiss rule on real surfaces spoils P3 | refuted (it helps); the sentence of Q9 is wrong all the same |

- 08:29  Report written: `judging_instrument/spec_attack.md` (27 faults).
- 08:31  Proofread the report against the logs of the runs; corrected five sentences (the export prototype
  sorts a vessel into one slab, it does not keep trunks out of the deep slab; the lower wall of a drawn
  vessel may lie 30 to 45 um below AngioVue's cut, not 25 to 30; E6's PLEX superficial slab held three beds
  where the real rule has four near the fovea, not the reverse; an attenuation by blood above would stop
  the rise of the plateau, I have no evidence that it gives the real fall, and it would not lower the grain
  of wide vessels: both claims taken out of the remedies; ten tests, not nine, in fault 16).
- 08:31  Check of what I wrote where. Nothing in the repository (git status clean, no file newer than 07:14).
  Outside `attack_work/` and the report two bytecode files were rewritten by my runs with `python -I`, which
  does not honour PYTHONDONTWRITEBYTECODE: `judging_instrument/measure_code/__pycache__/measures.cpython-311.pyc`
  and `realdata.cpython-311.pyc` (the judge's own modules compiled again; the sources are untouched). I
  should have passed `-B` as the export prototype's instructions do. `growth/proto/__pycache__/hemo...pyc`
  is newer than my start and is not mine (I imported nothing from there).
- 08:31  Found in `judging_instrument/` a file that was not there at 07:14:
  `NOTE_FROM_THE_COORDINATOR_0810_TEST_PARTS.md` (file time 08:01, headed 08:10): presets must not be fitted
  on the test parts of the harness (9 of the 39 ROSE-1 scans, Edinburgh regions 31 to 55); development
  parts only; OCTAGON, AROMA, Edmond may be used whole. It is a file on disk, not a message to me; I read
  it as information. It asks for what fault 19 of my report already said (found by reading 4.2 against the
  protocol, step 11 above). I checked my own runs against it: I fitted nothing; the real pictures I opened
  are OCTAGON, AROMA and Edmond; the ROSE-1 numbers I quote are the judge's stored medians over all 39
  scans and are marked so. Fault 19 now names the note and takes its wording for the remedy.
- 08:32  Done. Report: `judging_instrument/spec_attack.md`, 27 faults (1 blocks implementation, 4 give wrong
  images or labels, 8 look wrong, 7 unclear, 7 minor).
