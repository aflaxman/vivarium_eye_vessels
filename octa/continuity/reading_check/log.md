# Running log of the re-reading (3 December 2026)

One entry per step: what was looked for, what was run, what came out. Texts fetched for this check are in `dl/`
(one directory per article, fetched again from PubMed Central, not copied from the colleague's folder), scripts in
`scripts/`, extracts in `notes/`. Bibliographic data and abstracts: PubMed.

## 0. Start

- Read the colleague's `report.md` (523 lines), `claims.json` (78 rows, 13 derived), `sources.json` (95 sources), `log.md`.
- Working hypothesis of the check (H0): every number in `claims.json` is in its source with the meaning, unit,
  population, device and region the row gives. To be tested row by row for the rows a model would be fitted to or a
  decision would rest on.
- `scripts/get.py`: fetches the JATS full text of an open article by its PMC identifier and writes a text rendering
  that keeps table cells apart. Europe PMC answered at about 35 s per article through the proxy; NCBI efetch answers in
  under a second, so it was put first. 54 of 64 identifiers came as full text; ten are not served as XML by their
  publishers (Yang 2017, Su 2016, Hwang 2023, Pinhas 2014, Tam 2010, Durbin 2017, Gu 2018, Salas 2017, Erdener 2019,
  Wang J 2017): to be read through the PubMed full-text tool or the PMC page.
- Abstracts read from PubMed for the sources without an open full text: Uji 2017, Uji 2018, Arya 2018, Heisler 2017,
  An 2018, Iafe 2016, Garrity 2017, Mase 2016, Popovic 2011, Chan 2012, Mammo 2015, Spaide 2015, Flower 2008, Tan 2015,
  Jung 2020 (vein occlusion).

## 1. Steps

- Schmidt 2019 (PMC6340247), Q1-01, Q1-02. Looked for: -32 %, +14 %, the meaning of "length", who the subjects are,
  what "one frame" is. Came out: confirmed (19 subjects without known retinal disease, AngioVue 3x3, slab 3 um above
  ILM to 16 um below IPL; end points -32 % at five and -37 % at ten; "average vessel length" of AnalyzeSkeleton +14 %
  and +17 %; average PICA unaffected). Not in the row: in the first study the "one frame" is the best of ten by mean
  gradient; the second study (frames in order of acquisition) gives the same 32 %. The binarisation before the
  skeleton is not described, so only the relative change can be used. "A frame" is a merged X-fast/Y-fast volume.
- Mo 2017 (PMC5222511), Q1-03 to Q1-07. Text confirms -51.2 %, +91.0 %, +10.6 %, ICD +4.5 % (n.s.), SNR +44.4 %,
  22 healthy, 50 um slab, five ROIs of 60x60 px 1 deg from the disc margin. Table 1 gives five-frame changes too
  (end points -35.0 to -41.1 %, segment length +42 to +66 %). The single frame is the "reference image", chosen as the
  best of ten. Skeleton: ROI resized x6 bicubic, contrast stretch, adaptive threshold over 50x50 px, skeleton;
  end points by bwmorph, so skeleton ends at the ROI border count as end points. Absolute values are only in the
  S1 table: to be recomputed from my own download.
- Jung 2020 DR (PMC7609623), Q1-08. Table 2 confirms 19.48 (0.83) averaged against 21.75 (1.21) single for the SRL
  inner ring of 28 control eyes, 18.22 against 20.66 whole, DRL inner ring 20.59 against 21.88, PD 0.36 against 0.40.
  Cirrus 5000, 3x3 mm, 245x245, four repeats, OMAG. Not in the row: the single image is the one with the highest
  signal strength of five; the averaged image is an 819x819 px registered stack re-processed by the Zeiss algorithm
  v10, so the lower length after averaging is the device algorithm applied to a blurred, re-imported picture; "noise
  counted as vessel" is the authors' reading, not a measured share.
- Yu 2023 (PMC10169832), Q1-16. Confirmed: ten healthy subjects, AngioVue 2018.1, 20 merged volumes, FULL retinal slab
  exported raw; CoV per pixel over frames after x2 upscaling and rigid + non-linear registration; vessel-segment mean;
  medians 32.1 to 34.8 % in the five capillary categories (IQR 9 to 12), 15 to 16 % in major arterioles and venules.
  One pairwise difference between capillary categories is "only just significant" (venule-net against FAZ-net,
  p = 0.05). The 29 % of Q1-17 is right as arithmetic; its premise is untested (misregistration and partial volume act
  more on a line two pixels wide than on the middle of a wide vessel).
- Khan 2020 (PMC7148293), Q1-20, Q5-07. Confirmed: 82 eyes of 82 healthy subjects, Cirrus 3x3, five successive scans;
  vessel density of the 1 to 3 mm annulus 22.4 mm-1 with CoV 3.0 % (3 mm circle 21.3, CoV 3.1 %), ICC 0.859 and 0.867
  (0.879 and 0.888 are the ICC of perfusion density); perfusion density of the annulus 39.6 %. "Within 2 mm-1": the
  paper gives 1.9 (nasal) to 2.7 mm-1 (superior) discrepancy of the first measurement by sector.
- Szpernal 2023 (PMC10405864), Q1-21, Q1-22. Numbers confirmed (94 healthy aged 11.6 to 66; five registered volumes
  averaged; full slab ILM to 9 um below OPL; field 2380 um square; density 48.91 +- 2.01 %; mean PICA without FAZ
  0.0012 +- 0.0001 mm2, PICA SD 0.0016; summed 2.623 without and 2.895 with FAZ). But: (1) the binary picture is not a
  threshold of the image; it is a skeleton (adaptive threshold with a 15-px window on the x6 image, median filter,
  spur removal) DILATED with a disk of radius 5 px, plus a mask of large vessels; (2) PICA are all connected
  background components from regionprops (those under 51 px2 left out), so "summed PICA with FAZ = whole background"
  is an identity of the method, not a finding; what carries information is the number of regions (about 2200) and
  their mean; (3) the slab is the full retina, where the superposition of three plexuses closes cells.
- Kraker 2020 (PMC7545061), Q1-23, Q1-24: now read in full. Confirmed: 15 eyes without ocular pathology, AngioVue,
  slab 3 um above ILM to 16 um below IPL, five best of ten frames averaged; 1872 +- 276 end points, average PICA
  2003 +- 248 um2, total PICA 3.78 +- 0.44 mm2, density 49.0 % at 3 mm. From total PICA, FAZ and density the analysed
  area is (3.78 + 0.316) / 0.51 = 8.0 mm2, so 233 end points per mm2 and about 1890 regions (235 per mm2): in a
  five-frame average of the SUPERFICIAL slab the background is also in cells of 2000 um2 after this binarisation.
- Mo 2016 (PMC4968918), Q2-01, Q2-02. Numbers confirmed. Not in the row: the densities are pooled over 4 healthy and
  11 vasculopathic eyes; both skeletons were made semi-automatically with "manual cleanup by an expert reader"; the
  OCTA image is the superficial and deep slabs superimposed. So "one acquisition holds the full length" holds for a
  skeleton an expert has cleaned, in a mixed group.
- Kaizu 2017 (PMC5580501), Q2-03, Q2-04. Confirmed 10.2 +- 2.8 against 10.1 +- 2.4 um (n = 15 each, P = 0.95), median
  score +2.5, 40.5 %. Not in the row: the OCTA scan is 216x216 A-scans (13.9 um per pixel, stated beam width 22 um),
  coarser than the 304x304 exports used here; 40.5 % is of three "deep" vessels chosen per image (about 42 vessels),
  and "deep" on AO-SLO means seen with the focus on the photoreceptors and not with the focus on the nerve fibre
  layer, where the paper says part of the inner plexus "could not be imaged well".
- Yu PK 2021 (PMC7817878), Q2-05 to Q2-08. All numbers confirmed in Tables 2, 5A, 5B, 6 and the text (intercepts per
  100 um 1.58 against 0.95 over 35 layer images; 669.2 against 439.6 um; 5.5 against 2.6 branch points; 81.5 / 47.4 /
  59.7 % of length; 25.0 / 36.84 / 50.0 % of tracks lost at a branch point; 7.01 against 7.40 um, P = 0.168). Twenty
  volumes averaged voxel-wise, spot 13 um, haematocrit about 40 %. Not in the rows: the abstract of the same paper
  states "an underrepresentation of retinal microvessels smaller than 10 um"; the 7.4 against 7.0 um compares the two
  ends of tracks that are all capillaries, so it says that calibre does not decide WITHIN capillaries, not that
  calibre is irrelevant. Layer projections of the OCTA carry projection tails of the vessels above.
- Gao 2025 (PMC11993128), Q2-12, Q2-13. Confirmed: 43 healthy controls (45.9 +- 17.5 y), Solix 3x3 mm 400x400, six
  merged volumes averaged, deep plexus slab, annulus 0.6 to 1.5 mm from the fovea; 1.79 +- 1.42 segments, 0.35 +- 0.40 mm;
  annulus 5.94 mm2, 0.059 mm per mm2. Not in the rows: structure and flow images both pass a deep-learning denoiser
  trained on angiograms, and only capillaries that the structural image shows can be counted: a lower bound.
- Zhu 2020 (PMC7737355), Q2-15. Confirmed: three rats, 1300 nm, complex subtraction; "signal from RBCs in 80 to 90 deg
  vessels is 3.4 +- 0.6 (mean +- SD) times that of 20 to 30 deg connecting vessels". The paper names haematocrit
  differences and sporadic flow as possible contributors and cites an earlier study of the group that put differences
  of enhancement between microvessel populations down to haematocrit: to look up (section 3).
- Yang 2017 (PMC5330570) and Su 2016 (PMC4995373), Q3-01, Q3-02. No XML from PMC; read as page extracts of the PMC
  pages with verbatim quotes asked for. Yang: 8 um x 17 um channel, about 1 mm/s, "from 0.05 to ~0.11 while the HCT
  changes from 32% to 45%"; 0.281 / 0.293 / 0.298 are FITTED saturation values (Table 1), not measured plateaus;
  effective haematocrit 6.73 to 9.46 %; lateral resolution 14.6 um; no static value in this paper. Su: blood at rest
  0.036 +- 0.0045, paper 0.030 +- 0.0047; saturation speed 5.83 +- 1.33 mm/s (7.92 for the 8 um channel); "the focal
  beam diameter (1/e2) was found to be 14.6 um, and the FWHM diameter was 8.6 um". So the 8.6 um of the chain and the
  14.6 um "lateral resolution" are one and the same beam (FWHM and 1/e2 diameter); the report's question is answered.
  The factor of 4 to 5 of Q3-02 is right as arithmetic and very uncertain: it is a difference of two numbers of two
  experiments, one of them read as "0.05"; with a background of 0.02 it is 3, with 0.04 it is 7.
- Mo 2017, S1 table. Downloaded again from the publisher (s002, 105,372 bytes), summarised with my own reader
  (`scripts/mo2017_s1.py`): 22 subjects, 99 ROIs; end points 213.0 / 176.8 / 154.2 / 139.2 / 129.4 / 102.6 at 1 / 2 / 3 /
  4 / 5 / 10 frames; segment 15.9 / 18.5 / 20.9 / 24.9 / 30.7 um at 1 / 2 / 3 / 5 / 10; density 22.63 / 24.34 / 24.80 /
  24.98 / 25.01 mm-1; ICD 34.5 and 36.1 um; SNR 0.722 / 0.974 / 1.038. Agrees with the colleague's table to the last
  digit. Derived per mm of skeleton with a ROI of 0.3506 mm2: 26.8 / 14.8 / 11.7: confirmed as arithmetic. New caveat
  (my own estimate): with rows 35 um apart a ROI 592 um wide is crossed by about 17 capillaries, whose 34 ends at the
  ROI border are counted as end points; without them 22.6 and 7.9 interior free ends per mm at 1 and 10 frames.
- Hwang 2023 (PMC10278638), Q1-19, Q3-03. No XML; two page extracts. "the average alpha0 SCP + ICP is ~2 ms-1"; ratio
  deep / (superficial + intermediate) about 0.7; ">99% saturated in the SCP + ICP" is an illustration for a 3 ms
  fundamental interval. CORRECTION to Q1-19: 0.194 and 0.164 are the MEAN and MEDIAN coefficient of variation of the
  superficial + intermediate segments, 0.160 and 0.154 mean and median of the deep ones, over FOUR repeated volumes of
  ONE healthy subject (more than 100 traced segments per plexus), not "superficial and intermediate" against "deep"
  between two acquisitions.
- Kaizu 2022 (PMC9560536), Q3-04. Table confirmed (healthy n = 9 eyes: 0.413 / 0.415 / 0.416 and 0.420 / 0.422 /
  0.422). Not in the row: the methods give the evaluation area as a 1.5 mm circle without the FAZ (the table title
  says whole 3x3 mm); binarisation in ImageJ, rule not given; the superficial slab is written as ILM to 50 um below
  the IPL; the healthy example is 76 years old.
- Ishikura 2023 (PMC10501611), Q3-05. Confirmed: 14 healthy eyes, OCT-A1 4x4 mm (464x464), 7.6 / 12.0 / 20.6 ms, ten
  averaged, slab ILM to IS/OS; new capillaries in 10 (71 %) and 11 (78 %) eyes; FAZ 0.334 / 0.320 / 0.319 mm2.
- Abdolahi 2021 (PMC8340668), Q3-06; Werkmeister 2015 (PMC4621499), Q3-07. Numbers confirmed. CORRECTION to the
  cross-study reading: Abdolahi imaged "1 minute after starting to breathe 100% O2" (full-thickness slab; binarisation
  by global threshold, Hessian filter and adaptive threshold), Werkmeister measured flow "15 minutes after the start
  of inhalation". The fall of flow at the time of the angiograms is not known and may be far below 58 %; "-4 % of the
  skeleton for a fall of flow by more than half" does not follow.
- Nesper 2019 (PMC6383834), Q3-08: confirmed (15 healthy, AngioVue 3x3 with three-plexus segmentation, parafoveal SCP
  VLD 14.35 +- 0.11 / 14.01 +- 0.16 / 13.81 +- 0.17 mm-1, mean +- SE). Area density rose (49.04 to 50.31 %) while the
  skeleton fell: the authors read dilation of large superficial vessels.
- Lee JJ 2022 (PMC8933462), Q3-09: numbers confirmed; scans are 6x6 mm (not said in the row); filters are optical
  density 0.3 and 0.6 in single pass, so the detected signal falls to a quarter and a sixteenth; binarisation with
  Hessian, Huang and median local thresholds.
- Zhang J 2020 (PMC7422875), Q3-10: confirmed (22 healthy eyes, 3x3 mm; Cirrus parafoveal device density 88.3 % of
  baseline at single-pass optical density 0.38, rs -0.539; Triton rs -0.143).
- Chen VY 2024 (PMC11421673), Q3-12: confirmed; the four values are those of the healthy control subjects of Table 2
  (164, 54, 84 and 26 tracked cells); the range 0.46 to 4.50 is over all human subjects.
- Ding 2026 (PMC13743823), Q4-01 to Q4-03. Confirmed 9.46 and SD 6.14 pL/s, 147.5 +- 109.4 ms (84 capillaries), five
  healthy adults, 238 of 439 segments. Not in the rows: the selection "favored segments with slower and less crowded
  RBC flow" and left out fast and clustered segments, so the high end is cut as well as the low one. CORRECTION to
  Q4-02: the paper gives no share; eight tubes "were successfully mapped" within 2.5 deg and are "only a small subset
  of these structures"; 8 / 439 is the colleague's own ratio of two counts of different things, a lower bound.
- Ding 2025 (PMC12663880), Q4-04: confirmed (60 junctions of six healthy adults; branch flow share 0.14 to 0.86, cell
  share 0.06 to 0.96; asymmetry of red-cell flow 3.53 +- 3.18, up to 14.29, in the 32 diverging junctions, 2.69 +- 1.85
  in the 28 converging ones; cell density 55.9 and 57.5 per mm; spacing 20.5 +- 8.6 and 19.5 +- 6.9 um).
- Tam 2011 (PMC3072121), Q4-05: confirmed (one subject, 21 segments, six leukocyte-preferred paths, plasma gaps
  1.73 +- 0.28 against 1.30 +- 0.55 mm/s, two plasma-gap capillaries "with occasional changes in flow direction").
- Dholakia 2022 (PMC8842443), Q4-06: confirmed (102.77 +- 65.12 cells/s, 0 to 410, nine stalls in 589 segment
  observations = 1.52 %, capillaries of the deep layer of anaesthetised mice).
- An 2021 (PMC7873504), Q5-03, Q5-04: numbers confirmed; control donors 75.8 +- 10.3 years; the text says only "a 3 x 3
  grid"; the figure of the grid is in a supplement (publisher's site answers 403, not retried). The 13.1 mm-1 stays an
  assumption.
- An 2020 (PMC7443114) and Cabral 2022 (PMC9172017), Q5-12: 150 inflow and 150 outflow pathways, 11 per mm2 each;
  9 +- 3 and 10 +- 3 per mm2. These are traced pathways, not vessels that leave the slab.
- Lavia 2020 (PMC6992636) and Campbell 2017 (PMC5301488), Q5-11. CORRECTION: the superficial share of thresholded area
  at 1 mm is 48 % temporal, 44 % nasal, 35 % superior, 40 % inferior (Lavia) and 44 % (Campbell); the report quotes
  the temporal sector only. Large vessels are masked in both, so they are not the reason for the excess over 32 %.
- Jia 2017 (PMC5637456) and Najeeb 2022 (PMC9672761), Q5-08, Q5-09: threshold 17.9 um, half maximum 42 % at 48 um,
  ceiling 84 %; the rule 0.84 (1 - 0.81^k) reproduces 42 % at 48 um; thicknesses 16.31 / 20.14 / 22.63 / 24.43 / 46.82
  um; derived densities recomputed (0, 4.2, 8.8, 11.9, 41.3 %).
- Chan 2012: the publisher's site answers 403 (not retried); read from the authors' accepted manuscript kept by the
  earlier research (`research/dl/chan2012`): 17.37 / 22.32 / 19.56 / 17.95 %, loops 4940 / 3954 / 5424 / 6867 um2,
  diameter 8.30 um; "percentage of the sample area occupied by capillary lumens". Confirmed.
- Pinhas 2014, Tam 2010, Durbin 2017, Salas 2017 (PMC pages, extracts with quotes): confirmed (42.0 +- 4.2 mm-1 and
  five of 16 healthy eyes; 30.3 to 34.0 mm-1 within 0.15 deg of the FAZ edge; 22.5 +- 0.7 mm-1 in 50 healthy eyes aged
  64; "different closed loops can be observed that are not present in the AO-OCTA image", AngioPlex, healthy).
- Corvi 2020, Lim 2018, Istvan 2026, Yu JJ 2019, Nelson 2020, Kawai 2021, Yuan 2024, Wang RK 2016, Kadomoto 2020,
  Balaratnasingam 2018, Bonnin 2024, Raghavendra 2026, Neriyanuri 2023, Bedggood 2024, Ebrahimi 2024, Jia 2012,
  Rabiolo 2018, Gao 2016, Jung 2020 (vein occlusion): each number of the rows found in the text or table. Not found
  in the text: the example decay rates 0.88 and 1.99 per ms (Hwang 2025). Not opened: Wang J 2017, Gu 2018.
- Derived numbers recomputed by hand: Q1-06, Q1-17, Q1-22, Q1-24, Q2-10, Q2-13, Q3-02, Q4-03, Q5-04, Q5-07, Q5-09,
  Q5-11, Q5-12, and the report's own estimate for mechanism b (22 % and 8 % of positions without a cell in the beam at
  one instant, 8 % and 2 % in neither B-scan of a pair): all right as arithmetic.

## 2. Result of the check of H0

- 78 rows: 62 confirmed, 16 corrected, none wrong in a way that reverses a sign. No number was found that an abstract
  gives and a full text contradicts. Corrections are of meaning (what was measured, where, in whom, by which rule)
  more than of digits: Q1-06, Q1-08, Q1-13, Q1-19, Q1-20, Q1-21, Q1-24, Q2-01, Q2-04, Q2-08, Q3-04, Q3-06, Q3-07, Q3-09,
  Q4-02, Q5-11.
- Healthy numbers from mixed or unusual groups: Mo 2016 (4 healthy, 11 diseased; the row says so), An 2021 and
  Balaratnasingam 2018 (donors of 70 to 76 years), Durbin 2017 (64 years), Szpernal 2023 (from 11 years), Chen VY 2024
  (range over subjects with and without glaucoma).

## 3. Search for what is missing (about an hour, PubMed)

- H1: a comparison of one acquisition with an average exists for Triton or Spectralis. Four queries; nothing found.
  Found instead: Munk 2017 (four devices on 19 healthy eyes, graded continuity of small vessels and number of
  bifurcations that can be followed: AngioVue 2.5, Cirrus 2, Triton 1.3, Spectralis prototype 0.5).
- H2: the numbers of Uji 2017 are quoted somewhere open. Searched the 54 fetched texts for "Uji": descriptions only.
- H3: a measurement tells gaps between red cells from speckle. Not in people. In animals plasma tracers show what a
  red-cell angiogram lacks: Si 2018 (41 % more microvasculature in healthy mouse skin; abstract), Pan 2014 (Doppler
  OCT, fill factor 17.6 to 58.2 %), Bernucci 2018 (rat retina, "more homogenous signal", no numbers), Tang 2019.
- H4: there is a published measure of open ground that does not need closed cells. Found: Chen 2021, geometric
  perfusion deficits, AngioVue single acquisitions of 15 normal eyes: 3.8 +- 1.1 % of the parafoveal ring of the
  superficial slab lies more than 30 um from a vessel skeleton; the paper's first figure shows one discontinuity
  merging two intercapillary areas.
- H5: the share of segments present in one acquisition and absent in the next is published for healthy eyes. One
  query; device totals only. Not found.
- The queries are listed in `claims_checked.json` under "searches".

## 4. Deliverables

- `claims_checked.json`, built by `python -I -B scripts/build_checked.py` from the colleague's `claims.json` and
  `scripts/verdicts.py` (refuses a row without verdict and a correction without "was" and "is"): the 78 rows with
  verdict, what the source says and how it was read; the statements of the report that change; the conclusions that
  change; what the search added; what could not be checked; the queries.
- No `report.md` here. The instructions under which this agent runs say that it must not write report files in
  Markdown and has to return its findings in the answer of the step; the colleague's log records that the same rule
  stopped the writing tool there. The file was therefore not written, by the tool or by a script. The account is in
  `claims_checked.json` and in the structured answer. Whether a Markdown copy should exist is for the person who runs
  the workflow to decide.
