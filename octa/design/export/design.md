# OCTA instrument model "export": fitted to the pictures that devices deliver

The instrument works in the plane of the exported picture: one layer image per bed and slab, combined as the device combines them. Each parameter is a published value or a fit of a matched measurement on real exported pictures of one device. Prototype: `proto/` (`instrument.py`, `labels.py`, `randomise.py`); numbers: `measured.json`; pictures: `sheets/`. All renderings use the stand-in networks; what follows from their pattern is marked (net) and is not a judgement of the instrument.

## 1 The chain

Signal unit: 1 = plateau of a wide vessel with free flow. Acquisition pitch p = field / A-scans; fine grid p/4 with a margin of 8 pixels. Inputs: network (nodes x, y, depth; segments radius, kind, bed, speed), layer model (slab boundaries and t(x, y) in [0, 1], the share of the slab's full thickness present at a place: 0 in the foveal pit), preset, seed, strengths. The network is never changed.

1. **Layers.** Segments are cut at the slab boundaries and grouped into layers l = slab x {large, capillary} x bed.
2. **Lumen.** c_l = share of each fine pixel inside the lumens of layer l, drawn four times finer (width exact to 0.1 um, `raster.calibrate`).
3. **Flow response.** Weight r = 1 for every segment (capillaries are saturated at interscan times of 3 ms and more: Hwang 2023). Alternative for slow flow: r = 1 - exp(-alpha0 (v / v0) tau).
4. **Beam and A-scan.** o_l = box_fast(p) * G_b * (r c_l): Gaussian beam of FWHM b, then the path of the beam during one A-scan along the fast axis. o is the share of the beam on moving blood.
5. **Overlap law.** s_l = o_l / (B (1 - o_l) + o_l) (Su 2016, Eq. 5). Its saturation, not blur, widens every vessel by about the same amount.
6. **Sampling and displacement.** Each volume (AngioVue: one x-fast and one y-fast; the others one) samples s_l at its A-scans. B-scan j is displaced by (dx_j, dy_j), a step function with Poisson(`break_rate`) steps of SD `break_um`.
7. **Speckle.** S_l = s_l xi_l; xi is gamma noise of mean 1 and CV c sqrt(volumes), correlated along the fast axis (AR(1), rho).
8. **Slab.** F = max over the layers of the slab (maximum projection). Deep layers are multiplied by the shadow exp(-kappa T / 50 um), T = thickness of blood above. Tail of the shallower layers in the deep slab: A = max_l'(w_t s_l' xi'_l').
9. **Merging and blur of the living eye.** Mean over the volumes, then a Gaussian of sigma = `smooth_px` p. It stands for what a chip does not have (aberrations of the eye, motion within the repeats, registration) and acts after the law, so that large vessels keep the widening of the bench beam.
10. **Static background.** N = max(0, (offset + scale X_K) L(t) g(R)). X_K is the largest of K independent values with median 0 and Laplace or normal tails, K = K_pit + (K_tissue - K_pit) t: the maximum projection through the depth cells that the slab holds at that place. It is made as the quantile transform u = Phi(z)^(1/K) of a normal field z with Gaussian correlation (`corr_fast`, `corr_slow` pixels). L(t) = 1 + (tau - 1) t^q. g(R) = max(0, 1 + 2.16 log10 R) (Gao 2016, Eq. 1).
11. **Picture before processing.** I = max(F, N); deep before removal: max(F, A, N).
12. **Bulk motion.** A B-scan whose repeats moved has an added decorrelation d: I <- I + d t (1 - I) for I < 1 (independent decorrelations multiply their correlations; free flow cannot rise; where the slab holds no tissue nothing rises: in OCTAGON a row that steps up by 14 grey levels outside the avascular zone steps by 5 inside it). d: small raises (share f of the B-scans, exponential with mean m) and lines (Poisson rate; faint and strong, uniform ranges), with a texture; halved where two volumes are merged. Blink: a band of B-scans at 0. Band gain.
13. **Projection removal.** `none`; `resolved`: I_deep = max(F [F > alpha w_t s'], rho A, N); `subtract`: (I_raw - alpha w_t (I_sup - N_sup))+. The slab before removal is always returned as well.
14. **B-scan offset removal** (PLEX): I_r <- max(0, I_r - kappa_r (m_r - trend(m)_r)), m_r the mean of row r, trend a Gaussian over 15 rows.
15. **Signal strength across the field.** log10 R(x) = `signal` + tilt ramp + vignette + shadows of floaters. Flow is multiplied by 10^(c log10 R) (c = 0 for a decorrelation ratio, 1 for OMAG) and falls to 0 between log10 R = -0.5 and -1; the background follows g(R). Defocus adds to the beam in quadrature.
16. **Export.** grey = 255 clip((G I - black) / (white - black))^gamma, one scale for all slabs of a device; `levels` grey levels; export grid; JPEG.

Depth enters through the layers of a slab (1, 8), K(t) (10), tails, shadows (8) and removal (13). No step creates a vessel: a bright pixel is the lumen under beam and law, a recorded tail of it, or noise.

## 2 Parameters

P = publication; F = my fit on the named real pictures (medians over pictures, in `measured.json`); A = assumed. Values: AngioVue / Triton / PLEX Elite, 3 mm.

| parameter | meaning | values | source |
|---|---|---|---|
| A-scans, repeats, volumes | scan pattern | 304, 2, 2 merged / 320, 4, 1 / 300, 4, 1 | P: Li 2018 Table 1; Yao 2021; file sizes of ROSE-1, OCTAGON, AROMA |
| `beam_fwhm_um` b | beam | 8.6 | P: Su 2016, knife edge on a bench (AngioVue); A for the others |
| `overlap_b` B | static scatter relative to blood | 0.32 / 0.6 / 0.32 | P: Su 2016 Table 2 at 11.5 um steps; Triton F: edge of wide vessels and brightness of the thinnest (OCTAGON) |
| `scan_duty` | share of the pitch swept in one A-scan | 1 | A |
| `smooth_px` | blur of the living eye and merging | 0.5 / 0.55 / 0.58 | F: width at half height of thin vessels, edge of wide vessels |
| `speckle_cv` c, `speckle_corr` rho | flow speckle | 0.16, 0.15 / 0.18, 0.15 / 0.15, 0.5 | F: CV and autocorrelation on large vessels |
| `shadow` kappa | attenuation under 50 um of blood | 0.3 | A |
| `tail_weight` w_t | replica over vessel, no removal | 0.61 | F: Edmond (AngioVue HD 6 mm, deep slab without removal), 80 pairs, quartiles 0.52 to 0.66; A for the others |
| `removal`, rho = alpha | what the device's removal leaves | resolved 0.55 / 0.48 / 0.26 | F: grey level on large superficial vessels in the deep slab: ROSE-1 67 against 122 without removal; OCTAGON; AROMA |
| background `family` | tail of one cell | Laplace / Laplace / normal | F: skewness of the avascular zone 2.4 / 2.5 / 1.9 |
| `scale`, `offset` (superficial) | noise of one cell | 0.038, 0 / 0.062, 0 / 0.072, 0.132 | F: SD and mean of the avascular zone |
| K_pit, K_tissue (superficial) | depth cells in the pit, outside | 1.9, 6.6 / 0.7, 6.6 / 1, 1 | F: share of zero pixels in the zone and against the distance from its edge (UT-FSOCTA, ROSE-1) |
| deep slab: `scale`, K | | 0.059, 5.9 to 9.1 / 0.037, 14 / 0.057 (offset 0.091), 1 | F: zone of the deep slabs (ROSE-1, OCTAGON, AROMA) |
| `corr_fast`, `corr_slow` | grain of the background (pixels) | 0.6, 0.6 / 0.55, 0.55 / 0.85, 0.6 | F: autocorrelation of the zone at 1 and 2 pixels |
| tau, q | background where the slab is full, relative to the pit | 1 / 1 / 0.05, 3 | F: AROMA: zeros 0.18 between vessels, 0.06 in the zone |
| pit profile | t against radius / zone radius: 0 to 0.35, 0.78 at the edge, 1 from 1.5 | | F: zeros against distance from the zone edge; a layer model replaces it |
| g(R) | background against signal strength | 2.16 per decade | P: Gao 2016 Eq. 1 |
| c | flow follows reflectance | 0 / 0 / 1 | A (principle of SSADA and OCTARA against OMAG) |
| kappa_r | B-scan offset removal | 0 / 0 / 0.65 | F: slope of row means -0.50 (AROMA) |
| f, m | small raises | 0 / 0.3, 0.03 / 0 | F: counts of row steps above 10, 15, 20 grey levels (OCTAGON) |
| `line_rate` per volume; strong share; d | lines | 0.3; 0.1; 0.08 to 0.25, 0.3 to 0.9 / 0.33; 0.6; 0.15 to 0.4, 0.5 to 1 / 0 | P: Camino 2016 Table 1 (residual lines 0.0010 of positions); F: bright rows per picture (OCTAGON 0.19, AROMA 0) |
| `break_rate`, `break_um` | displacement steps | 0.8, 6 / 1.5, 12 / 1.5, 5 | P: Camino 2016 (stretch and distorted lines 0.0026 of positions) for the rate on AngioVue; A for the rest |
| white, black, levels, JPEG | display | 1.27, 0, 84, none / 1.05, 0, 256, quality 75 / 1.26, 0.045, 256, none | F: brightness of large vessels; histogram comb of ROSE-1 and UT-FSOCTA; quantisation tables of the OCTAGON files; share of zeros between vessels (AROMA) |
| `alpha0_per_ms` | flow response | none (saturated) | P: Hwang 2023 |
| slab rule | boundaries | Lavia 2019 / Li 2018 Table 1 / Zeiss (ILM + 70 %) | P; applied by the layer model |

## 3 Presets

`angiovue_3mm`, `triton_3mm`, `plex_3mm`, `angiovue_6mm`, `triton_6mm`, `plex_6mm` (`proto/presets_fitted.json`). Slabs: superficial, deep complex (after and before removal), all beds.

What changes for 6 mm (optics and law stay):

- AngioVue HD: 400 A-scans (15 um). More zeros in the pit (K_pit 1.2), grain longer in pixels (correlation 0.75), speckle CV 0.20, white 1.36. The open pictures (Edmond) have no projection removal.
- Triton: 320 A-scans (18.75 um). Six times the lines (rate 1.9, d 0.4 to 0.85), small raises in 0.8 of the B-scans, white 1.10.
- PLEX: 500 A-scans (12 um), two repeats. Background 2.3 times higher (offset 0.29, scale 0.12) and nearly white (correlation 0.4, 0.3), speckle CV 0.22, tau 1 (the gaps are no darker than the pit), kappa_r 0.9, blur 0.42 pixels (the same blur in um), white 1.56.

A second Triton software (Cardiff pictures: gain 1.5, rows equalised) was measured but has no preset. `plex_3mm_unsharp` is an experiment (section 8).

## 4 Randomisation for training data

`randomise.draw(preset, seed, amount, population)` returns the strengths of one acquisition. `amount` in [0, 1] scales probability and size of every entry, down to the median scan without motion; `randomise.NONE` (= `instrument.QUIET`) switches every artifact, noise and processing trace off; each strength can be set to 0 alone.

| entry | distribution | evidence |
|---|---|---|
| `signal` (log10 R) | normal, SD 0.10, cut at -0.35, +0.20 | Gao 2016: S from 900 to 1220; gives the spread of the background between real pictures (SD of the logarithm 0.22 to 0.30) |
| `display_gain` | log-normal, SD 0.05 | spread of V between pictures: 0.034 to 0.063 |
| `speckle` | log-normal, SD 0.10 | spread of the CV on vessels: 0.075 to 0.136 |
| `defocus_um` | rate 0.02 (healthy), 0.19 / 0.27 (clinic, 3 / 6 mm); 3 to 10 um, a sixth 10 to 20 | rates: Abu-Yaghi 2022 Table 1, AROMA grades; size assumed, bounded by the spread of thin widths (about 1 um) |
| `tilt` | rate 0.04, 0.07 / 0.37; loss 0.05 to 0.30 | same; size assumed |
| `floaters` | rate 0.04, 0.15 / 0.33 | same; shape assumed |
| `blinks` | rate 0.10; 3 to 12 B-scans | Abu-Yaghi 2022; width assumed |
| `vignette` | 6 mm only: rate 0.3, 0 to 0.2 | assumed |
| `motion` | gamma, shape 1.5, mean 1, on the rates of the preset | line counts over-dispersed: mean 0.19, variance 0.21 (OCTAGON 3 mm); 0.56, 0.91 (6 mm) |
| `tails` | normal, SD 0.11 | quartiles of the replica ratio (Edmond) |

## 5 Labels (decision 4)

`labels.labels(scene, shot)` computes every label from the network, in the geometry of the picture (displaced with the B-scans; where two merged volumes disagree, `doubling_um` says by how much), on the picture grid and on the fine grid (four times finer; suffix `_fine`).

- **Exact lumen** `lumen_<slab>`, by kind (`lumen_artery`, `_vein`, `_capillary`) and by bed (`bed_<n>`): share of the pixel inside a lumen.
- **Centre lines** `centreline_<slab>` (value: radius in um), `centreline_kind`; **calibre** `calibre`: radius of the widest lumen over the pixel.
- **What a grader would draw** `visible_<slab>`: every vessel whose ridge (noise-free signal on its centre line, after the blur) is above the visibility threshold of this scan, drawn as wide as its own noise-free cross-section at half height. The threshold is the 97.5th percentile of the static background at the edge of the avascular zone at the scan's signal strength (Gao's noise threshold), not below one grey level above black, and in a deep slab above what the removal leaves of the tails. `visible_kind_<slab>`: artery, vein or capillary.
- **Avascular zone** `zone_<slab>` (region round the fovea free of lumen through openings wider than 30 um) and `zone_visible_<slab>` (the same on the visible mask, openings 60 um).
- **Public policies** (picture grid): `policy_octa500_large`: vessels of radius 9.9 um or more (the cut of Kreitner et al.) as strokes 2.25 pixels wide joined with their visible footprint, on "all"; `policy_rose_thick` (large vessels of the superficial slab, radius 4.5 um or more, strokes 2.6 pixels), `policy_rose_thin` (one-pixel centre lines of the widest capillaries up to 10.0 mm/mm2), `policy_rose_deep` (centre lines up to 1.07 mm/mm2): stroke widths and lengths measured on the 39 ROSE-1 labels; `policy_giarratano`: every visible vessel of the superficial slab.
- **Artifacts**: `replica`, `replica_left` (tail brighter than flow and background, before and after removal), `removed_flow`, `shadow`, `white_lines`, `row_raise`, `blink`, `band_gain`, `displacement_um`, `doubling_um`, `reflectance_log10` and its parts.

## 6 Interface, cost, tests

```
scene = instrument.Scene(nodes, segments, meta, preset, layers)   # once per eye and preset
shot = instrument.render(scene, seed, strengths, slabs)           # one acquisition
shot.images[slab] (uint8), shot.linear[slab], shot.clean[slab], shot.parts
labels.labels(scene, shot, fine=True) -> dict;  randomise.draw(preset, seed, amount) -> strengths
```

Every random field has its own generator from (seed, name of the stream): the same scene, seed and strengths give the same pictures and labels (tested). A layer model gives `boundaries()`, `slab_of(depth)` and t(x, y); the stand-in uses flat boundaries (0.091, 0.200 mm) and a pit profile round the outline of the avascular zone.

Cost (one process, machine shared with other jobs):

| | 3 mm (16,000 segments in the field) | 6 mm (62,000) |
|---|---|---|
| scene, once per eye and preset | 1.0 to 1.5 s | 1.8 to 3.5 s |
| one acquisition, all slabs | 0.5 to 0.6 s | 0.6 to 1.4 s |
| all labels of it | 3.3 to 4.9 s | 4.9 to 10.2 s |
| peak memory: rendering; with labels | 0.4 GB; 0.7 GB | 0.4 to 0.7 GB; 0.7 to 1.4 GB |

Tests that should hold (`proto/channels.py`, results under `tests_against_published_numbers` in `measured.json`, sheet `sheets/channels_tests.png`):

| test | published | prototype | verdict |
|---|---|---|---|
| width between steepest points minus lumen, lumens of 14 um and more (AngioVue) | +5.7 um, SD 3.2 (Mo 2016) | +5.5 (SD 0.9) in pieces of 100 um with noise; +6.0 without | meets |
| the same below 14 um | no relation to calibre | +7 to +11 | near |
| smallest drawn width | 11 um, the smallest of 273 segments | 15 um without noise; 13 um the smallest noisy piece | misses by 2 to 4 um |
| brightness of channels 8, 12, 24, 32 um wide over 64 um, on a chip (no blur of the eye) | 0.77, 0.84, 0.93, 0.94 (Su 2016) | 0.66, 0.81, 0.92, 0.95 | 8 um near, the others meet |
| width after Otsu's threshold minus lumen (PLEX) | +4.7 um at 10 um sampling, +4.2 at 18 um (Yao 2021) | +6.9 and +12.1 in a field of channels; +11.3 in a stand-in eye | misses; the threshold follows what else is in the picture: no verdict before real networks |
| background against signal strength | linear, 2.16 per decade (Gao 2016) | the same by construction; level 0.033 (superficial) and 0.106 (all beds) of the plateau against 0.056 | slope meets; level not comparable (raw decorrelation against exported grey levels) |
| slab without vessels | | every label empty; picture is the background (AngioVue: mean grey level 6.4, 20.5, 21.3) | holds |
| field without artifacts (`QUIET`) | | picture equals the display of the noise-free signal; plateau 1.00 (0.98 Triton 6 mm) | holds, all presets |
| same seed, same picture; other seed, other picture | | | holds |

Disease needs no new step: non-perfusion is an absent or unperfused lumen (the background stays), slow flow uses the flow response of step 3 with the speed of each segment, oedema and thinning change the layer model, opacities are `floaters` and a lower `signal`. New is only a rule for which unperfused segments keep a label.

## 7 Measured: real pictures against renderings

The same analysis (`proto/analysis.py`) on both sides; renderings: 8 acquisitions per 3 mm preset (two eyes), 4 per 6 mm preset; lines: 60 and 20 randomised acquisitions. Verdict: meets = rendered median inside the quartiles of the real pictures; near = within 1.5 interquartile ranges of a quartile or a tenth of the median; misses otherwise. (net) = depends on the pattern of the network.

Cells: real median/rendered median and verdict (m meets, n near, x misses). Line rows: real/rendered with motion (rendered without motion).

| superficial slab, 3 mm | AngioVue (ROSE-1) | Triton (OCTAGON) | PLEX (AROMA) |
|---|---|---|---|
| brightness of large vessels V (grey levels) | 204/204 m | 245/244 m | 206/206 m |
| avascular zone: mean / V | 0.034/0.037 m | 0.042/0.038 m | 0.101/0.098 m |
| avascular zone: SD / V | 0.043/0.042 m | 0.053/0.050 m | 0.069/0.069 m |
| avascular zone: share of pixels at 0 | 0.285/0.285 m | 0.246/0.285 n | 0.060/0.106 n |
| avascular zone: skewness | 2.37/1.66 n | 2.49/2.21 n | 1.90/0.521 n |
| grain of the zone: autocorrelation at 1 pixel, x | 0.512/0.519 m | 0.423/0.407 m | 0.689/0.722 n |
| grain on large vessels: CV | 0.093/0.099 n | 0.067/0.074 n | 0.070/0.084 n |
| width at half height, thin vessels: 10th percentile (um) | 17.6/17.4 m | 17.2/16.7 n | 18.7/18.9 m |
| the same: median (um) | 22.1/23.2 n | 22.0/21.5 n | 23.5/24.4 n |
| edge of wide vessels, 20 to 80 % (um) | 15.2/13.4 n | 14.6/13.1 n | 15.9/14.2 n |
| brightness / V of the thinnest vessels (14 to 18 um wide) | 0.527/0.617 n | 0.489/0.560 n | 0.482/0.521 n |
| brightness / V among thin vessels: 10th percentile | 0.431/0.542 x | 0.406/0.477 x | 0.424/0.498 n |
| between vessels: mean / V (net) | 0.268/0.321 n | 0.289/0.296 m | 0.244/0.283 n |
| slope of the B-scan offset removal | -0.078/-0.052 m | 0.121/0.502 x | -0.503/-0.447 n |
| row means: spread / mean (net) | 0.040/0.073 x | 0.053/0.065 n | 0.013/0.036 x |
| bright rows per picture, with motion (without) | 0.000/0.000 (0.000) | 0.194/0.183 (0.000) | 0.000/0.000 (0.000) |
| rows stepping up by more than 20 grey levels, per picture | 0.000/0.550 (0.583) | 1.72/1.73 (0.217) | 0.000/0.000 (0.000) |

| deeper slabs, 3 mm | AngioVue | Triton | PLEX |
|---|---|---|---|
| deep: avascular zone, mean (grey levels) | 22.0/21.6 m | 24.1/23.1 m | 12.3/12.1 m |
| deep: share of pixels at 0 in the zone | 0.026/0.030 m | 0.001/0.006 x | 0.159/0.191 n |
| deep: brightest structures V (grey levels) (net) | 180/144 x | 196/149 x | 103/139 x |
| deep after removal: replica contrast (on - beside) / beside | -0.053/0.028 m | 0.065/0.099 m | -0.026/-0.086 n |
| deep after removal: grey level on large superficial vessels / their V | 0.323/0.421 n | 0.379/0.355 m | 0.141/0.324 x |
| deep after removal: Pearson with the superficial slab (net) | 0.179/0.084 m | 0.298/0.123 x | -0.008/0.016 n |
| all beds: avascular zone, mean / V | 0.102/0.104 m | - | 0.122/0.113 m |

| superficial slab, 6 mm | AngioVue HD (Edmond) | Triton (OCTAGON) | PLEX (AROMA) |
|---|---|---|---|
| V (grey levels) | 201/203 m | 240/240 m | 176/176 m |
| avascular zone: mean / V | 0.029/0.030 m | 0.043/0.046 m | 0.238/0.238 m |
| avascular zone: share at 0 | 0.418/0.420 m | 0.234/0.256 m | 0.021/0.027 m |
| grain of the zone, 1 pixel, x | 0.490/0.621 n | 0.340/0.343 m | 0.188/0.093 n |
| grain on large vessels: CV | 0.089/0.118 x | 0.068/0.081 n | 0.131/0.162 x |
| thin vessels: width at half height (um) | 27.3/26.6 n | 27.8/28.2 n | 23.3/22.5 n |
| edge of wide vessels (um) | 18.1/16.2 n | 19.0/18.9 m | 19.7/13.6 x |
| deep without removal: replica / V of the vessel | 0.610/0.564 m | - | - |
| deep after removal: replica contrast | - | -0.065/0.003 m | 0.135/-0.241 x |

Quantities that do not depend on the network, superficial slab (meets, near, misses): AngioVue 3 mm 15, 10, 2; Triton 3 mm 13, 10, 4; PLEX 3 mm 12, 15, 0; AngioVue 6 mm 8, 16, 2; Triton 6 mm 14, 11, 1; PLEX 6 mm 12, 11, 4. All slabs: 40, 28, 6; 19, 15, 6; 24, 30, 7; 15, 22, 2; 22, 14, 3; 25, 23, 13. Every row, with quartiles, is in `measured.json`.

Triton 6 mm lines: bright rows per picture 0.56 real, 0.55 rendered; rows stepping up by more than 60 grey levels 0.64 and 0.65.

What the sheets show and the table does not: rendered capillaries are smoother and more regular than real ones; rendered deep slabs are a clean mesh where real ones are harsh and speckled; real PLEX pictures have a dark rim beside large vessels; real AngioVue deep slabs show the seams of the merged volumes.

## 8 What rests on measurement, what is assumed, what is weak

Assumed, with the measurement that would judge each:

- Beam of 8.6 um on Triton and PLEX, B = 0.32 on PLEX: widths of vessels of known lumen (adaptive optics) on these devices.
- Blur placed wholly after the law: the edge of wide vessels together with Mo's test.
- Saturated flow response: repeat scans at two interscan times.
- Tail weight 0.61 on Triton and PLEX; shadow 0.3: deep slabs of these devices exported without removal; grey level of deep capillaries under large vessels against beside them.
- Break size, blink width, sizes of defocus, tilt, vignette and floaters: shift between neighbouring B-scans by cross-correlation; graded scans (AROMA) grade by grade.
- One display scale for all slabs: a white line or a replica measured in two slabs of one scan.

Weaknesses:

- Deep slabs. Background and replicas fit, the vessels do not: the brightest structures are dimmer than real (144 against 180 on AngioVue, 149 against 196 on Triton) and the texture is smoother. On PLEX the rendered deep slab is twice as bright between vessels as the real one (0.32 against 0.14 of V): the device's removal dims the whole slab, the `resolved` rule does not. Under the largest vessels of 6 mm fields rendered deep slabs keep dark traces (PLEX: contrast -0.24 against +0.14).
- Edges of wide vessels are 1.5 to 1.9 um too sharp at 3 mm (6 um on PLEX 6 mm), thin vessels about 1 um too wide on AngioVue and PLEX, the thinnest vessels 0.04 to 0.09 V too bright, and thin vessels are more alike in brightness than real ones (10th percentile of their brightness 0.54 V against 0.43 on AngioVue).
- The smallest drawn width (15 um) is above Mo's 11 um; the 8 um channel of Su is 14 % too dim.
- PLEX: tau and q only reproduce that the gaps between capillaries are darker than the pit; why is not known. A local background subtraction (I - 0.5 Gaussian(4 pixels) * I; `plex_3mm_unsharp`) gives the black gaps, the dark rim beside large vessels seen in real pictures and the median grey level without tau, but makes thin vessels brighter against large ones and edges sharper; it is not in the preset. Real PLEX vessels also differ more in brightness than rendered ones. PLEX 6 mm has the most misses (13).
- The skewness of the background is too low (1.7 against 2.4 on AngioVue, 0.5 against 1.9 on PLEX).
- Not modelled: quilting of merged AngioVue volumes (visible in real deep slabs), stretch within a B-scan, segmentation errors, beading of capillaries, the angle of a vessel to the beam, pulsation, software versions other than the measured ones.
- The grader label is a rule, not checked against graders; `policy_rose_deep` picks the widest deep segments, which on the stand-in are scattered pieces.

What cannot be judged until better networks exist: everything marked (net): the grey levels of the whole picture and between vessels, the correlation of deep with superficial slabs, brightness of deep vessels, brightness against apparent width between 18 and 32 um, row and column statistics (the meshes of the stand-in lie in rows: its floor of row steps is above the real AngioVue count), Yao's threshold widths, the outline of the avascular zone on the picture, and the lengths and area shares of every label.
