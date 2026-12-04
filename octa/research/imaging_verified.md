# Verification of "How an OCTA instrument turns flow into an en face image"

Independent check of `imaging.md` (2 December 2026). Based on articles retrieved from PubMed and PubMed Central,
on one FDA summary and on one manufacturer tutorial; every source is named with its DOI link in section 6.

Verdict in one paragraph: the report copies its sources accurately (27 of the 35 checked claims are right as
written, 8 need a correction, none is invented), but three of its conclusions do not hold. (1) Its working model
of the flow response (Su 2016 phantom, saturation at 5.8 mm/s, capillaries at 0.2 to 0.55 of the brightness of
large vessels) is contradicted by a direct in vivo measurement that it missed: in healthy human capillaries the
OCTA signal follows 1 - exp(-alpha t) with alpha about 2 per ms, so it is more than 99 % saturated at 3 ms
(a 600 kHz research instrument at 1050 nm, four subjects; read as page extract, backed by a second paper of
the group read in full). The default should be "saturated", with the brightness of a capillary set by how much
of the beam lies on the lumen; Su's speed law stays as the alternative preset.
(2) Its static background of 0.03 is a phantom value; in real eyes the en face background of the same instrument
has a mean of about 0.02 and an SD of about 0.008 (equations that the report could not read; read here).
(3) The additive widening of about 5 um does not come out of a Gaussian blur; it comes out of the saturating
overlap law that Su fitted, and it is established only for lumens of 3.6 to 38.7 um (AngioVue) and for
arterioles and venules around 50 um (PLEX Elite), both at 10 um sampling.
One number was taken from an abstract that an erratum has replaced (FAZ area, Linderman 2017).

How to read the verdicts
- confirmed: I opened the source in this session and value, unit, spread, n, population, method and place agree.
- corrected: something in the claim is wrong or mislabelled; before and after are in section 2.
- "page extract": the publisher does not let PMC serve the XML; the PMC page was read through WebFetch, which
  returns extracts written by a small model (quotes limited to 125 characters, tables restated). Numbers agreed
  with the report in every case and, where the abstract carries them, with the PubMed abstract. Figures unread.
- "abstract": only the PubMed abstract could be opened; a value in a full text may differ (it did once).
- Derived = arithmetic of mine on quoted numbers, never a published value.

## 1. The table of targets, corrected

Kind: A anatomical, I instrument, D device metric. Rows 31 to 37 are new.

| # | Quantity (kind) | Value | Spread | n, population | Device, method, place | checked | Note |
|---|---|---|---|---|---|---|---|
| 1 | Apparent width minus lumen (I) | +5.7 um | SD 3.2 | 273 segments (mean length 102 um), 15 subjects: 4 healthy, 4 diabetic retinopathy, 4 vein occlusion, 3 sickle cell; lumens 3.6 to 38.7 um (mean 14.2, SD 6.3); OCTA 19.9, SD 5.9 (11 to 42) | AngioVue 3x3 mm, superficial + deep superimposed, against AOSLO fluorescein; extrema of the derivative of the mean profile; Mo 2016, Results "Larger Lumen Diameters" | confirmed | "No association" with calibre holds for 3.6 to 38.7 um only. A linear blur cannot give it (section 3, item 3) |
| 2 | Smallest apparent width (I) | 11 um | range minimum | same | same | confirmed | An observed minimum of 273 segments, not a tested floor |
| 3 | Width after Otsu minus adaptive-optics lumen (I) | +4.7 um at 10 um sampling; +4.2 um at 18 um | 95 % CI 4.0 to 5.4; 3.5 to 4.9 | 240 sites (147 arteries, 93 veins), 27 eyes of 15 healthy subjects, 30.9 (6.2) y | PLEX Elite 9000 prototype, slab ILM to IPL, bilinear upsampling to 0.8 um, Otsu; Yao 2021 Tables 2 and 3 | corrected | Values right. By size: lumen below 45 um (37.7, SD 5.1) +4.7 / +6.1; 45 um and above (60.8, SD 13.5) +4.6 / +2.7. So not independent of calibre at 18 um sampling. "Vessels 25 to 100 um" is not in the text or tables |
| 4 | Mean vessel width of a binarised image, VDI (D) | 24.07 um; area fraction 0.505; skeleton fraction 0.143 | SD 0.64; 0.010; 0.004 | 5 normal subjects | Cirrus prototype, OMAG, montage 6.72 mm of nine 2.4 mm cubes (245x245, 4 repeats), whole retina without nerve fibre layer, maximum projection; Chu 2016 Table 7 | confirmed (page extract) | Pixel size of the analysed image is not given; 0.505 / 0.143 = 3.5 pixels, so about 6.8 um per pixel (derived) |
| 5 | Value of static scatterers, phantom (I) | 0.030 (paper) and 0.036 (blood at rest, range 0.0332 to 0.0435) | SD 0.0047, 0.0045 | phantom | AngioVue, 2 repeats, about 5 ms; EN FACE MAXIMUM PROJECTION, mean of pixels above half maximum; Su 2016 Sec. 2.4, 3.1 | corrected | Value right. It is not a voxel value and not retina. The background of a real en face image is row 8: lower |
| 6 | Saturated value against channel width (I) | 0.278 (8 um), 0.303 (12), 0.338 (24), 0.342 (32), 0.362 (64); plateau Dsm 0.37 / 0.33 / 0.31 and B 0.32 / 0.47 / 0.63 at steps 11.5 / 17.4 / 23.0 um | - | phantom, channels 17 um deep, blood at haematocrit 40 % | same; Su 2016 Tables 1 and 2, Eq. 5 | confirmed | The overlap law of Eq. 5, Dsat ~ o / (B (1 - o) + o), o = share of the beam on the lumen, is the useful part (section 3, item 3) |
| 7 | Speed response, phantom (I) | D = (Dsat - D0)(1 - exp(-3 v / Vsat)) + D0; Vsat 5.83 mm/s (7.92, 5.85, 4.23, 5.46, 5.67 for 8 to 64 um) | SD 1.33 | 5 channel widths | same; Su 2016 Eq. 1, Table 1 | confirmed | Right as a phantom result. As the model of retinal capillaries it is contradicted in vivo: row 31 |
| 8 | Background of the en face image inside the FAZ (I) | mean Da = 5.60e-5 S - 0.0391; SD Dsd = 5.58e-6 S + 0.00215; fixed 97.5th percentile 0.0347. In the 16 scans: mean 0.012 to 0.029, SD 0.007 to 0.009. Floor below S about 900 | about normal | 16 scans of 8 healthy participants, SSI 61 to 78; same line with neutral density filters (5 subjects) | AngioVue 6x6 mm (304x304), maximum projection ILM to IS/OS; S = log reflectance of the device, R = 6.88e-7 x 10^(S/800); Gao 2016 Eq. 1 to 4, Fig. 2 | confirmed, completed | The report could not read the equations (images). Read here from the equation and figure files. At S = 1067 (mean of the FAZ discs): mean 0.021, SD 0.008 (derived) |
| 9 | Flow index (D) | 0.099; noise threshold 0.08 = mean + 2 SD in the capillary-free zone; area fraction above it 0.891 | SD 0.013 (0.071 to 0.127); 0.073 (0.691 to 0.997) | 76 eyes of 45 subjects, 36 (11) y | RTVue research protocol 216x216, 5 repeats, 270 B-scans per s, whole retina, annulus 1.0 to 2.86 mm; Yu J 2015 | confirmed (abstract, page extract) | - |
| 10 | Contrast parafovea against FAZ, DSNR (I) | 6.78 split spectrum; 4.57 pixel averaging; 3.30 full spectrum | SD 0.82; 1.08; 0.81 | 6 eyes of 3 subjects | research swept source, 200x200 over 3 mm, 8 repeats at 2 ms, 4 bands, maximum projection; Jia 2012 Table 1 | confirmed | - |
| 11 | Connectivity of the skeleton (I) | 0.82 (full spectrum 0.61) | SD 0.07 (0.08) | same | fixed threshold, skeleton, connected / all; Jia 2012 Table 1 | confirmed | Added: 0.96 / 0.93 / 0.80 for superficial / intermediate / deep plexus of commercial AngioVue volumes after projection-resolved processing, 15 healthy eyes (Wang 2017, page extract) |
| 12 | One frame against five averaged (I) | end points -32 %, vessel length +14 %; automatic FAZ area error 9.90 % to 1.96 % (0.0257 to 0.0045 mm2) | SD 12.04, 2.01 (0.0339, 0.0051) | 19 subjects | AngioVue 3x3 mm; Schmidt 2019 abstract, table | confirmed | - |
| 13 | Vessel length density next to the FAZ, full thickness | 31.5, 32.3, 34.4 mm^-1 (AOSLO fluorescein); 31.4, 31.7, 33.6 (OCTA) | SD 4.2, 6.0, 7.1; 4.3, 6.0, 6.8 | 15 subjects, 11 of them with vascular disease | annuli 100, 200, 300 um from the FAZ margin; Mo 2016 | confirmed | Not a target for healthy anatomy: the healthy four are not reported apart. Use it as "OCTA agrees with fluorescein within 4 to 6 %" (kind I) |
| 14 | FAZ area, superficial or whole-retina slab | 0.266 (0.071 to 0.527; 70 eyes); 0.270 (152 eyes); 0.28 (135 eyes); 0.289 (113 eyes); manual 0.257 against device 0.231 and 0.234 (116 subjects); 0.25 (148 eyes); 0.25 (50 eyes, 64 y); 0.250 (65 eyes at signal strength 10); 0.23 (Solix) | SD 0.097; 0.101; 0.10; 0.108; 0.104, 0.094, 0.093; 0.11; 0.10; 0.097; 0.089 | as given | AngioVue 3x3 mm unless named; Samara 2015, Garrity 2017, Coscas 2016, Iafe 2016 (abstracts); Linderman 2017 with its erratum; Lavia 2019; Durbin 2017; Lim 2018; FDA K222166 | corrected | "0.240 manual, 0.216 to 0.218 device" came from the PubMed abstract; the erratum replaced them (section 2, item 1) |
| 15 | FAZ area, OCTA against fluorescein (I) | +1.8 % (0.384 against 0.378 mm2) | SD 1.2 | 15 subjects (mixed) | Mo 2016 | confirmed | - |
| 16 | FAZ shape (A/I) | perimeter 2.05 mm; circularity 0.82; acircularity 1.23 / 1.19 / 1.17 at 3 / 6 / 8 mm; 1.14 (148 eyes) | SD 0.53; 0.06; 0.09 / 0.07 / 0.05; 0.05 | 50 eyes; 15 eyes; 148 eyes | Durbin 2017 Table 2; Kraker 2020 Table 2; Lavia 2019 | confirmed | Kraker excluded 4 of 28 healthy subjects for a "fragmented" FAZ (vessels across it) |
| 17 | Area density, AngioVue 3x3 mm superficial (D) | 46 % (own threshold, parafovea); 49.0 % (custom script, whole image, 5 frames); 52.58 % (device, 2016); 0.46 (Otsu, maximum projection, projection-resolved); 47.8 % whole and 50.5 % parafovea (device software "phase 7" with projection removal); 73.2 % on 6x6 mm with the noise threshold 0.0347 | SD 2.2; 1.15; 3.22; 0.05; 2.8, 2.8; CV 8.5 % | 163; 15; 135; 46 scans; 148; 25 eyes | Shahlaee 2016, Coscas 2016 (abstracts); Kraker 2020; Hormel 2018; Lavia 2019; Gao 2016 Table | confirmed | Two values added. A threshold at the noise level calls 73 % of the image vessel |
| 18 | Area density, Solix 6.4 mm, device (D) | SVC 47.5 %; DVC 51.8 %; centre 29.7 % and 33.0 %; SVC 3 to 6 mm ring nasal 50.9 %, temporal 44.0 % | SD 1.8; 1.7; 5.4; 6.0; 1.8; 2.4; repeatability SD 1.2 and 1.0 | 30 normal subjects, 269 scans | FDA K222166, R&R table | confirmed | The SD is over the 269 scans (3 devices x 3 scans), not purely between subjects |
| 19 | Cirrus device measures, superficial (D) | 3x3 mm: 0.419 and 22.5 mm^-1; 6x6 mm at signal strength 10: 0.410 and 17.17 mm^-1 | SD 0.007, 0.7; 0.028, 1.12 | 50 eyes (64 y); 65 eyes (27 y) | Durbin 2017 Table 2 (prototype, page extract); Lim 2018 Tables 2 and 3 | confirmed | Do not use Durbin's SD as spread between people: 1.7 % of the mean, below the repeatability of the same measure (2.8 to 3.3 %, Lei 2017) |
| 20 | Effect of sampling on one eye (I) | skeleton density 13.43 to 5.91 mm^-1 (3 to 6 mm, AngioVue); intercapillary area 2003 / 2612 / 7820 um2, end points 1872 / 1535 / 484, area density 49.0 / 49.3 / 42.8 % (3 / 6 HD / 8 mm) | SD 1.76, 1.31; 248 / 415 / 2127; 276 / 96 / 119; 1.15 / 0.72 / 1.53 | 113 eyes; 15 eyes | Iafe 2016 (abstract); Kraker 2020 Table 2 (5 best of 10 frames averaged, larger scans resampled bicubically to the 3 mm scale) | confirmed | If Iafe's skeleton was taken on the 304x304 grid, the skeleton fills 13.3 % of the pixels at 3 mm and 11.7 % at 6 mm (derived): the "halving" is mostly the doubled pixel |
| 21 | Slope of density on signal strength (I) | AngioVue 3 mm: 0.509 (filter), 0.442 (defocus), 0.378 (repeat scans), 0.256 (left against right), 0.152 (between people) % per SSI unit; 0.83 on 6 mm with a fixed threshold (R2 0.72); Cirrus +1.44 mm^-1 (1.10 to 1.78) and +0.03 (0.02 to 0.04) per unit; 12.71 / 14.56 / 16.18 / 17.17 mm^-1 at 7 / 8 / 9 / 10 | - | 8; 8; 41; 41; 41; 25; 55; 446 eyes | Yu JJ 2019; Gao 2016; Lei 2017; Lim 2018 | confirmed | The Cirrus slope is from differences between repeated scans of an eye |
| 22 | Spread of density with the threshold rule (D) | superficial 35.1 (multilevel), 38.8 (Otsu), 41.1 (default), 45.9 (mean), 46.2 (adaptive), 47.5 (fixed), 51.6 (manual) %; deep 31.7 to 46.4 % | SD 0.7 to 4.9 | 44 healthy eyes of 27 subjects | PLEX Elite 6x6 mm, exported 1024x1024; Rabiolo 2018 Table 2 | confirmed | Same message in Mehta 2019 (21 healthy eyes) and Arrigo 2021 (13 rules, 30 volunteers), abstracts |
| 23 | Maximum against mean projection (I) | 0.46 against 0.36 (SVC); 0.51 against 0.45 (ICP); 0.46 against 0.42 (DCP); slab thickness 52.9 um (SVC), 31.8 um (ICP) | SD 0.04 to 0.09 | 46 scans of 10 healthy subjects | AngioVue volume, projection-resolved, Otsu, FAZ excluded; Hormel 2018 Table 2 | confirmed (page extract) | The table is for healthy eyes only |
| 24 | Projection replica in deeper slabs (I) | Pearson r above 0.44 (no removal), -0.2 to -0.3 (slab subtraction), within 0.1 of zero (projection-resolved; deep slab -0.2) | - | 13 healthy eyes, 25 to 58 y | AngioVue 3x3 mm; Zhang M 2016 Sec. 4.3, Fig. 6 | corrected | Each slab is correlated with ALL shallower slabs together (intermediate against superficial; deep against superficial + intermediate; outer retina against the three), not with the superficial slab alone |
| 25 | Lines of low correlation per scan (I) | 3x3 mm: 0.78 (AngioVue), 1.04 (Spectralis, 256x256), 1.56 (Nidek), 1.93 (Triton), 4.93 (AngioPlex); 6x6 mm: 0.33, -, 7.89, 2.67, 5.74 | SD 1.09, 1.13, 1.99, 2.32, 4.05; 0.62, -, 5.91, 4.20, 5.43 | 27 healthy eyes, 28 (6) y | correlation with the neighbouring line below 0.4, superficial slab; Li 2018 | confirmed (abstract, page extract) | - |
| 26 | Share of scans with a visible artifact, healthy adults (I) | any 46.4 %; motion 16.0 %; blink 9.9 %; Z offset 4.4 %; shadow 3.9 %; tilt 3.9 %; refractive shift 2.8 %; defocus 2.2 %; projection 1.7 %; segmentation 1.1 %; severe motion 5.5 % and poor quality 16.4 % of AngioVue images | - | 181 eyes (Triton 4.5 mm); 663 images of 116 healthy eyes (54 y) | Abu-Yaghi 2022 Table 1; Kamalipour 2021 | confirmed | Added: of 182 healthy AngioVue eyes 4 were excluded for quilting or motion, 9 for tilt, 12 for low signal, 2 for segmentation (Lavia 2019) |
| 27 | Repeatability of device density (I) | Cirrus healthy: CV 2.6 to 3.2 % (length), 2.8 to 3.3 % (area); Solix: SD 1.2 on 47.5; AngioVue fixed threshold: within-visit CV 4.4 %, between people 8.5 % (1.8 % and 4.8 % adjusted); Spectralis CV 1 to 4 % | - | 40; 30; 25 eyes; a subset of 41 | Lei 2017 Table 1 (page extract); FDA K222166; Gao 2016 Table; Corvi 2020 | confirmed | - |
| 28 | Agreement between devices on the same eyes (I) | means 46.5 to 48.7 %; Spearman r between devices -0.16 to 0.35 | SD 2 to 4 | 19 healthy eyes, 35 (8) y | AngioTool on four devices; Munk 2017 | corrected | The Heidelberg prototype scanned 4.3 x 1.5 mm, not 3x3 mm. Same eyes, four devices, 16 eyes: FAZ agrees (ICC above 0.95), density and fractal dimension do not (Lu 2021, abstract) |
| 29 | Nasal against temporal density | 19.63 against 14.78 mm^-1 (Cirrus 6 mm outer ring); 50.9 % against 44.0 % (Solix 3 to 6 mm ring); 49.9 % against 48.9 % (AngioVue 3 mm parafovea) | SD 1.00, 2.19; 1.8, 2.4; 2.7, 3.0 | 65 eyes; 30 subjects; 148 eyes | Lim 2018 Table 2; FDA K222166; Lavia 2019 | confirmed | - |
| 30 | Capillary width and area density, OCTA against histology of the same tissue | 10.2 against 8.2 um; 40.2 % against 52.1 % | SD 2.4, 2.4; 10.1, 9.3 | 23 image pairs, 4 of 13 donor eyes | custom OCTA during perfusion with red cells; An 2018 | confirmed (abstract) | Full text not accessible |
| 31 | NEW. Saturation of the capillary signal in vivo (I) | OCTA(t) = beta (1 - exp(-alpha t)); alpha about 2 per ms in the superficial + intermediate capillaries; deep plexus 0.7 of that (0.85 in a representative eye of the second study); two example capillaries 0.88 and 1.99 per ms; display range 0.1 to 2.5 per ms; vessels above 40 um decayed at the shortest interval. At 3 ms the superficial signal is "more than 99 % saturated" | segment CV 0.16 to 0.19 between repeats | 4 healthy subjects x 4 sessions; 37 healthy eyes of 26 subjects | research swept source 600 kHz, 1050 nm, spot about 10 um FWHM, 5 to 10 repeats, intervals 0.83 to 7.5 ms; Hwang 2023 Sec. 3.1, 4.4 (page extract, read twice); Hwang 2025 (full text) | new | alpha is a decay rate, not a speed. At 5 ms a capillary is below 95 % of its plateau only if alpha is below 0.6 per ms (derived) |
| 32 | NEW. Width on OCTA minus width on fundus photographs (I) | +17.6 um (arteries +18.2, veins +15.1; vessels up to 94.5 um +19.3, wider +15.6); 112.2 against 94.5 um | SD 16.3, 16.2 | 312 vessels, 29 healthy eyes and 20 with optic atrophy | widest artery and vein per quadrant on a 3.4 mm circle round the disc; Ghasemi Falavarjani 2017 (abstract; device not named there) | new | Three times the widening of rows 1 and 3; another reference method (the blood column of a photograph) |
| 33 | NEW. Default slabs of the AngioVue software with projection removal (I) | superficial plexus: ILM to 9 um above the IPL/INL junction; deep complex: from there to 9 um below the OPL/ONL junction; no overlap | - | - | "predefined boundaries provided by Optovue software", phase 7; Lavia 2019 Methods, Fig. 1 | new | Device density on these slabs: deep complex 52.7 (3.3) %, intermediate 45.4 (4.2) %, deep plexus 31.6 (4.4) % (custom split 6 um below INL/OPL) |
| 34 | NEW. Fractal dimension, healthy (D) | 1.694 superficial, 1.695 deep (binarised image, 12x12 mm PLEX Elite, no projection removal); 1.790 superficial, 1.865 deep (skeleton after Huang threshold, 6x6 mm Triton) | SD 0.010, 0.007; 0.009, 0.003 | 43 eyes, 30 y; 2189 eyes, 50 y | box counting; Arnould 2022 Table 2; Song 2022 Table 2 | new | Fills the gap named in section 3 item 10 of the report. Method dependent by 0.1 to 0.17 |
| 35 | NEW. Spectralis metrics, healthy (D) | superficial area density 32.18 % (high resolution) and 33.07 % (high speed); length density 8.30 and 7.38; deep 26.47 % and 27.75 %; 10.88 and 9.62 | SD 2.80, 2.86; 0.53, 0.30; 5.09, 4.25; 0.97, 0.82 | 41 healthy eyes | 15 x 10 deg (4.4 x 2.9 mm), 768 or 384 A-scans x 256 B-scans (5.73 or 11.46 um by 12 um), 3.87 um per pixel in depth; Hessian + Huang threshold and local median threshold; Corvi 2020 Tables 1 and 2 | new | The unit of the length density is not stated in the passages read |
| 36 | NEW. Line artifacts as a share of B-scan positions (I) | bright lines 0.020 without tracking; drift lines 0.0031 with tracking; after tracking and merging: residual lines 0.0010, distorted lines 0.0005, stretch 0.0021 | - | 10 healthy participants, 40 acquisitions | AngioVue 3x3 mm, 304 positions in 2.9 s; prevalence = (rows + columns) / 2N; Camino 2016 Table 1 (page extract) | new | 0.020 x 304 is about 6 lines per raw volume, 2 per second (derived): the generative rate before tracking |
| 37 | NEW. Exported image of the swept-source Zeiss and Topcon devices (I) | PLEX Elite: 1024x1024, 2.9 um per pixel at 3 mm, 5.9 um at 6 mm; Triton 6x6 mm (320x320): analysed at 1024x1024 | - | - | Chu 2021; Rabiolo 2018; Song 2022 | new | The Zeiss export is a fixed 1024 grid, not "four times the acquisition" |

### Instrument parameters of the report (its section 5 and table B): what changed

| Parameter | Report | After checking | checked |
|---|---|---|---|
| A-scan rates, patterns, repeats (AngioVue 70 kHz, 304 or 400, 2 repeats, two volumes; AngioPlex 68 kHz, 245 x 4 and 350 x 2; Spectralis 85 kHz, 7 repeats; Nidek 53 kHz, 256, 2 / 4 / 8; Triton 100 kHz, 256 or 320, 4 repeats) | as given | agree with Li 2018 Table 1, Munk 2017, Lim 2018, Kraker 2020, Kamalipour 2021 | confirmed |
| Solix: 120 kHz, 840 nm (FWHM 50 nm), 5 um axial; 3 mm 400x400, 6.4 mm 512x512, 9 and 12 mm 600x600; tracking + merging; local threshold | as given | agree with FDA K222166. Repeats and lateral resolution are not in it | confirmed |
| PLEX Elite repeats | "4 on 3x3 and 9x9 [Yao2021]" | Yao says so. 12x12 mm: 500x500 at 24 um, TWO repeats (De Pretto 2019). 6x6 mm: no opened source gives the repeats | corrected |
| Spectralis patterns and interscan time | 10 deg 512x512 at 5.7 um; 6.6 to 7.2 ms | also 15 x 10 deg with 768 or 384 A-scans x 256 B-scans, B-scans 12 um apart (Corvi 2020), and 768 A-scans per 15 deg (Hirano 2018): 768 / 85 kHz = 9.0 ms, about 10 ms with fly-back (derived). Repeats are set by the user: 4 to 7 (tutorial), 7 (Li 2018), "ART 5" (Corvi 2020), 13 (prototype, Munk 2017) | corrected |
| Headline "2 to 7 B-scans taken 3 to 7 ms apart" | - | 3.3 to about 10 ms once the Spectralis 768-A-scan patterns are counted (derived) | corrected |
| AngioVue superficial slab, 2017 software | "3 um above ILM to 16 um below IPL [Kraker2020]" | Kraker calls that a custom slab. Default with projection removal: row 33. Kamalipour 2021 writes "ILM to 10 um below the inner plexiform layer" | corrected |
| Spectralis slab offsets | "numbers in a figure, not read" | Figure 3 of the tutorial is a schematic WITHOUT numbers (page rendered and read). The offsets remain unsourced | corrected |
| Zeiss export | "four times the linear sampling" | fixed 1024x1024: 4.2 times for 245 A-scans, 3.4 for 300, 2.05 for 500 (row 37). Not verified for the 350x350 pattern | corrected |
| Assumed axial length | 23.95 mm AngioVue; "not published for the other devices" | 23.95 mm confirmed by the manufacturer (Linderman erratum); 24.46 mm AngioPlex (Kraker 2020, in a source of the report); Triton: scale factor 1 at 23.82 mm as used by Song 2022 | corrected |
| Lateral point spread | AngioVue 8.6 um FWHM measured | measured on a bench through a 60 D lens with a knife edge, no eye: a lower bound. Nominal 15 to 20 um of the other devices are manufacturer figures of unstated definition. No source measures the spot in an eye | confirmed |
| SSADA on the commercial device: 11 bands of 12.4 nm, angiogram about 18 um axial, median subtraction per B-scan | "Commercial RTVue-XR" | Gao 2015 optimised the algorithm on the commercial hardware; the paper does not say that the shipped software uses these values. The 160 voxels per A-line of the exported decorrelation volume (Gao 2016) fit a four-fold coarser axial grid | confirmed |
| Static background | 0.030 to 0.036 "voxel"; en face 97.5th percentile 0.0347 | phantom maximum-projection values; in the eye mean about 0.02, SD about 0.008, both linear in S (row 8) | corrected |
| Flow response | Su's equation as working model | default saturated; alternative parameter alpha with a centre of 1.5 to 2 per ms (row 31) | corrected |
| Tracking of the AngioVue: infrared fundus video 30 Hz, rescans after motion above 60 um; latency up to 33 ms | as given | Camino 2016 | confirmed (page extract) |
| En face projection: maximum (Optovue, Zeiss prototype, Canon), sum or mean (Heidelberg) | as given | Jia 2012, Gao 2015 and 2016, Durbin 2017, Chu 2016, Pappelis 2019, Heidelberg tutorial | confirmed |
| Canon export 928x928, 8 bit, vessel pixels at 151 (SD 6.8) of 255, slab ILM to GCL/IPL + 50 um | as given | Pappelis 2019 | confirmed |

## 2. Corrections, before and after

1. FAZ area of Linderman 2017 (report sections C5, E, target 14, key numbers).
   Before: manual 0.240 +/- 0.097 mm2, device 0.216 and 0.218 mm2, errors up to 25 % without axial length.
   After: manual 0.257 +/- 0.104, semi-automatic 0.231 +/- 0.0939, automatic 0.234 +/- 0.0933 mm2; errors up to
   31 % (mean 8.3 %); repeatability 0.022 / 0.046 / 0.060 mm2. The model eye length had been wrong (24.81 for
   23.95 mm). Where: erratum, Transl Vis Sci Technol 6(4):17, and the corrected full text in PMC. The PubMed
   abstract still carries the old numbers.
2. Noise of the en face image (A5, target 8, parameter table). Before: "coefficients are in equation images, not
   read". After: Da = 5.60e-5 S - 0.0391, Dsd = 5.58e-6 S + 0.00215, threshold Dt = 6.69e-5 (S - Soffset) - 0.035
   with a minimum at S - Soffset = 787, R = 6.88e-7 x 10^(S/800); table: density 73.2 % (fixed threshold) and
   70.7 % (adjusted) in the macula, 87.2 and 85.1 % round the disc. Where: Gao 2016, Eq. 1 to 5 and Table, read
   from the image files of the article in the PMC open-data collection.
3. Static value of Su 2016 (A1, A5, target 5, parameter table). Before: "raw voxel value of static scatterers
   0.030 to 0.036". After: values of the en face maximum projection over a phantom (mean of pixels above half
   maximum), paper and blood at rest; not voxel values and not tissue. In eyes the en face mean is 0.012 to 0.029.
4. Choi WJ 2016 (A2 table). Before: saturation 7.5 mm/s at 0.05 ms to 1.3 mm/s at 0.28 ms listed as the result of
   the Intralipid phantom. After: Table 2 is "Simulated time interval-saturation velocity pairs" from the
   authors' model; the experiment (Intralipid, 4 ms, 0.5 to 8 mm/s, channels 15 to 120 um) showed no dependence
   on speed. "Below 0.3 mm/s at 3.8 ms" is the model.
5. Gorczynska 2016 (A1, A6, key numbers). Before: contrast-to-noise of the algorithms "on healthy eyes", "one
   subject". After: the numbers are those of subject N1 of three; the ratio is choriocapillaris against
   photoreceptor layer (their Eq. 9; also in the PubMed abstract), not retinal vessels against background.
   For N2 and N3: 0.85 / 1.05 / 1.12 / 1.46 and 0.70 / 1.13 / 1.16 / 1.48 (speckle variance / amplitude
   decorrelation / SSADA / phase variance), page extract.
6. Projection replica (C6, D1, target 24). Before: correlation "with the superficial slab". After: with all
   shallower slabs together.
7. AngioVue slab of 2017 (table B). Before: default. After: custom slab of Kraker 2020; default in row 33.
8. Spectralis slab numbers (table B, section 3 item 6). Before: in a figure that could not be read. After: the
   figure has no numbers.
9. Zeiss export (B, headline of the summary). Before: four times the acquisition grid. After: fixed 1024x1024.
10. Assumed axial length (B). Before: unknown except AngioVue. After: AngioPlex 24.46 mm, Triton 23.82 mm.
11. Yao 2021 (target 3). Before: "vessels 25 to 100 um". After: range not in text or tables.
12. Munk 2017 (E, target 28). Before: four devices at 3x3 mm. After: Heidelberg prototype 4.3 x 1.5 mm.
13. Yu JJ 2019 (working notes). Before: 0.07 % per year after adjusting. After: 0.075.
14. Flow response (A2, section 3 item 1, section 7 items 1, 2 and 10). Before: Su's equation as working model,
    "in vivo evidence favours non-saturation at 1.5 to 3 ms". After: at 1.5 ms the mean superficial capillary is
    at 95 % of its plateau and the deep one at 88 %, at 3 ms above 99 % and 98 % (alpha 2 and 1.4 per ms,
    Hwang 2023; the last three numbers derived). Su's equation would need 19 mm/s in a capillary to give the
    measured decay rate (derived: alpha = 3 v / (Vsat t)).
15. "About 5 um wider at every calibre" (headline, C1). After: +2.0 um for capillaries in perfused donor eyes
    (An 2018), +5.7 um for 3.6 to 38.7 um (Mo 2016), +4.7 um near 50 um at 10 um sampling, +6.1 and +2.7 um for
    small and large vessels at 18 um sampling (Yao 2021), +17.6 um against fundus photographs near 95 um
    (Ghasemi Falavarjani 2017).

## 3. Internal contradictions and conclusions that the numbers do not carry

1. Headline against working model. "A small vessel is almost as bright as a large one" (Spaide 2015) cannot
   stand beside a working model in which capillaries have 0.2 to 0.55 of the value of large vessels. The in
   vivo data decide for the headline.
2. Section A5 calls Su's 0.030 a "raw voxel value", target 5 calls the same number a maximum projection. The
   second is right.
3. Section 7 item 2 says that the widening and its floor "come out of" blur and flow response. Not shown, and
   false for blur alone. Derived by me (`work_verify_imaging/scripts/widening_check.py`, `widening_su_form.py`):
   a top-hat lumen under a Gaussian beam of 8.6 um FWHM, read with Mo's derivative rule, is widened by 3.7 um
   at 4 um, 1.1 um at 8 um, 0.1 um at 12 um and not at all from 20 um on if the signal is linear in the
   overlap. With the overlap law that Su fitted, s = o / (B (1 - o) + o), o = share of the beam on the lumen,
   and B = 0.32 (their 3.5 mm scan), the widening is 6.1 to 6.8 um
   for every lumen from 4 to 60 um and the smallest apparent width about 11 um: what Mo measured on the same
   device (5.7 um, minimum 11 um). With B = 0.47: 4.2 to 5.6 um; with B = 0.63: 2.6 to 4.8 um. With a 15 um beam
   and B = 0.32 it would be 10.6 to 12.4 um. So the widening is a property of the saturating overlap response,
   it must be applied per pixel to the blurred lumen map, and the pair (beam, B) should be fitted to it.
4. Section 7 item 7: scan-to-scan variation "as large as variation between people". In the one study that gives
   both (Gao 2016) it is half: 4.4 against 8.5 %, or 1.8 against 4.8 %. Lim 2018: SD between people 6.5 to
   6.8 % of the mean at signal strength 10.
5. Target 13 is labelled anatomical; 11 of its 15 subjects had capillary disease.
6. "Zeiss ... maximum" for all Zeiss devices rests on two papers on Cirrus prototypes; the PLEX Elite is not
   documented in an opened source.
7. Section E says the Avanti software uses a global threshold (FDA K222166); Lavia 2019 describes the same
   software family as "adaptive thresholding binarization". Unresolved.
8. Projection is "in 100 % of deeper slabs" (Enders 2019) and yet graded in 1.7 % (Abu-Yaghi 2022), 6.7 %
   (Holmen 2020) and 0 % (Ghasemi Falavarjani 2017, artefact paper) of scans: graders count only what the
   device's removal leaves visible. A simulator needs both: the physical replica always, a visible residue
   after removal in a few per cent.
9. The conclusion "algorithms differ by a factor 1.2 to 2 in contrast, not in kind" leans on a choroidal ratio
   (item 5 of section 2), on one healthy eye of Zhang A 2015 where "contrast" is mean over SD on the skeleton,
   and on 6 eyes of Jia 2012. Weak for retinal vessel against background.

## 4. Contrary evidence and sources that the report missed

Searches of mine on the ten numbers that matter most (flow response, widening, background, FAZ area, density
by method, device patterns, slab boundaries, motion rates, signal strength, fractal dimension).

| Source | Read as | What it says | Bears on |
|---|---|---|---|
| Hwang Y et al. 2023, Biomed Opt Express 14:2658 | page extract, two readings | row 31. The authors conclude that a fundamental interscan time under 1.5 ms is needed to characterise the superficial capillaries, because at 3 ms their signal is already saturated | contrary to the working model of the flow response |
| Hwang Y et al. 2025, Retina 45:35 | full text (author manuscript) | 5x5 mm, 570x570, 600 kHz, 1.25 ms x 5 repeats; 37 healthy eyes; decay rate lower in the deep plexus (ratio about 0.85 in a representative healthy eye); example capillaries 0.88 and 1.99 per ms | same |
| Ghasemi Falavarjani K et al. 2017, Br J Ophthalmol 101:989 | abstract | row 32 | contrary to "+5 um at every calibre" |
| Linderman R et al. 2017, erratum, Transl Vis Sci Technol 6(4):17 | full text | section 2 item 1 | replaces a key number |
| Lavia C et al. 2019, Retina 39:247 | full text | rows 14, 16, 17, 26, 29, 33 | default slabs and device values of the current AngioVue software |
| Corvi F et al. 2020, Transl Vis Sci Technol 9(10):29 | full text | row 35; high resolution and high speed differ significantly on the same eyes | Spectralis preset |
| Arnould L et al. 2022, Diagnostics 12:1769; Song Y et al. 2022, Transl Vis Sci Technol 11(5):1 | full text (parts) | row 34; Triton export 1024x1024; Triton scale factor 3.382 x 0.013062 x (AL - 1.82) | fractal dimension, export, scale |
| De Pretto LR et al. 2019, Sci Rep 9:9096 | full text (methods) | PLEX Elite 12x12 mm: 500x500 at 24 um, 2 repeats, 6.3 um axial, 20 um lateral; low-signal artifacts of wide fields (vignetting, defocus, tilt) and how they pass into the angiogram; "most commercial OCTA instruments ... use long interscan times" so that flow is "within the detectable OCTA range" | PLEX preset, wide-field artifacts |
| Chu Z et al. 2021, Am J Ophthalmol 222:92 | full text (parts) | PLEX images "adjusted to 1024x1024 pixels": 2.9 um per pixel at 3 mm, 5.9 um at 6 mm | export |
| Camino A et al. 2016, Table 1 (in the report, table not used) | page extract | row 36 | generative motion rate |
| Wang J et al. 2017, Biomed Opt Express 8:1536 | page extract | no ratio of projected to in situ signal either; after reflectance-based removal connectivity 0.98 / 0.98 / 0.95 against 0.96 / 0.93 / 0.80; residual negative artifact under large vessels | confirms that the tail weight is unpublished |
| Courtie E et al. 2024, Sci Rep 14:9643 | abstract | 191 studies used 197 distinct ways of measuring macular perfusion on 7 devices | supports "no absolute density target" |
| Lu Y et al. 2021, Graefes Arch 259:1493 | abstract | 16 healthy eyes on AngioVue, Spectralis, PLEX Elite, Triton: FAZ area consistent (ICC above 0.95), density and deep fractal dimension not; 5 Triton scans excluded for quality | supports the FAZ as robust target |
| Mehta N et al. 2019, Am J Ophthalmol 205:54; Arrigo A et al. 2021, Sci Rep 11:14758 | abstracts | threshold rule and brightness or contrast adjustment change every measure | supports row 22 |
| Salas M et al. 2017, Biomed Opt Express 8:207 | abstract | OCTA shows capillaries below its resolution but cannot give their true extent; adaptive optics OCTA reduces shadow and projection | widening, qualitative |
| Chen TH et al. 2021, Biomed Opt Express 12:722 | abstract, ANIMAL (mouse ear skin) | longer interscan time shows more small vessels | mechanism only |
| Zahid S et al. 2016, Invest Ophthalmol Vis Sci 57:4940 | abstract | fractal dimension of 56 control eyes on AngioVue; values in the full text | not accessible |

## 5. What remains uncertain, and how much it matters

1. Brightness of slow capillaries (matters for which capillaries fade). The mean capillary is saturated at
   clinical intervals; the spread of the decay rate between capillaries is shown only as a colour range (0.1 to
   2.5 per ms) and two examples. A segment at 0.1 per ms would reach 39 % of its plateau at 5 ms (derived). No
   distribution, and no link from decay rate to speed in mm/s. Fit the dark share of capillary length on real
   single frames against averaged frames (row 12).
2. Weight of projection tails (matters for every deeper slab). Still no published ratio; two more papers of
   the group that defined the artifact give none.
3. Processing between volume and exported picture (matters most for looks). Unchanged: proprietary. New facts
   are only the export grids and that two descriptions of the Optovue threshold disagree.
4. Beam size in the eye (matters for widening and for which capillaries merge). Only a bench value for one
   device. Treat beam FWHM and B as two fitted parameters with the widening as target (section 3, item 3).
5. Widening beyond 40 um and at the disc (matters for large vessels). +4.7 um against adaptive optics, +17.6 um
   against photographs; different references, different devices, the second from an abstract.
6. Slab boundaries. AngioVue default now sourced; Spectralis numbers, Solix, PLEX Elite and Triton current
   software still unsourced. Moderate: a simulated dataset should state its own slabs.
7. Repeats and interscan times. Measured or stated for AngioVue (about 5 ms) and a Cirrus prototype (3.7 ms)
   only; all else derived. Solix repeats and PLEX Elite 6x6 mm repeats not found. Small effect once the
   response is saturated.
8. Rates and sizes of artifacts. Rates per scan are sourced for healthy adults; widths of lines, sizes of
   shadows and amounts of defocus are not published.
9. Texture of the noise and of the beading. Nothing found. Low to moderate: set by speckle of one resolution
   element and by the export interpolation.
10. Sources read only as page extracts or abstracts (list in section 6). The numbers agreed everywhere I could
    cross-check, but one abstract was wrong (item 1 of section 2), so the abstract-only targets (rows 14, 17,
    20, 30, 32) carry that risk.

## 6. Record of the check

### The 35 claims

Confirmed (27): Su 2016 saturated values by width; Su 2016 speed equation and Vsat; Su 2016 beam and plateaus
by sampling; Tokayer 2013 linear model, Table 2 and the 0.2 mm/s extrapolation (page extract); Jia 2012
algorithm and Table 1; Gao 2015 parameters; Gao 2016 noise in the FAZ; Gao 2016 slope and coefficients of
variation; Yu JJ 2019 slopes and defocus; Lei 2017 repeatability and slopes (page extract); Lim 2018 Tables 2
to 4; Mo 2016 widening; Mo 2016 length density and FAZ agreement; Chu 2016 Table 7 (page extract); Li 2018
device table (page extract); Li 2018 motion lines (abstract and page extract); Rabiolo 2018 Table 2; Hormel
2018 Table 2 (page extract); Iafe 2016 (abstract); AngioVue densities of Coscas 2016, Shahlaee 2016, You 2019
(abstracts); Durbin 2017 Table 2 (page extract); FDA K222166; Abu-Yaghi 2022 Tables 1 and 2; Kamalipour 2021;
Camino 2016 (page extract); Mihailovic 2019 and Lauermann 2018 (abstracts); Schmidt 2019.

Corrected (8): Su 2016 static value (label); Choi WJ 2016 (simulated table); Yao 2021 (range not in source);
Munk 2017 (field of one device); Kraker 2020 (custom slab; axial length); FAZ norms (Linderman erratum);
Zhang M 2016 (definition of the correlation); Gorczynska 2016 (what the ratio measures).

Also opened and found as reported: Yu J 2015, Pappelis 2019, Holmen 2020, Enders 2019, Spaide 2015 and 2018,
Kashani 2017, Cole 2017, Ploner 2016 (2 normal eyes), Richter 2020 and Zhang A 2015 (page extracts), Sampson
2022, Kim 2016, Al-Sheikh 2017, Hirano 2018, Heidelberg tutorial (text), and the abstracts of Magrath 2017,
Corvi 2018, Uji 2017, An 2018, Tan 2015, Say 2017, Ghasemi Falavarjani 2017 (artefacts), Spaide and Curcio
2017 (one eye).

Not checked: Bernucci 2018 (animal), Hormel 2021, Aumann 2019, Rocholz 2019, Xia and Hua 2023, Rosenfeld 2016,
Stanga 2016, Huang 2016, Cheng 2015, Mao 2025.

### Access

- Full text as XML or text: Europe PMC REST service (open-access articles) and the PMC open-data collection on
  AWS (author manuscripts; for Gao 2016 also the equation, table and figure files).
- Three PMC pages were downloaded directly (Su 2016, Choi WJ 2016, Gao 2015) and read whole; the fourth request
  met a browser check and I stopped fetching PMC pages that way.
- Page extracts through WebFetch: Tokayer 2013, Li 2018, Lei 2017, Durbin 2017, Zhang M 2016, Hormel 2018,
  Camino 2016, Chu 2016, Yu J 2015, Gorczynska 2016 (first 100,000 of 163,405 characters), Holmen 2020,
  Richter 2020, Zhang A 2015 (first 100,000 of 126,872), Hwang 2023 (first 100,000 of 120,157), Wang 2017.
- FDA summary: the site refused a direct download ("excessive requests"); the PDF that WebFetch saved was
  converted locally. Heidelberg tutorial: downloaded, text extracted, page 4 rendered and read.
- Not accessible: Tan 2015 full text (ARVO site, HTTP 403, as for the researcher); full texts behind the
  abstracts named above.

### Sources and DOI links (according to PubMed)

Added by this check: Hwang 2023 [DOI](https://doi.org/10.1364/BOE.488103); Hwang 2025
[DOI](https://doi.org/10.1097/IAE.0000000000004279); Ghasemi Falavarjani 2017, calibre
[DOI](https://doi.org/10.1136/bjophthalmol-2016-309678); Linderman erratum
[DOI](https://doi.org/10.1167/tvst.6.4.17); Lavia 2019 [DOI](https://doi.org/10.1097/IAE.0000000000002413);
Corvi 2020 [DOI](https://doi.org/10.1167/tvst.9.10.29); Arnould 2022
[DOI](https://doi.org/10.3390/diagnostics12071769); Song 2022 [DOI](https://doi.org/10.1167/tvst.11.5.1);
De Pretto 2019 [DOI](https://doi.org/10.1038/s41598-019-43958-1); Chu 2021
[DOI](https://doi.org/10.1016/j.ajo.2020.08.045); Wang 2017 [DOI](https://doi.org/10.1364/BOE.8.001536);
Courtie 2024 [DOI](https://doi.org/10.1038/s41598-024-54306-3); Lu 2021
[DOI](https://doi.org/10.1007/s00417-020-04945-9); Mehta 2019 [DOI](https://doi.org/10.1016/j.ajo.2019.03.008);
Arrigo 2021 [DOI](https://doi.org/10.1038/s41598-021-94333-y); Salas 2017
[DOI](https://doi.org/10.1364/BOE.8.000207); Chen 2021 [DOI](https://doi.org/10.1364/BOE.409636); Zahid 2016
[DOI](https://doi.org/10.1167/iovs.16-19656).

Sources of the report that were opened again: Jia 2012 [DOI](https://doi.org/10.1364/OE.20.004710); Tokayer 2013
[DOI](https://doi.org/10.1364/BOE.4.001909); Su 2016 [DOI](https://doi.org/10.1117/1.JBO.21.8.086015); Choi WJ
2016 [DOI](https://doi.org/10.1364/BOE.7.002709); Gao 2015 [DOI](https://doi.org/10.1364/OL.40.002305); Gao 2016
[DOI](https://doi.org/10.1167/iovs.16-20080); Yu JJ 2019 [DOI](https://doi.org/10.1016/j.oret.2019.04.029); Lei
2017 [DOI](https://doi.org/10.1001/jamaophthalmol.2017.3431); Lim 2018
[DOI](https://doi.org/10.1038/s41598-018-31321-9); Mo 2016 [DOI](https://doi.org/10.1167/iovs.15-18932); Yao 2021
[DOI](https://doi.org/10.1136/bjophthalmol-2020-316111); Chu 2016 [DOI](https://doi.org/10.1117/1.JBO.21.6.066008);
Li 2018 [DOI](https://doi.org/10.18240/ijo.2018.11.09); Munk 2017
[DOI](https://doi.org/10.1371/journal.pone.0177059); Rabiolo 2018
[DOI](https://doi.org/10.1371/journal.pone.0205773); Hormel 2018 [DOI](https://doi.org/10.1364/BOE.9.006412);
Kraker 2020 [DOI](https://doi.org/10.1167/tvst.9.11.7); Iafe 2016 [DOI](https://doi.org/10.1167/iovs.16-20045);
Samara 2015 [DOI](https://doi.org/10.1097/IAE.0000000000000847); Garrity 2017
[DOI](https://doi.org/10.1167/iovs.17-22036); Coscas 2016 [DOI](https://doi.org/10.1167/iovs.15-18793); Linderman
2017 [DOI](https://doi.org/10.1167/tvst.6.3.16); Shahlaee 2016 [DOI](https://doi.org/10.1016/j.ajo.2016.02.018);
You 2019 [DOI](https://doi.org/10.1167/iovs.19-28137); Durbin 2017
[DOI](https://doi.org/10.1001/jamaophthalmol.2017.0080); Zhang M 2016 [DOI](https://doi.org/10.1364/BOE.7.000816);
Abu-Yaghi 2022 [DOI](https://doi.org/10.1155/2022/7286252); Kamalipour 2021
[DOI](https://doi.org/10.1016/j.ophtha.2021.03.036); Camino 2016 [DOI](https://doi.org/10.1364/BOE.7.003905);
Mihailovic 2019 [DOI](https://doi.org/10.1055/a-0838-5880); Lauermann 2018
[DOI](https://doi.org/10.1007/s00417-018-4053-2); Schmidt 2019 [DOI](https://doi.org/10.1167/tvst.8.1.10);
Gorczynska 2016 [DOI](https://doi.org/10.1364/BOE.7.000911); Yu J 2015
[DOI](https://doi.org/10.1167/iovs.14-16270); Pappelis 2019 [DOI](https://doi.org/10.1167/tvst.8.3.3); Holmen 2020
[DOI](https://doi.org/10.1001/jamaophthalmol.2019.4971); Enders 2019
[DOI](https://doi.org/10.1371/journal.pone.0210505); Spaide 2015
[DOI](https://doi.org/10.1097/IAE.0000000000000765); Spaide 2018
[DOI](https://doi.org/10.1016/j.preteyeres.2017.11.003); Kashani 2017
[DOI](https://doi.org/10.1016/j.preteyeres.2017.07.002); Cole 2017
[DOI](https://doi.org/10.1016/j.oret.2017.01.019); Ploner 2016
[DOI](https://doi.org/10.1097/IAE.0000000000001328); Richter 2020 [DOI](https://doi.org/10.1364/BOE.408481); Zhang
A 2015 [DOI](https://doi.org/10.1117/1.JBO.20.10.100901); Sampson 2022
[DOI](https://doi.org/10.1038/s41377-022-00740-9); Kim 2016 [DOI](https://doi.org/10.1167/iovs.15-18904);
Al-Sheikh 2017 [DOI](https://doi.org/10.1186/s40942-017-0068-9); Hirano 2018
[DOI](https://doi.org/10.1038/s41598-018-27536-5); Magrath 2017
[DOI](https://doi.org/10.1097/IAE.0000000000001458); Corvi 2018 [DOI](https://doi.org/10.1016/j.ajo.2017.11.011);
Uji 2017 [DOI](https://doi.org/10.1016/j.ophtha.2017.02.006); An 2018
[DOI](https://doi.org/10.1016/j.exer.2018.02.006); Tan 2015 [DOI](https://doi.org/10.1167/iovs.14-15879); Say 2017
[DOI](https://doi.org/10.1097/IAE.0000000000001414); Ghasemi Falavarjani 2017, artefacts
[DOI](https://doi.org/10.1136/bjophthalmol-2016-309104); Spaide and Curcio 2017
[DOI](https://doi.org/10.1001/jamaophthalmol.2016.5327).
Not in PubMed: FDA 510(k) summary K222166 (https://www.accessdata.fda.gov/cdrh_docs/pdf22/K222166.pdf);
Heidelberg Engineering Academy tutorial "SPECTRALIS OCTA: principles and clinical applications" (2018).
