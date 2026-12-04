# Which capillaries one OCTA acquisition shows and which it misses: what is published

Reading for the continuity problem: rendered slabs have 75 to 83 % of their dark ground in closed capillary cells where
real exports have 0.1 to 4 %, and hand tracings of real regions end freely 1.46 times per mm where simulated ones do so
0.07 times.

Based on articles retrieved from PubMed and Europe PMC, starting from the verified notes of the earlier research
(`research/imaging_verified.md`, `depth_flow_verified.md`, `plexuses_verified.md`). Every statement carries the key of
its source in square brackets; the list at the end gives each citation with its DOI link and how it was read.

How a number was read is marked after the key:

- **full**: full text read in this task, or a local copy of the full text read again;
- **abs**: abstract only;
- **ext**: page extract of the full text made by the fetch tool (tables and figures not seen by me);
- **held**: taken from the verified notes without opening the source again;
- **derived**: computed here from printed numbers; every such number is recomputed by `scripts/estimates.py`.

ANIMAL, EX VIVO and MODEL are written out wherever a number does not come from living human eyes. The same rows are in
`claims.json` (78 rows, 13 of them derived), the sources in `sources.json` (95, of which 61 were opened in this task),
the steps in `log.md`.

## 1. The short answer

1. **One acquisition holds most of the capillary length and little of its continuity.** In the AngioVue slab of the
   radial peripapillary capillaries one frame has 90 % of the skeleton length of a ten-frame average (22.6 against
   25.0 mm-1) but twice the free ends (213 against 103 per region) and half the segment length (15.9 against 30.7 um)
   [Mo2017, full]: one free end per 37 um of skeleton where the capillary rows are 35 um apart [derived]. In the
   parafoveal superficial slab five frames remove 32 % of the end points and leave the mean intercapillary area as it
   was [Schmidt2019, full]. Next to the FAZ one acquisition has the same length per area as adaptive optics
   fluorescein angiography (31.4 to 33.6 against 31.5 to 34.4 mm-1) [Mo2016, full].
2. **What cuts the lines is a weak signal near a noise floor.** At capillary centreline pixels the intensity varies by
   33 % from frame to frame, in large vessels by 16 % [Yu2023, full]. On AngioVue hardware a channel of capillary size
   gives a decorrelation of 0.05 to 0.11, against 0.28 to 0.30 for a wide channel [Yang2017, ext] and 0.030 to 0.036
   for static scatterers [Su2016, held]. Cutting the light by half removes 4 to 6 % of the skeleton, and "the small
   vessels faded and disappeared" [LeeJJ2022, full]. On Cirrus and PLEX Elite the same noise ADDS skeleton to a single
   frame (21.75 against 19.48 mm-1 after averaging) [Jung2020DR, full; Kawai2021, full].
3. **Capillaries that are dark as wholes are few in healthy eyes; capillaries that are dimmer than their neighbours
   are many.** About 2 % of traced tubes carry no red cell [Ding2026, full]; 0.06 mm per mm2 of capillaries seen on
   structure have no flow signal after averaging six scans [Gao2025, full, derived]; a fall of retinal flow by more
   than half removes 4 % of the skeleton [Abdolahi2021, full; Werkmeister2015, full]. But red-cell flow differs between
   segments with an SD of 0.65 of the mean [Ding2026, full], short cross-links between direct paths carry plasma gaps
   [Tam2011, full], and in a channel of capillary size the signal above background changes four- to five-fold between
   haematocrit 32 and 45 % [Yang2017, ext; derived].
4. **Against a reference that shows every capillary, the published shares come from perfused preparations, not from
   living eyes.** OCTA showed 60 % of the capillary crossings of confocal microscopy in pig eyes even after twenty
   volumes were averaged [YuPK2021, full, ANIMAL, EX VIVO] and about 0.62 of the length in perfused human donor eyes
   [An2018, held abstract, derived]. What goes missing is not the thin capillary (10.2 against 10.1 um in people, 7.4
   against 7.0 um in the pig) but the capillary that runs close beside another, that changes depth, or that lies
   beyond a division [Kaizu2017, full; YuPK2021; Zhu2020, full, ANIMAL].
5. **The two measures of the task depend on processing as much as on the network.** Automatic skeletons end freely 27
   times per mm in one AngioVue frame and 12 times per mm after ten frames [Mo2017, derived], against 1.46 in the hand
   tracings: a tracer bridges most breaks. After five frames, a dual threshold and smoothing, every background pixel
   of a real AngioVue image lies in a small cell of 1200 um2 on average [Szpernal2023, full]. So an open ground is a
   property of one unsmoothed frame, not of the bed.
6. **Density.** The superficial bed of the parafovea is about a third of about 40 mm-1 over all layers, i.e. about 13
   mm-1 of capillaries [An2021, full, derived; Pinhas2014, full]; AngioVue reports 13.4 to 15.5 mm-1 for its
   superficial slab, Cirrus 19.5 to 22.5. Inside 1.5 mm the bed of the nerve fibre layer adds nothing temporally and a
   tenth of its ceiling elsewhere [Jia2017 with Najeeb2022, held, derived].
7. **Not found:** one acquisition against an average on Triton or Spectralis; any measurement that separates gaps
   between red cells from speckle in a clinical angiogram; the thresholds that the commercial exports apply; the share
   of capillary length that one commercial acquisition misses in living eyes away from the FAZ.

## 2. Question 1: one frame, averaged frames, repeated scans

### Known

| Device and slab | Eyes | Frames | What changes from one frame to the average | Source, read |
|---|---|---|---|---|
| AngioVue 3x3 mm, superficial (3 um above ILM to 16 um below IPL) | 19 subjects without retinal disease | 5 and 10 | end points -32 % and -37 %; mean skeleton branch +14 % and +17 %; exponential, within 3 to 8 % of its asymptote at five; mean parafoveal intercapillary area unchanged; total length not reported | Schmidt2019, full |
| AngioVue, radial peripapillary capillaries (50 um below ILM), 99 regions of 2 x 2 deg | 22 healthy | 1, 2, 3, 5, 10 | end points 213 / 177 / 154 / 129 / 103; mean segment 15.9 / 18.5 / 20.9 / 24.9 / 30.7 um; skeleton 22.6 / 24.3 / 24.8 / 25.0 / 25.0 mm-1; intercapillary distance 34.5 to 36.1 um; signal-to-noise ratio 0.72 / 0.97 (five) / 1.04 | Mo2017, full and data table |
| AngioVue 3x3 mm, full slab | 94 healthy | 5 only | no single-frame value; density 48.9 %, mean intercapillary area 1200 um2, summed area equal to the whole background | Szpernal2023, full |
| AngioVue 3x3 mm | 15 healthy | 5 best of 10 only | no single-frame value; 1872 end points per image, mean intercapillary area 2003 um2 | Kraker2020, held |
| Cirrus AngioPlex 3x3 mm, superficial and deep | 28 control eyes | 5 | skeleton LOWER after averaging: 21.75 to 19.48 mm-1 (inner ring), 20.66 to 18.22 (whole), deep 21.88 to 20.59; perfusion density 0.40 to 0.36 | Jung2020DR, full |
| Cirrus AngioPlex 3x3 mm | 10 patients, eyes with vein occlusion | 5 | 17.8 to 15.5 per mm (superficial), 18.5 to 16.2 (deep) | Jung2020RVO, abs |
| Cirrus AngioPlex 3x3 mm | 18 healthy eyes | 9 | density, length density and fractal dimension down, diameter index up; fragmented vessels become continuous; no values in the abstract | Uji2017, abs |
| Cirrus AngioPlex 6x6 mm, radial peripapillary capillaries | 70 suspects, 63 glaucoma | 3 | skeleton fraction 0.187 to 0.181 and 0.176 to 0.163; edge-to-edge intercapillary distance 22.46 to 25.11 um; fewer end points | Nelson2020, full |
| PLEX Elite 3, 6, 12 mm, superficial | 20 healthy eyes | 9 | length density and fractal dimension lower, contrast-to-noise ratio higher; values in a figure | Kawai2021, full (figure not read) |
| Canon OCT-HS100 3x3 mm | 112 diseased eyes | 10 | density unchanged; length density, diameter index, fractal dimension differ; values in a figure | Kadomoto2020, full (figure not read) |
| Three devices (not named in the abstract) | 15 healthy eyes | several | density within 1 % of the single scan | Arya2018, abs |
| Prototype 1060 nm | 6 normal subjects | 10 | contrast-to-noise ratio 0.52 to 0.77, signal-to-noise ratio 19.6 to 25.1 dB | Heisler2017, abs |

- **The sign of the effect on length depends on the device and its pipeline.** On AngioVue with an adaptive threshold
  one frame lacks 10 % of the skeleton; on Cirrus one frame has 3 to 12 % more skeleton than the average (PLEX Elite:
  same direction, values not read), which the authors put down to noise that is taken for flow. In both cases the
  average has fewer end points. A simulated acquisition that only loses signal cannot reproduce the Cirrus direction.
- **Continuity by number of frames** is measured only in Schmidt2019 and Mo2017 (above). Length is complete at two to
  three frames; the number of end points is still falling at ten. For the number of repeated B-scans inside one
  acquisition there is only an animal measurement: connectivity rises steeply from two to four repeats and flattens
  beyond ten [WangRK2016, full, ANIMAL]; the same paper states that AngioVue takes two repeats in each of two
  orthogonal volumes.
- **Free ends per length**, to set beside the tracings: 26.8 per mm of skeleton in one AngioVue frame, 14.8 after five
  and 11.7 after ten frames [Mo2017, derived with a region of 0.35 mm2]; in a five-frame average of the macula about
  200 to 330 per mm2, roughly 10 to 25 per mm [Kraker2020, held, derived with wide margins].
- **Closed cells after averaging.** With five frames, a threshold at 20 and 35 of 255 and smoothing, the intercapillary
  areas of 94 healthy AngioVue images sum to 2.895 mm2 with the FAZ, which is the whole background of the 5.66 mm2
  field at 48.9 % density (2.894 mm2); the mean cell is 1200 um2 with an SD of 1600 um2 within an image, about 2200
  cells per image, area-weighted mean about 3300 um2 [Szpernal2023, full; the equality and the last two numbers
  derived]. Random removal of capillary segments moves the density out of the normal range only at 16 % loss.
- **Repeatability of single capillaries.** Over 20 AngioVue volumes of ten healthy subjects the intensity at
  centreline pixels has a coefficient of variation of about 33 % in capillaries (32.1 to 34.8 % by region, interquartile
  range 9 to 12 points over about 500 segments per quadrant) and about 16 % in major arterioles and venules, without
  difference between quadrants or between capillaries near arterioles, near venules and at the FAZ [Yu2023, full]. If
  16 % is what the instrument and the registration add to any vessel, 29 % is proper to capillaries [derived]. The
  authors read it as intermittent perfusion; the paper does not separate that from the noise of a thin vessel. On
  PLEX Elite the text of a second paper describes capillaries at the FAZ that are present in some frames and absent in
  others, without a number for healthy eyes [Yuan2024, full]. The decay constant of single segments repeats with a
  coefficient of variation of 0.16 to 0.19 [Hwang2023, ext]. The device total hardly moves: 3.0 % between five
  successive Cirrus acquisitions of 82 healthy eyes [Khan2020, full].

### Not known

- No study says which capillaries (by calibre, depth, place or flow) appear only after averaging. The descriptions are:
  pieces of parallel capillaries that join [Mo2017], "annealing discontinuous vessel segments" [Uji2017, abs], eye
  motion that samples slightly different places along a vessel in each volume [Schmidt2019], and single capillaries at
  the FAZ that appear at a longer interscan time (section 4).
- No study gives, for healthy eyes, the share of capillary segments or of skeleton pixels that are present in one
  acquisition and absent in the next.
- Nothing on one acquisition against an average for Triton or Spectralis (three searches; the four Triton hits are
  disease studies). The numbers of Uji 2017 are behind a page that refused access.

## 3. Question 2: OCTA against a reference that shows every capillary

### Known

- **Adaptive optics fluorescein angiography, next to the FAZ** (15 subjects, 4 healthy; one AngioVue acquisition,
  superficial and deep slab superimposed): length per area in rings of 100, 200 and 300 um from the FAZ margin 31.4,
  31.7, 33.6 mm-1 on OCTA and 31.5, 32.3, 34.4 mm-1 with adaptive optics, mean absolute difference 4 to 6 %. Segments
  missing on OCTA are longer than those missing on the other image; some run very close to a vessel that OCTA shows
  (two drawn as one), others are put down to slow or intermittent flow, mainly in diseased eyes; OCTA vessels look
  beaded and 5.7 um wider [Mo2016, full].
- **Adaptive optics SLO motion contrast, 0.5 and 1.0 mm from the fovea** (healthy eyes, 7 of 16 usable; AngioVue
  216x216 with five repeats): capillaries that run close together are one thick capillary on OCTA, small loops appear
  as plain branchings, some capillaries are on one image only; the capillaries that OCTA missed are not thinner (10.2
  +- 2.8 against 10.1 +- 2.4 um, 15 each); 40.5 % of the vessels that adaptive optics puts in the deep layer appear in
  the superficial slab of the OCTA [Kaizu2017, full].
- **Adaptive optics OCTA beside commercial angiograms** (AngioPlex in healthy eyes): in the commercial image
  capillaries appear much larger, the network denser because other layers contribute, there are closed loops that the
  adaptive optics image of one layer does not have, junctions cannot be observed, and a capillary beside a large
  vessel merges with it; no numbers [Salas2017, ext]. A later adaptive optics paper states that in conventional OCTA
  "many capillaries are displayed with discontinuities" because their diameter is close to the resolution in all
  three directions; no count [Bonnin2024, full].
- **Histology of the same field, perfused pig eyes** (ANIMAL, EX VIVO; human red cells at haematocrit about 40 %; custom
  200 kHz swept source with a 13 um spot; TWENTY volumes averaged; no eye motion). Capillary intercepts per 100 um of
  grid line, confocal against OCTA: nerve fibre layer bed 1.02 / 0.47, superficial 1.62 / 0.93, intermediate 1.74 /
  1.11, deep 1.73 / 1.11, all 1.58 / 0.95 (60 %). Of 49 arteriolar branches tracked in depth, 440 of 669 um were visible
  and 2.6 of 5.5 branch points. Flat tracks (within 20 um of depth): 81.5 % of the length and 47 % of the branch points
  visible; tracks with a sharp dive (about 50 deg): 47.4 % and 37.6 %; gradual descent: 59.7 % and 45.9 %; after a sharp
  dive 64.8 of 368.7 um remain visible. The track is lost at a branch point in 25, 36.8 and 50 % of the three groups.
  The lumen where the OCTA track ends is 7.4 um, at the true end 7.0 um: calibre does not decide. The intermediate
  plexus was not seen at all, unlike in people, and the authors state that the fractions may differ in man
  [YuPK2021, full].
- **Histology of the same tissue, perfused human donor eyes** (custom OCTA, 23 image pairs of 4 eyes): capillary width
  10.2 against 8.2 um, area density 40.2 against 52.1 % [An2018, held abstract]; area over width gives a length ratio
  of about 0.62 [derived].
- **Under arteries**: OCT angiograms of four devices show one third of the intermediate and deep capillaries that
  histology shows there (0.60 against 1.80 in the unit of the paper; different people) [Balaratnasingam2018, held].
- **Structure against flow in the same volume** (Solix, six scans averaged, projection-resolved, 43 healthy controls,
  deep slab, ring 0.6 to 1.5 mm): capillaries on the structural image without flow signal: 1.79 +- 1.42 segments, 0.35
  +- 0.40 mm in total, i.e. 0.06 mm per mm2 [Gao2025, full; derived]. In adaptive optics fluorescein angiography
  capillaries seen on reflectance and not filled were found next to the FAZ in 5 of 16 healthy eyes, one to a few
  segments each [Pinhas2014, full].
- **Orientation** (ANIMAL, rat, plasma tracer that scatters alike in all directions): the red-cell signal of vessels
  in the plane is 3.4 +- 0.6 times that of vessels that connect the layers (20 to 30 deg from the beam); some
  connecting vessels and some in-plane segments appear only after the tracer [Zhu2020, full].
- **Fluorescein angiography is no full reference**: it matches the inner plexus (95.3 %) and hardly the outer (4.7 %)
  [Spaide2015, abs], and at the fovea OCT angiograms show more than fluorescein angiograms of the same eyes (31.2
  against 19.3 %) [Mammo2015, held abstract].

### What kind is missed

By the evidence above: (1) one of two capillaries that run closer together than the beam, and the far side of a small
loop (resolution); (2) the part of a vessel that changes depth, and what follows it (orientation of the red cells, and
the slab); (3) the daughter branch beyond a division (flow, or the turn of the vessel there); (4) capillaries under a
large vessel (shadow); (5) a few slow capillaries of the innermost ring at the FAZ (section 4). Not: the thin capillary
as such.

### Not known

- The share of capillary length that one commercial acquisition misses in living human eyes away from the FAZ. The 60 %
  and the 0.62 come from perfused preparations with research instruments, the first after averaging twenty volumes.
- A human count of capillaries that connect the layers and of how many of them an angiogram shows.
- The full texts of Tan 2015 (page refused again) and An 2018 (not in PubMed Central) were not read.

## 4. Question 3: the signal of one capillary

### Known

- **Number of red cells in the beam.** Phantom on AngioVue hardware (two repeats, lateral resolution 14.6 um, blood at
  about 1 mm/s): in a channel 8 um wide and 17 um high the decorrelation rises from 0.05 to about 0.11 as haematocrit
  goes from 32 to 45 %; in wide channels it is saturated (plateaus 0.281, 0.293, 0.298 at 32, 40, 45 %). The paper
  writes D = 1 - Ms - Mf g(HCT) and says nothing on the spacing of cells [Yang2017, ext]. Against the static level of
  the same hardware (0.030 to 0.036 [Su2016, held]) that is 0.02 and 0.08 above background, a factor of 4 to 5
  [derived across the two papers]. A capillary of 5 to 7 um holds less blood than this channel.
- **Speed.** In people the signal saturates as 1 - exp(-alpha t), with alpha about 2 per ms in superficial and
  intermediate capillaries and 0.7 to 0.85 of that in the deep plexus; at 3 ms it is more than 99 % saturated
  [Hwang2023, ext; Hwang2025, held]. At the 3.3 to 10 ms of commercial devices even the slower of the two example
  capillaries (0.88 per ms) is at 95 % or more [derived]. Red-cell speed measured with labelled cells does not differ
  between the plexuses (1.46, 1.59, 1.59 mm/s) [ChenVY2024, full]. So the number of cells in the beam, not their
  speed, sets the brightness of a capillary on a commercial device.
- **Interscan time in people.** Canon OCT-A1, 9 healthy eyes, five scans averaged at each time: flow density of the
  superficial slab 0.413, 0.415, 0.416 at 4.3, 5.7, 8.6 ms (deep 0.420, 0.422, 0.422); single capillaries near the fovea
  absent at 4.3 ms and present later, more often in retinopathy [Kaizu2022, full]. Same device at 4x4 mm, 14 healthy
  eyes, ten scans averaged: capillaries at the FAZ absent at 7.6 ms appear in 10 of 14 eyes at 12.0 ms and in 11 of 14
  at 20.6 ms; FAZ 0.334, 0.320, 0.319 mm2 [Ishikura2023, full].
- **Flow changed on purpose.** PLEX Elite, 29 healthy subjects, capillaries only: skeleton density +2.01 +- 3.24 %
  under 5 % carbon dioxide and -3.94 +- 4.38 % under 100 % oxygen; mean flow signal on the skeleton +4.5 % and -6.18 %
  [Abdolahi2021, full]. Total retinal flow falls from 44.3 to 18.7 uL/min under oxygen in other subjects
  [Werkmeister2015, full]. AngioVue, 15 healthy: superficial skeleton 14.35 (dark), 14.01 (light), 13.81 mm-1
  (flicker) [Nesper2019, full].
- **Light.** Filters that cut the light to 50 and 25 %: skeleton fraction of the superficial slab 9.8, 9.2, 9.2 % on
  Cirrus and 11.6, 11.2, 10.8 % on PLEX Elite [LeeJJ2022, full]. Cirrus density -11.7 +- 2.5 % at optical density 0.38,
  Triton unchanged; the authors print OMAG as a mean absolute difference of complex signals, which scales with the
  reflected amplitude, and OCTARA as one minus a ratio of intensities, which does not [ZhangJ2020, full]. Cirrus 6x6 mm
  skeleton 12.71, 14.56, 16.18, 17.17 mm-1 at signal strength 7, 8, 9, 10 [Lim2018, held]; Optovue density +3.46 % per
  scan-quality unit in attenuation experiments [Istvan2026, abs].
- **Thresholds and removal before export.** Research SSADA sets the flow signal to zero where reflectance is below
  background mean plus two standard deviations; skeleton connectivity 0.82 with split spectrum against 0.61 without
  [Jia2012, held]. After projection-resolved processing of commercial AngioVue volumes the connectivity is 0.96, 0.93,
  0.80 by plexus, after the reflectance-based variant 0.98, 0.98, 0.95 [WangJ2017, held]: removal of projections cuts
  the deep skeleton. The background decorrelation rises with reflectance [Gao2016, held]. One set of images gives 35.1
  to 51.6 % density according to the threshold rule [Rabiolo2018, held].
- **Red-cell spacing** (for the size of mechanism b): 48 to 57 cells per mm of capillary, about 20 um apart (SD 7 to 9
  um), occupying 0.41 to 0.48 of the length [Neriyanuri2023, Ding2025, Bedggood2024, held]. A paper on adaptive optics
  OCTA states that flow along a capillary cannot be followed continuously because each scan position samples the red
  cells sparsely, "a consequence of single-file flow" [Raghavendra2026, full].

### Not known

- No measurement separates gaps between red cells from speckle in a clinical angiogram. A non-uniform distribution of
  erythrocytes is named as one proposed cause of the beaded look [Mo2016], and that is all.
- Drop-out along one capillary in time is not measured beyond the two papers of section 2 (a coefficient of variation
  per pixel, and a description).
- What the commercial exports apply (threshold, masking by reflectance, smoothing, the display curve) is not published
  for any device; the verified notes already hold that two descriptions of the Optovue threshold disagree.
- The distribution of brightness, or of the decay constant, over the capillaries of one eye is not printed anywhere.

## 5. Question 4: red cells in a capillary network

### Known

- **Spread between segments** (people, 238 analysed segments of 5 adults, parafovea): red-cell flow 9.46 pL/s with an
  SD of 6.14 between segments (0.65 of the mean), transit time 147.5 +- 109.4 ms, speed 0.31 to 3.48 mm/s; flicker
  changes neither spread [Ding2026, full]. If log-normal, 0.8 % of segments lie below a fifth of the mean and 5.8 %
  below a third [derived]; the study analysed only segments that gave a velocity, so its low end is cut.
- **Segments without cells**: 8 tubes among 439 traced (1.8 %) passed no red cell in any of at least five recordings
  and took no net flow; the authors judge them not to be intermittently perfused [Ding2026, full].
- **Division at branches**: the share of red cells that a daughter takes follows a logit law of its share of the
  flow; flow shares 0.14 to 0.86; ratio of red-cell flow between the daughters 3.53 +- 3.18, up to 14.29. Junctions
  were analysed only when all three vessels showed at least one second of clear single-file flow, so branches that
  carry plasma only are left out by design [Ding2025, full].
- **Thoroughfare channels and cross-links** (one subject, 21 segments at the FAZ): six connected segments carry nearly
  all leukocytes and are the most direct paths from arteriole to venule; their plasma gaps move at 1.73 +- 0.28 mm/s
  against 1.30 +- 0.55 mm/s over all; two short segments that join direct paths show plasma gaps steadily, with
  occasional reversal [Tam2011, full].
- **Stalls**: one arrest of 0.25 s in 92 human capillaries [Gu2018, held]. ANIMAL: flux 102.8 +- 65.1 cells per s in
  the mouse retina (0.63 of the mean, range 0 to 410), stalls in 9 of 589 observations (1.5 %) lasting seconds to
  minutes, and a stalled capillary vanishes from the motion-contrast map [Dholakia2022, full]; 0.45 % of capillaries
  of the awake mouse brain stalled at any instant, 7.5 % at least once in nine minutes [Erdener2019, abs]; erythrocyte
  ghosts pause up to 20 s in perifoveal capillaries of the monkey [Flower2008, abs].
- **MODEL**: haematocrit of segments 0.14 to 0.31 in a cell-resolved simulation of human parafoveal networks, none
  empty [Ebrahimi2024, full].

### Not known

- The share of segments with few or no cells in an unselected sample of a human bed (both human studies select
  segments or junctions with clear flow), and the flux of cross-links as a class (one subject, two segments).
- Whether the dim segments of an angiogram are the low-flux segments: no study joins flux per segment with OCTA
  brightness per segment in people.

## 6. Question 5: how dense the superficial slab is at 0.5 to 1.5 mm

| Method | Where | Length per area | Source, read |
|---|---|---|---|
| Adaptive optics SLO fluorescein angiography, one superficial focus | 300 to 800 um from the centre | 42.0 +- 4.2 mm-1 (35 at 300 to 400 um, 46 at 400 to 800 um); deeper layers partly missed | Pinhas2014, full |
| Adaptive optics motion contrast; dual-conjugate adaptive optics | edge of the FAZ, one layer | 30.3 to 34.0; 38.0 and 36.4 mm-1 | Tam2010, Popovic2011, held |
| Histology, perfusion-labelled donor eyes, grid crossings | parafovea | superficial 41.4, intermediate 47.1, deep 38.8, all 127.6 crossings (32 / 37 / 30 %); 13.1 / 14.9 / 12.3 / 40.4 mm-1 if the grid has four lines, half if eight | An2021, full; lengths derived |
| Histology, projected area of one network | 2 mm nasal | nerve fibre layer 17.4 %, ganglion cell layer network 22.3 %; 21 and 27 mm-1 at a width of 8.3 um; loops of 4940 and 3954 um2 | Chan2012, held; lengths derived |
| AngioVue superficial slab, 3 mm | parafovea | 13.43; 14.35 (dark) to 13.81 (flicker); 15.48 mm-1 | Iafe2016 held; Nesper2019 full; Garrity2017 held |
| Cirrus superficial slab, 3 mm | ring 1 to 3 mm | 21.75 single and 19.48 averaged; 22.4; 22.5 mm-1 | Jung2020DR full; Khan2020 full; Durbin2017 held |
| Spectralis superficial slab | 4.4 x 2.9 mm | 8.30 (high resolution) and 7.38 (high speed) | Corvi2020, held |
| AngioVue, 6 mm scan; Cirrus, 6 mm scan | macula | 5.91; 17.17 mm-1 at signal strength 10 | Iafe2016, Lim2018, held |

- The device number is set by sampling and pipeline more than by the bed: a factor of 2.7 between devices on the same
  kind of eye. On Cirrus, area over length gives a mean drawn width of 17.7 um [Khan2020, derived].
- The 40.4 mm-1 of the four-line reading of the histology agrees with the 42.0 mm-1 of adaptive optics; then the
  superficial bed alone holds about 13 mm-1 of capillaries, to which the arterioles and venules of the slab add.
- A device slab holds more than its own bed: 44 to 48 % of the flow signal of the three plexuses is assigned to the
  superficial one [Lavia2020 at 1 mm temporal, Campbell2017, held, derived] where histology has 32 % of the crossings,
  and 40.5 % of deep vessels appear in the superficial slab [Kaizu2017].
- **Nerve fibre layer bed.** Radial peripapillary capillaries exist where the layer is thicker than 17.9 um, with
  device density 0.84 x (1 - 0.81^k), k = (thickness - 17.9) / 9 [Jia2017, held]; none within 0.9 mm of the fovea
  [Mase2016, held abstract]. With the thicknesses of young eyes [Najeeb2022, held] the ring of 1 to 3 mm gets 0
  (temporal, 16.3 um), 4 % (nasal), 9 % (superior) and 12 % (inferior), the outer nasal ring 41 % [derived]. In vivo
  skeleton of this bed with AngioVue: 22.6 (one frame) and 25.0 mm-1 (averaged) within a degree of the disc margin
  [Mo2017], 13.6, 11.9 and 10.4 mm-1 at 0.5, 2.5 and 5 mm from the disc edge on a montage [Mase2016, held abstract].
- **Not known**: no adaptive optics or histological length per area of the superficial slab alone at 0.5 to 1.5 mm with
  a stated method that needs no assumption (the grid of An2021 is not described in the text).

## 7. What the reading says for and against each candidate mechanism

### a. Speckle, noise and display alone

- **For.** Every averaging study: fewer end points and longer segments at an unchanged mesh (row spacing, mean
  intercapillary area) [Schmidt2019, Mo2017]; one free end per 37 um of single-frame skeleton [Mo2017, derived];
  frame-to-frame variation of 33 % at capillary pixels [Yu2023]; a capillary-size channel at 0.05 to 0.11 against a
  static level of 0.03 to 0.036 on the hardware of the device [Yang2017, Su2016]; loss of skeleton with light
  [LeeJJ2022, Lim2018]; noise pieces counted as vessel on Cirrus and PLEX Elite [Jung2020DR, Nelson2020, Kawai2021];
  connectivity that changes with the algorithm alone (0.61 to 0.82; 0.80 to 0.95) [Jia2012, WangJ2017]; a real
  five-frame average whose background is all cells after a threshold and smoothing [Szpernal2023].
- **Against.** Nothing found against it. It cannot be the whole account of what any angiogram lacks against
  histology, since an average of twenty volumes without motion still shows 60 % of the crossings [YuPK2021].
- **Reading.** It is the one mechanism with direct numbers in people, and it suffices for the difference between a
  single export and an average. The published numbers that a simulated acquisition can be held against, each by
  itself: the 33 % and 16 % frame-to-frame variation; the change of end points and segment length from one frame to
  five and ten when independent frames are averaged; a single-frame skeleton length of 90 % of the average on
  AngioVue; a capillary at a fifth to a third of the signal of a large vessel.

### b. Red cells in time

- **For.** The signal of a capillary follows the number of cells in the beam [Yang2017]; there is fewer than one cell
  on average in a beam of 9 to 15 um (48 to 57 cells per mm) [held]; AngioVue has two pairs of B-scans per place
  [WangRK2016]; the statement on sparse sampling of single-file cells [Raghavendra2026]; the explanation of
  Schmidt2019; the capillary excess of the frame-to-frame variation [Yu2023].
- **Against.** No measurement. By my own estimate (`scripts/estimates.py`; gap between cells taken as normal, speed
  1.3 mm/s, 5 ms between B-scans; not a published number) a position has no cell in the beam in either B-scan of a
  pair at 2 % (beam 15 um) to 8 % (beam 8.6 um) of positions, and in both pairs of a merged AngioVue acquisition at
  under 1 %: fully empty pixels are too rare to open a bed by themselves.
- **Reading.** Plausible as a fluctuation of amplitude (zero, one or two cells in the beam) that a noise floor then
  cuts; it then works through a, and no published design tells the two apart, because averaging frames averages
  both. Like a, it predicts gaps that move from frame to frame.

### c. Segments of low red-cell flux

- **For.** Flux differs between segments with an SD of 0.65 of the mean [Ding2026]; red cells divide unevenly at
  branches (flow ratio up to 14) [Ding2025]; cross-links between direct paths carry plasma gaps and reverse
  [Tam2011]; an OCTA track is lost at a branch point in 25 to 50 % [YuPK2021, ANIMAL]; the signal above background of a
  capillary-size channel changes four- to five-fold over a modest range of haematocrit [Yang2017, derived];
  capillaries at the FAZ that need 12 to 20 ms [Ishikura2023]; unfilled capillaries in 5 of 16 healthy eyes
  [Pinhas2014].
- **Against (as a cause of many dark segments).** 1.8 % of tubes without cells [Ding2026]; stalls under 2 % at any
  instant [Dholakia2022, Erdener2019, ANIMAL]; 0.06 mm per mm2 without flow after averaging [Gao2025]; under 1 % more
  flow pixels at a doubled interscan time [Kaizu2022]; 4 % less skeleton when flow falls by more than half
  [Abdolahi2021]; a device total that repeats to 3 % [Khan2020]; no difference of the frame-to-frame variation between
  capillaries near arterioles, near venules and at the FAZ [Yu2023].
- **Reading.** Whole segments that stay dark are a few per cent. Segments that are dimmer than their neighbours are
  common, and with a noise floor (a) they break more often and vanish in some frames. So c acts through a, as a spread
  of segment brightness; by itself it does not open a bed.

### d. Geometry

- **For.** Vessels along the beam give 3.4 times less red-cell signal [Zhu2020, ANIMAL]; 47 % of the length of tracks
  with a sharp dive visible against 81.5 % of flat ones, and little after the dive [YuPK2021, ANIMAL, EX VIVO]; 40.5 %
  of deep vessels appear in the superficial slab [Kaizu2017]; about 20 arteriolar and venular connections per mm2
  between the plexuses [An2020, Cabral2022, held] against about 30 free ends per mm2 of the tracings [derived].
- **Against.** Superposition of layers adds apparent loops to a commercial slab [Salas2017], and a single network of
  histology has closed loops of 4000 to 7000 um2 [Chan2012]: geometry alone would leave many closed cells.
- **Reading.** Supported as a source of true free ends, of the order of those in the tracings. No human count of
  capillary connectors or of their visibility was found.

### e. Resolution and sampling

- **For.** Close pairs drawn as one and loops as plain branchings [Kaizu2017, Mo2016, Salas2017]; skeleton density
  that differs between devices with resolution while a length measure does not [Arya2018, abs]; a mean drawn width of
  17.7 um on Cirrus [Khan2020, derived]; skeleton length that falls with scan size [Kraker2020, Iafe2016, Corvi2020].
  Published lateral resolutions are 14.6 um (AngioVue hardware [Yang2017]), 15 um [Jia2017] and about 20 um (Canon
  [Kaizu2022], commercial devices in [Salas2017]); it is worth checking which width the 8.6 um of the chain is.
- **Against.** It removes small cells by filling them and joins vessels; it does not turn a closed cell into open
  ground.
- **Reading.** Supported, and it lowers the count of small cells and the skeleton length of a real image, but it is
  not what makes real ground open.

### f. The network holds too much

- **For.** The nerve fibre layer bed at 2 mm nasal: 34 mm-1 rendered against 21 from histology [Chan2012] and 10 to 25
  mm-1 in vivo with AngioVue, the upper value at the disc itself [Mase2016, Mo2017]. Superficial slab: AngioVue
  reports 13.4 to 15.5 mm-1 and ROSE-1 has 13.8 where the chain holds 17.8 to 20.9 with every capillary drawn; the
  superficial bed of histology is about 13 mm-1 of capillaries under the four-line reading [An2021, derived]. Inside
  1.5 mm the nerve fibre layer bed should add nothing temporally and little elsewhere [Jia2017, Najeeb2022, derived].
- **Against.** Length is not what separates one frame from an average (90 % on AngioVue), and next to the FAZ one
  acquisition has the full length of the reference [Mo2016]. What a device slab contains is uncertain by a factor of
  two (its own bed, or also part of the bed below) [Kaizu2017, Lavia2020], which is more than the difference in
  question. The Edinburgh regions have 22.3 mm-1.
- **Reading.** Supported for the nerve fibre layer bed at 2 mm nasal. For the superficial slab at 0.5 to 1.5 mm the
  published numbers allow a surplus of up to a half and do not prove it. Even if true, it would change the size of the
  cells, not whether they are closed.

### Added here

- **g. The measures depend on processing.** Free ends per mm: 27 (automatic, one frame), 12 to 15 (automatic, five to
  ten frames), 1.46 (hand tracing). Share of background in cells: all of it after five frames, a threshold and
  smoothing [Szpernal2023]. Whatever rule the rater applied to the exports has to be applied to renderings that went
  through the same steps as the export (one acquisition, the device's own processing, no further smoothing).
- **h. The direction of the noise differs by device.** On Cirrus and PLEX Elite a single frame carries false vessel
  pieces [Jung2020DR, Kawai2021, Nelson2020]; on AngioVue it loses true pieces [Mo2017]. A chain that only removes
  signal cannot give the first.
- **i. Shadow and reflectance.** A difference algorithm scales the flow signal with the reflected amplitude
  [ZhangJ2020]; one third of deep capillaries are shown under arteries [Balaratnasingam2018]. This dims capillaries
  under and beside large vessels as a group.

## 8. Not found

1. One acquisition against an average of several on Triton or Spectralis (any measure).
2. The numbers of Uji 2017 (Cirrus, nine frames): the abstract has none and the page refused access.
3. Which capillaries appear only after averaging, by calibre, depth, place or flow.
4. For healthy eyes, the share of capillary segments present in one acquisition and absent in the next.
5. The share of capillary length that one commercial acquisition misses in living human eyes away from the FAZ.
6. Any measurement that separates gaps between red cells from speckle in a clinical angiogram.
7. The thresholds, masks and display curves of the commercial exports.
8. The distribution of brightness or of the decay constant over the capillaries of one eye.
9. The share of segments with few or no red cells in an unselected sample of a human bed; the flux of cross-links as
   a class.
10. A human count of capillaries that connect the plexuses and of how many an angiogram shows.
11. An adaptive optics length per area of the superficial slab alone at 0.5 to 1.5 mm; the number of grid lines of
    An 2021.
12. The full texts of Tan 2015 and An 2018.

## 9. Sources

According to PubMed and Europe PMC for the bibliographic data. Sources opened in this task come first; the
second list holds sources of the verified notes that are cited above without having been opened again.

### Opened in this task

- **Abdolahi2021**. Abdolahi F, Zhou X, Ashimatey BS, Chu Z, Jiang X, Wang RK, Kashani AH. 2021. Optical Coherence Tomography Angiography-Derived Flux As a Measure of Physiological Changes in Retinal Capillary Blood Flow. Transl Vis Sci Technol 10(9):5. [doi:10.1167/tvst.10.9.5](https://doi.org/10.1167/tvst.10.9.5). PMID 34342607. Read: full text.
- **An2021**. An D, Pulford R, Morgan WH, Yu DY, Balaratnasingam C. 2021. Associations Between Capillary Diameter, Capillary Density, and Microaneurysms in Diabetic Retinopathy: A High-Resolution Confocal Microscopy Study. Transl Vis Sci Technol 10(2):6. [doi:10.1167/tvst.10.2.6](https://doi.org/10.1167/tvst.10.2.6). PMID 34003893. Read: full text (local copy of the earlier check, read again; supplementary figure of the grid not seen).
- **Arya2018**. Arya M, Rebhun CB, Alibhai AY, Chen X, Moreira-Neto C, Baumal CR, Reichel E, Witkin AJ, Duker JS, Sadda SR, Waheed NK. 2018. Parafoveal Retinal Vessel Density Assessment by Optical Coherence Tomography Angiography in Healthy Eyes. Ophthalmic Surg Lasers Imaging Retina 49(10):S5-S17. [doi:10.3928/23258160-20180814-02](https://doi.org/10.3928/23258160-20180814-02). PMID 30339262. Read: abstract only.
- **Basaran2026** (not cited above). Başaran MD, Cakir-Aktas C, Sever-Bahcekapili M, Dalkara T, Erdener ŞE. 2026. Where and how do leukocytes stall in retinal microcirculation: A spatiotemporal analysis with a focus on junctions and pericytes. J Cereb Blood Flow Metab 46(5):1204-1218. [doi:10.1177/0271678x251399062](https://doi.org/10.1177/0271678x251399062). PMID 41358419. Read: abstract only.
- **BedggoodMetha2020** (not cited above). Bedggood P, Metha A. 2020. Adaptive optics imaging of the retinal microvasculature. Clin Exp Optom 103(1):112-122. [doi:10.1111/cxo.12988](https://doi.org/10.1111/cxo.12988). PMID 31797452. Read: abstract only.
- **Bonnin2024**. Bonnin S, Gocho K, Norberg N, Gofas E, Lejoyeux R, Chaumette C, Grieve K, Couturier A, Paques M. 2024. Spatially resolved imaging of human macular capillaries using adaptive optics-enhanced optical coherence tomography angiography. Sci Rep 14(1):15540. [doi:10.1038/s41598-024-65534-y](https://doi.org/10.1038/s41598-024-65534-y). PMID 38969668. Read: full text (local copy of the earlier check, read again).
- **ChenVY2024**. Chen VY, Pottenburgh JA, Chen SE, Kim S, Mayo L, Damani A, Cruz M, Park A, Im L, Magder L, Saeedi OJ. 2024. Plexus-Specific Retinal Capillary Blood Flow Analysis Using Erythrocyte Mediated Angiography and Optical Coherence Tomography Angiography. Invest Ophthalmol Vis Sci 65(11):33. [doi:10.1167/iovs.65.11.33](https://doi.org/10.1167/iovs.65.11.33). PMID 39302644. Read: full text.
- **Dholakia2022**. Dholakia KY, Guevara-Torres A, Feng G, Power D, Schallek J. 2022. In Vivo Capillary Structure and Blood Cell Flux in the Normal and Diabetic Mouse Eye. Invest Ophthalmol Vis Sci 63(2):18. [doi:10.1167/iovs.63.2.18](https://doi.org/10.1167/iovs.63.2.18). PMID 35138346. Read: full text.
- **Ding2025**. Ding Y, Metha A, Bedggood P. 2025. Red Blood Cell Distribution and Volume Changes at Capillary Junctions in the Living Human Retina. Invest Ophthalmol Vis Sci 66(14):65. [doi:10.1167/iovs.66.14.65](https://doi.org/10.1167/iovs.66.14.65). PMID 41294301. Read: full text (local copy of the earlier check, read again for the selection of junctions).
- **Ding2026**. Ding Y, Dierickx D, Metha A, Bedggood P. 2026. Flicker-Evoked Changes in Red Blood Cell Flow and Distribution in Human Retinal Capillaries. Invest Ophthalmol Vis Sci 67(13):2. [doi:10.1167/iovs.67.13.2](https://doi.org/10.1167/iovs.67.13.2). PMID 42969568. Read: full text (local copy of the earlier check, read again).
- **Ebrahimi2024**. Ebrahimi S, Bedggood P, Ding Y, Metha A, Bagchi P. 2024. A High-Fidelity Computational Model for Predicting Blood Cell Trafficking and 3D Capillary Hemodynamics in Retinal Microvascular Networks. Invest Ophthalmol Vis Sci 65(13):37. [doi:10.1167/iovs.65.13.37](https://doi.org/10.1167/iovs.65.13.37). PMID 39546289. Read: full text (local copy of the earlier check, read again).
- **Erdener2019**. Erdener ŞE, Tang J, Sajjadi A, Kılıç K, Kura S, Schaffer CB, Boas DA. 2019. Spatio-temporal dynamics of cerebral capillary segments with stalling red blood cells. J Cereb Blood Flow Metab 39(5):886-900. [doi:10.1177/0271678x17743877](https://doi.org/10.1177/0271678x17743877). PMID 29168661. Read: abstract only.
- **Flower2008**. Flower R, Peiretti E, Magnani M, Rossi L, Serafini S, Gryczynski Z, Gryczynski I. 2008. Observation of erythrocyte dynamics in the retinal capillaries and choriocapillaris using ICG-loaded erythrocyte ghost cells. Invest Ophthalmol Vis Sci 49(12):5510-5516. [doi:10.1167/iovs.07-1504](https://doi.org/10.1167/iovs.07-1504). PMID 18708621. Read: abstract only.
- **Ganesan2010** (not cited above). Ganesan P, He S, Xu H. 2010. Analysis of retinal circulation using an image-based network model of retinal vasculature. Microvasc Res 80(1):99-109. [doi:10.1016/j.mvr.2010.02.005](https://doi.org/10.1016/j.mvr.2010.02.005). PMID 20156460. Read: abstract only.
- **Gao2025**. Gao M, Guo Y, Hormel TT, Wang J, White E, Park DW, Hwang TS, Bailey ST, Jia Y. 2025. Nonperfused Retinal Capillaries-A New Method Developed on OCT and OCTA. Invest Ophthalmol Vis Sci 66(4):22. [doi:10.1167/iovs.66.4.22](https://doi.org/10.1167/iovs.66.4.22). PMID 40202734. Read: full text.
- **GuevaraTorres2016** (not cited above). Guevara-Torres A, Joseph A, Schallek JB. 2016. Label free measurement of retinal blood cell flux, velocity, hematocrit and capillary width in the living mouse eye. Biomed Opt Express 7(10):4228-4249. [doi:10.1364/boe.7.004228](https://doi.org/10.1364/boe.7.004228). PMID 27867728. Read: abstract only (no full-text file obtainable).
- **Heisler2017**. Heisler M, Lee S, Mammo Z, Jian Y, Ju M, Merkur A, Navajas E, Balaratnasingam C, Beg MF, Sarunic MV. 2017. Strip-based registration of serially acquired optical coherence tomography angiography. J Biomed Opt 22(3):36007. [doi:10.1117/1.JBO.22.3.036007](https://doi.org/10.1117/1.JBO.22.3.036007). PMID 28265647. Read: abstract only.
- **Hwang2023**. Hwang Y, Won J, Yaghy A, Takahashi H, Girgis JM, Lam K, Chen S, Moult EM, Ploner SB, Maier A, Waheed NK, Fujimoto JG. 2023. Retinal blood flow speed quantification at the capillary level using temporal autocorrelation fitting OCTA [Invited]. Biomed Opt Express 14(6):2658-2677. [doi:10.1364/BOE.488103](https://doi.org/10.1364/BOE.488103). PMID 37342704. Read: page extract of the PMC page through WebFetch (third reading, for repeatability and exclusions).
- **Ishikura2023**. Ishikura M, Muraoka Y, Nishigori N, Kadomoto S, Numa S, Murakami T, Hata M, Tsujikawa A. 2023. Macular retinal circulation in healthy eyes examined by optical coherence tomography angiography extended interscan time analysis. PLoS One 18(9):e0289896. [doi:10.1371/journal.pone.0289896](https://doi.org/10.1371/journal.pone.0289896). PMID 37708195. Read: full text.
- **Istvan2026**. István L, Czakó C, Debreczeni R, Sótonyi P, Horváth A, Szentmáry N, Nagy ZZ, Kovács I. 2026. Image Quality as an Important Confounder in Quantitative OCT Angiography: A Review with Quantitative Synthesis. Med Sci (Basel) 14(4):498. [doi:10.3390/medsci14040498](https://doi.org/10.3390/medsci14040498). PMID 42646632. Read: abstract only.
- **Jeremic2025** (not cited above). Jeremic N, Esengönül M, Zarghami A, Pawloff M, Hasun M, Schreiner M, Windhager R, Niessner A, Pollreisz A, Bogunovic H, Schmidt-Erfurth U. 2025. Superficial Retinal Intercapillary Oxygen Diffusion and Perfusion Deficit Alterations in Patients With Coronary Artery Disease. Invest Ophthalmol Vis Sci 66(9):27. [doi:10.1167/iovs.66.9.27](https://doi.org/10.1167/iovs.66.9.27). PMID 40637508. Read: abstract (in the full-text file).
- **Jung2020DR**. Jung JJ, Yu DJG, Zeng A, Chen MH, Shi Y, Nassisi M, Marion KM, Sadda SR, Hoang QV. 2020. Correlation of Quantitative Measurements with Diabetic Disease Severity Using Multiple En Face OCT Angiography Image Averaging. Ophthalmol Retina 4(11):1069-1082. [doi:10.1016/j.oret.2020.04.029](https://doi.org/10.1016/j.oret.2020.04.029). PMID 32389888. Read: full text (author manuscript).
- **Jung2020RVO**. Jung JJ, Chen MH, Shi Y, Nassisi M, Marion K, Sadda SR, Hoang QV. 2020. Correlation of en face optical coherence tomography angiography averaging versus single-image quantitative measurements with retinal vein occlusion visual outcomes. Retina 40(4):786-794. [doi:10.1097/IAE.0000000000002453](https://doi.org/10.1097/IAE.0000000000002453). PMID 30676529. Read: abstract (the full-text file was fetched; only the abstract was used).
- **Kadomoto2020**. Kadomoto S, Uji A, Muraoka Y, Akagi T, Tsujikawa A. 2020. Enhanced Visualization of Retinal Microvasculature in Optical Coherence Tomography Angiography Imaging via Deep Learning. J Clin Med 9(5):E1322. [doi:10.3390/jcm9051322](https://doi.org/10.3390/jcm9051322). PMID 32370282. Read: full text (values only in a figure).
- **Kaizu2017**. Kaizu Y, Nakao S, Wada I, Yamaguchi M, Fujiwara K, Yoshida S, Hisatomi T, Ikeda Y, Hayami T, Ishibashi T, Sonoda KH. 2017. Imaging of Retinal Vascular Layers: Adaptive Optics Scanning Laser Ophthalmoscopy Versus Optical Coherence Tomography Angiography. Transl Vis Sci Technol 6(5):2. [doi:10.1167/tvst.6.5.2](https://doi.org/10.1167/tvst.6.5.2). PMID 28875064. Read: full text (two tables are images, not read).
- **Kaizu2022**. Kaizu Y, Nakao S, Soda T, Horie J, Wada I, Yamaguchi M, Takeda A, Sonoda KH. 2022. Longer Interscan Times in OCT Angiography Detect Slower Capillary Flow in Diabetic Retinopathy. Ophthalmol Sci 2(3):100181. [doi:10.1016/j.xops.2022.100181](https://doi.org/10.1016/j.xops.2022.100181). PMID 36245749. Read: full text.
- **Kawai2021**. Kawai K, Uji A, Miyazawa T, Yamada T, Amano Y, Miyagi S, Seo R, Miyata M, Kadomoto S, Tsujikawa A. 2021. Prevention of Image Quality Degradation in Wider Field Optical Coherence Tomography Angiography Images Via Image Averaging. Transl Vis Sci Technol 10(13):16. [doi:10.1167/tvst.10.13.16](https://doi.org/10.1167/tvst.10.13.16). PMID 34767625. Read: full text (values only in a figure).
- **Khan2020**. Khan HM, Gentle A, Armitage JA, To CH, Lam AKC. 2020. Multiple scan averaging to yield accurate quantitative analysis of optical coherence tomography angiograms. Sci Rep 10(1):6194. [doi:10.1038/s41598-020-62956-2](https://doi.org/10.1038/s41598-020-62956-2). PMID 32277086. Read: full text.
- **Kurokawa2024** (not cited above). Kurokawa K, Nemeth M. 2024. Multifunctional adaptive optics optical coherence tomography allows cellular scale reflectometry, polarimetry, and angiography in the living human eye. Biomed Opt Express 15(2):1331-1354. [doi:10.1364/BOE.505395](https://doi.org/10.1364/BOE.505395). PMID 38404344. Read: full text (searched for capillaries and for a comparison with clinical angiograms).
- **Lee2013** (not cited above). Lee J, Wu W, Lesage F, Boas DA. 2013. Multiple-capillary measurement of RBC speed, flux, and density with optical coherence tomography. J Cereb Blood Flow Metab 33(11):1707-1710. [doi:10.1038/jcbfm.2013.158](https://doi.org/10.1038/jcbfm.2013.158). PMID 24022621. Read: abstract only.
- **LeeJJ2022**. Lee JJ, Lee JE, Sadda SR, Park SW, Byon I. 2022. Impact of signal strength on quantitative retinal and choriocapillaris flow measurement from optical coherence tomography angiography. Sci Rep 12(1):4692. [doi:10.1038/s41598-022-08781-1](https://doi.org/10.1038/s41598-022-08781-1). PMID 35304582. Read: full text.
- **Li2016** (not cited above). Li B, Lee J, Boas DA, Lesage F. 2016. Contribution of low- and high-flux capillaries to slow hemodynamic fluctuations in the cerebral cortex of mice. J Cereb Blood Flow Metab 36(8):1351-1356. [doi:10.1177/0271678x16649195](https://doi.org/10.1177/0271678x16649195). PMID 27165011. Read: abstract only.
- **Linderman2020** (not cited above). Linderman RE, Cava JA, Salmon AE, Chui TY, Marmorstein AD, Lujan BJ, Rosen RB, Carroll J. 2020. Visual Acuity and Foveal Structure in Eyes with Fragmented Foveal Avascular Zones. Ophthalmol Retina 4(5):535-544. [doi:10.1016/j.oret.2019.11.014](https://doi.org/10.1016/j.oret.2019.11.014). PMID 31956075. Read: abstract in the full-text file.
- **Mino2023** (not cited above). Mino T, Moriguchi Y, Tamura M, Matsumoto A, Kubota A, Akiba M, Hwang Y, Makita S, Yasuno Y, Enaida H, Fujimoto JG, Wang Z. 2023. Extended and adjustable field-of-view of variable interscan time analysis by ammonite-scanning swept-source optical coherence tomography angiography. Biomed Opt Express 14(8):4112-4125. [doi:10.1364/BOE.491611](https://doi.org/10.1364/BOE.491611). PMID 37799706. Read: abstract only (no full-text file obtainable).
- **Mo2016**. Mo S, Krawitz B, Efstathiadis E, Geyman L, Weitz R, Chui TY, Carroll J, Dubra A, Rosen RB. 2016. Imaging Foveal Microvasculature: Optical Coherence Tomography Angiography Versus Adaptive Optics Scanning Light Ophthalmoscope Fluorescein Angiography. Invest Ophthalmol Vis Sci 57(9):OCT130-40. [doi:10.1167/iovs.15-18932](https://doi.org/10.1167/iovs.15-18932). PMID 27409463. Read: full text (local copy of the earlier check, read again).
- **Mo2017**. Mo S, Phillips E, Krawitz BD, Garg R, Salim S, Geyman LS, Efstathiadis E, Carroll J, Rosen RB, Chui TY. 2017. Visualization of Radial Peripapillary Capillaries Using Optical Coherence Tomography Angiography: The Effect of Image Averaging. PLoS One 12(1):e0169385. [doi:10.1371/journal.pone.0169385](https://doi.org/10.1371/journal.pone.0169385). PMID 28068370. Read: full text and the supplementary data table (S1 Table, summarised here by scripts/mo2017_table.py).
- **Nelson2020**. Nelson AJ, Chu Z, Burkemper B, Chang BR, Xu B, Wang RK, Richter GM. 2020. Clinical Utility of Triplicate En Face Image Averaging for Optical Coherence Tomography Angiography in Glaucoma and Glaucoma Suspects. J Glaucoma 29(9):823-830. [doi:10.1097/ijg.0000000000001570](https://doi.org/10.1097/ijg.0000000000001570). PMID 32496464. Read: full text (author manuscript; results and tables 2 and 3).
- **Nesper2019**. Nesper PL, Lee HE, Fayed AE, Schwartz GW, Yu F, Fawzi AA. 2019. Hemodynamic Response of the Three Macular Capillary Plexuses in Dark Adaptation and Flicker Stimulation Using Optical Coherence Tomography Angiography. Invest Ophthalmol Vis Sci 60(2):694-703. [doi:10.1167/iovs.18-25478](https://doi.org/10.1167/iovs.18-25478). PMID 30786274. Read: full text.
- **Nishigori2022** (not cited above). Nishigori N, Muraoka Y, Ishikura M, Kadomoto S, Mori Y, Numa S, Murakami T, Ooto S, Tsujikawa A. 2022. Macular blood flow changes in branch retinal vein occlusion examined by optical coherence tomography angiography variable interscan time analysis. Retina 42(11):2210-2217. [doi:10.1097/IAE.0000000000003596](https://doi.org/10.1097/IAE.0000000000003596). PMID 35982475. Read: abstract (the full-text file was fetched; nothing on healthy eyes taken).
- **Pinhas2014**. Pinhas A, Razeen M, Dubow M, Gan A, Chui TY, Shah N, Mehta M, Gentile RC, Weitz R, Walsh JB, Sulai YN, Carroll J, Dubra A, Rosen RB. 2014. Assessment of perfused foveal microvascular density and identification of nonperfused capillaries in healthy and vasculopathic eyes. Invest Ophthalmol Vis Sci 55(12):8056-66. [doi:10.1167/iovs.14-15136](https://doi.org/10.1167/iovs.14-15136). PMID 25414179. Read: full text (local copy of the earlier check, read again).
- **Raghavendra2026**. Raghavendra AJ, Saeedi OJ, Hammer DX, Liu Z. 2026. Single-scan adaptive optics-enabled quantitative optical coherence tomography angiography for absolute three-dimensional retinal blood flow mapping. Optica 13(1):125-134. [doi:10.1364/optica.576768](https://doi.org/10.1364/optica.576768). PMID 42164429. Read: full text (searched for capillaries only).
- **RipollesGarcia2021** (not cited above). Ripolles-Garcia A, Ruthel G, Ying GS, Chen Y, Cuenca N, Aguirre GD, Beltran WA. 2021. Characterization of the Canine Retinal Vasculature With Optical Coherence Tomography Angiography: Comparisons With Histology and Fluorescein Angiography. Front Neuroanat 15:785249. [doi:10.3389/fnana.2021.785249](https://doi.org/10.3389/fnana.2021.785249). PMID 34966262. Read: full text (searched for the comparison with histology).
- **Salas2017**. Salas M, Augustin M, Ginner L, Kumar A, Baumann B, Leitgeb R, Drexler W, Prager S, Hafner J, Schmidt-Erfurth U, Pircher M. 2017. Visualization of micro-capillaries using optical coherence tomography angiography with and without adaptive optics. Biomed Opt Express 8(1):207-222. [doi:10.1364/boe.8.000207](https://doi.org/10.1364/boe.8.000207). PMID 28101412. Read: abstract (PubMed) and a page extract of the PMC page through WebFetch; figures not seen.
- **Schmidt2019**. Schmidt TG, Linderman RE, Strampe MR, Chui TYP, Rosen RB, Carroll J. 2019. The Utility of Frame Averaging for Automated Algorithms in Analyzing Retinal Vascular Biomarkers in AngioVue OCTA. Transl Vis Sci Technol 8(1):10. [doi:10.1167/tvst.8.1.10](https://doi.org/10.1167/tvst.8.1.10). PMID 30687581. Read: full text.
- **Song2019** (not cited above). Song W, Zhou L, Yi J, Yi J. 2019. Volumetric fluorescein angiography (vFA) by oblique scanning laser ophthalmoscopy in mouse retina at 200 B-scans per second. Biomed Opt Express 10(9):4907-4918. [doi:10.1364/boe.10.004907](https://doi.org/10.1364/boe.10.004907). PMID 31565534. Read: abstract only (no full-text file obtainable).
- **Spaide2015**. Spaide RF, Klancnik JM, Cooney MJ. 2015. Retinal vascular layers imaged by fluorescein angiography and optical coherence tomography angiography. JAMA Ophthalmol 133(1):45-50. [doi:10.1001/jamaophthalmol.2014.3616](https://doi.org/10.1001/jamaophthalmol.2014.3616). PMID 25317632. Read: abstract only.
- **Szpernal2023**. Szpernal J, Gaffney M, Linderman RE, Langlo CS, Hemsworth K, Walesa A, Higgins BP, Rosen RB, Chui TYP, Carroll J. 2023. Assessing the Sensitivity of OCT-A Retinal Vasculature Metrics. Transl Vis Sci Technol 12(8):2. [doi:10.1167/tvst.12.8.2](https://doi.org/10.1167/tvst.12.8.2). PMID 37531114. Read: full text (methods and table 1).
- **Tam2011**. Tam J, Tiruveedhula P, Roorda A. 2011. Characterization of single-file flow through human retinal parafoveal capillaries using an adaptive optics scanning laser ophthalmoscope. Biomed Opt Express 2(4):781-793. [doi:10.1364/BOE.2.000781](https://doi.org/10.1364/BOE.2.000781). PMID 21483603. Read: full text (local copy of the earlier check, read again).
- **TritonSearch** (not cited above). Four articles returned by the search for averaging on the Topcon Triton: Lin Y et al. 2021, BMC Ophthalmol 21(1):328; Pujari A et al. 2019, Indian J Ophthalmol 67(4):520-521; Xiong X et al. 2025, Sci Rep 16(1):1070; Shen R et al. 2021, Sci Rep 11(1):23136. [doi:10.1186/s12886-021-02093-0](https://doi.org/10.1186/s12886-021-02093-0); [doi:10.4103/ijo.IJO_1069_18](https://doi.org/10.4103/ijo.IJO_1069_18); [doi:10.1038/s41598-025-30721-y](https://doi.org/10.1038/s41598-025-30721-y); [doi:10.1038/s41598-021-02296-x](https://doi.org/10.1038/s41598-021-02296-x). PMID 34503457; 30900586; 41366008; 34848773. Read: abstracts only.
- **Uji2017**. Uji A, Balasubramanian S, Lei J, Baghdasaryan E, Al-Sheikh M, Sadda SR. 2017. Impact of Multiple En Face Image Averaging on Quantitative Assessment from Optical Coherence Tomography Angiography Images. Ophthalmology 124(7):944-952. [doi:10.1016/j.ophtha.2017.02.006](https://doi.org/10.1016/j.ophtha.2017.02.006). PMID 28318637. Read: abstract only (publisher page refused, HTTP 403).
- **Uji2018** (not cited above). Uji A, Balasubramanian S, Lei J, Baghdasaryan E, Al-Sheikh M, Borrelli E, Sadda SR. 2018. Multiple enface image averaging for enhanced optical coherence tomography angiography imaging. Acta Ophthalmol 96(7):e820-e827. [doi:10.1111/aos.13740](https://doi.org/10.1111/aos.13740). PMID 29855147. Read: abstract only (publisher page refused, HTTP 403).
- **WangRK2016**. Wang RK, Zhang A, Choi WJ, Zhang Q, Chen CL, Miller A, Gregori G, Rosenfeld PJ. 2016. Wide-field optical coherence tomography angiography enabled by two repeated measurements of B-scans. Opt Lett 41(10):2330-2333. [doi:10.1364/ol.41.002330](https://doi.org/10.1364/ol.41.002330). PMID 27176995. Read: full text (author manuscript).
- **Werkmeister2015**. Werkmeister RM, Schmidl D, Aschinger G, Doblhoff-Dier V, Palkovits S, Wirth M, Garhofer G, Linsenmeier RA, Leitgeb RA, Schmetterer L. 2015. Retinal oxygen extraction in humans. Sci Rep 5:15763. [doi:10.1038/srep15763](https://doi.org/10.1038/srep15763). PMID 26503332. Read: full text (local copy of the earlier check, read again).
- **Yang2017**. Yang J, Su J, Wang J, Men S, Jia Y, Huang D, Liu G. 2017. Hematocrit dependence of flow signal in optical coherence tomography angiography. Biomed Opt Express 8(2):776-789. [doi:10.1364/BOE.8.000776](https://doi.org/10.1364/BOE.8.000776). PMID 28270984. Read: abstract (PubMed) and page extract of the PMC page through WebFetch; figures not read.
- **Yu2023**. Yu DY, Mehnert A, Balaratnasingam C, Yu PK, Hein M, An D, Cringle SJ. 2023. An assessment of microvascular hemodynamics in human macula. Sci Rep 13(1):7550. [doi:10.1038/s41598-023-33490-8](https://doi.org/10.1038/s41598-023-33490-8). PMID 37160984. Read: full text.
- **Yuan2024**. Yuan PHS, Athwal A, Shalaby M, Mehnert A, Yu DY, Preti RC, Sarunic M, Navajas EV. 2024. Retinal capillary perfusion heterogeneity in diabetic retinopathy detected by optical coherence tomography angiography. Int J Retina Vitreous 10(1):12. [doi:10.1186/s40942-024-00528-6](https://doi.org/10.1186/s40942-024-00528-6). PMID 38273321. Read: full text (values of the variation only in a figure).
- **YuPK2021**. Yu PK, Mehnert A, Athwal A, Sarunic MV, Yu DY. 2021. Use of the Retinal Vascular Histology to Validate an Optical Coherence Tomography Angiography Technique. Transl Vis Sci Technol 10(1):29. [doi:10.1167/tvst.10.1.29](https://doi.org/10.1167/tvst.10.1.29). PMID 33520424. Read: full text.
- **ZhangJ2020**. Zhang J, Tang FY, Cheung CY, Chen H. 2020. Different Effect of Media Opacity on Vessel Density Measured by Different Optical Coherence Tomography Angiography Algorithms. Transl Vis Sci Technol 9(8):19. [doi:10.1167/tvst.9.8.19](https://doi.org/10.1167/tvst.9.8.19). PMID 32855866. Read: full text.
- **Zhou2025** (not cited above). Zhou J, Chen W, Tang J. 2025. Dual acquisition scheme-based optical coherence tomography 3D angiography. J Biomed Opt 30(5):056004. [doi:10.1117/1.JBO.30.5.056004](https://doi.org/10.1117/1.JBO.30.5.056004). PMID 40342522. Read: abstract (the full-text file was fetched; brain, nothing taken).
- **ZhouQ2021** (not cited above). Zhou Q, Perovic T, Fechner I, Edgar LT, Hoskins PR, Gerhardt H, Kruger T, Bernabeu MO. 2021. Association between erythrocyte dynamics and vessel remodelling in developmental vascular networks. J R Soc Interface 18(179):20210113. [doi:10.1098/rsif.2021.0113](https://doi.org/10.1098/rsif.2021.0113). PMID 34157895. Read: full text (searched for depleted vessels only).
- **Zhu2020**. Zhu J, Bernucci MT, Merkle CW, Srinivasan VJ. 2020. Visibility of microvessels in Optical Coherence Tomography angiography depends on angular orientation. J Biophotonics 13(10):e202000090. [doi:10.1002/jbio.202000090](https://doi.org/10.1002/jbio.202000090). PMID 32468737. Read: full text (author manuscript).

### Cited from the verified notes, not opened again

- **An2018**. An D, Balaratnasingam C, Heisler M, Francke A, Ju M, McAllister IL, Sarunic M, Yu DY. 2018. Quantitative comparisons between optical coherence tomography angiography and matched histology in the human eye. Exp Eye Res 170:13-19. [doi:10.1016/j.exer.2018.02.006](https://doi.org/10.1016/j.exer.2018.02.006). PMID 29448042. Read: not opened in this task; taken from the verified notes (imaging.sources.json: abstract).
- **An2020**. An D, Yu P, Freund KB, Yu DY, Balaratnasingam C. 2020. Three-Dimensional Characterization of the Normal Human Parafoveal Microvasculature Using Structural Criteria and High-Resolution Confocal Microscopy. Investigative Ophthalmology & Visual Science 61(10):3. [doi:10.1167/iovs.61.10.3](https://doi.org/10.1167/iovs.61.10.3). PMID 32749461. Read: not opened in this task; taken from the verified notes (depth_flow.sources.json: full text).
- **Balaratnasingam2018**. Balaratnasingam C, An D, Sakurada Y, Lee CS, Lee AY, McAllister IL, Freund KB, Sarunic M, Yu DY. 2018. Comparisons Between Histology and Optical Coherence Tomography Angiography of the Periarterial Capillary-Free Zone. Am J Ophthalmol 189:55-64. [doi:10.1016/j.ajo.2018.02.007](https://doi.org/10.1016/j.ajo.2018.02.007). PMID 29470970. Read: not opened in this task; taken from the verified notes (plexuses.sources.json: full text).
- **Bedggood2012** (not cited above). Bedggood P, Metha A. 2012. Direct visualization and characterization of erythrocyte flow in human retinal capillaries. Biomedical Optics Express 3(12):3264-3277. [doi:10.1364/boe.3.003264](https://doi.org/10.1364/boe.3.003264). PMID 23243576. Read: not opened in this task; taken from the verified notes (depth_flow.sources.json: abstract).
- **Bedggood2024**. Bedggood P, Ding Y, Metha A. 2024. Changes to the shape, orientation and packing of red cells as a function of retinal capillary size. Biomedical Optics Express 15(2):558-578. [doi:10.1364/BOE.511093](https://doi.org/10.1364/BOE.511093). PMID 38404337. Read: not opened in this task; taken from the verified notes (depth_flow.sources.json: full text).
- **Cabral2022**. Cabral D, Fradinho AC, Pereira T, Ramakrishnan MS, Bacci T, An D, Tenreiro S, Seabra MC, Balaratnasingam C, Freund KB. 2022. Macular Vascular Imaging and Connectivity Analysis Using High-Resolution Optical Coherence Tomography. Translational Vision Science & Technology 11(6):2. [doi:10.1167/tvst.11.6.2](https://doi.org/10.1167/tvst.11.6.2). PMID 35648637. Read: not opened in this task; taken from the verified notes (depth_flow.sources.json: full text).
- **Campbell2017**. Campbell JP, Zhang M, Hwang TS, Bailey ST, Wilson DJ, Jia Y, Huang D. 2017. Detailed Vascular Anatomy of the Human Retina by Projection-Resolved Optical Coherence Tomography Angiography. Scientific Reports 7:42201. [doi:10.1038/srep42201](https://doi.org/10.1038/srep42201). PMID 28186181. Read: not opened in this task; taken from the verified notes (depth_flow.sources.json: full text).
- **Chan2012**. Chan G, Balaratnasingam C, Yu PK, Morgan WH, McAllister IL, Cringle SJ, Yu DY. 2012. Quantitative morphometry of perifoveal capillary networks in the human retina. Investigative Ophthalmology & Visual Science 53(9):5502-5514. (author manuscript, full text). [doi:10.1167/iovs.12-10265](https://doi.org/10.1167/iovs.12-10265). PMID 22815351. Read: not opened in this task; taken from the verified notes (depth_flow.sources.json: full text).
- **Chan2015** (not cited above). Chan G, Balaratnasingam C, Xu J, Mammo Z, Han S, Mackenzie P, Merkur A, Kirker A, Albiani D, Sarunic MV, Yu DY. 2015. In vivo optical imaging of human retinal capillary networks using speckle variance optical coherence tomography with quantitative clinico-histological correlation. Microvasc Res 100:32-39. [doi:10.1016/j.mvr.2015.04.006](https://doi.org/10.1016/j.mvr.2015.04.006). PMID 25917012. Read: not opened in this task; taken from the verified notes (plexuses.sources.json: abstract).
- **Corvi2020**. Corvi F, Corradetti G, Parrulli S, Pace L, Staurenghi G, Sadda SR. 2020. Comparison and repeatability of high resolution and high speed scans from Spectralis optical coherence tomography angiography. Transl Vis Sci Technol 9(10):29. [doi:10.1167/tvst.9.10.29](https://doi.org/10.1167/tvst.9.10.29). PMID 33062392. Read: not opened in this task; taken from the verified notes (imaging.sources.json: full text).
- **Durbin2017**. Durbin MK, An L, Shemonski ND, Soares M, Santos T, Lopes M, Neves C, Cunha-Vaz J. 2017. Quantification of Retinal Microvascular Density in Optical Coherence Tomographic Angiography Images in Diabetic Retinopathy. JAMA Ophthalmol 135(4):370-376. [doi:10.1001/jamaophthalmol.2017.0080](https://doi.org/10.1001/jamaophthalmol.2017.0080). PMID 28301651. Read: not opened in this task; taken from the verified notes (imaging.sources.json: full text).
- **Gao2016**. Gao SS, Jia Y, Liu L, Zhang M, Takusagawa HL, Morrison JC, Huang D. 2016. Compensation for Reflectance Variation in Vessel Density Quantification by Optical Coherence Tomography Angiography. Invest Ophthalmol Vis Sci 57(10):4485-92. [doi:10.1167/iovs.16-20080](https://doi.org/10.1167/iovs.16-20080). PMID 27571015. Read: not opened in this task; taken from the verified notes (imaging.sources.json: full text).
- **Garrity2017**. Garrity ST, Iafe NA, Phasukkijwatana N, Chen X, Sarraf D. 2017. Quantitative Analysis of Three Distinct Retinal Capillary Plexuses in Healthy Eyes Using Optical Coherence Tomography Angiography. Investigative Ophthalmology & Visual Science 58(12):5548-5555. [doi:10.1167/iovs.17-22036](https://doi.org/10.1167/iovs.17-22036). PMID 29075766. Read: not opened in this task; taken from the verified notes (depth_flow.sources.json: abstract).
- **Giarratano2020** (not cited above). Giarratano Y, Bianchi E, Gray C, Morris A, MacGillivray T, Dhillon B, Bernabeu MO, 2020, Automated segmentation of optical coherence tomography angiography images: benchmark data and clinically relevant metrics, Transl Vis Sci Technol, 9(13), 5. [doi:10.1167/tvst.9.13.5](https://doi.org/10.1167/tvst.9.13.5). PMID 33344049. Read: not opened in this task; taken from the verified notes (prior_work.sources.json: full text).
- **Gu2018**. Gu B, Wang X, Twa MD, Tam J, Girkin CA, Zhang Y. 2018. Noninvasive in vivo characterization of erythrocyte motion in human retinal capillaries using high-speed adaptive optics near-confocal imaging. Biomedical Optics Express 9(8):3653-3677. [doi:10.1364/BOE.9.003653](https://doi.org/10.1364/BOE.9.003653). PMID 30338146. Read: not opened in this task; taken from the verified notes (depth_flow.sources.json: full text).
- **Hwang2025**. Hwang Y, Takahashi H, Won J, Yaghy A, Marmalidou A, Kaiser SM, Jamil MU, Baumal CR, Waheed NK, Fujimoto JG. 2025. Quantification of capillary blood flow speeds in diabetic retinopathy using variable interscan time analysis optical coherence tomography angiography. Retina 45(1):35-43. [doi:10.1097/IAE.0000000000004279](https://doi.org/10.1097/IAE.0000000000004279). PMID 39325827. Read: not opened in this task; taken from the verified notes (depth_flow.sources.json: full text).
- **Iafe2016**. Iafe NA, Phasukkijwatana N, Chen X, Sarraf D. 2016. Retinal Capillary Density and Foveal Avascular Zone Area Are Age-Dependent: Quantitative Analysis Using Optical Coherence Tomography Angiography. Invest Ophthalmol Vis Sci 57(13):5780-5787. [doi:10.1167/iovs.16-20045](https://doi.org/10.1167/iovs.16-20045). PMID 27792812. Read: not opened in this task; taken from the verified notes (imaging.sources.json: abstract).
- **Jia2012**. Jia Y, Tan O, Tokayer J, Potsaid B, Wang Y, Liu JJ, Kraus MF, Subhash H, Fujimoto JG, Hornegger J, Huang D. 2012. Split-spectrum amplitude-decorrelation angiography with optical coherence tomography. Opt Express 20(4):4710-25. [doi:10.1364/OE.20.004710](https://doi.org/10.1364/OE.20.004710). PMID 22418228. Read: not opened in this task; taken from the verified notes (imaging.sources.json: full text).
- **Jia2017**. Jia Y, Simonett JM, Wang J, Hua X, Liu L, Hwang TS, Huang D. 2017. Wide-Field OCT Angiography Investigation of the Relationship Between Radial Peripapillary Capillary Plexus Density and Nerve Fiber Layer Thickness. Investigative Ophthalmology & Visual Science 58(12):5188-5194. [doi:10.1167/iovs.17-22593](https://doi.org/10.1167/iovs.17-22593). PMID 29049718. Read: not opened in this task; taken from the verified notes (depth_flow.sources.json: full text).
- **Kraker2020**. Kraker JA, Omoba BS, Cava JA, Gilat Schmidt T, Chui TY, Rosen RB, Kim JE, Carroll J, Linderman RE. 2020. Assessing the Influence of OCT-A Device and Scan Size on Retinal Vascular Metrics. Transl Vis Sci Technol 9(11):7. [doi:10.1167/tvst.9.11.7](https://doi.org/10.1167/tvst.9.11.7). PMID 33101784. Read: not opened in this task; taken from the verified notes (imaging.sources.json: full text).
- **Lavia2020**. Lavia C, Mece P, Nassisi M, Bonnin S, Marie-Louise J, Couturier A, Erginay A, Tadayoni R, Gaudric A. 2020. Retinal Capillary Plexus Pattern and Density from Fovea to Periphery Measured in Healthy Eyes with Swept-Source Optical Coherence Tomography Angiography. Scientific Reports 10:1474. [doi:10.1038/s41598-020-58359-y](https://doi.org/10.1038/s41598-020-58359-y). PMID 32001769. Read: not opened in this task; taken from the verified notes (depth_flow.sources.json: full text).
- **Lim2018**. Lim HB, Kim YW, Kim JM, Jo YJ, Kim JY. 2018. The Importance of Signal Strength in Quantitative Assessment of Retinal Vessel Density Using Optical Coherence Tomography Angiography. Sci Rep 8(1):12897. [doi:10.1038/s41598-018-31321-9](https://doi.org/10.1038/s41598-018-31321-9). PMID 30150636. Read: not opened in this task; taken from the verified notes (imaging.sources.json: full text).
- **Mammo2015**. Mammo Z, Balaratnasingam C, Yu P, Xu J, Heisler M, Mackenzie P, Merkur A, Kirker A, Albiani D, Freund KB, Sarunic MV, Yu DY. 2015. Quantitative Noninvasive Angiography of the Fovea Centralis Using Speckle Variance Optical Coherence Tomography. Invest Ophthalmol Vis Sci 56(9):5074-5086. [doi:10.1167/iovs.15-16773](https://doi.org/10.1167/iovs.15-16773). PMID 26237197. Read: not opened in this task; taken from the verified notes (plexuses.sources.json: abstract).
- **Mase2016**. Mase T, Ishibazawa A, Nagaoka T, Yokota H, Yoshida A. 2016. Radial Peripapillary Capillary Network Visualized Using Wide-Field Montage Optical Coherence Tomography Angiography. Invest Ophthalmol Vis Sci 57(9):OCT504-10. [doi:10.1167/iovs.15-18877](https://doi.org/10.1167/iovs.15-18877). PMID 27454659. Read: not opened in this task; taken from the verified notes (plexuses.sources.json: abstract).
- **Najeeb2022**. Najeeb S, Ganne P, Damagatla M, Chaitanya G, Krishnappa NC. 2022. Mapping the thickness of retinal layers using Spectralis spectral domain optical coherence tomography in Indian eyes. Indian Journal of Ophthalmology 70(8):2990-2997. [doi:10.4103/ijo.IJO_81_22](https://doi.org/10.4103/ijo.IJO_81_22). PMID 35918959. Read: not opened in this task; taken from the verified notes (depth_flow.sources.json: full text).
- **Neriyanuri2023**. Neriyanuri S, Bedggood P, Symons RCA, Metha AB. 2023. Flow heterogeneity and factors contributing to the variability in retinal capillary blood flow. Investigative Ophthalmology & Visual Science 64(10):15. [doi:10.1167/iovs.64.10.15](https://doi.org/10.1167/iovs.64.10.15). PMID 37450310. Read: not opened in this task; taken from the verified notes (depth_flow.sources.json: full text).
- **Popovic2011**. Popovic Z, Knutsson P, Thaung J, Owner-Petersen M, Sjöstrand J. 2011. Noninvasive imaging of human foveal capillary network using dual-conjugate adaptive optics. Invest Ophthalmol Vis Sci 52(5):2649-55. [doi:10.1167/iovs.10-6054](https://doi.org/10.1167/iovs.10-6054). PMID 21228372. Read: not opened in this task; taken from the verified notes (plexuses.sources.json: abstract).
- **Rabiolo2018**. Rabiolo A, Gelormini F, Sacconi R, Cicinelli MV, Triolo G, Bettin P, Nouri-Mahdavi K, Bandello F, Querques G. 2018. Comparison of methods to quantify macular and peripapillary vessel density in optical coherence tomography angiography. PLoS One 13(10):e0205773. [doi:10.1371/journal.pone.0205773](https://doi.org/10.1371/journal.pone.0205773). PMID 30335815. Read: not opened in this task; taken from the verified notes (imaging.sources.json: full text).
- **Su2016**. Su JP, Chandwani R, Gao SS, Pechauer AD, Zhang M, Wang J, Jia Y, Huang D, Liu G. 2016. Calibration of optical coherence tomography angiography with a microfluidic chip. J Biomed Opt 21(8):86015. [doi:10.1117/1.JBO.21.8.086015](https://doi.org/10.1117/1.JBO.21.8.086015). PMID 27557344. Read: not opened in this task; taken from the verified notes (imaging.sources.json: full text).
- **Tam2010**. Tam J, Martin JA, Roorda A. 2010. Noninvasive visualization and analysis of parafoveal capillaries in humans. Invest Ophthalmol Vis Sci 51(3):1691-1698. [doi:10.1167/iovs.09-4483](https://doi.org/10.1167/iovs.09-4483). PMID 19907024. Read: not opened in this task; taken from the verified notes (plexuses.sources.json: full text).
- **Tan2015** (not cited above). Tan PE, Balaratnasingam C, Xu J, Mammo Z, Han SX, Mackenzie P, Kirker AW, Albiani D, Merkur AB, Sarunic MV, Yu DY. 2015. Quantitative Comparison of Retinal Capillary Images Derived By Speckle Variance Optical Coherence Tomography With Histology. Invest Ophthalmol Vis Sci 56(6):3989-96. [doi:10.1167/iovs.14-15879](https://doi.org/10.1167/iovs.14-15879). PMID 26098464. Read: not opened in this task; taken from the verified notes (imaging.sources.json: abstract).
- **Tokayer2013** (not cited above). Tokayer J, Jia Y, Dhalla AH, Huang D. 2013. Blood flow velocity quantification using split-spectrum amplitude-decorrelation angiography with optical coherence tomography. Biomedical Optics Express 4(10):1909-1924. [doi:10.1364/BOE.4.001909](https://doi.org/10.1364/BOE.4.001909). PMID 24156053. Read: not opened in this task; taken from the verified notes (depth_flow.sources.json: full text).
- **WangJ2017**. Wang J, Zhang M, Hwang TS, Bailey ST, Huang D, Wilson DJ, Jia Y. 2017. Reflectance-based projection-resolved optical coherence tomography angiography [Invited]. Biomed Opt Express 8(3):1536-1548. [doi:10.1364/BOE.8.001536](https://doi.org/10.1364/BOE.8.001536). PMID 28663848. Read: not opened in this task; taken from the verified notes (imaging.sources.json: full text).
- **YuJJ2019** (not cited above). Yu JJ, Camino A, Liu L, Zhang X, Wang J, Gao SS, Jia Y, Huang D. 2019. Signal Strength Reduction Effects in OCT Angiography. Ophthalmol Retina 3(10):835-842. [doi:10.1016/j.oret.2019.04.029](https://doi.org/10.1016/j.oret.2019.04.029). PMID 31257069. Read: not opened in this task; taken from the verified notes (imaging.sources.json: full text).
