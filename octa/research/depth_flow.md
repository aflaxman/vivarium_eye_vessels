# Depth of the retinal vessels, connections between the plexuses, and blood flow

Status: complete (research pass of 2026-12-02). Topic: depth_flow. Healthy adult human retina; disease is out of scope.

How to read this report
- Every number was read in a source opened in this session. The place in the source is given. Section 5 holds the reading
  notes in the order of reading (N1 ... N26); sections 1-4 are written from them and point to them.
- "Full text" means either the raw full text (PubMed Central through the PubMed tool, or a PDF read as text and image: N1-N6, N8,
  N10, N22 viscosity law, N26) or the full page opened through the fetch tool, which answers questions about the page with a small
  model (marked "through WebFetch" in section 5). Numbers of the second kind were asked for verbatim with their table or figure and
  are consistent with the abstracts, but a design decision that hangs on one such number should have it checked against the page.
- [ANIMAL] marks animal values. [Derived] marks arithmetic of mine on printed numbers. "DEVICE quantity" marks OCTA densities
  (a property of an instrument's image); they are kept apart from anatomical quantities.
- Depths are below the inner limiting membrane (ILM). Eccentricity is distance from the foveal centre. 1 degree of visual angle
  is 0.291 mm on the retina at 24 mm axial length (Dubis 2012, Methods).
- Abbreviations: NFL nerve fibre layer, GCL ganglion cell layer, IPL / OPL inner / outer plexiform layer, INL / ONL inner / outer
  nuclear layer, GCC = NFL + GCL + IPL; SVP superficial vascular plexus (in the GCL; "SCP" in some papers), RPCP radial
  peripapillary (nerve-fibre-layer) plexus, ICP intermediate ("MCP" middle) plexus, DCP deep plexus, SVC = RPCP + SVP, DVC = ICP +
  DCP; FAZ foveal avascular zone.
- According to PubMed: the bibliographic records, abstracts and PubMed Central full texts used here were retrieved through
  PubMed; every source is listed with its DOI link in section 6 and in depth_flow.sources.json.
- Files: 83 sources in depth_flow.sources.json (49 opened in full text, 34 as abstract only); depth_flow.searches.json logs
  158 tool calls, of which 84 are searches (69 PubMed, 15 web) and the rest fetches, abstract look-ups and ID conversions.

## 1. Answers to the questions

### A. Depth

#### A1. Thickness of the retinal layers by position

In vivo, Spectralis automated segmentation, ETDRS sectors (central disc 1 mm; inner ring 0.5-1.5 mm from the centre; outer ring
1.5-3 mm). Najeeb et al. 2022, Table 2 (308 healthy Indian eyes; group under 30 y, 50 eyes; mean +- SD, um) (N15):

| Layer | Centre | Inner sup | Inner nas | Inner inf | Inner temp | Outer sup | Outer nas | Outer inf | Outer temp |
|---|---|---|---|---|---|---|---|---|---|
| RNFL | 9.9 +- 2.0 | 22.6 +- 2.2 | 20.1 +- 1.7 | 24.4 +- 2.5 | 16.3 +- 1.0 | 35.9 +- 4.5 | 46.8 +- 5.3 | 39.5 +- 5.2 | 17.5 +- 1.1 |
| GCL | 11.2 +- 2.8 | 53.2 +- 3.7 | 50.8 +- 4.3 | 52.4 +- 4.3 | 47.1 +- 4.5 | 36.4 +- 2.6 | 41.0 +- 2.9 | 34.9 +- 3.0 | 38.1 +- 3.6 |
| IPL | 17.1 +- 2.4 | 41.9 +- 2.6 | 41.9 +- 2.9 | 41.7 +- 3.0 | 40.5 +- 3.0 | 29.2 +- 2.2 | 31.5 +- 2.4 | 28.1 +- 2.4 | 32.8 +- 2.3 |
| INL | 13.8 +- 2.6 | 39.6 +- 3.1 | 39.4 +- 3.3 | 40.7 +- 4.0 | 36.8 +- 3.4 | 32.5 +- 2.0 | 35.4 +- 2.1 | 32.4 +- 2.6 | 33.9 +- 2.2 |
| OPL | 20.8 +- 4.6 | 32.2 +- 7.0 | 29.5 +- 3.4 | 34.7 +- 9.8 | 32.0 +- 4.7 | 25.6 +- 1.9 | 27.9 +- 2.2 | 27.3 +- 3.7 | 27.5 +- 2.1 |
| ONL (+ Henle) | 84.5 +- 9.8 | 67.6 +- 10.0 | 72.6 +- 7.3 | 60.9 +- 10.5 | 66.1 +- 6.9 | 59.9 +- 6.4 | 57.4 +- 5.4 | 50.7 +- 5.8 | 55.0 +- 6.0 |
| Total | 246.6 +- 18.7 | 338.5 +- 13.8 | 337.1 +- 14.2 | 335.1 +- 14.3 | 320.5 +- 14.6 | 298.1 +- 12.5 | 317.8 +- 13.1 | 289.6 +- 13.3 | 281.3 +- 13.7 |

[Derived] depth of the layer boundaries below the ILM from these means (um), NFL-GCL / GCL-IPL / IPL-INL / INL-OPL / OPL-ONL:

| Sector | NFL-GCL | GCL-IPL | IPL-INL | INL-OPL | OPL-ONL |
|---|---|---|---|---|---|
| Centre (0-0.5 mm) | 10 | 21 | 38 | 52 | 73 |
| Inner temporal | 16 | 63 | 104 | 141 | 173 |
| Inner nasal | 20 | 71 | 113 | 152 | 182 |
| Inner superior | 23 | 76 | 118 | 157 | 190 |
| Inner inferior | 24 | 77 | 118 | 159 | 194 |
| Outer temporal | 17 | 56 | 88 | 122 | 150 |
| Outer nasal | 47 | 88 | 119 | 155 | 183 |
| Outer superior | 36 | 72 | 102 | 134 | 160 |
| Outer inferior | 40 | 74 | 102 | 135 | 162 |

- A second Spectralis data set agrees: Nieves-Moreno 2017 (297 Caucasian eyes, age group 18-33 y; means): total 277 centre,
  331-351 inner ring, 284-322 outer ring; RNFL inner 17-26, outer 19 (temporal) / 38 (superior) / 41 (inferior) / 53 (nasal);
  GCL inner 46.5-50.7, outer 31.5-35.0; IPL inner 42-44, outer 27.5-31.9 um (N13). Invernizzi 2018 (200 white eyes) holds
  every layer by sector but only the abstract could be opened (N16).
- Histology (Curcio 2011; 18 donors of 40-92 y; resin sections; NOT corrected for a median shrinkage of 14.5%, 29% in the fovea),
  1 mm nasal / 1 mm temporal: NFL 18.4 / 11.1; GCL 72.8 / 56.7; IPL 36.9 / 35.3; INL 63.9 / 59.1; OPL (synaptic + pedicles)
  13.8 / 12.9; Henle 48.9 / 54.5; total neurosensory retina 336.6 / 323.6 um; foveal centre 158.8 um (205 um corrected). GCL
  thickest at 0.8-1 mm and down to 13.8-19.6 um at 3 mm; IPL thickest (38.5 um) at 1.5 mm; OPL sublayers first appear at 0.4 mm
  (N12). Histology and Spectralis draw the INL / OPL / Henle borders differently (INL 59-64 um in histology against 37-41 um in
  the Spectralis inner ring; the Spectralis "OPL" is the thin bright band and Henle's layer goes to the ONL), so the two sets
  must not be mixed within one depth model.
- With age (Demirkaya 2013; Topcon / Iowa): pericentral GCL -0.103 um per year, peripheral IPL -0.046, peripapillary RNFL
  -0.133 um per year (N16). INL, IPL and OPL peak at about 6 deg eccentricity (Trinh 2021) (N16).
- NOT OPENED AS NUMBERS: per-layer thickness against eccentricity in steps finer than the ETDRS rings (Curcio's database and
  Trinh's 8 x 8 grid are in figures or supplements), and any layer thickness beyond 3 mm eccentricity.

#### A2. Shape of the foveal pit

| Study | n, device | Depth (um) | Rim-to-rim diameter (mm) | Maximum slope (deg) | Other |
|---|---|---|---|---|---|
| Dubis 2009 (N14) | 39 emmetropes, Stratus | 122 (SD 20.2) | 1.97 (SD 0.177) | 12.2 (SEM 0.32) | left-right r = 0.92 / 0.87 / 0.86 |
| Wagner-Schuman 2011 (N14) | 90 adults, Cirrus | 114 +- 25 (Caucasian), 129 +- 19 (African American) | 1.88 +- 0.16, 2.07 +- 0.22; range 1.54-2.51 | 11.9 +- 2.9, 12.3 +- 2.3 | scale corrected for axial length |
| Dubis 2012 (N14) | 42, Cirrus | 116 +- 26 (48-156) | 1.85 +- 0.23 (1.12-2.40) | 12.5 +- 3.2 (5.1-21.0) | volume 0.081 +- 0.035 mm3 |
| Chui 2012 (N14) | 15 eyes, Spectralis | 122 +- 29 | crest to crest 2.37 +- 0.34; width at half depth 0.91 +- 0.15 | - | central thickness 223 +- 36 um; maximum at the crest 343 +- 23 um |
| Chui 2014 (N24) | 32, Spectralis | - | - | - | central thickness 214 +- 26 um |
| Scheibe 2014 (N26) | 230 subjects, Spectralis | 121 [Derived] | 1.99 [Derived] | - | central minimum 230 +- 19 um |

Published parametric models (both for the ILM-to-RPE thickness profile along a radius through the pit):
1. Difference of two Gaussians with a common centre (Dubis 2009, Eq. 1): F(x) = A1 exp(-(x - mu)^2 / (2 s1^2)) -
   A2 exp(-(x - mu)^2 / (2 s2^2)) + z. Depth, diameter and slope are read off the fit (rim = zero slope). The paper prints no
   population values of A1, A2, s1, s2.
2. Scheibe 2014 (Eq. 2), one radial direction at a time, r in mm, thickness above the central thickness in mm:
   M(r) = mu sigma^2 r^gamma exp(-mu r^gamma) + alpha (1 - exp(-mu r^gamma)); rim at r_rim = ((alpha + sigma^2) / (mu sigma^2))^(1/gamma).
   Population values (Table 1, 5184 fits, 12 directions x 432 scans): mu 1.28 (SD 0.290), sigma 0.471 (0.0649), gamma 1.69
   (0.243), alpha 0.0586 (0.0452); fit error 1.40 um. The four parameters differ between directions of one eye (asymmetric pit).
   [Derived] total thickness for the mean parameters and a central thickness of 230 um: 230 / 308 / 351 / 328 / 302 um at
   0 / 0.5 / 1 / 1.5 / 2 mm, tending to 289 um.
The pit is tied to the vessels: FAZ area against pit volume rho^2 = 0.46 (Dubis 2012); central thickness against FAZ diameter
r = -0.80 (Chui 2012, 2014); in 6.7% of 110 healthy eyes the INL is continuous across the centre and in 7.3% the inner layers
are completely separated (Tick 2011, abstract) (N18).

#### A3. Nerve fibre layer round the disc and along the arcades

- Decline with distance from the disc centre (Gabriele 2007, 12 eyes, linear mixed model): -50.9 um/mm inferior, -53.7 superior,
  -53.2 nasal, -32.8 temporal (95% CI about +- 7.5); superior, inferior and temporal profiles first rise to a peak and then
  fall; mean disc radius 1.2 +- 0.1 mm. At 1.7 mm from the centre Stratus OCT reads 103 um overall (72 temporal, 128 superior,
  79 nasal, 133 inferior); the research prototype of that paper reads about 50 um more everywhere (segmentation convention) (N17).
- Histology at the 3.5 mm ring (Cohen 2008, 17 post-mortem eyes): 60.3 +- 19.5 um overall; superior 75.3, inferior 69.4, nasal
  48.1, temporal 49.2; thinner on larger rings with unchanged quadrant shares (N18). In vivo values are about 100 um.
- Along the arcades the NFL stays above 48 um to about 5.0 mm (superotemporal) and 5.5 mm (inferotemporal) from the disc centre
  (Jia 2017) (N10). In the macula the Spectralis RNFL is 16-24 um in the inner ring and 17.5 (temporal) to 47 um (nasal) in the
  outer ring (table above); at 8-9.5 deg nasal 50 um (Liu 2017) (N23).
- The large vessels are part of this layer: on a 3.4 mm circle the main vessels add 100-150 um locally and about 13% of the
  NFL overall; main temporal vein / artery at 80 / 82 deg (superior) and 272 / 282 deg (inferior) with SD 7-13 deg, and the NFL
  peaks sit on them (Hood 2008) (N23).

#### A4. Where each plexus lies relative to the layers

All sources that locate the plexuses agree on the layers; they differ in where they draw slab limits.

| Plexus | Histology (human, confocal) | OCTA density peak | Slab limits in use |
|---|---|---|---|
| RPCP / NFL plexus | in the NFL, inner aspect near the disc (Yu 2015; Tan 2012; Chan 2012; Chandrasekera 2018) | peak in the NFL in the peripapillary region, no trough toward the SVP (Campbell 2017); also seen 3-5 deg from the fovea (Hirano 2018) | ILM to NFL-GCL boundary |
| SVP | GCL, plus the superficial IPL (Chan 2012); "between the ILM and the GCL/IPL border" (An 2020) | in the GCL; in the parafovea two peaks, a small one at the NFL-GCL junction and a larger broad one within the GCL; in the perifovea one, shifted toward the ILM nasally, superiorly, inferiorly (Hirano 2018) | NFL-GCL boundary to 67% of (GCL+IPL) below it, the density minimum (Hormel 2021); or inner 80% of the GCC (Campbell 2017); or ILM to 55 um above the outer IPL boundary (Nesper 2018) |
| ICP | border of IPL and superficial INL (Tan 2012); deep IPL + superficial INL (Chan 2012); inner boundary of the INL (Chandrasekera 2018) | sharp peak at the inner border of the INL (Campbell 2017; Hirano 2018) | outer 20% of the GCC to the middle of the INL (Campbell); 55 to 6 um above the outer IPL boundary (Nesper) |
| DCP | deep INL and its border with the OPL (Tan 2012; Chan 2012; An 2020); outer boundary of the INL (Chandrasekera 2018) | sharp peak at the outer border of the INL (Campbell 2017; Hirano 2018) | middle of the INL to the outer border of the OPL (Campbell; An 2021); 6 um above to 50 um below the outer IPL boundary (Nesper) |

Shape in depth: the NFL plexus and the DCP are laminar (planar); the SVP and the ICP are three-dimensional meshes (Chan 2012;
An 2020: SVP "three-dimensional ... with numerous vertical connections to the ICP", ICP most tortuous with irregular loops,
DCP "highly planar" with closed loops). The capillary-free gaps lie within the IPL (SVP-ICP) and within the INL (ICP-DCP)
(Campbell 2017). Where the NFL is thick its capillaries stack: one, two, three overlapping capillaries at NFL 40, 80, 120 um,
none below 17.9 um (Jia 2017, stacked-layer fit). Position of the SVP against GCL thickness (Iwasaki & Inomata 1986,
histology): none where the GCL is under 15 um; on the OUTER boundary of the GCL where it is 15-45 um (foveal slope, temporal
perifovea); within the GCL where it is over 45 um; on the INNER boundary where there is a distinct NFL (non-temporal
perifovea); touching both boundaries where the GCL is again under 15 um (beyond the perifovea).

#### A5. Depth model (table asked for)

Two kinds of number are given per cell: (a) [Derived] depth of the bounding layer boundary from the Spectralis thickness of
A1 (ring means, so "1 mm" stands for 0.5-1.5 mm and "2 mm" and "3 mm" for 1.5-3 mm; T / N / S / I = temporal / nasal / superior /
inferior); (b) the depth of the OCTA flow peak measured by Lavia 2020 on the TEMPORAL meridian (PLEX Elite, 10 young eyes, N6).

| Plexus | Bounded by | Edge of the FAZ (about 0.3 mm) | 0.5 mm | 1 mm | 1.5 mm | 2 mm | 3 mm | 6 mm | Sources |
|---|---|---|---|---|---|---|---|---|---|
| Retina (ILM at 0; total thickness) | ILM to RPE | inner retina (ILM to OPL-ONL) 68 +- 9 (horizontal), 66 +- 9 (vertical) | total 308 [Derived, Scheibe] | total 351 [Derived, Scheibe]; ring mean 320 T / 337 N / 338 S / 335 I | total 328 [Derived, Scheibe] | total 302 [Derived, Scheibe] | ring mean 281 T / 318 N / 298 S / 290 I | not opened | Chui 2014; Scheibe 2014; Najeeb 2022 |
| NFL plexus (RPCP) | ILM to NFL-GCL; only where NFL > 17.9 um | absent | absent (NFL 10 um in the central disc) | 0 to 16 T / 20 N / 23 S / 24 I, i.e. at the threshold: absent temporally, sparse elsewhere | - | 0 to 17 T (absent) / 47 N / 36 S / 40 I (one layer) | same ring | along the arcades NFL > 48 um to 5.0-5.5 mm from the disc centre: one to two stacked layers; temporal raphe side: absent | Jia 2017; Najeeb 2022; Hirano 2018 |
| SVP | NFL-GCL to 67% of GCL+IPL below it (the SVP-ICP watershed) | no ganglion-layer capillaries; they start at about 1.25 deg = 0.36 mm, on the outer GCL boundary while the GCL is 15-45 um | merging with the layer below | band 16-75 T / 20-82 N / 23-86 S / 24-87 I; OCTA peak 67 (T) | - | band 17-65 T / 47-95 N / 36-80 S / 40-82 I; OCTA peak depth not printed | same ring; OCTA peak depth not printed | OCTA: 36-38 um above the ICP, about 65 above the DCP [Derived from the separations] | Hormel 2021; Iwasaki 1986; Wang 2011; Lavia 2020 |
| ICP | IPL-INL boundary (outer IPL to the middle of the INL) | part of the single ring | converged with the others inside 0.5 mm | boundary 104 T / 113 N / 118 S / 118 I; OCTA peak 115 (T) | - | boundary 88 T / 119 N / 102 S / 102 I; OCTA peak 109 (T) | same ring; OCTA 91 at 4 mm (about 100 at 3 mm, [Derived] by interpolation) | still a peak in a minority of eyes temporally (3 plexuses in 80% of eyes at 4 mm, 10% at 8 mm); density < 5% from 5.6 mm T, 6.5 S, 5.5 I, 8.9 N | Campbell 2017; Najeeb 2022; Lavia 2020 |
| DCP | INL-OPL boundary (middle of the INL to outer OPL) | the single ring is formed by the capillaries of the INL, as one layer, in an inner retina 66-68 um thick | converged inside 0.5 mm; at 0.36 mm the whole vascular band is 24-37 um thick | boundary 141 T / 152 N / 157 S / 159 I; OCTA peak 157 (T) | - | boundary 122 T / 155 N / 134 S / 135 I; OCTA peak 157 (T) | same ring; OCTA 121 at 4 mm (about 139 at 3 mm, [Derived] by interpolation) | OCTA: 30 um below the ICP; about 65 below the SVP; beyond 8 mm 50-55 below the SVP | Wang 2011; Chui 2014; Najeeb 2022; Lavia 2020 |

Separations measured on OCTA (peak to peak, temporal meridian, Lavia 2020): SVP-ICP 48 um at 1 mm and 36 um at 7 mm; ICP-DCP
42 um at 1 mm, [Derived, taking the printed ranges "109 to 91" and "157 to 121" to run from 2 mm to 4 mm] 48 at 2 mm and 30 at
4 mm, then as printed 30 at 6 mm, 24 at 7 mm, 18 at 8 mm; SVP-DCP about 100 um at 1 mm, 70 at
5 mm, about 50 from 8 to 11 mm (up to 55). Hirano 2018: ICP and DCP still about 25 um apart at 22.5 deg temporal. Jia 2017
(quoting Campbell): ICP-DCP 35-50 um in the macula. These equal the INL thickness of A1 (37-41 um inner ring, 32-35 um outer
ring) within about 15 um, which is what "the two planes bracket the INL" predicts.

Caveats for the table: (1) absolute OCTA peak depths run 10-35 um deeper than the Spectralis boundaries at the same place (115
against 104 um for the ICP and 157 against 141 um for the DCP at 1 mm; 109 against 88 and 157 against 122 um at 2 mm, temporally); devices, axial scaling, group averaging after alignment at the RPE, and
the downward tail of the flow signal all differ, so the separations are firmer than the absolute depths. (2) Ring means hide
the steep change between 0.3 and 1 mm. (3) Beyond 3 mm only Lavia's temporal separations exist.

Rule that the sources support for a simulation: build the layer boundaries (pit model for the ILM-to-RPE thickness, ring or
grid thickness per layer, NFL profile from the disc), then put the DCP on the INL-OPL boundary as a plane, the ICP at the
IPL-INL boundary with some depth spread into the inner INL, the SVP as a volume mesh through the GCL (and the NFL plexus through
the NFL where it is thicker than about 18 um, one capillary layer per 40 um), and check the result against the peak
separations above.

#### A6. Depth of the large arteries and veins; crossings

What the opened sources fix (N2, N18, N23, N25):
- Arteries and veins "were always found at the level of the SVP", "infrequently" reach the level of the ICP and are never at the
  level of the DCP (An 2020; parafovea; a4 31.5 +- 7.6 um, v4 36.7 +- 6.1 um). They "touch the ganglion cell layer and lie in the
  similar position to that of superficial capillaries" (Iwasaki & Inomata 1986). The largest arcade vessels "interweave between
  the NFL and GCL" (Campbell 2017); near the disc they "travel in the RNFL" (Hood 2008), and a vessel in the NFL can be large
  enough to extend into the GCL (Liu 2017). At 6 mm from the disc they run "within the superficial layer", at 9 mm "at a
  slightly more superficial plane" than the single capillary plexus (An 2021).
- Arterioles lie anterior (toward the vitreous) to neighbouring venules: all 20 eyes of Nesper & Fawzi 2018.
- Crossings in healthy eyes near the disc: artery on top in 140 of 170 = 82.4% [Derived from Table 2 of Tomita 2023]. The vein
  keeps a circular lumen and narrows at the crossing by 16.0 +- 7.9% (young adults) or 22.0 +- 8.8% (older controls) when it passes
  under the artery and by 13.1 +- 5.5% / 21.1 +- 10.2% when it passes over (Tomita 2023); 21.0 +- 12.9% in 150 eyes without
  ocular disease, more under a wider artery (r = 0.42), and the vein "abruptly" changes direction to pass the artery (Kumagai
  2014). Under an artery the vein "seemed to run deep"; over an artery it lies between the ILM and the arterial wall (Muraoka
  2013, diseased eyes, qualitative).
- In OCT cross-section arteries show a bright wall on both the vitreous and the choroid side, veins only on the vitreous side
  (Adejumo 2022; Ouyang 2014); the lumen is oval with an hourglass flow pattern (Muraoka 2013).
NOT FOUND: any measurement of how far vessels bulge toward the vitreous, of the depth of the lumen centre against diameter, or
of the vertical displacement of the lower vessel at a crossing. [Inference of mine: a 150 um vessel in a 100 um NFL must bulge
inward or reach below the NFL.]

### B. Connections between the plexuses

#### B1. Evidence for serial, parallel or mixed organisation in humans

| Source | Method, place | Finding |
|---|---|---|
| An 2020 (N2) | histology, 16 donor eyes, 0.5-1.4 mm, 150 inflow + 150 outflow pathways traced | arterioles feed SVP then ICP (79%) or ICP directly (21%); DCP fed only from the ICP; venules of all three plexuses reach the veins, alone (45.8%) or after converging (54.1%); "series and parallel" |
| Cabral 2022 (N24) | High-Res OCT (3 um axial), 8 healthy eyes, perifovea, 422 + 459 connections | 78% / 22%, DCP fed only from the ICP; outflow 74-75% by superficial venules, 21% by deep-complex venules, 3% ICP, 1% DCP; "a parallel circuit in the SVC and ICP and an in-series circuit through the DCP" |
| Chandrasekera 2018 (N18) | histology, 5 donor eyes, next to the disc | only the SVP receives branches directly from precapillary arterioles and drains directly to postcapillary venules; four inflow and four outflow patterns to the other beds; series and parallel |
| Cabral 2020 (N5) | dense OCTA graph, 14 eyes, shortest artery-to-vein paths (126) | every shortest path runs through the deep complex, none stays in the SVC; predominantly serial |
| Nesper & Fawzi 2018 (N4) | OCTA 3 x 3 mm, 20 eyes, manual tracing | arterioles and venules of the SVP connect to each plexus, including direct arteriole-to-DCP links; parallel ("hammock") plus anastomoses |
| Campbell 2017 (N1) | PR-OCTA, 9 eyes | diving arterioles and (clearer) diving venules seen in the inter-plexus slabs; a venule gives a radiating capillary net in all three plexuses |
| Bonnin 2015; Muraoka 2018; Xu 2019; Hirano 2018 (N18, N3) | OCTA | DCP (and ICP in one study) = vortices that converge on a vessel which ascends to a superficial venule; vortex centres identify veins with 94.7% accuracy |
| Freund 2018 (N7) | OCTA, vein occlusion | all 101 collaterals run in the deep complex (indirect) |
| Hormel 2021 review (N8) | - | a strictly serial circuit is contradicted by oxygen profiles and by plexus-specific flow changes; "neither strictly serial nor parallel" |
| [ANIMAL] Fouquet 2017 pig; Paques 2003 mouse; Kornfield 2014 rat (N18, N21) | histology / in vivo | pig: arteries feed only the SVP, deep plexus drains by venules to major veins, serial; mouse: about 70% of arteriolar-side connections lead to the deep layer; rat: about 70% of the blood passes the superficial capillaries first |

Reading: the two human studies that traced every connection in three dimensions (histology and 3 um OCT) agree to within a
few percent, and both give a mixed circuit: SVP and ICP each have their own arteriolar inlets and venular outlets (parallel),
while the DCP has no arteriolar inlet of its own and is fed through the ICP (serial), and drains by its own collecting venules.

#### B2. Connection rules with numbers

| # | Rule | Number | Source |
|---|---|---|---|
| 1 | Density of feeding pathways (arteriole branches that leave a superficial artery and reach capillaries) | 11 per mm2 (histology, 150 in 12.9 mm2); 9 +- 3 per mm2 (OCT) | An 2020 Results; Cabral 2022 Results |
| 2 | Density of draining pathways | 11 per mm2; 10 +- 3 per mm2 | same |
| 3 | First target of an arteriole that leaves an artery | SVP capillaries, then on to the ICP: 79% (78%); straight to the ICP with no branch to the SVP: 21% (22%); straight to the DCP: 0% | An 2020 Fig. 9; Cabral 2022 |
| 4 | Supply of the DCP | always from the ICP, by terminal arterioles "a1" of 8.4 +- 0.8 um with strong smooth-muscle actin that stops abruptly before the DCP capillaries | An 2020 |
| 5 | SVP capillaries that run artery to vein inside the SVP without touching the ICP | "many instances" (no count) | An 2020, Suppl. Fig. S2 |
| 6 | Number of connections SVP-ICP against ICP-DCP | more SVP-ICP than ICP-DCP (qualitative). [ANIMAL rat, one data set: SVP-ICP 77.2, SVP-DCP 26.9, ICP-DCP 253.0 branches per mm2 - the opposite order] | An 2020 Fig. 2A; Leahy 2015 Fig. 5 |
| 7 | Collecting venules (order v3) per plexus | SVP 219, ICP 181, DCP 118 in 12.9 mm2 = 17.0, 14.0, 9.1 per mm2 [Derived] | An 2020 Results |
| 8 | How venules reach a vein | SVP venule alone 34.2%; ICP alone 7.6%; DCP alone 4.0%; ICP + SVP joined 18.9%; DCP + SVP 1.7%; DCP + ICP 15.6%; all three joined 17.9% | An 2020 Fig. 10 |
| 9 | Same by OCT | through superficial venules 74-75% (three subtypes 34%, 30%, 13%); deep-complex venule (DCP venule joined by ICP venules) reaching the vein on its own 21%; ICP venule alone 3%; DCP venule alone 1% | Cabral 2022 Fig. 2 |
| 10 | Deep plexus unit ("vortex") | capillary loops converge on a central v3 venule (18.8 +- 4.0 um); 9.1 such venules per mm2, i.e. one per 0.11 mm2, mean spacing about 0.33 mm [Derived]; [ANIMAL pig] watersheds 300-600 um wide, each drained by one or two venules | An 2020; Fouquet 2017 |
| 11 | Where the vortices sit | their centres lie along the course of the superficial venules / coincide with venules of the GCL | Bonnin 2015; Muraoka 2018; Xu 2019 |
| 12 | Course of a DCP collecting venule | "highly variable lengths within the DCP": far from a vein a long course in the DCP and an oblique ascent; next to or under a vein a short vertical course. They are angled toward their vein and "typically receive ICP draining venules" on the way | An 2020 Fig. 5C; Cabral 2022 Fig. 5 |
| 13 | SVP and ICP venules | short, formed next to a vein by merging v2 segments; 80% of ICP venules are formed by two capillaries | An 2020; Cabral 2022 |
| 14 | Diameters by order (lumen, perfusion-fixed flat mounts, no shrinkage correction) | DCP capillary 6.9 +- 0.9 (n = 228); a1 8.4 +- 0.8; a2 10.9 +- 1.6; a3 17.9 +- 4.2; a4 (artery) 31.5 +- 7.6; v1 9.8 +- 0.9; v2 12.1 +- 1.4; v3 18.8 +- 4.0; v4 (vein) 36.7 +- 6.1 um; capillaries +0.04 um per year of age | An 2020 Fig. 11 |
| 15 | Apparent diameter of inter-plexus connecting vessels on OCT | 20.5 +- 2.5 um (146 vessels; includes optical blur) | Cabral 2022 |
| 16 | Arterioles and venules round the parafovea | about nine pairs; each arteriole about 10 generations and 3.5 Horton-Strahler orders within 1.2 mm; about 2.9 arterioles supply the terminal ring; on OCTA 7 pairs per 3 x 3 mm | Yu 2010; Bonnin 2015 |
| 17 | Distance along the network from the feeding arteriole (first vessel > 8 um) to a capillary | 447 um (178-817), branch order median 6 (1-9); capillary segment length 230 +- 128 um (33-702) | Neriyanuri 2023 (PLoS One Table 1; IOVS Table 1) |
| 18 | Next to the disc | only the SVP is fed and drained directly; the radial peripapillary capillaries are fed from the SVP and drain into SVP venules | Chandrasekera 2018; An 2020 Fig. 5 |
| 19 | Across the temporal raphe | DCP capillaries of one vortex cross the raphe and connect to arterioles and venules of the other hemifield | Nesper & Fawzi 2018 Figs 7-8 |
| 20 | Flow-control points | smooth-muscle actin strong in arteries, arterioles, a1 and at venule-to-vein junctions; stronger on the arterial than the venous side of SVP and ICP; nearly absent in the DCP | An 2020 Figs 6-8 |

#### B3. What an en face OCTA of each plexus shows of the connectors

- Thin slabs placed in the capillary-free gaps (within the IPL and within the INL) show the connectors as isolated short
  segments or dots; diving venules are clearer than diving arterioles (Campbell 2017, Fig. 6).
- In a DCP slab the centre of each vortex is the foot of an ascending venule (Hirano 2018 Fig. 4; Bonnin 2015; Muraoka 2018);
  a rule "veins start from DCP vortices" labels arteries and veins 94.7% correctly (Xu 2019).
- Vertical connectors are hard to tell from the projection tail of the vessel above; direct arteriole-to-DCP links could be
  confirmed only where the course was oblique (Nesper & Fawzi 2018). Shortest-path analysis is biased toward ICP routes and
  projection removal may delete deep connections (Cabral 2020, limitations).
- Amplitude-decorrelation OCTA is "equally sensitive to axial and transverse flow" below a Doppler angle of 10 deg and gains
  9.9% over 30 deg (Tokayer 2013, phantom), so a vertical connector is not invisible by orientation; it is small in the en face
  plane (one spot of beam width) and confounded by projection.
- Connectors appear wide: 20.5 +- 2.5 um on 3 um-resolution OCT (Cabral 2022) against 8-19 um in histology.

### C. Blood flow

#### C1. Velocities by class of vessel (table asked for)

| Class | Lumen (um) | Velocity (mm/s) | Spread | n | Who, how | Source |
|---|---|---|---|---|---|---|
| Main arteries near the disc | 39-134 | [Derived] mean over the lumen 0.424 x D^0.76: 10.1 at 65 um, 14.0 at 100 um, 17.2 at 130 um | exponent of flow on D: 2.76 +- 0.16 | 12 eyes | healthy adults, bidirectional laser Doppler velocimetry + photographic diameters; flow fit Q = 2e-5 x D^2.76 uL/min as quoted by Arciero 2013 (units inferred; the fit gives 2.0 uL/min at 65 um against 2.30 measured by Zhong 2008, and 30 uL/min for four 105 um arteries against 33 measured) | Riva 1985 abstract; Arciero 2013 (N21, N22) |
| Main veins near the disc | 64-177 | [Derived] 0.175 x D^0.84: 8.4 at 100 um, 11.8 at 150 um, 13.5 at 177 um | exponent 2.84 +- 0.12 | 12 eyes | same; Q = 8.25e-6 x D^2.84 uL/min | same |
| Arteries and veins above 60 um | 60-180 | linear in diameter; a 60 um vessel carries about 1 uL/min | - | 64 subjects; 4 subjects | laser Doppler velocimetry; dual-beam Doppler OCT | Garhofer 2012 abstract; Doblhoff-Dier 2014 (N21) |
| Arterioles | 65; 61; 28 | 11.53; 11.68; 8.88 (cycle average) | one bifurcation | 3 vessels | healthy, AOSLO erythrocyte streaks | Zhong 2008 Table 1 (N20) |
| Third-order arteriole next to the capillaries | not printed | up to 10 (systole) | - | 1 | AO near-confocal, 800 frames/s | Gu 2018 Fig. 8 (N19) |
| Capillaries, all | 5.8 +- 0.7 | systole 2.24 (0.80-4.24); diastole 0.94 (0.32-1.96); cycle mean 1.49 (0.51-2.83) | between subjects: systole 1.77-2.55 | 92 capillaries, 7 subjects | healthy 24-53 y, parafovea near the FAZ, single erythrocytes tracked | Gu 2018 Table 4 (N19) |
| Capillaries, single file | - | systole 1.88 (0.80-3.35); diastole 0.76 (0.37-1.20); mean 1.22 (0.58-1.98) | - | 41 capillaries | same | Gu 2018 Table 4 |
| Capillaries | 4.33 +- 0.90 (3.00-7.75) | cycle mean 1.18 +- 0.46 (0.26-2.30); systole 1.87 +- 0.73; diastole 0.65 +- 0.31 | within one field systole 0.7-2.7 | 72 segments, 3 subjects | healthy 22-23 y, 1-2.5 deg, flood AO 200-300 frames/s; vessels faster than about 3.7 mm/s excluded | Neriyanuri 2023 IOVS Table 1 (N19) |
| Capillaries of the superficial plexus | - | 1.70 (0.93-3.32) | 19% between sessions | 15 capillaries, 5 subjects | dual-beam AOSLO | Warner 2021 (N19) |
| Capillaries (plasma gaps) | - | 1.30 +- 0.55 | - | 21 segments, 1 subject | AOSLO 60 frames/s | Tam 2011 (N19) |
| Capillaries (leukocytes) | - | 1.37 (0.77-2.10); 1.30 +- 0.40; 1.80 +- 0.22 | - | 6; 8; 1 subjects | AOSLO | Martin & Roorda 2005, 2009; Tam 2011 (N19, N25) |
| Venules, small veins | 32-107 | velocities not printed in the opened text | - | 12 veins | AOSLO profiles | Zhong 2011 (N19) |
| [ANIMAL mouse] all vessels | 3.2-45.8 | 0.5-23.1; primary arterioles (25.9 um) 15.0 +- 4.0; primary venules (30.6 um) 11.4 +- 3.0 | - | 123 vessels | anaesthetised, AOSLO | Joseph 2019 (N21) |
| [ANIMAL mouse] deep-layer capillaries | - | red cells 1.26 +- 0.34; white cells 0.8 +- 0.32 | - | - | intravital fluorescence | Paques 2003 abstract (N18) |

No opened source gives human velocities for venules below 30 um or for arterioles between 8 and 28 um.

#### C2. Total flow and its distribution over the retina

- Total retinal blood flow in healthy adults: 33 +- 9.6 (arterial) and 34 +- 6.3 (venous) uL/min, 12 eyes, laser Doppler (Riva 1985);
  44.0 +- 13.3 uL/min, 64 subjects, laser Doppler (Garhofer 2012); 35.7 +- 4.1 / 36.0 +- 4.5 uL/min, 4 subjects, Doppler OCT
  (Doblhoff-Dier 2014); 44.3 +- 9.0 uL/min, 8 subjects, Doppler OCT (Werkmeister 2015) (N21).
- By region: temporal 23.2 +- 2.4 (arterial) / 24.9 +- 6.2 (venous) against nasal 15.2 +- 3.3 / 11.1 +- 2.9 uL/min (Doblhoff-Dier);
  inferotemporal > superotemporal > inferonasal > superonasal (Garhofer); no superior-inferior difference (Riva).
- Flow against diameter: Q ~ D^2.76 (arteries), D^2.84 (veins) (Riva); log-log slope about 3 (veins) and 3.7 (arteries) above
  65 um (Doblhoff-Dier). [ANIMAL mouse] D^2.56 arterioles, D^2.49 venules (Joseph 2019).
- [Derived] With a perfused area of 977 mm2 (Singer 2016) the mean perfusion is 0.034-0.045 uL/min per mm2 of retina. This
  converts the "mm2 of tissue supplied" in which the present model counts flow into uL/min, on average over the retina (the
  macula takes more per area than the periphery; no opened source gives the regional factor).

#### C3. Velocity profile across the lumen

Profiles are blunter than a parabola and blunter in smaller vessels: ratio of centreline to mean velocity in veins 1.65 (107 um),
1.57 (96), 1.54 (82), 1.49 (75), 1.48 (61), 1.40 (49), 1.36 (32 um); arteries of 72-82 um below 2 at all phases, bluntest in
diastole; veins do not change with the cardiac phase (Zhong 2011, Tables 1-2). [ANIMAL mouse] bluntness index 1.51 (parabola 2)
in a 25 um arteriole (Joseph 2019). MODEL: whole-blood velocity is 0.65-0.85 of red-cell velocity in 5.5-18 um vessels
(Ebrahimi 2024), so measured red-cell speeds overstate bulk speed in capillaries.

#### C4. Pulsatility

- Capillaries: pulsatility index (systole - diastole) / mean = 0.88 (0.57-1.57) over 92 capillaries, 0.91 in single-file ones
  (Gu 2018); contrast (max - min)/(max + min) = 0.45 +- 0.10 (0.25-0.72), which is an index of about 0.9 (Neriyanuri 2023); 0.54-0.61 with a
  60 frames/s method (Tam 2011); leukocytes 0.45 +- 0.09 (Martin & Roorda 2009).
- Pulsatility falls and diastolic velocity rises with distance from the feeding arteriole (r = -0.43 and 0.46; Neriyanuri 2023
  PLoS One). Pulse wave velocity inside capillaries 6.4 +- 0.5 mm/s (SEM; 0.8 to 17.6; 74 segments), travelling upstream in 44%
  of segments (Bedggood & Metha 2021).
- Arteries show a systolic peak and a dicrotic notch (Zhong 2008); no human pulsatility index for arterioles, venules or the
  main vessels was found in an opened source. [ANIMAL mouse] 0.67 in a 25 um arteriole, 0.18 in a 33.5 um venule (Joseph 2019).
- Slow variation: over repeated sessions the velocity varies by 7% in arterioles, 19% in capillaries, 8% in venules (Warner 2021);
  within a capillary the SD over a few seconds is 0.33 +- 0.15 mm/s, coefficient of variation 0.29 (0.20-0.50) (Neriyanuri 2023).

#### C5. Red cells in capillaries: flux, haematocrit, single file, plasma gaps, stalls

- Flux: 65.5 +- 14.0 erythrocytes per cardiac cycle in single-file capillaries (Gu 2018; [Derived] about 71 per second at 65
  beats/min); [Derived] 57 per second from 1.18 mm/s x 48 cells/mm (Neriyanuri 2023); [Derived] about 52 per second from "154 ms
  is about eight inter-cell periods" (Bedggood & Metha 2014). [ANIMAL rat] 61.0 / 42.2 / 39.4 cells/s in superficial / intermediate /
  deep capillaries (Kornfield & Newman 2014).
- Spacing and haematocrit: linear density 48.06 +- 14.84 cells/mm (23.7-93.7); centre-to-centre spacing 20.42 +- 7.18 um (95% range
  10.1-38.8); tube haematocrit 0.41 +- 0.08 (0.24-0.57) by image analysis (Neriyanuri 2023; Bedggood 2024). [Derived check: 48
  cells/mm x 99.2 fL per cell is 4.8 um2 of red cell per um of vessel, i.e. a tube haematocrit of 0.32 in a 4.33 um lumen and
  0.24 in a 5.04 um lumen; the cell-resolved MODEL of Ebrahimi 2024 has 0.22 (0.14-0.31). So capillary tube haematocrit is known
  only to within 0.24-0.41.]
- Single file: 41 of 92 capillaries were analysed as single-file (Gu 2018, Table 4; the four cell-pattern classes of Section 3.2
  hold 31 / 41 / 11 / 9 capillaries); all 121 capillaries of 3.3-7.0 um selected by Bedggood 2024 were single-file by design.
- Unequal paths: of 21 segments near the FAZ, 6 were leukocyte-preferred thoroughfares (1.73-1.80 mm/s) and 2 were "plasma-gap
  capillaries", short anastomoses with steady plasma gaps (Tam 2011, one subject).
- Stalls: one arrest of about 0.25 s "only once in the 92 capillaries", plus slowing behind a leukocyte (0.39 mm/s recovering
  to 0.78 mm/s) (Gu 2018); stasis with cell accumulation in one segment (Bedggood & Metha 2019). No rate per capillary-minute in
  healthy eyes was found.
- Diameter does not predict velocity within the capillary class (Neriyanuri 2023; Bedggood 2024). Flow is conserved at junctions
  within 3.4-4.1% (Gu 2018).

#### C6. Transit times

- Arteriovenous passage time (first dye in a temporal artery to first dye in the matching vein): 1.70 s (SD 0.39), 21 healthy
  subjects of 51 +- 13 y, fluorescein (Arend 2002); 1.417 +- 0.136 s with indocyanine green and 2.539 +- 0.421 s with fluorescein in
  8 young subjects (Sines 2008). The dye changes the answer by a factor of 1.8 (N25).
- [Derived] one capillary segment (230 um at 1.18 mm/s) takes about 0.2 s; from the feeding arteriole to a capillary (447 um, range
  178-817) about 0.3-0.4 s at capillary speed.

#### C7. Pressures

No direct measurement in the human retinal microcirculation was found. [ANIMAL cat, servo-null micropuncture]: 32% of the whole
pressure drop lies upstream of the large retinal arteries (27% at IOP 20 mmHg); the pressure in retinal veins is more than
7 mmHg above IOP; the drop along the retinal veins is negligible (Glucksberg & Dunn 1993; Attariwala 1994) (N22). MODEL values
for man (Arciero 2013): 40 mmHg where blood leaves the central retinal artery (38.9 mmHg in Takahashi's model as quoted there),
outlet at IOP = 15 mmHg, with drops of 6.25 mmHg in large arterioles, 10 in small arterioles, 5.04 in capillaries, 2.30 and
1.41 in venules; [Derived] this puts the arteriolar end of the capillary bed at about 24 mmHg and the venular end at about
19 mmHg. The model's capillary speed (0.11 mm/s) is ten times below the measured one, so its capillary pressure drop is not
a measurement and is probably too small.

#### C8. Apparent viscosity and red-cell partition (laws used for network flow)

Relative apparent viscosity (to plasma, about 1 cP), D in um, H_D discharge haematocrit (Secomb & Pries 2013, Eqs 3-7, read on
the page) (N22):
- in vivo [ANIMAL: fitted to rat mesentery networks]:
  mu_rel = [1 + (mu*_045 - 1) x ((1 - H_D)^C - 1) / ((1 - 0.45)^C - 1) x (D / (D - 1.1))^2] x (D / (D - 1.1))^2,
  mu*_045 = 6 exp(-0.085 D) + 3.2 - 2.44 exp(-0.06 D^0.645),
  C = (0.8 + exp(-0.075 D)) x (-1 + 1 / (1 + 1e-11 D^12)) + 1 / (1 + 1e-11 D^12);
- in vitro (glass tubes): same form without the (D / (D - 1.1))^2 factors and with mu_045 = 220 exp(-1.3 D) + 3.2 -
  2.44 exp(-0.06 D^0.645).
In vivo a 10 um vessel has about four times the resistance of a glass tube (Pries 1994); the cause is a surface layer of
0.8-1 um (Pries & Secomb 2005). Red-cell partition at a diverging bifurcation (Rasmussen 2018, Eqs 1-4): FQE = 0 if FQB < X0,
1 if FQB > 1 - X0, else logit(FQE) = A + B logit((FQB - X0) / (1 - 2 X0)), A = -13.29 [(Da^2/Db^2 - 1) / (Da^2/Db^2 + 1)]
(1 - H_D) / D_F, B = 1 + 6.98 (1 - H_D) / D_F, X0 = 0.964 (1 - H_D) / D_F. Neither law has been tested in the retina; the
retinal data that can test a solution are in C1, C2 and C5.

#### C9. Junction exponent (Murray) measured in the retina

- At bifurcations, lumen diameters by AOSLO, D0^a = D1^a + D2^a (Luo 2017, 26 healthy subjects): a = 2.59 for large arteries
  (parent 50-100 um; 2.7 in the Discussion), 1.95 for large veins (2.1), 1.7 for small veins (parent 20-50 um), smaller again
  for small arterioles; 3 lies outside the 95% limits of every healthy group. Bifurcation angle 78 deg (SD 18; 342 angles).
- At capillary junctions: 2.13 upstream (0.85-3.60) and 2.19 downstream (0.75-5.84) (Neriyanuri 2023 PLoS One).
- From flow scaling in the large vessels: 2.76-2.84 (Riva 1985), about 3 and 3.7 (Doblhoff-Dier 2014).
So Murray's 3 holds roughly for flow against diameter in the large vessels and overstates the exponent at the junctions of
the small ones (2.0-2.6 arteries, 1.7-2.1 veins).

#### C10. How flow divides between the three plexuses

Not measured in man. Constraints: (i) wiring (B2): the DCP gets all its blood through the ICP; SVP and ICP have their own
inlets; 54% of venous pathways join venules of two or three plexuses. (ii) [ANIMAL rat] capillary flux is similar in the
three layers (61 / 42 / 39 cells/s, "did not differ") while the deep layer has the greatest capillary length density (2.85
against 1.74 and 1.56 um per 100 um2), and about 70% of the blood is estimated to pass the superficial capillaries first
(Kornfield & Newman 2014). (iii) OCTA physiology quoted by Hormel 2021: hyperoxia lowers flow only in the deep complex,
which a strictly serial circuit would not allow. (iv) In healthy human capillaries neither depth (130-220 um above the
photoreceptor band) nor branch order correlates with velocity (Neriyanuri 2023 PLoS One).

#### C11. What these speeds mean for an OCTA signal

In a flow phantom the split-spectrum decorrelation rises linearly with speed, D = 0.24 x dt x v + 0.08 (dt in ms, v in mm/s),
and saturates at 7.4 mm/s for dt = 0.056 ms, 1.5 mm/s for 0.28 ms and 0.2 mm/s (0.3 mm/s at 1050 nm) for the 2 ms between
B-scans of clinical instruments (Tokayer 2013). Measured capillary speeds are 0.26-4.2 mm/s with diastolic minima of
0.09-1.96 mm/s, so nearly every perfused capillary is at or above saturation at every cardiac phase: in a clinical OCTA
image speed changes the brightness of a capillary little, and only stalled or nearly stalled segments drop out. (The image
model itself is the subject of another report.)

### D. Special regions

#### D1. Edge of the avascular zone

- Size: FAZ area 0.32 +- 0.16 mm2 (0.02-0.63), effective diameter 614 +- 184 um, 32 subjects, AOSLO (Chui 2014); 0.33 +- 0.19 mm2
  and 622 +- 203 um (231-916), 15 eyes (Chui 2012); 0.43 +- 0.25 mm2 (0.05-1.05), diameter 0.66 +- 0.22 mm (0.20-1.08), 42 subjects
  (Dubis 2012); 2.09 +- 0.55 deg by AO-OCT (Wang 2011); DEVICE: 0.270 +- 0.101 mm2 on 3 x 3 mm AngioVue, +0.0015 mm2 per year
  (Garrity 2017). Some healthy eyes have no FAZ (three such subjects were recruited by Wang 2011).
- Where the margin is: where the inner retina (ILM to the OPL-ONL border) reaches 68 +- 9 um (horizontal) or 66 +- 9 um
  (vertical), independent of the size of the FAZ (r = 0.26, not significant) (Chui 2014). The margin is "a single layer of
  interconnected capillaries"; capillaries are needed once the inner retina exceeds about 60 um.
- Which capillaries: "At the FAZ rim, only the inner nuclear layer beds exist and form effectively one layer"; the depth range
  occupied by capillaries grows with eccentricity to 24-37 um at 1.25 deg (0.36 mm), with a 30-40 um jump near 1.25 deg where the
  ganglion-layer capillaries begin (Wang 2011, 3 um resolution). Histology agrees: no superficial capillaries where the GCL is
  thinner than 15 um, then capillaries on the outer boundary of the GCL (Iwasaki & Inomata 1986). On OCTA with 20 um axial
  resolution the three plexuses "merge into one at the edge" (Campbell 2017).
- Where three layers are separate: the plexuses "converge into a single plexus" inside 0.5 mm (An 2020, after Hogan); four
  bands (NFL-GCL junction, GCL, ICP, DCP) at 2.5-3.75 deg = 0.7-1.1 mm in all quadrants (Hirano 2018); three flow peaks in 100%
  of eyes at 1 mm (Lavia 2020). So: one layer from the margin (about 0.3 mm) to about 0.36 mm; two (INL pair + GCL) from about
  0.36 mm; three resolvable plexuses by 0.5-1 mm. No source gives the radius at which the ICP and DCP planes of the INL
  first separate.
- Supply of the ring: about 2.9 arterioles reach the terminal capillary ring (Yu 2010); an arteriole and a venule can end at
  the border in the DCP plane (Nesper & Fawzi 2018, Figs 3D, 6D). The margin has a lower capillary density than its
  surroundings (Chui 2014, Discussion).

#### D2. Margin of the optic disc

- Four plexuses: RPCP in the NFL, SVP in the GCL, ICP and DCP at the inner and outer border of the INL (Chandrasekera 2018;
  Campbell 2017: no trough between RPCP and SVP; Tan 2012 at 3 mm superior to the disc: capillary area density 13.69% NFL,
  26.74% GCL, 11.28% IPL-INL, 16.12% deep INL - ANATOMICAL).
- Radial peripapillary capillaries: parallel to the nerve fibres, few anastomoses, spacing 30-42 um within 1 mm of the disc
  edge, closest in the arcuate sectors (Yu 2015); stacked through the NFL in proportion to its thickness, absent below 17.9 um,
  volume density 11.2% after correction for resolution (Jia 2017); dense (above half maximum) to 5.0-5.5 mm from the disc centre
  along the arcuate bundles (Jia 2017) and reaching the central macula as a sparse layer (Muraoka 2018; Hirano 2018). They are
  fed from the SVP and drain into SVP venules (An 2020 Fig. 5; Chandrasekera 2018).
- Thickness: NFL about 100 um at 1.7 mm from the centre, falling by 51-54 um per mm (33 temporally) (Gabriele 2007); main vessels
  100-150 um within it (Hood 2008). DEVICE: SVP peak density 0.37 +- 0.10 and RPCP 0.30 +- 0.09 peripapillary (Campbell 2017).
- Not opened: the anatomy of the capillaries on the disc itself and at the rim (prelaminar supply), and Henkind's original
  measurements of the length of the radial capillaries.

#### D3. Temporal raphe

- The superior and inferior superficial circulations "converge in an interleaved comb pattern" in the temporal periphery
  (Campbell 2017). In the DCP, capillaries of a vortex cross the raphe and connect to arterioles and venules of both sides
  (Nesper & Fawzi 2018, Figs 7-8). The NFL is thinnest here (17.5 um in the temporal outer ring), so there is no NFL plexus.
- No opened source quantifies the width of the watershed or the density of crossing capillaries.

#### D4. Far periphery

- Plexus count along the temporal meridian (OCTA, Lavia 2020): three to 3 mm in all eyes; the share of eyes with three falls
  from 80% at 4 mm to 10% at 8 mm; two (SVP and DCP, 50-55 um apart) from 9 to at least 11 mm. The ICP density falls below 5% at
  5.6 mm temporal, 5.5 mm inferior, 6.5 mm superior, 8.9 mm nasal and below 2% at 7.9 / 7 / 8.5 / 10 mm; its limit is an oval
  with a horizontal long axis; it "vanishes" and does not merge with the DCP. Histology (An 2021, old donors): three plexuses
  3 mm from the disc centre, two at 6 mm, one at 9 mm, with arteries and veins slightly superficial to it.
- DEVICE densities (Lavia Table 1, temporal, 1 / 2 / 4 / 8 / 10 mm): SVP 33.0 / 32.7 / 25.5 / 15.9 / 11.7%; ICP 17.2 / 19.0 / 12.0 /
  1.9 / 0.4%; DCP 18.7 / 18.4 / 17.7 / 15.2 / 11.8%. The DCP keeps its lobular pattern with vortex venules to the periphery.
- Edge of the vasculature: 20.3 +- 1.4 mm from the centre of the disc (temporal 22.5 +- 0.9, inferior 20.4 +- 1.7, superior
  19.2 +- 1.5, nasal 17.4 +- 0.9 mm), 59 normal eyes, ultra-widefield angiography; shorter from 60 years on (Singer 2016).
- Not opened: the architecture of the last vessels before the avascular rim.

## 2. Targets

"Graph" = how the quantity is computed exactly from a simulated vessel graph with depth; "image" = how it is computed on a
simulated image treated as the source treated its image. A = anatomical quantity, D = device quantity.

| # | Quantity | Value | Spread | n | Where | Method | Source, place | On the simulated graph | On a simulated image |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Inner retina thickness at the FAZ margin (ILM to OPL-ONL) (A) | 68 um horizontal, 66 um vertical | SD 9 | 32 subjects | FAZ margin | AOSLO capillary map + Spectralis | Chui 2014, Table | thickness of the layer model at the innermost capillary ring, mean over the ring | needs a simulated structural B-scan; else not applicable |
| 2 | FAZ size (A) | area 0.32 mm2; effective diameter 614 um | SD 0.16 (range 0.02-0.63); SD 184 | 32 | fovea | AOSLO | Chui 2014, Table (also Chui 2012, Dubis 2012) | area of the polygon through the innermost capillary loop; diameter of the circle of equal area | area of the capillary-free region in a full-thickness en face image (DEVICE: 0.270 +- 0.101 mm2, Garrity 2017) |
| 3 | Foveal pit depth, diameter, slope (A) | 116-122 um; 1.85-1.97 mm; 12.2-12.5 deg | SD 20-29 um; 0.18-0.23 mm; 3 deg; range 48-156 um, 1.12-2.51 mm | 39-90 | fovea | OCT, difference-of-Gaussians fit | Dubis 2009 Table 1; Wagner-Schuman 2011; Dubis 2012 Table 1 | from the ILM surface of the eye: rim = zero slope along six radial profiles, depth = rim minus centre | same fit on a simulated thickness map |
| 4 | Pit shape parameters (A) | mu 1.28, sigma 0.471, gamma 1.69, alpha 0.0586 (r in mm) | SD 0.290, 0.0649, 0.243, 0.0452 | 5184 fits, 230 subjects | 12 directions to 2 mm | Spectralis, Scheibe model | Scheibe 2014 Table 1 | fit M(r) to the thickness surface per direction | same |
| 5 | FAZ against pit (A) | rho2 = 0.46 with pit volume; r = -0.80 central thickness against FAZ diameter | - | 42; 32 | fovea | AO / angiography + OCT | Dubis 2012; Chui 2014 | correlation over a population of simulated eyes | same |
| 6 | Layer thicknesses by ETDRS sector (A) | table in A1 | SD 1-10 um | 50 eyes under 30 y (308 in all) | 9 sectors | Spectralis automated segmentation | Najeeb 2022 Table 2 | sector means of the layer model | not applicable |
| 7 | Capillaries at the FAZ rim are one layer; depth range at 1.25 deg (A) | 24-37 um; jump of 30-40 um near 1.25 deg | 3 subjects | 7 subjects | 0-1.25 deg | AO-OCT, 3 um | Wang 2011 Fig. 6, Discussion | range of z of capillary centre lines (plus one lumen) in annuli of eccentricity | axial extent of flow voxels per annulus in a simulated volume |
| 8 | Depth of the SVP flow peak (D) | 67 um below the ILM | mean of 10 eyes | 10 | 1 mm temporal | PLEX Elite, PR-OCTA, 6 um planes, 0.3 x 0.3 mm | Lavia 2020 Fig. 5 | mode of capillary length (vessels > 15-20 um excluded) against depth | same analysis on a simulated volume: large vessels masked, flow pixels per 6 um plane |
| 9 | SVP-ICP peak separation (D) | 48 um at 1 mm; 36 um at 7 mm | - | 10 | temporal | same | Lavia 2020 Results | distance between the modes of capillary length against depth | same on a simulated volume |
| 10 | ICP-DCP peak separation (D) | 42 um at 1 mm; 30 at 6 mm; 24 at 7 mm; 18 at 8 mm; about 25 um at 22.5 deg | - | 10; 22 | temporal | PLEX Elite; Spectralis OCT2 | Lavia 2020 Fig. 5; Hirano 2018 Discussion | same | same; peaks nearer than 9 um count as one |
| 11 | SVP-DCP separation (D) | about 100 um at 1 mm; 70 at 5 mm; about 50 (to 55) at 8-11 mm | - | 10 | temporal | PLEX Elite | Lavia 2020 Fig. 6B | same | same |
| 12 | Share of eyes with three separable plexuses (D) | 100% to 3 mm; 80% at 4 mm falling to 10% at 8 mm; 0% at 9 mm | - | 10 | temporal | peak finder (minimum separation 9 um, minimum density 0.05) | Lavia 2020 Fig. 6A | number of modes per eccentricity per eye | same |
| 13 | Limit of the ICP (D) | density < 5% at 5.6 mm T, 8.9 N, 6.5 S, 5.5 I; < 2% at 7.9 T, 10 N, 8.5 S, 7 I | - | 10 | four meridians | slab density in 0.1 x 0.8 mm | Lavia 2020 Results | capillary length density of the ICP against eccentricity per meridian (the ratio to its macular value is the portable part) | slab density of the simulated ICP slab |
| 14 | Number of plexuses in histology (A) | 3 parafovea; 3 (4 with RPCP) at 3 mm from the disc centre; 2 at 6 mm; 1 at 9 mm | - | 6 control eyes | - | perfusion label, confocal | An 2021 Fig. 2 | count of capillary planes per location | not applicable |
| 15 | NFL plexus against NFL thickness (A, via D) | absent below 17.9 um; 1 / 2 / 3 stacked capillaries at 40 / 80 / 120 um; volume density 11.2% (19% at 15 um resolution); projected ceiling 84% | R2 = 0.85 | 10 eyes | 8 x 8 mm on the disc | RTVue NFL slab, stacked-layer fit | Jia 2017 Results, Discussion | lumen volume fraction of capillaries in the NFL; number of capillaries crossed by a vertical line | en face NFL-slab density against NFL thickness, same fit |
| 16 | Spacing of radial peripapillary capillaries (A) | 30-42 um | by sector | 16 eyes + 9 donor retinas | within 1 mm of the disc edge | OCT and confocal | Yu 2015 Fig. 3B | mean distance between neighbouring capillaries along a line perpendicular to the fibres | same on the NFL slab |
| 17 | NFL thickness against distance from the disc (A) | -50.9 (I), -53.7 (S), -53.2 (N), -32.8 (T) um per mm; 103 um at 1.7 mm (Stratus) | CI about +- 7.5 | 12 eyes | to 2.4 mm from the centre | OCT | Gabriele 2007 Tables 1-2 | slope of the NFL thickness of the layer model | not applicable |
| 18 | Edge of the vasculature from the disc centre (A) | 20.3 mm; T 22.5, I 20.4, S 19.2, N 17.4 | SD 1.4; 0.9-1.7 | 59 eyes | periphery | ultra-widefield angiography | Singer 2016 abstract | largest distance of a perfused vessel from the disc centre per quadrant (along the retinal surface) | same on a widefield projection |
| 19 | Large vessels stay in the superficial complex (A) | arteries and veins always at SVP level, "infrequently" ICP, never DCP | - | 32 stacks, 16 eyes | parafovea | confocal | An 2020 Results | fraction of vessel length wider than 15 um (arteries) or 20 um (veins) that lies below the IPL-INL boundary: 0 at DCP level | projection tails aside, no large-vessel flow in the DCP slab |
| 20 | Arterioles anterior to venules (A) | in all eyes | - | 20 eyes | 3 x 3 mm | OCTA B-scans | Nesper & Fawzi 2018 Fig. 2 | mean depth of neighbouring arteriole and venule pairs | depth of the flow centroid in B-scans |
| 21 | Vessel on top at a crossing (A) | artery in 82.4% (140 / 170) | - | 85 healthy eyes | within 3 disc diameters | Spectralis B-scans | Tomita 2023 Table 2 | share of artery-vein crossings where the artery has the smaller depth | read from simulated B-scans |
| 22 | Narrowing of the vein at a crossing (A) | 16.0% under an artery, 13.1% over (young); 22.0% / 21.1% (older); 21.0% | SD 7.9, 5.5, 8.8, 10.2; 12.9 | 62 + 108 crossings; 150 | near the disc | OCT lumen before, at, after | Tomita 2023 Table 2; Kumagai 2014 | (mean of the vein's lumen diameters before and after the crossing - its lumen diameter at the crossing) / that mean | same on B-scans |
| 23 | Feeding and draining pathways per area (A) | 11 and 11 per mm2; 9 and 10 per mm2 | SD 3 (OCT) | 16 eyes; 8 eyes | 0.5-1.4 mm; perifovea | confocal tracing; High-Res OCT | An 2020 Results; Cabral 2022 Results | number of arteriole branches leaving arteries wider than 15 um (and of venules entering veins wider than 20 um) per mm2 | not applicable (needs 3-D tracing) |
| 24 | First target of an arteriole (A) | SVP then ICP 79% (78%); ICP directly 21% (22%); DCP directly 0% | - | 150 pathways; 422 connections | parafovea | same | An 2020 Fig. 9; Cabral 2022 | classify every feeding pathway by the first plexus in which it gives capillaries | not applicable |
| 25 | Venous outflow patterns (A) | SVP alone 34.2%, ICP alone 7.6%, DCP alone 4.0%, ICP+SVP 18.9%, DCP+SVP 1.7%, DCP+ICP 15.6%, all three 17.9% | - | 150 pathways | parafovea | confocal tracing | An 2020 Fig. 10 | classify every v3 venule by the plexuses whose venules join it before the vein | not applicable |
| 26 | Collecting venules per plexus (A) | 17.0 (SVP), 14.0 (ICP), 9.1 (DCP) per mm2 [Derived] | - | 219 / 181 / 118 in 12.9 mm2 | parafovea | confocal | An 2020 Results | count of third-order venules (lumen about 19 um, the last venule before a vein) formed in each plexus, per mm2 | DCP: count of vortex centres per mm2 in the DCP slab |
| 27 | Lumen by order (A) | capillary 6.9; a1 8.4, a2 10.9, a3 17.9, a4 31.5; v1 9.8, v2 12.1, v3 18.8, v4 36.7 um | SD 0.9; 0.8, 1.6, 4.2, 7.6; 0.9, 1.4, 4.0, 6.1 | 32-228 per order | parafovea | lectin / phalloidin, confocal | An 2020 Fig. 11 | Horton-Strahler orders from DCP capillaries upward; mean diameter per order | not applicable (below resolution) |
| 28 | Path from the feeding arteriole to a capillary (A) | 447 um; branch order median 6 | range 178-817; 1-9 | 31; 35 | 1-2.5 deg | AO flow direction + OCTA depth | Neriyanuri 2023 PLoS One Table 1 | graph distance and number of branch points from the first upstream vessel wider than 8 um | not applicable |
| 29 | Capillary segment length (A) | 230 um | SD 128; 33-702 | 46 | 1-2.5 deg | flood AO | Neriyanuri 2023 IOVS Table 1 | length between branch points (segments under 25 um not seen in vivo) | skeleton segment length in a high-resolution image |
| 30 | Arteriole-venule pairs round the fovea (A / D) | about 9 pairs (histology); 7 pairs per 3 x 3 mm (OCTA); 2.9 arterioles to the terminal ring | - | 16 eyes; 41 eyes | parafovea | confocal; RTVue | Yu 2010 abstract; Bonnin 2015 abstract | count of arterioles and venules crossing a circle of 1.2-1.5 mm radius; arterioles joining the innermost ring | count on the SVP slab |
| 31 | Shortest artery-to-vein path (D) | passes the deep complex in 126 of 126 | - | 14 eyes | perifovea | Spectralis dense OCTA, graph | Cabral 2020 Results | shortest path by length between adjacent arteriole and venule; does it leave the SVC? | same after vectorising a simulated volume |
| 32 | Veins from vortices (D) | 94.7% correct artery/vein labels | SD 2.6 | 18 scans, 9 graders | 3 x 3 and 6 x 6 mm | commercial OCTA | Xu 2019 abstract | every DCP vortex centre connects upward to a vein (by construction; check the fraction) | an observer or a classifier applying the rule to simulated SVP and DCP slabs |
| 33 | Capillary velocity, cycle mean (A) | 1.49; 1.18; 1.22 (single file); 1.70 mm/s | range 0.51-2.83; SD 0.46 (0.26-2.30); 0.58-1.98; 0.93-3.32 | 92; 72; 41; 15 capillaries | parafovea, 1-2.5 deg | AO, red cells | Gu 2018 Table 4; Neriyanuri 2023 Table 1; Warner 2021 | red-cell velocity of capillary segments in the solved network (bulk velocity / 0.65-0.85), mean and spread over capillaries under 8 um | not applicable to clinical OCTA (saturated) |
| 34 | Systole, diastole, pulsatility index (A) | 2.24 and 0.94 mm/s; index 0.88 | 0.80-4.24; 0.32-1.96; 0.57-1.57 | 92 | parafovea | AO 800 frames/s | Gu 2018 Table 4 | only if the flow is made pulsatile: (max - min) / mean per capillary | not applicable |
| 35 | Variation in time (A) | CoV 0.29 within seconds; 19% (capillaries), 7% (arterioles), 8% (venules) between sessions | 0.20-0.50; +-6, 2, 2 | 72; 3 subjects | parafovea | AO | Neriyanuri 2023; Warner 2021 | noise term on capillary flow, if modelled | frame-to-frame variation of capillary signal |
| 36 | Capillary lumen (A) | in vivo 4.33; 5.04; 5.1 (4.6 corrected); 5.3; 5.8 um; histology 6.9 um (DCP) | SD 0.90 (3.00-7.75); range 3.3-7.0; SD 1.4; 1.5; 0.7; 0.9 | 72; 121; 7 subjects; 32; 92; 228 | parafovea | flood AO; AO-OCT; AO near-confocal; confocal histology | Neriyanuri 2023; Bedggood 2024; Wang 2011; Duan 2016; Gu 2018; An 2020 | distribution of lumen diameters of vessels of order 0 | not measurable at 15-20 um resolution |
| 37 | Red cells in capillaries (A) | 48 cells/mm; spacing 20.4 um; tube haematocrit 0.41 | SD 14.8 (24-94); 7.2 (10-39); 0.08 (0.24-0.57) | 59; 121 | parafovea | flood AO | Neriyanuri 2023 Table 1; Bedggood 2024 Table 1 | tube haematocrit of capillary segments after the partition law | not applicable |
| 38 | Red-cell flux (A) | 65.5 per cardiac cycle (about 71 per s) | SD 14.0 | 7 subjects (41 capillaries) | parafovea | AO | Gu 2018 Table 3 | red-cell volume flow / 99 fL per capillary | not applicable |
| 39 | Stalls (A) | one arrest of 0.25 s in 92 capillaries watched for seconds | - | 92 | parafovea | AO | Gu 2018 Section 3.5 | share of capillary segments with velocity under the OCTA saturation speed (0.2-0.3 mm/s) | share of capillary segments missing from a single simulated scan |
| 40 | Arteriole velocity and flow (A) | 11.53 mm/s and 2.30 uL/min at 65 um; 11.68 and 2.04 at 61 um; 8.88 and 0.33 at 28 um | - | 3 vessels | parafovea | AOSLO | Zhong 2008 Table 1 | mean velocity and flow of arteriolar segments of those diameters | not applicable |
| 41 | Flow against diameter in the large vessels (A) | Q ~ D^2.76 (arteries), D^2.84 (veins) | +- 0.16; +- 0.12 | 12 eyes | near the disc, 39-177 um | laser Doppler | Riva 1985 abstract | log-log regression of solved flow on lumen diameter for vessels over 40 um, per type | not applicable |
| 42 | Total retinal blood flow (A) | 33-44 uL/min; temporal to nasal about 24 to 13 | SD 4-13 | 12 eyes; 64; 4; 8 subjects | all vessels at the disc | laser Doppler; Doppler OCT | Riva 1985; Garhofer 2012; Doblhoff-Dier 2014; Werkmeister 2015 | sum of flow in the root segments; split by hemiretina | not applicable |
| 43 | Junction exponent and angle (A) | 2.59 large arteries; 1.95 large veins; 1.7 small veins; capillaries 2.13 / 2.19; angle 78 deg | 95% limits exclude 3; capillaries 0.75-5.84; SD 18 deg | 274 arterial + 190 venous bifurcations; 17 + 16; 342 angles | parents 20-100 um; capillaries | AOSLO; flood AO | Luo 2017; Neriyanuri 2023 PLoS One Table 1 | least-squares a in D0^a = D1^a + D2^a over bifurcations by size class; angle between daughters | diameters from a simulated high-resolution image |
| 44 | Velocity profile (A) | centreline / mean 1.65 at 107 um falling to 1.36 at 32 um (veins) | - | 12 veins | - | AOSLO | Zhong 2011 Table 2 | only for a signal model that resolves the lumen | - |
| 45 | Arteriovenous passage time (A) | 1.70 s (fluorescein); 1.42 s (indocyanine green); 2.54 s (fluorescein) | SD 0.39; 0.14; 0.42 | 21; 8; 8 | temporal artery to its vein | scanning laser angiography | Arend 2002; Sines 2008 abstracts | shortest transit time of a tracer from a point on a temporal artery to the matching point on the vein (sum of length / velocity) | - |
| 46 | Pressure (A, ANIMAL cat) | 32% of the total drop upstream of the large retinal arteries; veins > IOP + 7 mmHg | - | - | - | servo-null micropuncture | Glucksberg & Dunn 1993 abstract | boundary conditions of the flow solution | - |
| 47 | Peak single-plane capillary density by depth (D) | SVP 0.28 / 0.31, ICP 0.22 / 0.21, DCP 0.13 / 0.15 (para / perifovea); RPCP 0.30, SVP 0.37 peripapillary; periphery SVP 0.17, ICP+DCP 0.22 | SD 0.03-0.10 | 9 eyes | disc-fovea axis | RTVue-XR, SSADA, PR-OCTA, one-voxel planes, large vessels masked | Campbell 2017 Table 1 | not comparable (depends on beam and threshold) | same pipeline on a simulated volume with the instrument model |
| 48 | Slab capillary density against eccentricity (D) | Lavia Table 1 (see D4 and N6) | SD 1-7 points | 10 eyes | 1-10 mm, four meridians | PLEX Elite 3 x 3 mm montage | Lavia 2020 Table 1 | not comparable; the ratio between eccentricities is | same pipeline on simulated slabs |
| 49 | Vessel length density by plexus (D) | SCP 15.48, ICP 15.28, DCP 16.33 mm-1; -0.22 to -0.30% per year of age | SD 2.04, 1.82, 2.32 | 152 eyes | 3 x 3 mm | RTVue XR Avanti with projection removal | Garrity 2017 abstract | not comparable | skeleton length / area of simulated slabs |
| 50 | OCTA saturation speed (D) | 0.2 mm/s at 840 nm, 0.3 mm/s at 1050 nm for 2 ms between B-scans | phantom | - | - | SSADA | Tokayer 2013 Section 5.4 | parameter of the image model | - |

## 3. Unknown or disputed, and how much it matters for a simulation

1. Direct arteriolar supply of the DCP. Histology (An 2020, 150 pathways) and 3 um OCT (Cabral 2022, 422 connections) find none;
   OCTA tracing reports it (Nesper & Fawzi 2018; "some" shortest paths in Cabral 2020). Probable reasons: 12 um sampling cannot
   show a short passage through the ICP; examples at the FAZ border where the plexuses are one layer. Matters little for the
   image (a connector looks the same), matters for the flow field and for which capillaries are "arterial". Build it as in the
   histology.
2. Serial or parallel as a statement about FLOW. The wiring is known (B2) but no human measurement says what share of the
   blood takes each route; rat gives about 70% serial. Matters for velocities and oxygen, hardly for a clinical OCTA image
   (C11). The solved flow field is a prediction and can be checked only against C1, C2, C5.
3. Whether the ICP merges with the DCP or vanishes peripherally, and where. Campbell 2017: merge at 6-7 mm temporal (20 um
   axial resolution); Hirano 2018: still 25 um apart at 22.5 deg (7 um resolution); Lavia 2020: fades and vanishes at 8-9 mm
   (9-10 mm nasally) while the DCP continues; An 2021 histology in old donors: two plexuses at 6 mm from the disc and one at
   9 mm. Matters for wide-field images (12 x 12 mm and more), not for 3 x 3 or 6 x 6 mm macular scans. Model the ICP density
   falling to zero on an oval and keep the DCP.
4. Absolute depth of the plexuses in um. OCTA peak depths (Lavia) and boundaries from structural OCT (Spectralis) differ by
   5-35 um; histology differs again through shrinkage (14.5-29%) and through where it draws the INL-OPL border. Matters only if
   images are made with a fixed-offset slab definition copied from one instrument; tie the simulated slabs to the simulated
   layer boundaries as the instruments do.
5. Depth and bulge of the large vessels, and the vertical displacement at crossings. Not quantified in any opened source.
   Matters for B-scan realism, for projection tails and for which slab a large vessel lights up; little for a full-thickness
   en face image. Needs a measurement on real B-scans (cheap to do on public OCT data) or must be a stated assumption.
6. Size and make-up of a deep-plexus unit. Only the density of DCP collecting venules (9.1 per mm2, derived, parafovea, old
   donors) and the pig's 300-600 um watersheds are known; no count of capillaries per vortex, no distribution of unit areas,
   nothing by eccentricity. Matters for the look of the DCP slab, which is its most recognisable feature. Could be measured
   on real DCP slabs.
7. Layers between the FAZ rim and 1 mm, and layer thickness beyond 3 mm. Per-layer profiles finer than the ETDRS rings exist
   (Curcio's database, Trinh's grid) but were not opened as numbers. Matters for the first 0.5 mm round the FAZ, where depth
   changes fastest.
8. Capillary lumen. In vivo 4.3-5.8 um, histology 6.9 um (perfusion-fixed at a set flow, old donors, DCP only). Matters for
   resistance (fourth power) and little for the image (below resolution). Use the in vivo values for flow.
9. Capillary haematocrit: 0.41 by image analysis, 0.24-0.32 from counted cells and cell volume, 0.22 in a cell-resolved model.
   Matters for viscosity and for any signal model that depends on the number of scatterers.
10. Viscosity and partition laws come from rat mesentery; untested in the retina. Matters for absolute pressures, less for the
    pattern of flow.
11. Pressures at the ends of the capillary bed in man: unknown (cat proportions and model values only). Matters only as a
    boundary condition; flow can be fixed by total flow instead (C2).
12. Junction exponent: 2.6 (arteries) and 1.7-2.1 (veins) at junctions by AOSLO against 2.8-3 from flow scaling. Matters for
    calibers along the trees, which the present model already sets from flow.
13. Pulsatility of arterioles and venules in man, and the rate of capillary stalls in healthy eyes: not found. Matters little
    for single en face images.
14. Age. Donor histology is old (mean 67-76 y), OCTA and adaptive optics are young (22-35 y). Capillary lumen grows by
    0.04 um per year and OCTA density falls by 0.2-0.3% per year; connection frequencies by age are unknown.
15. The plexus that forms the FAZ ring. AO-OCT says the INL beds; histology says the superficial capillaries begin where the
    GCL reaches 15 um, on its outer boundary; OCTA says all merge. These are compatible if the ring sits at the IPL-INL level
    of an inner retina 66-68 um thick. Matters for which slab shows the ring: all of them, as observed.
16. Some numbers were read through the fetch tool's summariser (marked in section 5). Before one of them becomes a hard-coded
    constant or a test threshold it should be checked on the page: the Najeeb table (A1), Gu Table 4, Neriyanuri Table 1,
    Tomita Table 2, Wang 2011 Fig. 6, Luo 2017. (Chui 2014's 68 +- 9 and 66 +- 9 um and Cabral 2022's 78% / 22% / 74% / 21%
    were checked against the raw abstracts and are identical; the Scheibe parameters and the viscosity law were read
    directly from the PDFs.)

## 4. Remembered, not verified (no source opened for these in this session; do not use as targets)

- Henkind 1967: radial peripapillary capillaries are long, straight and unbranched, several hundred um to more than a
  millimetre long, lie in the most superficial NFL, and are absent from the macula; the page is a scan and was not read.
- Snodderly 1992 (macaque) full text: the eccentricities at which the number of capillary planes changes near the fovea, and
  capillary volume by eccentricity; only the abstract was read.
- Older studies of crossings in normal eyes (Weinberg 1990; Jefferies 1993): artery anterior in roughly 70% of crossings
  overall and in nearly all crossings where a branch vein occlusion occurs. Tomita 2023 (82.4%) is the opened value.
- The Fahraeus relation between tube and discharge haematocrit of Pries et al. (1990), H_T / H_D = H_D + (1 - H_D)
  (1 + 1.7 exp(-0.415 D) - 0.6 exp(-0.011 D)).
- Inter-B-scan times of commercial OCTA instruments (a few ms) and their A-scan rates other than those printed in the papers
  read here (70 kHz RTVue-XR, 68 kHz Cirrus, 85 kHz Spectralis OCT2, 100 kHz PLEX Elite).
- That large retinal vessels near the disc bulge visibly into the vitreous on OCT B-scans and that the ILM is draped over them.
- Mean retinal circulation time of about 4-5 s and total retinal blood flow of about 80 uL/min in some older laser Doppler
  work (Feke 1989).
- Peripapillary RNFL of about 95-100 um on the 3.5 mm circle of current commercial OCT (Cirrus, Spectralis normative data).
- Takahashi et al. 2009 network model of the human retinal microcirculation (pressures and velocities by generation); only
  its inlet pressure (38.9 mmHg) was seen, quoted by Arciero 2013.
- Scheibe et al. 2016 (Exp Eye Res 148): population values of rim radius, rim height and slope by direction and sex.
- Width of the peripheral avascular rim before the ora serrata (of the order of 1 mm).

## 5. Appendix: reading notes, in the order of reading

Each note says how the source was read (raw full text, full page through the fetch tool, or abstract only),
who was measured and how, and where in the source each number stands.

### N1. Campbell et al. 2017, Sci Rep 7:42201 (PMC5301488) - FULL TEXT read
- Who/how: 9 eyes of 9 healthy adults (age 30.2 +- 7.4 y, 3 F / 6 M; refraction -1.3 +- 1.7 D). RTVue-XR (Optovue) 70 kHz
  SD-OCT, SSADA, projection-resolved (PR-OCTA). Axial resolution 5 um (structure), 20 um for the SSADA flow signal; transverse spot
  15 um; axial voxel 3.1 um; 304 x 304 A-scans; montage of four 4.5 x 4.5 mm volumes along the disc-fovea axis (Methods).
- Plexus bounds they propose (Methods "Segmentation boundaries", Fig. 5): RPCP = NFL; SVP = inner 80% of GCC (NFL+GCL+IPL) without
  the NFL; ICP = outer 20% of GCC to inner 50% of INL; DCP = outer 50% of INL to outer border of OPL. Inter-plexus (capillary-free)
  spaces: within the IPL (SVP-ICP) and within the INL (ICP-DCP).
- Peaks of depth-resolved capillary density (Fig. 3 legend): SVP peak in the GCL; RPCP peak in the NFL (peripapillary only, no
  trough between RPCP and SVP); ICP peak "at inner border of INL"; DCP peak "at outer border of INL".
- "The 3 plexuses merge into one at the edge of the foveal avascular zone" (Results); ICP and DCP "merge into a single layer
  approximately 6-7 mm temporal to the fovea" (Results, Fig. 4).
- Table 1, peak capillary density (fraction of area with flow pixels in ONE-VOXEL-thick planes, 0.8 x 0.1 mm samples, large vessels
  masked; mean +- SD, n = 9) - this is a DEVICE quantity: RPCP peripapillary 0.30 +- 0.09; SVP 0.37 +- 0.10 / 0.28 +- 0.05 /
  0.31 +- 0.04 / 0.17 +- 0.03 (peripapillary / parafoveal / perifoveal / peripheral 7 mm temporal); ICP 0.17 +- 0.05 / 0.22 +- 0.05
  / 0.21 +- 0.07 / 0.22 +- 0.04 (peripheral = merged ICP+DCP); DCP 0.12 +- 0.04 / 0.13 +- 0.06 / 0.15 +- 0.07.
- Connectors (Results, Fig. 6): interconnecting segments are seen in the inter-plexus spaces; they "arise from terminal arterioles
  and venules in the SVP"; "diving venules are seen more clearly than diving arteriole in the ICP, DCP, and interconnecting layers";
  a diving venule "gives rise to a radiating network of capillaries in all 3 plexuses". Largest arcade vessels "interweave between
  the NFL and GCL" and so appear in both RPCP and SVP slabs.
- Repeatability (CV) of density: 1.9% RPCP, 2% SVP, 1.7% ICP, 3.3% DCP.

### N2. An, Yu, Freund, Yu, Balaratnasingam 2020, IOVS 61(10):3 (PMC7443114) - FULL TEXT read
- Who/how: 16 eyes of 12 donors without eye disease, age 18-89 (mean 66.8 +- 21.9 y); central retinal artery cannulated, perfusion
  fixed and labelled (lectin-FITC / phalloidin / anti-aSMA), flat mount, confocal (20x NA 0.75, field 0.635 x 0.635 mm, z step 1 um),
  2 fields per eye = 32 z-stacks, taken in the parafovea = ring 0.5 to 1.4 mm from the centre of the foveola. No shrinkage correction
  is described. (Methods; Table.)
- Stratification used: SVP between ILM and the GCL/IPL border; ICP between the IPL and the inner half of the INL; DCP in the outer
  half of the INL and the OPL (Methods; Fig. 2B).
- Class definitions: artery > 15 um; arteriole 8-15 um; capillary < 8 um; venule 8-20 um; vein > 20 um (Methods).
- "Retinal arteries and veins were always found at the level of the SVP. Infrequently, both arteries and veins were seen to extend
  to the level of the ICP. Retinal arteries and veins were not seen at the level of the DCP." SVP capillaries: three-dimensional with
  numerous vertical connections to the ICP; ICP: most tortuous, irregular loops; DCP: "highly planar", closed loops (Results).
- INFLOW (150 traced pathways, 16 eyes; "11 ... pathways were identified per 1 mm2 of retina"): Pattern 1, 79%: artery -> a3
  arteriole in the SVP -> SVP capillaries; smaller arterioles and capillaries of the SVP go on to the ICP; some a1 branches go on to
  the DCP. Pattern 2, 21%: artery -> a3 arteriole that goes to the ICP with no branch to the SVP; a1 branches from the ICP supply
  the DCP. "There were no cases where an artery or arteriole at the level of the SVP directly supplied the DCP, bypassing the ICP."
  "The origin of vascular inflow for the DCP was always the ICP" (a1 segments). More SVP-ICP connections than ICP-DCP connections
  (qualitative, Fig. 2A). Many SVP capillaries run artery -> vein inside the SVP without any connection to the ICP (Suppl. Fig. S2).
- OUTFLOW (150 traced pathways; 11 per mm2): 1) SVP v3 -> vein directly 34.2%; 2) ICP v3 -> vein directly 7.6%; 3) DCP v3 -> vein
  directly 4.0%; 4) ICP + SVP v3 converge first 18.9%; 5) DCP + SVP 1.7%; 6) DCP + ICP 15.6%; 7) all three converge 17.9% (Fig. 10).
  Number of v3 venules found over all 32 fields: 219 in the SVP, 181 in the ICP, 118 in the DCP. [Derived by me: 32 x 0.403 mm2 =
  12.9 mm2, so 17.0, 14.0 and 9.1 v3 venules per mm2; 150 pathways / 12.9 mm2 = 11.6 per mm2, which agrees with their "11".]
- DCP collecting venules: capillary loops converge on a central draining v3 ("vortex"); "The v3 were found to have highly variable
  lengths within the DCP prior to draining into the SVP. The v3 arising within locations distant from a retinal vein have a long
  course within the DCP and traverse superiorly in an oblique fashion. The v3 that arise from DCP adjacent to or directly underneath
  a retinal vein have a short and vertical course." SVP and ICP v3 are short, formed next to a vein.
- Lumen diameters, mean +- SD (Results "Vessel Diameter Analysis", Fig. 11): DCP capillary 6.9 +- 0.9 um (n = 228); a1 8.4 +- 0.8
  (165); a2 10.9 +- 1.6 (128); a3 17.9 +- 4.2 (98); a4 (artery in the SVP) 31.5 +- 7.6 (40); v1 9.8 +- 0.9 (169); v2 12.1 +- 1.4
  (120); v3 18.8 +- 4.0 (77); v4 (vein in the SVP) 36.7 +- 6.1 (32). Capillary diameter +0.04 um per year of age (P = 0.048).
  Horton-Strahler orders counted from DCP capillaries upward.
- aSMA: strong in arteries, arterioles, a1 (abrupt fall before the DCP capillaries); arterial-side capillaries of SVP and ICP stain
  more than venous-side; DCP nearly devoid.

### N3. Hirano, Chanwimol, Weichsel, Tepelus, Sadda 2018, Sci Rep 8:9380 (PMC6010462) - FULL TEXT read
- Who/how: 22 right eyes of 22 normal subjects, 34.0 +- 6.9 y (22-55). Spectralis OCT2 (880 nm, 7 um axial resolution in tissue,
  85 kHz), full-spectrum probabilistic OCTA (no spectral splitting, so OCTA keeps the OCT axial resolution), 768 A-scans per 15 deg
  (about 6 um per A-scan); one 15 x 15 deg scan and two 15 x 5 deg scans along the fovea - BMO-centre axis; with and without 3-D
  projection removal (same peaks either way). Largest superficial vessels removed (vesselness filter, brightest 9% of pixels).
- Parafovea (2.5-3.75 deg) and perifovea (6.25-7.5 deg), four quadrants each: "All eight examined regions around the fovea had sharp
  vessel density peaks near the inner and outer boundary of the inner nuclear layer (INL), which represented the ICP and DCP."
- SVP: in all four PARAFOVEAL quadrants two peaks, "one small peak at the nerve fiber layer (NFL)-ganglion cell layer (GCL)
  junction and one larger, broader peak within the GCL"; in the PERIFOVEA one SVP peak, "shifted towards the inner limiting
  membrane" in the nasal, superior and inferior quadrants (thicker NFL there). So 4 bands in the parafovea, 3 in the perifovea
  (Fig. 2). A plexus in the NFL is also seen "at approximately 3-5 deg from the fovea, both temporally and nasally" (Fig. 3D,E).
- Along the fovea-disc axis SVP, ICP and DCP are separate from 12.5 deg nasal to 22.5 deg temporal; "even at 22.5 deg temporal to
  the fovea, the ICP and DCP could be clearly separated at a peak to peak distance of roughly 25 um" (Discussion; Fig. 3C).
  DISAGREES with Campbell 2017 (merge at 6-7 mm): the authors put it down to axial resolution (7 um vs 20 um for SSADA).
- "shifting the outer boundary of the inner plexiform layer (IPL) by constant amounts, either anteriorly or posteriorly, yields
  practical approximations for the separating boundaries between SVP and ICP, as well as ICP and DCP" (Discussion).
- DCP en face: "vortex-like configuration of vascular loops surrounding a central seed point ... apparent in the DCP, but not in
  the ICP" (Fig. 4); the centre "appeared to be a vertical inter-connecting vessel".
- No depths in um are given in the text (profiles are in scaled depth; Fig. 3 in um from the IPL-INL boundary, figure only).

### N4. Nesper & Fawzi 2018, IOVS 59:3858 (PMC6071478) - FULL TEXT read
- Who/how: 20 eyes of 10 healthy subjects, 30.8 +- 6.3 y. Cirrus HD-OCT 5000 AngioPlex (OMAG; 840 nm, 68 kHz, 4 repeated B-scans,
  245 x 245 A-scans in 3 x 3 mm = 12.2 um sampling, exported 429 x 429), axial resolution "approximately 5 um in tissue". Manual
  tracing by one grader on thin (30 um) slabs + cross-sections; "Remove Projections" on.
- Slabs used: SCP = ILM to 55 um above the outer IPL boundary; MCP = 55 to 6 um above it; DCP = 6 um above to 50 um below it.
- "In all eyes, we found that SCP arterioles were consistently more anterior (closer to the vitreous) than adjacent venules"
  (Results, Fig. 2).
- Arterioles and venules of the SCP connect to capillaries of each of the three plexuses; direct SCP-arteriole-to-DCP connections
  were confirmed only for channels with an oblique course (vertical ones are confounded by projection); SCP and MCP capillaries
  drain directly into SCP venules; DCP vortices have central channels that drain directly into SCP venules; the capillaries that
  radiate from a vortex connect to arterioles, to venules and to other vortices; DCP channels cross the horizontal raphe (Figs 7, 8).
  Model: "hammock" (parallel) plus anastomoses between the layers.
- SECONDARY, [ANIMAL: rat] quoted from Leahy et al. 2015: anastomoses per mm2: 253 between MCP and DCP, 77.2 between SCP and MCP,
  26.9 between SCP and DCP (to be checked in the original).
- DISAGREES with An 2020 (histology: no arteriole goes from the SVP straight to the DCP). Possible reasons: lateral resolution and
  12 um sampling cannot show a short passage through the ICP; one of their examples ends "at the border of the foveal avascular
  zone", where the plexuses are one layer.

### N5. Cabral, Pereira, Ledesma-Gil, Rodrigues, Coscas, Sarraf, Freund 2020, IOVS 61(6):44 (PMC7415320) - FULL TEXT read
- Who/how: 14 eyes of 7 healthy subjects, 28 +- 5 y. Spectralis OCT2 dense B-scan OCTA, 10 x 3 deg superior or inferior perifovea,
  500 B-scans 1.79 um apart, 7 repeats, full-spectrum probabilistic algorithm, 3-D PAR; Imaris filament tracing (86.9 +- 1.8% of
  the binarised OCTA volume recovered by the graph); for 3 adjacent arteriole-venule pairs per graph (identified on colour
  photographs) the SHORTEST PATH through the graph was computed (126 paths).
- "In all cases, the shortest path connections coursed through the DVC (ICP + DCP). We did not identify any shortest path
  connections confined to the SVC. Superficial arterioles connected more commonly to the ICP. At the ICP, shortest paths continued
  either to the DCP or ascended to a vein at the level of the SVC. The DCP received most connections from the ICP; however, some
  shortest pathways connected directly with the SVC." Paths often bifurcate in the ICP (one branch up to a collecting venule, one
  on through the DCP). Venules that ascend from the DCP start in a vortex.
- Slab bounds: SVC = ILM to 17 um anterior to the outer IPL boundary; DVC = from there to the OPL boundary.
- Their own caveats: shortest-path favours ICP routes; PAR may remove deep connections; low-flow SVC routes may be invisible.

### N6. Lavia, Mece, Nassisi, Bonnin, Marie-Louise, Couturier, Erginay, Tadayoni, Gaudric 2020, Sci Rep 10:1474 (PMC6992636) - FULL TEXT read
- Who/how: 10 eyes of 10 healthy subjects (4 M, 6 F; 31.8 +- 3.4 y, 25-37; refraction -0.4 +- 1.4 D). PLEX Elite 9000 swept
  source (100 kHz, 1040-1060 nm, axial resolution about 6.3 um, transverse about 20 um), OMAGc, 3 x 3 mm scans (300 x 300 A-scans,
  4 repeats, B-scans 10 um apart) montaged into a 22 mm horizontal and a 22 mm vertical band through the fovea (25 scans per eye).
- En face slabs: SVP = ILM to inner two-thirds of the IPL; ICP = from there to "just behind the INL-OPL interface"; DCP = from
  there to "just behind the OPL-ONL interface"; slab thickness varied with eccentricity (Suppl. Data 1, not opened).
- DEPTH OF THE PLEXUSES BELOW THE ILM (B-scan analysis; PR-OCTA projection removal; large vessels masked; flow pixels counted per
  6 um depth plane in 0.3 x 0.3 mm samples; volumes aligned to the RPE; TEMPORAL horizontal meridian, 1-11 mm; mean of 10 eyes;
  Fig. 5 legend and Results):
  * 1 mm: SVP peak "at 67-um depth from the retinal surface, within the ganglion cell layer"; SVP-ICP distance 48 um; ICP-DCP
    distance 42 um [so ICP about 115 um and DCP about 157 um below the ILM - my sum].
  * 2, 3, 4 mm: ICP peak "between 109 and 91 um"; DCP peak "between 157 and 121 um".
  * SVP-ICP distance 36 um at 7 mm. ICP-DCP distance 30 um at 6 mm, 24 um at 7 mm, 18 um at 8 mm ("two poorly distinguishable
    plexuses became a flattened peak"). 9-11 mm: only two peaks (SVP and DCP) "at a reciprocal distance greater than 50 um" (up to
    55 um, Fig. 4 legend).
  * SVP-DCP distance (Fig. 6B): "about 100 um at 1 mm", 70 um at 5 mm, about 50 um between 8 and 11 mm.
  * Share of eyes with three separable plexuses (Fig. 6A): 100% up to 3 mm; from 80% to 10% between 4 and 8 mm; 0% at 9 mm.
    Peak finder: plexuses nearer than 9 um count as one.
  * Fig. 4 legend: SVP "within the ganglion cell layer and the superficial part of the inner plexiform layer"; ICP "within the
    deeper part of the IPL and the more superficial part of the inner nuclear layer"; DCP "within the deeper part of the INL and the
    superficial part of the outer plexiform layer".
- Where the ICP ends (C-scan capillary density, device quantity): below 5% at 5.6 mm temporal, 8.9 mm nasal, 6.5 mm superior,
  5.5 mm inferior; below 2% from 7.9 mm temporal, 10 mm nasal, 8.5 mm superior, 7 mm inferior. Its limit is an oval with a
  horizontal long axis. "The progressive vanishing of the ICP in the periphery should not be understood as a merge with the DCP."
- DCP: "planar, lobular pattern with units centred by small vortex venules", the same from fovea to periphery; density about 20%
  from perifovea to near periphery, 12% at 10 mm.
- Table 1, capillary density % (device quantity: PLEX Elite, flow pixels / pixels in 0.1 x 0.8 mm samples of the slab, large
  vessels masked; mean +- SD, n = 10) at 1 / 2 / 4 / 8 / 10 mm:
  Temporal SVP 33.0+-1.3 / 32.7+-1.5 / 25.5+-2.1 / 15.9+-2.4 / 11.7+-1.8; ICP 17.2+-2.4 / 19.0+-5.0 / 12.0+-2.2 / 1.9+-0.9 /
  0.4+-0.1; DCP 18.7+-4.4 / 18.4+-4.1 / 17.7+-2.2 / 15.2+-2.9 / 11.8+-3.9.
  Nasal SVP 33.2+-0.8 / 35.0+-1.8 / NA / 21.0+-2.3 / 15.2+-2.4; ICP 21.5+-2.9 / 19.3+-2.8 / NA / 8.5+-3.0 / 3.9+-1.8; DCP
  20.5+-3.6 / 19.5+-6.0 / NA / 13.2+-2.6 / 10.3+-1.7.
  Superior SVP 29.3+-2.0 / 35.8+-1.7 / 36.5+-3.5 / 14.3+-2.2 / 11.5+-1.4; ICP 24.8+-5.0 / 24.0+-4.3 / 17.9+-3.5 / 3.3+-1.4 /
  1.6+-0.9; DCP 29.1+-4.0 / 18.4+-7.1 / 16.7+-5.7 / 16.4+-3.3 / 10.3+-2.5.
  Inferior SVP 32.5+-1.6 / 34.2+-2.2 / 35.7+-2.7 / 13.6+-3.0 / 10.7+-2.6; ICP 22.2+-4.4 / 18.5+-4.6 / 13.9+-2.6 / 0.8+-0.5 /
  0.9+-0.4; DCP 26.5+-3.0 / 22.9+-3.3 / 16.3+-3.5 / 16.7+-2.9 / 14.8+-4.7.
- Zones used (Polyak): foveola radius 350 um; foveal floor 400 um; parafovea 400-1250 um; perifovea 1250-2750 um; near periphery
  2750-4250; mid periphery 4250-7250; far periphery beyond 7250 um.
- Caveat they give: SVP and ICP are 3-D meshworks, so the gap between the outermost SVP capillaries and the innermost ICP
  capillaries is smaller than the peak-to-peak distance.

### N7. Freund, Sarraf, Leong, Garrity, Vupparaboina, Dansingani 2018, JAMA Ophthalmol 136:1262 (PMC6248171) - ABSTRACT only (PMC gives no full text)
- DISEASE (retinal vein occlusion), used only as indirect evidence: 23 eyes, 101 collateral vessels (4.4 +- 2.0 per eye); all had
  part of their course in the deep vascular complex, none was confined to the SVP. Read by the authors as support for a serial
  arrangement with venous drainage mainly through the deep complex.

### N8. Hormel, Jia, Jian, Hwang, Bailey, Pennesi, Wilson, Morrison, Huang 2021, Prog Retin Eye Res 80:100878 (PMC7855241) - REVIEW, sections 5-6 and figure legends read in full text
- Section 6.1: nerve-fibre-layer plexus (NFLP, includes the RPCP): "Where the NFL is thick, the capillaries stack in overlapping
  layers approximately every 47 um. Where the NFL is thin (below 18 um), the NFLP is absent (Jia et al., 2017)" - SECONDARY, the
  primary paper is Jia 2017 (to open). Arterioles and venules "often partially reside in this layer".
- Ganglion-cell-layer plexus (= SVP of others) "occupies the GCL and extends through the inner 67% of GCL/IPL"; the lower border
  "67% of the GCL+IPL thickness below the NFL-GCL boundary ... corresponds to the watershed between the GCLP and the intermediate
  capillary plexus where vascular density reaches a minimum" (replaces "80% of GCC" of Campbell 2017, which fails near the disc).
- ICP "at the IPL / inner nuclear layer (INL) boundary", DCP "at the INL / outer plexiform layer (OPL) boundary"; they "form two
  narrow laminar planes in the macula", whereas SVC capillaries are spread through the volume of NFL and GCL. "More peripherally,
  where the INL is too thin to separate them, the ICP and DCP merge into one network". "In the fovea, the retinal plexuses merge
  into a single capillary ring that encircles the foveal avascular zone".
- Section 6.2 (serial vs parallel): arterioles and venules lie in the SVC, "primarily centered in the GCLP"; a strictly serial
  organisation would imply falling oxygen from SVC to DCP and equal flow in the plexuses, neither of which is observed (macaque
  oxygen electrodes; hyperoxia reduces flow only in the deep complex - Hagag 2018); conclusion "neither strictly serial nor
  parallel, but a composite network".
- Section 4/9: commercial OCT 1/e2 spot 15-20 um "larger than the typical capillary width of 5-10 um".

### N9. Snodderly, Weinhaus, Choi 1992, J Neurosci 12:1169 (PMC6575794) - ABSTRACT only so far [ANIMAL: macaque, Macaca fascicularis]
- "Throughout the central retina, two planes of capillaries bracket the inner nuclear layer to form a sclerad capillary network.
  In some regions, especially near the fovea, a second, more vitread network brackets the ganglion cell layer with another pair of
  capillary planes. Wherever the nerve fiber layer is thick, the vitread network becomes less planar and is multilayered."
- Capillaries among nerve fibres run parallel to the fibres; next to ganglion cell bodies they are less ordered.
- "As many as 60-70% of the photons passing through the retina in the peripapillary region will encounter one or more capillaries".
- "Median capillary diameter increases with retinal depth from 4.5-4.7 microns in the nerve fiber layer to 5.0 microns at the
  sclerad border of the inner nuclear layer" (histology; macaque).

### N10. Jia, Simonett, Wang, Hua, Liu, Hwang, Huang 2017, IOVS 58:5188 (PMC5637456) - FULL TEXT read
- Who/how: 10 eyes of 10 healthy subjects (30 +- 5 y). RTVue-XR Avanti (840 nm, 70 kHz; optical resolution 15 um transverse, 5 um
  axial; sampling 15 x 15 x 3 um), SSADA, four 4.5 x 4.5 mm scans montaged to about 8 x 8 mm on the disc; NFL slab, maximum
  projection; large vessels removed; density in 9 x 9 pixel cells; 32 angular x 0.5 mm radial sectors.
- Stacked-layer model fitted to all sectors (R2 = 0.85): CD = CDmax * [1 - (1 - d)^((NFLT - NFLTth)/9)], unit layer 9 um (one
  capillary diameter, from Henkind's histology). Fit: NFLTth = 17.9 um ("the RPCP disappears when the NFL is thinner than
  17.9 um"), CDmax = 84%, d = 19% apparent volume density at the 15 um resolution of the instrument; "resolution-corrected
  volumetric capillary density should be 11.2%". Half maximum (42%) at NFL = 48 um. "the number of capillaries stacked on top of
  each other would be one, two, and three for NFL thicknesses of 40, 80, and 120 um" (Discussion).
- Extent: dense RPCP (above 42%) and NFL above 48 um reach "~5.0 mm along the superotemporal arcuate bundle and ~5.5 mm along the
  inferiotemporal arcuate bundle as measured from the disc center" (Results, Fig. 7). Capillaries run parallel to the nerve fibres
  (radial at the disc, arcuate along the bundles).
- SECONDARY statement (citing Campbell 2017): "the distance between the intermediate capillary plexus and the deep capillary plexus
  (DCP) ranges from 35 to 50 um, and the distance between the DCP and choriocapillaris ranges from 100 to 160 um in the macula".

### N11. Leahy, Radhakrishnan, Weiner, Goldberg, Srinivasan 2015, IOVS 56:5785 (PMC4559217) - full text opened through WebFetch (PMC page) [ANIMAL: rat]
- 3 eyes of male Sprague-Dawley rats; 1300 nm OCT microscope, 7.2 um transverse and 3.6 um axial resolution, field 1.48 x 1.48 mm;
  vectorised graph.
- Branches whose two ends lie in different layers (Results, Fig. 5; ONE data set, no spread): superficial-intermediate 77.2 per
  mm2; superficial-deep 26.9 per mm2; intermediate-deep 253.0 per mm2. The paper does not say which are arterial or venous.
- Orders: major vessels 1, arterioles and venules 2, capillaries 3 and higher; "higher order branches in deeper layers".

### N12. Curcio, Messinger, Sloan, Mitra, McGwin, Spaide 2011, IOVS 52:3943 (PMC3175964) - full text opened through WebFetch (PMC page; first 100,000 characters)
- Who/how: 18 normal donor maculas, age 40-92 y; immersion fixed (1% paraformaldehyde + 2.5% glutaraldehyde), osmium-tannic acid,
  epoxy resin, 0.8 um sections through the foveola; 21 layers measured at 25 locations (0, 0.05, 0.1, 0.2, 0.4, 0.6, 0.8, 1.0, 1.5,
  2.0, 2.5, 3.0 mm nasal and temporal). HISTOLOGY, NOT corrected for shrinkage: "We chose not to correct thickness measurements for
  these tissue volume changes"; median shrinkage 14.5% overall and 29% in the fovea (against ex vivo OCT of the same eyes).
- Table 1 (mean / SD, um), 1 mm NASAL | foveal centre | 1 mm TEMPORAL:
  NFL 18.4/6.4 | 0 | 11.1/9.0; GCL 72.8/23.1 | 0 | 56.7/12.7; IPL 36.9/8.9 | 0 | 35.3/6.1; INL 63.9/10.2 | 0 | 59.1/11.9;
  OPL synaptic 6.7/2.0 | 0 | 6.8/2.0; OPL pedicles 7.1/2.2 | 0 | 6.1/2.2; Henle fibre layer 48.9/17.1 | 21.6/12.8 | 54.5/19.8;
  ONL rods 18.3/5.7 | 0 | 20.7/4.3; ONL cones 10.3/3.1 | 33.6/13.9 | 11.3/2.8; total neurosensory retina 336.6/49.6 | 158.8/54.6 |
  323.6/38.0. (Values were set to 0 where SD > mean, i.e. GCL, IPL, INL at the foveal centre.)
  [Derived by me, cumulative depth below the ILM at 1 mm, uncorrected histology: nasal NFL/GCL 18, GCL/IPL 91, IPL/INL 128, INL/OPL
  192 um; temporal 11, 68, 103, 162 um.]
- Results: GCL thickest at 0.8-1 mm (72.8 um nasal, 59.3 um temporal), "decreases to 13.8 to 19.6 um at 3 mm eccentricity"; IPL
  thickest (38.5 um) at 1.5 mm; Henle fibre layer thickest at 0.4 mm (72.0 um nasal, 54.6 um temporal); OPL sublayers "first
  appear at the 0.4-mm measurement location"; ONL thickest (62.2 um) at the foveal centre. Foveal centre total 158 um ("205 um
  corrected for shrinkage", Discussion). At 1 mm GCL, INL and Henle layer are 17.3-21.1%, 18.0-18.5% and 14.2-16.6% of the retina.
- Per-eccentricity values of every layer exist only as graphs (Figs 7-8) and in the authors' database; not read as numbers.

### N13. Nieves-Moreno, Martinez-de-la-Casa, Cifuentes-Canorea, et al. 2017, PLoS One 12:e0180450 (PMC5498048) - full text opened through WebFetch
- Who/how: 297 eyes of 297 healthy Caucasian subjects (179 F, 118 M; 56.07 +- 18.72 y, range 18-87), axial length 23.44 +- 1.14 mm;
  Spectralis (Heidelberg), 20 x 20 deg cube of 49 lines, automated segmentation, software 6.0c, no manual correction; ETDRS grid
  (1, 3, 6 mm). Tables give means and 1st/5th/95th percentiles (no SD) per age group; only total retina, RNFL, GCL, IPL.
- Means for age 18-33 / 34-50 / 51-68 / 69-87 y (um):
  TOTAL RETINA (Table 2): central 277/280/279/277; nasal inner 351/349/344/337; nasal outer 322/317/313/305; superior inner
  347/348/342/334; superior outer 302/302/298/(392 as printed, probably 292); temporal inner 331/334/329/323; temporal outer
  284/285/281/277; inferior inner 345/344/339/332; inferior outer 292/290/285/281.
  RNFL (Table 3): central 12.8/12.5/12.7/12.9; nasal inner 22.1/22.1/21.9/21.6; nasal outer 53.2/52.9/51.5/50.3; superior inner
  24.8/24.9/24.2/24.7; superior outer 37.7/39.6/37.9/39.7; temporal inner 17.3/17.8/17.8/18.3; temporal outer 18.7/19.3/19.9/20.7;
  inferior inner 26.2/27.2/26.5/25.6; inferior outer 41.4/42.4/41.4/41.1.
  GCL (Table 4): central 19.6/18.4/17.1/16.6; nasal inner 50.7/51.0/49.9/46.9; nasal outer 35.0/35.4/35.8/34.0; superior inner
  49.6/50.6/50.2/47.4; superior outer 32.9/33.6/33.9/32.1; temporal inner 46.5/47.4/46.4/43.1; temporal outer 34.9/35.0/34.8/33.1;
  inferior inner 49.5/50.6/50.2/47.0; inferior outer 31.5/31.3/31.7/30.6.
  IPL (Table 5): central 22.6/22.3/22.0/21.7; nasal inner 44.0/43.6/42.5/40.1; nasal outer 29.5/29.1/28.8/27.0; superior inner
  42.2/(24.4 as printed, probably 42.4)/41.1/39.0; superior outer 28.7/28.8/28.4/26.8; temporal inner 42.2/43.0/41.7/39.6; temporal
  outer 31.9/32.3/31.8/30.8; inferior inner 42.1/42.2/41.0/38.6; inferior outer 27.5/26.8/26.6/25.6.

### N14. Foveal pit: Dubis 2009 (PMC3327485), Wagner-Schuman 2011 (PMC3053303), Dubis 2012 (PMC3339921), Chui 2012 (PMC3348263) - full texts opened through WebFetch
- Dubis, McAllister, Carroll 2009, Br J Ophthalmol 93:1223: 65 subjects (13-52 y, mean 26.3), Stratus OCT (six radial B-scans), part
  also Cirrus. Pit model = difference of two Gaussians with a common centre, F(x) = A1*exp(-(x-mu)^2/(2*s1^2)) -
  A2*exp(-(x-mu)^2/(2*s2^2)) + z (Equation 1; least squares). Diameter = rim to rim (zero slope), depth = thickness at the rim minus
  thickness at the centre, slope = maximum of arctan(F'). Emmetropes (n = 39): depth 122 um (SD 20.2), diameter 1.97 mm (SD 0.177),
  slope 12.24 deg (SEM 0.32) (Table 1 and text). Stratus vs Cirrus in 21 subjects: depth 113.5 vs 112.5 um, diameter 1.905 vs
  1.912 mm, slope 12.16 vs 11.71 deg (Table 2). Left-right correlation r = 0.92 (depth), 0.87 (diameter), 0.86 (slope).
- Wagner-Schuman et al. 2011, IOVS 52:625: 90 healthy adults (27.8 +- 9.0 y; axial length 24.4 +- 1.2 mm), Cirrus HD-OCT 6 x 6 mm,
  lateral scale corrected by axial length / 24.46 mm; same DoG model on six radial profiles. Depth: men 0.120 +- 0.027 mm, women
  0.119 +- 0.019; Caucasian (n = 60) 0.114 +- 0.025, African/African American (n = 30) 0.129 +- 0.019. Diameter: Caucasian
  1.88 +- 0.16 mm, African American 2.07 +- 0.22 mm; range over all 90 subjects 1.54-2.51 mm. Slope: 11.9 +- 2.9 and 12.3 +- 2.3 deg
  (Figs 4, 5 and text).
- Dubis et al. 2012, IOVS 53:1628: 42 subjects (26.5 y, 18-67), Cirrus; FAZ from AOSLO (11) or Retinal Function Imager (33). Table 1:
  pit depth 0.116 +- 0.026 mm (0.048-0.156); diameter 1.85 +- 0.23 mm (1.12-2.40); slope 12.5 +- 3.2 deg (5.1-21.0); volume
  0.081 +- 0.035 mm3; pit area 2.75 +- 0.69 mm2; FAZ area 0.43 +- 0.25 mm2 (0.05-1.05); FAZ diameter 0.66 +- 0.22 mm (0.20-1.08).
  FAZ area vs pit volume rho2 = 0.46, vs pit depth 0.29, vs pit area 0.33.
- Chui, Zhong, Song, Burns 2012, Optom Vis Sci 89:602: 15 eyes of 11 subjects (31 +- 9 y), AOSLO motion-contrast capillary maps +
  Spectralis OCT. Table 1: FAZ area 0.33 +- 0.19 mm2 (0.04-0.66); FAZ effective diameter 622 +- 203 um (231-916); pit depth
  122 +- 29 um; pit width at half depth 912 +- 148 um; crest-to-crest distance 2374 +- 340 um; central foveal thickness 223 +- 36
  um; foveal photoreceptor thickness (OPL/ONL border to RPE) 199 +- 24 um; maximum retinal thickness at the crest 343 +- 23 um.
  Crest-to-crest vs FAZ r = 0.76; central thickness vs FAZ diameter r = -0.80.
- None of the four gives the layer thicknesses at the edge of the FAZ.

### N15. Layer thickness by ETDRS sector, all layers: Indian J Ophthalmol 2022 (PMC9672761, PMID 35918959) - full text opened through WebFetch (Table 2 copied in two passes)
- Who/how: 308 eyes of 159 healthy Indian subjects (46.06 +- 13.06 y, 20-75); Spectralis HRA+OCT, 30 x 25 deg volume of 61 lines,
  automated segmentation, each scan checked; ETDRS grid 1 / 3 / 6 mm. Age groups < 30 (50 eyes), 30-50 (142), > 50 (116).
- Table 2, mean +- SD (um), group < 30 y | 30-50 y | > 50 y:
  CENTRAL 1 mm: total 246.55+-18.73 | 252.41+-21.68 | 263.01+-20.55; RNFL 9.94 | 9.90 | 10.62; GCL 11.22+-2.82 | 11.67 | 12.03;
  IPL 17.10+-2.44 | 17.45 | 18.34; INL 13.84+-2.64 | 15.64 | 18.13; OPL 20.76+-4.61 | 21.69 | 24.29; ONL 84.51+-9.84 | 87.16 | 90.10.
  INNER RING (0.5-1.5 mm from the centre), sup / nas / inf / temp, group < 30 y:
   RNFL 22.63+-2.23 / 20.14+-1.65 / 24.43+-2.54 / 16.31+-0.99; GCL 53.22+-3.71 / 50.80+-4.30 / 52.37+-4.26 / 47.14+-4.46;
   IPL 41.90+-2.55 / 41.88+-2.85 / 41.65+-3.02 / 40.49+-3.00; INL 39.55+-3.08 / 39.39+-3.29 / 40.65+-4.04 / 36.8+-3.4;
   OPL 32.24+-6.99 / 29.49+-3.38 / 34.69+-9.75 / 32.00+-4.73; ONL 67.61+-10.01 / 72.57+-7.28 / 60.86+-10.45 / 66.12+-6.86;
   total 338.47+-13.77 / 337.14+-14.21 / 335.10+-14.29 / 320.47+-14.57.
  INNER RING, group 30-50 y: RNFL 22.82 / 19.76 / 23.31 / 16.85; GCL 49.95 / 47.36 / 49.01 / 44.30; IPL 40.11 / 40.10 / 39.57 / 39.14;
   INL 40.82 / 40.09 / 41.24 / 38.29; OPL 31.80 / 29.47 / 33.99 / 31.28; ONL 67.94 / 73.97 / 63.05 / 67.36; total 334.89 / 332.84 /
   330.41 / 318.20.
  OUTER RING (1.5-3 mm from the centre), sup / nas / inf / temp, group < 30 y:
   RNFL 35.92+-4.45 / 46.82+-5.25 / 39.51+-5.16 / 17.49+-1.07; GCL 36.41+-2.63 / 41.04+-2.88 / 34.94+-3.02 / 38.12+-3.63;
   IPL 29.20+-2.16 / 31.45+-2.42 / 28.12+-2.38 / 32.80+-2.29; INL 32.51+-1.99 / 35.35+-2.13 / 32.35+-2.64 / 33.90+-2.22;
   OPL 25.61+-1.93 / 27.94+-2.22 / 27.33+-3.74 / 27.45+-2.10; ONL 59.86+-6.35 / 57.37+-5.36 / 50.69+-5.77 / 54.98+-6.04;
   total 298.14+-12.45 / 317.80+-13.10 / 289.55+-13.29 / 281.29+-13.69.
  OUTER RING, group 30-50 y: RNFL 36.82 / 44.85 / 38.63 / 18.20; GCL 36.24 / 41.13 / 35.03 / 37.34; IPL 29.21 / 31.60 / 28.30 / 32.97;
   INL 32.52 / 35.29 / 32.31 / 33.64; OPL 25.89 / 27.85 / 27.00 / 27.66; ONL 58.44 / 56.73 / 50.45 / 54.01; total 297.08 / 314.95 /
   288.13 / 281.59.
- [Derived by me from the < 30 y means: depth of the layer boundaries below the ILM (um), NFL-GCL / GCL-IPL / IPL-INL / INL-OPL /
  OPL-ONL. Inner ring: temporal 16 / 63 / 104 / 141 / 173; nasal 20 / 71 / 113 / 152 / 182; superior 23 / 76 / 118 / 157 / 190;
  inferior 24 / 77 / 118 / 159 / 194. Outer ring: temporal 17 / 56 / 88 / 122 / 150; nasal 47 / 88 / 119 / 155 / 183; superior 36 /
  72 / 102 / 134 / 160; inferior 40 / 74 / 102 / 135 / 162. Central 1 mm disc: 10 / 21 / 38 / 52 / 73.]
- Note: the Spectralis "OPL" is the thin hyper-reflective band; Henle's fibre layer is counted with the ONL.

### N16. Other layer-thickness sources opened (little usable)
- Won, Kim, Park 2016, Medicine 95:e5441 (PMC5120948), via WebFetch: 50 healthy Korean subjects, Spectralis; the thickness tables
  are images on the PMC page - no numbers read.
- Demirkaya et al. 2013, IOVS 54:4934 (PMC5963176), via WebFetch: 120 healthy Caucasian eyes (18-81 y), Topcon 3D OCT-1000 + Iowa
  Reference Algorithm; tables are images; slopes with age from the Fig. 3 legend: pericentral GCL -0.103 um/y, peripheral IPL
  -0.046 um/y, foveal outer segments -0.088 um/y, foveal RPE +0.066 um/y, peripapillary RNFL -0.133 um/y.
- Trinh et al. 2021, Sci Rep 11:558 (PMC7804110), via WebFetch: 253 eyes, Spectralis 8 x 8 grid (0.86 mm cells); thickness by
  location is in the supplement (not opened); "for the INL and the adjacent synaptic layers (IPL and OPL), peak thicknesses occur
  at about 6 deg eccentricity"; GCL outer nasal sector 38.79 +- 2.46 um at 20-29 y, 34.17 +- 3.66 at 70+.
- Bagci et al. 2008, Am J Ophthalmol 146:679 (PMC2590782), via WebFetch: Stratus (15 subjects, 57 +- 11 y); over a 6 mm scan NFL
  31 +- 16, GCL+IPL 68 +- 23, INL 30 +- 8, OPL 32 +- 9, ONL+inner segments 77 +- 20 um (Table 3); ranges along the scan: GCL+IPL
  13-102, INL 7-40, OPL 16-54 um.
- Invernizzi et al. 2018, Ophthalmol Retina 2:808 (PMID 31047534) - ABSTRACT only: 200 eyes (39.9 +- 13.9 y), Spectralis ETDRS maps
  of every layer; values are in the paper (not open); INL thicker in males in centre and inner ring; OPL does not change with age.

### N17. Gabriele et al. 2007, IOVS 48:3154 (PMC1950319) - full text opened through WebFetch
- 12 healthy eyes (37.9 +- 7.2 y; axial length 24.42 +- 0.83 mm), prototype ultrahigh-resolution spectral OCT (840 nm, about 3.5 um
  axial), 6 x 6 mm raster on the disc; disc radius 1.2 +- 0.1 mm (1.03-1.33).
- Decline of peripapillary RNFL thickness with distance from the disc centre, linear mixed model (Table 2), um per mm [95% CI]:
  inferior -50.9 [-58.2, -43.6]; superior -53.7 [-61.4, -46.1]; nasal -53.2 [-60.8, -45.6]; temporal -32.8 [-40.1, -25.5].
  Superior, inferior and temporal profiles first rise, peak and then fall (described up to 2.5, 2.8 and 2.5 mm); the nasal one falls
  from the margin.
- At 1.7 mm from the centre (Table 1), this prototype vs Stratus OCT in the same eyes: overall 153 vs 103 um; temporal 126 vs 72;
  superior 174 vs 128; nasal 131 vs 79; inferior 180 vs 133. The 50 um offset is a segmentation convention of the prototype, so
  the slopes are more portable than the absolute values.

### N18. Abstracts read through PubMed metadata (full texts at iovs.arvojournals.org refuse the fetch tool: HTTP 403)
- Yu PK, Balaratnasingam, Cringle, McAllister, Provis, Yu DY 2010, IOVS 51:6735 (PMID 20688746) - ABSTRACT: 16 human donor eyes,
  perfusion labelling, confocal flat mounts of foveola, fovea, parafovea. "The parafoveal region was supplied by dense vasculature
  with approximately nine closely arranged pairs of arterioles and venules. Each arteriole had abundant branches and a high degree
  of asymmetry (~10 generations and 3.5 orders within 1.2-mm length). Only a few arterioles (average ~2.9) supplied the terminal
  capillary ring."
- Tan, Yu, Balaratnasingam, Cringle, Morgan, McAllister, Yu 2012, IOVS 53:5728 (PMID 22836777) - ABSTRACT: 16 donor eyes, perfusion
  fixed, f-actin label, confocal; location 3 mm SUPERIOR TO THE OPTIC DISC. Four capillary networks: "Nerve fiber layer (NFL),
  retinal ganglion cell (RGC) layer, border of the inner plexiform layer (IPL) and superficial boundary of the inner nuclear layer
  (INL), and boundary of the deep INL and outer plexiform layer". Capillary density (area fraction in the projected network): RGC
  26.74%, NFL 13.69%, IPL 11.28%, deep INL 16.12%. Capillary diameter smaller in the RGC and IPL networks. ANATOMICAL quantity.
- Chan, Balaratnasingam, Yu, Morgan, McAllister, Cringle, Yu 2012, IOVS 53:5502 (PMID 22815351) - ABSTRACT: 17 donor eyes, perifovea
  2 mm NASAL to the fovea; four networks: "(1) NFL, (2) RGCL and superficial portion of IPL, (3) deep portion of IPL and
  superficial portion of INL, and (4) deep portion of INL. Laminar configurations were present in NFL and deep INL networks.
  Remaining networks demonstrated three-dimensional configurations." Density greatest in the networks serving the IPL; no
  difference in capillary diameter between networks.
- Iwasaki & Inomata 1986, IOVS 27:1698 (PMID 3793399) - ABSTRACT: semithin Epon sections of human retinas (histology). Position of
  the SUPERFICIAL capillaries against the thickness of the ganglion cell layer (GCL): foveola (no GCL) and "A-zone" (GCL thinner
  than 15 um): no superficial capillaries. "B-zone" (GCL 15-45 um): capillaries "lie in the outer boundary of the ganglion cell
  layer". "C-zone and parafovea" (GCL thicker than 45 um): capillaries "present within the ganglion cell layer". Perifovea (GCL
  15-45 um): temporal perifovea on the OUTER boundary of the GCL, elsewhere (where there is a distinct nerve fibre layer) on the
  INNER boundary of the GCL. Beyond the perifovea (GCL thinner than 15 um): "most of superficial capillaries touch both boundaries
  of the ganglion cell layer". "Major retinal vessels touch the ganglion cell layer and lie in the similar position to that of
  superficial capillaries."
- Paques, Tadayoni, Sercombe, Laurent, Genevois, Gaudric, Vicaut 2003, IOVS 44:4960 (PMID 14578423) - ABSTRACT [ANIMAL: mouse]:
  "approximately 70% of the capillary connections directing the flow from the arterioles into the deep layer"; venous flow from the
  deep layer joins the major veins through transverse venules; direct arteriovenous connections exist in the superficial layer.
  Deep-layer velocity: red cells 1.26 +- 0.34 mm/s, white cells 0.8 +- 0.32 mm/s (epifluorescence intravital microscopy).
- Fouquet, Vacca, Sennlaub, Paques 2017, IOVS 58:5754 (PMID 29114842) - ABSTRACT [ANIMAL: pig, peripapillary]: second-order arteries
  "resolved exclusively into the superficial vascular plexus"; each radial peripapillary capillary is fed from the SVP and drains to
  the intermediate or deep plexus; "The DVP was a mosaic of approximately 300 to 600 um wide anastomotic watersheds, each drained
  by one or two venules connected to major veins"; direction of flow determined for > 90% of capillaries; serial organisation,
  "The bulk of flow, therefore, traverses the SVP and DVP successively".
- Garrity, Iafe, Phasukkijwatana, Chen, Sarraf 2017, IOVS 58:5548 (PMID 29075766) - ABSTRACT: 152 normal eyes of 95 subjects
  (42 +- 25 y), RTVue XR Avanti with projection removal, 3 x 3 mm. DEVICE quantity, vessel length density: SCP 15.48 +- 2.04 mm-1,
  ICP 15.28 +- 1.82 mm-1, DCP 16.33 +- 2.32 mm-1; FAZ 0.270 +- 0.101 mm2; loss per year of age 0.04 (0.22%), 0.05 (0.27%), 0.06
  (0.30%) mm-1; FAZ +0.0015 mm2 per year.
- Muraoka, Uji, Ishikura, Iida, Ooto, Tsujikawa 2018, IOVS 59:5847 (PMID 30535425) - ABSTRACT: 10 healthy right eyes, high-resolution
  OCTA averaged 10 times; four slabs (RNFL, GCL, top and bottom of the INL). Radial peripapillary capillaries "extended to the
  central macular area", straight and long with few feed points. In the GCL slab arterioles and venules are linked by a capillary
  mesh "with multiple arteriolar feed points and anastomoses". "Vascular plexuses in the top and bottom of the INL consisted of
  capillaries in a vortex arrangement. The center of these vortex arrangements was consistent with the venules in the GCL."
- Chandrasekera, An, McAllister, Yu, Balaratnasingam 2018, IOVS 59:4327 (PMID 30193305) - ABSTRACT: 5 normal donor eyes, perfusion
  labelled, confocal stacks immediately superior, temporal, inferior, nasal to the disc. Four plexuses: radial peripapillary (NFL),
  superficial (GCL), intermediate ("inner boundary of the inner nuclear layer"), deep ("outer boundary of the inner nuclear
  layer"). "The SCP is the only capillary bed that receives feeding and draining branches directly from precapillary arterioles and
  postcapillary venules, respectively. Four different inflow and outflow patterns characterized the communication between the SCP
  and surrounding capillary beds." Series and parallel.
- Tick, Rossant, Ghorbel, Gaudric, Sahel, Chaumet-Riffaud, Paques 2011, IOVS 52:5105 (PMID 21803966) - ABSTRACT: 110 eyes of 57
  healthy adults, high-resolution OCT with layer segmentation. Continuum "from a shallow pit with continuity of the inner nuclear
  layer (INL) over the center (seven eyes; 6.7%), to a complete separation of inner layers overlying a flat and thinner central
  outer nuclear layer (ONL; eight eyes; 7.3%)". Central thickness correlates inversely with inner-layer separation and FAZ size.
- Cohen, Kaliner, Frenkel, Kogan, Miron, Blumenthal 2008, IOVS 49:941 (PMID 18326716) - ABSTRACT: HISTOLOGY, 17 normal post-mortem
  eyes, concentric ring sections at 3.0, 3.5, 4.0, 4.5 mm diameter round the disc, 100 points per ring. RNFL at the 3.5 mm ring:
  overall 60.3 +- 19.5 um; superior 75.3 +- 26.5; inferior 69.4 +- 22.4; nasal 48.1 +- 15; temporal 49.2 +- 26.4 um. Larger rings
  thinner in every quadrant; the share of each quadrant stays the same. (No shrinkage correction stated in the abstract; in vivo
  OCT gives about 100 um at this ring.)
- Bonnin, Mane, Couturier, Julien, Paques, Tadayoni, Gaudric 2015, Retina 35:2347 (PMID 26469532) - ABSTRACT: 41 normal eyes (mean
  31 y), RTVue XR Avanti 3 x 3 mm. "The SCP was composed on average of 7 pairs of arterioles and venules obvious on each 3-mm x
  3-mm optical coherence tomography angiography scanning area. The DCP was composed of a capillary vortex arrangement, whose
  centers were aligned along the course of the macular superficial venules."
- Xu, Yannuzzi, Fernandez-Avellaneda, et al., Freund 2019, Am J Ophthalmol 207:363 (PMID 31226248) - ABSTRACT: graders told that
  veins originate from vortices in the DCP labelled arteries and veins on OCTA with 94.7 +- 2.6% accuracy (75.4% with the
  capillary-free-zone rule only; 50.4% unaided). So on a deep-plexus en face OCTA the vortex centres mark venous connectors.
- Scheibe et al. 2014, Exp Eye Res 119:19 (PMID 24291205) - ABSTRACT: a parametric formula for the 3-D foveal surface, verified on
  432 OCT scans, mean fit error 1.40 um; the formula itself is not in the abstract.

### N19. Human capillary velocities by adaptive optics - full texts opened through WebFetch (PMC pages)
- Gu, Wang, Twa, Tam, Girkin, Zhang 2018, Biomed Opt Express 9:3653 (PMC6191635; first 100,000 characters read): 7 healthy subjects
  (36.6 +- 14.0 y, 24-53; heart rate 64.9 +- 9.0 /min; mean arterial pressure 81.4 +- 7.8 mmHg; axial length 24.32 +- 0.83 mm);
  adaptive-optics near-confocal ophthalmoscope, 800 frames/s, field 1.2 x 0.3 deg, "parafoveal capillaries near the avascular zone";
  velocity from spatiotemporal traces of single erythrocytes, sampled at 100 Hz. Capillary diameter 5.8 +- 0.7 um (Section 3.4).
  Table 4, all 92 capillaries, mean (range): Vmax (systole) 2.24 (0.80-4.24) mm/s; Vmin (diastole) 0.94 (0.32-1.96); mean over the
  cycle Vm 1.49 (0.51-2.83) mm/s; pulsatility index (Vmax-Vmin)/Vm 0.88 (0.57-1.57). The 41 single-file capillaries: Vmax 1.88
  (0.80-3.35), Vmin 0.76 (0.37-1.20), Vm 1.22 (0.58-1.98) mm/s, PI 0.91 (0.63-1.57). Between subjects (Table 3): mean Vmax
  1.77-2.55 mm/s (2.24 +- 0.30, CoV 0.13); erythrocytes per cardiac cycle in single-file capillaries 65.5 +- 14.0 [my conversion at
  64.9 beats/min: about 71 cells/s]. One capillary over 5 cycles (Table 2): Vmax 2.27 +- 0.10, Vmin 1.00 +- 0.05, Vm 1.55 +- 0.04,
  PI 0.79 +- 0.05, 76 +- 2 cells per cycle. Vmax above 4 mm/s in 6 of 92 capillaries; a third-order arteriole reached 10 mm/s
  (Fig. 8). Flow was conserved at a confluence and a bifurcation within 3.4% and 4.1%. Stalls: a temporary arrest of about 0.25 s
  was seen "only once in the 92 capillaries"; a passing leukocyte slowed erythrocytes to 0.39 mm/s (recovering to 0.78 mm/s).
  Cell classes of the 92 capillaries (Section 3.2): 31 / 41 / 11 / 9 of types 1-4 (types 2 and 4 are single file).
- Neriyanuri, Bedggood, Symons, Metha 2023, IOVS 64(10):15 (PMC10353743): 3 healthy subjects (22-23 y), flood-illumination adaptive
  optics, 200-300 frames/s for up to 3.4 s, fields centred 1-2.5 deg from fixation around the FAZ, 72 capillary segments in 13
  fields. Table 1 (mean +- SD, range): lumen diameter 4.33 +- 0.90 um (3.00-7.75); velocity averaged over the cycle 1.18 +- 0.46
  mm/s (0.26-2.30); within-vessel SD 0.33 +- 0.15 mm/s; Vmax 1.87 +- 0.73 (0.61-3.73); Vmin 0.65 +- 0.31 (0.09-1.40) mm/s;
  coefficient of variation in time 0.29 (0.20-0.50); pulsatility contrast (Vmax-Vmin)/(Vmax+Vmin) 0.45 +- 0.10 (0.25-0.72); cardiac
  period 909 +- 86 ms; tube haematocrit 0.41 +- 0.08 (0.24-0.57; n = 59); linear cell density 48.06 +- 14.84 cells/mm (23.66-93.67);
  segment length 230.36 +- 128.48 um (32.73-702.17; n = 46). Within one 1.25 deg field Vmax ranged 0.7-2.7 and Vmin 0.3-1.2 mm/s;
  diameter was "poorly associated with any of the flow variables"; tortuosity unrelated; vessels above about 3.7 mm/s could not be
  measured (aliasing) and were excluded, so the fast tail is censored. [Derived by me: mean velocity x linear density = 1.18 mm/s x
  48 cells/mm = about 57 cells/s.]
- Bedggood & Metha 2019, PLoS One 14:e0218918 (PMC6592569): 3 healthy subjects (23-33 y), flood-illumination adaptive optics at
  200-400 frames/s, 1.25 deg fields 1-7 deg from fixation, capillaries under 10 um; method paper. Printed numbers are few: a
  capillary falling from a systolic peak of about 3 mm/s to about 2 mm/s when a white cell passes (Fig. 5); velocities above
  4.5 mm/s rejected as implausible; stasis with cell accumulation seen in one segment; capillary transit time = segment length /
  velocity and its heterogeneity are plotted for 280 segments in 7 fields (Figs 7-8) without printed values.
- Tam, Tiruveedhula, Roorda 2011, Biomed Opt Express 2:781 (PMC3072121): ONE subject (24 y), AOSLO 60 frames/s, 21 capillary
  segments near the FAZ. Leukocyte speed 1.80 +- 0.22 mm/s (114 traces, 6 "leukocyte-preferred path" segments); plasma-gap speed
  1.30 +- 0.55 mm/s over all 21 segments (1711 traces) and 1.73 +- 0.28 mm/s in the 6 leukocyte-preferred segments; pulsatility
  index 0.54 +- 0.05 (leukocytes) and 0.61 +- 0.14 (plasma gaps). 6 of 21 segments were leukocyte-preferred "thoroughfare" paths, 2
  of 21 were "plasma-gap capillaries" (short anastomoses with steady plasma gaps). Heart rate 55.9 +- 4.3 /min.
- Warner, Gast, Sapoznik, Carmichael-Martins, Burns 2021, IOVS 62(14):29 (PMC8648047): 3 + 5 young healthy subjects, dual-beam
  AOSLO, vessels of the superficial plexus superior to the macula. Capillary velocity (15 capillaries, baseline) 1.70 mm/s (0.93 to
  3.32); no change with flicker (1.72 mm/s). Coefficient of variation of velocity over repeated 2-6 min sessions: arterioles 7%
  (+-2%), capillaries 19% (+-6%), venules 8% (+-2%); two segments of one capillary agree to about 2%.
- Zhong, Song, Chui, Petrig, Burns 2011, IOVS 52:4151 (PMC3175937): 3 healthy subjects, AOSLO line scan (20 kHz). Velocity profiles
  across the lumen: ratio of centreline to mean velocity in veins falls with diameter (Table 2): 1.65 (107 um), 1.60 (101), 1.57
  (96), 1.52 (92), 1.54 (82), 1.49 (75), 1.51 (73), 1.48 (61), 1.49 (59), 1.40 (49), 1.38 (46), 1.36 (32 um); arteries (72 and 82
  um) below 2 at all cardiac phases, bluntest in diastole (bluntness index 1.8-3.4; Table 1). So profiles are blunter than a
  parabola (ratio 2), more so in small vessels; the authors anchor the trend at 1.19 for 8 um capillaries (from a model). Upper
  velocity limit of the method about 100 mm/s.

### N20. More adaptive-optics flow papers - full texts opened through WebFetch (PMC pages)
- Zhong, Petrig, Qi, Burns 2008, Opt Express 16:12746 (PMC2738983): 3 subjects, AOSLO, erythrocyte streaks across a scan line.
  Table 1, one arterial bifurcation: parent 65 um, cycle-averaged velocity 11.53 mm/s, flow 2.30 uL/min; daughters 61 um, 11.68
  mm/s, 2.04 uL/min and 28 um, 8.88 mm/s, 0.33 uL/min (sum of daughters 2.37 uL/min). Arterial waveform shows a dicrotic notch.
  The system could not measure the fastest flow in vessels above 100 um.
- Luo, Gast, Vermeer, Burns 2017, IOVS 58:2685 (PMC6024667): 26 healthy subjects (38.7 +- 13.6 y) and 17 with non-proliferative
  diabetic retinopathy; AOSLO lumen diameters (multiply scattered light) one parent diameter from the bifurcation; parents 20-100
  um, daughters at least 8 um; 274 arterial and 190 venous bifurcations in all. Junction exponent a in D0^a = D1^a + D2^a, least
  squares: HEALTHY large arteries (parent 50-100 um) 2.59 (abstract; the Discussion says 2.7 and 2.74), large veins 1.95 (2.1 in
  the Discussion), small veins 1.7, small arterioles "an even smaller exponent" than large ones (no number in the text); Murray's
  3 "fell outside the 95% CL for all of the control groups". Bifurcation angle (sum of both daughter angles) in controls: mean 78
  deg, SD 18 deg (342 angles). Diabetic large arteries 3.09.
- Neriyanuri, Bedggood, Symons, Metha 2023, PLoS One 18:e0292962 (PMC10575526): same 3 subjects and 72 segments as the IOVS paper,
  with the network traced (flow direction from adaptive optics; depth from Spectralis OCTA slabs). Table 1: distance along the
  network from the feeding arteriole (first vessel wider than 8 um) to the capillary: mean 447 um, range 178-817 um (N = 31); branch
  order from the arteriole: median 6, range 1-9 (N = 35); junction exponent at capillary junctions: upstream mean 2.13 (0.85-3.60;
  N = 17), downstream 2.19 (0.75-5.84; N = 16). Of 70 classified vessels 41 (58.6%) were "terminal" capillaries (between two
  capillaries), 4 arteriolar, 3 venular, 22 unclassified. Correlations: diastolic velocity rises with distance from the arteriole
  (r = 0.46) and pulsatility falls (r = -0.43); neither depth nor branch order correlates with velocity. Vessel depth 130-220 um
  above the first photoreceptor band; 67% of 52 segments at 125-175 um and 33% at 175-225 um.
- Bedggood, Ding, Metha 2024, Biomed Opt Express 15:558 (PMC10890884): 3 healthy adults (23-36 y), flood adaptive optics 300-400
  frames/s, 1.1-2.2 deg from the foveal centre; 121 capillary segments with single-file flow, 17,842 red cells. Table 1: lumen
  diameter 5.04 um (3.30-7.00); centre-to-centre spacing of successive red cells 20.42 um (SD 7.18; 95% range 10.10-38.80 um) [so
  about 49 cells per mm, the same as the 48 cells/mm of Neriyanuri 2023]; cell volume 99.2 fL.
- Duan, Bedggood, Bui, Metha 2016, PLoS One 11:e0162621 (PMC5019460): 3 healthy males; 580-750 um from the foveal centre; 67
  segments (22 precapillary arterioles, 32 capillaries, 13 postcapillary venules); capillaries (below 8 um) 5.3 +- 1.5 um.
- Ebrahimi, Bedggood, Ding, Metha, Bagchi 2024, IOVS 65(13):37 (PMC11580294): a COMPUTATIONAL cell-resolved model of three
  superficial parafoveal networks (about 500 x 500 um) traced from adaptive-optics images - model output, not measurement: inlet
  haematocrit 30%, mean capillary haematocrit about 0.22 (0.14-0.31); ratio of whole-blood to red-cell velocity 0.65-0.85 for
  5.5-18 um vessels; cell-free layer 0.8-1.8 um; wall shear stress 10-80 dyn/cm2; terminal capillary lumen 5.5-6.5 um; velocity and
  haematocrit fluctuate on time scales under about 100 ms.

### N21. Flow in the large vessels and total retinal blood flow
- Riva, Grunwald, Sinclair, Petrig 1985, IOVS 26:1124 (PMID 4019103) - ABSTRACT: normal human eyes, bidirectional laser Doppler
  velocimetry (centreline velocity -> mean velocity) and diameters from monochromatic fundus photographs; arteries 39-134 um, veins
  64-177 um. "Volumetric flow rate varied with D at a power of 2.76 +- 0.16 for arteries and 2.84 +- 0.12 for veins". Total flow
  (12 eyes): arterial 33 +- 9.6 uL/min, venous 34 +- 6.3 uL/min. Temporal flow greater than nasal; no superior/inferior difference.
- Garhofer, Werkmeister, Dragostinoff, Schmetterer 2012, IOVS 53:698 (PMID 22247463) - ABSTRACT: 64 healthy volunteers, laser
  Doppler velocimetry + dynamic vessel analyzer, all vessels above 60 um entering the disc. Total retinal blood flow 44.0 +- 13.3
  uL/min; highest in the inferotemporal quadrant, then superotemporal, inferonasal, superonasal; "retinal blood velocities were
  linearly correlated to vessel diameters"; venules 42.1 +- 13.0 vs arterioles 43.3 +- 12.1 uL/min in 10 subjects.
- Doblhoff-Dier, Schmetterer, Vilser, Garhofer, Groschl, Leitgeb, Werkmeister 2014, Biomed Opt Express 5:630 (PMC3920891) - full
  text through WebFetch: 4 healthy subjects (20-30 y), dual-beam Doppler FD-OCT, vessels 30 um and up within 1-2 disc diameters of
  the disc. Total flow arterial 35.7 +- 4.1, venous 36.0 +- 4.5 uL/min; temporal 23.2 +- 2.4 (arterial) / 24.9 +- 6.2 (venous),
  nasal 15.2 +- 3.3 / 11.1 +- 2.9 uL/min (Table 2). Log-log slope of flow on diameter above 65 um: veins "close to 3", arteries
  3.7. Velocity is linear in diameter above about 60 um and departs from the line below; a 60 um vessel carries "approximately
  1 uL/min".
- Werkmeister et al. 2015, Sci Rep 5:15763 (PMC4621499) - ABSTRACT: 8 healthy subjects, dual-beam Doppler OCT: total retinal blood
  flow 44.3 +- 9.0 uL/min (18.7 +- 4.2 breathing 100% oxygen); oxygen extraction 2.33 +- 0.51 uL O2/min.
- Joseph, Guevara-Torres, Schallek 2019, eLife 8:e45077 (PMC6516827) - through WebFetch [ANIMAL: mouse, anaesthetised]: 123
  vessels of 3.2-45.8 um; mean velocity 0.5-23.1 mm/s; flow 0.0002-1.55 uL/min; flow ~ D^2.56 in arterioles (R2 0.86) and D^2.49 in
  venules (R2 0.96); primary arterioles 25.9 +- 4.6 um, 15.0 +- 4.0 mm/s, 0.52 uL/min; primary venules 30.6 +- 8.4 um, 11.4 +- 3.0
  mm/s; pulsatility index 0.67 (25 um arteriole) and 0.18 (33.5 um venule); blunted profile (bluntness index 1.51 vs 2 for a
  parabola) in a 25 um arteriole.
- Kornfield & Newman 2014, J Neurosci 34:11504 (PMC4138352) - through WebFetch [ANIMAL: rat, anaesthetised]: red-cell flux in
  capillaries at baseline: superficial 61.0 +- 5.3, intermediate 42.2 +- 3.2, deep 39.4 +- 3.2 cells/s (n = 32, 18, 12; "did not
  differ"); capillary diameter 5.5 +- 0.1 / 4.8 +- 0.1 / 5.4 +- 0.2 um; capillary length density 1.74 +- 0.10 / 1.56 +- 0.13 /
  2.85 +- 0.18 um per 100 um2; arterioles of order 1 / 2 / 3: 28.1 / 10.5 / 7.6 um; venules 39.7 um. Their estimate: "70% of the
  blood entering the retina initially flows through the superficial capillaries and then through the intermediate and deep layer
  capillaries". Flicker raises flux most in the intermediate layer (+25.7% vs +0.8% superficial, +11.3% deep).

### N22. Pressures, viscosity law, phase separation
- Glucksberg & Dunn 1993, Microvasc Res 45:158 (PMID 8361399) - ABSTRACT [ANIMAL: cat, servo-null micropuncture]: "Of the total
  vascular pressure drop 32% was in the segment proximal to the large retinal arteries when intraocular pressure was set at 10 mm
  Hg and decreased to 27% when intraocular pressure was increased to 20 mm Hg. The pressure in the retinal veins was substantially
  (> 7 mm Hg) greater than intraocular pressure ... There was negligible pressure drop within venous segment". No absolute
  arteriolar or capillary pressures in the abstract.
- Attariwala, Giebs, Glucksberg 1994, IOVS 35:1019 (PMID 8125712) - ABSTRACT [ANIMAL: cat]: pressures in large (80-120 um) vessels
  near the disc; retinal vein pressure "is always greater than intraocular pressure"; artery pressure depends on IOP and systemic
  pressure (empirical equations in the paper, not in the abstract).
- Arciero, Harris, Siesky, Amireskandari, Gershuny, Pickrell, Guidoboni 2013, IOVS 54:5584 (PMC3747715) - through WebFetch; a MODEL
  (not a measurement) of the human retinal circulation in five compartments. Assumed: pressure leaving the central retinal artery
  40 mmHg (a calculation; Takahashi et al. used 38.9 mmHg), outlet = IOP = 15 mmHg. Table 2, control state, large arterioles /
  small arterioles / capillaries / small venules / large venules: number 4 / 40 / 187,890 / 40 / 4; diameter 105.0 / 47.2 / 6.0 /
  68.5 / 154.9 um; length 0.73 / 0.52 / 0.067 / 0.52 / 0.73 cm; viscosity 2.28 / 2.06 / 10.01 / 2.09 / 2.44 cP; velocity 1.72 /
  0.86 / 0.011 / 0.41 / 0.79 cm/s; pressure drop 6.25 / 10 / 5.04 / 2.30 / 1.41 mmHg; wall shear stress 30 / 30 / 15 / 10 / 10
  dyn/cm2. NOTE: their capillary velocity (0.11 mm/s) is ten times below what adaptive optics measures (1.2-1.5 mm/s), because all
  capillaries are put in parallel. They quote Riva's fits as Q_A = 2e-5 * D^2.76 and Q_V = 8.25e-6 * D^2.84 (uL/min, D in um;
  SECONDARY) [my check: 6.6 uL/min and 14 mm/s mean for a 100 um artery; 12.5 uL/min and 11.8 mm/s for a 150 um vein].
- Secomb & Pries 2013, C R Physique 14:470-478 (open PDF, page 472 read as an image and as text). Relative apparent viscosity
  (apparent viscosity / plasma viscosity; D in um; H_D = discharge haematocrit; plasma "about 1 cP"):
  IN VITRO (glass tubes; Eqs 3-5):  mu_rel = 1 + (mu_045 - 1) * [(1 - H_D)^C - 1] / [(1 - 0.45)^C - 1];
     mu_045 = 220 exp(-1.3 D) + 3.2 - 2.44 exp(-0.06 D^0.645);
     C = (0.8 + exp(-0.075 D)) * (-1 + 1/(1 + 1e-11 D^12)) + 1/(1 + 1e-11 D^12).
  IN VIVO (Pries et al. 1994, rat mesentery networks; Eqs 6-7):
     mu_rel = [1 + (mu*_045 - 1) * ((1 - H_D)^C - 1)/((1 - 0.45)^C - 1) * (D/(D - 1.1))^2] * (D/(D - 1.1))^2;
     mu*_045 = 6 exp(-0.085 D) + 3.2 - 2.44 exp(-0.06 D^0.645); C as in Eq. 5.
  In vitro the minimum is near 7 um and the critical minimum diameter about 2.7 um; in vivo viscosity falls with diameter down to
  about 40 um and rises below, so that 5-20 um vessels are far more resistive than glass tubes; network pressure drop "higher by a
  factor of almost 3" with the in vivo law. Cause: an endothelial surface layer about 1 um thick. [ANIMAL-derived law: rat.]
- Pries, Secomb, Gessner, Sperandio, Gross, Gaehtgens 1994, Circ Res 75:904 (PMID 7923637) - ABSTRACT: the in vivo law comes from
  up to 913 segments of rat mesentery networks; "flow resistance in 10-um microvessels at normal hematocrit is found to exceed
  that of a corresponding glass tube by a factor of approximately 4". Pries & Secomb 2005, Am J Physiol 289:H2657 (PMID 16040719) -
  ABSTRACT: surface layer "approximately 0.8-1 um for 10- to 40-um-diameter vessels", thinner in smaller vessels.
- Rasmussen, Secomb, Pries 2018, Microcirculation 25:e12445 (PMC6024080) - through WebFetch. Phase separation of red cells at a
  diverging bifurcation (Eqs 1-4): FQE = 0 if FQB < X0; FQE = 1 if FQB > 1 - X0; otherwise
  logit(FQE) = A + B * logit((FQB - X0)/(1 - 2 X0)), with A = -13.29 * [(Da^2/Db^2 - 1)/(Da^2/Db^2 + 1)] * (1 - H_D)/D_F,
  B = 1 + 6.98 * (1 - H_D)/D_F, X0 = 0.964 * (1 - H_D)/D_F (D_F parent diameter in um, Da and Db the daughters, H_D the discharge
  haematocrit of the parent; FQB and FQE the fractions of blood flow and of red-cell flow entering daughter a). The Fahraeus
  formula (tube vs discharge haematocrit) is not printed on that page.

### N23. Depth of the large vessels; arteriovenous crossings
- Tomita, Goto, Ueno, Yamaguchi, Takeuchi, Akahori, Kaneko, Iwase 2023, IOVS 64(14):22 (PMC10664725) - through WebFetch. Spectralis
  OCT B-scans (15 x 5 deg, 50 averages) of crossings within three disc diameters of the disc; healthy groups: 31 young eyes (20-40
  y) and 54 control eyes. Table 2: young eyes 51 arterial and 11 venous overcrossings; control eyes 89 arterial and 19 venous [my
  tally: artery on top (toward the vitreous) in 140 of 170 healthy crossings = 82.4%, vein on top in 17.6%]. Narrowing of the
  venous lumen at the crossing, (mean of diameters before and after - diameter at the crossing) / that mean: young 16.0 +- 7.94%
  under an artery and 13.1 +- 5.52% over an artery; controls 22.0 +- 8.81% and 21.1 +- 10.2%. The vein "remained circular in all
  crossings" (narrowed, not flattened).
- Kumagai, Tsujikawa, Muraoka, et al. 2014, IOVS 55:1867 (PMID 24576872) - ABSTRACT: 150 consecutive eyes without ocular disease
  (middle-aged and older), one randomly chosen crossing per eye, thin OCT sections: "the veins abruptly changed their directions
  to pass the artery and frequently displayed focal luminal narrowing with no compression or flattening"; "veins narrowed by
  21.0% +- 12.9% at the crossings"; narrowing correlates with the diameter of the crossing artery (r = 0.419).
- Muraoka, Tsujikawa, Murakami, et al. 2013, Ophthalmology 120:91 (PMID 22980743) - ABSTRACT (25 eyes WITH branch vein occlusion;
  qualitative only): normal vessels in OCT cross-section are "oval configurations with 4 distinctive hyperreflectivities in a
  line" (two walls + hourglass-shaped flow signal); with arterial overcrossing "the retinal vein seemed to run deep under the
  artery"; with venous overcrossing the vein is squeezed "between the internal limiting membrane and the arterial wall".
- Hood, Fortune, Arthur, Xing, Salant, Ritch, Liebmann 2008, J Glaucoma 17:519 (PMC2987575) - through WebFetch: Stratus OCT, 3.4 mm
  circle, 16 controls. Arteries and veins "travel in the RNFL and contribute to its thickness"; signals of the main vessels at the
  circle are "about 100 to 150 um" high; rough share of the peripapillary RNFL thickness that is vessel: 13% (assuming 8 vessels
  of 150 um and a mean RNFL of 100 um). Angular position on the circle (0 deg = temporal, 90 = superior): superotemporal vein
  79.8 +- 12.6 deg, artery 82.0 +- 12.6 deg; inferotemporal vein 271.9 +- 11.1 deg, artery 281.9 +- 7.0 deg; the RNFL peaks sit on
  them (inferior peak 280.9 deg).
- Liu, Kurokawa, Zhang, Lee, Miller 2017, PNAS 114:12803 (PMC5715765) - through WebFetch: adaptive-optics OCT (2.4 x 2.4 x 4.7 um),
  4 healthy subjects; Fig. 2 legend: an arteriole/venule in the nerve fibre layer whose calibre "is sufficiently large that it
  extends into the GCL"; NFL 50 um thick at 8-9.5 deg nasal; ganglion cell layer 4-5 somas thick at 3-4.5 deg.
- Adejumo, Kim, Le, Son, Ma, Yao 2022 (arXiv 2112.07775; Biomed Opt Express, DOI 10.1364/BOE.450913) - ABSTRACT: in OCT B-scans
  arteries show hyper-reflective walls on both the vitreous and the choroid side, veins only on the vitreous side; vein lumen
  reflectivity depends on size.
- Ouyang et al. 2014, BMC Ophthalmol 14:66 (PMC4037719) - through WebFetch: same wall-reflectivity sign on a 3.4-4.0 mm circle
  scan; no depth data.
- NOT FOUND in any opened source: a measurement of how far the large vessels bulge toward the vitreous, or of the depth of the
  lumen centre against vessel diameter. What the opened sources fix: (i) arteries and veins lie in the superficial complex -
  "always found at the level of the SVP", "infrequently" reaching the ICP level, never the DCP (An 2020, parafovea); (ii) they
  "touch the ganglion cell layer" in the position of the superficial capillaries (Iwasaki & Inomata 1986); (iii) the largest arcade
  vessels "interweave between the NFL and GCL" (Campbell 2017); (iv) arterioles lie anterior to neighbouring venules (Nesper &
  Fawzi 2018, all 20 eyes); (v) near the disc a 150 um vessel is thicker than the mean RNFL (100 um), so it must either bulge
  inward or reach below the RNFL (my inference from Hood 2008).

### N24. Special regions: edge of the avascular zone, disc margin, periphery; in vivo connectivity counts
- Chui, VanNasdale, Elsner, Burns 2014, IOVS 55:6870 (PMC4214206) - through WebFetch: 32 healthy subjects (22-61 y), AOSLO
  motion-contrast capillary maps + Spectralis OCT. FAZ area 0.32 +- 0.16 mm2 (0.02-0.63); effective diameter 614 +- 184 um
  (horizontal 607 +- 217, vertical 574 +- 155 um). THICKNESS OF THE INNER RETINA (ILM to the OPL/ONL border) AT THE MARGIN OF THE
  FAZ: 68 +- 9 um on horizontal scans and 66 +- 9 um on vertical scans (Table), not correlated with the size of the FAZ (r = 0.26,
  P = 0.16); ONL at the margin 103 +- 13 um; central foveal thickness 214 +- 26 um. The FAZ border "consists of a single layer of
  interconnected capillaries"; retinal capillaries are "needed to sustain an [inner retina] thickness greater than 60 um"; with
  the capillaries in the middle of the inner retina the diffusion distance is about 30 um. "as the retina thickens outside the
  central fovea, more layers of capillaries are needed" (no distance given).
- Yu PK, Balaratnasingam, Xu, Morgan, Mammo, Han, Mackenzie, Merkur, Kirker, Albiani, Sarunic, Yu DY 2015, PLoS One 10:e0135151
  (PMC4529151) - through WebFetch: radial peripapillary capillaries within 1 mm of the disc edge, speckle-variance OCT in 16 healthy
  eyes (28-60 y) and confocal histology in 9 donor retinas (15-75 y), six sectors. "Both techniques showed intercapillary distance
  in the range of 30 to 42 um"; denser (smaller spacing) in the supero- and inferotemporal arcuate sectors; parallel course with
  "only a few anastomoses"; spacing inversely related to RNFL thickness (slope -0.065 um per um). The capillaries lie "within the
  inner aspect of the retinal nerve fibre layer".
- Henkind 1967, Br J Ophthalmol 51:115 (PMC506341): only scanned pages; NOT read.
- Singer, Sagong, van Hemert, Kuehlewein, Bell, Sadda 2016, Ophthalmology 123:1053 (PMID 26896126) - ABSTRACT: 59 eyes of 31 normal
  subjects, ultra-widefield fluorescein angiography (Optos 200Tx) with stereographic correction. Distance from the centre of the
  optic disc to the peripheral edge of the visible vasculature 20.3 +- 1.4 mm; temporal 22.5 +- 0.9, inferior 20.4 +- 1.7,
  superior 19.2 +- 1.5, nasal 17.4 +- 0.9 mm; perfused area 977.0 mm2; shorter in subjects of 60 years and over.
- Cabral, Fradinho, Pereira, Ramakrishnan, Bacci, An, Tenreiro, Seabra, Balaratnasingam, Freund 2022, Transl Vis Sci Technol 11(6):2
  (PMC9172017) - through WebFetch (and abstract): 8 healthy eyes (28 +- 4 y), High-Res OCT on the Spectralis platform (3 um axial
  resolution; 256 B-scans 6 um apart; 10 x 5 deg perifoveal patterns), 3-D tracing in Imaris of five volumes per eye; classes:
  artery > 15 um, vein > 20 um, capillary < 8 um. 422 inflow and 459 outflow connections; "9 +- 3 inflow and 10 +- 3 outflow
  pathways per square millimeter". INFLOW: 78% of the arterioles that leave an artery supply the SVC and 22% go to the ICP; "The
  sole source of DCP inflow was ICP small-diameter vessels". OUTFLOW: through superficial draining venules 74-75% (subtypes 34%,
  30%, 13%); through venules of the deep complex (DCP venule joined by ICP venules, reaching the vein independently of superficial
  venules) 21%; ICP venule alone 3%; DCP venule alone 1%. 80% of ICP venules were formed by two capillaries. 146 inter-plexus
  connecting vessels in the deep complex, apparent diameter 20.5 +- 2.5 um (OCT, blur included). DCP draining venules "typically
  receive ICP draining venules prior to reaching" their vein and are angled toward it. Model: "a parallel circuit in the SVC and
  ICP and an in-series circuit through the DCP". This agrees with the histology of An 2020 (79% / 21%; 11 pathways per mm2).

### N25. Edge of the avascular zone in depth; periphery in histology; transit times; pulse; OCTA speed range
- Wang, Kocaoglu, Cense, Bruestle, Jonnal, Gao, Miller 2011, IOVS 52:6292 (PMC3175997) - through WebFetch: ultrahigh-resolution
  adaptive-optics OCT (about 3 x 3 x 3 um), 7 subjects (25-61 y; three chosen for having NO avascular zone), 3 x 3 deg volumes on
  the fovea, depth range of capillaries along eight radial lines out to 1.25 deg. Subjects WITH a FAZ (Fig. 6a): no capillaries out
  to about 1 deg; at 1.25 deg the capillaries occupy a depth range of 24-37 um (three subjects). Subjects WITHOUT a FAZ (Fig. 6b):
  depth range 10-26 um at the foveal centre and 49-56 um at 1.25 deg. "At the FAZ rim, only the inner nuclear layer beds exist and
  form effectively one layer"; a "30- to 40-um thickness jump at roughly 1.25 deg" is put down to the onset of the ganglion-cell-
  layer capillaries. FAZ diameter 2.09 +- 0.55 deg (1.4-2.9) by AO-OCT, 2.16 +- 0.60 deg entoptically. Capillary lumen (axial
  width) 5.1 +- 1.4 um, 4.6 um after correction for blur.
- An, Pulford, Morgan, Yu, Balaratnasingam 2021, Transl Vis Sci Technol 10(2):6 (PMC7873504) - through WebFetch; HISTOLOGY (perfusion
  label, confocal, fields about 1.25 mm): 6 control eyes of 5 donors (75.8 +- 10.3 y) besides 8 diabetic eyes. Number of capillary
  plexuses in the controls: parafovea three (SVP, ICP, DCP); 3 mm from the DISC CENTRE: three (four with the radial peripapillary
  plexus in the supero-/inferotemporal and supero-/inferonasal directions); 6 mm from the disc centre: "two capillary plexuses - a
  superficial and a deep plexus", "arteries and veins running within the superficial layer"; 9 mm from the disc centre: "only a
  single capillary plexus", where "arteries and veins were seen to be located at a slightly more superficial plane". Slabs: SVP
  from the ILM to the outer border of the ganglion cell layer; ICP to the middle of the INL; DCP from the middle of the INL to the
  outer border of the OPL. (Control capillary densities in Table 2 - parafovea SVP 41.4, ICP 47.1, DCP 38.8; 3 mm 45.5 / 45.3 /
  26.4; 6 mm 43.1 / 41.2 - units not captured by the fetch; not used.)
- Arend, Remky, Plange, Martin, Harris 2002, Br J Ophthalmol 86:429 (PMID 11914213) - ABSTRACT: retinal arteriovenous passage time
  (first dye in a temporal artery to first dye in the matching vein, scanning laser fluorescein angiography) in 21 healthy subjects
  (51 +- 13 y): 1.70 s (SD 0.39). Sines et al. 2008, Ophthalmic Surg Lasers Imaging 39:203 (PMID 18556940) - ABSTRACT: 8 healthy
  subjects (27.3 +- 4.2 y): 1.417 +- 0.136 s with indocyanine green, 2.539 +- 0.421 s with fluorescein.
- Martin & Roorda 2005, Ophthalmology 112:2219 (PMID 16257054) - ABSTRACT: AOSLO, 6 healthy subjects (25-35 y): leukocyte velocity in
  parafoveal capillaries 1.37 mm/s (0.77-2.10). Martin & Roorda 2009, Exp Eye Res 88:356 (PMID 18708051) - ABSTRACT: 8 subjects,
  1.30 mm/s (SD 0.40); pulsatility 0.45 (+-0.09).
- Bedggood & Metha 2021, Opt Lett 46:4450 (PMID 34525019) - ABSTRACT: pulse wave tracked in 74 capillary segments of 3 subjects:
  pulse wave velocity 6.4 +- 0.5 mm/s (mean +- SEM), range 0.8 to 17.6 mm/s; in 44% of vessels the wave travelled upstream.
  Bedggood & Metha 2014, Opt Lett 39:610 (PMID 24487878) - ABSTRACT: intensity correlation along a capillary is kept over 22 +- 15
  um ("roughly the spacing between red cells") and 154 +- 49 ms ("roughly eight times the temporal period between red cells")
  [so about 19 ms between cells, about 52 cells/s]; contrast of red cells reverses over 14 um of defocus, "well within the typical
  undulations in depth of retinal capillaries". Bedggood, Ding, Metha 2023, Opt Lett 48:1554 (PMID 37221708) - ABSTRACT: 123
  capillaries, lumen 3.2-8.4 um.
- Tokayer, Jia, Dhalla, Huang 2013, Biomed Opt Express 4:1909 (PMC3799655) - through WebFetch; flow PHANTOM with split-spectrum
  amplitude decorrelation: D(v, dt) = 0.24 * dt * v + 0.08 (dt in ms, v in mm/s; Eq. 7) up to a saturation at 85% of the
  asymptote; saturation velocity 7.4 / 3.7 / 2.5 / 1.8 / 1.5 mm/s for dt = 0.056 / 0.112 / 0.168 / 0.224 / 0.280 ms (Table 2); for
  the clinical inter-B-scan time of 2.0 ms "the saturation velocity is 0.2 mm/s (0.3 mm/s at 1050 nm)", so "decorrelation signal
  should be saturated even at the capillary level" (capillary speeds quoted as 0.4-3.0 mm/s); dt under 139 us would be needed to
  keep 3 mm/s in the linear range. Equally sensitive to axial and transverse flow below a 10 deg Doppler angle; +9.9% over 30 deg.

### N26. Scheibe et al. 2014, Exp Eye Res 119:19 - full text read (author's preprint PDF, halirutan.de; text extracted with pdftotext)
- Who/how: 230 healthy subjects (43.7 +- 13.6 y, 21-78; refraction about -0.7 +- 2.1 D), Spectralis volume scans (97 B-scans of 512
  A-scans, about 6 x 6 mm); 432 usable data sets; the ILM-to-RPE thickness surface fitted along 12 radial directions (every 30 deg)
  out to a radius of 2 mm = 5184 fits; root-mean-square error 1.40 um (SD 1.002).
- Model (Eq. 2), r = distance from the centre of the pit in mm, M = thickness above the central thickness in mm:
  M(r; mu, sigma, gamma, alpha) = mu * sigma^2 * r^gamma * exp(-mu r^gamma) + alpha * (1 - exp(-mu r^gamma)).
  M(0) = 0 and M -> alpha far from the centre; the first term makes the rim. Fit bounds 0 < mu <= 4, 0 < sigma < 2, 1 < gamma < 5,
  -1/2 < alpha < 1/2. Rim (maximum) at r_rim = ((alpha + sigma^2) / (mu sigma^2))^(1/gamma) (Eq. 3; it also follows from the printed
  derivative dM/dr = gamma mu r^(gamma-1) exp(-mu r^gamma) [alpha - mu sigma^2 r^gamma + sigma^2]). Inflection points Eq. 6.
- Table 1, mean (SD) over the 5184 fits: mu 1.28 (0.290); sigma 0.471 (0.0649); gamma 1.69 (0.243); alpha 0.0586 (0.0452).
  Central minimum thickness (Spectralis "Center Min") 231 +- 19 um right eyes, 230 +- 19 um left eyes.
- [Derived by me from the mean parameters: r_rim = 0.99 mm (rim-to-rim 1.99 mm); rim height above the centre M(r_rim) = 0.121 mm;
  M = 0.078 mm at 0.5 mm, 0.121 at 1.0, 0.098 at 1.5, 0.072 at 2.0 mm, tending to alpha = 0.059 mm; with the central thickness of
  230 um this gives total thickness 308 / 351 / 328 / 302 um at 0.5 / 1 / 1.5 / 2 mm. The same depth and width as the
  difference-of-Gaussians studies (Dubis 2009: 122 um and 1.97 mm).]

## 6. Sources, with links (records, abstracts and PubMed Central texts retrieved through PubMed; others from the web)

- Adejumo T, Kim TH, Le D, Son T, Ma G, Yao X. 2022. Depth-resolved vascular profile features for artery-vein classification in OCT and OCT angiography of human retina. arXiv:2112.07775 (Biomedical Optics Express, doi 10.1364/BOE.450913). [abstract] https://doi.org/10.1364/BOE.450913
- An D, Pulford R, Morgan WH, Yu DY, Balaratnasingam C. 2021. Associations Between Capillary Diameter, Capillary Density, and Microaneurysms in Diabetic Retinopathy: A High-Resolution Confocal Microscopy Study. Translational Vision Science & Technology 10(2):6. [full text] https://doi.org/10.1167/tvst.10.2.6
- An D, Yu P, Freund KB, Yu DY, Balaratnasingam C. 2020. Three-Dimensional Characterization of the Normal Human Parafoveal Microvasculature Using Structural Criteria and High-Resolution Confocal Microscopy. Investigative Ophthalmology & Visual Science 61(10):3. [full text] https://doi.org/10.1167/iovs.61.10.3
- Arciero J, Harris A, Siesky B, Amireskandari A, Gershuny V, Pickrell A, Guidoboni G. 2013. Theoretical analysis of vascular regulatory mechanisms contributing to retinal blood flow autoregulation. Investigative Ophthalmology & Visual Science 54(8):5584-5593. [full text] https://doi.org/10.1167/iovs.12-11543
- Arend O, Remky A, Plange N, Martin BJ, Harris A. 2002. Capillary density and retinal diameter measurements and their impact on altered retinal circulation in glaucoma: a digital fluorescein angiographic study. British Journal of Ophthalmology 86(4):429-433. [abstract] https://doi.org/10.1136/bjo.86.4.429
- Attariwala R, Giebs CP, Glucksberg MR. 1994. The influence of elevated intraocular pressure on vascular pressures in the cat retina. Investigative Ophthalmology & Visual Science 35(3):1019-1025. [abstract] https://pubmed.ncbi.nlm.nih.gov/8125712/
- Bagci AM, Shahidi M, Ansari R, Blair M, Blair NP, Zelkha R. 2008. Thickness profiles of retinal layers by optical coherence tomography image segmentation. American Journal of Ophthalmology 146(5):679-687. [full text] https://doi.org/10.1016/j.ajo.2008.06.010
- Bedggood P, Ding Y, Metha A. 2023. Measuring red blood cell shape in the human retina. Optics Letters 48(7):1554-1557. [abstract] https://doi.org/10.1364/OL.483062
- Bedggood P, Ding Y, Metha A. 2024. Changes to the shape, orientation and packing of red cells as a function of retinal capillary size. Biomedical Optics Express 15(2):558-578. [full text] https://doi.org/10.1364/BOE.511093
- Bedggood P, Metha A. 2014. Analysis of contrast and motion signals generated by human blood constituents in capillary flow. Optics Letters 39(3):610-613. [abstract] https://doi.org/10.1364/OL.39.000610
- Bedggood P, Metha A. 2019. Mapping flow velocity in the human retinal capillary network with pixel intensity cross correlation. PLoS One 14(6):e0218918. [full text] https://doi.org/10.1371/journal.pone.0218918
- Bedggood P, Metha A. 2021. Direct measurement of pulse wave propagation in capillaries of the human retina. Optics Letters 46(18):4450-4453. [abstract] https://doi.org/10.1364/OL.434454
- Bonnin S, Mane V, Couturier A, Julien M, Paques M, Tadayoni R, Gaudric A. 2015. New insight into the macular deep vascular plexus imaged by optical coherence tomography angiography. Retina 35(11):2347-2352. [abstract] https://doi.org/10.1097/IAE.0000000000000839
- Cabral D, Fradinho AC, Pereira T, Ramakrishnan MS, Bacci T, An D, Tenreiro S, Seabra MC, Balaratnasingam C, Freund KB. 2022. Macular Vascular Imaging and Connectivity Analysis Using High-Resolution Optical Coherence Tomography. Translational Vision Science & Technology 11(6):2. [full text] https://doi.org/10.1167/tvst.11.6.2
- Cabral D, Pereira T, Ledesma-Gil G, Rodrigues C, Coscas F, Sarraf D, Freund KB. 2020. Volume Rendering of Dense B-Scan Optical Coherence Tomography Angiography to Evaluate the Connectivity of Macular Blood Flow. Investigative Ophthalmology & Visual Science 61(6):44. [full text] https://doi.org/10.1167/iovs.61.6.44
- Campbell JP, Zhang M, Hwang TS, Bailey ST, Wilson DJ, Jia Y, Huang D. 2017. Detailed Vascular Anatomy of the Human Retina by Projection-Resolved Optical Coherence Tomography Angiography. Scientific Reports 7:42201. [full text] https://doi.org/10.1038/srep42201
- Chan G, Balaratnasingam C, Yu PK, Morgan WH, McAllister IL, Cringle SJ, Yu DY. 2012. Quantitative morphometry of perifoveal capillary networks in the human retina. Investigative Ophthalmology & Visual Science 53(9):5502-5514. [abstract] https://doi.org/10.1167/iovs.12-10265
- Chandrasekera E, An D, McAllister IL, Yu DY, Balaratnasingam C. 2018. Three-Dimensional Microscopy Demonstrates Series and Parallel Organization of Human Peripapillary Capillary Plexuses. Investigative Ophthalmology & Visual Science 59(11):4327-4344. [abstract] https://doi.org/10.1167/iovs.18-24105
- Chui TYP, VanNasdale DA, Elsner AE, Burns SA. 2014. The association between the foveal avascular zone and retinal thickness. Investigative Ophthalmology & Visual Science 55(10):6870-6877. [full text] https://doi.org/10.1167/iovs.14-15446
- Chui TYP, Zhong Z, Song H, Burns SA. 2012. Foveal avascular zone and its relationship to foveal pit shape. Optometry and Vision Science 89(5):602-610. [full text] https://doi.org/10.1097/OPX.0b013e3182504227
- Cohen MJ, Kaliner E, Frenkel S, Kogan M, Miron H, Blumenthal EZ. 2008. Morphometric analysis of human peripapillary retinal nerve fiber layer thickness. Investigative Ophthalmology & Visual Science 49(3):941-944. [abstract] https://doi.org/10.1167/iovs.07-0621
- Curcio CA, Messinger JD, Sloan KR, Mitra A, McGwin G, Spaide RF. 2011. Human chorioretinal layer thicknesses measured in macula-wide, high-resolution histologic sections. Investigative Ophthalmology & Visual Science 52(7):3943-3954. [full text] https://doi.org/10.1167/iovs.10-6377
- Demirkaya N, van Dijk HW, van Schuppen SM, Abramoff MD, Garvin MK, Sonka M, Schlingemann RO, Verbraak FD. 2013. Effect of age on individual retinal layer thickness in normal eyes as measured with spectral-domain optical coherence tomography. Investigative Ophthalmology & Visual Science 54(7):4934-4940. [full text] https://doi.org/10.1167/iovs.13-11913
- Doblhoff-Dier V, Schmetterer L, Vilser W, Garhofer G, Groschl M, Leitgeb RA, Werkmeister RM. 2014. Measurement of the total retinal blood flow using dual beam Fourier-domain Doppler optical coherence tomography with orthogonal detection planes. Biomedical Optics Express 5(2):630-642. [full text] https://doi.org/10.1364/BOE.5.000630
- Duan A, Bedggood PA, Bui BV, Metha AB. 2016. Evidence of Flicker-Induced Functional Hyperaemia in the Smallest Vessels of the Human Retinal Blood Supply. PLoS One 11(9):e0162621. [full text] https://doi.org/10.1371/journal.pone.0162621
- Dubis AM, Hansen BR, Cooper RF, Beringer J, Dubra A, Carroll J. 2012. Relationship between the foveal avascular zone and foveal pit morphology. Investigative Ophthalmology & Visual Science 53(3):1628-1636. [full text] https://doi.org/10.1167/iovs.11-8488
- Dubis AM, McAllister JT, Carroll J. 2009. Reconstructing foveal pit morphology from optical coherence tomography imaging. British Journal of Ophthalmology 93(9):1223-1227. [full text] https://doi.org/10.1136/bjo.2008.150110
- Ebrahimi S, Bedggood P, Ding Y, Metha A, Bagchi P. 2024. A High-Fidelity Computational Model for Predicting Blood Cell Trafficking and 3D Capillary Hemodynamics in Retinal Microvascular Networks. Investigative Ophthalmology & Visual Science 65(13):37. [full text] https://doi.org/10.1167/iovs.65.13.37
- Fouquet S, Vacca O, Sennlaub F, Paques M. 2017. The 3D Retinal Capillary Circulation in Pigs Reveals a Predominant Serial Organization. Investigative Ophthalmology & Visual Science 58(13):5754-5763. [abstract] https://doi.org/10.1167/iovs.17-22097
- Freund KB, Sarraf D, Leong BCS, Garrity ST, Vupparaboina KK, Dansingani KK. 2018. Association of Optical Coherence Tomography Angiography of Collaterals in Retinal Vein Occlusion With Major Venous Outflow Through the Deep Vascular Complex. JAMA Ophthalmology 136(11):1262-1270. [abstract] https://doi.org/10.1001/jamaophthalmol.2018.3586
- Gabriele ML, Ishikawa H, Wollstein G, Bilonick RA, Kagemann L, Wojtkowski M, Srinivasan VJ, Fujimoto JG, Duker JS, Schuman JS. 2007. Peripapillary nerve fiber layer thickness profile determined with high speed, ultrahigh resolution optical coherence tomography high-density scanning. Investigative Ophthalmology & Visual Science 48(7):3154-3160. [full text] https://doi.org/10.1167/iovs.06-1416
- Garhofer G, Werkmeister R, Dragostinoff N, Schmetterer L. 2012. Retinal blood flow in healthy young subjects. Investigative Ophthalmology & Visual Science 53(2):698-703. [abstract] https://doi.org/10.1167/iovs.11-8624
- Garrity ST, Iafe NA, Phasukkijwatana N, Chen X, Sarraf D. 2017. Quantitative Analysis of Three Distinct Retinal Capillary Plexuses in Healthy Eyes Using Optical Coherence Tomography Angiography. Investigative Ophthalmology & Visual Science 58(12):5548-5555. [abstract] https://doi.org/10.1167/iovs.17-22036
- Glucksberg MR, Dunn R. 1993. Direct measurement of retinal microvascular pressures in the live, anesthetized cat. Microvascular Research 45(2):158-165. [abstract] https://doi.org/10.1006/mvre.1993.1015
- Gu B, Wang X, Twa MD, Tam J, Girkin CA, Zhang Y. 2018. Noninvasive in vivo characterization of erythrocyte motion in human retinal capillaries using high-speed adaptive optics near-confocal imaging. Biomedical Optics Express 9(8):3653-3677. [full text] https://doi.org/10.1364/BOE.9.003653
- Hirano T, Chanwimol K, Weichsel J, Tepelus T, Sadda S. 2018. Distinct Retinal Capillary Plexuses in Normal Eyes as Observed in Optical Coherence Tomography Angiography Axial Profile Analysis. Scientific Reports 8:9380. [full text] https://doi.org/10.1038/s41598-018-27536-5
- Hood DC, Fortune B, Arthur SN, Xing D, Salant JA, Ritch R, Liebmann JM. 2008. Blood vessel contributions to retinal nerve fiber layer thickness profiles measured with optical coherence tomography. Journal of Glaucoma 17(7):519-528. [full text] https://doi.org/10.1097/IJG.0b013e3181629a02
- Hormel TT, Jia Y, Jian Y, Hwang TS, Bailey ST, Pennesi ME, Wilson DJ, Morrison JC, Huang D. 2021. Plexus-specific retinal vascular anatomy and pathologies as seen by projection-resolved optical coherence tomographic angiography. Progress in Retinal and Eye Research 80:100878. [full text] https://doi.org/10.1016/j.preteyeres.2020.100878
- Invernizzi A, Pellegrini M, Acquistapace A, Benatti E, Erba S, Cozzi M, Cigada M, Viola F, Gillies M, Staurenghi G. 2018. Normative Data for Retinal-Layer Thickness Maps Generated by Spectral-Domain OCT in a White Population. Ophthalmology Retina 2(8):808-815. [abstract] https://doi.org/10.1016/j.oret.2017.12.012
- Iwasaki M, Inomata H. 1986. Relation between superficial capillaries and foveal structures in the human retina. Investigative Ophthalmology & Visual Science 27(12):1698-1705. [abstract] https://pubmed.ncbi.nlm.nih.gov/3793399/
- Jia Y, Simonett JM, Wang J, Hua X, Liu L, Hwang TS, Huang D. 2017. Wide-Field OCT Angiography Investigation of the Relationship Between Radial Peripapillary Capillary Plexus Density and Nerve Fiber Layer Thickness. Investigative Ophthalmology & Visual Science 58(12):5188-5194. [full text] https://doi.org/10.1167/iovs.17-22593
- Joseph A, Guevara-Torres A, Schallek J. 2019. Imaging single-cell blood flow in the smallest to largest vessels in the living retina. eLife 8:e45077. [full text] https://doi.org/10.7554/eLife.45077
- Kornfield TE, Newman EA. 2014. Regulation of blood flow in the retinal trilaminar vascular network. Journal of Neuroscience 34(34):11504-11513. [full text] https://doi.org/10.1523/JNEUROSCI.1971-14.2014
- Kumagai K, Tsujikawa A, Muraoka Y, Akagi-Kurashige Y, Murakami T, Miyamoto K, Yamada R, Yoshimura N. 2014. Three-dimensional optical coherence tomography evaluation of vascular changes at arteriovenous crossings. Investigative Ophthalmology & Visual Science 55(3):1867-1875. [abstract] https://doi.org/10.1167/iovs.13-13303
- Lavia C, Mece P, Nassisi M, Bonnin S, Marie-Louise J, Couturier A, Erginay A, Tadayoni R, Gaudric A. 2020. Retinal Capillary Plexus Pattern and Density from Fovea to Periphery Measured in Healthy Eyes with Swept-Source Optical Coherence Tomography Angiography. Scientific Reports 10:1474. [full text] https://doi.org/10.1038/s41598-020-58359-y
- Leahy C, Radhakrishnan H, Weiner G, Goldberg JL, Srinivasan VJ. 2015. Mapping the 3D Connectivity of the Rat Inner Retinal Vascular Network Using OCT Angiography. Investigative Ophthalmology & Visual Science 56(10):5785-5793. [full text] https://doi.org/10.1167/iovs.15-17210
- Liu Z, Kurokawa K, Zhang F, Lee JJ, Miller DT. 2017. Imaging and quantifying ganglion cells and other transparent neurons in the living human retina. Proceedings of the National Academy of Sciences 114(48):12803-12808. [full text] https://doi.org/10.1073/pnas.1711734114
- Luo T, Gast TJ, Vermeer TJ, Burns SA. 2017. Retinal vascular branching in healthy and diabetic subjects. Investigative Ophthalmology & Visual Science 58(5):2685-2694. [full text] https://doi.org/10.1167/iovs.17-21653
- Martin JA, Roorda A. 2005. Direct and noninvasive assessment of parafoveal capillary leukocyte velocity. Ophthalmology 112(12):2219-2224. [abstract] https://doi.org/10.1016/j.ophtha.2005.06.033
- Martin JA, Roorda A. 2009. Pulsatility of parafoveal capillary leukocytes. Experimental Eye Research 88(3):356-360. [abstract] https://doi.org/10.1016/j.exer.2008.07.008
- Muraoka Y, Tsujikawa A, Murakami T, Ogino K, Kumagai K, Miyamoto K, Uji A, Yoshimura N. 2013. Morphologic and functional changes in retinal vessels associated with branch retinal vein occlusion. Ophthalmology 120(1):91-99. [abstract] https://doi.org/10.1016/j.ophtha.2012.06.054
- Muraoka Y, Uji A, Ishikura M, Iida Y, Ooto S, Tsujikawa A. 2018. Segmentation of the Four-Layered Retinal Vasculature Using High-Resolution Optical Coherence Tomography Angiography Reveals the Microcirculation Unit. Investigative Ophthalmology & Visual Science 59(15):5847-5853. [abstract] https://doi.org/10.1167/iovs.18-25301
- Najeeb S, Ganne P, Damagatla M, Chaitanya G, Krishnappa NC. 2022. Mapping the thickness of retinal layers using Spectralis spectral domain optical coherence tomography in Indian eyes. Indian Journal of Ophthalmology 70(8):2990-2997. [full text] https://doi.org/10.4103/ijo.IJO_81_22
- Neriyanuri S, Bedggood P, Symons RCA, Metha A. 2023. Mapping the human parafoveal vascular network to understand flow variability in capillaries. PLoS One 18(10):e0292962. [full text] https://doi.org/10.1371/journal.pone.0292962
- Neriyanuri S, Bedggood P, Symons RCA, Metha AB. 2023. Flow heterogeneity and factors contributing to the variability in retinal capillary blood flow. Investigative Ophthalmology & Visual Science 64(10):15. [full text] https://doi.org/10.1167/iovs.64.10.15
- Nesper PL, Fawzi AA. 2018. Human Parafoveal Capillary Vascular Anatomy and Connectivity Revealed by Optical Coherence Tomography Angiography. Investigative Ophthalmology & Visual Science 59(10):3858-3867. [full text] https://doi.org/10.1167/iovs.18-24710
- Nieves-Moreno M, Martinez-de-la-Casa JM, Cifuentes-Canorea P, Sastre-Ibanez M, Santos-Bueso E, Saenz-Frances F, Morales-Fernandez L, Garcia-Feijoo J. 2017. Normative database for separate inner retinal layers thickness using spectral domain optical coherence tomography in Caucasian population. PLoS One 12(7):e0180450. [full text] https://doi.org/10.1371/journal.pone.0180450
- Ouyang Y, Shao Q, Scharf D, Joussen AM, Heussen FM. 2014. An easy method to differentiate retinal arteries from veins by spectral domain optical coherence tomography: retrospective, observational case series. BMC Ophthalmology 14:66. [full text] https://doi.org/10.1186/1471-2415-14-66
- Paques M, Tadayoni R, Sercombe R, Laurent P, Genevois O, Gaudric A, Vicaut E. 2003. Structural and hemodynamic analysis of the mouse retinal microcirculation. Investigative Ophthalmology & Visual Science 44(11):4960-4967. [abstract] https://doi.org/10.1167/iovs.02-0738
- Pries AR, Secomb TW, Gessner T, Sperandio MB, Gross JF, Gaehtgens P. 1994. Resistance to blood flow in microvessels in vivo. Circulation Research 75(5):904-915. [abstract] https://doi.org/10.1161/01.res.75.5.904
- Pries AR, Secomb TW. 2005. Microvascular blood viscosity in vivo and the endothelial surface layer. American Journal of Physiology - Heart and Circulatory Physiology 289(6):H2657-H2664. [abstract] https://doi.org/10.1152/ajpheart.00297.2005
- Rasmussen PM, Secomb TW, Pries AR. 2018. Modeling the hematocrit distribution in microcirculatory networks: A quantitative evaluation of a phase separation model. Microcirculation 25(3):e12445. [full text] https://doi.org/10.1111/micc.12445
- Riva CE, Grunwald JE, Sinclair SH, Petrig BL. 1985. Blood velocity and volumetric flow rate in human retinal vessels. Investigative Ophthalmology & Visual Science 26(8):1124-1132. [abstract] https://pubmed.ncbi.nlm.nih.gov/4019103/
- Scheibe P, Lazareva A, Braumann UD, Reichenbach A, Wiedemann P, Francke M, Rauscher FG. 2014. Parametric model for the 3D reconstruction of individual fovea shape from OCT data. Experimental Eye Research 119:19-26. [full text] https://doi.org/10.1016/j.exer.2013.11.008
- Secomb TW, Pries AR. 2013. Blood viscosity in microvessels: experiment and theory. Comptes Rendus Physique 14(6):470-478. [full text] https://doi.org/10.1016/j.crhy.2013.04.002
- Sines DT, Kagemann L, Siesky B, Rechtman E, Garzozi HJ, Harris A. 2008. Dye dependent differences in arteriovenous passage times: a comparison of indocyanine green and fluorescein sodium dye analysis. Ophthalmic Surgery, Lasers & Imaging 39(3):203-208. [abstract] https://doi.org/10.3928/15428877-20080501-17
- Singer M, Sagong M, van Hemert J, Kuehlewein L, Bell D, Sadda SR. 2016. Ultra-widefield Imaging of the Peripheral Retinal Vasculature in Normal Subjects. Ophthalmology 123(5):1053-1059. [abstract] https://doi.org/10.1016/j.ophtha.2016.01.022
- Snodderly DM, Weinhaus RS, Choi JC. 1992. Neural-vascular relationships in central retina of macaque monkeys (Macaca fascicularis). Journal of Neuroscience 12(4):1169-1193. [abstract] https://doi.org/10.1523/JNEUROSCI.12-04-01169.1992
- Tam J, Tiruveedhula P, Roorda A. 2011. Characterization of single-file flow through human retinal parafoveal capillaries using an adaptive optics scanning laser ophthalmoscope. Biomedical Optics Express 2(4):781-793. [full text] https://doi.org/10.1364/BOE.2.000781
- Tan PEZ, Yu PK, Balaratnasingam C, Cringle SJ, Morgan WH, McAllister IL, Yu DY. 2012. Quantitative confocal imaging of the retinal microvasculature in the human retina. Investigative Ophthalmology & Visual Science 53(9):5728-5736. [abstract] https://doi.org/10.1167/iovs.12-10017
- Tick S, Rossant F, Ghorbel I, Gaudric A, Sahel JA, Chaumet-Riffaud P, Paques M. 2011. Foveal shape and structure in a normal population. Investigative Ophthalmology & Visual Science 52(8):5105-5110. [abstract] https://doi.org/10.1167/iovs.10-7005
- Tokayer J, Jia Y, Dhalla AH, Huang D. 2013. Blood flow velocity quantification using split-spectrum amplitude-decorrelation angiography with optical coherence tomography. Biomedical Optics Express 4(10):1909-1924. [full text] https://doi.org/10.1364/BOE.4.001909
- Tomita R, Goto K, Ueno Y, Yamaguchi K, Takeuchi J, Akahori T, Kaneko H, Iwase T. 2023. Narrowing Ratio of Retinal Veins at Arteriovenous Crossing in Patients With Branch Retinal Vein Occlusion Versus That in Healthy Individuals. Investigative Ophthalmology & Visual Science 64(14):22. [full text] https://doi.org/10.1167/iovs.64.14.22
- Trinh M, Khou V, Zangerl B, Kalloniatis M, Nivison-Smith L. 2021. Modelling normal age-related changes in individual retinal layers using location-specific OCT analysis. Scientific Reports 11:558. [full text] https://doi.org/10.1038/s41598-020-79424-6
- Wagner-Schuman M, Dubis AM, Nordgren RN, Lei Y, Odell D, Chiao H, Weh E, Fischer W, Sulai Y, Dubra A, Carroll J. 2011. Race- and sex-related differences in retinal thickness and foveal pit morphology. Investigative Ophthalmology & Visual Science 52(1):625-634. [full text] https://doi.org/10.1167/iovs.10-5886
- Wang Q, Kocaoglu OP, Cense B, Bruestle J, Jonnal RS, Gao W, Miller DT. 2011. Imaging retinal capillaries using ultrahigh-resolution optical coherence tomography and adaptive optics. Investigative Ophthalmology & Visual Science 52(9):6292-6299. [full text] https://doi.org/10.1167/iovs.10-6424
- Warner RL, Gast TJ, Sapoznik KA, Carmichael-Martins A, Burns SA. 2021. Measuring temporal and spatial variability of red blood cell velocity in human retinal vessels. Investigative Ophthalmology & Visual Science 62(14):29. [full text] https://doi.org/10.1167/iovs.62.14.29
- Werkmeister RM, Schmidl D, Aschinger G, Doblhoff-Dier V, Palkovits S, Wirth M, Garhofer G, Linsenmeier RA, Leitgeb RA, Schmetterer L. 2015. Retinal oxygen extraction in humans. Scientific Reports 5:15763. [abstract] https://doi.org/10.1038/srep15763
- Xu X, Yannuzzi NA, Fernandez-Avellaneda P, Echegaray JJ, Tran KD, Russell JF, Patel NA, Hussain RM, Sarraf D, Freund KB. 2019. Differentiating Veins From Arteries on Optical Coherence Tomography Angiography by Identifying Deep Capillary Plexus Vortices. American Journal of Ophthalmology 207:363-372. [abstract] https://doi.org/10.1016/j.ajo.2019.06.009
- Yu PK, Balaratnasingam C, Cringle SJ, McAllister IL, Provis J, Yu DY. 2010. Microstructure and network organization of the microvasculature in the human macula. Investigative Ophthalmology & Visual Science 51(12):6735-6743. [abstract] https://doi.org/10.1167/iovs.10-5415
- Yu PK, Balaratnasingam C, Xu J, Morgan WH, Mammo Z, Han S, Mackenzie P, Merkur A, Kirker A, Albiani D, Sarunic MV, Yu DY. 2015. Label-Free Density Measurements of Radial Peripapillary Capillaries in the Human Retina. PLoS One 10(8):e0135151. [full text] https://doi.org/10.1371/journal.pone.0135151
- Zhong Z, Petrig BL, Qi X, Burns SA. 2008. In vivo measurement of erythrocyte velocity and retinal blood flow using adaptive optics scanning laser ophthalmoscopy. Optics Express 16(17):12746-12756. [full text] https://doi.org/10.1364/oe.16.012746
- Zhong Z, Song H, Chui TYP, Petrig BL, Burns SA. 2011. Noninvasive measurements and analysis of blood velocity profiles in human retinal vessels. Investigative Ophthalmology & Visual Science 52(7):4151-4157. [full text] https://doi.org/10.1167/iovs.10-6940
