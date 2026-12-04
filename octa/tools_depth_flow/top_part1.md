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
