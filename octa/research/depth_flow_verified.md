# Verification of depth_flow.md (depth of the vessels, connections between the plexuses, blood flow)

Status: complete (independent check of 2026-12-02). Checked report: depth_flow.md of the same directory.

How this check was done
- Every claim below was compared with the source opened again in this session, not with the report's notes. "Raw" means the
  JATS full text from Europe PMC, the article page of PubMed Central read as text, or a PDF read with pdftotext (one page also
  as an image). "Abstract" means the PubMed or Europe PMC record only. Nothing is taken from memory.
- According to PubMed: the records, abstracts and PubMed Central texts used here were retrieved through PubMed and Europe
  PMC; every source that this check adds is given with its DOI link in section (c) and in depth_flow.sources.json.
- [Derived] marks arithmetic of mine on printed numbers. A = anatomical quantity, D = device quantity.
- Working files (fetched texts, scripts, notes): work_verify_depth_flow/ in the same directory.

## 0. Verdict in brief

36 claims were checked against their sources (the 30 that set parameters or targets, and 6 more that the design leans on).
- 24 are confirmed as printed (value, unit, spread, n, population, method, place).
- 12 are corrected: 5 in a number or its meaning for the model, 7 in attribution, population or the conclusion drawn.
- The transcription of the report is reliable: every table that the researcher had read through the page summariser
  (Najeeb Table 2, Gu Tables 3-4, Neriyanuri Table 1, Tomita Table 2, Wang 2011, Luo 2017) is identical on the page.
  The errors are in what the numbers were taken to mean, in two derived numbers, and in sources that were missed.
- Full text could not be opened for Riva 1985, Garhofer 2012, Kumagai 2014, Iwasaki & Inomata 1986 and Yu 2010 (the
  journal's site answers a direct request with a script shell and the fetch tool with HTTP 403; PubMed Central and
  Europe PMC hold no full text), and was not looked for beyond PubMed Central for Singer 2016, Sines 2008, Glucksberg &
  Dunn 1993, Xu 2019, Bonnin 2015 and Garrity 2017. For all of these the abstracts agree with the report. Arend 2002,
  Chan 2012 and Tan 2012, which the report had as abstracts, were read in full.

The corrections that change the design
1. Deep-plexus collecting venules: 9.1 per mm2 (spacing 0.33 mm) is one reading of the histology; the in vivo tracing
   gives about 3.5 per mm2 (spacing about 0.55 mm). Use a range of 3-9 per mm2 and measure it on real DCP slabs.
2. Artery on top at a crossing: 82% holds for the first crossing from the disc; over the whole fundus it is about 70%
   (temporal 74%, nasal 60%; 54-62% in the largest case-control study).
3. "Capillary lumen 4.3-5.8 um in vivo" is the width of the red-cell column, and "haematocrit 0.41" is the fraction of
   capillary LENGTH occupied by cells. With the in vivo viscosity law and the measured speed, a 4.3-5 um lumen needs
   17-47 mmHg for a single capillary segment, as much as or more than the whole retinal pressure head: the three
   recommendations cannot be combined. Use an anatomical lumen of about 7-8 um (histology 6.9-8.3 um) for hydraulics, or calibrate
   resistance to flow, and a volume haematocrit of about 0.25-0.3.
4. The red-cell partition law HAS been tested in human retinal capillaries (Ding 2025): the rat law fits worse than a
   refit, logit FQ_r = 0.088 (D1^2/D2^2 - 1)/(D1^2/D2^2 + 1) + 1.47 logit FQ_b, with no plasma-only threshold observed.
5. OCTA saturation: the phantom paper itself says that clinical angiograms do not look saturated at the capillary
   level. Human in vivo data give a usable law instead: signal = beta (1 - exp(-alpha tau)), alpha about 2 per ms in
   SVP+ICP capillaries, 0.7 of that in the DCP; above 99% of saturation at 3 ms for the average capillary, but a
   capillary ten times slower still gives about half the signal. About 2% of capillary-like tubes near the FAZ carry no
   red cells at all.
6. Nerve-fibre-layer plexus: "one, two, three stacked capillaries at 40, 80, 120 um" is what a 15 um beam sees; with
   the paper's own resolution-corrected density it is one per about 68 um [Derived].
7. Total retinal blood flow: 33-49 uL/min over 12 studies; the largest sample (266 eyes) gives 49.3 +- 10.1. The
   nasal arterial flow of Doblhoff-Dier is 12.5, not 15.2 uL/min (misprint in the paper's table).
8. The linear fall of the peripapillary NFL (33-54 um per mm) holds only from about 1.7 to 2.5 mm from the disc centre;
   extended, it reaches zero at 3.2-5.5 mm, against an NFL above 48 um at 5-5.5 mm along the arcades.

## (a) The report's table of targets, corrected

Columns "On the simulated graph" and "On a simulated image" of the report stay as they are unless the last column says
otherwise. checked: confirmed / corrected / not accessible (full text; abstract agrees) / not checked.

| # | Quantity | Value after checking | Spread | n | Where, method | Source, place | checked | What changed, or what to keep in mind |
|---|---|---|---|---|---|---|---|---|
| 1 | Inner retina thickness at the FAZ margin, ILM to ONL/OPL border (A) | 68 um horizontal, 66 um vertical | SD 9 | 32 subjects (22-61 y) | FAZ margin; AOSLO map + Spectralis, manual tracing | Chui 2014, Table | confirmed | The depth of the ring inside this thickness is an assumption of the authors ("located at the middle"), not a measurement |
| 2 | FAZ size (A) | area 0.32 mm2; effective diameter 614 um; horizontal 607, vertical 574 um | SD 0.16 (0.02-0.63); 184; 217; 155 | 32 | AOSLO | Chui 2014, Table | confirmed | Chui 2012 (0.33 +- 0.19; 622 +- 203) and Dubis 2012 (0.43 +- 0.25; 0.66 +- 0.22 mm) also confirmed |
| 3 | Foveal pit depth, diameter, slope (A) | 116-122 um; 1.85-1.97 mm; 11.9-12.5 deg | SD 20-29 um; 0.16-0.23 mm; 2.3-3.2 deg; ranges 48-156 um, 1.12-2.51 mm, 5.1-21.0 deg | 39; 90; 42 | Stratus / Cirrus, difference of Gaussians | Dubis 2009 Table 1; Wagner-Schuman 2011; Dubis 2012 Table 1 | confirmed | - |
| 4 | Pit shape parameters (A) | mu 1.28, sigma 0.471, gamma 1.69, alpha 0.0586 (r in mm, M in mm) | SD 0.290, 0.0649, 0.243, 0.0452 | 5184 fits, 432 scans, 230 subjects (43.7 +- 13.6 y) | 12 directions to 2 mm, Spectralis | Scheibe 2014, Eq. 2 and Table 1 | confirmed | Rim radius 0.99 mm and rim height 121 um re-derived. alpha has an SD of 77% of its mean: it carries the nasal-temporal asymmetry |
| 5 | FAZ against pit (A) | rho2 = 0.46 (FAZ area, pit volume); r = -0.8 (central thickness, FAZ diameter) | - | 42; 32 | - | Dubis 2012; Chui 2014 | confirmed | - |
| 6 | Layer thickness by ETDRS sector (A) | table A1 of the report, every value | SD 1-10 um | 50 eyes under 30 y (308 eyes, 159 subjects) | Spectralis automated segmentation, sectors by diameter 1 / 3 / 6 mm | Najeeb 2022, Table 2 | confirmed | All 63 values and the derived boundary depths re-computed. The "Centre" row is not anatomy: the segmentation never returns zero thickness at the foveal centre. Indian eyes; in a Spanish set (Nieves-Moreno, 18-33 y) the total is 1-4% thicker in the rings and 12% thicker in the centre (277 against 247 um) |
| 7 | Capillaries at the FAZ rim are one layer; depth range at 1.25 deg (A) | capillary-free to about 1 deg; depth range 24-37 um at 1.25 deg | across 3 subjects | 3 subjects with a FAZ (of 7; three chosen for having none) | AO-OCT, 3 um | Wang 2011, Results and Discussion | confirmed | The 24-37 um IS the "30-40 um jump": ganglion-layer capillaries are already present at 1.25 deg. The single layer spans only about 0.25 deg (70 um) outside the rim. Tie it to distance from the rim, not to 0.36 mm. Three of the four FAZ subjects were myopes of -3 to -4.5 D |
| 8 | Depth of the SVP flow peak (D) | 67 um below the ILM | mean of 10 eyes | 10 (31.8 +- 3.4 y) | 1 mm temporal; PLEX Elite, 6 um depth planes, 0.3 x 0.3 mm | Lavia 2020, Fig. 5 legend | confirmed | Depths are quantised in 6 um (67, 91, 109, 115, 121, 157 are all 6k + 1): +- 3 um at best |
| 9 | SVP-ICP peak separation (D) | 48 um at 1 mm; 36 um at 7 mm | - | 10 | temporal | Lavia 2020, Fig. 5 legend and Results | confirmed | - |
| 10 | ICP-DCP peak separation (D) | 42 um at 1 mm; 30 at 6 mm; 24 at 7 mm; 18 at 8 mm; "roughly 25 um" at 22.5 deg | - | 10; 22 | temporal; PLEX Elite; Spectralis OCT2 | Lavia 2020; Hirano 2018 Discussion | confirmed | The report's 48 um at 2 mm and 30 um at 4 mm rest on reading "109 to 91" and "157 to 121" as running from 2 to 4 mm: an inference, as the report says |
| 11 | SVP-DCP separation (D) | "about 100 um" at 1 mm; 70 at 5 mm; about 50 (to 55) at 8-11 mm | - | 10 | temporal | Lavia 2020, Fig. 6B legend | confirmed | The paper is not consistent with itself: 48 + 42 = 90 um at 1 mm against "about 100". Allow 10 um |
| 12 | Share of eyes with three separable plexuses (D) | 100% to 3 mm; 80% at 4 mm falling to 10% at 8 mm; 0% at 9 mm | - | 10 | temporal; peak finder, 9 um minimum separation | Lavia 2020, Fig. 6A legend | confirmed | - |
| 13 | Limit of the ICP (D) | density below 5% at 5.6 mm T, 8.9 N, 6.5 S, 5.5 I; below 2% from 7.9 T, 10 N, 8.5 S, 7 I | - | 10 | slab density, 0.1 x 0.8 mm | Lavia 2020, Results | confirmed | - |
| 14 | Number of plexuses in histology (A) | 3 in the parafovea; 3 (4 with the RPCP along the arcades) at 3 mm, 2 at 6 mm, 1 at 9 mm FROM THE DISC CENTRE | - | 6 control eyes, 5 donors (75.8 +- 10.3 y) | confocal, 1.27 mm fields in 8 directions round the disc | An 2021, Results and Fig. 2 | corrected | The distances are from the disc centre in eight directions, not from the fovea, and the paper does not say for which directions each count holds. With the disc about 4-4.5 mm nasal of the fovea (in Lavia's Table 1 the nerve head takes the 4 mm nasal sample), 6 mm from the disc is about 7-7.5 mm (superior, inferior) to 10-10.5 mm (nasal) from the fovea and 9 mm is 10-13.5 mm [Derived]: there "two, then one" agrees with the ICP ending at 8-10 mm. On the temporal side the same rings lie 1.5-2 and 4.5-5 mm from the fovea, where the counts cannot hold. Not usable as a count at an eccentricity |
| 15 | NFL plexus against NFL thickness (A, via D) | absent below 17.9 um; volume density 11.2% after correction (19% apparent at 15 um resolution); projected ceiling 84%; half maximum at 48 um | R2 = 0.85 | 10 eyes (30 +- 5 y) | 8 x 8 mm on the disc; RTVue NFL slab, stacked-layer fit with a 9 um unit layer | Jia 2017, Results and Discussion | corrected | "1 / 2 / 3 stacked capillaries at 40 / 80 / 120 um" is d / CDmax x NFLT / 9 with the APPARENT d = 0.19, i.e. a device quantity. With the resolution-corrected 0.112 the same formula gives 1 / 2 / 3 at about 68 / 135 / 203 um [Derived]. Use the first for the image, the second for the graph. The 9 um unit layer is an assumption |
| 16 | Spacing of radial peripapillary capillaries (A) | 30-42 um | by sector | 16 eyes + 9 donor retinas | within 1 mm of the disc edge; OCT and confocal | Yu 2015, Results | confirmed | - |
| 17 | NFL thickness against distance from the disc (A) | -50.9 (I), -53.7 (S), -53.2 (N), -32.8 (T) um per mm; 103 um at 1.7 mm (Stratus: T 72, S 128, N 79, I 133) | 95% CI about +- 7.5 | 12 eyes (37.9 +- 7.2 y) | linear part of the profile; measured only to about 2.4-2.8 mm from the centre | Gabriele 2007, Tables 1-2 | confirmed | Valid for about 1.7-2.5 mm from the disc centre only. A straight line from the values at 1.7 mm reaches zero at 3.2-4.3 mm (Stratus values) or 4.2-5.5 mm (prototype values) [Derived], against NFL above 48 um at 5-5.5 mm along the arcades (Jia) and 47 um in the nasal outer ring of the macula (Najeeb). Use a profile that flattens |
| 18 | Edge of the vasculature from the disc centre (A) | 20.3 mm; T 22.5, I 20.4, S 19.2, N 17.4; perfused area 977 mm2 | SD 1.4; 0.9-1.7 | 59 eyes, 31 subjects | ultra-widefield angiography | Singer 2016, abstract | not accessible (abstract agrees) | - |
| 19 | Large vessels stay in the superficial complex (A) | "always found at the level of the SVP", "infrequently" at the ICP, not at the DCP | - | 32 stacks, 16 eyes | parafovea 0.5-1.4 mm; confocal | An 2020, Results | confirmed | - |
| 20 | Arterioles anterior to venules (A) | "in all eyes" (qualitative, from B-scans) | - | 20 eyes of 10 subjects | 3 x 3 mm; Angioplex | Nesper & Fawzi 2018, Results and Fig. 2 | confirmed | - |
| 21 | Vessel on top at a crossing (A) | artery on top in about 70% of crossings over the fundus: 426 of 606 [Derived sum] (temporal 337 of 457 = 74%; nasal 89 of 149 = 60%; superotemporal 164 of 209 = 78%; inferotemporal 173 of 248 = 70%); 54-62% and 67-74% in the control crossings of two case-control series. 82.4% (140 of 170) for the first crossing from the disc | - | 42 patients with vein occlusion + 126 consecutive controls; 3 control groups for 106 cases; 82 controls; 85 eyes | fluorescein angiograms; fundus photographs; OCT | Feist 1992; Zhao 1993; Du 1994 (abstracts); Tomita 2023 Table 2 | corrected | Was 82.4% alone. Tomita takes the crossing nearest the disc, one superior and one inferior per eye, in a hospital sample: not a prevalence. The abstract of Feist does not say whether the 606 crossings are of the controls alone. Make the share depend on quadrant |
| 22 | Narrowing of the vein at a crossing (A) | 16.0% under an artery, 13.1% over (young); 22.0% / 21.1% (controls of 68 y); 21.0% | SD 7.94, 5.52, 8.81, 10.2; 12.9 | 51 + 11; 89 + 19 crossings; 150 eyes | near the disc; OCT lumen before, at, after | Tomita 2023 Table 2; Kumagai 2014 abstract | confirmed | Lumen "remained circular in all crossings". 17 of the 54 control eyes were hypertensive |
| 23 | Feeding and draining pathways per area (A) | 11 per mm2 (histology); 9 +- 3 inflow and 10 +- 3 outflow per mm2 (OCT) | SD 3 | 150 + 150 pathways, 16 eyes; 422 + 459 connections, 8 eyes | parafovea; confocal; High-Res OCT | An 2020 Results; Cabral 2022 Results | confirmed | An 2020 prints "11 outflow pathways per 1 mm2" in both the inflow and the outflow paragraph; the inflow figure is implied (150 a3 arterioles in 12.9 mm2 = 11.6). The area rests on 32 fields of 0.635 mm; the same paper also says connections were studied "with a 10x lens". In OCT only vessels of 12 um and more count as arteriole or venule |
| 24 | First target of an arteriole (A) | SVP then ICP 79.3% (119 of 150; OCT 78%); ICP directly 20.7% (31; OCT 22%); DCP directly 0 | - | 150 a3 arterioles; 422 connections | parafovea | An 2020 Fig. 9; An 2022 Table 3 (same donors); Cabral 2022 | confirmed | - |
| 25 | Venous outflow patterns (A) | SVP alone 34.2%, ICP alone 7.6%, DCP alone 4.0%, ICP+SVP 18.9%, DCP+SVP 1.7%, DCP+ICP 15.6%, all three 17.9%. By OCT: through a superficial venule 75% (subtypes 32%, 30%, 13%), deep-complex venule 21%, ICP alone 3%, DCP alone 1% | - | 150 pathways; 459 connections | parafovea | An 2020 Fig. 10; Cabral 2022 Results and Fig. 2 | corrected | Subtype 1A is 32% (Fig. 2 legend); the 34% of the Results text makes the three subtypes sum to 77%, not 75% |
| 26 | Collecting venules per plexus (A) | counts 219 (SVP), 181 (ICP), 118 (DCP) = 42.2 / 34.9 / 22.7% of 518 v3 venules. Density of DCP collecting venules: 3 to 9 per mm2 (histology 9.1 if the area was 12.9 mm2; OCT about 3.5) | - | 518 venules, 16 eyes; 459 outflow connections, 8 eyes | parafovea | An 2020 Results; An 2022 Table 3; Cabral 2022 | corrected | Was 17.0 / 14.0 / 9.1 per mm2 and a vortex spacing of 0.33 mm. Cabral: 35% (13 + 21 + 1) of 10 outflow pathways per mm2 carry a DCP draining venule = 3.5 per mm2, and no more than 146 inter-plexus connections of any kind were found in the deep complex of about 46 mm2 (3.2 per mm2) [Derived]; spacing 0.33-0.55 mm. For the image use the OCT number; best measured on real DCP slabs |
| 27 | Lumen by order, histology (A) | capillary (DCP) 6.9; a1 8.4, a2 10.9, a3 17.9, a4 31.5; v1 9.8, v2 12.1, v3 18.8, v4 36.7 um; capillaries +0.04 um per year | SD 0.9; 0.8, 1.6, 4.2, 7.6; 0.9, 1.4, 4.0, 6.1 | 228; 165, 128, 98, 40; 169, 120, 77, 32 | parafovea; perfusion-fixed, confocal | An 2020, Results and Fig. 11 | confirmed | Donors 18-89 y, mean 66.8 |
| 28 | Path from the feeding arteriole to a capillary (A) | 447 um; branch order median 6 | 178-817; 1-9 | 31; 35 | next to the FAZ; flood AO + OCTA depth; arteriole = first vessel over 8 um | Neriyanuri 2023 PLoS One, Table 1 | confirmed | 3 subjects |
| 29 | Capillary segment length (A) | 230 um | SD 128; 33-702 | 46 | next to the FAZ | Neriyanuri 2023 IOVS, Table | confirmed | - |
| 30 | Arteriole-venule pairs round the fovea (A / D) | about 9 pairs (histology); 7 pairs per 3 x 3 mm (OCTA); about 2.9 arterioles to the terminal ring | - | 16 eyes; 41 eyes | - | Yu 2010; Bonnin 2015 (abstracts) | not accessible (abstracts agree) | - |
| 31 | Shortest artery-to-vein path (D) | through the deep complex in 126 of 126 | - | 14 eyes, 7 subjects | Spectralis dense OCTA, graph | Cabral 2020, Results | confirmed | - |
| 32 | Veins from vortices (D) | 94.7% correct labels (75.4% with the capillary-free-zone rule, 50.4% unaided) | SD 2.6 | 18 scans, 9 graders | commercial OCTA | Xu 2019, abstract | not accessible (abstract agrees) | - |
| 33 | Capillary velocity, cycle mean (A) | 1.49; 1.18; 1.22 (single file); 1.70; also 1.48 and 1.37; 1.18; 1.26 mm/s | 0.51-2.83; SD 0.46; 0.58-1.98; 0.93-3.32; SD 0.59, 0.49; range 0.31-3.48; SD 0.22 between subjects | 92; 72; 41; 15; 32 + 28 junctions; 238 segments; 20 subjects | parafovea; AO | Gu 2018 Table 4; Neriyanuri 2023; Warner 2021; Ding 2025 Table 1; Ding 2026; Arichika 2014 abstract | confirmed | Spread across a capillary network at one instant: SD / mean = 0.50 +- 0.056 (Bedggood & Metha 2012, abstract). Neriyanuri excludes vessels above about 3.7 mm/s |
| 34 | Systole, diastole, pulsatility index (A) | 2.24 and 0.94 mm/s; index 0.88; also 1.67 / 0.68, index 0.85 | 0.80-4.24; 0.32-1.96; 0.57-1.57 | 92; 238 | parafovea | Gu 2018 Table 4; Ding 2026 Table | confirmed | - |
| 35 | Variation in time (A) | CoV 0.29 within seconds; 19% (capillaries), 7% (arterioles), 8% (venules) between sessions | 0.20-0.50; +- 6, 2, 2 | 72; 3 subjects | parafovea | Neriyanuri 2023; Warner 2021 | confirmed | - |
| 36 | Capillary lumen (A) | width of the red-cell column in vivo: 4.33; 4.55; 4.60; 5.04; 5.3; 5.8 um; AO-OCT 5.1 (4.6). Lumen in perfusion-fixed histology: 6.9 (DCP); 7.6; 8.3 um | SD 0.90 (3.00-7.75); -; 0.75; 1.00 (95% range 3.30-7.00, full range 3.2-7.9); 1.5; 0.7; 1.4; 0.9; 0.40; SEM 0.07 | 72; 238; 60 junctions; 121; 32; 92; 7 subjects; 228; 6 eyes; 304-372 per network | parafovea; perifovea | Neriyanuri 2023; Ding 2026; Ding 2025; Bedggood 2024; Duan 2016; Gu 2018; Wang 2011; An 2020; An 2021; Chan 2012; Tan 2012 | corrected | Two different quantities. The flood-AO values leave out the cell-free layer ("CFL thickness was not included in capillary lumen diameter estimates", Ding 2025). Bedggood's 3.3-7.0 is a 95% range. Histology spans 6.9-8.3 um, not 6.9 alone. For resistance use the anatomical lumen (see section b, 5) |
| 37 | Red cells in capillaries (A) | 48 and 56-57 cells per mm; spacing 20.4, 20.5, 19.5 um; fraction of capillary LENGTH occupied by cells 0.41, 0.46, 0.46-0.48; volume (tube) haematocrit about 0.25-0.32 [Derived] | SD 14.8 (24-94), 19; 7.2-8.6; 0.08 (0.24-0.57), 0.11 | 59; 60 junctions; 121; 238 | parafovea; flood AO | Neriyanuri 2023 Table; Ding 2025 Table 1; Bedggood 2024 Table 1; Ding 2026 Table | corrected | Was "tube haematocrit 0.41 by image analysis". The papers define it as "a ratio of the length of cells occupying a vessel to the length of vessel analyzed". Volume fraction from counts: 66 cells/s x 75 fL = 4.95 pL/s of a blood flow of 19.9 pL/s = 0.25 (Ding 2025, 2026) [Derived]; 0.24-0.32 by the report's own estimate. Cell volume 75 +- 25 fL (Ding 2025) or 99 +- 37 fL (Bedggood 2024) |
| 38 | Red-cell flux (A) | 65.5 per cardiac cycle (about 71 per s at 64.9 beats/min); 66 per s [Derived: 1.18 mm/s x 56 cells per mm] | SD 14.0 between 7 subjects | 41 single-file capillaries; 238 segments | parafovea | Gu 2018 Table 3; Ding 2025, 2026 | confirmed | Blood flow per capillary 19.9 pL/s = 1.2 nL/min; transit time of one segment 147.5 ms (Ding 2026) |
| 39 | Stalls and cell-free vessels (A) | one arrest of about 0.25 s in 92 capillaries; 8 capillary-like tubes with no red-cell passage at any time against 439 traced perfused segments (about 2%, a lower bound); 2 "plasma-gap capillaries" of 21 segments in one subject | - | 92; 5 subjects; 1 subject | parafovea, within 2.5 deg | Gu 2018 Section 3.5; Ding 2026 "Segments with No Measurable Flow"; Tam 2011 | confirmed, and extended | The report found no number for unperfused segments; these are in a source it did not open. Such tubes are invisible to OCTA |
| 40 | Arteriole velocity and flow (A) | 65 um: 11.53 mm/s, 2.30 uL/min; 61 um: 11.68, 2.04; 28 um: 8.88, 0.33 | - | one bifurcation | parafovea; AOSLO | Zhong 2008, Table 1 | confirmed | Flow = area x velocity re-computed |
| 41 | Flow against diameter in the large vessels (A) | Q ~ D^2.76 (arteries 39-134 um), D^2.84 (veins 64-177 um) | +- 0.16; +- 0.12 | 12 eyes | near the disc; laser Doppler | Riva 1985, abstract | not accessible (abstract agrees) | The coefficients 2e-5 and 8.25e-6 come from Arciero 2013, which gives no unit for Q; uL/min is the report's inference and is plausible (6.6 uL/min in a 100 um artery) |
| 42 | Total retinal blood flow (A) | 33-49 uL/min in 12 studies; 49.3 +- 10.1 in the largest (266 eyes); temporal 23-25 against nasal 11-12.5; superior 25.5 against inferior 23.8 | SD 4-15 between people | 12 eyes; 64; 4; 8; 266; 44; 22; 20 + 16; 15; 40; 24 subjects | vessels at the disc; laser Doppler, Doppler OCT | Riva 1985; Garhofer 2012; Doblhoff-Dier 2014; Werkmeister 2015; Srinivas 2015, 2017; Pechauer 2018; Rahimi 2021; Tayyari 2014; Rose 2014; Garhofer 2022; Hommer 2021 | corrected | Was 33-44. Nasal arterial flow in Doblhoff-Dier is 12.5 +- 2.4, not the printed 15.2 +- 3.3: the four subjects are 15.3, 9.7, 11.4, 13.7, and 23.2 + 12.5 gives the printed total of 35.7 |
| 43 | Junction exponent and angle (A) | 2.59 large arteries (2.7 and 2.74 in the Discussion); 1.95 large veins (2.1); 1.7 small veins; capillary junctions 2.13 / 2.19; angle 78 deg | 3 outside the 95% limits of every control group; 0.85-3.60, 0.75-5.84; SD 18 deg (SE 0.9) | 342 angles; 17 + 16 junctions | parents 20-100 um; AOSLO; flood AO | Luo 2017 (text; Table 1 is an image); Neriyanuri 2023 PLoS One Table 1 | confirmed | The counts 274 arterial and 190 venous bifurcations include the diabetic subjects |
| 44 | Velocity profile (A) | centreline / mean 1.65 at 107 um falling to 1.36 at 32 um (12 veins) | - | 12 veins, 3 subjects | AOSLO | Zhong 2011, Table 2 | confirmed | The 1.19 at 8 um is from a model |
| 45 | Arteriovenous passage time (A) | 1.70 s (fluorescein); 1.417 s (indocyanine green); 2.539 s (fluorescein) | SD 0.39; 0.136; 0.421 | 21 (51 +- 13 y); 8; 8 | temporal artery to its vein; scanning laser angiography | Arend 2002, Table 2 (full text); Sines 2008 (abstract) | confirmed (Arend); abstract only (Sines) | In the same 21 healthy subjects the peripapillary artery measures 100 +- 8 um and the vein 139 +- 15 um |
| 46 | Pressure (A, ANIMAL cat) | 32% of the total drop upstream of the large retinal arteries (27% at IOP 20); veins more than 7 mmHg above IOP | - | - | servo-null micropuncture | Glucksberg & Dunn 1993, abstract | not accessible (abstract agrees) | - |
| 47 | Peak single-plane capillary density by depth (D) | as in the report (SVP 0.28 / 0.31, ICP 0.22 / 0.21, DCP 0.13 / 0.15; RPCP 0.30, SVP 0.37 peripapillary; periphery 0.17 and 0.22) | SD 0.03-0.10 | 9 eyes | RTVue-XR, PR-OCTA | Campbell 2017, Table 1 | confirmed | - |
| 48 | Slab capillary density against eccentricity (D) | Lavia Table 1, all four meridians as in the report | SD 0.1-7 points | 10 eyes | PLEX Elite | Lavia 2020, Table 1 | confirmed | - |
| 49 | Vessel length density by plexus (D) | 15.48, 15.28, 16.33 per mm; FAZ 0.270 mm2 | SD 2.04, 1.82, 2.32; 0.101 | 152 eyes | RTVue XR Avanti | Garrity 2017, abstract | not accessible (abstract agrees) | - |
| 50 | OCTA signal against speed (D) | Phantom: D = 0.24 dt v + 0.08 up to 0.18 (85% of the asymptote 0.21); "saturation" at 0.2 mm/s (0.3 at 1050 nm) for 2 ms. In vivo: signal = beta (1 - exp(-alpha tau)); alpha about 2 per ms in SVP+ICP capillaries, DCP 0.7 of that, NFL plexus lower; over 99% of saturation at 3 ms | CV of alpha per capillary 0.19 and 0.16 | phantom; 4 subjects (26-40 y) | whole blood in a tube wider than the beam, SD-OCT; 600 kHz swept source, 1.4 mm beam | Tokayer 2013, Section 5.4 and Table 2; Hwang 2023, Sections 3.1, 3.4, 4.4 | corrected | Was a threshold. Use the exponential law as the parameter of the image model: brightness follows 1 - exp(-alpha tau) with alpha proportional to speed, so capillaries at a tenth of the mean speed give about half the signal at 4 ms [Derived] |

Targets that this check adds

| # | Quantity | Value | Spread | n | Where, method | Source, place | On the simulated graph |
|---|---|---|---|---|---|---|---|
| N1 | Red-cell partition at a capillary junction, human retina (A) | logit FQ_r = 0.088 (D1^2/D2^2 - 1)/(D1^2/D2^2 + 1) + 1.47 logit FQ_b; or FQ_r = 1.34 FQ_b - 0.17; no plasma-only branch seen for FQ_b of 0.14-0.86 | R2 0.80; 0.79 (rat law 0.73) | 60 junctions, 6 subjects | parafovea; flood AO | Ding 2025, Eqs 9-10, Figs 5, 7, 8 | the partition law of the flow solver |
| N2 | Asymmetry of flow at a diverging capillary junction (A) | larger / smaller branch: blood flow 2.13; red-cell flow 3.53 | SD 1.13 (1.06-5.55); 3.18 (1.19-14.29) | 32 junctions | same | Ding 2025, Table 1 | ratio of flows of the two daughters at capillary bifurcations |
| N3 | Blood flow and transit of one capillary (A) | 19.9 pL/s (1.2 nL/min); red cells 9.46 pL/s as printed (length-fraction haematocrit); transit of one segment 147.5 ms | - | 238 segments, 5 subjects | parafovea within 2.5 deg | Ding 2026, Table | flow and length / speed of capillary segments. Total flow / flow per capillary = about 38,000 parallel capillary paths per retina [Derived; assumes parafoveal capillaries are typical] |
| N4 | Speed in the deep plexus relative to the superficial (A, via D) | decay constant of DCP = about 0.7 of SVP+ICP in every subject; NFL plexus lower than DCP; centres of DCP vortices high | - | 4 subjects | within 1.5 mm | Hwang 2023, Section 3.1-3.2 | ratio of mean capillary speed DCP / (SVP+ICP) in the solved network: the only human constraint on how flow divides between the plexuses |
| N5 | Width of the main temporal vessels on OCT (A) | artery 136 um, vein 151 um at 0.48 mm from the disc border; 123 and 138 um at 1.44 mm; artery / vein about 0.9 | SD 13-16 | 58 eyes, 29 subjects (41 +- 16 y) | SD-OCT B-scans | Goldenberg 2013, abstract | diameter of the main arcade vessels near the disc; as thick as the local NFL (128-133 um on Stratus), so the vessel fills the layer or bulges |

Status of the depth-model table (A5 of the report): every printed value in it is confirmed (Najeeb, Lavia, Chui, Wang, Jia,
Hirano). Three notes. (1) Part of the "OCTA peaks lie 10-35 um deeper than the boundaries" is a mismatch of place: the
boundaries are means over 0.5-1.5 mm, the peaks are at 1 mm, where the retina is 5-10% thicker than the ring mean (351 um
by the Scheibe model against 320-338 um). Scaled by 1.05-1.10, the temporal boundaries at 1 mm are GCL-IPL 67-70, IPL-INL
109-114 and INL-OPL 148-155 um [Derived], and Lavia's peaks (67, 115, 157 um) sit on them within one or two 6 um bins. The
SVP peak then lies at the outer edge of the ganglion cell layer, not in its middle. At 2 mm the gap remains (ICP 109 against
88-94 um). (2) Lavia puts the DCP at 157 um at both 1 and 2 mm although the retina thins by about 20 um in between:
absolute OCTA depths carry 10-20 um of error. (3) The "Centre (0-0.5 mm)" row must not place vessels.

## (b) Corrections, before and after

1. Density of deep-plexus collecting venules (rule 10, target 26, key number "one DCP vortex per 0.11 mm2, spacing 0.33 mm").
   Before: 9.1 per mm2 = 118 venules in 12.9 mm2.
   After: 3-9 per mm2, spacing 0.33-0.55 mm. An 2022 (Table 3, same donors) states that 518 v3 venules and 150 a3
   arterioles were "identified", so 150 outflow "pathways" gather 3.5 venules each on average [Derived]; the area of
   12.9 mm2 assumes 0.635 mm fields although both papers also describe 10x stacks of 1.27 mm. In vivo (Cabral 2022,
   Results): (13% + 21% + 1%) of 10 outflow pathways per mm2 carry a draining venule of the DCP = 3.5 per mm2, and the
   whole count of inter-plexus connections found in the deep complex is 146 in about 46 mm2 = 3.2 per mm2 [Derived].
2. Vessel on top at a crossing (target 21). Before: artery in 82.4%. After: about 70% over the fundus, by quadrant; 82%
   only for the first crossing from the disc. Zhao 1993: 62%, 61%, 54% in three control groups; Feist 1992: 426 of 606,
   temporal 74%, nasal 60%; Du 1994: 67-74% (abstracts).
3. Haematocrit in capillaries (target 37, uncertainty 9). Before: "tube haematocrit 0.41 +- 0.08 by image analysis but
   0.24-0.32 from cell counts", read as a conflict. After: no conflict. 0.41 (and 0.46, 0.46-0.48 in Ding 2025, 2026) is the
   fraction of capillary length occupied by cells (Neriyanuri 2023, Methods; Ding 2025, Methods); the volume fraction is
   0.25-0.32.
4. Capillary lumen (target 36, uncertainty 8, design implication "use the in vivo capillary lumens (4.3-5.8 um)").
   Before: in vivo 4.3-5.8 um is the lumen, histology 6.9 um; "use the in vivo values for flow". After: the in vivo
   values are red-cell column widths without the cell-free layer; histology gives 6.9 (An 2020), 7.6 (An 2021), 8.25-8.30
   (Chan 2012, 4 networks), 8.26 um (Tan 2012).
5. A conclusion the numbers do not support: in vivo viscosity law + in vivo "lumen" + measured speed. My calculation
   with Eqs 5-7 of Secomb & Pries (it reproduces the 10.01 cP at 6 um of Arciero's Table 2), plasma 1 cP, bulk speed
   1.0 mm/s (red cells 1.2-1.5 mm/s x 0.65-0.85), Poiseuille: pressure drop over ONE capillary segment of 230 um =
   28-47 mmHg at 4.3 um, 17-28 at 5.0 um, 11-17 at 5.8 um, 6-10 at 6.9 um, 3-6 at 8.3 um (discharge haematocrit 0.25-0.45);
   with the glass-tube law 1-6 mmHg (script: work_verify_depth_flow/scripts/visc_check.py). The whole retinal circuit
   has about 25 mmHg in the one model opened (Arciero: 40 - 15). So either the
   hydraulic lumen is the histological one, or the in vivo law overstates resistance in retinal capillaries. Fixing total
   flow (as the report advises) hides this until pressures are looked at; a test on the capillary pressure drop (order
   5-15 mmHg) will catch it.
6. Red-cell partition law (C8, uncertainty 10). Before: "Neither law has been tested in the retina". After: tested in 60
   human retinal capillary junctions (Ding 2025): the rat law explains 73% of the variance and is significantly worse than
   a refit (P = 0.006 to 0.002); refit and linear form in target N1. The report also quotes X0 = 0.964 (1 - H_D)/D_F from
   Rasmussen 2018 without that paper's own result: posterior medians -10.11, 5.89 and 0.09, the last "deviate
   significantly from the standard value of 0.964". With the standard X0 a branch of a 6 um parent at haematocrit 0.3 gets no
   red cells below 11% of the flow; with 0.09, below 1% [Derived]. This decides how many capillaries a solver leaves without red cells.
7. OCTA saturation (C11, key number, design implication 7). Before: "every normally perfused capillary is saturated in
   systole and diastole; brightness should not scale with speed". After: Tokayer 2013, Section 5.4: "This does not
   entirely agree with the clinical retinal angiograms that we have observed, where there is a gradation of flow signals
   at the smallest retinal vessels", put down to a "long sigmoidal tail" above the threshold and to capillaries smaller
   than the beam; the threshold itself is 85% of the asymptote and the phantom tube was "much larger than the OCT beam
   diameter". Hwang 2023 measures the law in people (target 50). Brightness then depends weakly on speed for normal
   capillaries, clearly for slow ones, and on how much of the voxel holds moving cells (cells are 20 um apart, the beam
   is 15-20 um wide).
8. NFL plexus stacking (A4, target 15, design implication "one capillary layer per 40 um"). Before: one, two, three
   stacked capillaries at NFL 40, 80, 120 um as anatomy. After: device quantity at 15 um resolution; about 68, 135,
   203 um with the resolution-corrected density [Derived]. The review of Hormel says "approximately every 47 um" (9 um /
   0.19).
9. Total retinal blood flow (C2, target 42). Before: 33-44 uL/min; nasal 15.2 +- 3.3 arterial. After: 33-49 uL/min, most
   Doppler OCT series 44-49; nasal arterial 12.5 +- 2.4.
10. Connector diameter (rule 15, B3). Before: "inter-plexus connecting vessels 20.5 +- 2.5 um (146 vessels; includes
    optical blur)" against "8-19 um in histology". After: 146 connections were identified; "only the larger of these with
    a diameter of 20.5 +- 2.5 um were amenable to detailed measurements" and all of them were draining venules of DCP
    vortices. No n is given for the diameter. It agrees with the v3 venule of histology (18.8 +- 4.0 um); it is not
    evidence of blur.
11. Outflow subtypes by OCT (rule 9, target 25). Before: 34%, 30%, 13%. After: 32%, 30%, 13% (sum 75%).
12. Main vessels in the NFL (A3, D2). Before: "main vessels add 100-150 um locally" as a healthy value. After: read in the
    hemifields of patients with advanced glaucoma (Hood 2008, Results), and the 13% is a rough estimate from eight vessels
    of 150 um. Healthy eyes: 136 um (artery) and 151 um (vein) near the disc (Goldenberg 2013, abstract).
13. "Rat: about 70% of the blood passes the superficial capillaries first" (B1, C10, key number). Before: an estimate of
    Kornfield & Newman from rat. After: their sentence cites the mouse morphology of Paques 2003 ("approximately 70% of
    the capillary connections directing the flow from the arterioles into the deep layer"); it is a count of connections
    in mouse, not a flow measurement in rat.
14. Histology of the periphery (D4, uncertainty 3, target 14). Before: "two plexuses 6 mm from the disc, one at 9 mm"
    listed among the disagreements about the ICP. After: outside the temporal direction these rings are 7-10.5 and
    10-13.5 mm from the fovea [Derived], which agrees with the in vivo limit of the ICP; the paper does not give counts
    by direction, so it neither supports nor contradicts a limit on the temporal meridian (target 14).
15. NFL slope (A3, design implication 1). Before: "NFL profile falling 33-54 um per mm from the disc". After: only between
    about 1.7 and 2.5 mm from the disc centre (target 17).
16. Small ones. Bedggood 2024 lumen "range 3.3-7.0" is the 95% range (full range 3.2-7.9 um). Neriyanuri's vessel depth is
    167 um (130-220) above the photoreceptor band in the table and 125-225 um in the text. An 2020 prints the density of
    inflow pathways as "outflow" (target 23).

## (c) Contrary evidence and sources that the report missed

Own searches on the ten numbers that matter most: plexus depth, layer thickness, connection frequencies, collecting
venules, capillary speed, OCTA saturation, total flow, crossings, capillary lumen and partition, depth of the large
vessels (searches are logged in depth_flow.searches.json).

Flow and the OCTA signal
- Hwang et al. 2023, Biomed Opt Express 14:2658, [doi](https://doi.org/10.1364/BOE.488103) (full text). 600 kHz swept
  source, 1050 nm, 1.4 mm beam; normalised OCTA(tau) = beta (1 - exp(-alpha tau)). Four healthy subjects, within 1.5 mm:
  mean alpha of SVP+ICP capillaries about 2 per ms; DCP / (SVP+ICP) about 0.7 in all; NFL plexus below the DCP; centres
  of DCP vortices often high; CV of alpha per capillary segment 0.19 and 0.16; alpha follows the pulse. "consider a 3 ms
  fundamental interscan time ... the OCTA signal will already be >99% saturated in the SCP + ICP".
- Hwang et al. 2025, Retina 45:35, [doi](https://doi.org/10.1097/IAE.0000000000004279) (methods and tables read): 37
  normal eyes of 26 subjects (43 +- 14 y), interscan time 1.25 ms, same law; values of the normal eyes are in figures only.
- Ding, Metha, Bedggood 2025, IOVS 66(14):65, [doi](https://doi.org/10.1167/iovs.66.14.65) (full text): targets N1, N2;
  speed 1.48 +- 0.59 and 1.37 +- 0.49 mm/s, column width 4.60 +- 0.75 um, 56-57 cells per mm, cell volume 75 +- 25 fL;
  branching angle has no effect; the branch with the smaller cross-section gets fewer cells (H = 0.62 x share of
  cross-section + 0.14).
- Ding, Dierickx, Metha, Bedggood 2026, IOVS 67(13):2, [doi](https://doi.org/10.1167/iovs.67.13.2) (full text): 439
  traced segments, 238 analysed; baseline speed 1.18 mm/s (0.31-3.48), index 0.85, segment transit 147.5 ms, blood flow
  19.9 pL/s; flicker +11% speed; 8 tubes with no red-cell passage and no net plasma flow.
- Bedggood & Metha 2012, Biomed Opt Express 3:3264, [doi](https://doi.org/10.1364/boe.3.003264) (abstract): speed
  0.3-3.3 mm/s, up to fourfold change within a capillary in 130 ms, SD / mean over the network 0.50 +- 0.056.
- Arichika et al. 2014, IOVS 55:8513, [doi](https://doi.org/10.1167/iovs.14-15121) (abstract): 20 healthy volunteers,
  1.26 +- 0.22 mm/s. De Castro et al. 2016, Opt Lett 41:1881, [doi](https://doi.org/10.1364/ol.41.001881) (abstract;
  values as quoted in Gu 2018 Table 4: 1.14 mm/s, 0.30-2.26, index 0.79).
- Total retinal blood flow, abstracts: Srinivas 2015, [doi](https://doi.org/10.1167/iovs.14-15038): 266 eyes, 49.34 +-
  10.08 uL/min (27.17-78.08), superior 25.50 +- 6.62 against inferior 23.84 +- 7.19. Srinivas 2017,
  [doi](https://doi.org/10.1097/iae.0000000000001479): 44 eyes, 44.98 +- 9.80. Pechauer 2018,
  [doi](https://doi.org/10.1136/bjophthalmol-2016-310042): 46.7 +- 10.2. Rahimi 2021,
  [doi](https://doi.org/10.1167/tvst.10.12.20): 22 subjects, 44 +- 15. Tayyari 2014,
  [doi](https://doi.org/10.1167/iovs.14-14430): 39.8 (young), 46.4 (elderly). Rose 2014,
  [doi](https://doi.org/10.1111/aos.12479): 45.29 +- 9.28. Garhofer 2022,
  [doi](https://doi.org/10.3390/ijms231710152): 40 older controls, 35.6 +- 8.3. Hommer 2021,
  [doi](https://doi.org/10.1089/jop.2020.0131): 38.9 +- 6.1.

Anatomy
- Crossings, abstracts: Zhao et al. 1993, Ophthalmology 100:423, [doi](https://doi.org/10.1016/s0161-6420(93)31633-7);
  Feist et al. 1992, Am J Ophthalmol 113:664, [doi](https://doi.org/10.1016/s0002-9394(14)74791-9); Du et al. 1994,
  Zhonghua Yan Ke Za Zhi 30:345 (PMID 7805535, no DOI). Values in correction 2.
- An et al. 2022, IOVS 63(5):8, [doi](https://doi.org/10.1167/iovs.63.5.8) (full text): the control group is the donor
  set of An 2020 (same counts), which settles what was counted (150 a3 arterioles, 518 v3 venules). In diabetes without
  retinopathy the direct supply of the ICP rises from 20.7% to 47.3%: for the later work on disease.
- Chan et al. 2012 and Tan et al. 2012 (the report had the abstracts): the author manuscripts are open and were read.
  Capillary diameter 8.30 / 8.29 / 8.25 / 8.26 um (SEM 0.07) in the four networks 2 mm nasal of the fovea, 8.26 +- 0.03 um
  3 mm superior of the disc. [doi](https://doi.org/10.1167/iovs.12-10265), [doi](https://doi.org/10.1167/iovs.12-10017)
- Goldenberg et al. 2013, Retina 33:1888, [doi](https://doi.org/10.1097/iae.0b013e31829477f2) (abstract): target N5.
- Depth of the large vessels: four more searches found no measurement of bulge, lumen-centre depth or displacement at
  crossings. The report's "not found" stands.
- Depth of the plexuses: no independent measurement in um was found. A meeting abstract in IOVS (superficial capillary
  network 51.5-93.4 um and deep 105-190 um below the ILM in the parafovea) appeared in a search summary only and could
  not be opened (HTTP 403): not counted.

Contrary evidence already inside the report's own sources
- Rasmussen 2018: the critical flow fraction of the rat law is ten times smaller in their own re-analysis (correction 6).
- Tokayer 2013: clinical angiograms show graded capillary signal (correction 7).
- Lavia 2020 against itself: 48 + 42 um against "about 100 um" at 1 mm.
- Doblhoff-Dier 2014: the printed nasal mean does not follow from the four subjects (correction 9).

## (d) What remains uncertain, and how much it matters for a simulation

1. Density and size of deep-plexus units: 3 to 9 collecting venules per mm2 (a factor of 3), nothing on the number of
   capillaries per unit or on eccentricity. Matters much: the lobular DCP slab is the most recognisable OCTA pattern.
   Measure vortex centres per mm2 on public DCP slabs before fixing it.
2. Hydraulic diameter of capillaries (4.3-5 um column, 6.9-8.3 um fixed lumen) and the viscosity law for the retina.
   Matters much for pressures and for how flow divides between long and short paths (resistance goes with the fourth
   power: a factor of 4-13); little for the image. Solve with flow fixed, then test capillary pressure drop and speed.
3. Red-cell partition. A human law now exists (N1), from 60 junctions next to the FAZ, single-file capillaries only, and
   without the extreme cases. Whether a low-flow branch can go cell-free (threshold 0.127 by extrapolation, about 0.01-0.11
   by the rat law) decides how many capillaries OCTA cannot see; observed: about 2% of tubes near the FAZ.
4. How flow divides between the plexuses: still no flow measurement in man. Constraints: the wiring (confirmed twice),
   DCP capillary speed about 0.7 of SVP+ICP (decay-constant surrogate, 4 subjects), similar flux in the three layers of
   the rat. Matters for velocities and oxygen, little for a single en face image.
5. Absolute depth of the plexuses: 10-20 um. Separations are firmer (6 um bins, 10 eyes, temporal meridian only). No
   depth data in um for the nasal, superior and inferior meridians, none finer than the ETDRS rings inside 1 mm, none
   beyond 3 mm for the layers. Matters if slabs are cut at fixed offsets; little if slabs follow the simulated boundaries.
6. Depth, bulge and crossing displacement of the large vessels: unmeasured. Matters for B-scans, projection tails and for
   which slab shows a large vessel. Needs a measurement on real B-scans or a stated assumption.
7. Where the ICP ends: 6-7 mm (20 um axial resolution), beyond 22.5 deg (7 um), 8-9 mm and 9-10 mm nasally (6 um); 10
   young eyes. Matters only for fields wider than about 12 mm.
8. The speed law of the OCTA signal is known for one prototype (1050 nm, 1.4 mm beam, one algorithm); alpha depends on
   beam size and processing. For a commercial instrument the form holds, the constant has to be assumed. Matters little
   at 3-5 ms, where normal capillaries are saturated, and more for slow capillaries and for fast instruments.
9. Connection frequencies come from one laboratory's donors (mean age 67 y) and one in vivo study of 8 young eyes;
   sampled area and the meaning of "pathway" are not fully stated. The 79 / 21 / 0 split is firm; the densities are
   good to perhaps +- 30%.
10. Share of crossings with the artery on top by eccentricity and vessel size: only quadrant values exist.
11. Not checked here (lower weight for the model): Curcio's full table (spot-checked), Nieves-Moreno (spot-checked),
    Demirkaya, Trinh, Bagci, Cohen 2008, Tick 2011, Muraoka 2013 and 2018, Chandrasekera 2018, Freund 2018, Joseph 2019,
    Martin & Roorda 2005 and 2009, Bedggood & Metha 2014, 2019, 2021, Duan 2016, Pries 1994, Pries & Secomb 2005,
    Attariwala 1994, Adejumo 2022, Ouyang 2014, Snodderly 1992.

## Appendix: what was opened for each checked claim

| # | Claim of the report | Opened | Where it stands | Verdict |
|---|---|---|---|---|
| 1 | SVP peak 67 um at 1 mm temporal; separations 48 and 42 um | Lavia 2020, raw (PMC6992636) | Fig. 5 legend; Results "interplexus distance" | confirmed |
| 2 | Separations against eccentricity; SVP-DCP 100 / 70 / 50 um | same | Fig. 5 and Fig. 6 legends | confirmed |
| 3 | Share of eyes with three plexuses; limits of the ICP by meridian | same | Fig. 6 legend; Results "Intermediate capillary plexus" | confirmed |
| 4 | Device densities (Lavia Table 1; Campbell Table 1) | Lavia raw; Campbell 2017 raw (PMC5301488) | Table 1 of each | confirmed |
| 5 | ICP and DCP 25 um apart at 22.5 deg; four bands in the parafovea | Hirano 2018, raw (PMC6010462) | Results; Discussion | confirmed |
| 6 | Slab rules: 67% of GCL+IPL; 80% of GCC; fixed offsets | Hormel 2021 (PMC page); Campbell raw; Nesper & Fawzi 2018 raw (PMC6071478) | Hormel section 6.1 and Fig. legend; Campbell Methods; Nesper Methods | confirmed |
| 7 | Layer thickness table and boundary depths | Najeeb 2022, raw (PMC9672761) | Table 2 | confirmed |
| 8 | 68 +- 9 and 66 +- 9 um at the FAZ margin; FAZ size | Chui 2014 (PMC page; the PubMed tool serves no full text) | Table; Methods (definition) | confirmed |
| 9 | One capillary layer at the rim; 24-37 um at 1.25 deg | Wang 2011 (PMC page) | Results "depth range"; Discussion | confirmed (clarified) |
| 10 | Pit depth, diameter, slope | Dubis 2009, Wagner-Schuman 2011, Dubis 2012, Chui 2012 (PMC pages) | Tables 1; text | confirmed |
| 11 | Pit model parameters | Scheibe 2014, author's PDF | Eq. 2, Eq. 3, Table 1, section 3.5 | confirmed |
| 12 | NFL plexus against NFL thickness | Jia 2017, raw (PMC5637456) | Results; Discussion | corrected (meaning) |
| 13 | Radial capillary spacing 30-42 um | Yu 2015, raw (PMC4529151) | Results | confirmed |
| 14 | NFL slopes; 103 um at 1.7 mm | Gabriele 2007 (PMC page) | Tables 1-2; Results | confirmed (range of validity) |
| 15 | Vessels add 100-150 um; 13% | Hood 2008 (PMC page) | Abstract; Discussion | corrected (population) |
| 16 | 11 + 11 pathways per mm2; 9 +- 3 and 10 +- 3 | An 2020 raw (PMC7443114); Cabral 2022 raw (PMC9172017) | An "Inflow Analysis", "Outflow Analysis"; Cabral "General Characteristics" | confirmed (note) |
| 17 | Inflow 79 / 21 / 0; DCP fed only from the ICP | same; An 2022 raw (PMC9078056) | An Fig. 9 and text; An 2022 Table 3; Cabral "Inflow Analysis" | confirmed |
| 18 | Outflow patterns (histology; OCT) | same | An Fig. 10 list; Cabral "Outflow Analysis", Fig. 2 legend | corrected (32%) |
| 19 | 17.0 / 14.0 / 9.1 collecting venules per mm2; spacing 0.33 mm | same | An Results (counts); An 2022 Table 3; Cabral Results | corrected (range) |
| 20 | Lumen by order; capillary lumen in vivo | An 2020 raw; Neriyanuri 2023 raw (PMC10353743); Bedggood 2024 raw (PMC10890884); Gu 2018 (PMC page) | An "Vessel Diameter Analysis", Fig. 11; tables | confirmed; meaning corrected |
| 21 | Large vessels at SVP level; arterioles anterior | An 2020 raw; Nesper & Fawzi raw | Results | confirmed |
| 22 | Artery on top in 82.4%; narrowing 16-22% | Tomita 2023 raw (PMC10664725); Kumagai 2014 abstract | Table 2; Methods (selection) | corrected by other evidence |
| 23 | Connector diameter 20.5 +- 2.5 um, 146 vessels, blur | Cabral 2022 raw | "DVC Connecting Vessels Analysis" | corrected |
| 24 | Capillary speed (Gu; Neriyanuri; Warner) | Gu 2018 (PMC page); Neriyanuri raw; Warner 2021 raw (PMC8648047) | Gu Tables 2-4; Neriyanuri Table; Warner Results | confirmed |
| 25 | 48 cells per mm; spacing 20.4 um; flux 65.5 per cycle; haematocrit 0.41 | same; Bedggood 2024 raw | tables; Neriyanuri Methods (definition) | corrected (definition) |
| 26 | Arteriole 65 / 61 / 28 um: speed and flow | Zhong 2008 (PMC page) | Table 1 | confirmed |
| 27 | Flow law of the large vessels; total flow | Riva 1985 abstract; Garhofer 2012 abstract; Doblhoff-Dier 2014 (PMC page); Werkmeister 2015 raw (PMC4621499) | abstracts; Table 2; Results | corrected (one value, the range); Riva full text not accessible |
| 28 | Junction exponents; angle 78 deg | Luo 2017 raw text (PMC6024667); Neriyanuri PLoS One raw (PMC10575526) | Abstract, Results, Discussion; Table 1 | confirmed |
| 29 | Path 447 um, order 6; segment 230 um; passage 1.4-2.5 s | Neriyanuri (both) raw; Arend 2002 (PMC page); Sines 2008 abstract | tables; Arend Table 2; abstract | confirmed |
| 30 | OCTA saturation speeds | Tokayer 2013 (PMC page) | Eq. 7, Table 2, Sections 4.2 and 5.4 | numbers confirmed; conclusion corrected |
| 31 | Viscosity law; partition law; "untested in the retina" | Secomb & Pries 2013 PDF (page 472 as image); Rasmussen 2018 (PMC page) | Eqs 3-7; Eqs 2-4 and Results | formulas confirmed; statement corrected |
| 32 | Pressures: cat proportions, model values | Glucksberg & Dunn 1993 abstract; Arciero 2013 (PMC page) | abstract; Methods, Table 2 | confirmed |
| 33 | Edge of the vasculature 20.3 mm | Singer 2016 abstract | abstract | confirmed (abstract) |
| 34 | Superficial capillaries against GCL thickness | Iwasaki & Inomata 1986 abstract | abstract | confirmed (abstract) |
| 35 | Rat flux per layer; rat inter-layer branches; "70%" | Kornfield & Newman 2014, Leahy 2015 (PMC pages); Paques 2003 abstract | Results | numbers confirmed; attribution corrected |
| 36 | Plexus count in the periphery by histology | An 2021 raw (PMC7873504) | Methods; Results; Fig. 2 | corrected (distances from the disc) |
