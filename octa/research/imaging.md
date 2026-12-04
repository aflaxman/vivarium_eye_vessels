# How an OCTA instrument turns flow into an en face image

Research report, topic "imaging". Status: complete (2 December 2026). 68 sources: 45 read in full text (18 of them
through WebFetch extracts of the PubMed Central page), 23 as abstracts.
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

## 2. Targets

"Graph" = how the quantity is computed exactly from the simulated vessel graph (positions, depths, lumen diameters,
flows). "Image" = how it is measured on a simulated en face image that went through the instrument model, when the
source measured an image; the simulated image must then be made with the device, pattern, slab and projection of the
source and analysed with the source's method. Kind: A = anatomical (the graph must match), I = instrument (the image
model must match), D = device metric (image plus the named analysis).

| # | Quantity (kind) | Value | Spread | n | Where in the retina | Method | Source and place | On the graph | On the simulated image |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Apparent width minus lumen (I) | +5.7 um | SD 3.2 | 273 segments, 15 subjects | FAZ margin to 3 deg; lumens 3.6-38.7 um | AngioVue 3x3 mm, superficial + deep superimposed, against AOSLO fluorescein; edges at derivative extrema of the mean profile of a segment at least 40 um long | [Mo2016] Results "Larger Lumen Diameters", Fig. 5 | lumen diameter of the segment (the reference) | same profile method on the matching segment; difference to the graph lumen; must not depend on calibre |
| 2 | Smallest apparent width (I) | 11 um | range minimum | same | same | same | [Mo2016] | - | minimum of measured widths over capillaries; with 9.9 um sampling it must not fall below about one pixel |
| 3 | Width of arterioles and venules after Otsu minus AO lumen (I) | +4.7 um at 10 um sampling; +4.2 um at 18 um | 95 % CI 4.0-5.4; 3.5-4.9 | 240 sites, 27 healthy eyes | macula, vessels 25-100 um | PLEX Elite superficial slab, bilinear upsampling to 0.8 um, Otsu, width perpendicular to the binary borders | [Yao2021] Tables 2-3 | lumen diameter | same pipeline on PLEX-like images at both samplings |
| 4 | Mean vessel width of a binarised image, VDI (D) | 24.1 um | SD 0.6 | 5 normal eyes | 6.7 mm montage, whole retina | OMAG, FAZ-noise global threshold + Hessian + adaptive threshold; vessel pixels / skeleton pixels x pixel size | [Chu2016] Table 7 | length-weighted mean lumen diameter (expected far smaller, report both) | same binarisation and skeleton |
| 5 | Value of static scatterers (I) | 0.030 and 0.036 (SSADA decorrelation) | SD 0.0047, 0.0045 | phantom | - | AngioVue, N = 2, 5 ms, maximum projection | [Su2016] Sec. 3.1 | - | mean and SD of the pre-display value of pixels farther than three beam widths from any vessel |
| 6 | Saturated value against channel width (I) | 0.278 (8 um), 0.303 (12), 0.338 (24), 0.342 (32), 0.362 (64) | - | phantom | - | same; mean of pixels above half-maximum across the channel | [Su2016] Table 1 | - | render straight channels of these widths at 15 mm/s; same read-out |
| 7 | Speed response (I) | D = (Dsat - D0)(1 - exp(-3 v / Vsat)) + D0, Vsat 5.83 mm/s | SD 1.33 | 5 channel widths | - | same, blood at haematocrit 40 % | [Su2016] Eq. 1, Table 1 | flow speed of the segment | render channels at several speeds; alternative hypothesis: saturation below 0.3 mm/s [Tokayer2013; ChoiWJ2016] |
| 8 | Noise in the FAZ of the en face image (I) | 97.5th percentile 0.0347; about normal; mean and SD linear in log reflectance | - | 16 scans of 8 subjects, SSI 61-78 | FAZ | AngioVue 6x6 mm, maximum projection ILM to IS/OS | [Gao2016] Results, Fig. 2 | FAZ polygon | percentile and histogram of pre-display values inside the FAZ, 20 um away from its border |
| 9 | Flow index (D) | 0.099 | SD 0.013 (0.071-0.127) | 76 eyes of 45 subjects, 36 +/- 11 y | annulus 1.0 to 2.86 mm diameter | RTVue research protocol 216x216, N = 5, whole retina, mean decorrelation | [YuJ2015] Results, Table 1 | - | mean pre-display value in the annulus for that protocol |
| 10 | Contrast parafovea against FAZ, DSNR (I) | 6.78 (SSADA, N = 8, M = 4); 3.30 full spectrum | SD 0.82; 0.81 | 6 eyes of 3 subjects | annulus 0.65-1.0 mm against disc r < 0.3 mm | research swept source, maximum projection of the retina | [Jia2012] Table 1 | - | (mean annulus - mean FAZ) / SD FAZ for that configuration |
| 11 | Connectivity of the skeleton (I) | 0.82 | SD 0.07 | same | 3x3 mm | fixed threshold, skeleton, connected pixels / all | [Jia2012] Table 1 | 1 by construction | same on the simulated image |
| 12 | Fragmentation of one frame against five averaged (I) | end points -32 %, mean vessel length +14 % after averaging; FAZ area error 9.9 % to 2.0 % | - | 19 subjects | 3x3 mm, superficial | AngioVue, registration and averaging of the sharpest frames | [Schmidt2019] abstract, Table 2 | true end points (none in a closed mesh) | simulate ten frames of one eye with independent noise and intermittence; same analysis |
| 13 | Vessel length density next to the FAZ, full thickness (A, confirmed with fluorescein) | 31.5, 32.3, 34.4 mm^-1 (AOSLO FA); 31.4, 31.7, 33.6 (OCTA) | SD 4.2, 6.0, 7.1; 4.3, 6.0, 6.8 | 15 subjects (4 healthy) | annuli from the FAZ margin out to 100, 200, 300 um | semi-automatic skeleton; length / area | [Mo2016] Results "Vessel Density Agreement" | summed centre-line length of all perfused segments of all depths projected into the annulus / its area | skeleton of the superimposed superficial + deep image |
| 14 | FAZ area, superficial or whole-retina slab (A as seen by OCTA) | 0.27 mm2; 0.24 manual | SD 0.10; range 0.07-0.53 | 70; 116; 152; 135 eyes | fovea | AngioVue 3x3 mm, manual or device tool, nominal scale | [Samara2015]; [Linderman2017]; [Garrity2017]; [Coscas2016] | area of the polygon inside the innermost perfused capillaries of all layers of the slab | manual-like tracing or region growing on the superficial image |
| 15 | FAZ area, OCTA against fluorescein truth (I) | +1.8 % | SD 1.2 | 15 subjects | fovea | registered images, skeleton-based outline | [Mo2016] Results | exact polygon | (image FAZ - graph FAZ) / graph FAZ |
| 16 | FAZ shape (A/I) | perimeter 2.05 mm; circularity 0.82; acircularity 1.23 / 1.19 / 1.17 at 3 / 6 / 8 mm | SD 0.53; 0.06; 0.09 / 0.07 / 0.05 | 50 eyes; 15 eyes | fovea | Cirrus region growing; AngioVue manual on averaged frames | [Durbin2017] Table 2; [Kraker2020] Table 2 | perimeter and area of the exact polygon | same on the image at each sampling |
| 17 | Area density, AngioVue 3x3 mm superficial (D) | 46 % (own threshold, parafovea); 49.0 % (custom, whole image, 5 frames); 52.6 % (device, 2016) ; 0.46 (Otsu, max projection, PR) | SD 2.2; 1.15; 3.2; 0.05 | 163; 15; 135 eyes; 46 scans | macula | as named | [Shahlaee2016]; [Kraker2020]; [Coscas2016]; [Hormel2018] | projected lumen area fraction of the slab (exact; expected well below these) | each method on the simulated AngioVue image |
| 18 | Area density, Solix 6.4 mm, device (D) | SVC 47.5 %; DVC 51.8 %; centre 29.7 % and 33.0 %; SVC ring 3-6 mm nasal 50.9 %, temporal 44.0 % | SD 1.8; 1.7; 5.4; 6.0; 1.8; 2.4 | 30 normal subjects, 269 scans | ETDRS grid | device software, local threshold, PAR | [FDA2022] R&R table | as 17 | Solix-like image, local threshold |
| 19 | Cirrus device measures, superficial (D) | 3x3 mm: 0.419 and 22.5 mm^-1; 6x6 mm at signal strength 10: 0.410 and 17.2 mm^-1 | SD 0.007, 0.7; 0.028, 1.12 | 50 eyes (64 y); 65 eyes (27 y) | whole pattern | AngioPlex threshold, skeleton scaled by pixel spacing | [Durbin2017] Table 2; [Lim2018] Tables 2-3 | as 13 and 17 | AngioPlex-like image, threshold + skeleton |
| 20 | Effect of sampling on one eye (I) | skeleton density 13.4 to 5.9 mm^-1 (3 to 6 mm, 304x304); mean intercapillary area 2003 / 2612 / 7820 um2, end points 1872 / 1535 / 484, area density 49.0 / 49.3 / 42.8 % (3 / 6 HD / 8 mm) | SD 1.8, 1.3; 248 / 415 / 2127; 276 / 96 / 119; 1.15 / 0.72 / 1.53 | 113 eyes; 15 eyes | macula, common crop | AngioVue; [Kraker2020]: larger scans resampled to the 3 mm scale | [Iafe2016] ABS; [Kraker2020] Table 2 | unchanged by sampling (state it) | render the same eye with each pattern; ratios must follow |
| 21 | Slope of density on signal strength (I) | 0.51 % per SSI unit (absorbing filter), 0.44 (defocus), 0.38 (repeat scans); 0.83 (6x6 mm, fixed threshold); Cirrus +1.44 mm^-1 and +0.03 per unit; 12.7 / 14.6 / 16.2 / 17.2 mm^-1 at 7 / 8 / 9 / 10 | - | 8; 25; 55; 446 eyes | macula | AngioVue device density; Cirrus device measures | [Yu2019]; [Gao2016]; [Lei2017]; [Lim2018] | independent of signal strength | render one eye at several beam attenuations and defocus values; same analysis |
| 22 | Spread of "density" with the threshold rule (D) | 35.1 % to 51.6 % superficial; 31.7 % to 46.4 % deep | - | 44 healthy eyes | 6x6 mm | PLEX Elite images, seven rules | [Rabiolo2018] Table 2 | - | apply the seven rules to one simulated PLEX-like image; ordering multilevel < Otsu < default < mean < adaptive < fixed < manual |
| 23 | Maximum against mean projection (I) | 0.46 against 0.36 (SVC); 0.51 against 0.45 (ICP); 0.46 against 0.42 (DCP) | SD 0.04-0.09 | 46 scans | 3x3 mm | AngioVue volume, PR-OCTA, Otsu | [Hormel2018] Table 2 | - | project the simulated volume both ways |
| 24 | Projection replica in deeper slabs (I) | pattern correlation with the superficial slab > 0.44 (none), -0.2 to -0.3 (slab subtraction), within 0.1 of 0 (projection-resolved) | - | 13 healthy eyes | 3x3 mm | AngioVue, Pearson r between en face slabs | [ZhangM2016] Fig. 6 | 0 (plexuses are different vessels) | r between simulated slabs for each removal mode |
| 25 | Motion lines per scan (I) | 3x3 mm: 0.78 (AngioVue), 1.04 (Spectralis), 1.56 (Nidek), 1.93 (Triton), 4.93 (AngioPlex); 6x6 mm: 0.33, -, 7.89, 2.67, 5.74 | SD 1.1, 1.1, 2.0, 2.3, 4.0; 0.6, -, 5.9, 4.2, 5.4 | 27 healthy eyes, 28 +/- 6 y | superficial slab | lines whose correlation with the neighbouring line is below 0.4 | [Li2018] Results | - | same count on simulated images with the motion model on |
| 26 | Share of scans with a visible artifact, healthy adults (I) | any 46.4 %; motion 16.0 %; blink 9.9 %; Z offset 4.4 %; shadow 3.9 %; tilt 3.9 %; defocus 2.2 %; severe motion 5.5 % of AngioVue images | - | 181 eyes; 663 images | macula | grading by eye | [AbuYaghi2022] Table 1; [Kamalipour2021] | - | rates of the artifact sampler of a dataset |
| 27 | Repeatability of device density (I) | CV 2.6-3.3 % (Cirrus); SD 1.2 points (Solix SVC); within-visit CV 4.4 %, between-subject CV 8.5 % (AngioVue, fixed threshold) | - | 40; 30; 25 eyes | macula | repeated scans | [Lei2017]; [FDA2022]; [Gao2016] | 0 | repeated renders of one eye with fresh noise, motion and signal strength |
| 28 | Agreement between devices on the same eyes (I) | means 46.5-48.7 %; correlation between devices -0.16 to 0.35 | - | 19 healthy eyes | 3x3 mm | AngioTool on four devices | [Munk2017] Results | - | render each eye with four device presets; same analysis |
| 29 | Nasal against temporal density (A seen through D) | 19.6 against 14.8 mm^-1 (Cirrus 6 mm outer ring); 50.9 % against 44.0 % (Solix 3-6 mm ring) | SD 1.0, 2.2; 1.8, 2.4 | 65 eyes; 30 subjects | 3-6 mm from the fovea | device measures | [Lim2018] Table 2; [FDA2022] | sector length density from the graph | same sectors on the image |
| 30 | Capillary lumen and area density, OCTA against histology of the same tissue (A/I) | 10.2 against 8.2 um; 40.2 % against 52.1 % | SD 2.4, 2.4; 10.1, 9.3 | 23 image pairs, 4 donor eyes | not stated | custom OCTA during red-cell perfusion; confocal histology | [An2018] ABS | lumen diameter; projected area fraction | - |

## 3. Unknown or disputed, and how much it matters

1. Where clinical instruments sit on the speed response (disputed, matters for brightness). Saturation speed at 3-5 ms
   is 0.2-0.3 mm/s by extrapolation from bench systems [Tokayer2013; ChoiWJ2016; Richter2020] and 5.8 +/- 1.3 mm/s
   measured on the commercial AngioVue with blood in capillary-sized channels [Su2016]. If the first is right, all
   perfused capillaries are equally bright and missing segments come only from the absence of cells; if the second,
   capillary brightness varies two- to three-fold with speed and slow segments fade. Possible reasons for the gap:
   wide or deep channels and small scatterers decorrelate by shear and Brownian motion within the voxel, single-file
   cells must be replaced in the beam; 95 % against 85 % criteria. The in vivo evidence (VISTA ratios, missing slow
   capillaries) favours non-saturation at 1.5-3 ms. Make it one parameter (Vsat) with both presets and fit the ratio of
   capillary to large-vessel brightness on real images.
2. Strength of projection tails (unknown number, matters for every slab below the superficial one). Only the ordering is
   published: weaker than in situ flow after normalising by reflectance, proportional to the reflectance of the screen.
   Must be calibrated on real volumes (pattern correlation of 0.44 between slabs is a usable target).
3. Proprietary processing between the decorrelation volume and the exported picture (unknown, matters most for looks):
   reflectance threshold, spatial smoothing, interpolation to the export grid, contrast curve, bit depth. Evidence only
   indirect (section B, last paragraph). Has to be fitted per device on exported images: histogram, noise power
   spectrum inside the FAZ, edge profiles of large vessels.
4. Texture of the noise (unknown). Nothing on the correlation length or spectrum of en face OCTA noise or of the
   beading along vessels. The speckle size equals the resolution element, so about one to two pixels at 10 um sampling.
5. Dark centre or halo of large retinal vessels in en face images (not documented). Only cross-sectional and animal
   evidence. Default: none; if real images show a central stripe, add it then.
6. Default slab boundaries by software version. AngioVue offsets changed between 2016 and 2017 and are given three ways
   in my sources; the Spectralis offsets are in a figure I could not read; Topcon, Nidek and Canon come from one table
   or one paper each. Moderate importance: a simulated dataset should state its own slab definition and offer the
   published ones as presets.
7. "Vessel density" as a target (disputed by construction). The same healthy eyes give 35 % to 52 % with the threshold
   rule, 36 % or 46 % with the projection, 5.9 or 13.4 mm^-1 with the scan size, and plus or minus 5-15 % with signal
   strength. Use only matched comparisons (targets 17-23).
8. Rates of artifacts in healthy adults. Between 5.5 % (severe motion, AngioVue) and 46 % (any artifact, Triton); lines
   per scan between 0.3 and 8 depending on the device. Definitions differ; no study gives the distribution of the number,
   width and position of lines, of the size of shadows or of the amount of defocus.
9. Intermittence of capillary flow as seen by OCTA: no number for the fraction of capillary length that is dark in one
   scan and bright in the next; target 12 is the only handle. (The physiology belongs to the topic "depth and flow".)
10. Fractal dimension, and most metric values for the Spectralis, Nidek, Canon and SVision devices: not opened.
11. Arteries against veins: no source reports a difference of brightness or texture on OCTA; nothing here supports
    artery/vein labelling from intensity.
12. Dependence on haematocrit: not tested in the blood phantom; the OMAG model predicts proportionality to the number of
    scatterers in the voxel.
13. Mixed samples: targets 1, 13 and 15 come from 4 healthy and 11 diseased subjects; target 30 from donor eyes.
14. Interscan times are derived from A-scan counts and rates for all devices but two.

## 4. Remembered, not verified (not used anywhere above)

- Spectralis default slabs: superficial vascular plexus to 17 um above the IPL/INL border, intermediate plexus from 17 um
  above to 22 um below it, deep plexus from there to the OPL.
- AngioVue software from 2017: superficial complex ILM to 10 um above the IPL/INL border, deep complex from there to
  10 um below the OPL; en face export as 8-bit images of 304x304 or 400x400.
- PLEX Elite 9000: 6x6 mm with 2 repeats, 12x12 mm at 500x500 with 2 repeats, 15x9 mm montage patterns; a 200 kHz
  version; Cirrus 6000 at 100 kHz.
- Topcon OCTARA: one minus the mean ratio of the smaller to the larger intensity of each pair of repeats; 6x6 mm also at
  512x512.
- Canon OCT-HS100: 70,000 A-scans/s, 855 nm, axial resolution 3 um (a search result quoted a press release with 70,000
  and 3 um; I did not open it); 3x3 mm at 232x232 or 464x464. Optovue Solix lateral resolution 15 um (search result
  quoting a specification sheet, not opened).
- SVision VG200: 1050 nm, axial 5 um, lateral 13-15 um, 3x3 mm at 512x512.
- OCTA-500 data set: RTVue-XR volumes of 400x400x640 (6 mm) and 304x304x640 (3 mm) voxels.
- Microsaccades about once per second or two with amplitudes of a few to some tens of arc minutes; ocular drift and
  tremor; heartbeat-related axial motion of some tens of micrometres.
- Fractal dimension (box counting) of a healthy superficial plexus about 1.7 to 1.8.
- Regression-based bulk motion subtraction (Camino 2017), reflectance-based projection-resolved OCTA (Wang 2017), the
  orthogonal registration paper (Kraus 2012) and the first VISTA paper (Choi 2015): known to exist, cited by my sources,
  not opened.
- Large superficial vessels in swept-source en face images sometimes show a darker axial stripe.

## 5. Parameter table for an instrument model

One row per parameter of a forward model "vessel graph with depth and flow -> exported en face image". Ranges are what
the sources span; "fit" means no published value and a need to calibrate on real images.

| Parameter | Typical value and range | Per device where known | Source |
|---|---|---|---|
| A-scan spacing (pixel pitch of acquisition) | 10 um on 3 mm scans; 12-20 um on 6 mm scans; range 5.7-26 um | AngioVue 9.9 / 15 / 19.7 / 26; Solix 7.5 / 12.5 / 15 / 20; AngioPlex 12.2 / 17.1; PLEX 10 / 12 / 18; Spectralis 5.7 / 11.4; Triton 9.4 / 14 / 19 | section B |
| Scan size in mm for the nominal angle | fixed angle; mm for a model eye | 23.95 mm axial length (RTVue); scale true size by 0.01306 x (AL - 1.82) x 3.46 | [Sampson2022] |
| Lateral point spread, FWHM | 9-15 um at 840 nm; 14-20 um at 1050 nm | AngioVue 8.6 um measured FWHM (14.6 um 1/e^2), 15 um nominal; Cirrus 15; Spectralis 14; PLEX 20; Triton 20; Nidek 20 | [Su2016]; [Li2018]; [Munk2017]; [Yao2021] |
| Additional blur from defocus | 0 up to 1 D without effect on density; strong beyond 2 D | - | [Yu2019] |
| Axial resolution of the angiogram | 5-8 um (full spectrum); about 18 um (SSADA, 11 splits) | AngioVue 18 um, 160 voxels per A-line; Spectralis 3.9 um/px; Triton 8 um | [Gao2015]; [Gao2016]; [RocholzTutorial2018] |
| Repeats N and interscan time | N = 2-4 (7 Heidelberg); 3.3-7 ms | section B | section B |
| Flow response | D = D0 + (Dsat(w) - D0)(1 - exp(-3 v / Vsat)); Vsat 5.8 +/- 1.3 mm/s, or saturated for all perfused vessels | measured on AngioVue only | [Su2016]; section 3 item 1 |
| Saturated value against width, Dsat(w) | overlap of a Gaussian beam with the lumen: 0.278 at 8 um to 0.362 at 64 um; plateau 0.31-0.37, lower for coarser sampling | AngioVue | [Su2016] Tables 1-2 |
| Angle dependence | +10 % from perpendicular to 30 deg off; segments along the beam weak (ANIMAL) | SSADA bench system | [Tokayer2013]; [Bernucci2018] |
| Static background, voxel | 0.030-0.036, SD 0.0045 | AngioVue | [Su2016] |
| Static background, en face after maximum projection | about normal; 97.5th percentile 0.0347 at SSI 61-78; mean and SD linear in log reflectance | AngioVue 6 mm | [Gao2016] |
| Reflectance mask | value set to 0 where the structural signal is below a threshold (noise mean + 2 to 6 SD) | proprietary | [Jia2012]; [Cole2017] |
| Signal strength of a scan | SSI 73.0 +/- 7.8 in healthy volunteers, 63.7 +/- 9.2 in a clinic mix, -0.35 per year of age; Cirrus 7-10 used, 9-10 without bias | AngioVue; Cirrus | [Mihailovic2019]; [Lauermann2018]; [Yu2019]; [Lim2018] |
| Effect of signal strength on the flow signal | density by fixed threshold -0.4 to -0.8 points per SSI unit lost | AngioVue; steeper on Cirrus | [Yu2019]; [Gao2016]; [Lei2017] |
| Bulk-motion offset per B-scan | small positive offset, removed by median subtraction; frame dropped above median 0.15 (research) | AngioVue | [Jia2012]; [Gao2015] |
| Slab boundaries | offsets from ILM, IPL, OPL or RPE | section B | [Li2018]; [Lei2017]; [Kraker2020] |
| Projection over the slab | maximum (Optovue, Zeiss, Canon); sum or mean (Heidelberg) | section B | [Jia2012]; [Durbin2017]; [Rocholz2019]; [Pappelis2019] |
| Projection tails into deeper slabs | weight proportional to the reflectance of the receiving layer; replica correlation 0.44 without removal | fit | [ZhangM2016] |
| Projection removal mode | none; slab subtraction (dark shadows, correlation -0.2 to -0.3); projection-resolved (residue within 0.1) | device and software version | [ZhangM2016]; section B |
| Merging of volumes | mean of x-fast and y-fast (Optovue); single volume elsewhere | section B | [Gao2015]; [Li2018] |
| Number of averaged scans | 1; research images 5-9 | - | [Schmidt2019]; [Uji2017] |
| Export grid | acquisition grid (Optovue, Heidelberg); 1024x1024 (Zeiss); 928x928 (Canon) | section B | [Kraker2020]; [Rabiolo2018]; [Pappelis2019] |
| Display mapping | fit; examples: black at the 1st-10th percentile, white at the 90th-99th; Heidelberg contrast 1:40 to 1:10; Canon vessel pixels at 151 of 255; 8 bit | fit | [Hormel2018]; [Ploner2016]; [RocholzTutorial2018]; [Pappelis2019] |
| Spatial filtering before export | none (Heidelberg); present but unpublished elsewhere | fit | [RocholzTutorial2018] |

## 6. Artifacts and the parameters needed to simulate each

| Artifact | How to make it | Parameters | Published values to start from |
|---|---|---|---|
| Projection replica | add to each deeper slab, before projection, the flow of everything above it times a weight that follows the reflectance of the layer | weight per layer; removal mode | r > 0.44 between slabs without removal; strong at plexiform layers and RPE [ZhangM2016] |
| Shadow after projection removal | subtract or mask the superficial image from the deeper one | removal mode; dilation of the mask | r = -0.2 to -0.3; deep capillaries fragmented [ZhangM2016]; "negative projections" [Munk2017] |
| White line (microsaccade) | set one to a few adjacent rows (fast-scan lines) to a high decorrelation over the whole width; on Optovue lines occur in both directions and are diluted by the merge | number per scan; width in lines; residual brightness after tracking | 0.3-0.8 per scan (AngioVue), 1-2 (Spectralis, Triton, Nidek 3 mm), 5-8 (AngioPlex; Nidek 6 mm) in young healthy eyes [Li2018]; microsaccade "every few seconds" [Hormel2021]; tracker threshold 60 um [Camino2016] |
| Displacement, shear | shift all rows after a break by a lateral offset | offset in um; number of breaks | not published; below the tracker threshold of 60 um on tracked devices |
| Quilting, doubling, stretch (Optovue only) | render the x-fast and y-fast volumes with independent motion, register imperfectly, average | residual misregistration; border stretch | quilting or banding in 20 % of healthy tracked 3 mm scans, doubling 2 %, displacement 2 %, stretching 4 % [Mihailovic2019]; 55 % of scans free of line artifacts [Camino2016] |
| Banding | multiply bands of rows by a gain | number of bands; gain | 6 % (Spectralis) [Mihailovic2019]; 89 % of a mostly diseased Triton series [GhasemiFalavarjani2017]; gains not published |
| Blink | zero reflectance, hence zero flow, in a band of rows; half strength where one of two volumes fills it | share of scans; band width | 9.9 % of healthy Triton scans [AbuYaghi2022]; 1.2 % severe on AngioVue (more than 5 % of B-scans) [Kamalipour2021]; "broad" = more than 5 pixels and 4 lines [Say2017] |
| Defocus | widen the point spread and lower the signal strength | dioptres | none up to 1 D, steep loss beyond 2 D [Yu2019]; 2.2 % of healthy scans [AbuYaghi2022], 9.6 % severe in a glaucoma clinic [Kamalipour2021] |
| Global signal strength | scale reflectance; background and vessel signal fall together, small vessels drop below threshold first | SSI or signal strength | distributions in section 5; -0.4 to -0.8 density points per SSI unit [Yu2019; Gao2016] |
| Local shadow (floater, vignetting) | multiply reflectance by a smooth mask before the reflectance threshold | position, size, depth of the dip | 3.9 % of healthy scans [AbuYaghi2022]; sizes not published |
| Tilt | linear gradient of signal strength and focus across the image | gradient | 3.9 % of healthy scans [AbuYaghi2022]; severe tilt in 10.9 % of 6 mm against 0.5 % of 3 mm scans of diabetic eyes [Holmen2020] |
| Z offset (out of window) | dark region at one border | extent | 4.4 % of healthy scans [AbuYaghi2022] |
| Slab error | shift a boundary by tens of micrometres over a region | region; shift | 0-1 % of healthy eyes [Lauermann2018; AbuYaghi2022]; error defined as more than 50 % of the slab thickness |
| Decentration | fovea away from the centre | offset | 0.6 % of healthy scans; 4.1 % severe (loss of more than 10 % of a sector) in a clinic [AbuYaghi2022; Kamalipour2021] |
| Background noise ("snow") | normal noise whose mean and SD follow log reflectance, then maximum over the slab | mean, SD, number of independent depth samples | 97.5th percentile 0.0347 [Gao2016]; slab 53 um thick (SVC) against an 18 um axial cell [Hormel2018; Gao2015] |
| Beading and drop-out of capillaries | multiplicative fluctuation along each vessel, independent per scan; switch whole segments off | coefficient of variation; probability per segment | only indirect: end points -32 % after averaging five frames [Schmidt2019] |
| Specular dot at the foveal centre | small bright spot | share of eyes | 25 % of eyes in one series [Say2017] |
| Fixed-pattern line | constant bright or dark row | - | reported once for a research laser [Jia2012] |

## 7. What follows for the design of the model

1. The image model can be a chain of physical steps with few parameters: rasterise the perfused lumens of a slab at 1-2
   um; convolve with a Gaussian beam (FWHM 9-20 um); apply the saturating flow response; multiply by a per-scan
   fluctuation and add the static background, both tied to a reflectance map; take the maximum (or sum) over the depth
   samples of the slab; sample at the device pitch; merge volumes; apply projection replicas and the removal mode;
   resample to the export grid; apply a fitted display curve. Every step has a published number except the display
   curve, the noise texture and the tail weight, which must be fitted on real exported images.
2. The widening (+5 um, floor 11 um), the brightness plateau (77 % at 8 um) and the noise floor (0.03 against 0.3) come
   out of steps 2 and 3 with Su's numbers; they are the first unit tests of the image model, on synthetic straight
   channels, before any eye is rendered.
3. Labels must come from the graph, not from the image: true lumen mask at export resolution, centre lines, plexus and
   depth, artery or vein, the FAZ polygon, and separately the "visible" mask (lumen widened by the point spread and cut
   at the detection threshold), because a grader of real OCTA draws the widened vessel. Publish both.
4. Device presets instead of one generic camera: AngioVue 3 mm (304, 2 repeats, two merged volumes, maximum), AngioVue
   6 mm HD (400), AngioPlex 3 mm (245, 4 repeats, export 1024) and 6 mm (350, 2 repeats), PLEX Elite 3 and 6 mm,
   Spectralis 10 deg (512, 5.7 um, sum projection, near-binary), Triton 3-6 mm (320), Solix 3 and 6.4 mm. The public
   data sets fix which presets are needed first.
5. The capillary mesh must be dense enough that sampling matters as it does in real eyes: the same eye must lose half of
   its skeleton length between 9.9 and 19.7 um sampling and its intercapillary areas must grow from about 2000 to 7800
   um2 between 3 and 8 mm scans. That constrains capillary spacing through the image, in addition to anatomical targets.
6. Validation should use matched measurements only: the same analysis on real and simulated images of one device and
   pattern (targets 14-24), plus the instrument tests on phantoms (5-7) and the graph-level anatomy targets of the other
   topics. No absolute "vessel density" target without device, pattern, slab, projection and threshold rule.
7. Variation between scans has to be simulated (signal strength, focus, motion, noise), since it is as large as
   variation between people: repeatability CV 2.6-4.4 % against between-subject CV 4-9 %.
8. Artifacts belong in the dataset generator as documented, switchable augmentations with rates from healthy cohorts
   (motion lines in 16 % of scans, blink 10 %, defocus, shadow and tilt 2-4 % each, projection in 100 % of deep slabs),
   each with an exact label of where it acts.

## Appendix A. Key to the sources

According to PubMed (for every entry with a PMID); DOI links as returned by PubMed.

| Key | Read as | Citation | PMID | Link |
|---|---|---|---|---|
| AbuYaghi2022 | full text | Abu-Yaghi NE, Obiedat AF, AlNawaiseh TI, Hamad AM, Bani Ata BA, Quzli AA, AlRyalat SA. 2022. Optical Coherence Tomography Angiography in Healthy Adult Subjects: Normative Values, Frequency, and Impact of Artifacts. Biomed Res Int 2022:7286252 | 35295961 | https://doi.org/10.1155/2022/7286252 |
| AlSheikh2017 | abstract | Al-Sheikh M, Ghasemi Falavarjani K, Akil H, Sadda SR. 2017. Impact of image quality on OCT angiography based quantitative measurements. Int J Retina Vitreous 3:13 | 28515959 | https://doi.org/10.1186/s40942-017-0068-9 |
| An2018 | abstract | An D, Balaratnasingam C, Heisler M, Francke A, Ju M, McAllister IL, Sarunic M, Yu DY. 2018. Quantitative comparisons between optical coherence tomography angiography and matched histology in the human eye. Exp Eye Res 170:13-19 | 29448042 | https://doi.org/10.1016/j.exer.2018.02.006 |
| Aumann2019 | full text | Aumann S, Donner S, Fischer J, Mueller F. 2019. Optical Coherence Tomography (OCT): Principle and Technical Realization. Chapter 3, pp. 59-85, in: Bille JF (ed.) High Resolution Imaging in Microscopy and Ophthalmology: New Frontiers in Biomedical Optics. Springer, Cham (book DOI 10.1007/978-3-030-16638-0) | - | https://www.ncbi.nlm.nih.gov/books/NBK554044/ |
| Bernucci2018 | full text | Bernucci MT, Merkle CW, Srinivasan VJ. 2018. Investigation of artifacts in retinal and choroidal OCT angiography with a contrast agent. Biomed Opt Express 9(3):1020-1040 | 29541501 | https://doi.org/10.1364/BOE.9.001020 |
| Camino2016 | full text | Camino A, Zhang M, Gao SS, Hwang TS, Sharma U, Wilson DJ, Huang D, Jia Y. 2016. Evaluation of artifact reduction in optical coherence tomography angiography with real-time tracking and motion correction technology. Biomed Opt Express 7(10):3905-3915 | 27867702 | https://doi.org/10.1364/BOE.7.003905 |
| Cheng2015 | abstract | Cheng Y, Guo L, Pan C, Lu T, Hong T, Ding Z, Li P. 2015. Statistical analysis of motion contrast in optical coherence tomography angiography. J Biomed Opt 20(11):116004 | 26524681 | https://doi.org/10.1117/1.JBO.20.11.116004 |
| ChoiWJ2016 | full text | Choi WJ, Qin W, Chen CL, Wang J, Zhang Q, Yang X, Gao BZ, Wang RK. 2016. Characterizing relationship between optical microangiography signals and capillary flow using microfluidic channels. Biomed Opt Express 7(7):2709-28 | 27446700 | https://doi.org/10.1364/BOE.7.002709 |
| Chu2016 | full text | Chu Z, Lin J, Gao C, Xin C, Zhang Q, Chen CL, Roisman L, Gregori G, Rosenfeld PJ, Wang RK. 2016. Quantitative assessment of the retinal microvasculature using optical coherence tomography angiography. J Biomed Opt 21(6):66008 | 27286188 | https://doi.org/10.1117/1.JBO.21.6.066008 |
| Cole2017 | full text | Cole ED, Moult EM, Dang S, Choi W, Ploner SB, Lee B, Louzada R, Novais E, Schottenhamml J, Husvogt L, Maier A, Fujimoto JG, Waheed NK, Duker JS. 2017. The Definition, Rationale, and Effects of Thresholding in OCT Angiography. Ophthalmol Retina 1(5):435-447 | 29034359 | https://doi.org/10.1016/j.oret.2017.01.019 |
| Corvi2018 | abstract | Corvi F, Pellegrini M, Erba S, Cozzi M, Staurenghi G, Giani A. 2018. Reproducibility of Vessel Density, Fractal Dimension, and Foveal Avascular Zone Using 7 Different Optical Coherence Tomography Angiography Devices. Am J Ophthalmol 186:25-31 | 29169882 | https://doi.org/10.1016/j.ajo.2017.11.011 |
| Coscas2016 | abstract | Coscas F, Sellam A, Glacet-Bernard A, Jung C, Goudot M, Miere A, Souied EH. 2016. Normative Data for Vascular Density in Superficial and Deep Capillary Plexuses of Healthy Adults Assessed by Optical Coherence Tomography Angiography. Invest Ophthalmol Vis Sci 57(9):OCT211-23 | 27409475 | https://doi.org/10.1167/iovs.15-18793 |
| Durbin2017 | full text | Durbin MK, An L, Shemonski ND, Soares M, Santos T, Lopes M, Neves C, Cunha-Vaz J. 2017. Quantification of Retinal Microvascular Density in Optical Coherence Tomographic Angiography Images in Diabetic Retinopathy. JAMA Ophthalmol 135(4):370-376 | 28301651 | https://doi.org/10.1001/jamaophthalmol.2017.0080 |
| Enders2019 | full text | Enders C, Lang GE, Dreyhaupt J, Loidl M, Lang GK, Werner JU. 2019. Quantity and quality of image artifacts in optical coherence tomography angiography. PLoS One 14(1):e0210505 | 30682050 | https://doi.org/10.1371/journal.pone.0210505 |
| FDA2022 | full text | US Food and Drug Administration. 2022. 510(k) summary K222166, SOLIX (Optovue, Inc.), predicate Avanti K180660 | - | https://www.accessdata.fda.gov/cdrh_docs/pdf22/K222166.pdf |
| Gao2015 | full text | Gao SS, Liu G, Huang D, Jia Y. 2015. Optimization of the split-spectrum amplitude-decorrelation angiography algorithm on a spectral optical coherence tomography system. Opt Lett 40(10):2305-8 | 26393725 | https://doi.org/10.1364/OL.40.002305 |
| Gao2016 | full text | Gao SS, Jia Y, Liu L, Zhang M, Takusagawa HL, Morrison JC, Huang D. 2016. Compensation for Reflectance Variation in Vessel Density Quantification by Optical Coherence Tomography Angiography. Invest Ophthalmol Vis Sci 57(10):4485-92 | 27571015 | https://doi.org/10.1167/iovs.16-20080 |
| Garrity2017 | abstract | Garrity ST, Iafe NA, Phasukkijwatana N, Chen X, Sarraf D. 2017. Quantitative Analysis of Three Distinct Retinal Capillary Plexuses in Healthy Eyes Using Optical Coherence Tomography Angiography. Invest Ophthalmol Vis Sci 58(12):5548-5555 | 29075766 | https://doi.org/10.1167/iovs.17-22036 |
| GhasemiFalavarjani2017 | abstract | Ghasemi Falavarjani K, Al-Sheikh M, Akil H, Sadda SR. 2017. Image artefacts in swept-source optical coherence tomography angiography. Br J Ophthalmol 101(5):564-568 | 27439739 | https://doi.org/10.1136/bjophthalmol-2016-309104 |
| Gorczynska2016 | full text | Gorczynska I, Migacz JV, Zawadzki RJ, Capps AG, Werner JS. 2016. Comparison of amplitude-decorrelation, speckle-variance and phase-variance OCT angiography methods for imaging the human retina and choroid. Biomed Opt Express 7(3):911-42 | 27231598 | https://doi.org/10.1364/BOE.7.000911 |
| Hirano2018 | full text | Hirano T, Chanwimol K, Weichsel J, Tepelus T, Sadda S. 2018. Distinct Retinal Capillary Plexuses in Normal Eyes as Observed in Optical Coherence Tomography Angiography Axial Profile Analysis. Sci Rep 8(1):9380 | 29925927 | https://doi.org/10.1038/s41598-018-27536-5 |
| Holmen2020 | full text | Holmen IC, Konda SM, Pak JW, McDaniel KW, Blodi B, Stepien KE, Domalpally A. 2020. Prevalence and Severity of Artifacts in Optical Coherence Tomographic Angiograms. JAMA Ophthalmol 138(2):119-126 | 31804666 | https://doi.org/10.1001/jamaophthalmol.2019.4971 |
| Hormel2018 | full text | Hormel TT, Wang J, Bailey ST, Hwang TS, Huang D, Jia Y. 2018. Maximum value projection produces better en face OCT angiograms than mean value projection. Biomed Opt Express 9(12):6412-6424 | 31065439 | https://doi.org/10.1364/BOE.9.006412 |
| Hormel2021 | full text | Hormel TT, Huang D, Jia Y. 2021. Artifacts and artifact removal in optical coherence tomographic angiography. Quant Imaging Med Surg 11(3):1120-1133 | 33654681 | https://doi.org/10.21037/qims-20-730 |
| Huang2016 | abstract | Huang D, Jia Y, Gao SS, Lumbroso B, Rispoli M. 2016. Optical Coherence Tomography Angiography Using the Optovue Device. Dev Ophthalmol 56:6-12 | 27022989 | https://doi.org/10.1159/000442770 |
| Iafe2016 | abstract | Iafe NA, Phasukkijwatana N, Chen X, Sarraf D. 2016. Retinal Capillary Density and Foveal Avascular Zone Area Are Age-Dependent: Quantitative Analysis Using Optical Coherence Tomography Angiography. Invest Ophthalmol Vis Sci 57(13):5780-5787 | 27792812 | https://doi.org/10.1167/iovs.16-20045 |
| Jia2012 | full text | Jia Y, Tan O, Tokayer J, Potsaid B, Wang Y, Liu JJ, Kraus MF, Subhash H, Fujimoto JG, Hornegger J, Huang D. 2012. Split-spectrum amplitude-decorrelation angiography with optical coherence tomography. Opt Express 20(4):4710-25 | 22418228 | https://doi.org/10.1364/OE.20.004710 |
| Kamalipour2021 | full text | Kamalipour A, Moghimi S, Hou H, Penteado RC, Oh WH, Proudfoot JA, El-Nimri N, Ekici E, Rezapour J, Zangwill LM, Bowd C, Weinreb RN. 2021. OCT Angiography Artifacts in Glaucoma. Ophthalmology 128(10):1426-1437 | 33819524 | https://doi.org/10.1016/j.ophtha.2021.03.036 |
| Kashani2017 | full text | Kashani AH, Chen CL, Gahm JK, Zheng F, Richter GM, Rosenfeld PJ, Shi Y, Wang RK. 2017. Optical coherence tomography angiography: A comprehensive review of current methods and clinical applications. Prog Retin Eye Res 60:66-100 | 28760677 | https://doi.org/10.1016/j.preteyeres.2017.07.002 |
| Kim2016 | full text | Kim AY, Chu Z, Shahidzadeh A, Wang RK, Puliafito CA, Kashani AH. 2016. Quantifying Microvascular Density and Morphology in Diabetic Retinopathy Using Spectral-Domain Optical Coherence Tomography Angiography. Invest Ophthalmol Vis Sci 57(9):OCT362-70 | 27409494 | https://doi.org/10.1167/iovs.15-18904 |
| Kraker2020 | full text | Kraker JA, Omoba BS, Cava JA, Gilat Schmidt T, Chui TY, Rosen RB, Kim JE, Carroll J, Linderman RE. 2020. Assessing the Influence of OCT-A Device and Scan Size on Retinal Vascular Metrics. Transl Vis Sci Technol 9(11):7 | 33101784 | https://doi.org/10.1167/tvst.9.11.7 |
| Lauermann2018 | abstract | Lauermann JL, Woetzel AK, Treder M, Alnawaiseh M, Clemens CR, Eter N, Alten F. 2018. Prevalences of segmentation errors and motion artifacts in OCT-angiography differ among retinal diseases. Graefes Arch Clin Exp Ophthalmol 256(10):1807-1816 | 29982897 | https://doi.org/10.1007/s00417-018-4053-2 |
| Lei2017 | full text | Lei J, Durbin MK, Shi Y, Uji A, Balasubramanian S, Baghdasaryan E, Al-Sheikh M, Sadda SR. 2017. Repeatability and Reproducibility of Superficial Macular Retinal Vessel Density Measurements Using Optical Coherence Tomography Angiography En Face Images. JAMA Ophthalmol 135(10):1092-1098 | 28910435 | https://doi.org/10.1001/jamaophthalmol.2017.3431 |
| Li2018 | full text | Li XX, Wu W, Zhou H, Deng JJ, Zhao MY, Qian TW, Yan C, Xu X, Yu SQ. 2018. A quantitative comparison of five optical coherence tomography angiography systems in clinical performance. Int J Ophthalmol 11(11):1784-1795 | 30450309 | https://doi.org/10.18240/ijo.2018.11.09 |
| Lim2018 | full text | Lim HB, Kim YW, Kim JM, Jo YJ, Kim JY. 2018. The Importance of Signal Strength in Quantitative Assessment of Retinal Vessel Density Using Optical Coherence Tomography Angiography. Sci Rep 8(1):12897 | 30150636 | https://doi.org/10.1038/s41598-018-31321-9 |
| Linderman2017 | abstract | Linderman R, Salmon AE, Strampe M, Russillo M, Khan J, Carroll J. 2017. Assessing the Accuracy of Foveal Avascular Zone Measurements Using Optical Coherence Tomography Angiography: Segmentation and Scaling. Transl Vis Sci Technol 6(3):16 | 28616362 | https://doi.org/10.1167/tvst.6.3.16 |
| Magrath2017 | abstract | Magrath GN, Say EAT, Sioufi K, Ferenczy S, Samara WA, Shields CL. 2017. VARIABILITY IN FOVEAL AVASCULAR ZONE AND CAPILLARY DENSITY USING OPTICAL COHERENCE TOMOGRAPHY ANGIOGRAPHY MACHINES IN HEALTHY EYES. Retina 37(11):2102-2111 | 27997512 | https://doi.org/10.1097/IAE.0000000000001458 |
| Mao2025 | abstract | Mao J, Su H, Xue P, Ling Y. 2025. Monte Carlo-based realistic simulation of optical coherence tomography angiography. Biomed Opt Express 16(1):142-158 | 39816137 | https://doi.org/10.1364/BOE.540916 |
| Mihailovic2019 | abstract | Mihailovic N, Lauermann JL, Schubert F, Lahme L, Treder M, Alten F, Eter N, Alnawaiseh M. 2019. [Expression of Motion Artifacts in OCT-Angiography Imaging in Healthy Subjects Using Two Different Devices]. Klin Monbl Augenheilkd 236(9):1115-1121 | 30939622 | https://doi.org/10.1055/a-0838-5880 |
| Mo2016 | full text | Mo S, Krawitz B, Efstathiadis E, Geyman L, Weitz R, Chui TY, Carroll J, Dubra A, Rosen RB. 2016. Imaging Foveal Microvasculature: Optical Coherence Tomography Angiography Versus Adaptive Optics Scanning Light Ophthalmoscope Fluorescein Angiography. Invest Ophthalmol Vis Sci 57(9):OCT130-40 | 27409463 | https://doi.org/10.1167/iovs.15-18932 |
| Munk2017 | full text | Munk MR, Giannakaki-Zimmermann H, Berger L, Huf W, Ebneter A, Wolf S, Zinkernagel MS. 2017. OCT-angiography: A qualitative and quantitative comparison of 4 OCT-A devices. PLoS One 12(5):e0177059 | 28489918 | https://doi.org/10.1371/journal.pone.0177059 |
| Pappelis2019 | full text | Pappelis K, Jansonius NM. 2019. Quantification and Repeatability of Vessel Density and Flux as Assessed by Optical Coherence Tomography Angiography. Transl Vis Sci Technol 8(3):3 | 31106031 | https://doi.org/10.1167/tvst.8.3.3 |
| Ploner2016 | full text | Ploner SB, Moult EM, Choi W, Waheed NK, Lee B, Novais EA, Cole ED, Potsaid B, Husvogt L, Schottenhamml J, Maier A, Rosenfeld PJ, Duker JS, Hornegger J, Fujimoto JG. 2016. TOWARD QUANTITATIVE OPTICAL COHERENCE TOMOGRAPHY ANGIOGRAPHY: Visualizing Blood Flow Speeds in Ocular Pathology Using Variable Interscan Time Analysis. Retina 36 Suppl 1(Suppl 1):S118-S126 | 28005670 | https://doi.org/10.1097/IAE.0000000000001328 |
| Rabiolo2018 | full text | Rabiolo A, Gelormini F, Sacconi R, Cicinelli MV, Triolo G, Bettin P, Nouri-Mahdavi K, Bandello F, Querques G. 2018. Comparison of methods to quantify macular and peripapillary vessel density in optical coherence tomography angiography. PLoS One 13(10):e0205773 | 30335815 | https://doi.org/10.1371/journal.pone.0205773 |
| Richter2020 | full text | Richter D, Fard AM, Straub J, Wei W, Zhang Q, Wang RK. 2020. Relative retinal flow velocity detection using optical coherence tomography angiography imaging. Biomed Opt Express 11(11):6710-6720 | 33282519 | https://doi.org/10.1364/BOE.408481 |
| Rocholz2019 | full text | Rocholz R, Corvi F, Weichsel J, Schmidt S, Staurenghi G. 2019. OCT Angiography (OCTA) in Retinal Diagnostics. Chapter 6, pp. 135-160, in: Bille JF (ed.) High Resolution Imaging in Microscopy and Ophthalmology: New Frontiers in Biomedical Optics. Springer, Cham | 32091844 | https://doi.org/10.1007/978-3-030-16638-0_6 |
| RocholzTutorial2018 | full text | Rocholz R, Teussink MM, Dolz-Marco R, Holzhey C, Dechent JF, Tafreshi A, Schulz S. 2018. SPECTRALIS optical coherence tomography angiography (OCTA): principles and clinical applications. Heidelberg Engineering Academy tutorial (white paper) | - | https://www.academy.heidelbergengineering.com/hedata/e-learning/Totara/Dateien/pdf-tutorials/210111-001_SPECTRALIS%20OCTA%20-%20Principles%20and%20Clinical%20Applications_EN.pdf |
| Rosenfeld2016 | abstract | Rosenfeld PJ, Durbin MK, Roisman L, Zheng F, Miller A, Robbins G, Schaal KB, Gregori G. 2016. ZEISS Angioplex™ Spectral Domain Optical Coherence Tomography Angiography: Technical Aspects. Dev Ophthalmol 56:18-29 | 27023249 | https://doi.org/10.1159/000442773 |
| Samara2015 | abstract | Samara WA, Say EA, Khoo CT, Higgins TP, Magrath G, Ferenczy S, Shields CL. 2015. CORRELATION OF FOVEAL AVASCULAR ZONE SIZE WITH FOVEAL MORPHOLOGY IN NORMAL EYES USING OPTICAL COHERENCE TOMOGRAPHY ANGIOGRAPHY. Retina 35(11):2188-95 | 26469536 | https://doi.org/10.1097/IAE.0000000000000847 |
| Sampson2022 | full text | Sampson DM, Dubis AM, Chen FK, Zawadzki RJ, Sampson DD. 2022. Towards standardizing retinal optical coherence tomography angiography: a review. Light Sci Appl 11(1):63 | 35304441 | https://doi.org/10.1038/s41377-022-00740-9 |
| Say2017 | abstract | Say EAT, Ferenczy S, Magrath GN, Samara WA, Khoo CTL, Shields CL. 2017. IMAGE QUALITY AND ARTIFACTS ON OPTICAL COHERENCE TOMOGRAPHY ANGIOGRAPHY: Comparison of Pathologic and Paired Fellow Eyes in 65 Patients With Unilateral Choroidal Melanoma Treated With Plaque Radiotherapy. Retina 37(9):1660-1673 | 27893622 | https://doi.org/10.1097/IAE.0000000000001414 |
| Schmidt2019 | full text | Schmidt TG, Linderman RE, Strampe MR, Chui TYP, Rosen RB, Carroll J. 2019. The Utility of Frame Averaging for Automated Algorithms in Analyzing Retinal Vascular Biomarkers in AngioVue OCTA. Transl Vis Sci Technol 8(1):10 | 30687581 | https://doi.org/10.1167/tvst.8.1.10 |
| Shahlaee2016 | abstract | Shahlaee A, Samara WA, Hsu J, Say EA, Khan MA, Sridhar J, Hong BK, Shields CL, Ho AC. 2016. In Vivo Assessment of Macular Vascular Density in Healthy Human Eyes Using Optical Coherence Tomography Angiography. Am J Ophthalmol 165:39-46 | 26921803 | https://doi.org/10.1016/j.ajo.2016.02.018 |
| Spaide2015 | full text | Spaide RF, Fujimoto JG, Waheed NK. 2015. IMAGE ARTIFACTS IN OPTICAL COHERENCE TOMOGRAPHY ANGIOGRAPHY. Retina 35(11):2163-80 | 26428607 | https://doi.org/10.1097/IAE.0000000000000765 |
| Spaide2018 | full text | Spaide RF, Fujimoto JG, Waheed NK, Sadda SR, Staurenghi G. 2018. Optical coherence tomography angiography. Prog Retin Eye Res 64:1-55 | 29229445 | https://doi.org/10.1016/j.preteyeres.2017.11.003 |
| SpaideCurcio2017 | abstract | Spaide RF, Curcio CA. 2017. Evaluation of Segmentation of the Superficial and Deep Vascular Layers of the Retina by Optical Coherence Tomography Angiography Instruments in Normal Eyes. JAMA Ophthalmol 135(3):259-262 | 28097291 | https://doi.org/10.1001/jamaophthalmol.2016.5327 |
| Stanga2016 | abstract | Stanga PE, Tsamis E, Papayannis A, Stringa F, Cole T, Jalil A. 2016. Swept-Source Optical Coherence Tomography Angio™ (Topcon Corp, Japan): Technology Review. Dev Ophthalmol 56:13-7 | 27023108 | https://doi.org/10.1159/000442771 |
| Su2016 | full text | Su JP, Chandwani R, Gao SS, Pechauer AD, Zhang M, Wang J, Jia Y, Huang D, Liu G. 2016. Calibration of optical coherence tomography angiography with a microfluidic chip. J Biomed Opt 21(8):86015 | 27557344 | https://doi.org/10.1117/1.JBO.21.8.086015 |
| Tan2015 | abstract | Tan PE, Balaratnasingam C, Xu J, Mammo Z, Han SX, Mackenzie P, Kirker AW, Albiani D, Merkur AB, Sarunic MV, Yu DY. 2015. Quantitative Comparison of Retinal Capillary Images Derived By Speckle Variance Optical Coherence Tomography With Histology. Invest Ophthalmol Vis Sci 56(6):3989-96 | 26098464 | https://doi.org/10.1167/iovs.14-15879 |
| Tokayer2013 | full text | Tokayer J, Jia Y, Dhalla AH, Huang D. 2013. Blood flow velocity quantification using split-spectrum amplitude-decorrelation angiography with optical coherence tomography. Biomed Opt Express 4(10):1909-24 | 24156053 | https://doi.org/10.1364/BOE.4.001909 |
| Uji2017 | abstract | Uji A, Balasubramanian S, Lei J, Baghdasaryan E, Al-Sheikh M, Sadda SR. 2017. Impact of Multiple En Face Image Averaging on Quantitative Assessment from Optical Coherence Tomography Angiography Images. Ophthalmology 124(7):944-952 | 28318637 | https://doi.org/10.1016/j.ophtha.2017.02.006 |
| XiaHua2023 | full text | Xia F, Hua R. 2023. The Latest Updates in Swept-Source Optical Coherence Tomography Angiography. Diagnostics (Basel) 14(1):47 | 38201356 | https://doi.org/10.3390/diagnostics14010047 |
| Yao2021 | full text | Yao X, Ke M, Ho Y, Lin E, Wong DWK, Tan B, Schmetterer L, Chua J. 2021. Comparison of retinal vessel diameter measurements from swept-source OCT angiography and adaptive optics ophthalmoscope. Br J Ophthalmol 105(3):426-431 | 32461263 | https://doi.org/10.1136/bjophthalmol-2020-316111 |
| You2019 | abstract | You QS, Chan JCH, Ng ALK, Choy BKN, Shih KC, Cheung JJC, Wong JKW, Shum JWH, Ni MY, Lai JSM, Leung GM, Cheung CMG, Wong TY, Wong IYH. 2019. Macular Vessel Density Measured With Optical Coherence Tomography Angiography and Its Associations in a Large Population-Based Study. Invest Ophthalmol Vis Sci 60(14):4830-4837 | 31747685 | https://doi.org/10.1167/iovs.19-28137 |
| Yu2019 | full text | Yu JJ, Camino A, Liu L, Zhang X, Wang J, Gao SS, Jia Y, Huang D. 2019. Signal Strength Reduction Effects in OCT Angiography. Ophthalmol Retina 3(10):835-842 | 31257069 | https://doi.org/10.1016/j.oret.2019.04.029 |
| YuJ2015 | full text | Yu J, Jiang C, Wang X, Zhu L, Gu R, Xu H, Jia Y, Huang D, Sun X. 2015. Macular perfusion in healthy Chinese: an optical coherence tomography angiogram study. Invest Ophthalmol Vis Sci 56(5):3212-7 | 26024105 | https://doi.org/10.1167/iovs.14-16270 |
| ZhangA2015 | full text | Zhang A, Zhang Q, Chen CL, Wang RK. 2015. Methods and algorithms for optical coherence tomography-based angiography: a review and comparison. J Biomed Opt 20(10):100901 | 26473588 | https://doi.org/10.1117/1.JBO.20.10.100901 |
| ZhangM2016 | full text | Zhang M, Hwang TS, Campbell JP, Bailey ST, Wilson DJ, Huang D, Jia Y. 2016. Projection-resolved optical coherence tomographic angiography. Biomed Opt Express 7(3):816-28 | 27231591 | https://doi.org/10.1364/BOE.7.000816 |

## Appendix B. Working notes, one block per source, in the order read

These blocks are the record of what was read where. Statements in sections 1 to 7 rest on them.

### Jia Y et al. 2012, Opt Express 20:4710 (SSADA, original) - FT (PMC3381646), doi 10.1364/OE.20.004710
- Research swept-source system: 1050 nm, 100 kHz, axial resolution 5.3 um (FWHM amplitude), calculated spot 18 um FWHM on
  the retina, 200 A-scans x 200 B-scan positions over 3 x 3 mm (15 um per pixel), N = 8 repeated B-scans per position
  ("M-B-scan mode"), 3.2 s per volume; B-scan interval 2 ms (200 A-scans at 100 kHz) (Sec. 2; Sec. 7 "interframe time
  delay (0.002 sec)").
- What is computed (Eq. 4, full spectrum): Dbar(x,z) = 1 - 1/(N-1) * sum_n [ A_n A_{n+1} / (0.5 A_n^2 + 0.5 A_{n+1}^2) ],
  A = OCT amplitude; SSADA (Eq. 6) averages the same ratio over M = 4 spectral bands (each band has lower axial resolution,
  so the resolution cell becomes about isotropic, ~18 um). Value in [0, 1]: 0 = no change, 1 = full decorrelation.
- Noise suppression (Sec. 4.1): decorrelation set to ZERO where the mean amplitude is below threshold = mean background
  + 2 SD (beam blocked). (Sec. 4.2) a decorrelation frame whose MEDIAN decorrelation (30 pixels below ILM) exceeds 0.15
  (= mean + 2 SD of the medians) is thrown out as bulk motion (saccade), the rest averaged.
- En face image (Sec. 4.3): MAXIMUM decorrelation along z within the slab (retina = above RPE; choroid = below).
- Speed (Sec. 7): "In theory the saturation velocity should be approximately the size of the resolution cell (0.018 mm)
  divided by the interframe time delay (0.002 sec), or 9 mm/sec"; minimum detectable speed set by the decorrelation noise
  floor of static tissue; capillary flow quoted as 0.5-2 mm/s (their refs 52, 53) and is detected. Equal sensitivity to
  transverse and axial flow claimed for the isotropic cell.
- Statistics inside the FAZ, n = 6 eyes of 3 healthy subjects (Table 1, on max-projection en face images): decorrelation
  signal-to-noise ratio DSNR = (mean parafoveal annulus 0.65-1.0 mm - mean FAZ r<0.3 mm) / SD(FAZ): full spectrum
  3.30 +/- 0.81, pixel averaging 4.57 +/- 1.08, split spectrum 6.78 +/- 0.82. Vascular connectivity (connected skeleton
  pixels / all skeleton pixels after a fixed threshold): 0.61 +/- 0.08, 0.70 +/- 0.06, 0.82 +/- 0.07. "There were some
  disconnected apparent flow pixels within the foveal avascular zone due to noise".
- Projection artifact described (Sec. 5.1, 5.2, 7): flow of superficial vessels projects onto deeper reflective layers
  (IPL/OPL, RPE); "vessels seem thicker than they should be" in cross-section; FAZ "approximately 600 um diameter".
- Fixed-pattern horizontal line artifact from the swept laser noted (Fig. 4 caption).

### Tokayer J et al. 2013, Biomed Opt Express 4:1909 (SSADA flow phantom) - FT via WebFetch of PMC3799655 (verbatim extracts; figures not read)
- Bench SD-OCT at 840 nm (49 nm bandwidth), 17 kHz (56 us per A-scan), FWHM axial 6.5 um, FWHM transverse 11.8 um (Sec. 3;
  Sec. 2.1 says 20 um spot). Phantom: glass capillary, inner diameter 200 um, HUMAN BLOOD driven by a syringe pump; five
  preset flow rates x five Doppler angles; M = 5 split spectra (Sec. 2-3).
- Decorrelation rises linearly with speed and then saturates: asymptote ("complete decorrelation value") 0.21; saturation
  threshold set at 85 % = 0.18 (Sec. 4.2). Intercept = decorrelation noise floor about 0.08 (Sec. 4.3, 5.1).
- Linear model (Eq. 7): D(v, dt) = 0.24 * dt[ms] * v[mm/s] + 0.08; inverse (Eq. 8): v = 4.17 * (D - 0.08) / dt. Table 1
  slopes: dt 0.056 ms -> 0.0162 s/mm; 0.122 -> 0.0294; 0.168 -> 0.0434; 0.244 -> 0.0564; 0.280 -> 0.0704 (R2 0.76-0.95).
- Saturation: RBC displacement to saturate dx_SAT = 0.417 um (Sec. 5.1), i.e. about half a wavelength, NOT the beam width.
  Table 2 saturation speed: dt 0.056 ms -> 7.4 mm/s; 0.112 -> 3.7; 0.168 -> 2.5; 0.224 -> 1.8; 0.280 -> 1.5 mm/s.
  For dt = 2.0 ms (the M-B scan of the 100 kHz system of Jia 2012): "the saturation velocity is vSAT = 0.2 mm/s (0.3 mm/sec
  if adjusted for the longer wavelength of 1050 nm)" (Sec. 5.4). Capillary speeds quoted as 0.4-3.0 mm/s, so "a time
  separation less than dt = 139 us" (1.4 MHz A-scan rate) would be needed to stay linear (Sec. 5.4).
  => at clinical interscan times (2-5 ms) the SSADA value of every perfused retinal vessel is SATURATED: the image says
  "flow / no flow", not speed. This contradicts the 9 mm/s estimate in Jia 2012 Sec. 7 (beam width / interscan time);
  the phantom result is the measured one.
- Angle: decorrelation rose from about 0.144 (near perpendicular) to 0.159 at a Doppler angle of 30 deg (+9.9 %),
  constant below 10 deg, plateau above 20 deg (Sec. 4.1); "+23 % over an angular range of 18 deg" in another data set
  (Sec. 5.3). So SSADA is nearly, not exactly, independent of orientation relative to the beam.

### Su JP et al. 2016, J Biomed Opt 21:086015 (commercial AngioVue on a microfluidic chip) - FT via WebFetch of PMC4995373 (verbatim extracts; plots not read)
- Device: Optovue Avanti RTVue XR, 70 kHz, axial 5 um in tissue, lateral 14.6 um (1/e^2 diameter; FWHM 8.6 um, knife edge,
  Appendix), 304 A-scans x 304 B-scan positions, TWO B-scans per position "about 5 ms" apart (Sec. 2.3-2.4). Scan areas on
  the bench 3.5, 5.3, 7 mm, steps 11.51, 17.43, 23.03 um ("undersampling", ideal step 7-8 um; Sec. 4).
- Phantom: PDMS/glass channels 17 um high, 8-64 um wide (8 um forces RBCs single file), HUMAN BLOOD at 40 % haematocrit;
  speeds from microscope video (Sec. 2.2-2.5).
- Measurement: en face MAXIMUM decorrelation projection; pixels above half-maximum across the channel averaged (Sec. 2.4).
- Static values (Sec. 3.1): blood with pump off (Brownian motion) 0.036 +/- 0.0045 (range 0.0332-0.0435); static paper
  0.030 +/- 0.0047. These are the noise floor of the device's decorrelation value (compare 0.08 in Tokayer's bench system).
- Speed (Eq. 1): D = (Dsat - D_Brownian) * (1 - exp(-3 V / Vsat)) + D_Brownian. Table 1 (width um: Dsat, Vsat mm/s):
  8: 0.278, 7.92; 12: 0.303, 5.85; 24: 0.338, 4.23; 32: 0.342, 5.46; 64: 0.362, 5.67. Vsat = 5.83 +/- 1.33 mm/s "with no
  apparent correlation with channel width" (Vsat is where 95 % of Dsat is reached; the e-folding speed is Vsat/3 = 1.9 mm/s).
- Width (Eq. 5, Table 2): Dsat follows the overlap of a Gaussian beam with a rectangular channel (error function), plus a
  background term B; plateau Dsm = 0.37 / 0.33 / 0.31 and B = 0.32 / 0.47 / 0.63 for the 3.5 / 5.3 / 7 mm patterns (the
  coarser the sampling the lower the plateau). "approximately linear with the channel width when the channel width is
  smaller than the OCT beam spot diameter" (Sec. 3.2).
- Authors' reading (abstract, Sec. 4): "decorrelation values (flow signal) in capillary networks would be proportional to
  both flow velocity and vessel caliber but would be capped at a saturation value in larger blood vessels"; "The different
  SSADA values shown in these large vessels are mainly due to the vessel size difference instead of flow speed difference";
  "SSADA can detect capillaries, which are smaller than the lateral resolution of the system" and they look wider than
  they are.
- DISAGREEMENT with Tokayer 2013 / Choi WJ 2016 on the saturation speed at clinical interscan times: 5.8 mm/s here
  (blood, 17 um deep channels, commercial pipeline, 5 ms) against 0.2-0.3 mm/s extrapolated there (blood in a 200 um tube,
  bench system; Intralipid in 40 um deep channels). Possible reasons: in wide or deep channels shear moves scatterers
  relative to each other by a fraction of a wavelength within the voxel (fast decorrelation), in a thin single-file
  channel the cells must be replaced in the beam (displacement of the order of the beam, 5.8 mm/s x 5 ms = 29 um = two
  beam diameters); different definitions of saturation (95 % here, 85 % in Tokayer). Unresolved; see section 3.

### Choi WJ et al. 2016, Biomed Opt Express 7:2709 (OMAG, microfluidic) - FT via WebFetch of PMC4948624 (first 100,000 characters; plots not read)
- Bench SD-OCT 820 nm (120 nm bandwidth), 140 kHz, axial ~3 um in air, lateral ~9 um; 400 A-lines per B-scan, 200 repeats,
  inter-frame 4 ms (250 frames/s) and shorter M-mode intervals (Sec. 3.1-3.2).
- OMAG value = magnitude of the complex difference of repeated B-scans, I = |A(t+dT) - A(t)| (Eq. 2). Model (Eq. 9):
  I ~ [0.89 N (alpha_t + alpha_t+dT)] * [1 - sqrt(exp(-(8/6)(2 pi/lambda0)^2 <V^2> dT^2)) cos(dphi)], N = scatterers per voxel.
  Consequence: unsaturated -> signal follows flux (concentration x speed); saturated -> proportional to the number of
  scatterers in the voxel (to the square root of concentration in the simulation), independent of speed (Sec. 2.2, 5.1).
- Channels 40 um high, 15/30/60/120 um wide, 5 % INTRALIPID (not blood), 0.5-8 mm/s (Sec. 3.3, 4.2).
- Saturation speed (Table 2, 820 nm): dT 0.05 ms -> 7.5 mm/s; 0.11 -> 3.7; 0.16 -> 2.6; 0.22 -> 1.8; 0.28 -> 1.3 mm/s;
  "fully saturated for all the velocities (0.1 mm/s to 8.0 mm/s) at a time scale beyond 3 ms"; clinical 3.8 ms: "the
  saturation velocity is smaller than 0.3 mm/s for a center wavelength of 840 nm"; capillary RBC speeds 0.3-3.3 mm/s, so
  "the OMAG signal could be saturated even at the smallest vessels" (Sec. 5.4).
- Channel size: channels differing "up to 700 %" in width gave OMAG signals differing "less than 20 %" (Sec. 4.4).
- Caveat by the authors: Intralipid particles (214 nm) are far smaller than RBCs (Sec. 5.3).

### Spaide RF, Fujimoto JG, Waheed NK, Sadda SR, Staurenghi G. 2018, Prog Retin Eye Res 64:1-55 (review) - FT (PMC6404988), sections 4-7 read in full
(Review; used for how commercial instruments work in general. Values are the reviewers' statements, SEC unless a primary is named.)
- Acquisition (Sec. 4.1): commercial SD-OCT 70-85 kHz, SS-OCT 100 kHz; fly-back 10-20 % of the B-scan time; interscan time =
  B-scan time + fly-back; "two to four repeated B-scans (although the Heidelberg Spectralis uses a larger number)".
- Interscan time (Sec. 4.2): "Commercial instruments have interscan times of 4-5 ms, while high speed research instruments can
  have interscan times of 1.5 ms or less".
- Resolution (Sec. 4.3): commercial OCTA "between 5 and 10 um in the axial direction, and ~20 um in the transverse direction
  (... full-width-at-half-maximum, in tissue)". Repeated B-scans are registered (rigid or non-rigid) before OCTA is computed;
  only in-plane motion can be corrected; the largest bulk motion is axial.
- Meaning of the value (Sec. 4.4, 4.6): "at flow speeds of 1 mm/s, erythrocytes will move 5 um in an interscan time of 5 ms.
  The typical OCT beam is 20 um"; with only 2-4 repeats "the majority of OCTA methods simply detect the presence or absence
  of flow above a sensitivity threshold ... a nearly binary representation of flow information"; sigmoid relation of signal
  to speed, normalised 0-1, sensitivity limit set by interscan time and background noise, saturation above a "fastest
  distinguishable flow". VISTA: 1.5 ms shows fewer (only faster) capillaries than 3 ms (Fig. 4).
- Threshold masking (Sec. 4.7): OCTA pixels whose OCT signal is below an empirical, manufacturer-specific threshold are set to
  black -> "attenuation artifact" (flow present but not shown; under floaters, drusen, in the lumen of large fast vessels
  through fringe washout: "the inner portions of large vessels show little or no reflectivity ... the image appears dark
  even if there is flow" - said of choroidal vessels). Without masking, noise in vitreous gives high false OCTA signal.
- Projection (Sec. 5.1): "A common method is to poll columns of voxels and display the brightest voxel" (maximum intensity
  projection: shows small vessels, sensitive to noise/outliers); mean projection less noisy "but does not show small vessels
  well ... the contribution ... by flow in a small vessel may be only one voxel in a column of many"; histogram-based
  projections also used. Slabs are often defined by OFFSETS from segmented boundaries, not by anatomical layers; "many
  manufacturers incorrectly segment the vascular layers adjacent to the fovea (Spaide and Curcio 2017)".
- Artifacts (Sec. 7): low signal strength -> more "snow"; devices hide noise and with it small vessels (7.1). Floaters:
  local shadow, flow not visible (7.2). Eye motion: saccades, drift up to 3 deg/s in poor fixators (7.3). Tracking: all
  manufacturers; Spectralis SLO, Cirrus line-scan SLO, Optovue and Topcon infrared fundus camera; rescanning leaves
  stitches; orthogonal-scan software correction (Kraus 2012/2014) leaves rectangular gaps, "quilting" and "vascular
  doubling" (7.3.1). Projection tails (7.5): "nearly every OCTA image exhibits these projection artifacts"; screens are the
  plexiform layers and the RPE; slab subtraction "removes the bright projections, but replaces them with dark versions of
  the vessels"; PR-OCTA keeps the in-situ peak along each A-scan and zeroes deeper voxels. Segmentation errors are "the most
  important set of artifacts" in disease and high myopia (7.6).

### Spaide RF, Fujimoto JG, Waheed NK. 2015, Retina 35:2163-80 (artifact taxonomy) - FT (PMC4712934, author manuscript)
(Descriptive paper, no prevalence numbers; the source of the terms white line, quilting, doubling, stretching.)
- Acquisition: B-scans repeated "2 to 5 times"; a 70 kHz SD-OCT acquires 300 x 300 positions twice (90,000 A-scans x 2) in
  about 3 s; each B-scan (300 A-scans) takes about 5 ms, so "the time between scans is ~0.005 seconds"; "3 x 3 mm2 area with
  0.01 mm A-scan density" is the commercial compromise ("How fast is fast?").
- Capillary flow "on the order of 1.5 to approximately 3 mm/sec" (their refs 21, 22), single file: to see ~2 mm/s the
  system must detect 10 um of movement in 5 ms.
- Brightness against calibre and apparent width: "relatively low decorrelation values from slow flows are rendered as bright
  pixels ... faster flow ... also rendered as bright"; "the larger and smaller vessels which have different flows, exhibit
  equivalent brightness" (Fig. 20); "When the beam is scanned across the eye, flow signal can be detected even if the beam is
  not centered on the vessel. Given that the beam has a finite width and the flow representation saturates at a relatively
  low rate, vessels will be represented with a larger diameter than they really are. The widening can be thought of as a
  convolution function which will affect the diameter, proportionately, for smaller vessels more than larger ones" (Fig. 21).
- Intermittence: slow or pulsatile flow can fall below the sensitivity threshold in one interval and be detected in another
  (microaneurysms appear and vanish between successive scans, Fig. 22).
- Projection: "nearly always present and appear in any structure that is located below vasculature"; cites Snodderly: "45 %
  of photons passing through the perifoveal macula go through a blood vessel, and around the nerve ... approximately 70 %",
  so subtracting the superficial image from deeper slabs alters a large share of pixels (dark vessel shadows, Fig. 6C).
- Motion: axial pulsation with heartbeat, breathing, tremor, microsaccades -> raised decorrelation of the whole B-scan; a
  microsaccade gives "large decorrelation for one or more adjacent B-scans, producing a white line artifact"; a shift of
  fixation shears the image or loses a strip of fundus. Orthogonal-scan registration (Kraus) can leave "loss of detail ...
  despite a high signal score, doubling of the retinal vessels (Fig. 14), stretching defects (Fig. 15), and a crisscross
  defect that looks like a quilt (Fig. 16)".
- Masking: thresholding deletes OCTA from low-signal regions (floaters, deep choroid).

### Kamalipour A et al. 2021, Ophthalmology 128:1426-37 (artifact prevalence, AngioVue) - FT (PMC8463411, author manuscript)
- 5263 OCTA images of 649 eyes of 368 people (healthy, glaucoma suspect, glaucoma; so OLDER and partly diseased), Optovue
  Avanti AngioVue; scan types: macula 3x3 and 6x6 mm non-HD (304 x 304), macula 6x6 mm HD (400 x 400), ONH 4.5x4.5 mm
  non-HD and HD; horizontal + vertical volumes merged. Superficial slab: "from the ILM to 10 um below the inner plexiform
  layer" (as written; other sources give ILM to IPL - 10 um for the 2017 software); RPC slab: ILM to posterior RNFL.
- Poor quality (QS < 4 or a severe artifact) in 33.9 % of all images; in images of HEALTHY eyes 16.4 % (109/663), glaucoma
  41.1 %; by scan type 3x3 non-HD 44.4 %, 6x6 non-HD 32.1 %, 6x6 HD 32.1 %, ONH 27-29 % ("Differences ..." section).
- "Severe" = more than 10 % of B-scans affected (movement, defocus, shadow, decentration, segmentation) or more than 5 %
  (blink, Z offset) (Table 1). Among images with QS >= 4 (Table 5, N (%)):
  scan | QS<4 | shadow | eye movement | defocus | segm. (corrected / not) | decentration | blink | Z offset | none | 1 | >1
  3x3 non-HD | 19.8 | 3.5 | 20.8 | 10.7 | 4.5 / 3.9 | 5.3 | 1.4 | 0.4 | 69.3 | 18.9 | 11.8
  6x6 non-HD | 13.8 | 6.4 | 10.5 | 8.6 | 11.0 / 3.4 | 3.4 | 0.5 | 1.2 | 78.8 | 12.2 | 9.1
  6x6 HD     | 17.4 | 4.4 | 11.2 | 4.7 | 9.8 / 3.5 | 2.7 | 0.8 | 0.8 | 82.2 | 11.3 | 6.5
  overall    | 13.7 | 5.4 | 10.6 | 9.6 | 7.6 / 5.4 | 4.1 | 1.2 | 1.4 | 76.6 | 13.6 | 9.8
  In healthy eyes the commonest severe artifact was eye movement, 5.5 % of images.
- Definitions useful for simulation (Table 1): eye movement = "thin horizontal or vertical white lines ... with interruption,
  displacement, doubling or ghosting of vessels, and/or quilting"; blink = "total loss of reflectance intensity in an area
  of adjacent B-scans ... horizontal or vertical black lines"; defocus = lower reflectance and loss of small-vessel detail
  over the whole image; shadow = dark isolated areas (floaters, corneal opacity); Z offset = loss of the peripheral borders
  of B-scans; decentration.
- Effect on the metric: 85 poor/good image pairs after recapture: global vessel density differed by 8 % on average (95 % CI
  7-10 %); 38 % of pairs differed by 10 % or more. Device quality score: AUC 0.65 (QS) and 0.70 (SSI) for good quality.
- Absence of eye tracking, older age, male sex, macular (vs ONH) scan raised the odds of poor quality.

### Holmen IC et al. 2020, JAMA Ophthalmol 138:119-126 (artifact prevalence and severity) - FT via WebFetch of PMC6902206 (text and table; Figure 3 not read)
- NOT healthy eyes: 406 images of 234 untreated eyes with DIABETIC RETINOPATHY (a trial reading centre); Zeiss Cirrus 5000
  AngioPlex (187 images; 245 x 245 for 3x3 mm, 350 x 350 for 6x6 mm) and Optovue Avanti RTVue XR (219 images; 304 x 304 for
  3x3 and 6x6, 400 x 400 for HD 6x6). Use as an upper bound for healthy eyes.
- Severity scale: 1 = mild, fewer than 1 % of B-scans affected; 2 = moderate; 3 = severe, more than 10 % of B-scans in the
  centre/inner subfield affected (Methods).
- Any artifact 395/406 (97.3 %); severe artifact 217 (53.5 %). Any severity: eye movement 378 (93.1 %), defocus 304
  (74.9 %), shadow 253 (62.3 %), tilt 205 (50.5 %), Z offset 178 (43.8 %), refraction shift 129 (31.8 %), segmentation error
  100 (24.6 %), decentration 87 (21.4 %), projection (into the graded slab) 27 (6.7 %); blink, stretch, edge duplication,
  loss of signal below 1 % each.
- Severe, 3x3 vs 6x6 mm: movement 23.2 % vs 9.9 %; defocus 16.2 vs 24.9; shadow 21.1 vs 30.8; tilt 0.5 vs 10.9; Z offset
  7.6 vs 0.5; decentration 17.3 vs 1.8; segmentation 1.6 vs 3.2 (Table). Mild/moderate movement 71.9 % vs 81.4 %.
- By device: severe in 48.6 % (Zeiss; commonest shadow 25.7 %, movement 19.8 %) and 57.5 % (Optovue; defocus 28.7 %, shadow
  26.9 %). Device quality scores: Optovue SSI 59.4 +/- 12.0, SQ 6.39 +/- 2.08; Zeiss signal strength 7.81 +/- 1.94.

### Enders C et al. 2019, PLoS One 14:e0210505 (artifact frequency, Cirrus AngioPlex 8x8 mm) - FT (PMC6347178)
- 75 eyes of 75 patients, age 66 +/- 16 (24-94); only 6 without retinal disease; Cirrus HD-OCT 5000 AngioPlex (68 kHz,
  FastTrac, OMAGc), 8 x 8 mm; scans with signal strength below 6 excluded.
- Projection artifacts 75/75 (in every slab below the superficial one); segmentation 41/75 (55 %); motion 37/75 (49 %);
  out-of-window 7/75; vessel doubling and stretch: none (tracked device, no orthogonal registration). Motion, banding and
  blink mostly seen in superficial and deep slabs; masking mostly in the choroid. Only segmentation errors differed between
  diseased and healthy eyes (p < 0.01). Interpretability excellent 65 %, sufficient 25 %.
- Definitions (Table 1): motion = "very thin white horizontal lines resulting in an illusive interruption or displacement of
  the vessels"; blink = "vertical and horizontal black lines in each layer"; banding = "adjacent horizontal stripes of
  different brightness"; stretch = "short stripes of different brightness at the edges"; doubling = vessels drawn twice
  next to each other.

### Abu-Yaghi NE et al. 2022, Biomed Res Int 2022:7286252 (HEALTHY adults: norms and artifacts, Topcon Triton) - FT (PMC8920677)
- 181 healthy eyes of 100 adults, age 50.5 +/- 10.9 (24-75), Jordan; DRI OCT Triton (1050 nm, 100 kHz, lateral 20 um,
  "in-depth resolution of 2.6 um" [this is the digital sampling, not the optical resolution]), 4.5 x 4.5 mm, IMAGEnet6.
- Artifacts (one grader, definitions of Holmen 2020) in 84/181 scans (46.4 %): motion 29 (16.0 %), blink 18 (9.9 %), Z
  offset 8 (4.4 %), shadow 7 (3.9 %), tilt 7 (3.9 %), refractive shift 5 (2.8 %), defocus 4 (2.2 %), projection 3 (1.7 %),
  segmentation 2 (1.1 %), decentration 1 (0.6 %) (Table 1). Image quality 64.4 +/- 4.3 without and 58.8 +/- 8.0 with
  artifact.
- Triton "vascular density" (device output, superficial slab, ETDRS-like sectors; artifact-free images, n = 97; Table 2):
  central 16.60 +/- 4.36 (8.1-29.0), superior 49.14 +/- 3.53, nasal 46.50 +/- 4.63, inferior 48.81 +/- 4.33, temporal
  45.87 +/- 5.17 (% ; OCTA device measure, not anatomy). Motion artifacts did not change the density; Z offset did.

### Artifact prevalence known from ABSTRACTS only
- Ghasemi Falavarjani K et al. 2017, Br J Ophthalmol 101:564 (ABS; Topcon Triton; 57 eyes of 48 subjects, only 12 normal
  eyes): at least one artifact in 51 eyes (89.4 %); banding 51 (89.4 %), segmentation 35 (61.4 %), motion 28 (49.1 %),
  unmasking 9 (15.8 %), blink 5 (8.8 %), vessel doubling 1 (1.7 %), masking 1, out-of-window 1; no stretch or crisscross
  artifact; banding, motion and segmentation more frequent in diseased eyes; 9 eyes (17.6 %) ungradable.
- Say EAT et al. 2017, Retina 37:1660 (ABS; 130 eyes of 65 patients with unilateral choroidal melanoma after plaque
  radiotherapy; device not named in the abstract): at least one significant artifact in 95/130 (73 %): loss of focus 71
  (55 %), broad blink lines (> 5 pixels wide and > 4 lines) 48 (37 %), motion 34 (26 %), specular dot 33 (25 %), edge
  duplication 10 (8 %). FELLOW (untreated) eyes: at least one major artifact 54 % (treated 92 %), loss of focus 31 %
  (treated 78 %).
- Mihailovic N et al. 2019, Klin Monbl Augenheilkd 236:1115 (ABS; 25 eyes of 25 HEALTHY volunteers, each imaged twice with
  eye tracking; Optovue RTVue XR Avanti 3x3 mm and Heidelberg Spectralis OCTA 10 x 10 deg): signal strength 73.0 +/- 7.8
  (Optovue SSI, max 100) and 39.6 +/- 3.6 (Heidelberg Q, max 50); motion artifact score (1 = best to 4) 1.32 +/- 0.55 and
  1.70 +/- 0.79; quilting/banding in 10/50 (20 %) Optovue and 3/50 (6 %) Heidelberg scans; stretching 2/50 (4 %) and 3/50
  (6 %); vessel doubling 1/50 (2 %) and displacement 1/50 (2 %) on Optovue only; blink lines 3/50 (6 %) on Heidelberg only.
- Lauermann JL et al. 2018, Graefes Arch 256:1807 (ABS; AngioVue 3x3 mm with tracking; 57 healthy controls aged 51 +/- 22
  and 149 patients): healthy: motion artifact score 1.45 +/- 0.8, segmentation accurate in 100 %; patients: MAS 2.1 +/- 0.9,
  segmentation errors in more than 5 % of B-scans in 63.8 %; the IPL boundary fails most often. SSI 63.7 +/- 9.2 overall,
  falling with age (Spearman r = -0.42).

### Sampson DM, Dubis AM, Chen FK, Zawadzki RJ, Sampson DD. 2022, Light Sci Appl 11:63 (standardisation review) - FT (PMC8933532)
(Review. Used for definitions, sampling density, metric names; values SEC.)
- Commercial instruments: 70,000-100,000 A-scans/s, 840 nm (SD) or 1050 nm (SS), interscan time 4-5 ms, optical axial
  resolution 5-10 um, transverse about 20 um (FWHM in tissue); 2-4 B-scans per location; FOV 10x10 to 30x30 deg = 3x3 to
  9x9 mm. Blood speed in the retinal circulation "anywhere in the range 0.2-7 mm/s". Rule of thumb: maximum
  distinguishable speed = transverse resolution / interscan time: 20 um / 5 ms = 4 mm/s; 20 um / 1.5 ms = 13 mm/s.
  "At the standard transverse resolution, the caliber of some capillaries appears wider than their true width".
- The en face image "is usually presented as a maximum intensity projection"; mean projection also used.
- Sampling density = transverse resolution / scan separation (Nyquist = 2). RTVue XR Avanti: 304 x 304 at 3x3 mm (density
  2) and at 6x6 mm (density 1, sub-Nyquist) for ~20 um resolution; PLEX Elite 9000: 300 x 300 at 3x3 mm (2) and 500 x 500
  at 6x6 mm (1.7). "commercial systems routinely use sub-Nyquist sampling"; lower sampling density -> fewer small vessels
  detected, lower vessel density, biased diameters (Fig. 6: AngioVue at density 2, 1, 0.85).
  Example: 4 repeats, 100 kHz, 300 x 300 -> 4 s.
- Layer definitions recommended (Campbell 2017): SVP = inner 80 % of the ganglion cell complex (NFL+GCL+IPL); ICP = outer
  20 % of the GCC + inner 50 % of the INL; DCP = outer 50 % of the INL + OPL; SVC = RPCP + SVP; DVC = ICP + DCP.
- Magnification: Optovue RTVue XR assumes an axial length of 23.95 mm (10 deg = 3 mm only then). Littmann-Bennett:
  D_true = p * q * D_measured, q = 0.01306 * (AL - 1.82), p = 1/q at the reference AL (3.46 for the Avanti). Not correcting
  can change FAZ area by up to 51 % (Sampson 2017); only 8 % of 509 studies corrected (Llanas).
- Metric definitions (Table 1): vessel area density VAD = white pixels / all pixels of the binarised image (%); vessel
  length density VLD = skeleton length / area; vessel diameter index VDI = VAD / VLD (pixels, x pixel size = um); fractal
  dimension by box counting of the binarised image; FAZ area, perimeter, acircularity index (perimeter / perimeter of the
  circle of equal area), axis ratio; FD-300 = VAD in a 300 um rim around the FAZ. Device software: Zeiss AngioPlex "vessel
  density" = total length of skeletonised perfused vasculature per unit area (mm^-1), "perfusion density" = area fraction;
  Optovue AngioVue "vessel density" = area of "all white pixels" per image area (%).
- Averaging of en face images lowers vessel density and makes vessels "sharper and thinner"; Uji: at least 6 (DCP) and 2
  (SVP) images on Cirrus 5000; Mo: 5-9 images improve SNR on Optovue. Quality thresholds: Optovue SQI >= 6 (manufacturer) or
  7; Zeiss signal strength >= 6 (manufacturer) or 9 (Lim).

### Li XX et al. 2018, Int J Ophthalmol 11:1784-95 (five devices on the same healthy eyes) - FT (PMC6232334)
- 27 right eyes of 27 HEALTHY subjects, age 28.2 +/- 5.6 (23-49), SE -2.55 +/- 1.84 D, undilated; 3x3 and 6x6 mm on each device.
- Table 1 (technical characteristics as compiled by the authors from manufacturer documents; software of 2016-2017):
  | | AngioVue (Optovue RTVue XR Avanti) | AngioPlex (Zeiss Cirrus 5000) | Spectralis OCTA (OCT2) | AngioScan (Nidek RS-3000 Adv.) | SS OCT Angio (Topcon DRI Triton) |
  | algorithm | SSADA | OMAG | full-spectrum probabilistic | complex difference | OCTARA |
  | source nm | 840 (bw 50) | 840 (bw 90) | 870 (bw 50) | 880 | 1050 swept |
  | A-scans/s | 70,000 | 68,000 | 85,000 | 53,000 | 100,000 |
  | axial res. um | 5 | 5 | 5 | 7 | 8 |
  | transverse res. um | 15 | 15 | 6 [this is the digital pixel, see Rocholz] | 20 | 20 |
  | scan areas mm | 3x3, 6x6, 8x8; disc 3x3, 4.5x4.5 | 3x3, 6x6 | 3x3 | 3x3 to 9x9 | 3x3, 4.5x4.5, 6x6 |
  | A-scans (HxV) | 304x304; 400x400 (6x6 HD) | 245x245 (3x3); 350x350 (6x6) | 256x256, 512x512 | 256x256 | 256x256, 320x320 |
  | repeated B-scans | 2 | 4 (3x3), 2 (6x6) | 7 | 2, 4 or 8 | 4 |
  | volumes per image | 1 X-fast + 1 Y-fast | 1 | 1 | 1 (2 for AngioScan8) | 1 |
  | theoretical time | 2.7 s x 2; 4.6 s x 2 (HD) | 3.6 s | 5.4 s (256), 21.6 s (512) | 2.5-5.0 s | 2.7 s (256), 4.1 s (320) |
  | superficial slab | ILM-3 um to IPL-15 um [minus = below, footnote b] | ILM to IPL, IPL := ILM + 70 % of (ILM-OPL thickness) | ILM to IPL | ILM to IPL-8 um | ILM-2.6 um to IPL-15.6 um |
  | deep slab | IPL-15 to IPL-70 um | IPL to OPL, OPL := RPE fit + 110 um | IPL to OPL | IPL-13 to IPL-88 um | IPL-15.6 to IPL-70.2 um |
  | outer retina / avascular | IPL-70 um to RPE ref -30 um | OPL to RPE fit + 70 um | OPL to BM | IPL-92 um to RPE | IPL-70.2 um to BM |
  | choriocapillaris | RPE ref -30 to -60 um | RPE-29 to RPE-49 um | - | - | BM to BM-10.4 um |
  (All boundaries are outer boundaries of the named layer; "minus" is posterior. The table's tracking row has the Spectralis
  and Triton names swapped: TruTrack is Heidelberg's, SMARTTrack Topcon's. Text says the scans actually used were AngioVue
  3x3 "256x256" [sic] and 6x6 HD 400x400; Spectralis 256x256; Triton 320x320.)
- Motion artifacts per scan in healthy young eyes, counted as B-scan lines of the superficial en face image whose
  correlation with the neighbouring line is below 0.4 (both directions summed for AngioVue): 3x3 mm: AngioVue 0.78 +/- 1.09,
  AngioPlex 4.93 +/- 4.05, Spectralis 1.04 +/- 1.13, AngioScan 1.56 +/- 1.99, Triton 1.93 +/- 2.32; 6x6 mm: AngioVue
  0.33 +/- 0.62, AngioPlex 5.74 +/- 5.43, AngioScan 7.89 +/- 5.91, Triton 2.67 +/- 4.20 (Results).
- "Vessel valid visibility" (skeleton length of the Frangi+Otsu mask in a parafoveal ring, normalised): AngioVue 0.111,
  Triton 0.097, AngioScan 0.093, Spectralis 0.067, AngioPlex 0.054 (3x3 mm): devices differ about two-fold on the same eyes.
- Wall-clock acquisition time 3x3 mm: AngioVue 9.5 +/- 2.0 s, AngioPlex 8.5 +/- 1.9 s, Spectralis 28.2 +/- 2.7 s, AngioScan
  25.4 +/- 2.9 s, Triton 12.8 +/- 2.9 s.

### Rocholz R, Corvi F, Weichsel J, Schmidt S, Staurenghi G. 2019, "OCT Angiography (OCTA) in Retinal Diagnostics", ch. 6 in Bille JF (ed.) High Resolution Imaging in Microscopy and Ophthalmology, Springer - FT (Europe PMC bookshelf NBK554041; authors include Heidelberg Engineering staff)
- Regime (6.2.1): "Maximum OCT signal variability is observed when the scattering particles are completely replaced ...
  Clinical OCTA imaging on current commercially available OCT device hardware is typically operating in this regime, as the
  physiological blood flow speeds in most of the perfused retinal vasculature significantly exceeds the velocity limit
  (i.e. typically only few mm/s) determined by the product of OCT beam waist diameter and scan repetition rate"; "OCTA
  image construction is a quasi-binary classification problem".
- Spectralis algorithm (6.2.1): probabilistic model of the OCT signal with and without flow; each voxel gets a probability
  (0-1) of flow versus static; "no further contrast enhancement of the resulting OCTA signal is needed". Other devices:
  correlation, variance or other statistics "potentially after additional post-processing and contrast enhancement ... in
  arbitrary units".
- Projection (6.2.3): mean projection mu(x,y) = sum over the slab / slab thickness d(x,y); sum projection s(x,y) = sum over
  the slab (no normalisation). With an ideal binary volume the mean is the fill factor of perfused voxels and the sum the
  total perfused lumen along z; a capillary weighs more in the mean where the slab is thin. (Spectralis en face images use
  these; maximum projection is not mentioned for this device.)
- Slabs (6.2.4, Fig. 6.4-6.6): SVC = NFLVP + SVP; DVC = ICP + DCP; avascular complex; boundaries between SVP/ICP/DCP at
  constant offsets from the IPL-INL interface (Hirano 2018, 22 healthy eyes). Sampling: 10 x 10 deg scan at 5.7 um/pixel;
  30 x 15 deg at 11 um/pixel (11.4); axial ~3.9 um/pixel; ICP and DCP separable because the full spectrum is kept.
- Motion (6.3.3): repeated B-scans must overlap "within the lateral width of the probing beam, which is typically in the
  order of 15 um"; Spectralis re-acquires B-scans hit by strong motion (real-time tracking: slower, but "geometrically
  accurate and uniformly sampled without gaps"); the two-orthogonal-volume approach interpolates and averages, gaps filled
  from the other volume, no guarantee of distortion-free results.
- Resolution (6.3.4): the effective PSF is optical PSF combined with the digital sampling; defocus and aberrations widen
  it; split-spectrum trades axial resolution for SNR and can merge axially close plexuses.
- Projection artifact removal: subtraction of the superficial replica from the deeper en face image or suppression of the
  deeper axial signal by heuristic rules (6.3.1).

### Aumann S, Donner S, Fischer J, Mueller F. 2019, "Optical Coherence Tomography (OCT): Principle and Technical Realization", ch. 3 of the same book - FT (Europe PMC bookshelf NBK554044; Heidelberg Engineering)
- SPECTRALIS OCT: SLD centre 880 nm, bandwidth 40 nm FWHM, "axial resolution of approximately 7 um in the eye"; OCT2 module
  85 kHz line rate, "frame rate of about 110 Hz for the fastest scan pattern"; roll-off below 5 dB over 1.9 mm; power 1.2 mW.
- Retinal OCT in general: lateral resolution (FWHM) "typically about 10 um, resulting in a depth of focus of approximately
  700 um" (f_eye 16.7 mm, n 1.336). Axial sampling (um per pixel) "is often mistaken with the axial resolution".
- Speckle: "typical speckle size corresponding to the size of the resolution element"; averaging N acquisitions raises SNR
  with sqrt(N).

### Munk MR et al. 2017, PLoS One 12:e0177059 (four devices, same healthy eyes) - FT (PMC5425250)
- 19 eyes of 19 HEALTHY volunteers, age 35.3 +/- 8.2; 3x3 mm superficial and deep slabs exported from each device.
- Device text (Methods): Zeiss Cirrus 5000 AngioPlex: OMAG, 68 kHz, 3x3 mm with 245 x 245 A-scans, "mean distance of
  12.2 microns between each scan", each B-scan repeated 4 times, A-scan depth 2 mm, axial 5 um, transverse 15 um; FastTrac
  samples the retina 15 times per second and rescans only the affected areas. Optovue AngioVue: SSADA, 70 kHz, 304 x 304,
  2 consecutive B-scans per position, two orthogonal volumes registered. Topcon Triton: OCTARA ("an intensity ratio
  analysis ... not based on amplitude decorrelation. It does not require splitting the spectrum and therefore preserves
  axial resolution"), 100 kHz, 1050 nm, each B-scan position scanned 4 times. Heidelberg Spectralis OCT2 prototype:
  full-spectrum amplitude decorrelation, 85 kHz, axial 7 um, lateral 14 um, pattern 4.3 x 1.5 mm with 11 um between B-scans.
- Same eyes, same external analysis (AngioTool, area of binarised vessels, superficial slab): vessel density Zeiss 48.7 +/- 4 %,
  Optovue 47.9 +/- 3 %, Topcon 48.3 +/- 2 %, Heidelberg 46.5 +/- 4 % (p = 0.2) - no difference of the means, but the eyes
  rank differently on each device (Spearman r between devices -0.16 to 0.35).
- Number of bifurcations that can be followed along one large branch to the capillary end: Optovue 2.5 +/- 1.2, Zeiss
  2.0 +/- 0.9, Topcon 1.3 +/- 0.7, Heidelberg prototype 0.5 +/- 0.6. Motion artifacts did not differ significantly between
  devices. "Central specular dots ... a form of image artefact, which can be seen in healthy eyes" (Fig. 4). "Negative
  projections" (dark shadows of superficial vessels left in the deep slab by the device's projection removal) were graded
  as image artifacts of the DCP.

### Mo S et al. 2016, Invest Ophthalmol Vis Sci 57:OCT130-40 (OCTA against AOSLO fluorescein angiography) - FT (PMC4968918)
- 15 subjects, age 40.7 +/- 15.1: 4 healthy, 11 vasculopathic (4 DR, 4 RVO, 3 sickle cell). AOSLO FA: oral fluorescein,
  6 x 6 deg (~1.8 x 1.8 mm) montage at the fovea, 5-100 frames averaged. OCTA: Optovue AngioVue, 70 kHz, 840 nm, 10 x 10 deg
  (~3 x 3 mm), 304 A-scans per B-scan, 2 B-scans per position (608 B-scans, 3-4 s), X-fast + Y-fast; superficial and deep
  en face maps superimposed (full thickness). Axial length measured; images registered.
- LUMEN DIAMETER, 273 matched vessel segments (capillaries at the FAZ margin, arterioles and venules within 3 deg; mean
  segment length 102 um; lumen edges = extrema of the derivative of the averaged cross-section profile): AOSLO FA
  14.2 +/- 6.3 um (range 3.6-38.7); OCTA 19.9 +/- 5.9 um (range 11-42); difference OCTA - AOSLO 5.7 +/- 3.2 um (P < 0.001),
  "no association between the mean lumen diameters and the raw differences" (Bland-Altman, Fig. 5) => an ADDITIVE widening
  of about 6 um and a floor of about 11 um for the apparent width in a 3x3 mm AngioVue image.
- Vessel LENGTH density (skeleton length / area, annuli from the FAZ margin out to 100, 200, 300 um; full thickness):
  AOSLO FA 31.5 +/- 4.2, 32.3 +/- 6.0, 34.4 +/- 7.1 mm^-1; OCTA 31.4 +/- 4.3, 31.7 +/- 6.0, 33.6 +/- 6.8 mm^-1 (differences
  4-6 %, not significant; trend to lower OCTA density further out where beds overlap). [mixed healthy/diseased sample]
- FAZ: area 0.378 +/- 0.245 mm2 (AOSLO FA) vs 0.384 +/- 0.249 mm2 (OCTA), difference 1.8 +/- 1.2 % (P = 0.004); perimeter
  3.6 +/- 1.9 vs 3.5 +/- 1.6 mm; acircularity index 1.67 +/- 0.39 vs 1.64 +/- 0.30. [mixed sample]
- Appearance: "vessels on OCTA look more heterogeneous, do not have a smooth appearance, and have larger diameter than on
  histology or AOSLO"; "heterogeneous, beaded appearance" (pulsatile flow, pericytes, uneven distribution of cells, eye
  movement between B-scans proposed); averaging five registered scans smooths it (Fig. 9). Some capillary segments seen
  on AOSLO FA are missing on OCTA (slow or intermittent flow; two close capillaries merge into one); segments missing on
  AOSLO FA were shorter. Detection threshold of the device quoted as "0.3 mm/s" (Discussion, their ref 53) and as
  "0.03 mm/s" (Results) - the paper is inconsistent; not a measurement of this study.
- Capillary lumen near the FAZ in histology and AO: about 5-10 um (their refs 60, 61).

### Yao X et al. 2021, Br J Ophthalmol 105:426-431 (SS-OCTA vessel width against adaptive optics) - FT (PMC7907556)
- 27 eyes of 15 HEALTHY subjects, age 30.9 +/- 6.2, SE -3.82 +/- 2.79 D. Zeiss PLEX Elite 9000 (prototype software): 1050 nm,
  100 kHz, axial 6.3 um and lateral 20 um in tissue, line-scan ophthalmoscope tracker; 3x3 mm at 300 x 300 (10 um/pixel)
  and 9x9 mm at 500 x 500 (18 um/pixel), "both OCTA protocols used four repeated B-scans"; superficial slab ILM to IPL.
  Reference: rtx1 flood-illumination AO camera (lateral resolution 2 um, pixel 0.8 um, 4 x 4 deg). OCTA upsampled
  bilinearly to the AO pixel, registered, binarised with Otsu's global threshold; width measured on the binary image.
- 240 arteriole/venule sites (Table 2): AO lumen 50.5 +/- 15.6 um; OCTA 3x3 55.2 +/- 16.3 um; OCTA 9x9 54.7 +/- 14.3 um.
  Vessels < 45 um (n = 107): AO 37.7 +/- 5.1; OCTA 3x3 42.4 +/- 6.7; OCTA 9x9 43.7 +/- 5.7 um. Vessels >= 45 um (n = 133):
  60.8 +/- 13.5; 65.4 +/- 14.4; 63.5 +/- 13.0 um.
- Difference OCTA - AO (Table 3): 3x3: +4.7 um (95 % CI 4.0-5.4), the same for arteries (+4.9) and veins (+4.4), for large
  (+4.6) and small (+4.7) vessels; 9x9: +4.2 um (3.5-4.9), large +2.7, small +6.1 um. Signal strength 9.9/10.
  => the binarised OCTA vessel is about 4-6 um wider than the lumen at all calibres from 25 to 100 um (additive, not
  proportional); coarser sampling widens small vessels more and large ones less.

### Gao SS, Liu G, Huang D, Jia Y. 2015, Opt Lett 40:2305-8 (SSADA as implemented on the commercial RTVue-XR) - FT (PMC4581446, author manuscript)
- RTVue-XR: 840 nm, FWHM bandwidth 45 nm, axial resolution 5 um in tissue, beam 1.1 mm (1/e^2) at the pupil -> "estimated
  airy disk beam spot size on the retina of 22 um", 70 kHz; 3 x 3 mm, 304 A-scans x 304 positions, TWO B-scans per position;
  x-fast and y-fast volumes.
- Optimum on a flow phantom (0.1 % Intralipid, 0.5 mm tube, 1.7 mm/s): M = 11 spectral splits of 12.4 nm (normalised
  bandwidth 0.28); axial resolution of the angiogram "degraded ... to approximately 18 um in tissue" (so the OCTA voxel is
  about isotropic, ~20 um, although the structural image keeps 5 um).
- Pipeline: decorrelation per voxel averaged over splits; "additional compensation for bulk motion was performed by
  subtracting the median decorrelation value for each average decorrelation B-scan frame"; 3D orthogonal registration and
  merging of x-fast and y-fast volumes; en face = "maximal projection of the decorrelation value between the ILM and RPE".
- In vivo, 5 healthy subjects (35.6 +/- 9.7 y): DSNR (parafoveal annulus 0.65-1.0 mm vs FAZ r < 0.3 mm) rose 1.57-fold from
  M = 4 to M = 11; flow threshold used for "vessel density" = mean + 2 SD of the decorrelation inside the FAZ; vessel density
  rose and its SD fell with M (values only in Fig. 2, not read).

### Gao SS et al. 2016, Invest Ophthalmol Vis Sci 57:4485-92 (reflectance and decorrelation noise, AngioVue) - FT (PMC5015963; equations and the table are images and were NOT read)
- 25 healthy participants aged 65 +/- 9 (43-80), plus 5 aged < 40 scanned through neutral density filters (OD 0.1-0.6).
  RTVue-XR Avanti AngioVue, 70 kHz, 6x6 mm macula and 4.5x4.5 mm ONH, 304 x 304 x 2 A-scans per volume in < 3 s, X-fast +
  Y-fast merged. The device outputs a log reflectance volume (640 voxels per A-line) and a decorrelation volume with 160
  voxels per A-line (the split spectrum lowers the axial resolution), interpolated to 640.
- En face: MEAN projection for reflectance, MAXIMUM projection for decorrelation ("to accentuate flow signal in blood vessels
  that occupy only a small fraction of the tissue volume").
- Static-tissue noise, measured in the FAZ of the en face max-projection (ILM to IS/OS), 16 scans of 8 participants, SSI
  61-78: the pixel values "could be approximated with a normal distribution"; mean AND SD rise linearly with the mean log
  reflectance (fits are Eq. 1-2, coefficients not read); the same line is followed when the beam is attenuated with ND
  filters, so the dependence is on beam coupling (focus, media), not on tissue. A fixed threshold at the 97.5th percentile
  (mean + 1.96 SD) of FAZ decorrelation is 0.0347. Counter-intuitive sign (more reflectance -> more decorrelation noise)
  is attributed to the low-signal floor inside SSADA. Below a reflectance minimum the mean FAZ decorrelation reaches a floor.
- Consequence for metrics (superficial slab ILM-IPL, outside a 0.6 mm disc): with a FIXED threshold vessel density rises
  with signal strength, slope 0.83 % per SSI unit (R2 = 0.72) in the macula and 0.57 (R2 = 0.61) around the disc; with the
  reflectance-adjusted threshold slope 0.15 (R2 = 0.08). Between-subject CV 8.5 % -> 4.8 % (macula), 6.7 % -> 5.4 %
  (peripapillary); within-visit repeatability CV 4.4 % -> 1.8 % and 3 % -> 1.7 %.
- Regional variation: the same eye shows regional dimming of both reflectance and flow signal (vitreous opacity, Fig. 1, 3);
  vessel density is higher nasally (thicker NFL). Low reflectance beneath large vessels (shadow) noted.

### Lim HB et al. 2018, Sci Rep 8:12897 (signal strength and device metrics, Cirrus AngioPlex 6x6 mm) - FT (PMC6110792)
- 446 eyes of young HEALTHY subjects (mean age 26-27, SE about -2 D, AL about 25.2 mm); Zeiss Cirrus HD-OCT 5000 AngioPlex,
  840 nm, 68,000 A-scans/s, 6x6 mm = 350 A-scans x 350 B-scan positions, each B-scan repeated twice, OMAG complex, FastTrac;
  superficial slab ILM to IPL; AngioPlex software 10.0: "vessel density" VD = length of perfused vasculature per area
  (mm^-1, from the skeleton of the thresholded slab), "perfusion density" PD = area of perfused vasculature per area (0-1),
  ETDRS subfields; FAZ circularity = 4 pi A / P^2.
- By signal strength SS 7 / 8 / 9 / 10 (n = 94 / 162 / 125 / 65), mean +/- SD:
  VD total 6x6: 12.71 +/- 2.53 / 14.56 +/- 1.91 / 16.18 +/- 1.53 / 17.17 +/- 1.12 mm^-1; centre (1 mm): 3.98 / 5.45 / 6.85 /
  7.66 (SD 2.4-2.8); inner ring: 11.66 / 13.51 / 15.66 / 16.64; outer ring: 14.65 / 15.18 / 16.68 / 17.68 mm^-1 (Table 2).
  PD total: 0.296 +/- 0.063 / 0.343 +/- 0.048 / 0.384 +/- 0.039 / 0.410 +/- 0.028; centre 0.082 / 0.115 / 0.146 / 0.165;
  inner 0.260 / 0.310 / 0.360 / 0.385; outer 0.315 / 0.362 / 0.400 / 0.427 (Table 3).
  FAZ area (device, automatic): 0.082 +/- 0.066 / 0.161 +/- 0.100 / 0.231 +/- 0.107 / 0.250 +/- 0.097 mm2; perimeter 1.10 /
  1.66 / 2.07 / 2.08 mm; circularity 0.51 / 0.62 / 0.67 / 0.69 (Table 4; at SS 7-8 the automatic FAZ detection often fails).
- Correlation with SS: VD r = 0.668, PD r = 0.671, FAZ area r = 0.570. Same 17 eyes scanned twice in a row at SS 8 then 9:
  VD 15.31 -> 16.64 mm^-1, PD 0.380 -> 0.414, FAZ 0.18 -> 0.22 mm2 (Table 6). No difference between SS 9 and 10.
- Regional pattern within healthy eyes at SS 10 (outer ring): nasal 19.63, superior 18.25, inferior 18.07, temporal
  14.78 mm^-1 (temporal lowest; at SS 7 temporal 8.27).
- Quality scales quoted: Cirrus signal strength 0-10 (>= 6 recommended), Spectralis Q 0-40 (> 15), RTVue SSI 0-100 (>= 45).

### Lei J et al. 2017, JAMA Ophthalmol 135:1092-98 (repeatability and reproducibility, Cirrus AngioPlex) - FT (PMC5710485)
- 21 healthy volunteers (age 36 +/- 6) and 22 patients with retinal disease (79 +/- 9); 3 same-model Cirrus HD-OCT 5000
  devices, 3 consecutive scans on each (9 per eye), 3x3 and 6x6 mm; scans with SS >= 7 only; AngioPlex software 10.0.
- Slab used by the device metric: superficial = ILM to an estimated IPL boundary "calculated as 70 % of the distance from
  the internal limiting membrane to an estimated boundary of the outer plexiform layer, which is determined as being 110 um
  above the retinal pigment epithelium boundary".
- Repeatability (3 scans, one device), healthy cohort: CV 2.6-3.2 % for vessel length density (ICC 0.97-0.98) and 2.8-3.3 %
  for perfusion density (ICC 0.87-0.92); all eyes: 3x3 inner ring CV 3.1-3.7 %, 6x6 inner ring 3.3-4.5 %, 6x6 outer ring
  2.2-3.5 %; diseased eyes 4.9-5.9 % (Table 1). Reproducibility between devices: CV < 6 %, ICC 0.62-0.95.
- Signal strength: change in VLD per unit change in SS = 1.44 mm^-1 (95 % CI 1.10-1.78), change in PD = 0.03 (0.02-0.04);
  r = 0.76 and 0.70.

### Reference values in healthy adults known from ABSTRACTS only (device image measures, NOT anatomy)
- Coscas F et al. 2016, IOVS 57:OCT211 (ABS; Optovue AngioVue 3x3 mm, prototype density software; 135 eyes of 70 healthy
  subjects, age 48.3 +/- 17.5): vascular density SCP 52.58 +/- 3.22 %, DCP 57.87 +/- 2.82 % (deep slab still carries
  projections); FAZ 0.28 +/- 0.10 mm2 (SCP), 0.37 +/- 0.12 mm2 (DCP); density higher in the DCP in every ETDRS sector;
  falls with age; intra-observer repeatability 0.64-0.93 (SCP).
- Shahlaee A et al. 2016, Am J Ophthalmol 165:39 (ABS; AngioVue 3x3 mm, own thresholding; 163 eyes of 122 healthy subjects):
  parafoveal density superficial 46 +/- 2.2 %, deep 52 +/- 2.4 %; foveal superficial 32 +/- 3.2 %, deep 27 +/- 5.2 %;
  negative correlation with age persists after adjusting for signal strength; ICC > 0.85 between sessions.
- Iafe NA et al. 2016, IOVS 57:5780 (ABS; AngioVue; 113 eyes of 70 healthy subjects, age 48 +/- 20; skeleton density):
  3x3 mm: SCP 13.431 +/- 1.758 mm^-1, DCP 18.812 +/- 1.796 mm^-1; 6x6 mm: SCP 5.913 +/- 1.308, DCP 10.447 +/- 1.262 mm^-1
  (the same eyes give less than half the length density at half the sampling density); FAZ 0.289 +/- 0.108 mm2 (SCP),
  0.614 +/- 0.200 mm2 (DCP); -0.0393 mm^-1 (0.26 %) per year SCP, -0.0574 (0.27 %) DCP; FAZ +0.0014 mm2 per year (SCP).
- Garrity ST et al. 2017, IOVS 58:5548 (ABS; AngioVue with projection artifact removal, three plexuses; 152 eyes of 95
  healthy subjects, age 42 +/- 25): skeleton density 3x3 mm SCP 15.48 +/- 2.04, ICP 15.28 +/- 1.82, DCP 16.33 +/- 2.32 mm^-1;
  FAZ 0.270 +/- 0.101 mm2; -0.04 / -0.05 / -0.06 mm^-1 per year; FAZ +0.0015 mm2 per year.
- You QS et al. 2019, IOVS 60:4830 (ABS; AngioVue, population study Hong Kong, 1631 right eyes with good scans of 1940
  measured (84.1 % good quality), mean age 49.8): global macular vessel density 47.3 % superficial, 55.1 % deep.
- Samara WA et al. 2015, Retina 35:2188 (ABS; AngioVue; 70 eyes of 67 healthy subjects): FAZ 0.266 +/- 0.097 mm2 superficial
  (range 0.071-0.527), 0.495 +/- 0.227 mm2 deep (0.160-0.795); inverse correlation with central macular thickness.
- Magrath GN et al. 2017, Retina 37:2102 (ABS; 50 eyes of 25 healthy volunteers, mean age 33, 3x3 mm on Optovue Avanti and
  Zeiss Cirrus 5000): superficial / deep FAZ 0.2855 / 0.3465 mm2 (Avanti automatic), 0.2739 / 0.3637 (Avanti manual),
  0.2657 / 0.3993 (Cirrus manual); capillary density superficial / deep 53.6 % / 59.3 % (Avanti automatic), 48.1 % / 47.7 %
  (Avanti images, external method), 52.5 % / 48.1 % (Cirrus images, external method).
- Corvi F et al. 2018, Am J Ophthalmol 186:25 (ABS; healthy volunteers, 3x3 mm on 7 devices: Optovue RTVue, Spectralis,
  Cirrus AngioPlex, PLEX Elite, Nidek RS-3000 Advance, Canon OCT-HS100, Optopol Revo NX): vessel density, fractal dimension
  and FAZ differ significantly between nearly all pairs of devices, limits of agreement "not acceptable"; values are "not
  interchangeable". Numbers are in the full text (not open).
- Uji A et al. 2017, Ophthalmology 124:944 (ABS; Cirrus AngioPlex, 18 healthy eyes, 9 registered volumes averaged en face):
  averaging removes background noise and joins fragmented vessels; vessel density, vessel length density and fractal
  dimension DECREASE and vessel diameter index INCREASES (all P <= 0.001) in superficial and deep slabs.

### Zhang M et al. 2016, Biomed Opt Express 7:816-28 (projection-resolved OCTA) - FT via WebFetch of PMC4866458 (text; values shown only in figures not read)
- RTVue-XR Avanti, 840 nm (45 nm FWHM), 70 kHz; volume 3 x 3 x 1.6 mm = 304 x 304 x 512 voxels (9.9 um lateral, 3.1 um
  axial sampling); 2 B-scans per position, 608 B-scans in 2.9 s; x-fast + y-fast merged; maximum flow projection in slabs.
- Projection artifact: tails "streak vertically down all the retinal layers and even into the choroid"; strength follows
  the REFLECTANCE of the layer below: "low projection values are located on the layers with low OCT intensity signals, such
  as INL and ONL", "high projection values ... on the layers with high intensity signals, such as IS/OS and RPE";
  "the projected flow signals were almost always weaker compared to the in situ flow signals" once decorrelation is
  normalised by reflectance, F = D / S (S = log-amplitude output of the device). No ratio given.
- En face patterns of deeper slabs correlate with the superficial pattern without removal: Pearson r "greater than 0.44" for
  intermediate, deep and outer-retina slabs; slab subtraction over-corrects (r = -0.2 to -0.3: negative image, "shadowing
  artifacts", deep capillaries "severely fragmented", image dimmer); PR-OCTA r within 0.1 of zero (deep slab -0.2).
- PR rule (Eq. 3): keep D_n if F_n > (1 + alpha) * max(F_i, i shallower), else 0; alpha = 0.1. Slab subtraction (Eq. 4):
  D_slab2 - D_slab1 where positive, else 0.
- Slabs: intermediate = 25 um above to 25 um below the IPL/INL boundary; deep = INL/OPL junction to the deep OPL boundary;
  superficial = NFL + GCL + superficial IPL. 13 healthy eyes (age 25-58): with PR three sharp density peaks in depth in all.
  Noise threshold for density: mean + 2.33 SD.

### Hormel TT, Huang D, Jia Y. 2021, Quant Imaging Med Surg 11:1120-33 (artifact review) - FT via WebFetch of PMC7829161 (first 100,000 of 128,463 characters, i.e. the body; SEC)
- Projection: forward (multiple) scattering by red cells; "most prevalent near strongly back scattering tissue"; "often
  severe in the outer retina"; reflectance-normalised signal of a projection is smaller than that of in situ flow (no
  number); slab subtraction "would lead to underestimates" of deeper flow and cannot remove tails in cross-sections; "In
  low quality scans PR-OCTA can retain more residual artifacts than slab subtraction in the outer retina"; commercial
  instruments have proprietary removal algorithms.
- Motion: "Microsaccades occur every few seconds. They manifest as bright stripes in en face OCTA"; removed by omitting
  the affected scans, by merging x-fast and y-fast volumes, or by tracking with rescanning; bulk motion (pulsation, drift)
  adds a decorrelation offset to a whole B-scan, removed by median subtraction or regression.
- Signal: decorrelation (a ratio) is less coupled to OCT amplitude than difference-based measures, but the low-signal
  cut-offs "re-introduce a reflectance magnitude dependence"; "Vessel density ... can exhibit 10 % variation within
  clinically acceptable scans"; defocus "also broadens vessel width"; local shadows (floaters, vignetting) "can appear
  similar to real capillary dropout". "Most commercial instruments (Optovue, Topcon, and Heidelberg) are amplitude-based,
  while Zeiss uses complex-signal processing."

### Camino A et al. 2016, Biomed Opt Express 7:3905-15 (tracking and orthogonal registration, AngioVue) - FT via WebFetch of PMC5102549 (text and Table 1; plots not read)
- Avanti RTVue-XR, 70 kHz, 3x3 mm, 304 A-lines x 304 positions x 2 repeats (608 B-frames, 2.9 s without tracking), x-fast
  and y-fast volumes. Tracking: infrared fundus video at 30 frames/s; "detects blinking and saccadic motion greater than
  60 um", waits, steers back and rescans; detection latency up to 33 ms. MCT: 3D displacement per A-scan from registering
  the two orthogonal volumes.
- Operational definitions on the en face image (useful as tests of a simulation): bright (microsaccade) line = row/column
  sum of flow above mean + 2 SD; drift line = correlation with the neighbouring line below mean - 2 SD; distorted line =
  below mean - 3 SD (stripes wider than one line); stretch artifact = correlation above mean + 2 SD near the borders;
  residual line = local maximum of flow that is also a local minimum of correlation. Prevalence P = (rows + columns) / 2N.
- 10 HEALTHY and 23 diabetic participants (80 acquisitions): tracking alone lowers bright-line prevalence by 42 % (healthy);
  MCT alone lowers total artifact prevalence by 65 % and leaves 25 % of healthy angiograms artifact-free, sometimes adding
  stretch artifacts; tracking + MCT: 55 % artifact-free, 70 % free of residual lines, 95 % free of distorted lines,
  prevalence down 76 % (healthy). Repeat-scan similarity 0.75 +/- 0.03 (tracking + MCT) vs 0.72 +/- 0.03.
  Peripheral stretch artifacts remain.

### Bernucci MT, Merkle CW, Srinivasan VJ. 2018, Biomed Opt Express 9:1020-40 (contrast agent, artifacts) - FT via WebFetch of PMC5846511 (first 100,000 of 118,516 characters) - ANIMAL (rats, 1300 nm research system)
- RATS (Sprague-Dawley n = 4, Long Evans n = 3); 1300 nm, 91 kHz, axial 5.2 um, 1500 x 1500 A-scans, 3 repeats; complex
  subtraction without normalisation or thresholding.
- Large retinal vessel lumens show an "hourglass pattern": the OCTA signal is strong at the top (and bottom) of the lumen
  and weak at the sides, explained by shear-aligned red cells whose backscattering depends on orientation; Intralipid
  (isotropic scatterer) "tends to eliminate the hourglass pattern"; lumen signal rose by > 50 % with 4.7 % Intralipid.
- Tails below vessels are from multiple scattering; Intralipid "increases lumen signal without significantly affecting the
  tails". Vertical (diving) capillary segments are faint with red-cell contrast and are highlighted by Intralipid:
  red-cell OCTA under-represents vessel segments that run along the beam.
- Not human; use only as mechanism for (i) a cross-sectional dark-sided lumen of large vessels, (ii) weak signal of
  inter-plexus connecting segments.

### Gorczynska I et al. 2016, Biomed Opt Express 7:911-42 (amplitude decorrelation vs speckle variance vs phase variance) - FT via WebFetch of PMC4866465 (first 100,000 of 163,405 characters; later appendices not read)
- Research SS-OCT: 1040 nm, 100 nm bandwidth, 100 kHz, axial ~6 um in tissue, transverse ~14 um; 300 A-scans per B-scan,
  N = 5 B-scans per position, 180 positions over 1.8 x 1.8 mm (and smaller), B-scan interval 4 ms, 3.6 s per volume.
- Definitions: speckle variance SV = variance of the amplitude over the M repeats (Eq. 4); amplitude decorrelation
  D = 1 - mean over pairs of A_m A_m+1 / [0.5 (A_m^2 + A_m+1^2)] (Eq. 6-7); phase variance = variance of the bulk-motion-
  corrected phase differences between consecutive B-scans (Eq. 8); split spectrum = 4 Gaussian bands (axial resolution
  ~12 um), each processed and averaged. Noise handling: voxels below an intensity threshold set to zero; noisiest B-scan
  (SV) or noisiest pair (AD) dropped; B-scans registered by cross-correlation.
- Contrast-to-noise ratio, healthy subject N1, single volume (Table 5): SV 0.771 +/- 0.039; AD 1.011 +/- 0.044; SSADA
  1.049 +/- 0.039; PV 1.344 +/- 0.042; split-spectrum PV 1.377 +/- 0.046. Average of 4 motion-corrected volumes (Table 6):
  SV 1.188; AD 1.411; SSADA 1.428; PV 1.94; ss-PV 1.97. "All methods provide similar images of the retinal vasculature";
  AD gives "the smoothest images" (less grain than SV and PV); for single volumes split spectrum changes CNR by less than
  the error; averaging volumes helps more than splitting the spectrum.

### Hormel TT et al. 2018, Biomed Opt Express 9:6412-24 (maximum vs mean projection) - FT via WebFetch of PMC6491019 (text and tables)
- AngioVue (software 2016.2.0.35), 70 kHz, 840 nm, 3x3 mm, 304 x 304, 2 repeats, two orthogonal volumes merged, PR-OCTA
  applied; "Axial resolution in AngioVue is 5 um but digital pixel sampling is 3 um". 46 scans of 10 healthy individuals,
  27 of diabetic retinopathy, 9 of CNV. Slabs SVC, ICP, DCP; mean slab thickness 52.9 um (SVC), 31.8 um (ICP).
- Maximum = largest decorrelation in the A-line segment; mean = average. Maximum projection gave better SNR (FAZ variance
  as noise) and RMS contrast "across every slab and SSI value"; coefficient of variation of SNR between scans, max vs mean:
  SVC 0.17 vs 0.28, ICP 0.18 vs 0.37, DCP 0.18 vs 0.56 (Table 1).
- Vessel density by Otsu threshold (FAZ excluded), max vs mean projection (Table 2; fractions): SVC 0.46 +/- 0.05 vs
  0.36 +/- 0.06; ICP 0.51 +/- 0.09 vs 0.45 +/- 0.08; DCP 0.46 +/- 0.06 vs 0.42 +/- 0.04 => the projection rule alone moves
  "vessel density" of the same volume by 4-10 points.
- Maximum projection takes up noise in avascular regions, "in general still easily discernable from the true flow signal".
  Display convention in the figures: lowest 10th percentile black, top 10th white.

### Zhang A, Zhang Q, Chen CL, Wang RK. 2015, J Biomed Opt 20:100901 (algorithm review and comparison on one data set) - FT via WebFetch of PMC4881033 (first 100,000 of 126,872 characters)
- Definitions: OMAG (complex) flow = | C_i+1 - C_i | averaged over the N-1 pairs of repeated B-scans (C complex OCT signal;
  Eq. 10-11); speckle variance = variance of intensity over N repeats (Eq. 12); intensity differences (Blatter: squared
  difference of log intensity; Huang: mean absolute difference of linear intensity; Eq. 13-14); correlation mapping =
  normalised cross-correlation in a small window (Eq. 15); SSADA (Eq. 16); phase variance = variance of the phase
  differences (Eq. 18). Amplitude-only: SV, cmOCT, SSADA; phase-only: Doppler, phase variance; complex: OMAG.
- Decorrelation-type (normalised) measures give high values in low-intensity regions and need a mask (the comparison
  masked pixels "less than 10 dB above the noise floor" for phase variance, SSADA and correlation mapping); intensity
  contrast has "a weak dependence, if not totally independent" on the Doppler angle.
- Comparison data: "67-kHz Cirrus 5000 HD-OCT angiography prototype", 840 nm, 45 nm bandwidth; 2.4 x 2.4 mm, 245 A-scans x
  245 positions (9.8 um apart), 4 B-scans per position, 270 B-scans/s = interscan about 3.7 ms; one healthy and one DR
  subject. En face, healthy eye: contrast OMAG 3.36, SV 2.79, SSADA 2.73, cmOCT 2.39, PV 2.20; SNR 3.82, 3.35, 2.95, 2.57,
  2.73; connectivity index (lower is better) 0.169, 0.176, 0.193, 0.177, 0.197. (n = 1; the differences between algorithms
  are modest: a factor 1.2-1.5 in contrast and SNR.)

### Richter D et al. 2020, Biomed Opt Express 11:6710-20 (relative flow speed from inter-A-scan intervals; Zeiss and Univ. Washington authors) - FT via WebFetch of PMC7687964 (text; plots not read)
- CIRRUS HD-OCT 5000 AngioPlex, 67.5 kHz, 840 nm, 60 nm bandwidth; phantom set-up: transverse resolution 20 um, axial 5 um.
  Prototype pattern: 10 repeated A-scans per location, intervals 15-135 us (not the clinical ms intervals).
- OCTA signal model (Eq. 1-3): I ~ 1 - exp(-const * <v^2> * dT^2). Phantom (milk 1:10, channel 240 x 40 um): at dT = 60 us
  flow is detected above 3 mm/s and saturates above 16 mm/s; at 15 us half-saturation at about 25 mm/s; at 75-90 us "saturates
  at low flow speeds". Scaling these to the clinical interscan time of 3.7-5 ms (x 60-80 longer) puts detection near
  0.04-0.05 mm/s and saturation near 0.2-0.3 mm/s, consistent with Tokayer 2013 and Choi WJ 2016 and not with Su 2016
  (this extrapolation is mine, not the authors').
- In vivo (3 healthy eyes): at short intervals only the centre of the main vessels shows flow (parabolic profile); small
  branches and capillaries appear only at longer intervals.

### Cole ED et al. 2017, Ophthalmol Retina 1:435-47 (thresholding) - FT via WebFetch of PMC5640169 (text)
- Research SS-OCT (MIT), ~1050 nm, 400 kHz, 500 A-scans per B-scan, 5 repeats, interscan ~1.5 ms, 500 positions, ~3.8 s.
- Thresholding = masking by the STRUCTURAL signal: "the thresholded OCTA B-scan is 0 at the pixels at which the averaged
  OCT B-scan ... is below the threshold"; decided "upon the OCT data, not the OCTA data". Their levels: "retinal threshold"
  = noise mean + 6 SD, "choroidal threshold" = noise mean + 3 SD (noise estimated per volume).
- Without the mask, regions with insufficient OCT signal (vitreous, ONL, below the RPE, inside large choroidal vessels)
  have HIGH OCTA values (noise decorrelates fully). With the mask, lumina of large choroidal vessels and everything under
  them go black. "the variation in threshold levels among different OCTA systems can ... complicate comparison of data";
  commercial systems expose only the thresholded OCTA and the OCT B-scans.

### Ploner SB et al. 2016, Retina 36 Suppl 1:S118-26 (VISTA) - FT via WebFetch of PMC5193243 (text)
- Research SS-OCT 1050 nm, 400 kHz; 3x3 and 6x6 mm at 500 x 500 A-scans (6 and 12 um sampling), 5 repeats, interscan
  ~1.5 ms; pairs 1-3, 2-4, 3-5 give 3.0 ms. Display: brightness = maximum of the two OCTA images after remapping between
  the 1 % and 99 % quantiles; hue = ratio of the 1.5 ms to the 3.0 ms decorrelation (clipped at 1).
- Three regimes of flux: undetectable; detectable and distinguishable; detectable but not distinguishable (saturated),
  with limits set by the interscan time (no numbers). Normal eyes: "a blood flow speed gradient" from larger retinal
  vessels (faster) to smaller (slower); the ratio is below 1 in capillaries, i.e. capillary flow is NOT fully saturated at
  1.5 ms.

### Yu JJ et al. 2019, Ophthalmol Retina 3:835-42 (signal strength and vessel density, AngioVue and AngioPlex) - FT via WebFetch of PMC6778507 (text; figures not read)
- 41 healthy participants aged 57.2 +/- 20.7 (26-89); 8 healthy men aged 32.8 +/- 7.3 for neutral density filters (OD
  0.1-0.6) and defocus (-0.5 to -4.5 D); AngioVue 2016.2.0.35 / AngioAnalytics 2018.0.0.8, 3x3 mm, superficial vascular
  complex = ILM to "80 % of the ganglion cell complex"; vessel density = "percentage of pixels with suprathreshold flow
  signal" (device software for AngioVue; custom fixed threshold on AngioPlex 9.5 images).
- Slope of vessel density against SSI (AngioVue, % VD per SSI unit): neutral density filters 0.509; defocus 0.442;
  between repeated scans 0.378 (R2 = 0.20); left-right eyes 0.256 (R2 = 0.23); between individuals 0.152 (multivariate
  with age). AngioPlex: steeper than AngioVue (P < 0.0001, number not given). SSI falls 0.352 units per year of age
  (R2 = 0.64); vessel density falls 0.128 % per year (0.07 % per year after adjusting for SSI).
- Defocus: "almost no change in VD with 1 D of defocus and steep drop in VD beyond 2 D"; SSI falls linearly with filter
  OD. Authors' estimate: about 5 % artifactual VD difference between SSI 45 and 80 from the inter-individual slope, about
  15 % if the change comes from attenuation or defocus. Manufacturer minimum SSI 45 (AngioVue), signal strength 6 (AngioPlex).

### Al-Sheikh M et al. 2017, Int J Retina Vitreous 3:13 (image quality, Topcon Triton) - ABS (PMC5430594 exists, not opened)
- 17 healthy eyes, three sessions, the third with ointment to lower the image quality index: projection and banding
  artifacts more frequent at low quality, segmentation errors and motion artifacts not; vessel density superficial ICC 0.8
  between two good scans, 0.3 between good and degraded; deep 0.6 (0.5 without artifact removal) vs 0.3 (0.06).

### Kraker JA et al. 2020, Transl Vis Sci Technol 9(11):7 (device and scan size against metrics) - FT (PMC7545061)
- Healthy eyes (18 for the device comparison, 15 for scan size). AngioVue (software 2017.1.0.151): 304 x 304 for 3x3 mm and
  for 8x8 mm, 400 x 400 for 6x6 mm HD; custom slab "3 um above the ILM to 16 um below the IPL". AngioPlex 3x3 mm: 245 x 245
  A-scans, one X-fast volume; the superficial slab (ILM to IPL) is EXPORTED AT 1024 x 1024 PIXELS (the device upsamples
  245 x 245 samples about four-fold).
- Same eyes, AngioVue, 5 best of 10 frames averaged, larger scans resampled to the 3 mm scale and cropped to the common
  area, axial-length scaled (Table 2; 3x3 / 6x6 HD / 8x8 mm): FAZ area 0.316 +/- 0.08 / 0.313 +/- 0.08 / 0.321 +/- 0.08 mm2
  (no difference); FAZ acircularity 1.23 +/- 0.09 / 1.19 +/- 0.07 / 1.17 +/- 0.05; mean parafoveal intercapillary area
  2003 +/- 248 / 2612 +/- 415 / 7820 +/- 2127 um2; vessel density 49.0 +/- 1.15 / 49.3 +/- 0.72 / 42.8 +/- 1.53 %; skeleton
  end points 1872 +/- 276 / 1535 +/- 96 / 484 +/- 119. => coarser sampling loses capillaries (intercapillary areas grow
  four-fold from 9.9 to 26 um sampling) while the FAZ outline survives, slightly rounder.
- AngioPlex vs AngioVue, manual FAZ on 3x3 mm: 0.281 +/- 0.087 vs 0.275 +/- 0.086 mm2 (unscaled; range 0.152-0.501),
  acircularity AngioVue 1.19 +/- 0.09; no significant device difference for the FAZ.

### Pappelis K, Jansonius NM. 2019, Transl Vis Sci Technol 8(3):3 (Canon OCT-HS100 Angio eXpert, repeatability) - FT (PMC6502070; methods and abstract read)
- 30 healthy eyes; Canon OCT-HS100, OCTA version 2.0, 6x6 mm, "resolution was set to medium (928 x 928 pixels)", repeats
  set to 2, < 10 s per scan; superficial slab = ILM to GCL/IPL border + 50 um, "maximum intensity projection", stored as an
  uncompressed 8-bit bitmap.
- Local Otsu (14 x 14 pixel blocks): parafoveal perfused capillary density 40.0 % (SD 1.8), coefficient of repeatability
  2.7 %, ICC 0.76; peripapillary 44.5 % (1.3), CoR 1.8 %. "Normalized flux index" = mean 8-bit grey value of the vessel
  pixels: 151.2 (6.8) parafoveal, 164.2 (3.9) peripapillary, CoR 13.3 and 7.0 (so perfused pixels sit at about 0.6 of
  full scale in this device's exported image).

### FDA 510(k) summary K222166, Optovue SOLIX (predicate: Avanti, K180660) - FT (PDF from accessdata.fda.gov, text extracted locally; manufacturer document)
- SOLIX: SLD 840 nm, FWHM 50 nm, 120,000 A-scans/s (Avanti 70,000), axial resolution 5 um in tissue (both), scan depth up
  to ~3 mm; motion artifact reduction "Tracking based on IR fundus image + MCT" (both). AngioVue scan patterns: Solix 3x3 mm
  at 400 x 400 (Avanti 304 x 304); Solix 6.4 x 6.4 mm at 512 x 512 (Avanti HD 6x6 mm at 400 x 400); Solix disc 6x6 mm at
  512 x 512 (Avanti HD disc 4.5 mm at 400 x 400); Solix 9x9 and 12x12 mm at 600 x 600.
  => pixel sizes: Avanti 9.9 um (3 mm), 15 um (6 mm HD), 19.7 um (6 mm non-HD, 304); Solix 7.5 um (3 mm), 12.5 um (6.4 mm),
  15 um (9 mm), 20 um (12 mm).
- Vessel extraction: Avanti "uses a global thresholding method that is applied to the entire OCTA image"; Solix "a local
  thresholding method applied to the OCTA image partitioned into sub-regions"; both apply projection artifact removal.
- Repeatability/reproducibility study, "normal" subgroup (30 participants; 3 devices x 3 scans; N = 269 scans), AngioVue
  Retina 6.4 x 6.4 mm, device vessel density (% area), mean (SD between subjects), repeatability SD, reproducibility SD (CV):
  SVC whole image 47.5 (1.8), 1.2, 1.6 (3.4 %); DVC whole image 51.8 (1.7), 1.0, 1.7 (3.2 %);
  SVC centre 1 mm 29.7 (5.4), 2.1, 2.6 (8.7 %); DVC centre 33.0 (6.0), 2.2, 2.8 (8.6 %);
  SVC 1-3 mm ring 47.8 (2.6), 1.8, 2.4 (5.1 %); DVC 53.4 (1.4), 1.1, 1.4 (2.6 %);
  SVC 3-6 mm ring 47.5 (1.8), 1.2, 1.6 (3.4 %), by quadrant T 44.0 (2.4), S 47.5 (2.2), N 50.9 (1.8), I 47.4 (2.2);
  DVC 3-6 mm ring 52.6 (1.6), quadrants 52.3-53.2.
  FAZ (whole retina slab, N = 233 scans): area 0.23 (0.089) mm2, repeatability SD 0.01, CV 4.6 %; perimeter 1.8 (0.38) mm;
  FD-300 48.4 (4.6) %, repeatability SD 2.9, reproducibility CV 8.0 %.
- Scan acceptability 93.7-100 %; main reason for rejecting AngioVue Retina scans "local weak signal"; FAZ boundary edited by
  hand in 19.7 % of AngioVue Retina scans; IPL segmentation edited in 5.2 % (all subgroups, mean age 65.5 +/- 15.3).
- "the vessel density values from SOLIX tended to be within a smaller range than ... Avanti XR"; differences "associated
  with the increased scan density ... and updates to the vessel density software algorithm".

### Device technical chapters known from ABSTRACTS only
- Rosenfeld PJ et al. 2016, Dev Ophthalmol 56:18-29 (ABS; Zeiss AngioPlex): CIRRUS HD-OCT 5000 at 68,000 A-scans/s with
  FastTrac tracking; algorithm "OCT microangiography-complex, which incorporates differences in both the phase and
  intensity information contained within sequential B-scans"; 3x3 and 6x6 mm patterns; colour depth map (superficial red,
  deep green, avascular blue); each en face flow image comes with an en face intensity image.
- Stanga PE et al. 2016, Dev Ophthalmol 56:13-17 (ABS; Topcon): OCTARA ("OCTA Ratio Analysis") on swept-source OCT, aims at
  "improved detection sensitivity of low blood flow and reduced motion artifacts without compromising axial resolution"
  (full spectrum). The formula is in the full text (not open).
- Huang D et al. 2016, Dev Ophthalmol 56:6-12 (ABS; Optovue AngioVue): SSADA; device reports flow area, non-flow area and a
  flow density map on an ETDRS grid.

### Chu Z et al. 2016, J Biomed Opt 21:066008 (metric definitions, OMAG) - FT via WebFetch of PMC4901200 (text and tables)
- Cirrus HD 5000 angiography prototype: 840 nm, 68 kHz, axial ~7 um, lateral ~15 um; cube 2.4 x 2.4 mm, 245 x 245 A-lines,
  4 repeats; 9 tracked cubes montaged to 6.72 x 6.72 mm. OMAG.
- Binarisation: global threshold from the noise in the FAZ + Hessian (Frangi) filter + adaptive threshold; skeleton by
  erosion; perimeter by edge detection. VAD = vessel pixels / all; VSD = skeleton pixels / all; VDI = vessel pixels /
  skeleton pixels (x pixel size = um); VPI = perimeter pixels / all; VCI = perimeter^2 / (4 pi area).
- Normal eyes, n = 5 (Table 7): VAD 0.505 +/- 0.010; VSD 0.143 +/- 0.004 pixel/pixel; VDI 24.07 +/- 0.64 (um); VPI
  0.339 +/- 0.004. Repeat scans of one normal eye: CoV 0.9 % (VAD), 2.1 % (VSD), 1.8 % (VDI).
  => on a binarised en face OMAG image the MEAN vessel width is about 24 um, three to four times a capillary lumen.

### Durbin MK et al. 2017, JAMA Ophthalmol 135:370-76 (Cirrus AngioPlex density, healthy vs diabetic) - FT via WebFetch of PMC5470403 (text and Table 2)
- Cirrus HD-OCT AngioPlex prototype, 3 x 3 x 2 mm, 245 A-scans x 245 positions, 4 repeats, tracking; MAXIMUM projection;
  superficial slab = inner 70 % of [ILM to RPE - 110 um], deep = the outer 30 %, deep slab after model-based removal of
  decorrelation tails. Perfusion density = mean of the binary slab; vessel density = mean of the skeleton scaled by pixel
  spacing "512 pixels per 3 mm" (mm^-1) (so the analysed en face image is 5.86 um/pixel).
- HEALTHY: 50 eyes of 25 participants aged 64.0 +/- 7.1 (Table 2): perfusion density SRL 0.419 +/- 0.007 (0.401-0.436),
  DRL 0.337 +/- 0.034; vessel density SRL 22.5 +/- 0.7 mm^-1 (21.3-23.9), DRL 17.7 +/- 1.9 mm^-1; FAZ area 0.25 +/- 0.10 mm2
  (0.04-0.49), perimeter 2.05 +/- 0.53 mm, circularity 0.82 +/- 0.06. Signal strength > 6 required.
  (Compare the same device's 6x6 mm pattern in Lim 2018: 17.2 mm^-1 and 0.410 at signal strength 10.)

### Yu J et al. 2015, Invest Ophthalmol Vis Sci 56:3212-17 (flow index, healthy Chinese adults) - FT via WebFetch of PMC4455309 (text and tables; equations are images)
- RTVue-XR Avanti, 70 kHz, 840 nm; research protocol 3 x 3 mm with 216 A-scans x 216 positions x 5 repeated B-scans; best
  x-fast and y-fast volumes merged; en face = flow signal "internal to retinal pigment epithelium" (whole retina).
- 76 eyes of 45 healthy subjects aged 36 +/- 11 (24-59). Parafoveal annulus (diameters 1.0 to 2.86 mm): FLOW INDEX (mean
  decorrelation of the en face image) 0.099 +/- 0.013 (0.071-0.127); vessel area density (pixels above a decorrelation
  threshold of 0.08 = noise mean + 2 SD in the capillary-free zone) 0.891 +/- 0.073 (0.691-0.997); capillary-free zone
  area 0.474 +/- 0.172 mm2 (0.128-0.976). Flow index -0.6 % per year, density -0.4 % per year, CFZ +1.48 % per year;
  CFZ larger in women (0.52 vs 0.42 mm2). Same-visit ICC 0.925 / 0.910 / 0.901.
  (With 5 repeats and a whole-retina maximum projection, 89 % of parafoveal pixels are "vessel": the measure depends
  entirely on the slab and threshold.)

### Schmidt TG et al. 2019, Transl Vis Sci Technol 8(1):10 (frame averaging, AngioVue) - FT (PMC6340247; abstract and tables read)
- 19 subjects without retinal disease, 10 AngioVue 3x3 mm frames each, ranked by sharpness, registered and averaged.
  Averaging 5 frames vs 1: 32 % fewer vessel end points, 14 % longer mean vessel length; automatic FAZ area error against
  manual: 0.0257 +/- 0.0339 mm2 (9.9 +/- 12.0 %) for one frame as acquired, 0.0045 +/- 0.0051 mm2 (2.0 %) for 5 averaged;
  best single frame 0.0091 +/- 0.0089 mm2 (4.4 %), Dice 0.948 +/- 0.039 -> 0.964. Little gain beyond five frames.

### Kim AY et al. 2016, Invest Ophthalmol Vis Sci 57:OCT362-70 (metric definitions, Cirrus prototype) - FT (PMC4968771; methods read, values are in figures)
- Cirrus prototype, 840 nm, 68 kHz, 3x3 mm, intensity-based OMAG; en face image analysed as 8-bit, 586 x 585 pixels
  (5.13 um/pixel); slabs: superficial = inner 60 % of [ILM to RPE - 110 um], deep = remaining 40 %.
- Skeleton density SD = skeleton pixels / all pixels; vessel density VD = white pixels / all; fractal dimension by box
  counting of the skeleton; VDI = white pixels / skeleton pixels. Binarisation: FAZ-based global threshold, top-hat filter
  (12 pixels), Hessian filter AND median adaptive threshold. Inter-grader ICC 0.94-0.99.

### Rabiolo A et al. 2018, PLoS One 13:e0205773 (seven binarisation methods on the same images, PLEX Elite 9000) - FT (PMC6193681; methods, Tables 1-3 read)
- Zeiss PLEX Elite 9000: swept source 1040-1060 nm (980-1120 nm full bandwidth), 100,000 A-scans/s, axial ~6 um, transverse
  ~20 um in tissue, OMAG; 6x6 mm = 500 x 500 A-scans; "En face images consist of a 1024x1024-pixel array with 5.9 um
  spacing between pixels" (exported upsampled from 12 um sampling); device projection removal applied to the deep slab;
  signal strength >= 7.
- 44 healthy eyes of 27 subjects aged 47.7 +/- 17.9: "vessel density" (%) of the SAME images by seven published methods
  (Table 2): superficial: multilevel 35.1 +/- 0.7; Otsu 38.8 +/- 2.2; ImageJ default 41.1 +/- 2.2; mean threshold
  45.9 +/- 0.8; adaptive (ARI) 46.2 +/- 3.0; fixed 47.5 +/- 4.9; manual 51.6 +/- 1.9. Deep: 31.7 +/- 4.5 (ARI) to
  46.4 +/- 1.2 (mean), fixed 36.3 +/- 12.6. Radial peripapillary: 40.8-51.8. Between-method ICC mostly 0.26-0.83.
  => the threshold rule moves "vessel density" by up to 16 points on identical images; a target must name its method.

### Linderman R et al. 2017, Transl Vis Sci Technol 6(3):16 (accuracy of FAZ measurement, AngioVue) - ABS (PMC5469394 exists, not opened)
- 116 healthy Caucasian subjects, two 3x3 mm AngioVue scans per right eye: FAZ area manual (superficial slab) 0.240 +/- 0.0965
  mm2; device semi-automatic non-flow tool 0.216 +/- 0.0873; device automatic (full retina) 0.218 +/- 0.0869 mm2; not
  correcting for axial length gives errors of up to 25 % in area.

### Spaide RF, Curcio CA. 2017, JAMA Ophthalmol 135:259-62 (default slabs at the fovea) - ABS
- Default segmentation of Cirrus 5000, RTVue XR Avanti and Triton, 3x3 mm, one normal macula against histology: "The
  segmentation slab designed to isolate the superficial vascular plexus included the deep vascular plexus in the central
  macula for all 3 instruments"; none follows the anatomical layers there.

### Cheng Y et al. 2015, J Biomed Opt 20:116004 (statistics of motion contrast) - ABS - phantom and ANIMAL validation
- Random-phasor-sum model of the complex OCT signal; derives the distributions of the amplitude-differential and the
  complex-differential OCTA signals for static and flowing voxels and from them thresholds, the residual classification
  error and the gain from averaging. Not opened in full; cited by the Heidelberg chapter as a basis of its probabilistic
  algorithm.

### Mao J et al. 2025, Biomed Opt Express 16:142-158 (Monte Carlo simulation of OCTA) - ABS
- Full-spectrum Monte Carlo engine with moving scatterers reproduces OCT speckle, OCTA decorrelation maps of a vessel
  phantom and "the gradual saturation of decorrelation" with speed. A physics-level forward model exists but is far
  heavier than needed for en face image synthesis.

### Rocholz R et al. 2018, "SPECTRALIS Optical Coherence Tomography Angiography (OCTA): Principles and Clinical Applications", Heidelberg Engineering Academy tutorial (manufacturer white paper, September 2018) - FT (PDF, text extracted locally; Figure 3 with the numeric slab offsets is an image and was NOT read)
- Algorithm: static tissue and perfused vessels "follow two distinct distributions"; from "a short time-series of samples
  (from 4 to 7 repeated scans)" the algorithm "computes the probability that a given pixel follows the OCT signal
  distribution of perfused vasculature (flow) rather than the distribution of static tissue. For this reason, SPECTRALIS
  OCTA images have an almost binary, high-contrast appearance". Other algorithms "provide non-zero values for static
  tissue components", giving lower contrast. More repeats (4 -> 7) raise the contrast.
- No spatial filtering: output "at the original resolution (i.e. 5.7 um to 11.4 um laterally and 3.9 um in depth)";
  "unfiltered SPECTRALIS OCTA images tend to be noisier than highly filtered images from other OCTA devices".
- Patterns: 10 x 10 deg (~2.9 x 2.9 mm) at 5.7 um/pixel, 512 A-scans x 512 B-scans (High Resolution mode); 30 x 15 deg at
  11 um/pixel (High Speed mode); smallest capillaries "approximately 8 um" so coarser sampling limits confidence.
- TruTrack: eye position from cSLO images; B-scans re-acquired at the correct location in real time; no orthogonal
  registration; acquisition takes longer.
- En face: SUM projection over the slab (or mean = sum / local slab thickness), then a contrast function: "the contrast
  setting determines which sum value is mapped to white"; sum 0 is always black; examples for the full-retina slab:
  contrast 1:40 (low, FA-like), 1:23 (small capillaries visible, "the brightness of larger vessels begins to saturate"),
  1:10 (saturated). Sum-projection brightness "is closely related to the vessel lumen within the SVC slab and decreases
  with increasing distance from the fovea because of SVC thinning".
- Slabs: NFLVP, SVP (together SVC), ICP, DCP (together DVC), avascular complex, choriocapillaris, choroid, contiguous
  without gaps; ICP boundaries are constant offsets from the lower boundary of the IPL (numbers only in Figure 3).
  Projection artifact removal as post-processing for the deeper slabs.

### Kashani AH et al. 2017, Prog Retin Eye Res 60:66-100 (review) - FT (PMC5600872; sections 2.5 and 4 read)
- Section 2.5 restates the saturation problem: for the commercial OMAG protocol "the separation time between two
  consecutive B-scans is about 3.4 ms. At this time scale, the saturation velocity is lower than 0.3 mm/s" (from Choi WJ
  2016), capillary RBC speeds 0.3-3.3 mm/s (Bedggood and Metha 2012), "therefore, the OMAG signal may be saturated and only
  related to ... the red blood cell concentration"; yet longer interscan times visibly raise the signal of slow-flow
  regions (VISTA), "applicable to much slower flows, typically < 300 um/s".

### Hirano T et al. 2018, Sci Rep 8:9380 (axial flow profiles, Spectralis) - FT (PMC6010462; methods and results read)
- 22 healthy right eyes, age 34.0 +/- 6.9 (22-55). Spectralis OCT2: 880 nm, 7 um OCT resolution in tissue, 85 kHz, 1.2 mW;
  software 6.9.2.700, full-spectrum probabilistic OCTA ("associates a probability of flow ... to each voxel"); 15 x 15 deg
  and 15 x 5 deg scans at 768 A-scans per 15 deg (about 6 um per A-scan); results with and without 3-D projection artifact
  removal "qualitatively similar".
- Large superficial vessels removed for the capillary profiles: multiscale vesselness on the ILM-to-IPL/INL projection,
  cut-off scale 5 pixels (about 28.5 um), brightest 9 % of pixels taken as large vessels.
- Sharp density peaks at the inner and outer border of the INL (intermediate and deep plexus) in all parafoveal (2.5-3.75
  deg) and perifoveal (6.25-7.5 deg) quadrants and from 12.5 deg nasal to 22.5 deg temporal; superficial plexus as two
  peaks parafoveally; a fourth, nerve-fibre-layer plexus at 3-5 deg. En face: vortex-like loops around a central point in
  the deep plexus only. (The depth values belong to the topic "plexuses"; used here for what the device resolves.)

### An D et al. 2018, Exp Eye Res 170:13-19 (OCTA against histology of the same donor eye) - ABS
- 13 normal human donor eyes, central retinal artery cannulated and perfused with packed human red cells, custom OCTA
  during perfusion, then endothelial labelling and confocal microscopy of the flat mount; gradable OCTA in 4 of 13 eyes,
  4.5 +/- 1.3 h post mortem; 23 matched image pairs.
- Capillary diameter 10.2 +/- 2.4 um on OCTA against 8.2 +/- 2.4 um in histology (P < 0.001); density of vascular
  structures 40.2 +/- 10.1 % against 52.1 +/- 9.3 % (P < 0.001); arteries and veins "had similar pixel intensity"; veins
  wider than their paired arteries on OCTA.

### Tan PE et al. 2015, Invest Ophthalmol Vis Sci 56:3989-96 (speckle-variance OCT against histology) - ABS (full text refused the request)
- Prototype speckle-variance OCT, 3 mm superior to the disc, 14 healthy eyes; perfusion-labelled histology of 12 other
  donor eyes at the same eccentricity. Four capillary networks distinguished (nerve fibre layer, ganglion cell layer,
  IPL/INL border, INL/OPL border). "no statistical differences in mean capillary diameter between svOCT images and
  histology for all networks other than the RGC capillary network. Capillary density measurements were significantly
  greater in svOCT images, except in the RGC capillary network." Numbers not available to me.
