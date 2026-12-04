
### C. What vessels look like

#### C1. Apparent width against the true lumen

| Comparison | Vessels | True (reference) | On OCTA | Difference | Source |
|---|---|---|---|---|---|
| AngioVue 3x3 mm (9.9 um sampling), superficial + deep superimposed, against adaptive-optics SLO fluorescein angiography; edges at the extrema of the derivative of the mean cross-section | 273 matched segments, capillaries at the FAZ margin to arterioles and venules within 3 deg, 15 subjects (4 healthy, 11 with vascular disease) | 14.2 +/- 6.3 um (3.6-38.7) | 19.9 +/- 5.9 um (11-42) | +5.7 +/- 3.2 um, "no association between the mean lumen diameters and the raw differences" | [Mo2016] FT |
| PLEX Elite 9000 3x3 mm (10 um sampling), superficial slab, Otsu-binarised, against an adaptive-optics flood camera (lumen) | 240 arteriole and venule sites, 27 healthy eyes | 50.5 +/- 15.6 um | 55.2 +/- 16.3 um | +4.7 um (95 % CI 4.0-5.4); the same for arteries, veins, vessels below and above 45 um | [Yao2021] FT |
| PLEX Elite 9000 9x9 mm (18 um sampling), same eyes | same sites | 50.5 um | 54.7 +/- 14.3 um | +4.2 um (3.5-4.9); below 45 um +6.1, above 45 um +2.7 | [Yao2021] FT |
| Custom OCTA on perfused donor eyes against confocal histology of the same region | capillaries, 23 matched image pairs of 4 eyes | 8.2 +/- 2.4 um | 10.2 +/- 2.4 um | +2.0 um; area density on OCTA 40.2 +/- 10.1 % against 52.1 +/- 9.3 % in histology | [An2018] ABS |
| Mean width over a whole binarised OMAG en face image (vessel pixels / skeleton pixels) | all vessels of a 6.7 mm montage, 5 normal eyes | - | "vessel diameter index" 24.1 +/- 0.6 um | - | [Chu2016] FT-W |

Reading: the widening is additive, about 4 to 6 um for sampling of 10 um, and there is a floor: no vessel was measured
narrower than 11 um on a 3x3 mm AngioVue image. Mechanism given by the sources: the beam is finite and the flow signal
saturates at low speed, so signal is detected "even if the beam is not centered on the vessel ... a convolution function
which will affect the diameter, proportionately, for smaller vessels more than larger ones" [Spaide2015]; "lower
sampling and image resolution (diffraction) and/or low-pass filtering within or after the SSADA algorithm" [Mo2016];
defocus "also broadens vessel width" [Hormel2021]. Two close capillaries or a capillary loop can appear as one vessel or
as a blob [Mo2016]. Speckle-variance OCT against histology of other eyes found no difference in mean capillary diameter
except in the ganglion cell layer network, and higher density on OCT [Tan2015 ABS]; the numbers are in a full text that
refused the request.

#### C2. Brightness against calibre

- Phantom, AngioVue: at saturation an 8 um channel reaches 0.278 and a 64 um channel 0.362, i.e. 77 %; below saturation
  the value also falls with speed (A2) [Su2016].
- In vivo: "the larger and smaller vessels which have different flows, exhibit equivalent brightness" [Spaide2015
  Fig. 20]; "The retinal arteries and veins had similar pixel intensity" [An2018 ABS, donor eyes]; sum projection
  (Spectralis) makes brightness follow "the vessel lumen within the ... slab", so large vessels saturate first as the
  contrast is raised [RocholzTutorial2018]; with maximum projection the value does not grow with the depth extent of the
  vessel.
- Arteries against veins: no brightness difference is reported; in donor eyes the vein was wider than its paired artery
  [An2018].

#### C3. Dark centre or halo of large vessels

- No source that I opened reports a dark centre of retinal vessels in clinical en face images. What is documented:
  (i) ANIMAL: the hourglass pattern in cross-sections of large lumens [Bernucci2018]; (ii) with short inter-A-scan
  intervals only the centre of a large vessel shows flow (parabolic profile) [Richter2020]; (iii) the lumen of large,
  fast CHOROIDAL vessels is dark because the structural signal there is below the mask threshold (fringe washout)
  [Spaide2018 Sec. 4.7; Cole2017]; (iv) under large retinal vessels the reflectance is low [Gao2016], so deeper slabs
  show either a bright replica (no removal) or a dark shadow ("negative projection", after removal) of the vessel
  [Munk2017; ZhangM2016].
- Capillary-free zone along arteries: belongs to anatomy; not treated here.

#### C4. Intermittence and beading of the capillary signal

- Vessels on OCTA "look more heterogeneous, do not have a smooth appearance", "heterogeneous, beaded appearance";
  proposed causes: pulsatile flow, pericytes, uneven spacing of cells, eye movement between B-scans [Mo2016].
- Some capillary segments visible with fluorescein are absent on OCTA; segments missing on OCTA are longer than those
  missing on the fluorescein image [Mo2016]. Cells "pause intermittently" in capillaries (Flower, cited there).
- One AngioVue frame has about 1.47 times the skeleton end points of the average of five frames (32 % fewer after
  averaging), and vessels 14 % shorter [Schmidt2019]: a measure of how fragmented a single acquisition is.
- Connectivity (connected skeleton pixels / all skeleton pixels after a fixed threshold): 0.82 +/- 0.07 for SSADA with
  N = 8 [Jia2012].

#### C5. The edge of the avascular zone

- FAZ area on AngioVue (full thickness) against adaptive-optics fluorescein angiography: 0.384 against 0.378 mm2,
  difference 1.8 +/- 1.2 %; perimeter and acircularity not different (3.5 against 3.6 mm; 1.64 against 1.67) [Mo2016,
  mixed healthy and diseased]. So the outline is reproduced although single bordering capillaries can drop out.
- One frame against five averaged frames: automatic FAZ area error 9.9 +/- 12.0 % against 2.0 +/- 2.0 % [Schmidt2019].
  Manual tracing gives 0.240 mm2 where the device tools give 0.216-0.218 mm2 on the same scans [Linderman2017 ABS].
- Coarser sampling rounds the outline: acircularity 1.23 / 1.19 / 1.17 at 3 / 6 / 8 mm on the same eyes, area unchanged
  [Kraker2020]. At low signal strength the device's FAZ shrinks or fails (0.082 mm2 at signal strength 7 against 0.250
  at 10) [Lim2018].
- Inside the FAZ there are isolated noise pixels [Jia2012] and, in some healthy eyes, "central specular dots"
  [Munk2017]; [Gao2016] removed the "hyperreflective foveal reflex" from the FAZ before measuring noise.

#### C6. Differences between slabs

- Without projection removal every deeper slab carries a copy of the superficial vessels (pattern correlation above 0.44)
  and no separate density peaks in depth; with projection-resolved processing three peaks appear in all 13 healthy eyes
  [ZhangM2016]. With slab subtraction the deep slab shows dark vessel shadows and broken capillaries.
- The default "superficial" slab of Cirrus, Avanti and Triton includes the deep plexus in the central macula
  [SpaideCurcio2017 ABS]; the deep-slab FAZ is therefore larger and convention-dependent (0.35-0.61 mm2 against
  0.27-0.29 mm2, section E).
- Maximum against mean projection of the same volume: Otsu vessel density 0.46 against 0.36 (superficial), 0.51 against
  0.45 (intermediate), 0.46 against 0.42 (deep) [Hormel2018].
- At full axial resolution (Spectralis) the intermediate plexus and the deep plexus look different: vortex-like lobules
  around a central point only in the deep plexus [Hirano2018 FT].

### D. Artifacts in healthy eyes

Prevalence studies opened (the first four include healthy eyes):

| Study | Eyes and device | Any artifact | Motion | Blink | Defocus | Shadow | Segmentation | Other |
|---|---|---|---|---|---|---|---|---|
| [AbuYaghi2022] FT | 181 HEALTHY eyes, age 50.5 +/- 10.9; Triton 4.5 mm | 46.4 % | 16.0 % | 9.9 % | 2.2 % | 3.9 % | 1.1 % | Z offset 4.4 %, tilt 3.9 %, refractive shift 2.8 %, projection 1.7 %, decentration 0.6 % |
| [Kamalipour2021] FT, "severe" only (> 10 % of B-scans; > 5 % for blink and Z offset) | 5263 images of 368 healthy, suspect and glaucoma subjects; AngioVue; QS >= 4 | 23.4 % (healthy eyes: 16.4 % of images poor) | 10.6 % overall; 20.8 % on 3x3 mm, 10.5-11.2 % on 6x6 mm; healthy eyes 5.5 % | 1.2 % | 9.6 % | 5.4 % | 7.6 % corrected + 5.4 % not | decentration 4.1 %, Z offset 1.4 %; QS < 4 in 13.7 % |
| [Mihailovic2019] ABS | 25 HEALTHY eyes x 2 scans, tracked; AngioVue 3x3 mm and Spectralis 10 deg | - | quilting or banding 20 % (Optovue), 6 % (Spectralis); stretching 4 % and 6 %; vessel doubling 2 % and displacement 2 % (Optovue only) | blink lines 6 % (Spectralis only) | - | - | - | motion artifact score 1.32 +/- 0.55 and 1.70 +/- 0.79 (1 = none, 4 = severe) |
| [Lauermann2018] ABS | 57 HEALTHY controls, 51 +/- 22 y; AngioVue 3x3 mm, tracked | - | motion artifact score 1.45 +/- 0.8 | - | - | - | 0 % | - |
| [Li2018] FT | 27 HEALTHY young eyes; five devices | - | lines per 3x3 mm scan: AngioVue 0.78 +/- 1.09, Spectralis 1.04 +/- 1.13, Nidek 1.56 +/- 1.99, Triton 1.93 +/- 2.32, AngioPlex 4.93 +/- 4.05; per 6x6 mm: 0.33, -, 7.89, 2.67, 5.74 | - | - | - | - | line = correlation with the neighbouring line below 0.4 |
| [Say2017] ABS | 65 untreated FELLOW eyes of melanoma patients (and 65 irradiated eyes) | 54 % (92 %) | 26 % of all 130 | broad blink lines 37 % of all | loss of focus 31 % (78 %) | - | - | specular dot 25 %, edge duplication 8 % of all |
| [Holmen2020] FT-W | 406 images of eyes with DIABETIC RETINOPATHY; Cirrus and AngioVue | 97.3 %; severe 53.5 % | 93.1 %; severe 16.0 % (3 mm 23.2 %, 6 mm 9.9 %) | < 1 % | 74.9 %; severe 20.9 % | 62.3 %; severe 26.9 % | 24.6 % | tilt 50.5 %, Z offset 43.8 %, refraction shift 31.8 %, decentration 21.4 % |
| [Enders2019] FT | 75 eyes (6 healthy), 66 +/- 16 y; Cirrus 8x8 mm | 100 % (projection) | 49 % | present, not counted | - | - | 55 % | out-of-window 9 %; no vessel doubling, no stretch |
| [GhasemiFalavarjani2017] ABS | 57 eyes (12 normal); Triton | 89.4 % | 49.1 % | 8.8 % | - | - | 61.4 % | banding 89.4 %, unmasking 15.8 %, vessel doubling 1.7 % |

Each artifact, with mechanism, look and what is known of its strength:

1. Projection artifacts (decorrelation tails). Mechanism: light that has crossed flowing blood fluctuates and makes
   static reflectors below it decorrelate [Spaide2015]; forward multiple scattering [Hormel2021]. Present in every eye
   in every slab below a vessel [Enders2019; Spaide2018]. Strength follows the reflectance of the layer below: weak in
   the inner and outer nuclear layers, strong in the plexiform layers, at IS/OS and at the pigment epithelium; always
   weaker than the in situ signal once divided by reflectance, no ratio published [ZhangM2016]. About 45 % of the light
   reaching the perifoveal outer retina, and about 70 % around the disc, has crossed a vessel (Snodderly, SEC in
   [Spaide2015]). After slab subtraction: dark copies of the superficial vessels, deep capillaries "severely
   fragmented", pattern correlation -0.2 to -0.3; after projection-resolved processing residual correlation within 0.1
   of zero and residual specks at the pigment epithelium [ZhangM2016]. Lower image quality makes projection artifacts
   more frequent on the Triton [AlSheikh2017 ABS]. Longer wavelength is said to project less [AbuYaghi2022, opinion].
2. Eye motion. (a) White line: a microsaccade during the repeats of one or a few adjacent B-scan positions decorrelates
   the whole line ("thin horizontal or vertical white lines"); on a tracked device the lines are re-acquired when the
   motion exceeds a threshold (60 um on the AngioVue tracker), so only small or fast events leave lines. (b)
   Displacement or shear: the retina is shifted from one group of B-scans to the next, vessels are broken and offset at
   a line. (c) On Optovue the x-fast and y-fast volumes are registered and averaged: gaps of one volume are filled from
   the other, which leaves a criss-cross "quilting" pattern, vessel doubling where registration fails, and stretching
   near the borders [Spaide2015; Camino2016]. (d) Banding: adjacent stripes of different brightness (tracking restarts,
   refocus, tear film) [Enders2019; GhasemiFalavarjani2017]. (e) Axial bulk motion (pulse, breathing) raises the
   decorrelation of a whole B-scan slightly; removed by median subtraction. Rates: table above; "Microsaccades occur
   every few seconds" [Hormel2021]; on the AngioVue, tracking alone lowers bright-line prevalence by 42 %, registration
   alone lowers all line artifacts by 65 %, both by 76 %, and 55 % of healthy 3x3 mm angiograms are then free of line
   artifacts, 70 % free of residual lines, 95 % free of distorted lines [Camino2016]. Motion artifacts did not change
   the device's density values [AbuYaghi2022].
3. Blink. "Total loss of reflectance intensity in an area of adjacent B-scans ... horizontal or vertical black lines"
   [Kamalipour2021]; one of both volumes on Optovue, so the band is half-dark or filled from the other volume. Broad
   lines were defined as more than 5 pixels wide and more than 4 lines [Say2017]. Trackers pause during a blink.
4. Defocus. Lower reflectance in all B-scans and loss of small-vessel detail over the whole image; vessel density is
   almost unchanged up to 1 D and drops steeply beyond 2 D; per unit of lost signal strength defocus costs about as much
   density as an absorbing filter (0.44 against 0.51 % per SSI unit) [Yu2019]; vessels broaden [Hormel2021].
5. Vignetting, tilt and Z offset. Tilt: "only one-half of the cross-sectional OCT scan being in focus", one side of the
   en face image dimmer; Z offset: the retina leaves the depth window at the border of the scan, a dark edge region;
   both much more frequent on 6 mm than on 3 mm scans (tilt severe 10.9 % against 0.5 % in diabetic eyes) [Holmen2020].
6. Shadows. Floaters, corneal opacities and vessels above absorb or aberrate the beam: "dark isolated areas", flow not
   shown; they "can appear similar to real capillary dropout" [Kamalipour2021; Spaide2018; Hormel2021]. The commonest
   severe artifact on the Zeiss device in [Holmen2020] (25.7 %).
7. Slab boundary errors. In healthy eyes segmentation was accurate in 100 % [Lauermann2018] or wrong in 1.1 %
   [AbuYaghi2022]; the IPL boundary fails most often in disease. Apart from failures, the default boundaries are
   offsets, so the superficial slab takes in deep vessels at the fovea [SpaideCurcio2017].
8. Signal strength differences. Between people: SSI falls 0.35 units per year of age [Yu2019]; SSI 63.7 +/- 9.2 in a
   mixed cohort, 73.0 +/- 7.8 in healthy volunteers [Lauermann2018; Mihailovic2019]. Within an image: regional dimming
   of reflectance and flow together [Gao2016 Fig. 1, 3]. Between repeated scans of an eye: density changes by 0.38 % per
   SSI unit [Yu2019]; "10 % variation within clinically acceptable scans" [Hormel2021]; a retake of a poor image changed
   global density by 8 % on average [Kamalipour2021].
9. Stripe and fixed-pattern noise. A horizontal line from the swept laser in a research system [Jia2012]; "banding" in
   89 % of Triton scans of a mostly diseased series [GhasemiFalavarjani2017]. No quantitative description found.
10. Masking artifacts. Black where the structural signal is below the device threshold; noise ("snow") where it is just
   above [Cole2017; Spaide2018].
11. Specular dots at the foveal centre in healthy eyes [Munk2017; Say2017: 25 % of eyes].

### E. Reference values of image measures in healthy adults

All of these are device measures. The first column says what was measured and how; values of different rows are not
comparable.

| Device, pattern, slab | Measure and method | Value (mean +/- SD) | n, age | Source |
|---|---|---|---|---|
| AngioVue 3x3 mm, superficial (2016 software) | device vascular density, area % | 52.58 +/- 3.22 | 135 eyes, 48 +/- 18 y | [Coscas2016] ABS |
| same, deep (with projections) | same | 57.87 +/- 2.82 | same | [Coscas2016] ABS |
| AngioVue 3x3 mm, parafovea | own threshold, area % | superficial 46 +/- 2.2; deep 52 +/- 2.4; fovea 32 +/- 3.2 and 27 +/- 5.2 | 163 eyes | [Shahlaee2016] ABS |
| AngioVue, whole macula | area % | superficial 47.3; deep 55.1 | 1631 adults, mean 49.8 y | [You2019] ABS |
| AngioVue 3x3 mm, 5 averaged frames, custom slab | area % (custom script, whole image) | 49.0 +/- 1.15 (6 mm HD 49.3 +/- 0.72; 8 mm 42.8 +/- 1.53) | 15 eyes | [Kraker2020] FT |
| AngioVue 3x3 mm, projection-resolved, maximum projection | Otsu, area fraction | SVC 0.46 +/- 0.05; ICP 0.51 +/- 0.09; DCP 0.46 +/- 0.06 | healthy scans (46 scans of 10 subjects; my extract does not say whether Table 2 pools the diabetic scans) | [Hormel2018] FT-W |
| AngioVue 3x3 mm | skeleton length density | SCP 13.43 +/- 1.76 mm^-1; DCP 18.81 +/- 1.80 | 113 eyes, 48 +/- 20 y | [Iafe2016] ABS |
| AngioVue 6x6 mm, same eyes | same | SCP 5.91 +/- 1.31 mm^-1; DCP 10.45 +/- 1.26 | same | [Iafe2016] ABS |
| AngioVue 3x3 mm with projection removal | skeleton length density | SCP 15.48 +/- 2.04; ICP 15.28 +/- 1.82; DCP 16.33 +/- 2.32 mm^-1 | 152 eyes, 42 +/- 25 y | [Garrity2017] ABS |
| AngioVue research protocol (216x216, N = 5), whole retina, parafoveal annulus | flow index = mean decorrelation; area fraction above 0.08 | 0.099 +/- 0.013; 0.891 +/- 0.073 | 76 eyes, 36 +/- 11 y | [YuJ2015] FT-W |
| Solix 6.4 mm (512x512) | device density, area % | SVC whole image 47.5 +/- 1.8; DVC 51.8 +/- 1.7; centre 1 mm 29.7 +/- 5.4 and 33.0 +/- 6.0; 3-6 mm ring nasal 50.9, temporal 44.0; FD-300 48.4 +/- 4.6 | 30 normal subjects (269 scans) | [FDA2022] FT |
| Cirrus AngioPlex 3x3 mm (245x245, N = 4), superficial | device perfusion density (area fraction); device vessel density (skeleton, mm^-1) | 0.419 +/- 0.007; 22.5 +/- 0.7 | 50 eyes, 64 +/- 7 y | [Durbin2017] FT-W |
| same, deep after tail removal | same | 0.337 +/- 0.034; 17.7 +/- 1.9 | same | [Durbin2017] FT-W |
| Cirrus AngioPlex 6x6 mm (350x350, N = 2), superficial, signal strength 10 (9; 8; 7) | same device measures | 0.410 +/- 0.028 (0.384; 0.343; 0.296); 17.17 +/- 1.12 mm^-1 (16.18; 14.56; 12.71); outer ring nasal 19.6, temporal 14.8 | 65 (125; 162; 94) eyes, 26-27 y | [Lim2018] FT |
| Cirrus prototype, 6.7 mm montage of 2.4 mm cubes, OMAG | area fraction; skeleton fraction; width | 0.505 +/- 0.010; 0.143 +/- 0.004; 24.1 +/- 0.6 um | 5 eyes | [Chu2016] FT-W |
| PLEX Elite 9000 6x6 mm, superficial; seven threshold rules on the same images | area % | 35.1 +/- 0.7 (multilevel), 38.8 +/- 2.2 (Otsu), 41.1 +/- 2.2 (default), 45.9 +/- 0.8 (mean), 46.2 +/- 3.0 (adaptive), 47.5 +/- 4.9 (fixed), 51.6 +/- 1.9 (manual); deep 31.7-46.4 | 44 eyes, 48 +/- 18 y | [Rabiolo2018] FT |
| Triton 4.5 mm, superficial, artifact-free scans | device density, area % | centre 16.6 +/- 4.4; superior 49.1 +/- 3.5; nasal 46.5 +/- 4.6; inferior 48.8 +/- 4.3; temporal 45.9 +/- 5.2 | 97 eyes | [AbuYaghi2022] FT |
| Canon HS100 6x6 mm, superficial, 3 mm disc | local Otsu, area % | 40.0 +/- 1.8 | 30 eyes | [Pappelis2019] FT |
| Four devices, 3x3 mm, superficial, same eyes | AngioTool, area % | Zeiss 48.7 +/- 4, Optovue 47.9 +/- 3, Topcon 48.3 +/- 2, Heidelberg prototype 46.5 +/- 4; correlation between devices -0.16 to 0.35 | 19 eyes, 35 +/- 8 y | [Munk2017] FT |

Foveal avascular zone area (mm2), healthy: superficial or whole-retina slab 0.266 +/- 0.097 (range 0.071-0.527; n = 70)
[Samara2015 ABS]; 0.28 +/- 0.10 [Coscas2016]; 0.289 +/- 0.108 [Iafe2016]; 0.270 +/- 0.101 [Garrity2017]; 0.240 +/- 0.097
manual, 0.216-0.218 device (n = 116) [Linderman2017 ABS]; 0.316 +/- 0.08 (n = 15) and 0.275-0.281 +/- 0.087 (n = 18, range
0.152-0.501) [Kraker2020]; 0.23 +/- 0.089 (Solix) [FDA2022]; 0.25 +/- 0.10 (range 0.04-0.49; Cirrus, 64 y) [Durbin2017];
0.250 +/- 0.097 at signal strength 10 [Lim2018]; 0.266-0.286 [Magrath2017 ABS]. Deep slab: 0.37 +/- 0.12 [Coscas2016],
0.495 +/- 0.227 [Samara2015], 0.614 +/- 0.200 [Iafe2016], 0.35-0.40 [Magrath2017]. Capillary-free zone of the whole
retina in a 216x216 research scan: 0.474 +/- 0.172 (0.128-0.976), women 0.52, men 0.42 [YuJ2015]. Shape: perimeter
2.05 +/- 0.53 mm, circularity 4 pi A / P^2 = 0.82 +/- 0.06 [Durbin2017]; 2.08 mm and 0.69 [Lim2018]; perimeter 1.8 +/- 0.38
mm [FDA2022]; acircularity (perimeter / perimeter of the equal-area circle) 1.19-1.23 [Kraker2020]. Age: +0.0014 to
+0.0015 mm2 per year [Iafe2016; Garrity2017]; no age effect in [Samara2015]. Axial length not corrected: errors up to
25 % [Linderman2017] or 51 % [Sampson2022, SEC].

Fractal dimension, flow index, vessel diameter index: definitions in [Kim2016; Chu2016; Sampson2022]; values in healthy
eyes that I could open: vessel diameter index 24.1 +/- 0.6 um [Chu2016]; flow index 0.099 +/- 0.013 [YuJ2015]; Canon
"normalized flux index" 151 +/- 7 of 255 [Pappelis2019]. No fractal dimension of healthy eyes could be opened
(section 3).

Repeatability: Cirrus, three scans, healthy: coefficient of variation 2.6-3.3 % for length and perfusion density
[Lei2017]; AngioVue superficial density, fixed threshold: within-visit CV 4.4 % (1.8 % with a reflectance-adjusted
threshold), between-subject CV 8.5 % (4.8 %) [Gao2016]; Solix: repeatability SD 1.2 points on 47.5 % (SVC), 1.0 on 51.8 %
(DVC), FAZ area repeatability SD 0.01 mm2 [FDA2022]; Canon: coefficient of repeatability 2.7 points [Pappelis2019];
OMAG metrics CoV 1-2 % [Chu2016]; flow index ICC 0.925 [YuJ2015]; Triton density ICC 0.8 superficial, 0.6 deep
[AlSheikh2017].

How much devices differ on the same eyes: the means of an external area-density measure agree (46.5-48.7 %) but the
ranking of eyes does not (r = -0.16 to 0.35) [Munk2017]; device software gives 53.6 % / 59.3 % where an external method
gives 48.1 % / 47.7 % on the same Avanti images [Magrath2017]; seven devices: "not interchangeable" [Corvi2018 ABS];
vessel "visibility" (normalised skeleton length) differs two-fold, 0.054 (AngioPlex) to 0.111 (AngioVue) [Li2018]; the
FAZ does not differ between AngioPlex and AngioVue [Kraker2020]. The same device at another sampling density is another
instrument: skeleton density 13.4 against 5.9 mm^-1 at 3 against 6 mm [Iafe2016]; Cirrus 22.5 against 17.2 mm^-1
[Durbin2017; Lim2018]; mean intercapillary area 2003 / 2612 / 7820 um2 and end points 1872 / 1535 / 484 at 3 / 6 HD / 8
mm on the same eyes [Kraker2020].

Signal strength and averaging: see A3 and A6.
