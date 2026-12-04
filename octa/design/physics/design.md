# OCTA instrument model, design "physics": a thin volume

Prototype: `proto/`. Numbers: `measured.json`. Pictures: `sheets/`; the sheet with ROSE images:
`../../restricted/_sheets/physics/`. Real pictures: ROSE-1 (AngioVue 3 mm, 39 eyes; restricted), the control eyes of
Yildiz 2025 (AngioVue HD 6 mm by the look, 80 eyes, no removal of projections), OCTAGON (Topcon Triton, 36 healthy
eyes), AROMA (Zeiss PLEX Elite 9000, ARI export, 137 scans of 3 mm, 144 of 6 mm).

The model computes, for every voxel of a thin volume, the share of the light that decorrelates between repeated
B-scans, and then does to the volume what the device does: noise, projection of a slab, merging, export. Widening,
brightness against calibre, replicas, the background of each slab and its rise with signal strength, and line artifacts
follow from that.

## 1. The chain

Inputs: network (interchange format), layer model (depth of each boundary at every (x, y), reflectance of each layer),
preset, strengths of the artifacts, seed. Lengths in um. Signal in units of the plateau of a wide vessel. Signal
strength S in the unit of Gao 2016 (800 per decade of reflectance; reference S_r = 1067).

1. **Lumen.** Depth bins of 5 um from 45 um above the ILM to 205 um below it (to Bruch's membrane when a slab needs
   the outer retina). Lateral grid f = 2 um (3 um for an A-scan pitch of 11 um or more). F_k(x, y) is the share of
   bin k that is lumen. Segments of radius 4.5 um or more (6 um on the 3 um grid): the exact intersection of the
   vertical line with the capsule of the segment. Thinner segments: their volume pi r^2 ds is deposited trilinearly
   from points every f/2 on three parallel lines that keep the second moment of a disc.
2. **Flow response.** g = 1 - exp(-alpha tau v / v_ref) per segment, tau the interscan time. No speed given: g = 1;
   v = 0: g = 0 (a lumen without signal). F^g is the lumen weighted by g.
3. **Beam and scan.** O_k = Gaussian(beam, defocus added in quadrature) * F_k, then a box of (duty x pitch) along the
   fast axis, read at the A-scan positions of each B-scan j of each volume, displaced by the offset of the eye.
4. **Gate.** A Gaussian of the axial resolution of the angiogram along k.
5. **Signal.** Blood above a voxel: L_k = sum over k' < k of O^g dz, plus half of bin k. Tissue term
   T_k = B (rho_k / rho_ref) (1 - O_k), rho_k the reflectance round the voxel. Vessel in place:
   s_k = O^g_k / (O_k + T_k), the overlap law of Su 2016 with its tissue term scaled by reflectance. Replica:
   c_k = min(1, rho_k / rho_ref) (1 - exp(-L_k / l)) T_k / (O_k + T_k): tissue lit through moving blood decorrelates
   with it, in proportion to its reflectance, and on the plexiform layers as much as the vessel itself.
6. **Visibility and noise.** Strength of a voxel's light: S_k = S_r + dS(x, y) - a L_k. Tissue is seen with
   probability m_k = Phi((S_k + 800 log10 rho_k - S_m) / w). A lumen returns signal with
   q_k = Phi((S_k - S_f) / w) Phi((d_p - L_k) / (d_p / 4)) 10^(c (S_k - S_r) / 1600).
   Speckle of flow: gamma = exp(sigma z - sigma^2 / 2), sigma^2 = ln(1 + 1 / looks), z a unit normal field correlated
   over k_s beam sigmas laterally and over the gate axially. Static tissue: a voxel is a noise voxel (one just above
   the reflectance mask, whose decorrelation is as large as that of flow) with probability
   p_k = min(1, d (rho_max / rho_k)^eta) m0_k max(0, (S_k - S_0) / (S_r - S_0)), m0_k the visibility of its layer at
   S_r; its value is n_k = sigma_n E, E exponential with mean 1. Per B-scan j: additive u_j ~ N(0, sigma_l), gain
   b_j = exp(N(0, sigma_b)), share mu_j of light that motion between the repeats decorrelates, blink.
   V_k = max(0, max([s q + (e c + (1 - s) mu_j) m] gamma b_j, n) + u_j m), and 0 during a blink;
   e = 1 without removal of projections, the residual share of the preset with the device's removal.
7. **Projection and merge.** E = maximum (or mean) of V over the bins between the two boundaries of the slab (each a
   layer boundary plus an offset; a slab may be empty). Devices that merge: mean of the x-fast and the y-fast volume,
   the second shifted by a residual misregistration.
8. **Export.** Bilinear resampling to the export grid; Gaussian of sigma_e pixels; local background E - kappa (G * E);
   grey = 255 clip((E - lo) / (hi - lo))^gamma_d; 8 bit.

Scan plan (per volume): a Poisson number of residual motion events, each giving 1 or 2 lines a share mu and an offset
of up to d_max that is held for 2 to 11 lines; a blink zeroes 3 to 8 lines. Map dS: offset of the scan, vignetting
(quadratic), tilt (linear), shadows (Gaussian dips of 200 to 800).

Removal was also tried as the algorithm itself on the volume (the projection-resolved rule of Zhang 2016; slab
subtraction; both are in the prototype). It left shadows under vessels that the exports of no device show, so the
presets model the device's removal by its result e.

## 2. Parameters

Values: AngioVue / Triton / PLEX Elite where they differ. "fit" names the real pictures and the measurement.

| Parameter | Meaning | Value | Source |
|---|---|---|---|
| a_scans = b_scans, 3 mm | pattern | 304 / 320 / 300 | Li 2018 Table 1; Yao 2021; export of AROMA (device export: 1024) |
| repeats; tau (ms) | | 2; 5.0 / 4; 3.7 / 4; 3.5 | Su 2016 (measured); the others derived from the A-scan rate |
| volumes merged | | 2 / 1 / 1 | Gao 2015; Li 2018 |
| beam FWHM (um) | lateral | 8.6 / 11.8 / 11.8 | Su 2016 (bench); nominal 20 um read as 1/e^2 |
| gate FWHM (um) | axial, of the angiogram | 18 / 8 / 6.3 | Gao 2015; Li 2018; De Pretto 2019 |
| scan duty | beam travel per A-scan over the pitch | 0.85 / 0.6 / 0.6 | assumed |
| B | tissue term of the overlap law | 0.26 / 0.75 / 0.6 | Su 2016 (0.32 for channels 17 um deep, corrected for their axial fill 0.73); PLEX: fit to Yao 2021; Triton: fit, OCTAGON, brightness against apparent width |
| rho_ref | reflectance at which B holds | 0.32 (-5 dB) | set so that vessels in the ganglion cell and inner plexiform layers widen as in Mo 2016 |
| layer reflectance (dB) | relative to the nerve fibre layer | NFL 0, GCL -6, IPL -4, INL -8, OPL -5, Henle -11, ONL -18, ELM-EZ -10, EZ-RPE -2, RPE 0 | assumed from the look of B-scans |
| alpha; v_ref | flow response | 2 per ms at 1.3 mm/s | Hwang 2023, Sec. 3.1; speeds: depth_flow_verified, row 33 |
| l (um) | blood path that decorrelates light to 1 - 1/e | 50 | fit: Yildiz controls, copy of wide superficial vessels in the deep slab (0.50 of their own contrast) |
| a (S per um) | loss of reflectance under blood | 1.0 | assumed (exports show no shadows under vessels) |
| d_p (um) | depth of blood that returns signal | 40 | fit: plateau of grey flat from 45 um apparent width (ROSE, Yildiz) |
| looks; k_s | of one voxel's flow estimate; lateral correlation of its speckle (beam sigmas) | 5.5; 1.3 / 40; 1.3 / 14; 2.2 | fit: spread and autocorrelation of grey inside wide vessels |
| sigma_n | mean value of a noise voxel | 0.27 / 0.07 / 0.095 | fit: mean and SD of the zone background in two or three slabs |
| d; eta | share of noise voxels in the brightest layer; its exponent in reflectance | 1.5e-4; 3 / 0.038; 0.5 / 0.4; 0 | fit (the same, and the darkest 5 % outside the zone) |
| S_0 | S at which that share is zero | 698 | Gao 2016, regression of the background on S (AngioVue); assumed for the others |
| S_m; w | reflectance mask | -80; 100 / -600; 100 / -600; 100 | fit (the same backgrounds) |
| S_f | S at which half of the flow is lost | 567 | assumed: 6 dB below normal (SSI 45 against 73) |
| sigma_l; sigma_b | noise and gain per B-scan | 0.002; 0.015 / 0.006; 0.05 / 0.03; 0.10 | fit: share of background variance in whole rows |
| c | coupling of flow to signal strength | 0 / 0 / 1 | ratio against difference algorithm (Hormel 2021) |
| projection | | maximum | Jia 2012; ROSE: "both" correlates 0.96 with max(SVC, DVC), 0.90 with their mean; Triton, PLEX assumed |
| e | residual of the device's removal | 0.25 / 0.33 / 0.26 | fit: the same copy measure on exports with removal |
| slabs | superficial, then deep | AngioVue: ILM to IPL-INL - 9 um, then to OPL-ONL + 9 um. Triton: ILM + 2.6 um to IPL-INL + 15.6 um, then to IPL-INL + 70.2 um. Zeiss: ILM to 0.7 x (RPE - 110 um), then to RPE - 110 um | Lavia 2019; Li 2018 Table 1; Zeiss rule (imaging.md, table B) |
| export px; sigma_e (px) | grid, smoothing | 304; 0.55 / 320; 0.55 / 300; 0.65 | fit: autocorrelation of the background at 1 px |
| kappa; kernel (um) | local background | none / none / 0.6; 60 | fit: 20 % of AROMA pixels black, zone grey |
| lo; hi; gamma_d | display | 0; 1.6; 1 / 0.01; 1.24; 1 / 0; 1.13; 1 | fit: grey of wide vessels (190 / 231 / 189), black share of the zone |
| lines per volume; mu | residual motion | 0.9; 0.05-0.3 / 0.8; 0.05-0.35 / 0.9; 0.02-0.15 | fit: line events per picture (section 8); Li 2018 |
| d_max (um) | residual offset | 30 / 10 / 30 | half the tracker threshold (Camino 2016), assumed; Triton: fit (bright lines without breaks) |
| blink rate | per volume | 0.01 / 0.05 / 0.01 | Kamalipour 2021 (1.2 % severe); Abu-Yaghi 2022 (9.9 %) |

## 3. Presets; what changes at 6 mm

`angiovue_3mm`, `triton_3mm`, `plex_3mm` as above; `angiovue_6mm_hd` (400 x 400, 15 um, tau 6.5 ms, 0.5 lines, no removal, as the
Yildiz exports), `triton_6mm` (320 x 320, 18.75 um, 1.0 lines), `plex_6mm` (500 x 500, 12 um, 2 repeats (not sourced), and a
different export, fitted: sigma_e 0.3 px, looks 16, k_s 1.3, d 1, kappa 0.3, hi 1.6, almost no banding). On AngioVue and Triton only the pattern
changes at 6 mm (pitch, fine grid 3 um, interscan time; beam, gate, B, noise and display stay), so their 6 mm columns
in section 8 are predictions. PLEX presets describe the ARI export, not the 1024 px device export.

## 4. Randomisation for training data

`randomise(preset, rng)` returns a perturbed preset and strengths. One scan in ten is clean (every artifact at zero).

| Quantity | Distribution | Evidence |
|---|---|---|
| scan offset of S | N(0, 140), clipped -350 to 250 | S 912 to 1216 over 16 healthy scans (Gao 2016) |
| noise; speckle | x U(0.5, 1.6); x U(0.6, 1.4) | quartiles of background SD and vessel grain over real pictures |
| line noise and gain | x U(0, 3) | row share of the background 0.02 to 0.25 over devices |
| replica; removal | x U(0, 1.5); the device's (2/3) or none; e ~ U(0, 0.8) | copy measure -0.07 to 0.57 over devices |
| motion | off in 30 %, else x lognormal(0, 0.8) | lines per scan 0.78 (SD 1.09) to 1.93 (2.32) (Li 2018) |
| blink | x U(0, 2) | 1.2 to 9.9 % of scans |
| vignetting; tilt | U(0, 80) S at 3 mm, U(0, 250) at 6 mm; N(0, 40 or 120) | 4 % of healthy scans, more at 6 mm (Holmen 2020); sizes assumed |
| shadows | 15 % of scans, Poisson(1) | 3.9 % of healthy scans (Abu-Yaghi 2022), 27 % in patients (Holmen 2020) |
| defocus | 20 % of scans, U(0, 15) um | no effect to 1 D, steep beyond 2 D (Yu 2019); um assumed |
| doubling | 10 % of merged scans, 10 to 40 um | 2 % of healthy AngioVue scans (Mihailovic 2019) |
| beam | x U(0.9, 1.4) | the bench value is a lower bound |
| sigma_e; hi; gamma_d; lo | +- 0.12 px; x U(0.8, 1.25); U(0.8, 1.2); + U(0, 0.03) | quartiles of plateau grey and background grain; Kreitner 2024 |

## 5. Labels

All from the network, on the export grid; strokes are drawn 8 times finer and reduced by area (`labels.make`).
A segment belongs to the slab that holds the middle of its axis.

- **lumen**: share of each pixel inside a lumen of the slab (0 to 255).
- **centreline**: one-pixel lines with diameter, kind and bed under each pixel.
- **visible** (what a grader would draw): every segment whose peak signal p(lumen) g is at least 0.08, drawn with the
  width W(lumen) at half height. p and W come from the preset's own response to straight vessels
  (`labels.response`, 15 lumens, no noise): label and picture share one instrument.
- **policies** (strokes measured on the public labels). OCTA-500 large vessels: lumen of 19.8 um or more (the cut of
  Kreitner 2024), stroke at least 2.25 px, all beds. Giarratano: every visible vessel of the superficial slab, stroke
  at least 1.6 px. ROSE-1: lumen of 15 um or more as pixels (stroke at least 2 px), thinner vessels with a peak of
  0.35 or more as one-pixel centre lines.
- **kind**, **bed**: of the vessel on top (strokes painted from the deepest to the shallowest).
- **zone**: the outline that the network carries, and the zone as outlined on the slab (the vessel-free region round
  the fovea of the visible label after gaps of 30 um are closed).
- **artifacts**: expected copy of shallower vessels (value and mask, before removal), lines of motion per volume,
  blink, offset of every scan line, map of signal strength, list of events.

## 6. Interface, cost, tests, disease

```
render(nodes, segments, layers, preset, centre=(0, 0), seed=0, strengths=None,
       slabs=("superficial", "deep_complex", "all"), rules=None, outer=False) -> dict
  slabs[name]: picture (uint8), picture_no_removal, decorrelation, signal (noise-free, in place), replica_above
labels.make(result, layers, preset, slab, meta) -> dict of arrays;  randomise(preset, rng) -> (preset, strengths)
LayerModel(depths_um, pit_radii_mm, ...).boundary(name, x_mm, y_mm);  Preset;  Strengths (Strengths.clean())
```

The network tables are read, never written. Random numbers come from generators seeded with (seed, stream, volume),
one stream per source: the same inputs give the same pictures, and switching one artifact off leaves the others as
they were.

Cost on the stand-in eyes (one process on a shared machine): `render` for three slabs (four pictures, the deep complex also without removal) takes 4 to 5 s at 3 mm (16,800 segments) and 8 to 12 s at 6 mm (61,600 segments); their labels take 2.0 to 2.5 s and 5.1 to 7.7 s. Peak memory: 710 to 870 MB at 3 mm, 1010 to 1580 MB at 6 mm. The response table of the labels takes half a minute per preset, once.

Tests for the package are the bench rows of section 8: widening and smallest width of straight vessels, peak
against lumen and the phantom, background and its rise with S, a slab without vessels, a field without artifacts,
determinism, the label "visible".

Disease later: non-perfusion and slow flow already act through g (speed 0 gives a lumen without signal; the label
"perfused but not seen" holds segments below the threshold). To add: fluid and exudates as objects of their own
reflectance in the layer model, slab boundaries that fail, vessels above the ILM (the volume starts 45 um above it),
and S maps for media opacity.

## 7. What rests on measurement, what is assumed

Measured in publications and used unchanged: patterns, repeats, gates, the bench beam, the overlap law and its B, the
decay rate of the capillary signal, the rise of the background with S, slab rules, maximum projection (Optovue),
blink rates. Fitted on real pictures: what section 2 marks "fit". Assumed, with the judgment that would settle each:
- Layer reflectances, and the tissue term and noise share scaled by them: the brightness of capillaries bed by bed
  once capillaries have layers (ROSE labels: deep capillaries at 0.69 of superficial wide vessels, superficial ones
  at 0.40), and the noise of B-scan exports of angiograms, which were not on disk.
- Removal by its result: volumes before and after a device's removal.
- Maximum projection on Triton and PLEX: a combined slab of the same eye, as on ROSE.
- The rise of the background with S on Triton and PLEX, S_f, a, scan duty, d_max, defocus in um, sizes of shadows
  and vignetting: scans graded for signal strength, which AROMA has (not used yet).
- The pit of the stand-in (no inner layers in the middle of the zone): replaced by the layer model.

## 8. Measurements

Same code (`proto/measure.py`) on real exports and on renderings of the stand-in eyes (medians over pictures; all
rows, tolerances and quartiles in `measured.json`).

**3 mm.** Real / rendered; = meets, ~ near, x misses (tolerances in `measured.json`).

| Quantity | AngioVue 3 mm | Triton 3 mm | PLEX 3 mm |
|---|---|---|---|
| grey of wide vessels (fitted by the display) | 190 / 183 = | 231 / 219 = | 189 / 187 = |
| zone background / grey of wide vessels: mean, superficial | 0.017 / 0 ~ | 0.022 / 0.016 = | 0.089 / 0.079 = |
| the same, deep slab | 0.102 / 0.117 = | 0.069 / 0.061 = | 0.048 / 0.05 = |
| zone background / grey of wide vessels: SD, superficial | 0.025 / 0 x | 0.032 / 0.024 = | 0.06 / 0.061 = |
| the same, deep slab | 0.073 / 0.079 = | 0.025 / 0.05 x | 0.053 / 0.051 = |
| background grain: autocorrelation at 1 px, deep | 0.433 / 0.35 ~ | 0.544 / 0.563 = | 0.475 / 0.496 = |
| grey level, median (pattern) | 46 / 27.5 ~ | 63 / 45.5 ~ | 43 / 28 ~ |
| capillary width at half height, median (um) | 23.7 / 24.1 = | 23.7 / 23.3 = | 25.3 / 25.0 = |
| edge of wide vessels, 20 to 80 % (um) | 14.5 / 13.3 = | 14.4 / 13.2 = | 15.7 / 14.0 = |
| peak of thin vessels / plateau | 0.64 / 0.669 = | 0.561 / 0.654 ~ | 0.643 / 0.633 = |
| brightness / plateau at apparent width 22-30 um | 0.678 / 0.728 = | 0.64 / 0.754 ~ | 0.711 / 0.699 = |
| vessel grain: SD / plateau | 0.159 / 0.193 = | 0.103 / 0.126 = | 0.198 / 0.228 = |
| vessel grain: autocorrelation at 1 px | 0.596 / 0.62 = | 0.622 / 0.81 x | 0.729 / 0.799 ~ |
| copy of wide superficial vessels in the deep slab / own contrast | -0.02 / 0.011 = | 0.074 / 0.116 = | 0.011 / 0.011 = |
| deep with superficial: correlation outside the zone (pattern) | 0.147 / 0.053 ~ | 0.252 / 0.266 = | -0.015 / 0.056 = |
| line events along rows per picture (16 scans) | 0.64 / 1 ~ | 0.78 / 1.50 ~ | 0.85 / 1.12 = |
| spectrum: rows against columns, high frequency | 0.963 / 0.965 = | 1.35 / 1.06 = | 2.95 / 1.53 ~ |

**6 mm** (predicted: only the scan pattern and the items of section 3 differ from 3 mm).

| Quantity | AngioVue HD 6 mm | Triton 6 mm | PLEX 6 mm |
|---|---|---|---|
| grey of wide vessels (fitted by the display) | 176 / 186 = | 221 / 214 = | 152 / 152 = |
| zone background / grey of wide vessels: mean, deep slab | 0.082 / 0.115 ~ | 0.06 / 0.055 = | 0.16 / 0.133 = |
| zone background / grey of wide vessels: SD, deep slab | 0.065 / 0.077 = | 0.022 / 0.043 x | 0.093 / 0.106 = |
| capillary width at half height, median (um) | 28.1 / 28.2 = | 27.3 / 27.6 = | 24.5 / 22.2 ~ |
| edge of wide vessels, 20 to 80 % (um) | 18.2 / 17.0 = | 19.4 / 19.2 = | 18.3 / 12.8 x |
| brightness / plateau at apparent width 22-30 um | 0.559 / 0.57 = | 0.521 / 0.535 = | 0.842 / 0.943 = |
| vessel grain: SD / plateau | 0.186 / 0.159 = | 0.146 / 0.107 ~ | 0.215 / 0.224 = |
| copy of wide superficial vessels in the deep slab / own contrast | 0.502 / 0.538 = | 0.034 / 0.183 x | 0.096 / -0.013 x |

**Bench tests against published numbers.**

| Test | Published | Rendered | Verdict |
|---|---|---|---|
| Su 2016: channels 8 / 12 / 24 / 32 um wide relative to 64 um | 0.768 / 0.837 / 0.934 / 0.945 | 0.735 / 0.831 / 0.928 / 0.948 | near |
| Su 2016: plateau at steps of 17.4 / 23 um relative to 11.5 um | 0.892 / 0.838 | 1.02 / 0.989 | misses |
| Mo 2016: apparent minus true width, mean (SD), um | 5.70 (3.20) | 6.52 (2.76) | meets |
| Mo 2016: smallest apparent width (um) | 11 | 15 | misses |
| the same two with the smoothing of the export off | 5.70 (3.20); 11 | 5.52 (2.07); 13 | near |
| Yao 2021: Otsu width minus lumen, PLEX 3 mm / 6 mm (um) | 4.70 / 4.20 | 6.04 / 6.65 | misses |
| Gao 2016: zone background at S = 767 / 917 / 992 / 1142 / 1217 relative to 1067 | 0.187 / 0.593 / 0.797 / 1.20 / 1.41 | 0.209 / 0.655 / 0.854 / 1.15 / 1.28 | near |
| Gao 2016: SD / mean of that background at S = 917 / 1067 / 1217 | 0.593 / 0.392 / 0.308 | 0.636 / 0.487 / 0.396 | near |
| Slab without vessels: signal and line events; mean grey of three presets | none | none; 5 / 15 / 26 | meets |
| Field without artifacts: picture equals the noise-free signal, artifact labels empty | yes | yes | meets |
| Same seed, same pictures; other seed, others; network untouched | yes | yes | meets |
| Label "visible" against the noise-free signal (Dice) | 1 | 0.91 | - |

## 9. Where the prototype misses, and what cannot be judged yet

The instrument itself misses here, whatever the network:

1. **Zone of the superficial AngioVue slab.** The model's slab has no thickness in the pit, so the zone is black;
   real zones hold scattered noise voxels (grey 3.3, half of the pixels black).
2. **Noise voxels are a fit, not physics.** The exponent comes out 3, 0.5 and 0 for the three devices without a
   physical account; the spread of the deep Triton zone is twice the real one; the rise with signal strength is
   measured for AngioVue only.
3. **Bench.** The loss of plateau at coarser sampling (Su 2016) is absent. Thin vessels widen more (+11 um at 3.6 um)
   than wide ones (+3 um), where Mo 2016 found no dependence, so the smallest apparent width is 15 um against 11 um
   (13 um with the smoothing of the export off). Otsu widening on PLEX is 6.0 um against 4.7 um.
4. **Replicas and their removal.** l = 50 um and a = 1 are fitted together on one number; blood scatters within some
   10 to 15 um (general optics, not from the verified notes) and shadows what lies below, so copies of capillaries
   are probably too weak. Removal is a residual share, not an algorithm: Triton leaves dark traces under its largest
   vessels where the model leaves a faint copy, and the residual fitted at 3 mm misses at 6 mm (Triton 0.18 against 0.03,
   PLEX -0.01 against 0.1).
5. **Grain of vessels.** One speckle field with one correlation length: autocorrelation at 1 px is too high on Triton
   (0.81 against 0.62) and PLEX (0.8 against 0.73).
6. **Device texture.** Quilting of merged AngioVue volumes, banding beyond one gain per B-scan and the anisotropy of
   PLEX exports (rows against columns 1.53 against 2.95) are not modelled. PLEX is fitted on the ARI export; its 6 mm export
   needed a fit of its own, and edges of wide vessels there are 13 against 18 um.
7. **Lines.** Of the planted lines the detector finds 0.65 on Triton, 0.29 on AngioVue (merging halves them) and
   none on PLEX, whose events are breaks between lines; rendered scans hold more events than real ones (1.0 to 1.5 against 0.6 to 0.9 per
   picture; the 16 seeds held more planted events than the rate of the presets).
8. a and d_p describe one loss of light with two numbers; thin Triton vessels are 12 to 18 % too bright.

What cannot be judged until better networks exist:

- What follows the capillary pattern: medians and dark quantiles of grey (rendered medians are 30 to 40 % low; with
  lumens of 7.6 um instead of the stand-in's 5.6 um the superficial median rises from 27 to 37,
  real 46), the brightness of deep slabs (median of the deep Triton slab 20 against 68), the correlation between
  slabs, vessel density, the lengths of the policy
  labels (ROSE thin lines 7.2 against 9.4 mm/mm2, thick 3.9 against 5.8).
- The backgrounds of the zone, which depend on the pit of the layer model as much as on the noise.
- Which beds a device's slab holds: the superficial slabs of Triton and Zeiss contain the intermediate plexus.
- The flow response: the stand-in carries no speeds, so every lumen is saturated.

Needed from the vessel model: inner lumen diameters (capillaries of 7 to 8 um); node depths consistent with layer
boundaries as functions of position, including the pit; a reflectance per layer; a speed per segment; vessels 0.1 mm
beyond the field; large vessels at their real depth, connecting vessels as segments in depth.
