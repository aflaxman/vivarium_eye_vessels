# The capillary plexuses of the human retina: where they are and what they measure

Research notes for the capillary, depth and OCTA work. Written 2026-12-02. Based on articles retrieved from PubMed and PubMed Central
(DOI links in section 6); every number below was copied from a source opened in this session, or computed from such numbers
and then marked "my arithmetic" or "derived".

How to read the labels:

- **FT** full text read here (for some papers only Methods, Results and tables). **FT-w** the body was read through a page-reading tool that returns
  quotations, not by me directly (the publisher does not release the text to the PubMed tool); numbers agree with the abstract where the abstract gives them,
  but treat them as one step less sure. **ABS** abstract only. **SEC** known only through another paper.
- **ANIMAL** marks every value that does not come from a human eye.
- "Device density" means a property of one instrument's image after its blur and thresholding (per cent of pixels, or skeleton length per area). It is kept
  apart from anatomy (lumen diameter, vessel length per tissue area, projected area fraction in histology, loop area, spacing).
- Raw notes per source, with more detail than here: `plexuses.notes.md` in the same folder. Sources: `plexuses.sources.json` (61). Searches:
  `plexuses.searches.json` (29).
- Distances in degrees are converted with 0.291 mm per degree (the scale Dubis 2012 uses for a 24 mm eye) where I give millimetres in brackets.

What could not be opened: the publisher site of Investigative Ophthalmology & Visual Science refuses automated reading, so its papers without a copy in
PubMed Central or a university repository are abstract-only here (Yu 2010, Yu 2018, Chandrasekera 2018, Garrity 2017, Iafe 2016, Coscas 2016, Mase 2016,
Muraoka 2018, Fouquet 2017 and others). Snodderly 1992 (macaque, the classic quantitative study) and Henkind 1967 exist only as scanned pages behind a
download gate: abstract or secondary only.

---

## 1. Answers

### A. Plexuses, their names, layers, and where each exists

**Names in use.** The same four vascular beds carry three sets of names.

| Bed | Campbell 2017 (projection-resolved OCTA) | Nesper and Fawzi 2018, device software | Histology (Tan 2012, Chan 2012) | Layer |
|---|---|---|---|---|
| 1 | RPCP, radial peripapillary capillary plexus | part of "SCP" | NFL network | nerve fibre layer |
| 2 | SVP, superficial vascular plexus | SCP, superficial capillary plexus | RGC (RGCL/sIPL) network | ganglion cell layer and inner IPL; holds the arteries and veins |
| 3 | ICP, intermediate capillary plexus (IVP in Bonnin 2024) | MCP, middle capillary plexus | IPL/superficial INL network | border of IPL and INL |
| 4 | DCP, deep capillary plexus (DVP in Bonnin 2024) | DCP | deep INL/OPL network | border of INL and OPL |

Campbell groups 1+2 as the superficial vascular complex (SVC) and 3+4 as the deep vascular complex (DVC). Older device slabs called "superficial" and "deep"
cut at the IPL/INL border, which splits the ICP between the two slabs unpredictably (Campbell 2017, Discussion, FT). The word "DCP" therefore means bed 4 in
histology and in three-slab OCTA, but beds 3+4 in most two-slab device output (Coscas 2016, Iafe 2016, Heidarzadeh 2024).

**Layers and depths.**

- Histology, human donors, perfusion-labelled, confocal (FT): SVP between ILM and the GCL/IPL border; ICP between IPL and the inner half of the INL; DCP in the
  outer half of the INL and the OPL (An 2020, Methods "Stratification", Fig 2). The deepest network lies at the level of the horizontal cells, the ICP among
  bipolar cell processes (Tan 2012, Results "Capillary Topography").
- Arteries and veins lie in the SVP, sometimes touch the ICP level, never the DCP (An 2020, Balaratnasingam 2018, FT). Arterioles lie more superficially than
  the neighbouring venules (Nesper 2018, OCTA, FT, qualitative).
- Depth of the flow peaks below the ILM, PLEX Elite swept-source OCTA, 10 healthy eyes, temporal meridian (Lavia 2020, Fig 5 and 6, FT): at 1 mm from the foveal
  centre the SVP peak is at 67 um, the ICP 48 um deeper, the DCP a further 42 um; at 2 to 4 mm the ICP peak is at 109 to 91 um and the DCP peak at 157 to 121 um;
  SVP to DCP about 100 um at 1 mm, 70 um at 5 mm, about 50 um between 8 and 11 mm; ICP to DCP 30 um at 6 mm, 24 um at 7 mm, 18 um at 8 mm.
- Spectralis full-spectrum OCTA, 22 healthy eyes (Hirano 2018, FT): ICP and DCP are sharp peaks at the inner and the outer border of the INL in every region
  examined; still about 25 um apart at 22.5 degrees temporal (about 6.5 mm).
- Near the edge of the FAZ, adaptive optics with OCTA depth, 3 subjects (Neriyanuri 2023b, FT): capillary depths are bimodal, about 150 um and about 200 um above
  the inner/outer segment line (range 130 to 220 um).
- Thickness of the whole capillary bed near the FAZ, adaptive optics OCT (Wang 2011, FT-w): zero out to about 1 degree, 24 to 37 um at 1.25 degrees, growing
  with eccentricity.
- RPC bed, ANIMAL (macaque, Scoles 2009, FT): 104 to 140 um thick near the disc, about 80 um at 5 mm along the arcade; it fills the NFL except the innermost
  10 to 20 um; the capillaries are about 20 um apart in depth and are not layered.

**How many beds at each place.**

| Place | Beds | Evidence |
|---|---|---|
| Around the disc | 4: RPCP, SVP, ICP, DCP. RPCP and SVP are two peaks without a trough between them | Campbell 2017 Fig 3 (OCTA, n 9, FT); Chandrasekera 2018 (human histology, 5 eyes, ABS); Tan 2012 at 3 mm superior of the disc (16 eyes, FT) |
| Along the arcades | 4 where the NFL is thick: RPCs run "as a circle around the ONH and then along the superior and inferior temporal vascular arcades" | Lavia 2020 Fig 1 (FT); Mase 2016 (ABS) |
| Nasal macula, 2 mm nasal of the fovea | 4 (an NFL network is present) | Chan 2012 (17 donor eyes, FT); Bonnin 2024: RPCs only "in the nasal half of the macula" (FT) |
| Parafovea (about 0.5 to 1.25 mm) | 3 (SVP, ICP, DCP); Spectralis profiles show a fourth small peak at the NFL/GCL junction in all four quadrants | An 2020 (16 donor eyes, FT); Campbell 2017; Hirano 2018 Fig 1 and 2 (FT) |
| Perifovea (1.25 to 2.75 mm) | 3; plus the NFL network on the nasal, superior and inferior sides | Campbell 2017; Hirano 2018; Lavia 2020 |
| Edge of the FAZ | Disputed, see below: one ring (Campbell 2017, An 2020), or SVP and ICP ending together and the DCP ending further out (Bonnin 2024) | |
| Mid-periphery, 4 to 8 mm temporal | Transition from 3 to 2: three beds in 100% of eyes to 3 mm, in 80% falling to 10% between 4 and 8 mm, in none at 9 mm | Lavia 2020 Fig 6A (n 10, FT) |
| Far periphery, 9 to 11 mm | 2 (SVP and DCP), more than 50 um apart | Lavia 2020 |
| Histology, 6 mm and 9 mm from the DISC centre | 2 beds analysed at 6 mm, "a single plexus" at 9 mm | An 2021 Methods (6 control donor eyes, FT) |

**Where beds end or merge.**

- ICP. Its device density falls from 2 mm outward and is below 5% at 5.6 mm temporal, 8.9 mm nasal, 6.5 mm superior, 5.5 mm inferior; below 2% from 7.9 mm
  temporal, 10 mm nasal, 8.5 mm superior, 7 mm inferior. Its limit is an oval with a horizontal long axis centred on the fovea, like the ganglion cell
  density (Lavia 2020, Results "Intermediate capillary plexus", FT). Campbell 2017 saw ICP and DCP "merge into a single layer approximately 6-7 mm temporal to
  the fovea"; Lavia writes that this "should not be understood as a merge with the DCP"; Hirano 2018 still separates them at about 6.5 mm.
- SVP and DCP exist out to the 11 mm examined (Lavia 2020). The DCP keeps its pattern and most of its density (about 20% of pixels from perifovea to near
  periphery, 12% at 10 mm); the SVP loses half its capillary density between 2 and 8 mm.
- RPCs. Temporal of the disc they were found "as far as 7.6 +- 0.7 mm from the edge of the optic disc but not around the perifoveal area within 0.9 +- 0.1 mm
  of the fovea" (Mase 2016, AngioVue montage, 20 eyes, ABS). See F.
- FAZ: see C.

### B. What each plexus measures

**B1. Capillary lumen diameter.** Methods disagree by a factor of nearly two; the disagreement is the finding.

| Value (um) | Spread | n | Who, where | Method | Source |
|---|---|---|---|---|---|
| 4.33 | SD 0.90, range 3.00 to 7.75 | 72 capillaries, 3 healthy adults of 22 to 23 y | around the FAZ | adaptive optics flood imaging of the moving cell column | Neriyanuri 2023a, Table (FT) |
| 5.04 | SD 1.00, range 3.2 to 7.9 | 121 capillaries, 3 healthy adults | 1.1 to 2.2 deg from the foveal centre; only lumens up to 8 um were taken | adaptive optics flood imaging | Bedggood 2024, Table 1 (FT) |
| 5.1 | SD 1.4 | 10 capillaries in each of 7 subjects aged 25 to 61 | within 100 um of the FAZ edge | adaptive optics ultrahigh-resolution OCT, full width at half maximum | Wang 2011 (FT-w) |
| 4.5 to 4.7 (NFL) rising to 5.0 (outer INL border), medians | | | ANIMAL, macaque central retina | histology, whole mounts and sections | Snodderly 1992 (ABS) |
| 4.1 to 4.5, modal group | | | ANIMAL, macaque fovea | whole mounts | Weinhaus 1995 (ABS) |
| about 5 | | | ANIMAL, macaque RPCs | fluorescence AOSLO and confocal | Scoles 2009 (FT) |
| 6.9 (DCP) | SD 0.9 | 228 capillaries, 16 donor eyes, 18 to 89 y | parafovea 0.5 to 1.4 mm | perfusion fixation, lectin label (luminal endothelium), confocal | An 2020, Fig 11 (FT) |
| 6.88 (SVP), 6.65 (ICP), DCP smaller | SD 1.21, 1.11 | 6 control donor eyes, 76 +- 10 y | parafovea | same | An 2021 (FT) |
| 7.37 parafovea, 7.35 at 3 mm, 7.36 at 6 mm, 8.50 at 9 mm from the disc centre | SD 0.3 to 0.5 between fields | same 6 eyes | full-thickness projections | same | An 2021 (FT) |
| 8.47 NFL, 8.01 RGC, 7.99 IPL/sINL, 8.56 deep INL/OPL | SE 0.05 to 0.06, i.e. SD about 1.2 between capillaries | 540 capillaries per network, 16 donor eyes, 22 to 72 y | 3 mm superior of the disc | perfusion fixation, phalloidin label (endothelial actin: the tube including its wall), confocal | Tan 2012, Table 2 (FT) |
| 8.30, 8.29, 8.25, 8.26 (NFL, RGCL/sIPL, dIPL/sINL, dINL) | SE 0.07; between-donor SD 0.4 to 0.6 | 304 to 372 capillaries per network, 17 donor eyes | 2 mm nasal of the fovea | same | Chan 2012 (FT) |
| 8.9 (RPCs) | | 11 donor eyes | within 2.5 mm of the disc edge | perfusion label, confocal | Yu 2014 (ABS) |
| 8.2 histology against 10.2 on OCTA of the same fields | SD 2.4 both | 23 matched fields, 4 donor eyes | | custom OCTA during red cell perfusion, then histology | An 2018 (ABS) |
| OCTA minus AOSLO fluorescein angiography: +5.7 | SD 3.2, independent of calibre; smallest vessel 11 um on OCTA, 3.6 um on AOSLO | 273 segments, 15 subjects (4 healthy) | within 3 deg of the fovea | AngioVue 3x3 mm against AOSLO FA | Mo 2016 (FT) |

Why they differ: in vivo adaptive optics sees the column of moving cells under physiological pressure and tone (4 to 5 um); perfusion-fixed donor tissue
is fixed at the perfusion pressure without tone and is measured on the labelled endothelial tube (7 to 8.5 um); the donors are also mostly decades older (means 50 to 76 years against 22 to 37), and
An 2020 finds +0.04 um per year. OCTA adds the width of its beam (about +6 um). No source corrects for shrinkage. Diameter does not differ between plexuses
by more than about 0.5 um in any study, and the sign of the difference is not consistent.

**B2. Density, as anatomy.**

- Projected area fraction of one network (per cent of the en face projection of that network covered by traced capillaries), human donors, FT:
  - 3 mm superior of the disc (Tan 2012, Table 2; mean, SE printed as 0.01, 12 images): NFL 13.69, RGC 26.74, IPL/sINL 11.28, deep INL/OPL 16.12.
  - 2 mm nasal of the fovea (Chan 2012; mean +- SE 0.99, 17 eyes): NFL 17.37, RGCL/sIPL 22.32, dIPL/sINL 19.56, dINL 17.95. Per-donor table: the between-donor
    SD is 3.5 to 5.4 points, CV 19 to 24% (my arithmetic from Table 2); the sum of the four networks per eye is 77 +- 12 (62 to 102).
  - Macula, four quadrants around the foveola (Yu 2018, 18 donor eyes, ABS): everything above the deep layer "approximately 31%", the deep layer
    "approximately 17%"; rises from fovea to parafovea; inferior > superior > temporal > nasal; the superficial part rises with age, the deep layer does not.
- Vessel length per tissue area, human, in vivo:
  - 30.3 to 34.0 mm per mm2 (all depths projected) within 0.15 deg of the FAZ edge, AOSLO motion contrast, 7 healthy adults; no difference between the four
    directions (Tam 2010, FT-w).
  - 31.5 +- 4.2, 32.3 +- 6.0, 34.4 +- 7.1 mm per mm2 within 100, 200, 300 um of the FAZ margin, AOSLO fluorescein angiography; the same eyes on AngioVue:
    31.4, 31.7, 33.6 (Mo 2016, FT; 15 subjects of whom only 4 healthy).
  - Derived by me from the histological area fraction divided by the diameter (ignores overlaps): about 21 to 27 mm per mm2 per network at 2 mm nasal
    (Chan 2012), 14 to 33 at 3 mm superior of the disc (Tan 2012).
- Relative counts through the retina, human donors (An 2021, Table 2, FT; number of capillaries cut by a 3 x 3 grid on a 1.24 mm field): combined 127.6 in
  the parafovea, 119.8 at 3 mm, 88.4 at 6 mm, 57.1 at 9 mm from the disc centre: the total capillary supply at 9 mm is 45% of the parafoveal one.
- ANIMAL (macaque, Snodderly 1992, ABS): the two planes that bracket the INL have a volume that is "relatively constant at different locations"; the
  superficial network grows steeply where the NFL is thick; 60 to 70% of light paths meet a capillary in the peripapillary retina.

**B3. Density, as seen by an OCTA device (healthy eyes).**

| Device, scan, algorithm | Quantity | SVP | ICP | DCP | n | Source |
|---|---|---|---|---|---|---|
| AngioVue 3x3 mm, projection removal, three slabs | per cent of pixels, whole image | 47.8 +- 2.8 | 45.4 +- 4.2 | 31.6 +- 4.4 (thin custom slab) | 148 eyes, 22 to 76 y | Lavia 2019 (FT) |
| same, parafoveal ring | per cent of pixels | 50.5 +- 2.8 | 46.9 +- 4.2 | 32.7 +- 4.3 | | Lavia 2019 |
| AngioVue 3x3 mm, projection removal, two slabs | per cent of pixels | 45.8 +- 2.6 | | 50.2 +- 3.0 (ICP+DCP) | 792 eyes, 40 +- 7 y | Heidarzadeh 2024 (FT-w) |
| AngioVue 3x3 mm, no projection removal, two slabs | per cent of pixels | 52.58 +- 3.22 | | 57.87 +- 2.82 | 135 eyes | Coscas 2016 (ABS) |
| AngioVue 3x3 mm, projection removal | skeleton length per area, mm-1 | 15.48 +- 2.04 | 15.28 +- 1.82 | 16.33 +- 2.32 | 152 eyes | Garrity 2017 (ABS) |
| AngioVue 3x3 against 6x6 mm, no projection removal | skeleton length per area, mm-1 | 13.4 against 5.9 | | 18.8 against 10.4 | 113 eyes | Iafe 2016 (ABS) |
| RTVue-XR, projection-resolved, single-voxel planes, large vessels masked | fraction of flow pixels at the peak depth | 0.28 +- 0.05 parafovea, 0.31 +- 0.04 perifovea, 0.17 +- 0.03 at 7 mm temporal | 0.22 +- 0.05, 0.21 +- 0.07, 0.22 +- 0.04 (merged) | 0.13 +- 0.06, 0.15 +- 0.07 | 9 eyes | Campbell 2017, Table 1 (FT) |
| PLEX Elite 3x3 mm montage, custom slabs, large vessels masked | per cent of flow pixels at 1 / 2 / 4 / 8 / 10 mm temporal | 33.0 / 32.7 / 25.5 / 15.9 / 11.7 | 17.2 / 19.0 / 12.0 / 1.9 / 0.4 | 18.7 / 18.4 / 17.7 / 15.2 / 11.8 | 10 eyes | Lavia 2020, Table 1 (FT; SDs and the other three meridians in the notes) |
| AngioVue 3x3 mm, full slab, axial-length corrected | "perfused capillary density", per cent, in 200 um rings from the FAZ margin | 33.6 (SD 3.98), 41.0, 42.8, 43.1, 42.7, 42.5, 41.6 | | | 40 eyes, 60 +- 8 y | Rosen 2019, Table 3 (FT-w) |
| AngioVue 3x3 mm, 300 um ring around the FAZ (FD-300) | per cent | 50.4 +- 3.3; 50.8 +- 3.4; 51.9 +- 3.2 | | | 792; 148; 504 eyes | Heidarzadeh 2024; Lavia 2019; Li 2022 |

What the device does to anatomy: the same donor retinas show 40.2 +- 10.1% vessel area on OCTA and 52.1 +- 9.3% on histology (An 2018, ABS); OCTA shows
about one third of the deep capillaries that histology shows crossing under an artery (0.60 against 1.80 per unit length; Balaratnasingam 2018, FT); the same
50 healthy eyes give 48% to 59% "capillary density" depending on device and method (Magrath 2017, ABS); the skeleton length density of the same eyes halves
when the sampling goes from 3x3 to 6x6 mm (Iafe 2016); device density rises 0.10 to 0.39 points per unit of signal strength (Lavia 2019). ANIMAL (macaque):
fluorescein angiography shows nearly all capillaries at the FAZ edge but under 40% by 900 um and sees NFL-plane capillaries four times as well as equally wide
ones of the deepest plane (Weinhaus 1995, ABS). Human fluorescein angiography shows the superficial network only (Mendis 2010, ABS).

**B4. Spacing and meshes.**

- Capillary loop area on the projection of one network, human donors, 2 mm nasal of the fovea (Chan 2012, FT; mean +- SE, number of loops): NFL 4940 +- 529 um2
  (84); RGCL/sIPL 3954 +- 505 (102); dIPL/sINL 5424 +- 603 (63); dINL 6867 +- 585 (66). Equivalent circle diameters 79, 71, 83, 94 um (my arithmetic). Between
  donors the mean loop area has a CV of 38 to 48%. Only "visually enclosed" loops count, so the three-dimensional middle networks are under-sampled.
- RPCs: intercapillary distance 30 to 42 um within 1 mm of the disc, both by speckle-variance OCT (16 healthy eyes) and by confocal histology (9 donor
  retinas); smaller in the superotemporal and inferotemporal sectors (Yu 2015, FT).
- Number of sides of a mesh, junction degree, branching angles of capillaries: not found for the human retina. The only measured junction quantity is the
  exponent x in R0^x = R1^x + R2^x near the FAZ: 2.13 (0.85 to 3.60, 17 arteriolar junctions) and 2.19 (0.75 to 5.84, 16 venular junctions); few are near 3
  (Neriyanuri 2023b, Table 1, FT).
- Segment length between bifurcations near the FAZ: 230 +- 128 um (33 to 702; 46 segments chosen for flow measurement, so biased to long ones);
  tortuosity (length over chord) 1.31 +- 0.40 (1.06 to 2.73) (Neriyanuri 2023a, Table, FT).

**B5. Pattern of each bed.**

- RPCP: long straight capillaries parallel to the nerve fibre bundles with few short connecting segments, diagonal or orthogonal to them; fed from and drained
  into the SVP (Campbell 2017; Chan 2012; Tan 2012; Yu 2015; all FT). In speckle-variance OCT the cross connections look narrower than the radial capillaries
  (Yu 2015).
- SVP: arteries and veins interdigitate; capillaries form a dense three-dimensional lattice with small meshes and vertical hairpin loops, close to the large
  vessels (Chan 2012; An 2020). Near the fovea the capillaries are "generally arcuate, concentric to the FAZ" (Bonnin 2024) and the vessels branch centripetally
  to a ring around the FAZ (Campbell 2017; Hirano 2018). In the periphery the superior and inferior halves meet in an "interleaved comb pattern" (Campbell 2017).
- ICP: the most three-dimensional and the most tortuous; vertical and oblique segments, irregular loops, few closed loops within the plane; projected to two
  dimensions it looks like the DCP (Chan 2012; An 2020; Balaratnasingam 2018 Fig 2).
- DCP: planar ("one-dimensional laminar"), linear segments with little tortuosity, many closed loops; capillaries converge on a central venule ("vortex",
  "venous confluence"); the confluences interconnect into a continuous mosaic (An 2020; Bonnin 2024; Hirano 2018; Lavia 2020). The vortex centres lie along
  the superficial venules (Bonnin 2015, Muraoka 2018, ABS). Vortex capillaries also connect to arterioles and to neighbouring vortices, and some cross the
  horizontal raphe (Nesper 2018, FT, qualitative). Size of a unit: not measured in humans; ANIMAL (pig, Fouquet 2017, ABS): watersheds "approximately 300 to
  600 um wide", each drained by one or two venules. Human counts of outflow pathways (about 10 per mm2, see E) imply about 0.3 mm between collecting venules.

### C. The foveal avascular zone

**Size, healthy adults.**

| Area (mm2) | Other size measures | n | Method | Source |
|---|---|---|---|---|
| 0.278 +- 0.101; range 0.073 to 0.659; median 0.270; IQR 0.120 | | 350 eyes of 175 subjects, 28 +- 12 y, 79% Caucasian | AngioVue 3x3 mm, superficial slab, manual, scaled for axial length | Linderman 2018, Table 1 (FT) |
| 0.257 +- 0.104; range 0.036 to 0.57 (manual); 0.234 +- 0.093 (device, full thickness) | | 116 Caucasian right eyes, 31 +- 15 y | AngioVue 3x3 mm, scaled | Linderman 2017, Table 1 (FT) |
| 0.329 +- 0.115; range 0.073 to 0.656 | perimeter 2.279 +- 0.418 mm; maximum (Feret) diameter 0.749 +- 0.129 mm | 70 Japanese eyes, 36 +- 10 y | Triton swept source 3x3 mm, superficial slab, manual, not scaled | Shiihara 2018, Table 2 (FT) |
| 0.281 +- 0.100 | perimeter 2.1 +- 0.4 mm | 792 Iranian right eyes, 40 +- 7 y | AngioVue 3x3 mm, device automatic, not scaled | Heidarzadeh 2024 (FT-w) |
| 0.22 +- 0.10, right-skewed | | 504 eyes, 28 y | AngioVue 3x3 mm, full retina slab, semi-automatic, scaled | Li 2022 (FT) |
| 0.25 +- 0.11 | | 148 eyes, 22 to 76 y | AngioVue 3x3 mm, device | Lavia 2019 (FT) |
| 0.27 +- 0.09 | perimeter 2.27 +- 0.44 mm | 40 eyes, 60 +- 8 y | AngioVue 3x3 mm, full slab, manual, scaled | Rosen 2019 (FT-w) |
| 0.27 +- 0.101 | perimeter 2.21 +- 0.451 mm; horizontal 0.59 +- 0.126, vertical 0.56 +- 0.118 mm | healthy eyes | AngioVue, superficial slab | Shahlaee 2016 (ABS) |
| 0.270 +- 0.101; 0.289 +- 0.108; 0.28 +- 0.1 | | 152; 113; 135 eyes | AngioVue, superficial slab | Garrity 2017; Iafe 2016; Coscas 2016 (ABS) |
| 0.368 +- 0.114 | effective diameter 674 +- 120 um | 20 eyes, 26 y | Spectralis, deep slab, device tool | Arthur 2019 (FT) |
| 0.323 +- 0.107 | effective diameter 633 +- 103 um | 10 subjects, 27 y | AOSLO motion contrast | Tam 2010 (FT-w) |
| 0.33 +- 0.19; range 0.04 to 0.66 | effective diameter 622 +- 203 um (231 to 916) | 15 eyes of 11 subjects | AOSLO motion contrast, scaled | Chui 2012 (FT) |
| 0.32 +- 0.16; range 0.02 to 0.63 | effective 614 +- 184; horizontal 607 +- 217; vertical 574 +- 155 um | 32 subjects, 22 to 61 y | AOSLO, scaled | Chui 2014 (FT-w) |
| 0.43 +- 0.25; range 0.05 to 1.05 | diameter 0.66 +- 0.22 mm (0.20 to 1.08) | 42 subjects, 18 to 67 y | motion-contrast fundus camera (33) or AOSLO (11) | Dubis 2012 (FT-w) |
| by layer: largest inscribed circle 515 +- 228 um (SVP), 522 +- 240 um (ICP), 740 +- 184 um (DCP) | | 10 eyes | adaptive-optics OCTA | Bonnin 2024 (FT) |
| fluorescein angiography: 0.231; 0.350; 0.221 (age 10 to 39) and 0.292 (above 40) | 542; 730; 530 and 610 um | | | Arend 1991; Bresnick 1984; Laatikainen 1977, as tabulated by Tam 2010 (SEC) |
| histology smaller than in vivo ("All FAZ metrics were significantly lower in histology") | | 15 donor eyes against 25 eyes in vivo | confocal against speckle-variance OCT | Mammo 2015 (ABS; numbers not in the abstract) |

The device "deep" slab gives a larger FAZ (0.34 to 0.61 mm2: Shahlaee 2016, Coscas 2016, Iafe 2016, Magrath 2017, all ABS), partly an artefact of the slab
boundaries (Campbell 2017 advises against it), partly real (Bonnin 2024: the deep plexus ends about 220 um further out in diameter).

**Shape.**

- Acircularity (perimeter over the perimeter of the circle of equal area): 1.19 +- 0.095, range 1.02 to 1.54, median 1.16 (manual; Linderman 2018);
  1.19 +- 0.11 manual against 1.14 +- 0.04 automatic on the same eyes (Linderman 2017); 1.131 +- 0.038 (device; Heidarzadeh 2024); 1.14 +- 0.05 (device;
  Lavia 2019); 1.26 +- 0.08 (manual, full slab, older subjects; Rosen 2019). The value depends on how finely the outline follows the capillaries.
- Circularity (4 pi A / P^2) 0.769 +- 0.064 (0.617 to 0.900); solidity (area over convex hull) 0.925 +- 0.029 (0.834 to 0.972); roundness 0.878 +- 0.071
  (Shiihara 2018).
- Axis ratio of the fitted ellipse: 1.19 +- 0.119, range 1.02 to 2.16, median 1.17 (Linderman 2018); 1.147 +- 0.103, 1.015 to 1.516 (Shiihara 2018).
- Orientation of the long axis: -7.0 +- 36.5 degrees from horizontal, range -88 to 85, IQR 48; 60.6% of eyes lie more than 15 degrees from both horizontal
  and vertical, so it is close to uniform (Linderman 2018, Table 1 and Fig 5). Horizontal over vertical diameter 1.03 +- 0.27 (Chui 2014), 0.957 +- 0.130
  (Arthur 2019); large FAZs tend to be horizontally and small ones vertically elongated (r = 0.49 in both).
- Position: the point of fixation lies 65 +- 50 um from the centre of the FAZ (entoptic mapping, 26 eyes; Zeffren 1990 through Provis 2013, SEC).

**What sets its size.**

- Foveal pit and thickness: area against central macular thickness r = -0.756 (Shiihara 2018); effective diameter against central foveal thickness
  r = -0.80 (Chui 2012, 2014); area against pit volume rho^2 = 0.46, pit area 0.33, pit depth 0.29 (Dubis 2012); -0.0029 mm2 per um of central retinal
  thickness, driven by the inner retina (Li 2022).
- A rule that can be simulated: the inner retinal layers are 68 +- 9 um (horizontal) and 66 +- 9 um (vertical) thick at the edge of the FAZ whatever the size
  of the FAZ (r = 0.26, not significant): "the presence of retinal capillaries is needed to sustain an INL_FAZ thickness greater than 60 um" (Chui 2014).
- Sex: women larger. 0.279 against 0.230 mm2 (Linderman 2017); 0.390 against 0.274 (Shiihara 2018); 0.304 against 0.253 (Heidarzadeh 2024). Shape does not
  differ.
- Age: no relation in Linderman 2017 (8 to 77 y), Shiihara 2018 (20 to 61), Heidarzadeh 2024 (20 to 69, P = 0.285); +0.0014 to +0.003 mm2 per year in
  Iafe 2016, Garrity 2017, Lavia 2019.
- Axial length and magnification: nominal images must be scaled by (axial length / 23.95 mm)^2 for AngioVue; the error without it is 8% on average, up to
  31% (Linderman 2017), -20% to +51% over 21.3 to 28.9 mm (Sampson 2017, ABS), more than 5% in 56% of eyes (Li 2022). After scaling, area does not depend on
  axial length (Linderman 2017; Dubis 2012; Chui 2014).
- Ancestry: larger in African, Japanese and Chinese than in Caucasian subjects (Linderman 2018, Discussion, SEC).

**Terminal ring and the rise outward.**

- The innermost ring ("perifoveal arcade") consists of arcuate interconnected segments, supplied by the SVP alone in 8 of 10 eyes (Bonnin 2024); "Only a
  few arterioles (average ~2.9) supplied the terminal capillary ring" (Yu 2010, 16 donor eyes, ABS). Capillaries at the ring run tangentially, arterioles and
  venules approach radially (Tam 2011, Introduction, SEC).
- Layers: Campbell 2017 and An 2020 describe the three plexuses converging into one at the edge. Bonnin 2024 finds SVP and ICP ending at about the same
  diameter and the DCP 220 um further out. ANIMAL (squirrel monkey, Snodderly 1990, ABS): the terminal capillaries lie in the INL and the planes appear in a
  fixed order with eccentricity, the deep INL-border plane first. The primate species differ (An 2020, Introduction).
- Rise of density from the edge: device capillary density is 33.6% in the first 200 um, 41.0% in the next 200 um and 42 to 43% from there to 1.4 mm
  (Rosen 2019), so the plateau is reached about 400 um from the edge; skeleton length per area rises only from 31.5 to 34.4 mm-1 over the first 300 um
  (Mo 2016); the depth range of the bed grows from 0 to 24 to 37 um between 1 and 1.25 degrees (Wang 2011).

### D. The capillary-free zone beside arteries, and the veins

- Human histology, perifovea (annulus 1.25 to 2.75 mm), 5 donor eyes (Balaratnasingam 2018, Results, FT): "a capillary-free zone (approximately 30-50 um in
  diameter) on either side of the vascular lumen"; "Prominent capillary-free zones were not associated with retinal veins"; it is confined to the plane of the
  superficial plexus, and capillaries of the intermediate and deep plexus bridge beneath the artery "in all cases". No artery diameters, no regression.
- Arterioles of 8 to 15 um still have a zone, less pronounced; venules of comparable size have none (An 2020, definitions and Fig 3, FT).
- In vivo, Spectralis OCTA superficial slab, 20 healthy adults, vessels 8 to 20 degrees from the fovea (Arthur 2019, FT): from the edge of the flow column
  to the centre of the nearest capillary 67.2 +- 25.3 um beside arterioles (diameter about 100 um) and 42.7 +- 14.4 um beside venules (about 129 um).
  The arteriolar zone does not depend on the diameter (slope -0.001 um per um, P = 0.98, over roughly 80 to 130 um) nor on eccentricity. The venular one
  = 29.1 + 0.571 x eccentricity (deg) + 0.037 x diameter (um). AOSLO in three of the subjects: 50 to 59 um from the lumen to the nearest capillary loop.
  Between subjects the zone has a CV of 0.38 and is not correlated with the size of the FAZ.
- By branch order: zones "beside the first branches of the arterioles were significantly (P < 0.0001) narrower than those beside the second ones"
  (Mase 2016, RPC slab, ABS; no widths in the abstract).
- OCTA exaggerates it: on three of four devices the deep slab also shows a capillary-free zone beside arteries that histology does not have
  (Balaratnasingam 2018).
- Density beside veins: the deep vortices centre on the venules (Bonnin 2015, Muraoka 2018); "Immediately exterior to each arteriole, there is a zone of
  reduced capillary density; farther from the arteriole, the capillary density gradually increases, reaching a maximum at the location of each venule"
  (Tam 2011, Introduction, SEC). No human measurement of capillary density as a function of distance from a vein was found.

### E. From arteriole to capillary to venule

**Diameters by order, human parafovea** (An 2020, Fig 11, FT; 16 donor eyes; Horton-Strahler orders counted up from the DCP capillary; mean +- SD, number of
vessels):

| Arterial side | um | Venous side | um |
|---|---|---|---|
| capillary of the DCP | 6.9 +- 0.9 (228) | | |
| a1, terminal arteriole from ICP to DCP | 8.4 +- 0.8 (165) | v1, postcapillary venule | 9.8 +- 0.9 (169) |
| a2 | 10.9 +- 1.6 (128) | v2 | 12.1 +- 1.4 (120) |
| a3, arteriole leaving the artery | 17.9 +- 4.2 (98) | v3, venule entering the vein | 18.8 +- 4.0 (77) |
| a4, artery in the SVP inside the parafovea | 31.5 +- 7.6 (40) | v4, vein | 36.7 +- 6.1 (32) |

The same histological scale as the capillary values of An 2020 (in vivo lumens are probably narrower, see B1). In vivo, the venules that drain a DCP vortex
and cross the INL measure 20.5 +- 2.5 um on high-resolution OCT (the larger ones only; Cabral 2022, FT). Classes used by the histologists (after Hogan):
artery > 15 um, arteriole 8 to 15, capillary < 8, venule 8 to 20, vein > 20 um (An 2020).

**How capillaries leave the arterial tree.**

- By side branches, strongly asymmetric: "Each arteriole had abundant branches and a high degree of asymmetry (~10 generations and 3.5 orders within 1.2-mm
  length)" (Yu 2010, macula, ABS). The SVP mesh has "multiple arteriolar feed points" (Muraoka 2018, ABS).
- Where the branches of an artery go, human parafovea: to the SVP first in 79% of 150 traced pathways, straight down to the ICP without feeding the SVP in 21%
  (An 2020, histology, FT); 78% and 22% of 422 connections in vivo (Cabral 2022, high-resolution OCT, FT).
- The DCP has no arteriole of its own: it is fed only by a1 segments that come from the ICP (An 2020; Cabral 2022; Bonnin 2024: "no direct connections of
  the SVP arteries to the DVP"). Disputed by Nesper 2018, who shows an arteriole ending in the DCP on OCTA, and by Cabral 2020 ("fewer direct connections").
- Around the disc "The SCP is the only capillary bed that receives feeding and draining branches directly from precapillary arterioles and postcapillary
  venules" (Chandrasekera 2018, ABS). ANIMAL (pig, Fouquet 2017, ABS): arteries feed only the SVP; RPCs and the deeper beds follow in series.
- Many SVP capillaries run from artery to vein without touching the ICP (An 2020, Suppl Fig S2). There are more connections between SVP and ICP than between
  ICP and DCP (An 2020, Fig 2A, qualitative). ANIMAL (rat, Leahy through Nesper 2018, SEC): the opposite, most anastomoses between the middle and the deep bed.

**How capillaries join the venous tree** (per cent of pathways into a vein of the SVP):

| Pattern | An 2020, histology, 150 pathways | Cabral 2022, in vivo, 459 pathways |
|---|---|---|
| venule of the SVP alone | 34.2 | 34 (type 1A) |
| SVP venule joined by an ICP venule | 18.9 | 30 (type 1B) |
| SVP venule joined by ICP and DCP | 17.9 | 13 (type 1C) |
| venule formed from DCP and ICP, enters the vein directly | 15.6 | 21 (type 2) |
| ICP venule alone | 7.6 | 3 |
| DCP venule alone | 4.0 | 1 |
| DCP and SVP | 1.7 | |

A DCP venule that arises under a vein rises almost vertically; one that arises far from a vein runs a long oblique course within the DCP first (An 2020).
80% of ICP venules form from two capillaries; DCP venules collect a vortex, the capillaries joining at slightly different depths (Cabral 2022).

**Series or parallel.** All 126 shortest paths from an artery to its neighbouring vein ran through the ICP or DCP and none stayed in the superficial complex
(Cabral 2020, dense OCTA graphs, FT): mainly serial. Nesper 2018 argues for separate supply and drainage of each bed with anastomoses. Histology shows both
(An 2020: "series and parallel"). For a simulation both statements hold if arteries feed SVP and ICP, the DCP hangs below the ICP, and all three drain upward.

**Path and order from arteriole to capillary** (in vivo, around the FAZ, 3 subjects; Neriyanuri 2023b, Table 1, FT): path length from the feeding arteriole to
the capillary 447 um (178 to 817; n 31); branch order of the capillary counted from the arteriole median 6 (1 to 9); 41 of 70 vessels were terminal
capillaries between an arteriolar and a venular junction. Red cell velocity 1.18 +- 0.46 mm/s (0.26 to 2.30) (Neriyanuri 2023a). The full capillary path from
arteriole to venule was not found measured in the human retina.

**Spacing of arterioles and venules.**

- Parafovea: "approximately nine closely arranged pairs of arterioles and venules" around the fovea (Yu 2010, 16 donor eyes, ABS); "on average of 7 pairs of
  arterioles and venules obvious on each 3-mm x 3-mm" scan (Bonnin 2015, 41 eyes, ABS). They alternate ("interdigitating", An 2020).
- Density of connections to the large vessels, parafovea and perifovea: "On average, 11 outflow pathways were identified per 1 mm2 of retina" (An 2020,
  histology); 9 +- 3 inflow and 10 +- 3 outflow pathways per mm2 (Cabral 2022, in vivo). One collecting venule per about 0.1 mm2, i.e. about 0.3 mm apart
  (my arithmetic).
- Outside the macula: no measured spacing of arterioles and venules was found. The earlier research pass on the large vessels is the source for the arcades.

### F. Radial peripapillary capillaries

- Where. In the NFL around the disc and along the arcades, densest at the disc edge (Campbell 2017, Fig 5 and 7; Lavia 2020, Fig 1). Temporally to
  7.6 +- 0.7 mm from the disc edge, absent within 0.9 +- 0.1 mm of the fovea (Mase 2016, ABS). They keep the SVP-slab density constant out to 4.8 mm superior
  and 4.2 mm inferior of the fovea (Lavia 2020). An NFL network exists 2 mm nasal of the fovea (Chan 2012) and 3 mm superior of the disc, thinning with distance
  from the disc within the field (Tan 2012, Fig 3A); a peak in the NFL is seen at about 3 to 5 degrees from the fovea nasally and temporally (Hirano 2018);
  RPCs "extended to the central macular area" (Muraoka 2018, ABS) but only "in the nasal half of the macula" (Bonnin 2024). The arcuate (superotemporal and
  inferotemporal) sectors carry the most and the longest (Yu 2014, ABS; Yu 2015; Mase 2016). Classical description: an "asymmetric butterfly distribution
  around the optic nerve and the vascular arcades" (Henkind 1967 through Campbell 2017, SEC).
- Depth. Within the NFL, not its innermost 10 to 20 um; several capillaries deep, about 20 um apart, unlayered; bed 104 to 140 um thick at the disc and about
  80 um at 5 mm: ANIMAL (macaque, Scoles 2009, FT). In human donor flat mounts the stacked NFL was 5 to 30 um thick (Yu 2015).
- Spacing. 30 to 42 um between neighbouring RPCs within 1 mm of the disc, in vivo and in histology alike; smaller in the arcuate sectors (Yu 2015, FT).
  Spacing falls as the NFL thickens: slope -0.065 um per um (P = 0.006).
- Length density on OCTA: skeleton length per area 13.6 +- 0.8, 11.9 +- 0.9, 10.4 +- 0.9 mm-1 at 0.5, 2.5 and 5 mm from the disc edge (AngioVue, 20 eyes;
  Mase 2016, ABS); correlates with RNFL thickness, r = 0.64. Device flow fraction at the peak depth 0.30 +- 0.09 beside the disc (Campbell 2017).
  Histological area fraction of the NFL network 13.7% at 3 mm superior of the disc and 17.4% at 2 mm nasal of the fovea (Tan 2012; Chan 2012).
- Diameter. 8.9 um pooled within 2.5 mm of the disc, smaller temporally (human histology, Yu 2014, ABS); 8.47 um (Tan 2012); 8.30 um (Chan 2012);
  larger on speckle-variance OCT than in histology (Yu 2015); about 5 um in the macaque (ANIMAL, Scoles 2009).
- Pattern. Long, straight, parallel to the axons, "forming only a few anastomoses"; hairpin loops; cross connections short, diagonal or orthogonal
  (Yu 2015; Chan 2012). Fed by capillaries or precapillary segments rising from the SVP and drained into SVP venules (Campbell 2017; An 2020 Fig 5 inset).
  ANIMAL (pig): each RPC is supplied by one or several SVP capillaries and drains to the deeper beds (Fouquet 2017, ABS).
- Length of a single RPC: not found in a source that could be opened.

### G. Variation between people, with age, between the two eyes

| Quantity | Between healthy people (CV = SD / mean) | Source |
|---|---|---|
| FAZ area | 0.31 to 0.45 on OCTA (0.36 Linderman 2018; 0.40 Linderman 2017; 0.35 Shiihara 2018; 0.36 Heidarzadeh 2024; 0.45 Li 2022; 0.31 Arthur 2019); 0.33 to 0.58 by adaptive optics in small samples (Tam 2010; Chui 2012, 2014; Dubis 2012). Right-skewed; range about 0.02 to 1.05 mm2 | as cited |
| FAZ perimeter, maximum diameter | 0.18, 0.17 | Shiihara 2018 |
| FAZ shape: circularity, axis ratio, solidity | 0.08, 0.09 to 0.10, 0.03 | Shiihara 2018; Linderman 2018 |
| Device vessel density, per cent of pixels | SVP 0.06, ICP 0.09, DCP 0.14 | Lavia 2019 |
| Device skeleton length density | 0.13, 0.12, 0.14 (SVP, ICP, DCP) | Garrity 2017 |
| FD-300 | 0.06 to 0.07 | Li 2022; Heidarzadeh 2024; Lavia 2019 |
| Histological area fraction of one network | 0.19 to 0.24 (11 donor eyes); sum of four networks 0.16 | Chan 2012, Table 2 (my arithmetic) |
| Mean capillary diameter of an eye | 0.05 to 0.08 between donors; within an eye the SD between capillaries is 0.9 to 1.2 um (CV 0.13 to 0.15) in histology and 0.9 to 1.0 um (CV 0.20) in vivo | Chan 2012; Tan 2012; An 2020; Bedggood 2024; Neriyanuri 2023a |
| Mean loop area of a network | 0.38 to 0.48 | Chan 2012, Table 2 (my arithmetic) |
| Periarteriolar capillary-free zone | 0.38 | Arthur 2019 |
| Foveal pit: depth, diameter, volume | 0.22, 0.12, 0.43 | Dubis 2012 |

**Age.** Device density falls by 0.06 to 0.09 percentage points per year in all three plexuses (Lavia 2019), 0.2 to 0.3% per year as skeleton density
(Garrity 2017; Iafe 2016); R2 on age below 0.034 in 792 adults aged 20 to 69 (Heidarzadeh 2024). Part of this is signal strength, which falls with age and
which itself changes device density (Lavia 2019). In donor histology age does not change capillary density or diameter (Tan 2012; An 2021), or raises the
superficial density (Yu 2018) and the diameter by 0.04 um per year (An 2020). FAZ: see C.

**Two eyes of one person** (Linderman 2018, Table 2, variance components over 175 subjects): FAZ area: 93.1% of the variance is between subjects, 5.8% between
the two eyes of a subject (SD 0.024 mm2), 1.1% residual. Axis ratio: 13% between subjects, 55% between eyes. Acircularity: 18% and 54%. Orientation: 0% and
71%. So fellow eyes share the size of the FAZ and hardly its shape. Right minus left area 0.002 +- 0.037 mm2, R2 between eyes 0.884 (Liu 2020, 118 subjects,
ABS); limits of agreement -0.05 to +0.07 mm2 (Li 2022), 0.039 to 0.059 mm2 (Chen 2018, ABS); area differs by 13% on average, up to 27% (Chui 2014). FD-300
between eyes -5.4 to +5.3 points (Li 2022); foveal superficial density -4.5 to +3.8 points (Chen 2018).

**Sex.** FAZ larger in women by about 0.05 to 0.12 mm2 (C). Deep-plexus device density about 1.3 to 1.5 points higher in women (Lavia 2019). No sex
difference in capillary diameter (An 2020) or in the capillary-free zones (Arthur 2019).

**What a simulation of many eyes should reproduce**, in order of how well it is known: the distribution of FAZ area and its link to the foveal pit; the
near-independence of FAZ shape and orientation between eyes; an eye-level factor on capillary density with a CV near 0.2 in anatomy that appears as only
0.06 to 0.14 in device density; a spread of capillary diameters within an eye of about 1 um; a weak fall of device density with age.

---

## 2. Targets

The column "on the graph" says how to measure the same quantity exactly on a simulated vessel graph (nodes with position in three dimensions, radius, plexus
label, artery/vein label). The column "on the image" applies where the source measured an image: render the graph through the instrument model first, then
treat the image as the source did. FT, FT-w, ABS as in section 1.

| # | Quantity | Value | Spread | n | Where | Method | Source, place | On the graph | On the image |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Number of capillary beds | 4 / 3 / 2 | | 9; 10 eyes | around the disc and where the NFL is thick / macula / beyond about 8 to 9 mm (10 mm nasally) | projection-resolved OCTA; swept-source montage | Campbell 2017 Fig 3; Lavia 2020 Fig 6A (FT) | histogram of capillary length against depth in 0.3 mm patches; count modes | count peaks of the flow profile along depth, minimum separation 9 um (Lavia) |
| 2 | Share of eyes with three beds, temporal | 100% to 3 mm; 80% falling to 10% from 4 to 8 mm; 0% at 9 mm | | 10 | temporal meridian | flow peaks on B-scans | Lavia 2020 Fig 6A (FT) | is ICP length density above a floor in the patch | same peak rule |
| 3 | Depth of SVP, ICP, DCP below the ILM | 67, 115, 157 um at 1 mm; ICP 109 to 91 and DCP 157 to 121 at 2 to 4 mm | | 10 | temporal | PLEX Elite, flow peaks | Lavia 2020 Fig 5 (FT) | length-weighted mean depth of each label below the model's ILM | depth of each flow peak |
| 4 | Gap ICP to DCP | 42 um at 1 mm; 30, 24, 18 um at 6, 7, 8 mm; about 25 um at 6.5 mm | | 10; 22 | temporal | flow peaks | Lavia 2020; Hirano 2018 (FT) | difference of mean depths | difference of peaks |
| 5 | Capillary lumen diameter, in vivo | 4.3 to 5.1 um | SD 0.9 to 1.4; range 3.0 to 7.9 | 72; 121; about 70 capillaries (3; 3; 7 subjects) | within about 2 deg of the foveal centre | adaptive optics | Neriyanuri 2023a Table; Bedggood 2024 Table 1 (FT); Wang 2011 (FT-w) | distribution of 2 x radius over capillary segments, length-weighted | not measurable on OCTA (see 7) |
| 6 | Capillary diameter, perfusion-fixed histology | 6.9 (DCP, lectin) to 8.0 to 8.6 (phalloidin) | SD 0.9 to 1.2 | 228; 540 per network | parafovea; 3 mm superior of disc | confocal | An 2020 Fig 11; Tan 2012 Table 2 (FT) | as 5; use only to compare with histology | |
| 7 | Widening of vessels by OCTA | +5.7 um; nothing below 11 um | SD 3.2 | 273 segments | fovea | AngioVue 3x3 against AOSLO FA | Mo 2016 (FT) | | full width at half maximum of profiles across rendered vessels minus true lumen |
| 8 | Projected area fraction of one network | NFL 17.4, RGCL/sIPL 22.3, dIPL/sINL 19.6, dINL 18.0% | SE 0.99; between-donor SD 3.5 to 5.4 | 17 donor eyes | 2 mm nasal of fovea | confocal, traced | Chan 2012 (FT) | union of capillary discs of one label projected en face over field area (histological diameters, 0.64 mm field) | |
| 9 | Same | NFL 13.7, RGC 26.7, IPL/sINL 11.3, dINL/OPL 16.1% | | 16 donor eyes | 3 mm superior of disc | confocal, traced | Tan 2012 Table 2 (FT) | as 8 | |
| 10 | Capillary length per area, all depths | 30 to 34 mm per mm2 | SD 4 to 7 | 7; 15 subjects | within 45 to 300 um of the FAZ edge | AOSLO skeletons | Tam 2010 (FT-w); Mo 2016 (FT) | total centreline length in the ring over ring area | skeleton length of the binarised image over area |
| 11 | Loop area per network | 4940, 3954, 5424, 6867 um2 (NFL, RGCL/sIPL, dIPL/sINL, dINL) | SE 505 to 603; between-donor CV 0.4 to 0.5 | 63 to 102 loops | 2 mm nasal of fovea | confocal, enclosed loops on the projection | Chan 2012 (FT) | areas of the faces of the planar graph of one label after projection | areas of connected background regions of the one-slab binary image |
| 12 | RPC spacing | 30 to 42 um | | 16 eyes; 9 donor retinas | within 1 mm of the disc edge, six sectors | svOCT; confocal | Yu 2015 (FT) | line across the RPC direction: length over number of RPCs crossed | same on the NFL slab |
| 13 | RPC skeleton density | 13.6, 11.9, 10.4 mm-1 | SD 0.8 to 0.9 | 20 | 0.5, 2.5, 5 mm from disc edge | AngioVue montage | Mase 2016 (ABS) | | skeleton length of the NFL slab over area |
| 14 | RPC extent | to 7.6 mm temporal of the disc edge; none within 0.9 mm of the fovea | SD 0.7; 0.1 | 20 | along the arcades | AngioVue montage | Mase 2016 (ABS) | farthest NFL-label capillary along the arcade; nearest to the fovea | same on the NFL slab |
| 15 | Device density, three slabs | SVP 47.8, ICP 45.4, DCP 31.6% | SD 2.8, 4.2, 4.4 | 148 | 3x3 mm at the fovea | AngioVue with projection removal | Lavia 2019 (FT) | | per cent of pixels above the device threshold, slab by slab |
| 16 | Device skeleton density | 15.5, 15.3, 16.3 mm-1 | SD 2.0, 1.8, 2.3 | 152 | 3x3 mm | AngioVue with projection removal | Garrity 2017 (ABS) | | skeleton length over area |
| 17 | Device flow fraction against eccentricity | SVP 33.0, 32.7, 25.5, 15.9, 11.7; ICP 17.2, 19.0, 12.0, 1.9, 0.4; DCP 18.7, 18.4, 17.7, 15.2, 11.8% at 1, 2, 4, 8, 10 mm temporal | SD 1 to 5 | 10 | four meridians | PLEX Elite 3x3 mm montage, large vessels masked | Lavia 2020 Table 1 (FT) | relative fall of length density per label along the meridian | flow pixel fraction in 0.1 x 0.8 mm samples |
| 18 | Density profile from the FAZ edge | 33.6, 41.0, 42.8, 43.1, 42.7, 42.5, 41.6% in 200 um rings | SD 4.0 (first ring) | 40 | 0 to 1.4 mm from the FAZ margin | AngioVue full slab | Rosen 2019 Table 3 (FT-w) | ratio of ring densities to the plateau (first ring 0.78) | capillary pixel fraction per ring |
| 19 | FD-300 | 50.4 to 51.9% | SD 3.2 to 3.4 | 792; 148; 504 | 300 um ring around the FAZ | AngioVue | Heidarzadeh 2024; Lavia 2019; Li 2022 | | device definition |
| 20 | FAZ area | 0.278 mm2; median 0.270 | SD 0.101; range 0.073 to 0.659; IQR 0.120 | 350 eyes | superficial slab | AngioVue, manual, scaled | Linderman 2018 Table 1 (FT) | area of the largest vessel-free polygon around the fovea, vessels of all beds above the ICP projected | manual-like outline on the rendered superficial slab |
| 21 | FAZ area, full retina | 0.22 mm2 | SD 0.10 | 504 | all beds | AngioVue, scaled | Li 2022 (FT) | same with all beds projected | same on the full slab |
| 22 | FAZ effective diameter | 614 to 633 um | SD 103 to 203; range 231 to 916 | 10; 15; 32 | | AOSLO | Tam 2010; Chui 2012; Chui 2014 | 2 sqrt(area / pi) | |
| 23 | FAZ by bed | 515 (SVP), 522 (ICP), 740 um (DCP), largest inscribed circle | SD 228, 240, 184 | 10 | | adaptive-optics OCTA | Bonnin 2024 (FT) | largest empty circle per label | |
| 24 | FAZ acircularity | 1.19 (manual); 1.13 to 1.14 (device) | SD 0.095; 0.04 to 0.05; range 1.02 to 1.54 | 350; 792; 148 | | AngioVue | Linderman 2018; Heidarzadeh 2024; Lavia 2019 | perimeter / (2 sqrt(pi area)) of the polygon through the innermost capillaries | same on the outline; depends on outline smoothing |
| 25 | FAZ axis ratio | 1.19; 1.15 | SD 0.12; 0.10; range 1.02 to 2.16 | 350; 70 | | AngioVue; Triton | Linderman 2018; Shiihara 2018 | ratio of the axes of the ellipse with the same second moments | same |
| 26 | FAZ orientation | near uniform; mean -7 deg, SD 36 | | 350 | | AngioVue | Linderman 2018 | angle of the long axis | same |
| 27 | Inner retinal thickness at the FAZ edge | 66 to 68 um | SD 9 | 32 | horizontal and vertical meridian | AOSLO with SD-OCT | Chui 2014 (FT-w) | thickness of the model's inner retina where the innermost capillary lies | |
| 28 | FAZ area against central thickness | r = -0.76; -0.0029 mm2 per um | | 70; 504 | | OCTA with OCT | Shiihara 2018; Li 2022 | correlation over simulated eyes | same |
| 29 | FAZ area, two eyes | 5.8% of variance within a person; right minus left SD 0.037 mm2 | | 175; 118 subjects | | OCTA | Linderman 2018 Table 2; Liu 2020 | correlation over simulated pairs | |
| 30 | Periarterial capillary-free zone, SVP only | 30 to 50 um each side (histology); 67.2 um from flow edge to capillary centre (OCTA); 50 to 59 um (AOSLO) | SD 25.3 within and between eyes; between-eye CV 0.38 | 5 donor eyes; 20; 3 subjects | perifovea; 8 to 20 deg | confocal; Spectralis OCTA; AOSLO | Balaratnasingam 2018; Arthur 2019 (FT) | distance from artery wall to nearest SVP capillary centreline, sampled along the artery | distance from artery edge to the centre of the nearest capillary on the superficial slab |
| 31 | Capillary-free zone beside veins | none prominent (histology); 42.7 um (OCTA) | SD 14.4 | as above | | | Balaratnasingam 2018; Arthur 2019 | as 30 for veins | as 30 |
| 32 | ICP and DCP capillaries under arteries | present in all cases; OCTA shows one third of them | 1.80 +- 0.33 against 0.60 +- 0.19 per unit length | 11 histology and 16 OCTA images | perifovea | confocal against four devices | Balaratnasingam 2018 (FT) | count deep capillaries crossing the projected zone per artery length | count on the full slab |
| 33 | Diameters by order | a1 8.4, a2 10.9, a3 17.9, a4 31.5; v1 9.8, v2 12.1, v3 18.8, v4 36.7 um | SD 0.8 to 7.6 | 32 to 169 vessels | parafovea | confocal, lectin | An 2020 Fig 11 (FT) | Strahler orders upward from the DCP capillaries, mean diameter per order | |
| 34 | Arteriolar branches to SVP against ICP | 79 : 21; 78 : 22 | | 150; 422 pathways | parafovea, perifovea | confocal; high-resolution OCT | An 2020; Cabral 2022 (FT) | first capillary bed reached by each branch of an artery | |
| 35 | Arterial supply of the DCP | only from the ICP | | 150 pathways; 8; 10 eyes | parafovea | histology; OCT; AO-OCTA | An 2020; Cabral 2022; Bonnin 2024 | no DCP capillary with an upstream path that avoids the ICP | |
| 36 | Venous outflow patterns | SVP alone 34%; with ICP 19 to 30%; with ICP and DCP 13 to 18%; deep venule direct 16 to 21%; ICP alone 3 to 8%; DCP alone 1 to 4% | | 150; 459 pathways | parafovea | histology; OCT | An 2020 Fig 10; Cabral 2022 | classify each venule entering a vein by the beds it drains | |
| 37 | Connections to the large vessels | 11 per mm2; 9 +- 3 inflow, 10 +- 3 outflow per mm2 | | 16; 8 eyes | parafovea, perifovea | histology; OCT | An 2020; Cabral 2022 | count a3 and v3 segments per area | |
| 38 | Arteriole and venule pairs around the fovea | about 9; about 7 per 3x3 mm scan | | 16; 41 eyes | parafovea | histology; AngioVue | Yu 2010; Bonnin 2015 (ABS) | count arterioles and venules crossing a circle of 1.2 mm radius | count on the superficial slab |
| 39 | Arterioles feeding the terminal ring | about 2.9 | | 16 donor eyes | FAZ edge | histology | Yu 2010 (ABS) | count arterioles with a path to the ring of less than, say, 0.3 mm | |
| 40 | Path from feeding arteriole to capillary; branch order | 447 um; median order 6 | range 178 to 817; 1 to 9 | 31; 35 vessels | around the FAZ | adaptive optics | Neriyanuri 2023b Table 1 (FT) | graph distance and number of junctions from the nearest upstream vessel wider than about 10 um | |
| 41 | Segment length; tortuosity | 230 um; 1.31 | SD 128, 0.40; ranges 33 to 702, 1.06 to 2.73 | 46 segments | around the FAZ | adaptive optics | Neriyanuri 2023a Table (FT) | length between junctions; length over chord (expect a shorter mean, the sample favours long segments) | |
| 42 | Junction exponent at capillary junctions | 2.1 to 2.2 | range 0.75 to 5.84 | 33 junctions | around the FAZ | adaptive optics | Neriyanuri 2023b (FT) | x solving R0^x = R1^x + R2^x at each junction | |
| 43 | Deep draining venule | 20.5 um | SD 2.5 | 146 identified, the larger measured | perifovea | high-resolution OCT | Cabral 2022 (FT) | diameter of venules crossing the INL | |
| 44 | Between-eye spread of anatomical density | CV 0.19 to 0.24 per network; 0.16 for the sum | | 11 donor eyes | 2 mm nasal | confocal | Chan 2012 Table 2 | CV of per-eye area fraction over simulated eyes | |
| 45 | Between-eye spread of device density | CV 0.06, 0.09, 0.14 (SVP, ICP, DCP) | | 148 | 3x3 mm | AngioVue | Lavia 2019 | | CV over rendered eyes |
| 46 | Change of device density with age | -0.06 to -0.09 points per year | | 148 | 3x3 mm | AngioVue | Lavia 2019 | | slope over rendered eyes of different age (through signal strength and anatomy) |

---

## 3. Unknown or disputed, and how much it matters

1. **The true lumen of a living capillary: 4 to 5 um or 7 to 8 um.** In vivo adaptive optics says 4.3 to 5.1 um; perfusion-fixed human histology 6.9 to 8.6 um;
   macaque histology 4.1 to 5.0 um. Matters little for an OCTA image (the beam is 15 to 20 um wide and the device adds about 6 um), a lot for flow and for
   comparing with histological area fractions. Use the in vivo values for the model and the histological ones only when imitating histology.
2. **Anatomical density per plexus is known at two places only** (2 mm nasal of the fovea, 3 mm superior of the disc), in old donors, as projected area fraction;
   they disagree on which deep network is denser (IPL/sINL 19.6% against 11.3%). Everything else is device density. Matters a lot: it sets the mesh size of every
   bed. The device tables (Lavia 2020 by eccentricity, Lavia 2019 by slab) have to carry the calibration, through the instrument model.
3. **Is the DCP sparser than the ICP?** Three-slab AngioVue: DCP 31.6% against ICP 45.4% (thin custom slab). PLEX Elite: about equal (18 to 19%). Histology at
   2 mm nasal: equal within error; at 3 mm superior of the disc: DCP denser; skeleton density: DCP slightly higher (16.3 against 15.3 mm-1). The answer depends on
   slab thickness and projection removal. The model should fix anatomy from histology (roughly equal, DCP meshes larger: loop area 6900 against 5400 um2) and let
   the slab definitions reproduce the device numbers.
4. **Does the ICP merge with the DCP or end?** Campbell 2017: merge at 6 to 7 mm temporal. Lavia 2020: it thins and vanishes at 8 to 9 mm (10 mm nasally).
   Hirano 2018: still separate at 6.5 mm. Donor histology (An 2021) analyses two beds already at 6 mm from the disc centre and one at 9 mm, which conflicts with
   OCTA (two beds to 11 mm from the fovea) unless the histologists pooled thin beds. Matters for widefield images only; inside a 6 x 6 mm macular scan there are
   three beds everywhere outside the foveal slope.
5. **Layers at the edge of the FAZ.** One merged ring (Campbell 2017; An 2020) or a deep plexus that ends about 110 um further out in radius (Bonnin 2024, n 10).
   Matters for FAZ labels: the FAZ of a deep slab is larger than that of a superficial slab, and a ground-truth FAZ needs a stated definition (all beds
   projected, as Campbell recommends).
6. **Direct arterial supply of the DCP.** Histology and two in vivo tracing studies say none; Nesper 2018 shows one. Whether flow is serial or parallel follows
   from this. Matters for artery/vein labelling of deep capillaries and for any flow model, not for a static image.
7. **Size, number and regularity of the DCP vortices in humans.** Only counts of outflow pathways (about 10 per mm2) and a pig value (0.3 to 0.6 mm watersheds).
   Matters: the vortex pattern is the most recognisable feature of a deep slab. A blind comparison with real deep slabs is the only test available.
8. **Topology of the meshes**: number of sides, junction degree, branching angles, segment length distribution, per plexus. Not measured in humans (segment
   length and tortuosity only from 46 selected segments near the FAZ). Matters moderately; loop area and length density constrain it.
9. **Capillary-free zone against artery diameter.** Histology gives one range (30 to 50 um) without diameters; OCTA finds no dependence between about 80 and
   130 um and a larger value (67 um to the capillary centre); Mase 2016 reports it narrower beside first-order than second-order branches. For arterioles
   below 30 um only the statement "less pronounced" exists. The 43 um zone beside veins on OCTA is probably in part resolution (histology sees none).
10. **Capillary density against distance from arterioles and venules** (gradient across a capillary bed): described, not measured.
11. **Full capillary path length from arteriole to venule; spacing of arterioles and venules outside the macula**: not found.
12. **RPC map**: no quantitative two-dimensional map could be opened; extent along the arcades and toward the fovea from one abstract (Mase 2016). Length of
    single RPCs not found. Human depth distribution within the NFL not found (macaque only).
13. **Shrinkage**: none of the histological papers states a correction. Flat mounts compress depth (NFL stacks of 5 to 30 um in Yu 2015; Scoles 2009).
    Histological depths should not be used; OCT depths should.
14. **Age**: device density falls with age, donor histology shows no fall. Signal strength confounds. A simulation of healthy adults can leave anatomy
    constant with age and let the instrument model carry the effect, and say so.
15. **Ancestry and FAZ size**: reported differences, read here only second-hand.
16. **Numbers read through the page-reading tool** (FT-w: Tam 2010, Dubis 2012, Chui 2014, Wang 2011, Rosen 2019, Heidarzadeh 2024) should be checked against
    the papers by a person before they become test thresholds.

---

## 4. Remembered, not verified

Values and statements that I recall but could not open in this session. None of them is used above.

- Henkind 1967: RPCs described as unusually long capillaries (of the order of a millimetre) reaching several disc diameters along the arcades and sparing the
  macula; the quantitative statements of that paper were not read.
- Snodderly, Weinhaus and Choi 1992 (macaque), body of the paper: number of capillary planes and percentage of retinal area covered by capillaries by
  eccentricity (figures of roughly 40 to 60%), and the widths of capillary-free zones around arteries; only the abstract was read.
- Michaelson, and Wise, Dollery and Henkind (The Retinal Circulation): periarterial capillary-free zone of up to about 100 to 120 um around the largest
  arteries near the disc, narrowing along the arterial tree.
- Iwasaki and Inomata 1986: the capillaries at the FAZ edge form a single layer and become two- and three-layered within a few hundred micrometres as the
  inner retina thickens.
- Samara and colleagues 2015: superficial FAZ about 0.27 mm2 and deep-slab FAZ about 0.5 mm2 on AngioVue, with correlation to central thickness.
- Bird and Weale 1974; Zheng and colleagues 2010; John and colleagues 2011: fluorescein angiographic FAZ diameters around 0.5 to 0.6 mm and areas around
  0.25 to 0.4 mm2.
- Histological FAZ diameters of about 0.4 to 0.5 mm in adult human flat mounts.
- An avascular strip of retina about 1 to 1.5 mm wide in front of the ora serrata.
- Mean capillary transit from arteriole to venule of several hundred micrometres to about a millimetre, by analogy with brain cortex; no retinal source.
- Popovic and colleagues 2011 (dual-conjugate adaptive optics): capillary density and loop sizes at the FAZ edge.
- Polyak's zone radii were taken from Lavia 2020 (verified there), not from Polyak.
- The detection limit "0.03 mm/s" of OCTA quoted by Mo 2016 is second-hand; the real floor depends on the interscan time.

---

## 5. What follows for the model

1. **Four labelled beds with a map of where each exists.** SVP everywhere outside the FAZ. DCP everywhere outside a FAZ that is about 0.1 mm larger in radius.
   ICP from the foveal slope to an oval limit (about 8 mm temporal, 8.5 superior, 7 inferior, 10 nasal of the fovea), its density tapering from 2 mm outward.
   RPC layer only where the NFL is thick: a ring at the disc, along both arcades to about 7 to 8 mm, the nasal macula, not within about 0.9 mm of the fovea;
   its density and its number of stacked capillaries should follow the model's NFL thickness (spacing 30 to 42 um at the disc, slope -0.065 um per um of NFL).
2. **Depth from layer boundaries, not from fixed numbers.** Put the SVP in the GCL, the ICP at the IPL/INL border, the DCP at the INL/OPL border of a layer
   thickness model, and check against the OCTA depths (67 / 115 / 157 um below the ILM at 1 mm; ICP to DCP shrinking to about 20 to 25 um by 7 to 8 mm). Arteries
   and veins in the SVP, arteries slightly more superficial than veins; SVP and ICP are slabs with thickness and vertical segments, the DCP is one plane.
3. **Three different mesh generators.** SVP: a lattice between interdigitating arterioles and venules, arcuate around the FAZ, with a capillary-free zone
   beside arteries. ICP: tortuous, few closed loops, many vertical links to the SVP. DCP: planar polygonal mesh with larger loops (about 6900 um2 against
   about 4000 um2 in the SVP) whose capillaries converge on collecting venules about 0.3 mm apart that rise to the nearest vein; continuous across vortices.
4. **Connectivity rules that both histology and in vivo tracing support.** About 10 arteriolar branches and 10 collecting venules per mm2; four fifths of the
   arteriolar branches enter the SVP, one fifth dives to the ICP; the DCP is fed from the ICP only; every bed drains upward (one third of the venules drain
   the SVP alone, about one fifth form in the deep beds). Diameters by order from An 2020 scaled to in vivo size.
5. **Capillary calibre from the in vivo distribution** (about 5 um, SD 1 um, 3 to 8 um), the same in all beds, slightly wider in the far periphery. The
   instrument model, not the anatomy, makes capillaries 11 to 20 um wide in the image.
6. **The FAZ as a sampled trait tied to the foveal pit.** Area right-skewed with mean about 0.25 to 0.28 mm2 (superficial projection) and SD 0.10; larger in
   women; set by the radius at which the model's inner retina reaches 60 to 70 um, so that it correlates with central thickness (r about -0.75) without being
   imposed; outline irregular (acircularity 1.1 to 1.2, axis ratio 1.19 +- 0.12, orientation uniform); fellow eyes share the area (R2 0.88) and not the shape.
   Capillary density reaches its plateau about 0.4 mm outside the edge.
7. **Capillary-free zone**: about 30 to 50 um beside arteries in the SVP only, tapering to little beside arterioles of 8 to 15 um, none beside veins; ICP and DCP
   pass under the arteries. The instrument model should then produce the wider zone and the false deep zone seen on OCTA by itself (shadow and projection
   removal under a large vessel); if it does not, that is a finding about the instrument model.
8. **Two sets of targets, never mixed.** Anatomy (table rows 5 to 12, 30, 33 to 44) is tested on the graph. Device numbers (rows 13 to 19 and the FAZ rows) are
   tested on rendered images treated as the papers treated theirs, per device: slab limits, projection removal, masking of large vessels, binarisation, scan
   size and sampling all change them by more than the spread between people. A simulated eye must be scaled in millimetres on the retina, and a rendered
   image must record the axial length it assumes.
9. **Between-eye variation**: an eye-level density factor with CV near 0.2 in anatomy; it should come out as CV 0.06 to 0.14 in device density if the
   instrument model saturates as real devices do.
10. **Where to spend validation effort**: the deep slab (vortex pattern, no human numbers) and the ICP (anatomy poorly constrained) need blind comparison
    with real images; the SVP and the FAZ have enough numbers for a scorecard.

---

## 6. Sources

Retrieved through PubMed, PubMed Central, Europe PMC and one university repository. The label in brackets says how each was read. Citations follow
the bibliographic records of Europe PMC.

1. An D, Balaratnasingam C, Heisler M, Francke A, Ju M, McAllister IL, Sarunic M, Yu DY. 2018. Quantitative comparisons between optical coherence tomography angiography and matched histology in the human eye. Exp Eye Res 170:13-19. PMID 29448042. <https://doi.org/10.1016/j.exer.2018.02.006> (abstract)
2. An D, Pulford R, Morgan WH, Yu DY, Balaratnasingam C. 2021. Associations Between Capillary Diameter, Capillary Density, and Microaneurysms in Diabetic Retinopathy: A High-Resolution Confocal Microscopy Study. Transl Vis Sci Technol 10(2):6. PMID 34003893. <https://doi.org/10.1167/tvst.10.2.6> (full text)
3. An D, Yu P, Freund KB, Yu DY, Balaratnasingam C. 2020. Three-Dimensional Characterization of the Normal Human Parafoveal Microvasculature Using Structural Criteria and High-Resolution Confocal Microscopy. Invest Ophthalmol Vis Sci 61(10):3. PMID 32749461. <https://doi.org/10.1167/iovs.61.10.3> (full text)
4. Arend O, Wolf S, Jung F, et al. 1991; Bresnick GH, et al. 1984; Laatikainen L, Larinkari J. 1977 (fluorescein angiographic FAZ sizes, as tabulated in Tam 2010, Table 1). <https://pmc.ncbi.nlm.nih.gov/articles/PMC2868418/> (secondary)
5. Arthur E, Elsner AE, Sapoznik KA, Papay JA, Muller MS, Burns SA. 2019. Distances From Capillaries to Arterioles or Venules Measured Using OCTA and AOSLO. Invest Ophthalmol Vis Sci 60(6):1833-1844. PMID 31042789. <https://doi.org/10.1167/iovs.18-25294> (full text)
6. Balaratnasingam C, An D, Sakurada Y, Lee CS, Lee AY, McAllister IL, Freund KB, Sarunic M, Yu DY. 2018. Comparisons Between Histology and Optical Coherence Tomography Angiography of the Periarterial Capillary-Free Zone. Am J Ophthalmol 189:55-64. PMID 29470970. <https://doi.org/10.1016/j.ajo.2018.02.007> (full text)
7. Bedggood P, Ding Y, Metha A. 2024. Changes to the shape, orientation and packing of red cells as a function of retinal capillary size. Biomed Opt Express 15(2):558-578. PMID 38404337. <https://doi.org/10.1364/BOE.511093> (full text)
8. Bonnin S, Gocho K, Norberg N, Gofas E, Lejoyeux R, Chaumette C, Grieve K, Couturier A, Paques M. 2024. Spatially resolved imaging of human macular capillaries using adaptive optics-enhanced optical coherence tomography angiography. Sci Rep 14(1):15540. PMID 38969668. <https://doi.org/10.1038/s41598-024-65534-y> (full text)
9. Bonnin S, Mané V, Couturier A, Julien M, Paques M, Tadayoni R, Gaudric A. 2015. NEW INSIGHT INTO THE MACULAR DEEP VASCULAR PLEXUS IMAGED BY OPTICAL COHERENCE TOMOGRAPHY ANGIOGRAPHY. Retina 35(11):2347-2352. PMID 26469532. <https://doi.org/10.1097/IAE.0000000000000839> (abstract)
10. Cabral D, Fradinho AC, Pereira T, Ramakrishnan MS, Bacci T, An D, Tenreiro S, Seabra MC, Balaratnasingam C, Freund KB. 2022. Macular Vascular Imaging and Connectivity Analysis Using High-Resolution Optical Coherence Tomography. Transl Vis Sci Technol 11(6):2. PMID 35648637. <https://doi.org/10.1167/tvst.11.6.2> (full text)
11. Cabral D, Pereira T, Ledesma-Gil G, Rodrigues C, Coscas F, Sarraf D, Freund KB. 2020. Volume Rendering of Dense B-Scan Optical Coherence Tomography Angiography to Evaluate the Connectivity of Macular Blood Flow. Invest Ophthalmol Vis Sci 61(6):44. PMID 32561927. <https://doi.org/10.1167/iovs.61.6.44> (full text)
12. Campbell JP, Zhang M, Hwang TS, Bailey ST, Wilson DJ, Jia Y, Huang D. 2017. Detailed Vascular Anatomy of the Human Retina by Projection-Resolved Optical Coherence Tomography Angiography. Sci Rep 7:42201. PMID 28186181. <https://doi.org/10.1038/srep42201> (full text)
13. Chan G, Balaratnasingam C, Xu J, Mammo Z, Han S, Mackenzie P, Merkur A, Kirker A, Albiani D, Sarunic MV, Yu DY. 2015. In vivo optical imaging of human retinal capillary networks using speckle variance optical coherence tomography with quantitative clinico-histological correlation. Microvasc Res 100:32-39. PMID 25917012. <https://doi.org/10.1016/j.mvr.2015.04.006> (abstract)
14. Chan G, Balaratnasingam C, Yu PK, Morgan WH, McAllister IL, Cringle SJ, Yu DY. 2012. Quantitative morphometry of perifoveal capillary networks in the human retina. Invest Ophthalmol Vis Sci 53(9):5502-5514. PMID 22815351. <https://doi.org/10.1167/iovs.12-10265> (full text)
15. Chandrasekera E, An D, McAllister IL, Yu DY, Balaratnasingam C. 2018. Three-Dimensional Microscopy Demonstrates Series and Parallel Organization of Human Peripapillary Capillary Plexuses. Invest Ophthalmol Vis Sci 59(11):4327-4344. PMID 30193305. <https://doi.org/10.1167/iovs.18-24105> (abstract)
16. Chen FK, Menghini M, Hansen A, Mackey DA, Constable IJ, Sampson DM. 2018. Intrasession Repeatability and Interocular Symmetry of Foveal Avascular Zone and Retinal Vessel Density in OCT Angiography. Transl Vis Sci Technol 7(1):6. PMID 29367891. <https://doi.org/10.1167/tvst.7.1.6> (abstract)
17. Chui TY, VanNasdale DA, Elsner AE, Burns SA. 2014. The association between the foveal avascular zone and retinal thickness. Invest Ophthalmol Vis Sci 55(10):6870-6877. PMID 25270194. <https://doi.org/10.1167/iovs.14-15446> (full text)
18. Chui TY, Zhong Z, Song H, Burns SA. 2012. Foveal avascular zone and its relationship to foveal pit shape. Optom Vis Sci 89(5):602-610. PMID 22426172. <https://doi.org/10.1097/OPX.0b013e3182504227> (full text)
19. Coscas F, Sellam A, Glacet-Bernard A, Jung C, Goudot M, Miere A, Souied EH. 2016. Normative Data for Vascular Density in Superficial and Deep Capillary Plexuses of Healthy Adults Assessed by Optical Coherence Tomography Angiography. Invest Ophthalmol Vis Sci 57(9):OCT211-23. PMID 27409475. <https://doi.org/10.1167/iovs.15-18793> (abstract)
20. Dubis AM, Hansen BR, Cooper RF, Beringer J, Dubra A, Carroll J. 2012. Relationship between the foveal avascular zone and foveal pit morphology. Invest Ophthalmol Vis Sci 53(3):1628-1636. PMID 22323466. <https://doi.org/10.1167/iovs.11-8488> (full text)
21. Fouquet S, Vacca O, Sennlaub F, Paques M. 2017. The 3D Retinal Capillary Circulation in Pigs Reveals a Predominant Serial Organization. Invest Ophthalmol Vis Sci 58(13):5754-5763. PMID 29114842. <https://doi.org/10.1167/iovs.17-22097> (abstract)
22. Garrity ST, Iafe NA, Phasukkijwatana N, Chen X, Sarraf D. 2017. Quantitative Analysis of Three Distinct Retinal Capillary Plexuses in Healthy Eyes Using Optical Coherence Tomography Angiography. Invest Ophthalmol Vis Sci 58(12):5548-5555. PMID 29075766. <https://doi.org/10.1167/iovs.17-22036> (abstract)
23. Heidarzadeh HR, Abrishami M, Ebrahimi Miandehi E, Shoeibi N, Ansari Astaneh MR, Hosseini SM, Abrishami M, Eslami S, Bolouki A. 2024. The central retina vessel density and foveal avascular zone values of 792 healthy adults using optical coherence tomography angiography. Eye (Lond) 38(18):3434-3442. PMID 39289520. <https://doi.org/10.1038/s41433-024-03320-w> (full text)
24. Henkind P. 1967. Radial peripapillary capillaries of the retina. I. Anatomy: human and comparative. Br J Ophthalmol 51(2):115-123. PMID 4959937. <https://doi.org/10.1136/bjo.51.2.115> (secondary)
25. Hirano T, Chanwimol K, Weichsel J, Tepelus T, Sadda S. 2018. Distinct Retinal Capillary Plexuses in Normal Eyes as Observed in Optical Coherence Tomography Angiography Axial Profile Analysis. Sci Rep 8(1):9380. PMID 29925927. <https://doi.org/10.1038/s41598-018-27536-5> (full text)
26. Iafe NA, Phasukkijwatana N, Chen X, Sarraf D. 2016. Retinal Capillary Density and Foveal Avascular Zone Area Are Age-Dependent: Quantitative Analysis Using Optical Coherence Tomography Angiography. Invest Ophthalmol Vis Sci 57(13):5780-5787. PMID 27792812. <https://doi.org/10.1167/iovs.16-20045> (abstract)
27. Krawitz BD, Mo S, Geyman LS, Agemy SA, Scripsema NK, Garcia PM, Chui TYP, Rosen RB. 2017. Acircularity index and axis ratio of the foveal avascular zone in diabetic eyes and healthy controls measured by optical coherence tomography angiography. Vision Res 139:177-186. PMID 28212983. <https://doi.org/10.1016/j.visres.2016.09.019> (abstract)
28. Lavia C, Bonnin S, Maule M, Erginay A, Tadayoni R, Gaudric A. 2019. VESSEL DENSITY OF SUPERFICIAL, INTERMEDIATE, AND DEEP CAPILLARY PLEXUSES USING OPTICAL COHERENCE TOMOGRAPHY ANGIOGRAPHY. Retina 39(2):247-258. PMID 30550527. <https://doi.org/10.1097/IAE.0000000000002413> (full text)
29. Lavia C, Mecê P, Nassisi M, Bonnin S, Marie-Louise J, Couturier A, Erginay A, Tadayoni R, Gaudric A. 2020. Retinal Capillary Plexus Pattern and Density from Fovea to Periphery Measured in Healthy Eyes with Swept-Source Optical Coherence Tomography Angiography. Sci Rep 10(1):1474. PMID 32001769. <https://doi.org/10.1038/s41598-020-58359-y> (full text)
30. Li Q, Gong P, Ho PH, Kennedy BF, Mackey DA, Chen FK, Charng J. 2022. Evaluating Distribution of Foveal Avascular Zone Parameters Corrected by Lateral Magnification and Their Associations with Retinal Thickness. Ophthalmol Sci 2(2):100134. PMID 36249684. <https://doi.org/10.1016/j.xops.2022.100134> (full text)
31. Linderman R, Salmon AE, Strampe M, Russillo M, Khan J, Carroll J. 2017. Assessing the Accuracy of Foveal Avascular Zone Measurements Using Optical Coherence Tomography Angiography: Segmentation and Scaling. Transl Vis Sci Technol 6(3):16. PMID 28616362. <https://doi.org/10.1167/tvst.6.3.16> (full text)
32. Linderman RE, Muthiah MN, Omoba SB, Litts K, Tarima S, Visotcky A, Kim JE, Carroll J. 2018. Variability of Foveal Avascular Zone Metrics Derived From Optical Coherence Tomography Angiography Images. Transl Vis Sci Technol 7(5):20. PMID 30280005. <https://doi.org/10.1167/tvst.7.5.20> (full text)
33. Liu M, Fujiwara A, Morizane Y, Kawasaki R, Kimura S, Morizane-Hosokawa M, Shiode Y, Hirano M, Doi S, Toshima S, Takahashi K, Hosogi M, Ma X, Shiraga F. 2020. Interocular symmetry of the foveal avascular zone area in healthy eyes: a swept-source optical coherence tomography angiography study. Jpn J Ophthalmol 64(2):171-179. PMID 32016665. <https://doi.org/10.1007/s10384-020-00719-2> (abstract)
34. Magrath GN, Say EAT, Sioufi K, Ferenczy S, Samara WA, Shields CL. 2017. VARIABILITY IN FOVEAL AVASCULAR ZONE AND CAPILLARY DENSITY USING OPTICAL COHERENCE TOMOGRAPHY ANGIOGRAPHY MACHINES IN HEALTHY EYES. Retina 37(11):2102-2111. PMID 27997512. <https://doi.org/10.1097/IAE.0000000000001458> (abstract)
35. Mammo Z, Balaratnasingam C, Yu P, Xu J, Heisler M, Mackenzie P, Merkur A, Kirker A, Albiani D, Freund KB, Sarunic MV, Yu DY. 2015. Quantitative Noninvasive Angiography of the Fovea Centralis Using Speckle Variance Optical Coherence Tomography. Invest Ophthalmol Vis Sci 56(9):5074-5086. PMID 26237197. <https://doi.org/10.1167/iovs.15-16773> (abstract)
36. Mase T, Ishibazawa A, Nagaoka T, Yokota H, Yoshida A. 2016. Radial Peripapillary Capillary Network Visualized Using Wide-Field Montage Optical Coherence Tomography Angiography. Invest Ophthalmol Vis Sci 57(9):OCT504-10. PMID 27454659. <https://doi.org/10.1167/iovs.15-18877> (abstract)
37. McLeod D. 2010. Krogh cylinders in retinal development, panretinal hypoperfusion and diabetic retinopathy. Acta Ophthalmol 88(8):817-835. PMID 20064121. <https://doi.org/10.1111/j.1755-3768.2009.01796.x> (abstract)
38. Mendis KR, Balaratnasingam C, Yu P, Barry CJ, McAllister IL, Cringle SJ, Yu DY. 2010. Correlation of histologic and clinical images to determine the diagnostic value of fluorescein angiography for studying retinal capillary detail. Invest Ophthalmol Vis Sci 51(11):5864-5869. PMID 20505200. <https://doi.org/10.1167/iovs.10-5333> (abstract)
39. Mo S, Krawitz B, Efstathiadis E, Geyman L, Weitz R, Chui TY, Carroll J, Dubra A, Rosen RB. 2016. Imaging Foveal Microvasculature: Optical Coherence Tomography Angiography Versus Adaptive Optics Scanning Light Ophthalmoscope Fluorescein Angiography. Invest Ophthalmol Vis Sci 57(9):OCT130-40. PMID 27409463. <https://doi.org/10.1167/iovs.15-18932> (full text)
40. Muraoka Y, Uji A, Ishikura M, Iida Y, Ooto S, Tsujikawa A. 2018. Segmentation of the Four-Layered Retinal Vasculature Using High-Resolution Optical Coherence Tomography Angiography Reveals the Microcirculation Unit. Invest Ophthalmol Vis Sci 59(15):5847-5853. PMID 30535425. <https://doi.org/10.1167/iovs.18-25301> (abstract)
41. Neriyanuri S, Bedggood P, Symons RCA, Metha A. 2023. Mapping the human parafoveal vascular network to understand flow variability in capillaries. PLoS One 18(10):e0292962. PMID 37831712. <https://doi.org/10.1371/journal.pone.0292962> (full text)
42. Neriyanuri S, Bedggood P, Symons RCA, Metha AB. 2023. Flow Heterogeneity and Factors Contributing to the Variability in Retinal Capillary Blood Flow. Invest Ophthalmol Vis Sci 64(10):15. PMID 37450310. <https://doi.org/10.1167/iovs.64.10.15> (full text)
43. Nesper PL, Fawzi AA. 2018. Human Parafoveal Capillary Vascular Anatomy and Connectivity Revealed by Optical Coherence Tomography Angiography. Invest Ophthalmol Vis Sci 59(10):3858-3867. PMID 30073360. <https://doi.org/10.1167/iovs.18-24710> (full text)
44. Provis JM, Dubis AM, Maddess T, Carroll J. 2013. Adaptation of the central retina for high acuity vision: cones, the fovea and the avascular zone. Prog Retin Eye Res 35:63-81. PMID 23500068. <https://doi.org/10.1016/j.preteyeres.2013.01.005> (secondary)
45. Rosen RB, Andrade Romo JS, Krawitz BD, Mo S, Fawzi AA, Linderman RE, Carroll J, Pinhas A, Chui TYP. 2019. Earliest Evidence of Preclinical Diabetic Retinopathy Revealed Using Optical Coherence Tomography Angiography Perfused Capillary Density. Am J Ophthalmol 203:103-115. PMID 30689991. <https://doi.org/10.1016/j.ajo.2019.01.012> (full text)
46. Sampson DM, Gong P, An D, Menghini M, Hansen A, Mackey DA, Sampson DD, Chen FK. 2017. Axial Length Variation Impacts on Superficial Retinal Vessel Density and Foveal Avascular Zone Area Measurements Using Optical Coherence Tomography Angiography. Invest Ophthalmol Vis Sci 58(7):3065-3072. PMID 28622398. <https://doi.org/10.1167/iovs.17-21551> (abstract)
47. Scoles D, Gray DC, Hunter JJ, Wolfe R, Gee BP, Geng Y, Masella BD, Libby RT, Russell S, Williams DR, Merigan WH. 2009. In-vivo imaging of retinal nerve fiber layer vasculature: imaging histology comparison. BMC Ophthalmol 9:9. PMID 19698151. <https://doi.org/10.1186/1471-2415-9-9> (full text)
48. Shahlaee A, Pefkianaki M, Hsu J, Ho AC. 2016. Measurement of Foveal Avascular Zone Dimensions and its Reliability in Healthy Eyes Using Optical Coherence Tomography Angiography. Am J Ophthalmol 161:50-5.e1. PMID 26423672. <https://doi.org/10.1016/j.ajo.2015.09.026> (abstract)
49. Shiihara H, Terasaki H, Sonoda S, Kakiuchi N, Shinohara Y, Tomita M, Sakamoto T. 2018. Objective evaluation of size and shape of superficial foveal avascular zone in normal subjects by optical coherence tomography angiography. Sci Rep 8(1):10143. PMID 29973663. <https://doi.org/10.1038/s41598-018-28530-7> (full text)
50. Snodderly DM, Weinhaus RS, Choi JC. 1992. Neural-vascular relationships in central retina of macaque monkeys (Macaca fascicularis). J Neurosci 12(4):1169-1193. PMID 1556592. <https://doi.org/10.1523/JNEUROSCI.12-04-01169.1992> (abstract)
51. Snodderly DM, Weinhaus RS. 1990. Retinal vasculature of the fovea of the squirrel monkey, Saimiri sciureus: three-dimensional architecture, visual screening, and relationships to the neuronal layers. J Comp Neurol 297(1):145-163. PMID 2376631. <https://doi.org/10.1002/cne.902970111> (abstract)
52. Tam J, Martin JA, Roorda A. 2010. Noninvasive visualization and analysis of parafoveal capillaries in humans. Invest Ophthalmol Vis Sci 51(3):1691-1698. PMID 19907024. <https://doi.org/10.1167/iovs.09-4483> (full text)
53. Tam J, Tiruveedhula P, Roorda A. 2011. Characterization of single-file flow through human retinal parafoveal capillaries using an adaptive optics scanning laser ophthalmoscope. Biomed Opt Express 2(4):781-793. PMID 21483603. <https://doi.org/10.1364/BOE.2.000781> (full text)
54. Tan PE, Balaratnasingam C, Xu J, Mammo Z, Han SX, Mackenzie P, Kirker AW, Albiani D, Merkur AB, Sarunic MV, Yu DY. 2015. Quantitative Comparison of Retinal Capillary Images Derived By Speckle Variance Optical Coherence Tomography With Histology. Invest Ophthalmol Vis Sci 56(6):3989-3996. PMID 26098464. <https://doi.org/10.1167/iovs.14-15879> (abstract)
55. Tan PE, Yu PK, Balaratnasingam C, Cringle SJ, Morgan WH, McAllister IL, Yu DY. 2012. Quantitative confocal imaging of the retinal microvasculature in the human retina. Invest Ophthalmol Vis Sci 53(9):5728-5736. PMID 22836777. <https://doi.org/10.1167/iovs.12-10017> (full text)
56. Wang Q, Kocaoglu OP, Cense B, Bruestle J, Jonnal RS, Gao W, Miller DT. 2011. Imaging retinal capillaries using ultrahigh-resolution optical coherence tomography and adaptive optics. Invest Ophthalmol Vis Sci 52(9):6292-6299. PMID 21245397. <https://doi.org/10.1167/iovs.10-6424> (full text)
57. Weinhaus RS, Burke JM, Delori FC, Snodderly DM. 1995. Comparison of fluorescein angiography with microvascular anatomy of macaque retinas. Exp Eye Res 61(1):1-16. PMID 7556462. <https://doi.org/10.1016/s0014-4835(95)80053-0> (abstract)
58. Yu PK, Balaratnasingam C, Cringle SJ, McAllister IL, Provis J, Yu DY. 2010. Microstructure and network organization of the microvasculature in the human macula. Invest Ophthalmol Vis Sci 51(12):6735-6743. PMID 20688746. <https://doi.org/10.1167/iovs.10-5415> (abstract)
59. Yu PK, Balaratnasingam C, Xu J, Morgan WH, Mammo Z, Han S, Mackenzie P, Merkur A, Kirker A, Albiani D, Sarunic MV, Yu DY. 2015. Label-Free Density Measurements of Radial Peripapillary Capillaries in the Human Retina. PLoS One 10(8):e0135151. PMID 26252395. <https://doi.org/10.1371/journal.pone.0135151> (full text)
60. Yu PK, Cringle SJ, Yu DY. 2014. Correlation between the radial peripapillary capillaries and the retinal nerve fibre layer in the normal human retina. Exp Eye Res 129:83-92. PMID 25447563. <https://doi.org/10.1016/j.exer.2014.10.020> (abstract)
61. Yu PK, Mammo Z, Balaratnasingam C, Yu DY. 2018. Quantitative Study of the Macular Microvasculature in Human Donor Eyes. Invest Ophthalmol Vis Sci 59(1):108-116. PMID 29332122. <https://doi.org/10.1167/iovs.17-22542> (abstract)
