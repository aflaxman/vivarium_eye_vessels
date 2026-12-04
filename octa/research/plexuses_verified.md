# The capillary plexuses of the human retina: verification of the research report

Independent check of `plexuses.md` (same folder), written 2026-12-02. Based on articles retrieved from PubMed and PubMed Central in this session;
the DOI of every article is linked in section 7. Nothing below comes from memory: a value is given only if the text, table or table image that
holds it was opened here, or it is marked "my arithmetic".

## 0. Result in brief

- 70 claims were compared with their sources (all 46 rows of the report's table of targets and 24 further numbers from its text).
  59 are confirmed as stated, 11 need a correction or a qualification. No value was found to be grossly wrong: the report copies numbers
  accurately. The faults are of other kinds: two misreadings (Scoles 2009, the orientation of the FAZ), three attributions of n or of spread
  (Chan 2012, Arthur 2019, Lavia 2019), one number that the source itself prints in two versions (Cabral 2022), one target taken from a
  cohort that is mostly diseased (Mo 2016), one derived number that does not follow from its inputs (0.3 mm between deep collecting venules),
  and three statements that newer or larger studies contradict (living capillary lumen "4 to 5 um", FAZ sex difference, FAZ and axial length).
- Six sources that the report marks as read "through a page-reading tool" were opened directly here for four of them (Tam 2010, Chui 2014,
  Rosen 2019, Heidarzadeh 2024): every number the report takes from them is confirmed. Wang 2011 and Dubis 2012 could again be read only
  as abstracts plus quotations returned by a page-reading tool.
- Ten sources that the report missed change targets or add them (section 3). The most useful: Jia 2017 (the map of radial peripapillary
  capillaries and a rule that ties them to nerve fibre layer thickness, which the report says could not be found), Pinhas 2014 and
  Popovic 2011 (capillary length per area in healthy foveas, radial profile), Welzel 2026 and Teo 2022 (FAZ in two population studies,
  1004 and 1184 eyes), Torres-Villaros 2026 (a second sample for density against eccentricity), Tang 2021 (capillary-free zone, 35 healthy
  eyes), Hormel 2021 (the projection-resolved OCTA group's own review), Lombardo 2013 and Sobczak 2025 (living capillaries of 6 to 7 um).

How the check was done: full texts were fetched again from Europe PMC (XML) or NCBI (efetch XML, or the PubMed Central page) into
`work_verify_plexuses/dl/` and searched for each number; the two accepted manuscripts (Tan 2012, Chan 2012) were downloaded again from the
university repository; tables that exist only as images (Linderman 2017 and 2018) were fetched as images and read; abstracts were read through
the PubMed tools. Labels: **direct** = full text opened here; **abstract** = abstract only; **tool** = quotations returned by a page-reading
tool, not seen directly.

---

## 1. The table of targets, corrected

Columns as in the report, plus "Checked" (confirmed, corrected, not checked, not accessible) and a note. Rows 47 to 53 are new, from sources
the report did not use. Device numbers stay device numbers: rows 13 to 19, 45, 46, 50 and the FAZ rows are properties of an image.

| # | Quantity | Value | Spread | n | Where | Method | Source | On the graph | On the image | Checked | Note of the check |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Number of capillary beds | 4 / 3 / 2 | | 9; 10 eyes | around the disc and where the NFL is thick / macula / beyond about 8 to 9 mm temporal, superior, inferior (nasal limit unclear, see note) | projection-resolved OCTA; swept-source montage | Campbell 2017 Fig 3 and text; Lavia 2020 Fig 6A, Results, Discussion | histogram of capillary length against depth in 0.3 mm patches; count modes | count peaks of the flow profile along depth, minimum separation 9 um | confirmed (direct) | Nasal limit: the text says below 2% "from 10 mm nasally", the Discussion "about 9-10 mm", but Table 1 gives 3.9 +- 1.8% at 10 mm nasal. Second sample: ICP 4.1 +- 2.9% at 7 to 9 mm temporal (Torres-Villaros 2026, 10 healthy eyes). The projection-resolved OCTA group still reads the same transition as a merge "where the INL is too thin to separate them" (Hormel 2021) |
| 2 | Share of eyes with three distinguishable flow peaks, temporal | 100% to 3 mm; 80% falling to 10% from 4 to 8 mm; 0% at 9 mm | | 10 eyes, age 25 to 37 | temporal meridian | peaks of flow in 6 um depth planes, 0.3 x 0.3 mm samples; peaks closer than 9 um count as one; minimum 0.05% | Lavia 2020 Fig 6 legend | is ICP length density above a floor in the patch | same peak rule on the rendered volume | confirmed (direct) | A statistic of a peak finder on an instrument with 6.3 um axial resolution, not of anatomy: at 4 mm the ICP slab still holds 12% flow pixels although one eye in five shows two peaks. Test it on rendered volumes only |
| 3 | Depth of SVP, ICP, DCP flow peaks below the ILM | 67, 115, 157 um at 1 mm; ICP 109 to 91 and DCP 157 to 121 um at 2 to 4 mm | not printed | 10 | temporal | PLEX Elite, volumes aligned at the RPE | Lavia 2020 Fig 5 legend | length-weighted mean depth of each label below the model's ILM | depth of each flow peak | confirmed (direct) | 115 and 157 at 1 mm are the report's sums (67 + 48 + 42). The same paper gives the SVP to DCP distance at 1 mm as "about 100 um" (Fig 6B): 90 or 100, a 10 um spread inside the source |
| 4 | Gap ICP to DCP | 42 um at 1 mm; 30, 24, 18 um at 6, 7, 8 mm; "roughly 25 um" at 22.5 deg temporal | | 10; 22 | temporal | flow peaks | Lavia 2020 Fig 5 legend; Hirano 2018 Discussion | difference of mean depths | difference of peaks | confirmed (direct) | 22.5 deg is 6.5 mm with the report's 0.291 mm per degree; Lavia 2020 calls the same angle "about 7.5 mm". The two studies agree either way (24 to 30 um at 6 to 7 mm) |
| 5 | Capillary lumen diameter, in vivo | 4.3 to 7.3 um depending on instrument and on what is selected: 4.33 (flood AO), 5.04 (flood AO, only lumens up to 8 um), 5.1 or 4.6 after blur correction (AO-OCT), 6.0 (AOSLO), 7.31 (AO imaging, controls of a diabetes study) | SD 0.9 to 1.6; ranges 3.0 to 7.9 | 72; 121; 70 capillaries (3; 3; 7 subjects); 8 eyes | within about 2.5 deg of the foveal centre | adaptive optics | Neriyanuri 2023a Table; Bedggood 2024 Table 1; Wang 2011 abstract; Sobczak 2025 Results; Lombardo 2013 abstract | distribution of 2 x radius over capillary segments | not measurable on OCTA (see 7) | corrected | Before: "4.3 to 5.1 um", confidence high. The three low values come from one laboratory's instrument (two studies, with selection) and from an AO-OCT study in which 3 of 7 subjects were chosen for having no FAZ and whose authors' own corrected mean is 4.6 um. Other adaptive optics groups report 6.0 +- 1.5 um and 7.31 +- 1.59 um in healthy eyes. Wang 2011 body: tool only |
| 6 | Capillary diameter, perfusion-fixed histology | 6.9 (DCP, lectin, lumen) to 8.0 to 8.6 (phalloidin) | SD 0.9; SE 0.05 to 0.06 | 228; 540 per network | parafovea; 3 mm superior of disc | confocal | An 2020 Results and Fig 11; Tan 2012 Table 2 | as 5; use only to compare with histology | | confirmed (direct) | Chan 2012 defines a capillary as a vessel without smooth muscle and below 10 um, so its 8.3 um mean is of a set cut off at 10 um. An 2020: capillary below 8 um |
| 7 | Widening of vessels by OCTA | +5.7 um; smallest 11 um on OCTA, 3.6 um on AOSLO FA | SD 3.2; no relation to calibre | 273 segments, 15 subjects | within 3 deg of the fovea | AngioVue 3x3 against AOSLO FA | Mo 2016 Results | | full width at half maximum across rendered vessels minus true lumen | confirmed (direct) | 4 healthy and 11 vasculopathic subjects; the difference is a device property, so the mix matters little here |
| 8 | Projected area fraction of one network | NFL 17.4, RGCL/sIPL 22.3, dIPL/sINL 19.6, dINL 18.0% | SE 0.99; between-specimen SD 3.5 to 5.4 | **11 specimens** (perfusion-labelled eyes; the study had 17 eyes of 14 donors, 6 of them used for cell markers) | 2 mm nasal of fovea | confocal, traced | Chan 2012 Results and Table 2 | union of capillary discs of one label projected en face over field area | | corrected (direct) | Before: n "17 donor eyes". The four means equal the means of the 11 rows of Table 2. The field size is not stated in the manuscript: the report's 0.64 mm comes from sister papers, and Pinhas 2014 describes Chan's field as 500 x 500 um |
| 9 | Same | NFL 13.7, RGC 26.7, IPL/sINL 11.3, dINL/OPL 16.1% | SE printed as 0.01 | 12 images (16 eyes of 14 donors, 22 to 72 y) | 3 mm superior of disc | confocal, traced | Tan 2012 Table 2 | as 8 | | confirmed (direct) | |
| 10 | Capillary length per area near the fovea, healthy eyes | 30.3 to 34.0 mm-1 in a band of 0.15 deg at the FAZ edge (single layer); 38.0 and 36.4 mm-1 from the FAZ edge to 500 and 750 um from the centre; 35 mm-1 at 300 to 400 um and 46 mm-1 at 400 to 800 um from the centre, 42.0 mm-1 over 300 to 800 um | SD 4.0 to 4.2; range 33 to 50 | 7; 5; 16 healthy subjects | fovea | AOSLO motion contrast; dual-conjugate AO; AOSLO fluorescein angiography (one superficial focus) | Tam 2010 Results; Popovic 2011 abstract; Pinhas 2014 Results and Discussion | total centreline length in the ring over ring area | skeleton length of the binarised image over area | corrected | Before: "30 to 34 mm-1, SD 4 to 7, n 7; 15". The 31.5, 32.3, 34.4 mm-1 of Mo 2016 are correctly copied, but 11 of its 15 subjects have retinal vascular disease (mean FAZ 0.378 mm2, acircularity 1.67): not a healthy target. Healthy data show a rise outward that the report's row hides. A 45 um band at the edge is dominated by the terminal ring itself (one capillary along a 45 um band is already 22 mm-1, my arithmetic) |
| 11 | Loop area per network | 4940, 3954, 5424, 6867 um2 (NFL, RGCL/sIPL, dIPL/sINL, dINL) | SE 529, 505, 603, 585; between-specimen CV 0.38 to 0.48 | 84, 102, 63, 66 loops | 2 mm nasal of fovea | confocal, enclosed loops on the projection | Chan 2012 Results and Table 2 | areas of the faces of the planar graph of one label after projection | areas of connected background regions of the one-slab binary image | confirmed (direct) | The CV is reached only when the three zero entries of Table 2 (no loop measured) are left out; with them 0.38 to 0.60 (my arithmetic) |
| 12 | RPC spacing on the en face projection of the NFL | 30 to 42 um | | 16 eyes of 9 subjects; 9 donor retinas | within 1 mm of the disc edge, six sectors | svOCT; confocal | Yu 2015 Results | line across the RPC direction on the projection of all NFL capillaries: length over number crossed | same on the NFL slab | confirmed (direct) | It is a spacing after projection through the whole NFL, not between neighbours in one plane. Slope against NFL thickness -0.065 (both axes in um), svOCT only, P = 0.006 |
| 13 | RPC skeleton density | 13.6, 11.9, 10.4 mm-1 | SD 0.8, 0.9, 0.9 | 20 | 0.5, 2.5, 5 mm from disc edge | AngioVue montage | Mase 2016 abstract | | skeleton length of the NFL slab over area | confirmed (abstract); body not accessible | |
| 14 | RPC extent | to 7.6 mm temporal of the disc edge; none within 0.9 mm of the fovea | SD 0.7; 0.1 | 20 | along the arcades | AngioVue montage | Mase 2016 abstract | farthest NFL-label capillary along the arcade; nearest to the fovea | same on the NFL slab | confirmed (abstract); body not accessible | See row 47 for a rule that predicts both limits from NFL thickness |
| 15 | Device density, three slabs | SVP 47.8, ICP 45.4, DCP 31.6% (whole image); 50.5, 46.9, 32.7% (parafoveal ring) | SD 2.8, 4.2, 4.4; 2.8, 4.2, 4.3 | 148 eyes of 84 subjects, 22 to 76 y | 3x3 mm at the fovea | AngioVue with projection removal; SVP: ILM to 9 um above IPL/INL; ICP: from there to 6 um below INL/OPL; DCP: from there to 9 um below OPL/ONL | Lavia 2019 Results and Methods | | per cent of pixels above the device's adaptive threshold, slab by slab | confirmed (direct) | No axial length scaling |
| 16 | Device skeleton density | 15.5, 15.3, 16.3 mm-1 | SD 2.0, 1.8, 2.3 | 152 eyes of 95 subjects, 42 +- 25 y | 3x3 mm | AngioVue with projection removal | Garrity 2017 abstract | | skeleton length over area | confirmed (abstract); body not accessible | The sample spans childhood to old age, so its spread contains the age trend |
| 17 | Device flow fraction against eccentricity | SVP 33.0, 32.7, 25.5, 15.9, 11.7; ICP 17.2, 19.0, 12.0, 1.9, 0.4; DCP 18.7, 18.4, 17.7, 15.2, 11.8% at 1, 2, 4, 8, 10 mm temporal | SD 0.1 to 5.0 | 10 | four meridians | PLEX Elite 100 kHz, 3x3 mm montage, large vessels masked | Lavia 2020 Table 1 | relative fall of length density per label along the meridian | flow pixel fraction in 0.1 x 0.8 mm samples | confirmed (direct) | All 15 temporal values and SDs match. Use the shape, not the level: the same group's second sample gives 38.2 / 27.8 / 30.6% at 1 to 3 mm (row 50) |
| 18 | Density profile from the FAZ edge | 33.6, 41.0, 42.8, 43.1, 42.7, 42.5, 41.6% in 200 um rings | SD 3.98 (first ring); 95% CI about +-1.2 | 40 controls, 59.7 +- 7.9 y | 0 to 1.4 mm from the FAZ margin | AngioVue, slab from ILM to 70 um below the IPL, scaled for axial length, large vessels removed by a global threshold | Rosen 2019 Table 3 | ratio of ring densities to the plateau (first ring 0.78) | capillary pixel fraction per ring | confirmed (direct) | Read directly this time |
| 19 | FD-300 | 50.4; 50.8; 51.9% | SD 3.3; 3.4; 3.2 | 792; 148; 504 | 300 um ring around the FAZ | AngioVue | Heidarzadeh 2024 Table 2; Lavia 2019; Li 2022 | | device definition | confirmed (direct) | Rises with FAZ area: FD-300 = 18.1 x area + 47.9, R2 0.32 (Li 2022) |
| 20 | FAZ area, superficial slab | 0.278 mm2; median 0.270 | SD 0.101; range 0.073 to 0.659; IQR 0.120 | 350 eyes of 175 subjects, 27.9 +- 11.9 y | superficial slab | AngioVue, manual, scaled | Linderman 2018 Table 1 (image) | area of the largest vessel-free polygon around the fovea, vessels of all beds above the ICP projected | manual-like outline on the rendered superficial slab | confirmed (direct) | Population data now exist, row 49 |
| 21 | FAZ area, full retina | 0.22 mm2, right-skewed | SD 0.10 | 504, 28 y | all beds | AngioVue "Retina" slab, scaled | Li 2022 Results | same with all beds projected | same on the full slab | confirmed (direct) | |
| 22 | FAZ effective diameter | 633; 622; 614 um | SD 103; 203; 184; range 231 to 916 | 10; 15 eyes; 32 | | AOSLO | Tam 2010; Chui 2012; Chui 2014 | 2 sqrt(area / pi) | | confirmed (direct) | |
| 23 | FAZ by bed | 515 (SVP), 522 (ICP), 740 um (DCP), largest fitting circle | SD 228, 240, 184; P = 0.027 | 10 | | adaptive-optics OCTA | Bonnin 2024 Results | largest empty circle per label | | confirmed (direct) | One of the ten eyes has no avascular zone in the SVP |
| 24 | FAZ acircularity | 1.19 (manual); 1.131 and 1.14 (device) | SD 0.095; 0.038; 0.05; range 1.02 to 1.54 | 350; 792; 148 | | AngioVue | Linderman 2018 Table 1; Heidarzadeh 2024 Table 2; Lavia 2019 | perimeter / (2 sqrt(pi area)) of the polygon through the innermost capillaries | same on the outline; depends on outline smoothing | confirmed (direct) | |
| 25 | FAZ axis ratio | 1.19 (median 1.17); 1.147 | SD 0.119; 0.103; ranges 1.02 to 2.16; 1.015 to 1.516 | 350; 70 | | AngioVue; Triton | Linderman 2018; Shiihara 2018 Table 2 | ratio of the axes of the ellipse with the same second moments | same | confirmed (direct) | |
| 26 | FAZ orientation of the long axis | broad, centred near horizontal: mean -7.0 deg, median -5.8 deg | SD 36.5 deg; IQR 47.6 deg; range -88 to 85 | 350 | | AngioVue | Linderman 2018 Table 1 and Fig 5 legend | angle of the long axis | same | corrected | Before: "near uniform". A uniform angle over 180 deg has SD 52 deg and IQR 90 deg (my arithmetic); the measured IQR is half of that. 60.6% of eyes lie more than 15 deg from both axes, against 67% for a uniform angle |
| 27 | Inner retinal thickness at the FAZ edge (ILM to the OPL/ONL border) | 68 (horizontal), 66 um (vertical) | SD 9; no relation to FAZ size (r 0.26, P 0.16) | 32 | | AOSLO with SD-OCT, manual layers | Chui 2014 Table and Methods | thickness of the model's inner retina, ILM to outer edge of the OPL, where the innermost capillary lies | | confirmed (direct) | Read directly this time. The layer definition matters when the rule is built into a thickness model |
| 28 | FAZ area against central thickness | r = -0.756; -0.0029 mm2 per um (inner retina -0.0035) | 95% CI -0.0032 to -0.0027 | 70; 985 eyes | | OCTA with OCT | Shiihara 2018 correlation table; Li 2022 Results and Table 1 | correlation over simulated eyes | same | confirmed (direct) | Shiihara's areas are not scaled for axial length (area against axial length r = -0.395 there) |
| 29 | FAZ area, two eyes | 5.8% of variance between the eyes of a person (SD 0.024 mm2), 93.1% between persons, 1.1% residual; right minus left 0.002 +- 0.037 mm2, R2 0.884 | | 175; 118 subjects | | OCTA | Linderman 2018 Table 2 (image); Liu 2020 abstract | correlation over simulated pairs | | confirmed (direct; Liu abstract) | For the shape measures 28 to 32% of the variance is residual, so part of "fellow eyes do not share shape" is outline noise; Chui 2014 describes fellow FAZ shapes as similar (7 subjects) |
| 30 | Periarterial capillary-free zone, SVP only | about 30 to 50 um each side (histology, "approximately", no measurements listed); 67.2 um from flow edge to capillary centre (Spectralis OCTA); 50 to 59 um lumen to nearest loop (AOSLO); about 36 to 39 um each side from zone area over artery area (12x12 mm swept source) | SD 25.3 over 1000 sample points; SD of subject means 12 to 15 um | 5 eyes of 3 donors; 20; 3 subjects; 35 eyes | perifovea; 8 to 20 deg; first- and second-order arteries | confocal; OCTA; AOSLO | Balaratnasingam 2018; Arthur 2019 Results and Table; Tang 2021 Table 2 | distance from artery wall to nearest SVP capillary centreline, sampled along the artery | distance from artery edge to the centre of the nearest capillary on the superficial slab | corrected | Before: "between-eye CV 0.38". The paper prints 0.376, which is 25.3 / 67.2: the spread of all sample points. Subject means spread by 11.9 to 14.8 um, a CV near 0.2 (my arithmetic). The same arterioles measure about 100 um on OCTA and 53 to 69 um (lumen) on AOSLO. No dependence on calibre in either OCTA study |
| 31 | Capillary-free zone beside veins | none prominent (histology); 42.7 um (OCTA) | SD 14.4 | as above | | | Balaratnasingam 2018; Arthur 2019 | as 30 for veins | as 30 | confirmed (direct) | Venous zone = 29.1 + 0.571 x eccentricity (deg) + 0.037 x diameter (um), R2 0.017 |
| 32 | ICP and DCP capillaries under arteries | present in all cases; OCTA shows one third of them | 1.80 +- 0.33 against 0.60 +- 0.19 "per 100 mm of retinal artery" as printed | 11 histology and 16 OCTA images | perifovea | confocal against four devices | Balaratnasingam 2018 Results | count deep capillaries crossing the projected zone per artery length | count on the full slab | confirmed (direct) | Different people: donors 69.8 +- 10.5 y, subjects 24 to 51 y; the authors call their analysis qualitative |
| 33 | Diameters by order | a1 8.4, a2 10.9, a3 17.9, a4 31.5; v1 9.8, v2 12.1, v3 18.8, v4 36.7 um; DCP capillary 6.9 | SD 0.8, 1.6, 4.2, 7.6; 0.9, 1.4, 4.0, 6.1; 0.9 | 165, 128, 98, 40; 169, 120, 77, 32; 228 | parafovea 0.5 to 1.4 mm | confocal, lectin or F-actin, lumen | An 2020 Results and Fig 11 legend | Strahler orders upward from the DCP capillaries, mean diameter per order | | confirmed (direct) | 16 eyes of 12 donors, 66.8 +- 21.9 y. The abstract prints a1 as 8.3 |
| 34 | Arteriolar branches to SVP against ICP | 79 : 21; 78 : 22 | | 150 pathways traced from artery to DCP; 422 connections | parafovea | confocal; high-resolution OCT | An 2020; Cabral 2022 | first capillary bed reached by each branch of an artery | | confirmed (direct) | |
| 35 | Arterial supply of the DCP | only from the ICP | | 150 pathways; 8; 10 eyes | parafovea | histology; OCT; AO-OCTA | An 2020; Cabral 2022; Bonnin 2024 | no DCP capillary with an upstream path that avoids the ICP | | confirmed (direct) | Disputed by Nesper 2018; Cabral 2020 writes "fewer direct connections from the SVC to the DCP" |
| 36 | Venous outflow patterns | SVP alone 34% (An) and **32%** (Cabral); with ICP 19 and 30%; with ICP and DCP 18 and 13%; deep venule direct 16 and 21%; ICP alone 8 and 3%; DCP alone 4 and 1%; DCP with SVP 1.7% (An) | | 150; 459 pathways | parafovea | histology; OCT | An 2020 Results; Cabral 2022 Fig 2 legend | classify each venule entering a vein by the beds it drains | | corrected | Before: Cabral type 1A 34%. The text prints 34%, the legend of Fig 2 prints 32%; only 32 fits the paper's own totals (type 1 75%, four main types 96%, all types 100%) |
| 37 | Connections to the large vessels | 11 outflow pathways per mm2; 9 +- 3 inflow, 10 +- 3 outflow per mm2 | | 16; 8 eyes | parafovea, perifovea | histology; OCT | An 2020; Cabral 2022 | count a3 and v3 segments per area | | confirmed (direct) | These are all pathways. Those that drain the DCP are 39% (An) and 35% (Cabral) of them: 4.3 and 3.5 per mm2 (my arithmetic), see section 2 |
| 38 | Arteriole and venule pairs around the fovea | about 9; about 7 per 3x3 mm scan | | 16; 41 eyes | parafovea | histology; AngioVue | Yu 2010 abstract; Bonnin 2015 abstract | count arterioles and venules crossing a circle of 1.2 mm radius | count on the superficial slab | confirmed (abstract); bodies not accessible | |
| 39 | Arterioles feeding the terminal ring | about 2.9 | | 16 donor eyes | FAZ edge | histology | Yu 2010 abstract | count arterioles with a short path to the ring | | confirmed (abstract); body not accessible | |
| 40 | Path from feeding arteriole (wider than 8 um) to capillary; branch order | 447 um; median order 6 | range 178 to 817; 1 to 9 | 31; 35 vessels | around the FAZ | adaptive optics | Neriyanuri 2023b Table 1 | graph distance and number of junctions from the nearest upstream vessel wider than 8 um | | confirmed (direct) | |
| 41 | Segment length; tortuosity | 230 um; 1.31 | SD 128, 0.40; ranges 33 to 702, 1.06 to 2.73 | 46 segments | around the FAZ | adaptive optics | Neriyanuri 2023a Table | length between junctions; length over chord | | confirmed (direct) | Segments chosen for flow tracking |
| 42 | Junction exponent at capillary junctions | 2.13 (arteriolar), 2.19 (venular) | ranges 0.85 to 3.60; 0.75 to 5.84 | 17; 16 junctions | around the FAZ | adaptive optics | Neriyanuri 2023b Table 1 | x solving R0^x = R1^x + R2^x at each junction | | confirmed (direct) | |
| 43 | Deep draining venule on structural OCT | 20.5 um | SD 2.5 | the larger of 146 interplexus connections | perifovea | high-resolution OCT | Cabral 2022 Results | diameter of venules crossing the INL | | confirmed (direct) | Histology: v3 18.8 +- 4.0 um (row 33) |
| 44 | Spread of anatomical density between specimens | CV 0.19 to 0.24 per network; 0.16 for the sum of four | | 11 specimens, one field each | 2 mm nasal | confocal | Chan 2012 Table 2 | CV of per-eye area fraction over simulated eyes | | confirmed as arithmetic (direct) | It is an upper bound for a per-eye factor: one small field per eye, so the spread within an eye is inside it. The two eyes of one donor are the two densest specimens (sums 97 and 102 against 62 to 80). In vivo capillary length density has CV 0.10 (16 healthy eyes, Pinhas 2014) and 0.11 (5, Popovic 2011) |
| 45 | Spread of device density between eyes | CV 0.06, 0.09, 0.14 (SVP, ICP, DCP) | | 148 | 3x3 mm | AngioVue | Lavia 2019 | | CV over rendered eyes | confirmed (direct) | |
| 46 | Change of device density with age | -0.064 (SVP), -0.055 (ICP), -0.076 (DCP) points per year | all P < 0.01 | 148 | 3x3 mm, whole image | AngioVue | Lavia 2019 Results | | slope over rendered eyes of different age | corrected | Before: "-0.06 to -0.09 in all three plexuses". -0.086 belongs to the two-slab deep complex (ICP + DCP together) |
| 47 | NEW. Where radial peripapillary capillaries exist, from NFL thickness | present where the NFL is thicker than 17.9 um; device density = 0.84 x (1 - (1 - 0.19)^k), k = (NFL thickness - 17.9 um) / 9 um; half of the ceiling (42%) at 48 um; dense bed to about 5.0 mm (superotemporal) and 5.5 mm (inferotemporal) from the disc centre | R2 0.85 | 10 eyes, 30 +- 5 y | 8 x 8 mm centred on the disc | AngioVue montage, NFL slab, large vessels removed, 15 um transverse resolution, scaled for axial length | Jia 2017 Results and Methods | RPC length per NFL volume constant; RPCs only where the model's NFL exceeds about 18 um | binarised NFL slab against the model's NFL thickness, sector by sector | new (direct) | Gives the two-dimensional map the report could not find. Whether it reproduces Mase 2016 (none within 0.9 mm of the fovea, reach of 7.6 mm) depends on the NFL thickness model: a check to run. 0.19 per 9 um layer is at instrument resolution |
| 48 | NEW. Capillary length per area, between-eye spread and sex | CV 0.10; men 45.0 +- 3.0, women 40.0 +- 2.0 mm-1; inferior 44.0 +- 4.2, temporal 39.0 +- 5.4 mm-1; rises with inner retinal thickness up to about 100 um | | 16 healthy eyes, 21 to 29 y | within 800 um of the foveal centre | AOSLO fluorescein angiography | Pinhas 2014 Results | CV over simulated eyes of ring length density | | new (direct) | |
| 49 | NEW. FAZ area in population studies | 0.27 mm2, 5th to 95th percentile 0.08 to 0.47 (total retina, Caucasian, 45 to 84 y); 0.32 mm2 (Malay, over 50 y) | SD 0.12; 0.11 | 1004; 1184 eyes | | Spectralis 10 x 10 deg, manual, magnification adjusted; Optovue | Welzel 2026 Results and Table 2; Teo 2022 abstract | as 20 and 21 | as 20 and 21 | new (direct; Teo abstract) | Women +0.04 mm2 (95% CI 0.03 to 0.06); no relation to age from 45 to 84 y; -0.01 to -0.02 mm2 per mm of axial length after correction for magnification |
| 50 | NEW. Device flow fraction against eccentricity, second sample | SVP 38.2, 24.4, 20.6; ICP 27.8, 13.7, 4.1; DCP 30.6, 22.4, 22.7% at 1 to 3, 4 to 6, 7 to 9 mm temporal; DCP plateau from about 6 mm | SD 4.1 to 4.3; 2.9 to 5.5; 5.1 to 7.0 | 10 healthy eyes (group mean age 53.6 y) | temporal | PLEX Elite 200 kHz, same custom slabs | Torres-Villaros 2026 Table 1 | as 17 | as 17 | new (direct) | Same laboratory, same slabs, faster instrument: levels are 5 to 12 points above row 17, the falls are the same (SVP -46%, DCP -25%, ICP nearly gone) |
| 51 | NEW. Capillary-free zone as area ratio | zone area over artery area 0.83 (first-order arteries, 94.1 +- 16.1 um on OCTA) and 1.14 (second-order, 62.4 +- 9.4 um) | SD 0.16; 0.29 | 35 healthy eyes | along the major arteries in a 12 x 12 mm scan | swept-source OCTA, superficial slab, semi-automatic | Tang 2021 Table 2 | | low-signal area along the artery over the artery's area | new (direct) | Zone width per side about 39 and 36 um (my arithmetic): the same absolute width beside wider and narrower arteries |
| 52 | NEW. Arteries and veins can be told apart from the deep slab | graders reach 94.7 +- 2.6% when they use deep vortices to mark veins; 75.4 +- 6.0% with the capillary-free zone alone; 50.4% unaided | | 9 graders, 18 scans | 3x3 and 6x6 mm | AngioVue en face slabs | Xu 2019 abstract | | vortices of the rendered deep slab must lie on veins often enough for the same rule to work | new (abstract) | A test of the deep slab that needs no number for vortex size |
| 53 | NEW. Slab limit between the superficial plexus and the ICP | 67% of the GCL + IPL thickness below the NFL/GCL border (the density minimum between the two) | | | macula and around the disc | projection-resolved OCTA | Hormel 2021, section 6.1 | depth of the minimum of capillary length between SVP and ICP labels | slab boundary for rendered volumes | new (direct; a review by the group that measured it) | Replaces Campbell 2017's "80% of the ganglion cell complex", which fails near the disc |

Other numbers of the report that were checked and confirmed: Campbell 2017 Table 1 (0.28 +- 0.05, 0.31 +- 0.04, 0.17 +- 0.03; 0.22 +- 0.05, 0.21 +- 0.07,
0.22 +- 0.04 merged; 0.13 +- 0.06, 0.15 +- 0.07; RPCP 0.30 +- 0.09; peripheral sample at 7 mm temporal; merge "approximately 6-7 mm temporal to the fovea";
direct); An 2021 controls (7.37, 7.35, 7.36, 8.50 um; counts 127.6, 119.8, 88.4, 57.1; two beds counted at 6 mm and one at 9 mm from the disc centre;
direct); Linderman 2017 (0.257 +- 0.104, 0.036 to 0.57; automatic 0.234 +- 0.093; women 0.279, men 0.230; error 8.29% mean, 31.36% maximum; table images,
direct); Shiihara 2018 Table 2 and sex (direct); Heidarzadeh 2024 Table 2 and "R-squared below 0.034" (direct); Cabral 2020 (126 shortest paths, all
through the deep complex; direct); Tam 2010 FAZ and its table of fluorescein-angiographic sizes (direct); Chui 2012 and 2014 FAZ sizes, 13% (0.1 to 27%)
between fellow eyes (direct); An 2018 (40.2 +- 10.1% against 52.1 +- 9.3%; 10.2 against 8.2 um; abstract); Dubis 2012 ranges (abstract; means and
rho-squared values by tool only); Coscas 2016, Iafe 2016, Shahlaee 2016, Sampson 2017, Magrath 2017, Yu 2014, Yu 2018, Chandrasekera 2018, Fouquet 2017,
Muraoka 2018, Mammo 2015, Snodderly 1992, Weinhaus 1995 (abstracts; every quoted number matches).

---

## 2. Corrections, before and after

| # | Where in the report | Before | After | Where it stands | Kind |
|---|---|---|---|---|---|
| 1 | A (layers and depths), F (depth), key numbers | Scoles 2009, macaque: RPCs "about 20 um apart in depth and are not layered" | "The transverse separation of RPC vessels in ex-vivo measures was approximately 20 um": a spacing sideways, not in depth. The paper says RPCs fill the NFL except its innermost 10 to 20 um; it gives no spacing in depth and does not say "not layered". Its in vivo thicknesses (104, 78 um) have a depth sampling step of about 26 um | Scoles 2009, Results and Methods | misreading |
| 2 | C (shape), table row 26, design point 6 | orientation of the FAZ long axis "close to uniform" | broad but centred near horizontal: median -5.8 deg, IQR 47.6 deg, SD 36.5 deg (uniform would give IQR 90 deg, SD 52 deg) | Linderman 2018 Table 1 | conclusion not supported by the numbers |
| 3 | B2, table row 8 | Chan 2012 densities "17 eyes" | 11 specimens (the eyes kept for perfusion morphometry); 17 eyes of 14 donors is the whole study | Chan 2012 Tables 1 and 2 | n |
| 4 | D, G, table row 30 | capillary-free zone: "Between subjects ... CV of 0.38" | 0.376 is the paper's figure but equals SD over mean of all 1000 sample points; subject means have SD 11.9 to 14.8 um, CV about 0.2 | Arthur 2019 Results and Table | spread attributed to the wrong level |
| 5 | G (age), table row 46 | device density falls "0.06 to 0.09 percentage points per year in all three plexuses" | 0.064 (SVP), 0.055 (ICP), 0.076 (DCP); 0.086 is the combined deep complex | Lavia 2019 Results | attribution |
| 6 | E (venous table), table row 36 | Cabral 2022 type 1A "34" | 32% (Fig 2 legend, consistent with the totals); the text misprints 34% | Cabral 2022 Results and Fig 2 | source prints two values |
| 7 | B2, C, table row 10, key numbers | 31.5, 32.3, 34.4 mm-1 (Mo 2016) used with Tam 2010 as the healthy capillary length per area | Mo's cohort is 4 healthy and 11 vasculopathic subjects. Healthy eyes: 30.3 to 34.0 at the edge band (Tam 2010, n 7), 36 to 38 to 500 to 750 um (Popovic 2011, n 5), 35 rising to 46, mean 42.0 +- 4.2 over 300 to 800 um (Pinhas 2014, n 16) | Mo 2016 Methods; row 10 | cohort; better evidence |
| 8 | B1, table row 5, key numbers, design point 5 | "Living capillaries are 4 to 5 um wide", sure: high; "about 5 um, SD 1 um" | 4.3 to 7.3 um by adaptive optics depending on instrument and selection; Wang 2011: 5.1 uncorrected, 4.6 corrected, 3 of 7 subjects without a FAZ. A central value of 5 to 6 um with SD 1 to 1.5 um covers the studies; sure: medium | row 5 | contrary evidence; incomplete quotation |
| 9 | B5, E, design points 3 and 4 | deep collecting venules "about 0.3 mm apart", from about 10 outflow pathways per mm2 | About 10 per mm2 counts every venule that enters a vein, of which a third drain the SVP alone. Pathways that carry DCP blood: 39% of 11 (An 2020) and 35% of 10 (Cabral 2022), that is 4.3 and 3.5 per mm2, about 0.5 mm apart if each holds one vortex (my arithmetic). This matches the pig value of 0.3 to 0.6 mm that the report quotes | An 2020 Results; Cabral 2022 Results | derived number does not follow |
| 10 | C (sex), key numbers | women's FAZ larger "by about 0.05 to 0.12 mm2" | 0.04 to 0.06 mm2 where images are scaled or the sample is a population: 0.049 (Linderman 2017), 0.057 (Lavia 2019), 0.051 (Heidarzadeh 2024, unscaled), 0.04 (Welzel 2026, n 1004). The 0.116 of Shiihara 2018 is from unscaled images, in which area also falls with axial length (r = -0.395) | cited tables | range inflated by an unscaled study |
| 11 | C (axial length), key numbers | "After scaling, area does not depend on axial length" | True in three small samples (116, 42, 32 subjects). In 1004 adults a weak inverse relation remains after correction for magnification: -0.01 mm2 per mm (95% CI -0.02 to -0.004, P = 0.002). Teo 2022 also reports larger FAZ with shorter eyes | Welzel 2026 Results; Teo 2022 abstract | contrary evidence |

Smaller points, no change of value: the report's 6.5 mm for 22.5 deg depends on its 0.291 mm per degree (Lavia 2020 writes 7.5 mm for the same angle);
Lavia 2020's nasal ICP limit is inconsistent inside the paper (row 1); the 0.64 mm field given for Chan 2012 is not in that manuscript (row 8); the
unit "per 100 mm of retinal artery" in Balaratnasingam 2018 is the paper's own and probably a misprint.

---

## 3. Contrary evidence and missed sources

**Radial peripapillary capillaries: a map and a rule (Jia 2017, direct).** Ten healthy eyes, AngioVue montage of 8 x 8 mm on the disc, NFL slab,
large vessels removed. Density of the bed and NFL thickness are tied by one curve (R2 0.85): no capillaries of this bed where the NFL is thinner
than 17.9 um, a ceiling of 84% of pixels, 19% apparent area density per 9 um layer at the instrument's resolution, overlap from about 40 um of NFL,
half the ceiling at 48 um. Dense bed (above half the ceiling) to about 5.0 mm superotemporally and 5.5 mm inferotemporally from the disc centre and
over regions above and below the macula; the outer edge varies between people. The report lists "RPC map: no quantitative two-dimensional map
could be opened" among the unknowns; this is the map, and it turns "where the NFL is thick" into a threshold a simulation can apply to its own
NFL thickness model. The group's review adds that in thick NFL the capillaries stack "approximately every 47 um" and are absent below 18 um
(Hormel 2021).

**Capillary length per area in healthy foveas (Pinhas 2014 direct; Popovic 2011 abstract).** See rows 10 and 48. Together with Tam 2010 they give a
profile in true length units that the report lacks: about 32 mm-1 in the band at the edge, 35 at 300 to 400 um from the centre, about 46 from 400 to
800 um (one superficial focus of an AOSLO, so deep capillaries are partly missed). Between healthy eyes the CV is 0.10, and fellow eyes agree.
This is the only spread of an anatomical density measured in living eyes, and it is half of the 0.2 the report proposes from donor fields.

**Living capillary lumen above 5 um (Sobczak 2025 direct; Warner 2020 direct; Lombardo 2013 abstract).** AOSLO: capillaries analysed for flicker
response average 6.0 +- 1.5 um, arterioles 14.4 +- 4.8 um; another AOSLO study lists capillary baselines of 6.01 to 9.17 um (a few selected vessels);
adaptive optics imaging of parafoveal capillaries in 8 healthy control eyes gives 7.31 +- 1.59 um. The gap between "living 4 to 5 um" and "fixed
7 to 8.5 um", which the report calls the finding, is therefore not established: living estimates overlap the lectin-labelled histology (6.9 +- 0.9 um).

**FAZ in populations (Welzel 2026 direct; Teo 2022 abstract).** Row 49 and corrections 10 and 11. Also: no relation of FAZ area to age between 45 and
84 years (n 1004), which outweighs the three positive slopes the report cites (two of them from samples whose ages spread by 20 to 25 years SD and are indexed from childhood to over 80);
Coscas 2016 (abstract) even finds a smaller FAZ in its group aged 60 and over, which the report does not mention.

**Density against eccentricity, second sample (Torres-Villaros 2026, direct).** Row 50. Confirms the shape of Lavia 2020 (ICP nearly absent by 7 to
9 mm, DCP flat beyond about 6 mm, SVP halved) and shows that the levels are not transferable even inside one laboratory. The report's design point
that Lavia 2020 Table 1 is "the best calibration target for the image model" should read: its ratios along the meridian are.

**Does the ICP end or merge?** The report sets Campbell 2017 (merge at 6 to 7 mm) against Lavia 2020 (thins and ends). Stated instrument resolutions
explain the difference: Campbell's flow signal has an axial resolution of 20 um (split spectrum), Lavia's 6.3 um, Hirano's 7 um, and the two beds are
24 to 30 um apart at 6 to 7 mm. The projection-resolved group has not withdrawn the merge (Hormel 2021). Two independent samples now show the slab
between SVP and DCP emptying (rows 17 and 50), so "ends" is the better supported reading (my inference). The report's worry about An 2021 (two beds
counted at 6 mm, one at 9 mm) is weaker than stated: those distances are from the disc centre in eight directions, and by the paper's own layout
the fovea sits at the 3 mm temporal position, so the 6 mm fields lie between about 3 mm (temporal) and about 9 mm (nasal) from the fovea (my
arithmetic). The paper states for which beds densities "were calculated", not how many beds exist.

**Serial or parallel.** The report's last design point calls the path "mainly serial". Its own sources say hybrid: a third of venous pathways drain
the SVP alone (An 2020, Cabral 2022), and Cabral 2022 concludes "a parallel circuit in the SVC and ICP, as well as an in-series circuit through the
DCP". Cabral 2020's 126 paths are shortest paths on a graph, a statement about geometry; its authors write that this "does not mean a complete
absence" of superficial connections. The review of the projection-resolved group argues against a serial order from oxygen measurements in macaques
and from plexus-specific responses, and calls the network "neither strictly serial nor parallel" (Hormel 2021, section 6.2).

**Capillary-free zone (Tang 2021, direct).** Row 51: about 36 to 39 um per side by an area method in 35 healthy eyes, against 67 um from flow edge
to capillary centre in Arthur 2019. Both find the width independent of arterial calibre between about 60 and 130 um (device calibre). Tang's
Discussion quotes two further numbers that were not opened at their sources: an older histological mean width of "50 um posteriorly and 120 um
peripherally", and Mase 2016's zone areas of 0.050 +- 0.007 and 0.070 +- 0.009 mm2 per 0.5 x 0.5 mm square beside first- and second-order branches
(about 50 and 70 um per side if the zone runs the length of the square, my arithmetic).

**Slab limits and the FAZ (Hormel 2021; Spaide and Curcio 2017 abstract).** Row 53. The review also states that the plexuses "merge into a single
capillary ring" at the fovea, that the FAZ "should be measured on the en face OCTA of the entire inner retina" and that a superficial or deep FAZ "is
not anatomically meaningful". Default device slabs for the superficial plexus contain deep-plexus vessels in the central macula on all three
instruments tested (Spaide and Curcio 2017). Both support the report's caution about deep-slab FAZ values and weigh against building on
Bonnin 2024's larger deep FAZ (n 10) without a caveat.

**Arteries, veins and vortices (Xu 2019, abstract).** Row 52: a realism test for the deep slab.

**Opened, little to take:** Barbosa 2019 (62 donor retinas, shape measures of RPC networks against age; no lengths or spacings in the text
searched). A web search for the number or spacing of deep-plexus vortices in humans found nothing.

---

## 4. Internal contradictions and conclusions the numbers do not support

1. "Orientation uniform" against the report's own figures (IQR 48 deg). Correction 2.
2. "Collecting venules about 0.3 mm apart" for the deep plexus mixes all outflow pathways with deep ones. Correction 9. The deep plexus then has
   units nearer 0.5 mm, which fits its appearance better and matches the pig.
3. "An eye-level density factor with CV near 0.2 ... should come out as CV 0.06 to 0.14 in device density if the instrument model saturates".
   The 0.2 is an upper bound (row 44) and the in vivo length density has CV 0.10 (row 48), close to the device values. The saturation argument is a
   conjecture with nothing behind it; a per-eye factor with CV about 0.1 needs no saturation.
4. "Living 4 to 5 um against fixed 7 to 8.5 um: the disagreement is the finding." Not once the other adaptive optics studies are counted.
   Correction 8.
5. "RPCs about 20 um apart in depth": not in the source. Correction 1. The model's depth structure of this bed has no measurement in either
   species; row 47 gives a relation that a rendered image can be tested against instead.
6. Fellow eyes "share the size of the FAZ and hardly its shape": size yes (93% between persons). For shape, a third of the variance is residual
   (outline noise) and only 13 to 18% lies between persons; the statement is about noisy measures as much as about anatomy (row 29).
7. Table row 10 and key numbers present 30 to 34 mm-1 as the capillary length "at the FAZ edge (all depths)". Tam chose that band because it holds
   a single layer; the number says little about density a few hundred micrometres out (row 10).
8. Key numbers: three beds "80% falling to 10% from 4 to 8 mm" is offered as where beds exist; it is a detection rate (row 2).
9. Device density of the deep plexus "about equal" on PLEX Elite: true at 1 to 2 mm temporal in Lavia 2020 (18 to 19% for both), but superior and
   inferior the same table has DCP above ICP at 1 mm (29.1 against 24.8; 26.5 against 22.2) and the second sample has 30.6 against 27.8.
   The report's conclusion (a matter of slabs, anatomy roughly equal) stands.

---

## 5. What remains uncertain, and how much it matters for a simulation

| Open point | State after this check | Weight for the simulation |
|---|---|---|
| True lumen of living capillaries | 4.3 to 7.3 um across adaptive optics methods; histology 6.9 to 8.6 um | Small for the image (the instrument draws every capillary 11 um or wider). Larger for any flow or signal-strength model and when comparing with histological area fractions. Carry it as a parameter with a range, not as a constant |
| Anatomical density of each bed away from the two histology fields | Still two fields (2 mm nasal of the fovea, 3 mm above the disc), n 11 and 12. New: length per area in the fovea in vivo (rows 10, 48), relative counts to 9 mm from the disc (An 2021) | Large. It sets mesh size everywhere. Anchor: about 21 to 27 mm of capillary per mm2 for each network at 2 mm nasal (area fraction over diameter, my arithmetic confirming the report's), with device profiles for the fall outward |
| Whether the ICP ends or merges, and where nasally | Two samples show the slab emptying by 7 to 9 mm temporal; nasal limit between 9 mm and beyond 10 mm (source inconsistent) | Small inside a 6 x 6 mm macular scan; decisive for widefield images |
| Size and regularity of deep vortices | Not measured in humans. Indirect: 3.5 to 4.3 deep-draining pathways per mm2 (about 0.5 mm), pig 0.3 to 0.6 mm | Large for how a deep slab looks. Tests available: blind comparison, and row 52 |
| Depth structure of the radial peripapillary bed | No measurement of spacing in depth in humans or macaques | Medium. Row 47 constrains the projected result |
| Width of the capillary-free zone and its dependence on calibre | 36 to 67 um per side on OCTA by definition used; 30 to 50 um in histology as an estimate from pictures; flat between 60 and 130 um of device calibre; nothing measured below that except "not as pronounced" beside arterioles | Medium. Visible in every superficial slab. Use one width with a taper for arterioles and state the definition used when testing |
| Spread of capillary density between eyes | 0.10 in vivo (length), at most 0.2 in donor fields, 0.06 to 0.14 device | Medium. Sets how different the eyes of a dataset look. Prefer 0.1 |
| Layers at the FAZ edge and a larger deep FAZ | One study of 10 eyes for the larger deep FAZ; the projection-resolved group and histology describe one ring | Small to medium. Define the ground-truth FAZ on all beds projected |
| FAZ against age and axial length | No age effect in 1004 adults of 45 to 84 y; weak inverse relation with axial length | Small. Tie FAZ to the foveal pit and sex; an optional -0.01 to -0.02 mm2 per mm of axial length |
| Serial or parallel flow, arterial supply of the DCP | Hybrid in both tracing studies; one OCTA study shows an arteriole reaching the DCP | None for a static image; decides artery or vein labels of deep capillaries, which must be declared as model output |
| Topology of the meshes (sides, junction degree, angles, segment lengths per bed) | Not found by the report, not found here | Medium. Loop area (row 11) and length density are the only constraints |
| Absolute device densities | Differ by 5 to 12 points between two samples of one laboratory | Large for calibration: fit ratios and profiles; treat levels as depending on instrument, sampling speed and software version |
| Numbers still not seen directly | Wang 2011 and Dubis 2012 bodies; all IOVS papers without a PubMed Central copy (Mase 2016, Garrity 2017, Iafe 2016, Coscas 2016, Yu 2010, Yu 2018, Chandrasekera 2018, Muraoka 2018, Fouquet 2017, Mammo 2015, Tan 2015); Henkind 1967 and Snodderly 1992 (scanned) | Rows 13, 14, 16, 38, 39 rest on abstracts. Row 47 now backs rows 13 and 14 with a paper read in full |

---

## 6. What could not be opened, and what was tried

- **Wang 2011, Dubis 2012** (PubMed Central holds them but releases no XML): Europe PMC full-text service (error 500), NCBI efetch (front
  matter only), the PubMed full-text tool (empty text, abstract returned), the PubMed Central page by direct request (a browser check, three and
  two attempts). Read as abstracts through the PubMed tool and as quotations through a page-reading tool; both agree with the report.
- **Tam 2010, Chui 2014, Heidarzadeh 2024, Pinhas 2014**: the PubMed Central page answered a direct request; read in full.
  **Rosen 2019, Chui 2012, Balaratnasingam 2018, Provis 2013, Hormel 2021, Chen 2018**: NCBI efetch XML or the PubMed full-text tool; read in full.
- **IOVS papers without a PubMed Central copy**: the publisher's site returns a script stub to a direct request; Europe PMC lists them as not open
  and not in PMC. Abstracts only.
- **Henkind 1967, Snodderly 1992** (scanned): PubMed Central PDF (browser check), publisher PDFs (no PDF returned, or error 403), Europe PMC
  render (error 403). Abstract (Snodderly) or nothing (Henkind).
- Tables of **Linderman 2017 and 2018** exist only as images: fetched from the Europe PMC file service and read.

---

## 7. Sources opened in this check

Retrieved through PubMed, PubMed Central and Europe PMC. "direct", "abstract", "tool" as defined above. New = not in the report.

1. An D, et al. 2018. Exp Eye Res 170:13-19. <https://doi.org/10.1016/j.exer.2018.02.006> (abstract)
2. An D, et al. 2020. Invest Ophthalmol Vis Sci 61(10):3. <https://doi.org/10.1167/iovs.61.10.3> (direct)
3. An D, et al. 2021. Transl Vis Sci Technol 10(2):6. <https://doi.org/10.1167/tvst.10.2.6> (direct)
4. Arthur E, et al. 2019. Invest Ophthalmol Vis Sci 60(6):1833-1844. <https://doi.org/10.1167/iovs.18-25294> (direct)
5. Balaratnasingam C, et al. 2018. Am J Ophthalmol 189:55-64. <https://doi.org/10.1016/j.ajo.2018.02.007> (direct)
6. Barbosa M, et al. 2019. Sci Rep 9:13464. <https://doi.org/10.1038/s41598-019-49443-z> (direct, searched only; new)
7. Bedggood P, Ding Y, Metha A. 2024. Biomed Opt Express 15(2):558-578. <https://doi.org/10.1364/BOE.511093> (direct)
8. Bonnin S, et al. 2015. Retina 35(11):2347-2352. <https://doi.org/10.1097/IAE.0000000000000839> (abstract)
9. Bonnin S, et al. 2024. Sci Rep 14:15540. <https://doi.org/10.1038/s41598-024-65534-y> (direct)
10. Cabral D, et al. 2020. Invest Ophthalmol Vis Sci 61(6):44. <https://doi.org/10.1167/iovs.61.6.44> (direct)
11. Cabral D, et al. 2022. Transl Vis Sci Technol 11(6):2. <https://doi.org/10.1167/tvst.11.6.2> (direct)
12. Campbell JP, et al. 2017. Sci Rep 7:42201. <https://doi.org/10.1038/srep42201> (direct)
13. Chan G, et al. 2012. Invest Ophthalmol Vis Sci 53(9):5502-5514. <https://doi.org/10.1167/iovs.12-10265> (direct, accepted manuscript)
14. Chandrasekera E, et al. 2018. Invest Ophthalmol Vis Sci 59(11):4327-4344. <https://doi.org/10.1167/iovs.18-24105> (abstract)
15. Chen FK, et al. 2018. Transl Vis Sci Technol 7(1):6. <https://doi.org/10.1167/tvst.7.1.6> (direct)
16. Chui TY, et al. 2012. Optom Vis Sci 89(5):602-610. <https://doi.org/10.1097/OPX.0b013e3182504227> (direct)
17. Chui TY, et al. 2014. Invest Ophthalmol Vis Sci 55(10):6870-6877. <https://doi.org/10.1167/iovs.14-15446> (direct)
18. Coscas F, et al. 2016. Invest Ophthalmol Vis Sci 57(9):OCT211-23. <https://doi.org/10.1167/iovs.15-18793> (abstract)
19. Dubis AM, et al. 2012. Invest Ophthalmol Vis Sci 53(3):1628-1636. <https://doi.org/10.1167/iovs.11-8488> (abstract; tool)
20. Fouquet S, et al. 2017. Invest Ophthalmol Vis Sci 58(13):5754-5763. <https://doi.org/10.1167/iovs.17-22097> (abstract)
21. Garrity ST, et al. 2017. Invest Ophthalmol Vis Sci 58(12):5548-5555. <https://doi.org/10.1167/iovs.17-22036> (abstract)
22. Heidarzadeh HR, et al. 2024. Eye (Lond) 38(18):3434-3442. <https://doi.org/10.1038/s41433-024-03320-w> (direct)
23. Hirano T, et al. 2018. Sci Rep 8:9380. <https://doi.org/10.1038/s41598-018-27536-5> (direct)
24. Hormel TT, Jia Y, Jian Y, Hwang TS, Bailey ST, Pennesi ME, Wilson DJ, Morrison JC, Huang D. 2021. Plexus-specific retinal vascular anatomy and pathologies as seen by projection-resolved optical coherence tomographic angiography. Prog Retin Eye Res 80:100878. <https://doi.org/10.1016/j.preteyeres.2020.100878> (direct, section 6; new)
25. Iafe NA, et al. 2016. Invest Ophthalmol Vis Sci 57(13):5780-5787. <https://doi.org/10.1167/iovs.16-20045> (abstract)
26. Jia Y, Simonett JM, Wang J, Hua X, Liu L, Hwang TS, Huang D. 2017. Wide-Field OCT Angiography Investigation of the Relationship Between Radial Peripapillary Capillary Plexus Density and Nerve Fiber Layer Thickness. Invest Ophthalmol Vis Sci 58(12):5188-5194. <https://doi.org/10.1167/iovs.17-22593> (direct; new)
27. Lavia C, et al. 2019. Retina 39(2):247-258. <https://doi.org/10.1097/IAE.0000000000002413> (direct)
28. Lavia C, et al. 2020. Sci Rep 10:1474. <https://doi.org/10.1038/s41598-020-58359-y> (direct)
29. Li Q, et al. 2022. Ophthalmol Sci 2(2):100134. <https://doi.org/10.1016/j.xops.2022.100134> (direct)
30. Linderman R, et al. 2017. Transl Vis Sci Technol 6(3):16. <https://doi.org/10.1167/tvst.6.3.16> (direct, tables as images)
31. Linderman RE, et al. 2018. Transl Vis Sci Technol 7(5):20. <https://doi.org/10.1167/tvst.7.5.20> (direct, tables as images)
32. Liu M, et al. 2020. Jpn J Ophthalmol 64(2):171-179. <https://doi.org/10.1007/s10384-020-00719-2> (abstract)
33. Lombardo M, Parravano M, Serrao S, Ducoli P, Stirpe M, Lombardo G. 2013. Analysis of retinal capillaries in patients with type 1 diabetes and nonproliferative diabetic retinopathy using adaptive optics imaging. Retina 33(8):1630-9. <https://doi.org/10.1097/IAE.0b013e3182899326> (abstract; new)
34. Magrath GN, et al. 2017. Retina 37(11):2102-2111. <https://doi.org/10.1097/IAE.0000000000001458> (abstract)
35. Mammo Z, et al. 2015. Invest Ophthalmol Vis Sci 56(9):5074-5086. <https://doi.org/10.1167/iovs.15-16773> (abstract)
36. Mase T, et al. 2016. Invest Ophthalmol Vis Sci 57(9):OCT504-10. <https://doi.org/10.1167/iovs.15-18877> (abstract)
37. Mendis KR, et al. 2010. Invest Ophthalmol Vis Sci 51(11):5864-5869. <https://doi.org/10.1167/iovs.10-5333> (abstract)
38. Mo S, et al. 2016. Invest Ophthalmol Vis Sci 57(9):OCT130-40. <https://doi.org/10.1167/iovs.15-18932> (direct)
39. Muraoka Y, et al. 2018. Invest Ophthalmol Vis Sci 59(15):5847-5853. <https://doi.org/10.1167/iovs.18-25301> (abstract)
40. Neriyanuri S, et al. 2023. PLoS One 18(10):e0292962. <https://doi.org/10.1371/journal.pone.0292962> (direct)
41. Neriyanuri S, et al. 2023. Invest Ophthalmol Vis Sci 64(10):15. <https://doi.org/10.1167/iovs.64.10.15> (direct)
42. Nesper PL, Fawzi AA. 2018. Invest Ophthalmol Vis Sci 59(10):3858-3867. <https://doi.org/10.1167/iovs.18-24710> (direct)
43. Pinhas A, Razeen M, Dubow M, Gan A, Chui TY, Shah N, Mehta M, Gentile RC, Weitz R, Walsh JB, Sulai YN, Carroll J, Dubra A, Rosen RB. 2014. Assessment of perfused foveal microvascular density and identification of nonperfused capillaries in healthy and vasculopathic eyes. Invest Ophthalmol Vis Sci 55(12):8056-66. <https://doi.org/10.1167/iovs.14-15136> (direct; new)
44. Popovic Z, Knutsson P, Thaung J, Owner-Petersen M, Sjöstrand J. 2011. Noninvasive imaging of human foveal capillary network using dual-conjugate adaptive optics. Invest Ophthalmol Vis Sci 52(5):2649-55. <https://doi.org/10.1167/iovs.10-6054> (abstract; new)
45. Provis JM, et al. 2013. Prog Retin Eye Res 35:63-81. <https://doi.org/10.1016/j.preteyeres.2013.01.005> (direct)
46. Rosen RB, et al. 2019. Am J Ophthalmol 203:103-115. <https://doi.org/10.1016/j.ajo.2019.01.012> (direct)
47. Sampson DM, et al. 2017. Invest Ophthalmol Vis Sci 58(7):3065-3072. <https://doi.org/10.1167/iovs.17-21551> (abstract)
48. Scoles D, et al. 2009. BMC Ophthalmol 9:9. <https://doi.org/10.1186/1471-2415-9-9> (direct)
49. Shahlaee A, et al. 2016. Am J Ophthalmol 161:50-5.e1. <https://doi.org/10.1016/j.ajo.2015.09.026> (abstract)
50. Shiihara H, et al. 2018. Sci Rep 8:10143. <https://doi.org/10.1038/s41598-018-28530-7> (direct)
51. Snodderly DM, Weinhaus RS. 1990. J Comp Neurol 297(1):145-163. <https://doi.org/10.1002/cne.902970111> (abstract)
52. Snodderly DM, Weinhaus RS, Choi JC. 1992. J Neurosci 12(4):1169-1193. <https://doi.org/10.1523/JNEUROSCI.12-04-01169.1992> (abstract)
53. Sobczak M, Walker BR, Gast T, Cassavaugh N, Carmichael-Martins A, Burns SA. 2025. Response of capillaries and small arterioles to full-field flicker is not dependent on local ganglion cell thickness. Biomed Opt Express 16(1):42-56. <https://doi.org/10.1364/BOE.544772> (direct; new)
54. Spaide RF, Curcio CA. 2017. Evaluation of Segmentation of the Superficial and Deep Vascular Layers of the Retina by Optical Coherence Tomography Angiography Instruments in Normal Eyes. JAMA Ophthalmol 135(3):259-262. <https://doi.org/10.1001/jamaophthalmol.2016.5327> (abstract; new)
55. Tam J, Martin JA, Roorda A. 2010. Invest Ophthalmol Vis Sci 51(3):1691-1698. <https://doi.org/10.1167/iovs.09-4483> (direct)
56. Tan PE, et al. 2012. Invest Ophthalmol Vis Sci 53(9):5728-5736. <https://doi.org/10.1167/iovs.12-10017> (direct, accepted manuscript)
57. Tan PE, et al. 2015. Invest Ophthalmol Vis Sci 56(6):3989-3996. <https://doi.org/10.1167/iovs.14-15879> (abstract)
58. Tang W, Guo J, Zhuang X, Zhang T, Wang L, Wang K, Chang Q, Liu W, Xu G. 2021. Wide-Field Swept-Source Optical Coherence Tomography Angiography Analysis of the Periarterial Capillary-Free Zone in Branch Retinal Vein Occlusion. Transl Vis Sci Technol 10(2):9. <https://doi.org/10.1167/tvst.10.2.9> (direct; new)
59. Teo ZL, Sun CZ, Chong CCY, Tham YC, Takahashi K, Majithia S, Teo CL, Rim TH, Chua J, Schmetterer L, Cheung CMG, Wong TY, Cheng CY, Tan ACS. 2022. Normative Data and Associations of OCT Angiography Measurements of the Macula: The Singapore Malay Eye Study. Ophthalmol Retina 6(11):1080-1088. <https://doi.org/10.1016/j.oret.2022.05.010> (abstract; new)
60. Torres-Villaros H, Gaudric A, Dulière C, Erginay A, Lavia C, Le Boité H, Couturier A. 2026. Retinal Capillary Loss Is More Severe in the Midperiphery Than in the Macula in Eyes With Diabetic Retinopathy Compared to Healthy Eyes. Transl Vis Sci Technol 15(10):19. <https://doi.org/10.1167/tvst.15.10.19> (direct; new)
61. Wang Q, et al. 2011. Invest Ophthalmol Vis Sci 52(9):6292-6299. <https://doi.org/10.1167/iovs.10-6424> (abstract; tool)
62. Warner RL, de Castro A, Sawides L, Gast T, Sapoznik K, Luo T, Burns SA. 2020. Full-field flicker evoked changes in parafoveal retinal blood flow. Sci Rep 10:16051. <https://doi.org/10.1038/s41598-020-73032-0> (direct; new)
63. Weinhaus RS, et al. 1995. Exp Eye Res 61(1):1-16. <https://doi.org/10.1016/s0014-4835(95)80053-0> (abstract)
64. Welzel AM, Wagner FM, Lenz K, Gericke A, Fieß A, Wild PS, Lackner KJ, Beutel ME, Schmidtmann I, Münzel T, Tüscher O, Schattenberg J, Konstantinides S, Pfeiffer N, Schuster AK. 2026. Foveal Avascular Zone and Its Associations - An Analysis Using OCTA: Results From the Gutenberg Health Study. Transl Vis Sci Technol 15(10):39. <https://doi.org/10.1167/tvst.15.10.39> (direct; new)
65. Xu X, Yannuzzi NA, Fernández-Avellaneda P, Echegaray JJ, Tran KD, Russell JF, Patel NA, Hussain RM, Sarraf D, Freund KB. 2019. Differentiating Veins From Arteries on Optical Coherence Tomography Angiography by Identifying Deep Capillary Plexus Vortices. Am J Ophthalmol 207:363-372. <https://doi.org/10.1016/j.ajo.2019.06.009> (abstract; new)
66. Yu PK, et al. 2010. Invest Ophthalmol Vis Sci 51(12):6735-6743. <https://doi.org/10.1167/iovs.10-5415> (abstract)
67. Yu PK, Cringle SJ, Yu DY. 2014. Exp Eye Res 129:83-92. <https://doi.org/10.1016/j.exer.2014.10.020> (abstract)
68. Yu PK, et al. 2015. PLoS One 10(8):e0135151. <https://doi.org/10.1371/journal.pone.0135151> (direct)
69. Yu PK, et al. 2018. Invest Ophthalmol Vis Sci 59(1):108-116. <https://doi.org/10.1167/iovs.17-22542> (abstract)

Not opened in this check (cited by the report, of low weight for the targets): Chan 2015, Krawitz 2017, McLeod 2010, Tam 2011, Henkind 1967
(not accessible).
