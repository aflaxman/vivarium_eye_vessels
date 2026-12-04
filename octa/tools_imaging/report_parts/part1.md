# How an OCTA instrument turns flow into an en face image

Research report, topic "imaging". Status: complete (2 December 2026). 65 sources, 44 read in full text, 21 as abstracts.
Based on articles retrieved from PubMed and PubMed Central, on two manufacturer documents and on one FDA summary; every
source is listed with its DOI in `imaging.sources.json`, every search in `imaging.searches.json`.

How to read this file
- Short keys such as [Su2016] refer to the appendix "Working notes", where each source has its own block with the
  population, the method and the place in the source of every number, and to `imaging.sources.json`.
- FT = full text read in this session. FT-W = full text read through WebFetch extracts of the PubMed Central page (the
  publisher forbids the XML download; figures and, for five long pages, the last part of the page were not read; this is
  said in the block of the source). ABS = abstract only. SEC = a value quoted from a review or another paper, not from the
  primary. ANIMAL marks animal data. "Derived" marks arithmetic of mine on quoted numbers.
- OCTA "vessel density", "perfusion density", "flow index" and the like are properties of a device's image after blur,
  projection and thresholding. They are kept apart from anatomical quantities (lumen diameter, vessel length per area,
  intercapillary distance) throughout, and section 2 says for each target which of the two it is.
- Section 4 lists what I remember but could not open. Nothing from it is used elsewhere.

## 0. Headline

A clinical OCTA image is close to a binary map of "red cells moved here between two to seven B-scans taken 3 to 7 ms
apart", blurred by a beam of 9 to 20 um, sampled every 6 to 26 um, projected over a slab (maximum on Optovue, Zeiss and
Canon, sum or mean on Heidelberg) and then thresholded and contrast-stretched by proprietary software. Consequences that
were measured: a perfused vessel is drawn about 5 um wider than its lumen at every calibre and never narrower than about
11 um; a small vessel is almost as bright as a large one; static tissue has a small non-zero value that rises with signal
strength; superficial vessels reappear in every deeper slab. "Vessel density" of the same healthy eyes ranges from 35 %
to 52 % with the threshold rule, changes by 0.4 to 0.5 points per unit of signal strength and halves (as length density)
between a 3 mm and a 6 mm scan. The FAZ outline and the additive widening are the robust targets; density is a target
only for a named device, pattern, slab and method.

## 1. Answers to the questions

### A. Signal

#### A1. What each family of algorithm computes

| Family (device) | What is computed per voxel | Repeats N, interscan time | Value and its meaning | Source |
|---|---|---|---|---|
| Split-spectrum amplitude decorrelation, SSADA (Optovue AngioVue, Solix) | D = 1 - mean over the N-1 pairs and the M spectral bands of A_n A_n+1 / (0.5 A_n^2 + 0.5 A_n+1^2), A = OCT amplitude. Original: M = 4, N = 8 (research swept source). Commercial RTVue-XR: M = 11 bands of 12.4 nm, which lowers the axial resolution of the angiogram to about 18 um and makes the voxel about isotropic | Commercial: N = 2, about 5 ms apart (304 A-scans at 70 kHz plus fly-back), two orthogonal volumes merged | 0 to 1. Static tissue 0.030-0.036; saturated flow 0.28-0.37 (phantom). Voxels with reflectance below noise mean + 2 SD are set to 0 | [Jia2012] FT Eq. 4-6, Sec. 4.1; [Gao2015] FT; [Su2016] FT-W Sec. 2.4, 3.1 |
| Optical microangiography, complex OMAG (Zeiss AngioPlex, PLEX Elite) | Magnitude of the complex difference of repeated B-scans, mean over pairs of abs(C_i+1 - C_i); uses amplitude and phase; not normalised, so it scales with OCT amplitude | Cirrus: N = 4 for 3x3 mm, N = 2 for 6x6 mm; prototype 245 A-scans per B-scan at 270 B-scans/s = 3.7 ms | Arbitrary units. Model: unsaturated, the value follows flux; saturated, it follows the number of scatterers in the voxel | [ZhangA2015] FT-W Eq. 10-11, Sec. 3; [ChoiWJ2016] FT-W Eq. 2, 9; [Li2018] FT Table 1; [Rosenfeld2016] ABS |
| Full-spectrum probabilistic (Heidelberg Spectralis OCTA) | Probability that the time series of a voxel follows the distribution of perfused vessels and not that of static tissue; full spectrum, no spatial filtering | N = 4 to 7 (7 in [Li2018]) | 0 to 1, "almost binary, high-contrast"; noisier than filtered devices | [RocholzTutorial2018] FT; [Rocholz2019] FT Sec. 6.2.1 |
| OCTA ratio analysis, OCTARA (Topcon Triton) | "an intensity ratio analysis ... not based on amplitude decorrelation", full spectrum, so the axial resolution is kept. The formula is in a chapter I could not open | N = 4 | Arbitrary units | [Munk2017] FT Methods; [Stanga2016] ABS; [Li2018] FT Table 1 |
| Complex difference (Nidek AngioScan) | Named only | N = 2, 4 or 8 | - | [Li2018] FT Table 1 |
| Speckle variance | Variance of the amplitude (intensity) over the N repeats | Research: N = 5 at 4 ms | Arbitrary units; grainiest of the three in the comparison | [Gorczynska2016] FT-W Eq. 4; [ZhangA2015] Eq. 12 |
| Phase variance | Variance of the phase differences between consecutive B-scans after subtraction of the bulk-motion phase (histogram method) | Research: N = 5 at 4 ms | Highest contrast-to-noise in the comparison; needs phase-stable acquisition, not used commercially | [Gorczynska2016] FT-W Eq. 8; [Sampson2022] FT |

Comparisons on the same data, healthy eyes: contrast-to-noise ratio 0.77 (speckle variance), 1.01 (amplitude
decorrelation), 1.05 (SSADA), 1.34 (phase variance) for one volume of N = 5; 1.19, 1.41, 1.43, 1.94 after averaging four
volumes; "All methods provide similar images of the retinal vasculature" [Gorczynska2016, Tables 5-6, one subject]. On a
Cirrus prototype (N = 4, 3.7 ms): en face contrast OMAG 3.36, speckle variance 2.79, SSADA 2.73, correlation mapping
2.39, phase variance 2.20 [ZhangA2015, one healthy eye]. SSADA against full-spectrum decorrelation (N = 8): decorrelation
signal-to-noise ratio, parafovea against FAZ, 6.78 +/- 0.82 against 3.30 +/- 0.81; connectivity of the skeleton
0.82 +/- 0.07 against 0.61 +/- 0.08, n = 6 eyes [Jia2012, Table 1]. So the algorithms differ by a factor of 1.2 to 2 in
contrast, not in kind; the differences between devices come as much from sampling, projection and post-processing.

#### A2. Dependence on blood speed: measured, and disputed

All sources agree on the shape: a noise floor, a rise with speed, a plateau ("sigmoid", [Spaide2018] Sec. 4.6), and on the
rule that a longer interscan time lowers both the slowest detectable speed and the saturation speed. They disagree by a
factor of 20 on where clinical instruments sit:

| Source | System and phantom | Result | Speed at which the signal saturates for a clinical interscan time |
|---|---|---|---|
| [Tokayer2013] FT-W | Bench SD-OCT 840 nm, SSADA M = 5; human blood in a 200 um glass capillary | D = 0.24 * dt[ms] * v[mm/s] + 0.08 up to a plateau of 0.18-0.21 (Eq. 7, Sec. 4.2); saturation at 7.4 mm/s for 0.056 ms, 1.5 mm/s for 0.28 ms (Table 2); red cells need to move only 0.417 um | 0.2 mm/s at 2 ms (0.3 mm/s at 1050 nm) (Sec. 5.4) |
| [ChoiWJ2016] FT-W | Bench SD-OCT 820 nm, complex OMAG; 5 % Intralipid in channels 15-120 um wide, 40 um deep | Saturation 7.5 mm/s at 0.05 ms, 1.3 mm/s at 0.28 ms (Table 2); "fully saturated for all the velocities (0.1 mm/s to 8.0 mm/s) at a time scale beyond 3 ms" | below 0.3 mm/s at 3.8 ms (Sec. 5.4); repeated in [Kashani2017] Sec. 2.5 |
| [Richter2020] FT-W | Cirrus 5000 with inter-A-scan intervals; milk in a 240 x 40 um channel | Signal ~ 1 - exp(-c v^2 dT^2); at 60 us detection from 3 mm/s, saturation above 16 mm/s | 0.2-0.3 mm/s at 3.7-5 ms (derived by scaling with dT) |
| [Su2016] FT-W | COMMERCIAL AngioVue, N = 2, about 5 ms; human blood, haematocrit 40 %, in channels 8-64 um wide and 17 um deep (8 um forces single file) | D = (Dsat - D0)(1 - exp(-3 v / Vsat)) + D0 (Eq. 1); D0 = 0.036 +/- 0.0045 (blood at rest), 0.030 +/- 0.0047 (paper) | Vsat = 5.83 +/- 1.33 mm/s (95 % of the plateau), no dependence on width (Table 1); e-folding speed 1.9 mm/s (derived) |
| Rule of thumb | beam width / interscan time | 18 um / 2 ms = 9 mm/s [Jia2012 Sec. 7]; 20 um / 5 ms = 4 mm/s [Sampson2022]; "typically only few mm/s" [Rocholz2019] | 4 mm/s |

In vivo evidence: with interscan times of 1.5 and 3.0 ms the ratio of the two decorrelations is below 1 in capillaries
and near 1 in large vessels, so capillary flow is not saturated at 1.5 ms [Ploner2016 FT-W]; capillary segments seen
with adaptive-optics fluorescein angiography are missing on AngioVue images, which the authors put down to slow or
intermittent flow [Mo2016 FT]; microaneurysms come and go between scans [Spaide2015 FT]. The only measurement on a
commercial pipeline with blood in capillary-sized channels is [Su2016]; I take it as the working model and carry the
alternative (everything perfused is saturated) as the second hypothesis. With Su's equation an 8 um channel gives
D = 0.078, 0.112, 0.165, 0.200 at 0.5, 1, 2, 3 mm/s against 0.278 at saturation and 0.362 for a 64 um channel (derived):
a capillary would be at 0.2 to 0.55 of the brightness of a large vessel before display scaling. Capillary speeds quoted
by these sources: 0.5-2 mm/s [Jia2012], 0.4-3.0 mm/s [Tokayer2013], 0.3-3.3 mm/s [ChoiWJ2016, Kashani2017], 1.5-3 mm/s
[Spaide2015] (all SEC; the primary speeds belong to the topic "depth and flow").

Slowest detectable speed: set by the noise floor. From Su's equation and floor (0.036 +/- 0.0045), D exceeds the floor
by 2 SD at about 0.1 mm/s in an 8 um channel (derived). [Mo2016] quotes 0.3 mm/s in one place and 0.03 mm/s in another
for the AngioVue; neither is a measurement of that study.

#### A3. Dependence on vessel diameter, orientation, depth and OCT signal strength

- Diameter relative to the beam: the saturated value follows the overlap of a Gaussian beam with the channel (error
  function), "approximately linear with the channel width when the channel width is smaller than the OCT beam spot
  diameter" and levelling off above it: Dsat 0.278 (8 um), 0.303 (12), 0.338 (24), 0.342 (32), 0.362 (64); plateau 0.37,
  0.33, 0.31 for sampling steps of 11.5, 17.4, 23.0 um (bench scans of 3.5, 5.3, 7 mm) [Su2016 Tables 1-2]. Beam of that device
  14.6 um (1/e^2), 8.6 um FWHM. For OMAG with Intralipid, channels 15 to 120 um wide differed by less than 20 %
  [ChoiWJ2016 Sec. 4.4].
- Orientation: SSADA decorrelation rose from 0.144 for flow perpendicular to the beam to 0.159 at a Doppler angle of 30
  degrees (+10 %), flat below 10 degrees [Tokayer2013 Sec. 4.1]. ANIMAL (rat, 1300 nm): segments that run along the beam
  (connections between plexuses) are faint with red-cell contrast, and large lumens show an "hourglass" in cross-section,
  bright at the top and bottom and dark at the sides, both explained by the orientation of shear-aligned red cells
  [Bernucci2018 FT-W].
- Depth: nothing in the flow signal itself; deeper voxels inherit the fluctuation of the light that passed through
  vessels above (projection, section D). Sensitivity roll-off is below 5 dB over 1.9 mm on the Spectralis OCT2
  [Aumann2019], small over the 0.3 mm of retina.
- OCT signal strength: decorrelation is a ratio, but the low-signal floor inside the algorithm couples it to
  reflectance: in the FAZ the mean and the SD of the en face value rise linearly with log reflectance, and attenuating
  the beam with filters moves the points along the same line [Gao2016 FT]. Vessel density by a fixed threshold changes
  by 0.83 % per SSI unit (macula, 6x6 mm) [Gao2016]; 0.51 (filters), 0.44 (defocus), 0.38 (between repeated scans),
  0.15 (between people) % per SSI unit on 3x3 mm [Yu2019 FT-W]; on the Cirrus +1.44 mm^-1 of length density and +0.03
  of perfusion density per unit of signal strength [Lei2017 FT]; 12.7 / 14.6 / 16.2 / 17.2 mm^-1 at signal strength
  7 / 8 / 9 / 10 [Lim2018 FT]. OMAG is "more strongly coupled to the magnitude of the OCT signal" than decorrelation
  [Hormel2021 FT-W] and the Cirrus slope was steeper than the AngioVue one [Yu2019].

#### A4. Noise suppression

- Reflectance mask ("thresholding"): OCTA is set to zero where the structural signal is below a threshold; mean + 2 SD
  of the background [Jia2012]; mean + 6 SD (retina) or + 3 SD (choroid) in a research system [Cole2017 FT-W]; 10 dB above
  the noise floor [ZhangA2015]. Without it noise decorrelates fully and vitreous and outer nuclear layer light up. The
  thresholds of commercial devices are not published [Cole2017, Spaide2018].
- Bulk motion: repeated B-scans are registered; SSADA lowers the axial resolution on purpose; a decorrelation frame whose
  median exceeds 0.15 is dropped [Jia2012 Sec. 4.2]; the commercial pipeline subtracts the median decorrelation of each
  B-scan [Gao2015] (a regression method replaced it later, [Hormel2021]); phase methods subtract a bulk phase.
- Motion between B-scan positions: tracking with re-acquisition (Zeiss, Heidelberg, Topcon, Nidek, Optovue DualTrac) and,
  on Optovue only, registration and merging of an x-fast and a y-fast volume (section B).

#### A5. Statistics of static tissue and of the avascular zone; grain

- Raw voxel value of static scatterers on the AngioVue: 0.030 +/- 0.0047 (paper), 0.036 +/- 0.0045 (blood at rest)
  [Su2016]; on a bench SSADA system 0.08 [Tokayer2013].
- En face maximum projection (ILM to IS/OS), inside the FAZ, AngioVue 6x6 mm, SSI 61-78: pixel values "could be
  approximated with a normal distribution"; 97.5th percentile 0.0347; mean and SD linear in log reflectance (the
  coefficients are in equations that are images, not read) [Gao2016]. Research protocol with N = 5 and 216 x 216: noise
  mean + 2 SD = 0.08, and the mean decorrelation of the parafoveal annulus (the "flow index") is 0.099 +/- 0.013
  [YuJ2015 FT-W]: the average en face value of perfused retina is only a little above the threshold.
- "There were some disconnected apparent flow pixels within the foveal avascular zone due to noise" [Jia2012]; the
  device and derived metrics use the FAZ as the noise reference (mean + 2 SD [Gao2015], + 2.33 SD [ZhangM2016]).
- Grain: speckle has "a typical speckle size corresponding to the size of the resolution element" [Aumann2019]; OCTA
  vessels look "heterogeneous, ... beaded" [Mo2016]; amplitude decorrelation gives "the smoothest images", speckle and
  phase variance are grainier [Gorczynska2016]; the unfiltered Spectralis image is "noisier than highly filtered images
  from other OCTA devices" [RocholzTutorial2018]. No source gives a correlation length or a power spectrum of the noise
  of an exported en face image (section 3).

#### A6. Averaging of several scans

- Nine registered Cirrus volumes: background noise falls, fragmented vessels join; vessel density, vessel length density
  and fractal dimension go DOWN and vessel diameter index up (all P <= 0.001), 18 healthy eyes [Uji2017 ABS].
- AngioVue 3x3 mm, 19 healthy subjects: five averaged frames have 32 % fewer skeleton end points and 14 % longer
  vessels than one frame; the error of the automatic FAZ area falls from 9.9 % to 2.0 %; no gain beyond five
  [Schmidt2019 FT].
- Four volumes raise the contrast-to-noise ratio 1.36 to 1.54-fold [Gorczynska2016]. The Optovue image is itself the
  mean of two volumes; Heidelberg raises N instead.

#### A7. Published forward models and simulators of the signal

Linear-then-saturating [Tokayer2013]; exponential saturation times beam-channel overlap [Su2016]; analytic complex OMAG,
flux against concentration [ChoiWJ2016]; 1 - exp(-c v^2 dT^2) [Richter2020]; distributions of amplitude- and
complex-differential signals from a random phasor sum, with thresholds and the gain from averaging [Cheng2015 ABS,
phantom and ANIMAL]; full-spectrum Monte Carlo with moving scatterers [Mao2025 ABS]. Simulators of whole en face images
for machine learning are the subject of the topic "prior work".

### B. Instruments

Values are as printed in the sources; "px" is the spacing of A-scans, not the optical resolution. Interscan times marked
"derived" are (A-scans per B-scan / A-scan rate) plus a fly-back of 10-20 % [Spaide2018 Sec. 4.1].

| | Optovue RTVue XR Avanti, AngioVue | Optovue Solix | Zeiss Cirrus 5000 AngioPlex | Zeiss PLEX Elite 9000 | Heidelberg Spectralis OCTA (OCT2) | Topcon DRI OCT Triton | Nidek RS-3000 Advance | Canon OCT-HS100 |
|---|---|---|---|---|---|---|---|---|
| Source of the row | [Li2018] T1, [Gao2015], [Su2016], [ZhangM2016], [Hormel2018], [Kraker2020], [FDA2022] | [FDA2022] | [Li2018] T1, [Munk2017], [Lim2018], [Lei2017], [Durbin2017], [Kraker2020] | [Yao2021], [Rabiolo2018], [Sampson2022] | [Aumann2019], [Rocholz2019], [RocholzTutorial2018], [Hirano2018], [Li2018] | [Li2018] T1, [Munk2017], [AbuYaghi2022] | [Li2018] T1 | [Pappelis2019] |
| Wavelength | 840 nm, bandwidth 45-50 nm | 840 nm, 50 nm | 840 nm (bandwidth 45 to 90 nm in different papers) | swept 1040-1060 nm | 870-880 nm, 40-50 nm | swept 1050 nm | 880 nm | not found |
| A-scans per second | 70,000 | 120,000 | 68,000 (67,500) | 100,000 | 85,000 | 100,000 | 53,000 | not found (section 4) |
| Axial resolution in tissue | 5 um; structural sampling 3 um; angiogram about 18 um after spectral splitting, stored with 160 voxels per A-line | 5 um | 5 um | 6.3 um | about 7 um; sampling 3.9 um/px; angiogram keeps it | 8 um; sampling 2.6 um | 7 um | not found |
| Lateral optical resolution | 15 um nominal; measured 14.6 um (1/e^2) = 8.6 um FWHM; "22 um" Airy estimate | 15 um (specification sheet, search snippet only) | 15 um | 20 um | 14 um (prototype); "in the order of 15 um" | 20 um | 20 um | not found |
| Patterns: field, A-scans x B-scans, px | 3x3 mm 304x304, 9.9 um; 6x6 mm 304x304, 19.7 um, or HD 400x400, 15 um; 8x8 mm 304x304, 26 um; disc 4.5 mm 304 or 400 | 3x3 mm 400x400, 7.5 um; 6.4 mm 512x512, 12.5 um; 9 and 12 mm 600x600, 15 and 20 um | 3x3 mm 245x245, 12.2 um; 6x6 mm 350x350, 17.1 um; 8x8 mm used in [Enders2019] | 3x3 mm 300x300, 10 um; 6x6 mm 500x500, 12 um; 9x9 mm 500x500, 18 um | 10x10 deg (2.9 mm) 512x512, 5.7 um; 15x15 deg at 768 A-scans, about 6 um; 30x15 deg, 11.4 um | 3x3, 4.5x4.5, 6x6 mm at 320x320 (9.4, 14, 19 um) or 256x256 | 3x3 to 9x9 mm, 256x256 | 6x6 mm, exported 928x928 ("medium") |
| Repeated B-scans | 2 | not stated | 4 (3x3 mm), 2 (6x6 mm) | 4 on 3x3 and 9x9 in [Yao2021] | 4 to 7 | 4 | 2, 4 or 8 | set to 2 |
| Interscan time | "about 5 ms" [Su2016] | 3.7-5.1 ms (derived) | 3.7 ms for 245 A-scans [ZhangA2015]; about 5.7-6.2 ms for 350 (derived) | 3.3-3.6 ms (300), 5.5-6 ms (500) (derived) | 6.6-7.2 ms for 512 A-scans (derived) | 3.5-3.8 ms (derived) | 5.3-5.8 ms (derived) | - |
| Volumes per image | 2 (x-fast and y-fast), registered and merged (MCT) | 2, MCT | 1 | 1 | 1 | 1 | 1 (2 for the 8-repeat mode) | - |
| Tracking | infrared fundus video 30 Hz; rescans after motion above 60 um [Camino2016] | infrared fundus image + MCT | FastTrac line-scanning ophthalmoscope, 15 frames/s, rescans affected areas | line-scan ophthalmoscope | TruTrack, confocal SLO, re-acquires B-scans in real time | SMARTTrack, infrared | SLO tracer | - |
| Algorithm | SSADA, 11 splits | SSADA family | OMAG complex | OMAG complex | full-spectrum probabilistic | OCTARA | complex difference | not found |
| En face projection | maximum | not stated | maximum [Durbin2017] | not stated in my sources | sum (or mean = sum / slab thickness), then a contrast setting (1:40 to 1:10) | not found | not found | maximum intensity |
| Superficial slab (default) | 2016 software: 3 um below ILM to 15 um below IPL; 2017 software: 3 um above ILM to 16 um below IPL [Kraker2020]; "ILM to 10 um below IPL" [Kamalipour2021] | - | ILM to "IPL" := ILM + 70 % of (ILM to OPL), OPL := RPE - 110 um | ILM to IPL | SVC = NFLVP + SVP; boundaries at constant offsets from the lower IPL border (numbers in a figure, not read) | 2.6 um below ILM to 15.6 um below IPL | ILM to 8 um below IPL | ILM to GCL/IPL border + 50 um |
| Deep slab (default) | 2016: 15 to 70 um below IPL | - | IPL to OPL as defined above (the outer 30 %) | - | DVC = ICP + DCP | 15.6 to 70.2 um below IPL | 13 to 88 um below IPL | - |
| Projection artifact removal | "PAR" in the software from 2017 on [Garrity2017 ABS, FDA2022]; none listed for version 2016.2 in [Li2018] | PAR, updated | "superficial projection elimination"; model-based tail removal [Durbin2017] | device algorithm applied to the deep slab [Rabiolo2018] | PAR as post-processing | not found | not found | "projection-resolved algorithm" for the deep plexus |
| Exported en face image | 304x304 or 400x400 | - | 1024x1024 for the 245x245 scan [Kraker2020] | 1024x1024 at 5.9 um for the 500x500 scan [Rabiolo2018] | at acquisition sampling, unfiltered | - | - | 928x928, 8-bit bitmap |
| Quality score | SSI 0-100 (minimum 45), QS 1-10 (minimum 4-6) | - | signal strength 0-10 (minimum 6; 9 advised by [Lim2018]) | 0-10 | Q 0-40 or 0-50 | image quality index (62 +/- 7 in healthy eyes [AbuYaghi2022]) | - | - |
| Vessel density of the device software | area fraction after a global threshold | area fraction after a local threshold in sub-regions | "vessel density" = skeleton length per area (mm^-1), "perfusion density" = area fraction | - | - | area fraction | - | none |

Also found: Intalight SVision VG200, swept source, 200,000 A-scans per second (2019), example 12x12 mm at 1024x1024
pixels [XiaHua2023 FT]; nothing more could be opened for it. Assumed axial length for the conversion of angle to
millimetres: 23.95 mm on the RTVue XR Avanti [Sampson2022]; not published for the other devices.

Wall-clock acquisition time of a 3x3 mm scan in healthy young adults: AngioVue 9.5 +/- 2.0 s, AngioPlex 8.5 +/- 1.9 s,
Triton 12.8 +/- 2.9 s, Nidek 25.4 +/- 2.9 s, Spectralis 28.2 +/- 2.7 s [Li2018]. What is not published for any device:
the reflectance threshold, the smoothing and contrast curve applied before export, and the bit depth of the internal
data. Evidence of processing: the Zeiss export has four times the linear sampling of the acquisition; the Optovue image
is the average of two volumes; Heidelberg states that it does not filter and calls other devices' images "highly
filtered"; figures in [Hormel2018] map the lowest 10th percentile to black and the top 10th to white; [Ploner2016]
remaps between the 1 % and 99 % quantiles; on the Canon export the mean grey value of perfused pixels is 151 of 255.
