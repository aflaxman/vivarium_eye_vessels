# Reading log: which capillaries a single OCTA acquisition shows and which it misses

Running log of the reading task (3 December 2026). One entry per step: what was looked for, what was run, what came out.
Fetched texts are in `dl/` (one directory per article), scripts in `scripts/`, the search record in `searches.jsonl`.

## 0. Start

- Read in full: `research/imaging_verified.md`, `research/depth_flow_verified.md`, `research/plexuses_verified.md`; listed
  the 329 entries of the four `*.sources.json` (imaging 86, depth_flow 106, plexuses 75, prior_work 62).
- What the notes already hold for the five questions (so it is not searched again): Schmidt 2019 (one frame against
  five, AngioVue), Uji 2017 (abstract only), Mo 2016 (OCTA against AOSLO fluorescein), An 2018 and Tan 2015 (abstracts),
  Balaratnasingam 2018, Hwang 2023 and 2025 (decay law in people), Tokayer 2013, Su 2016, Choi 2016 (phantoms), Cole 2017
  (threshold on reflectance), Zhang M 2016 and Wang 2017 (projection-resolved), Gao 2016 (noise against reflectance),
  Lim 2018 and Yu JJ 2019 (signal strength), Ding 2025 and 2026, Gu 2018, Tam 2011, Neriyanuri 2023, Bedggood 2012 and
  2014 (red cells), Tam 2010, Popovic 2011, Pinhas 2014 (length density by adaptive optics), Chan 2012, Tan 2012
  (histology), Jia 2017, Mase 2016 (nerve fibre layer bed), Garrity 2017, Iafe 2016, Durbin 2017, Kraker 2020 (device
  skeleton densities).
- What they lack and is searched here: numbers of Uji 2017 and of any other averaging study by device; Mo 2017 on the
  radial peripapillary capillaries; repeatability of single capillaries; the share of capillaries that OCTA misses
  against histology or adaptive optics and of which kind; haematocrit and flux dependence of the signal; orientation;
  thresholds of the devices; the spread of red-cell flux between segments; density of the superficial slab at 0.5 to
  1.5 mm by method.

## 1. Question 1: one frame against averaged frames (searches 1 to 5)

- Read again from the local copy: Schmidt 2019 (PMC6340247). New details beyond row 12 of the imaging table: what rises by 14 %
  is the MEAN LENGTH OF A SKELETON BRANCH, not the total vessel length; ten frames give -37 % end points and +17 % branch
  length; the mean parafoveal intercapillary area does not change with averaging; slab = 3 um above ILM to 16 um below IPL.
- Fetched and read: Mo 2017 (PLoS One, AngioVue, radial peripapillary capillaries, 22 healthy): end points -51 %, mean
  segment length +91 %, skeleton density +10.6 %, intercapillary distance unchanged from one frame to ten.
- Fetched and read: Jung 2020 (Ophthalmol Retina, Cirrus AngioPlex, 28 control eyes): skeleton length density 21.75 (one
  image) against 19.48 mm-1 (five averaged), i.e. averaging LOWERS the device length by 10 to 12 %. Opposite sign to
  AngioVue: there a threshold loses weak pieces, here the device counts noise pieces. Kept as a per-device fact.
- Fetched and read: Kawai 2021 (PLEX Elite, 20 healthy eyes): same direction as Cirrus (length density and fractal
  dimension lower after averaging nine), numbers in a figure only.
- Uji 2017 (Ophthalmology) and Uji 2018 (Acta Ophthalmol): no open full text; abstract of 2017 has no numbers. To try:
  publisher pages.
- Hypothesis after these: on every device a single frame holds broken vessel lines; the amount of breaking is a
  noise-and-sampling property (end points halve with ten frames on AngioVue), while the spacing of the rows and the
  mean intercapillary area stay. That speaks for mechanisms a and b and against a large share of permanently dark
  capillaries. To check against a reference that shows every capillary (question 2).

## 2. Repeatability of single capillaries (searches 6, 8)

- Yu 2023 (Sci Rep, AngioVue, 10 healthy, 20 volumes each): coefficient of variation of the intensity of a capillary
  pixel between volumes about 33 % (median over segments), of an arteriole or venule about 16 %.
- Yuan 2024 (PLEX Elite, 7 control eyes): same measure, values in figures only.
- Ishikura 2023 and Kaizu 2022 (Canon OCT-A1, longer interscan times, averaged images): a few capillaries at the FAZ
  appear only at 12 to 20 ms; flow density of healthy eyes does not change between 4.3 and 8.6 ms (0.413 to 0.416).
- Gao 2025 (Solix, 43 healthy): capillaries seen on the structural image without flow signal after averaging six scans:
  1.8 segments, 0.35 mm in a ring of 5.9 mm2 of the deep plexus slab.

## 3. Question 2: OCTA against a reference that shows every capillary (searches 7, 14, 15, 17, 18, 23)

- Read again (local copy): Mo 2016. One AngioVue acquisition against adaptive optics fluorescein angiography next to the
  FAZ: skeleton length per area equal within 4 to 6 % (31 to 34 mm-1); what OCTA misses are longer segments, some of them
  running close beside a vessel that OCTA shows.
- Fetched and read: Kaizu 2017 (adaptive optics SLO motion contrast against AngioVue, healthy, 0.5 and 1.0 mm): close
  pairs drawn as one thick capillary, small loops as plain branchings; missed capillaries are NOT thinner (10.2 against
  10.1 um); 40 % of deep vessels appear in the superficial slab.
- Read again (local copy): Pinhas 2014: capillaries present on the reflectance image and not filled by fluorescein in 5 of
  16 healthy eyes (one to a few segments next to the FAZ).
- Fetched and read: Gao 2025 (Solix, structural capillaries without flow after averaging six scans): 0.35 mm per ring of
  5.9 mm2 in 43 healthy eyes.
- Fetched and read: Zhu 2020 (ANIMAL, rat, plasma tracer): vessels that run along the beam give 3.4 times less red-cell
  signal than vessels in the plane; some appear only with the tracer.
- Not accessible: Tan 2015 (IOVS site answers 403 again), An 2018 (not in PMC). Abstracts only, as in the notes.
- Hypothesis after these: where one bed lies alone (FAZ margin) a single acquisition holds the same length as the
  reference. What goes missing elsewhere is (1) one of two capillaries that lie closer than the beam, (2) pieces that
  run steeply in depth, (3) one segment in a hundred or so that carries no cells. The first two are instrument and
  geometry (mechanisms e and d), the third is flow (mechanism c) and is small.

## 4. Question 3: the signal of one capillary (searches 8 to 10, 16, 19)

- Yang 2017 (AngioVue hardware, phantom; abstract and two page extracts): in an 8 um channel the decorrelation rises
  from 0.05 to about 0.11 when haematocrit goes from 32 to 45 %; in wide channels it does not change. Capillary signal
  follows the number of red cells in the beam.
- Lee JJ 2022 (Cirrus and PLEX Elite, neutral density filters, 20 healthy): halving the light removes 4 to 6 % of the
  superficial skeleton; "small vessels faded and disappeared" on the spectral-domain device.
- Zhang J 2020 (Cirrus against Triton, 22 healthy eyes): the difference algorithm (OMAG) scales with reflectance, the
  ratio algorithm (OCTARA) does not; printed forms of both.
- Chen VY 2024 (labelled red cells): capillary speed 1.46 / 1.59 / 1.59 mm/s in the superficial / intermediate / deep
  plexus: no difference, against the 0.7 ratio that the decay constant of Hwang 2023 suggested.
- Kaizu 2022, Ishikura 2023: see section 2.

## 5. Question 4: red cells in the network (searches 11 to 13, 20 to 22)

- Read again (local copies): Ding 2026 (SD over mean of red-cell flow between 238 segments 0.65), Tam 2011 (short
  anastomoses between direct paths carry steady plasma gaps and reverse now and then; direct paths are faster).
- Fetched and read: Dholakia 2022 (ANIMAL, mouse): flux 103 +- 65 cells per s (same spread, 0.63), stalls in 1.5 % of
  observations, a stalled capillary vanishes from a motion-contrast map.
- Erythrocyte-mediated angiography (Chen VY 2024): no count of pauses.
- Read again (local copy): Ding 2025. A junction entered the analysis only when all three vessels showed at least one
  second of clear single-file flow: branches that carry plasma only are excluded by design, so the paper cannot give
  the share of segments with few or no cells. Flow share of a daughter 0.14 to 0.86.
- Read again (local copy): Ebrahimi 2024 (MODEL): haematocrit of capillary segments 0.14 to 0.31, none empty.
- Abstracts: Erdener 2019 (ANIMAL, mouse brain: 0.45 % of capillaries stalled at any instant), Flower 2008 (ANIMAL,
  monkey: erythrocyte ghosts pause up to 20 s), Basaran 2026 (ANIMAL, leukocyte stalls at bifurcations), Ganesan 2010 and
  Zhou Q 2021 (models; no share of depleted adult capillaries).
- Hypothesis after these: segments differ several-fold in red-cell flux (SD over mean 0.65 in people, 0.63 in the
  mouse), short cross-links between direct paths carry fewer cells, but wholly empty or stalled segments are about 2 %.
  Mechanism c can dim segments; it cannot remove many of them unless the noise floor is high (then c acts through a).

## 6. Question 5: density of the superficial slab at 0.5 to 1.5 mm (searches 24, 25, 28, 29, 36, 37)

- Read again (local copy): Pinhas 2014: 42.0 +- 4.2 mm-1 over 300 to 800 um from the centre (35 at 300 to 400 um, 46 at
  400 to 800 um), one superficial focus, deeper layers partly missed.
- Read again (local copy): An 2021 (donor retinas, parafovea): capillaries cut by a 3 x 3 grid on a field of 1.24 mm:
  41.4 / 47.1 / 38.8 (superficial / intermediate / deep), 127.6 together. The number of grid lines is not in the text.
  Ran: length per area = pi/2 x crossings / line length (`scripts/estimates.py`): 13.1 / 14.9 / 12.3 and 40.4 mm-1 with
  four lines, half with eight. The 40.4 agrees with Pinhas (42.0), which favours four lines.
- Device values of the superficial slab (verified notes and new): AngioVue 13.4 (Iafe 2016), 14.0 to 14.4 (Nesper 2019,
  read here), 15.5 (Garrity 2017); Cirrus 21.75 in one image and 19.48 in an average (Jung 2020), 22.4 (Khan 2020, read
  here), 22.5 (Durbin 2017); Spectralis 7.4 to 8.3 (Corvi 2020). Khan 2020: perfusion density over length = 17.7 um
  mean drawn width on Cirrus.
- Nerve fibre layer bed inside 1.5 mm. Ran the rule of Jia 2017 with the thicknesses of Najeeb 2022
  (`scripts/estimates.py`): device density of the bed 0 (temporal, 16.3 um), 4 % (nasal), 9 % (superior), 12 %
  (inferior) in the ring of 1 to 3 mm; 41 % at the outer nasal ring (46.8 um). Mase 2016: none within 0.9 mm of the fovea.
- No adaptive optics measurement of the superficial slab alone at 0.5 to 1.5 mm was found (searches 29 and 36).
- Hypothesis after these: the superficial slab of the parafovea holds about 13 to 15 mm-1 of capillaries (a third of
  about 40 mm-1), which is what AngioVue reports (13 to 16 mm-1). The rendered AngioVue slab (17.8 to 20.9 mm-1 with
  every capillary drawn) is above that; the bed of the nerve fibre layer cannot be the reason inside 1.5 mm.

## 7. Later readings

- Yu PK 2021 (ANIMAL, EX VIVO: pig eyes perfused with human red cells, twenty volumes averaged, against confocal of the
  same field): OCTA shows 60 % of the capillary crossings (1.58 against 0.95 per 100 um), 66 % of the length of tracked
  branches, 81.5 % of flat tracks and 47 % of tracks with a sharp dive; a track is lost at a branch point in 25 to 50 %;
  the lumen where it is lost is not smaller (7.4 against 7.0 um). Authors: the fractions may differ in man.
- Mo 2017, supplementary data table. Fetched the table (`dl/mo2017_s1table/`), ran `scripts/mo2017_table.py`
  (`notes/mo2017_table_summary.json`): means over 99 regions by number of frames. End points 213 / 177 / 154 / 139 / 129 /
  103 at 1 / 2 / 3 / 4 / 5 / 10 frames; mean segment length 15.9 to 30.7 um; skeleton density 22.6 / 24.3 / 24.8 / 25.0 /
  25.0 mm-1; intercapillary distance 34.5 to 36.1 um; signal-to-noise ratio 0.72 to 1.04. The pooled changes (-52 %,
  +93 %, +10.5 %) agree with the changes the paper prints (-51 %, +91 %, +10.6 %). Derived with a region of 0.35 mm2:
  26.8, 14.8 and 11.7 free ends per mm of skeleton at 1, 5 and 10 frames: one free end every 37 um of skeleton in a
  single frame, where the capillary rows are 35 um apart.
- Szpernal 2023, checked in the text: summed intercapillary area with the FAZ 2.895 mm2, without 2.623 mm2; the field
  is 2.38 mm square (5.66 mm2) at 48.91 % density, so its background is 2.894 mm2: every background pixel of a
  five-frame average after the dual threshold and smoothing lies in a counted cell (about 2200 cells of 1200 um2).
- Nelson 2020 (Cirrus, peripapillary, suspects and glaucoma): skeleton fraction 0.187 to 0.181 and 0.176 to 0.163
  after three frames; edge-to-edge intercapillary distance 22.46 to 25.11 um.
- Khan 2020 (Cirrus, 82 healthy eyes, five successive acquisitions): skeleton length of the parafoveal ring
  22.4 +- 1.4 mm-1, coefficient of variation between acquisitions 3.0 %.
- Arya 2018, Heisler 2017, Uji 2018, Jung 2020 (vein occlusion): abstracts. Kadomoto 2020: values in a figure.
- Wang RK 2016 (ANIMAL for the measured part): connectivity against the number of repeated B-scans.
- Abdolahi 2021 (PLEX Elite, 29 healthy): capillary skeleton +2.0 % under carbon dioxide, -3.9 % under oxygen. With
  Werkmeister 2015 (read again; total retinal flow 44.3 to 18.7 uL/min under oxygen): a fall of flow by 58 % removes 4 %
  of the skeleton of one acquisition. Different subjects.
- Nesper 2019 (AngioVue, 15 healthy): superficial skeleton 14.35 (dark), 14.01 (light), 13.81 mm-1 (flicker).
- Salas 2017 (page extract only; the publisher page shows a browser check and was left alone): commercial angiograms
  show closed loops that the adaptive optics image of one layer does not have, larger capillaries, no junctions.
- Bonnin 2024 (local copy): 'many capillaries are displayed with discontinuities' in conventional OCTA; no count.
- Searches 42 to 44: nothing on one acquisition against an average for Triton or Spectralis.

## 8. Hypotheses, what was run for each, what came out

All arithmetic is in `scripts/estimates.py` (output `notes/estimates.json`); the numbers it starts from are in
`claims.json` with their sources.

- H-a (speckle, noise and display alone). Looked for: one frame against an average on the same eyes. Came out: on
  AngioVue one frame has twice the free ends and half the segment length of a ten-frame average at 90 % of its skeleton
  length, with the same row spacing and the same mean intercapillary area; frame-to-frame variation at capillary pixels
  33 % against 16 % in large vessels; on Cirrus and PLEX Elite a single frame even has MORE skeleton than the average
  (noise counted as vessel). After five frames, a threshold and smoothing, all the background of a real AngioVue image
  is in small cells. Supported, and it is the only mechanism with direct numbers.
- H-b (red cells in time). Looked for: any measurement that separates gaps between cells from speckle. Came out: none.
  Own estimate (not a published number; gap between cells taken as normal with mean 11 um and SD 7.9 um, speed 1.3 mm/s,
  interscan time 5 ms): on average 0.4 to 0.5 cells in a beam of 8.6 um and 0.7 to 0.85 in one of 15 um; 22 % (8 %) of
  capillary positions have no cell in the beam at one instant, 8 % (2 %) in neither B-scan of a pair. Plausible, of the
  right size for pixel-wide gaps, untested. An averaging study cannot tell it from H-a.
- H-c (segments of low red-cell flux). Looked for: share of segments without cells; change of the visible skeleton with
  flow. Came out: 2 % of traced tubes without cells (Ding 2026), stalls under 2 % (animals), 0.06 mm/mm2 of structural
  capillaries without flow after averaging (Gao 2025), -4 % skeleton when flow falls by more than half, under 1 % more
  flow pixels for a doubled interscan time (0.413 to 0.416); but a spread of flux of 0.65 between segments, plasma-gap cross-links (Tam
  2011), tracks lost at branch points (pig) and a capillary-size channel whose signal above background changes 4- to
  5-fold between haematocrit 32 and 45 % (phantom). So: few segments are dark, many are dimmer and break more easily.
- H-d (geometry). Came out: diving vessels 3.4 times dimmer (rat), 47 % of the length of tracks with a sharp dive
  visible against 81.5 % of flat ones (pig), 40.5 % of deep vessels shown in the superficial slab (people), about 20
  arteriolar and venular connections per mm2 against about 30 free ends per mm2 of the tracings. No human count of
  capillary connectors or of their visibility.
- H-e (resolution and sampling). Came out: close pairs drawn as one, loops as branchings, missed capillaries not thinner
  (Kaizu 2017, Mo 2016, Salas 2017); skeleton density differs between devices with resolution (Arya 2018); mean drawn
  width 17.7 um on Cirrus. Supported; it removes small cells and joins vessels, it does not open cells.
- H-f (the network holds too much). Came out: see section 6. Supported for the nerve fibre layer bed at 2 mm nasal (34
  against 21 from histology, 10 to 25 mm-1 in vivo) and, more weakly, for the superficial slab (13 to 16 mm-1 published
  for AngioVue against 17.8 to 20.9 rendered); but length is not what separates one frame from an average.
- H-g (own): the two measures named in the task depend on processing as much as on the network. Automatic skeletons of
  single AngioVue frames end freely 27 times per mm, of averaged frames 10 to 25 times per mm, the hand tracings 1.46
  times per mm: a tracer bridges most breaks. The share of background in closed cells goes from near 0 (single export) to
  all of it (five frames, threshold, smoothing).
- H-h (own): superposition of layers adds apparent loops to a commercial slab (Salas 2017), and a single network of
  histology has loops of 4000 to 7000 um2 (Chan 2012); so closed cells are not wrong in themselves, their survival in
  one frame is.

## 9. Access

- Refused (HTTP 403) and not retried: Tan 2015 (IOVS site), Uji 2017 (Ophthalmology site), Uji 2018 (Wiley).
- No full-text file for some Biomedical Optics Express articles (Yang 2017, Hwang 2023, Salas 2017, Mino 2023, Song 2019,
  Guevara-Torres 2016): read as page extracts of the PMC page through the fetch tool where that worked, otherwise
  abstract only. A direct download of the PMC page and the publisher page of Salas 2017 show a browser check; neither
  was worked around.
- An 2018 (Exp Eye Res) is not in PubMed Central: abstract only, as in the verified notes.
- Europe PMC answers slowly through the proxy; four identifiers came back empty by time-out and were read from PubMed.

## 10. Deliverables

- `scripts/build.py` builds `sources.json` (every source opened here, and separately marked the sources of the verified
  notes that are cited without having been opened again) and `claims.json` from `notes/sources.jsonl`,
  `notes/sources_add.jsonl`, `notes/sources_held.jsonl` and `notes/claims.jsonl`, and refuses a claim whose source is not
  listed. `scripts/estimates.py` recomputes every number marked as derived.

## 11. State of the written account at the end

- The file-writing tool refused a file named for the written account (its message: subagents return findings as
  text). `report.md` had by then been put together once by `scripts/assemble.py` from `notes/body.md` and `sources.json`.
  A later permission check denied a command that would have rebuilt it. It was not rebuilt and not touched again;
  whether it should exist is for the person who runs the workflow to decide.
- Three corrections made after it was put together are in `claims.json` and `sources.json` and NOT in `report.md`:
  (1) halving the light removes 3 to 6 % of the skeleton fraction (6 % on Cirrus, 3 % on PLEX Elite), where the file
  says 4 to 6 %; (2) the unit of the Spectralis length density (8.30 and 7.38) is not stated in its source; (3) where
  the file says "a factor of 2.7 between devices", read: Cirrus gives 1.3 to 1.7 times the AngioVue value on the same
  kind of eye (2.7 would hold only if the Spectralis numbers were in mm-1).
- The log entry of section 4 on Lee JJ 2022 ("4 to 6 %") is superseded by correction (1).
