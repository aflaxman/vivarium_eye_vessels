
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
