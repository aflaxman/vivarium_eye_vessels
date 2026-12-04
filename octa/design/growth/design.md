# Capillary beds and vessel depth, grown as development grows them (design "growth")

The node table of an eye stays as it is. From the growth state and the node table a new structure is made for one field (centre, side): the capillary beds, the depth of every vessel, the flow. The order of events is that of the developing retina: the trees are there; a primitive plexus fills each vascular plane where the layers of that eye have room for it; cells that need no capillary stay empty; vessels dive between the planes; then flow decides what stays. Prototype: `proto/` (3,900 lines). Numbers are measured on the prototype unless a source is named. Lengths are mm; depths are below the inner limiting membrane (ILM).

## 1. The layer model

`Layers(anat, seed)` gives at any place the thickness of the nerve fibre layer (NFL), ganglion cell layer (GCL), inner plexiform (IPL), inner nuclear (INL) and outer plexiform layer (OPL) and of the outer retina; boundaries are their running sum. The instrument takes its slabs from the same object.

- **Inner layers.** `t_L = P_L(r_e) * R_L(r, theta) * f`, with `r_e = hypot(x, 1.10 y)` (the layers reach further horizontally). Plateau `P_L = far + (peak - far) exp(-(max(r_e - r_peak, 0) / w)^2)` with (far, peak um; r_peak, w mm): GCL (12, 58; 0.90, 1.80), IPL (28.5, 44.5; 1.00, 0.95), INL (30, 40.5; 0.90, 1.50; thinner by 42 % between 6.0 and 8.6 mm), OPL (26, 33.5; 0.80, 1.20). Fitted to the sector means of Najeeb 2022 outside the centre (each layer within 6 um, the NFL within 7 um).
- **Pit.** `R_L = 1 - exp(-(c_L r / r_h(theta))^p)`, c = 0.92, 0.97, 1.06, 1.25 (outer layers reach nearer the centre), p = 1.8 (log SD 0.12). `r_h(theta)` is solved in 721 directions so that the inner retina (ILM to the OPL outer border) has the edge thickness of this eye, 67 +- 9 um (Chui 2014), exactly on the smooth outline of its capillary-free zone. A larger zone is therefore a wider pit. Outer retina: `130 + 25 exp(-(r/2)^2) + (C - 155) exp(-(r / 0.87 r_h)^1.6)`, C = 228 +- 17 um.
- **NFL.** A closed form of the distance s from the disc centre and of the fibre label psi (the angle at which the bundle through a place leaves the disc, from a source at the disc and a sink at (-8, 0)): `[10 + (far - 10) exp(-(s - 1.7)/12) / (1 + exp((s - 8.2)/1.0)) + (ring - far) exp(-(s - 1.7)/1.0)]`, ring = 75 + 90 h, far = 42 + 14 h, h = exp(-((psi - 70)/28)^2) (the arcades); times `1 - exp(-(r/1.40)^1.27)` (nothing at the fovea) and a thinning of one half along the temporal raphe.
- **Outline of the zone.** `rho(theta) = min(q S(theta), 0.93) * rho_engine(theta)`: inside the zone that the engine keeps free of arterioles, with q = 0.683 (log SD 0.135) and `S = 1 + sum_{n=3..10} a_n cos(n theta + phi_n)`, a_n = 0.36 lambda (0.4 to 1) / n, lambda log SD 0.45. The oval is the engine's. The pit follows harmonics up to 4; the finer ones are the capillaries' own.
- **Depth of the beds.** NFL bed: one sheet at 0.62 of the layer, two (above 62 um) at 0.38 and 0.78, three (above 125 um) at 0.27, 0.55, 0.83. Superficial bed (SVP): `NFL + k GCL`, k = 0.93 where the GCL is 24 um or more, 0.50 where it is a single row (12 um), wavy by 0.22. Intermediate bed (ICP): the IPL/INL border, wavy by 5 um. Deep bed (DCP): the INL/OPL border, wavy by 1.5 um.
- **Where each bed exists.** NFL bed where the NFL exceeds 17.9 um (Jia 2017): round the disc and along the arcades, four beds; none nearer the fovea than 0.91 +- 0.09 mm. SVP everywhere outside the outline. ICP from 0.07 mm outside the outline to an oval (centre (1.05, 0.75), semi-axes 8.95 x 7.75 mm) on which it thins to 0.63, 0.26, 0.10 and 0 of its plateau at 0.56, 0.77, 1.0 and 1.25 oval radii (Lavia 2020). DCP from 0.11 mm outside (Bonnin 2024). At the edge of the zone there is one ring, at the level of the SVP.
- **Wide vessels.** Where a vessel reaches below the level of the SVP, the layer that holds it is thicker by that much and every bed below lies deeper by the same; each node carries this amount (`lowered`).

## 2. The beds

**Primitive plexus (SVP, ICP, DCP).** Capillaries run along the borders of cells of oxygen demand: the plexus is the honeycomb (Voronoi edges) between cell centres. Centres are chosen from a tissue-fixed jittered lattice (spacing 23 um, at absolute coordinates) by a hard-core rule: no centre within `0.70 / sqrt(n)` of another, the one of higher tissue-fixed priority stays, two passes. n follows from the adult length per area: `L = L0 * fall(eccentricity) * edge * density trait`, L0 = 28 / 26 / 22.5 mm/mm2, a honeycomb of n cells having 1.945 sqrt(n) of length, plus an excess of 7 / 9 / 10 % for remodelling. fall is Lavia's (SVP 1, 0.78, 0.49, 0.36 at 2.5, 4, 8, 10 mm; DCP 0.96, 0.83, 0.64 at 4, 8, 10 mm); edge is 0.5 / 0.4 / 0.5 at the zone, complete where the inner retina is 40 um thicker. Round the fovea the cells are long toward its centre (gap times 1.5 / 1.3 / 1.3 along the radius, divided by it across; none 0.7 mm out).

**Empty cells.** A cell inside the outline, beyond the end of its bed or, in the SVP only, with its centre in the oxygen sleeve of an artery (38 um from the wall, log SD 0.20 between eyes, rising from nothing at 8 um of lumen to full at 26 um) holds no capillary; the plexus runs along its border. That makes the capillary-free zone, and, with two rows of cells set along the outline (pitch 58 um), the terminal ring.

**NFL bed.** Sprouts start at tissue-fixed places, are 0.25 to 0.70 mm long and are traced along the nerve fibres in 20 um steps. Length per area `30 (1 - exp(-(NFL - 17.9)/24))` mm/mm2, shared among the sheets; no two of a sheet nearer side by side than 0.48 of their mean spacing (three passes). Neighbours join about every 125 um; ends and a place every 0.3 mm join the SVP.

**Lumens.** A capillary has 6.0 um times the caliber trait of the engine, times a log-normal spread of 0.14 (part smooth over 0.08 to 0.25 mm, part per capillary). A vessel of a bed that carries more than 20 pL/s is wider by (flow / 20 pL/s)^0.30 on the arteriolar and ^0.36 on the venular side, to at most 17 um; widened to 8 um or more it is labelled arteriole or venule. Terminal arterioles 8.4 +- 0.8, feeding sprouts 10.9, venules of the ICP 10.5 +- 1.2, converging venules of the DCP 9.8 +- 0.9, collecting venules 18.8 +- 4.0 um but no wider than the venule they enter (An 2020).

**Ties to the trees.**
- *Feeding.* Every arterial node of the node table that carries tissue sites is a candidate; of two within `0.62 / sqrt(32 * trait)` mm the one of higher priority opens into the beds (twig ends first) and takes the flow of the others (22 places per mm2 in the parafovea). A pathway is what hangs on the first vessel under 15 um. 21 % of pathways dive straight to the ICP; the others send a sprout into the SVP, and 90 % of those go on down to the ICP.
- *Deep bed.* Fed only by terminal arterioles from the ICP: two per place where an arteriole has landed, within 0.11 mm, not within 0.10 mm of a collecting venule.
- *Draining.* Venous nodes with sites, no nearer than 0.108 mm to a feeding place, thinned the same way (11.1 +- 0.9 per mm2). Each takes up beds by a tissue-fixed draw with the shares of An 2020 and Cabral 2022 (SVP alone 33 %, SVP+ICP 24.5 %, all three 15.5 %, ICP+DCP 18.5 %, ICP 5.5 %, DCP 2.5 %, SVP+DCP 0.5 %). SVP: the two nearest junctions join the venule. DCP: a collecting venule rises from the nearest junction through the level of the ICP; the junctions next but one send it a short venule each (the vortex; 3.8 +- 0.6 per mm2). ICP: venules into the collecting venule, or up.
- *Between beds.* Capillary links between SVP and ICP junctions that lie within 35 um above each other, 10 per mm2.

**Finished capillaries.** Corners rounded, cubic curves in pieces of 16 um or less, a bow of up to 0.10 / 0.16 / 0.07 of the length, a tissue-fixed wander of 6 / 7 / 11 / 5.5 um.

## 3. Depth of arterioles and venules

Centre depth blends two rules by lumen D, with weight ramp(D; 12, 40 um): wide vessels lie under the ILM at `4 um + (0.62 + 0.10 [vein]) D`; thin ones at the level of the SVP, arterioles at 0.45 and venules at 0.80 of the GCL (arterioles are anterior: Nesper 2018). At a crossing the artery is on top with probability 0.78 (superotemporal), 0.70 (inferotemporal), 0.60 (nasal of the disc), by a hash of the two node ids (Feist 1992); the lower vessel dips under it over three vessel widths. No lumen leaves the retina. Capillaries pass under wide vessels (section 1).

## 4. Flow

- **Boundary conditions from the trees.** Every tissue site asks its arteriole for its demand; a feeding place injects the sum (flow given). Demand is scaled so that the eye carries 44 uL/min times caliber^3 times a spread of 0.12. Venous nodes hold the pressure of the venous tree (Poiseuille along the tree from 18 mmHg at the disc). The arterial tree (from 62 mmHg) is reported, not imposed: the terminal arteriole is a regulated source, and the step from its pressure to that of the bed is its tone.
- **Law.** Poiseuille with the in vivo viscosity of Pries and Secomb (haematocrit 0.42 in the trees, 0.36 in the beds), true length of each curved capillary.
- **What is solved.** Node pressures by a sparse direct solve: per region during remodelling, once for the whole field for the reported values.
- **Remodelling, tile by tile.** The tissue is cut into tiles of 0.5 mm at absolute places; each is remodelled with a halo of 0.4 mm and keeps the result for its own vessels. In three rounds the chains of capillaries between junctions are scored by `(flow / 20 pL/s + 0.05) / (oxygen that the other capillaries bring within 28 um)`; in each neighbourhood of 0.25 mm the lowest go, only where the bed holds more than its adult length, only between two junctions that each keep two vessels, and never two at one junction, so no blind end arises. Then capillaries under 0.5 pL/s go where the bed keeps 0.9 of its length, and flowless closed loops go. Where the tile of a vessel let it go and left a neighbour a blind end, the vessel comes back if a tile round it kept it. Removed: 4 to 5 % (SVP), 8 to 9 % (ICP), 9 % (DCP) by remodelling, 1 to 3 % for lack of flow.
- **What each vessel carries.** `flow` (mm3/s, positive from a to b, so the upstream end is known), `speed` (mean over the lumen), `arterial_side` (0 venular to 1 arteriolar, from the pressures of its region); nodes carry `pressure`.

## 5. Variation between eyes

From the engine: landmarks, the zone free of arterioles, caliber. New traits, each a standard normal cut at 2 SD from a stream of its own: zone ratio, outline lobes, edge thickness, thickness of the inner layers (log SD 0.05), central outer thickness, NFL (0.10), pit steepness, capillary density (0.10; Pinhas 2014), capillary-free zone (0.20; Arthur 2019), pathway density (0.20), flow. Not varied: age, sex, axial length; two eyes of one person are unrelated.

## 6. Randomness fixed in the tissue

Nothing draws from the engine's generator. A number is `hash(seed, stream, identity)` (splitmix64), the identity being the index of a lattice cell at absolute coordinates, a node id of the node table or a tissue site; a plexus edge is identified by the two cells it runs between. Smooth noises are plane waves keyed by (seed, stream). Every choice is a rule a place applies to its own neighbourhood (reach: cells 0.36 mm, radial capillaries 1.1 mm, remodelling one tile and its neighbours). Inside a region, nodes and vessels are put in one order by place, so its pressures are the same to the last digit whatever field asks. The network is made 1.55 mm beyond the field and saved 0.4 mm beyond it. Result: the 3 mm and the 6 mm field of eye 2001 share 42,589 of 42,589 segments to a nanometre, with the same lumens; flow differs by 3e-6 (median).

## 7. Interface

```
Layers(anat, seed, params=None)          .thickness(x, y) .boundaries(x, y) .bed_depth(bed, x, y, sheet, of)
                                         .bed_presence(x, y) .outline(theta) .nfl(x, y) .fibre_axis(x, y) .traits
capillaries(state, node_table, seed, centre, side, params=None, layer_params=None) -> nodes, segments, meta
                                         (prototype: beds.Field(...).build())
planned_zone(seed) -> area, shape        (no growth; population.py)
```

Tables are the interchange format plus: segments `role` (12 kinds of vessel), `edge` (its plexus edge), `arterial_side`, `exact`; nodes `pressure`, `tree_node`, `lowered`; meta holds the traits, the outline, feeding and draining pathways, collecting venules and crossings. A vessel between two neighbouring beds is cut in its middle and each half carries the label of its bed; label 4 is left to collecting venules.

| Parameter (of 81 + 37) | Default | Source |
|---|---|---|
| length per area NFL ceiling / SVP / ICP / DCP | 30 / 28 / 26 / 22.5 mm/mm2 | Chan 2012, Yu 2015 |
| excess of the primitive plexus | 1.07 / 1.09 / 1.10 | loop areas of Chan 2012 |
| lattice, cell gap, passes | 23 um, 0.70, 2 | assumption |
| fall with eccentricity, oval of the ICP | see 1 and 2 | Lavia 2020 |
| start outside the outline ICP / DCP | 0.07 / 0.11 mm | Wang 2011, Bonnin 2024 |
| radial stretch round the fovea | 1.5 / 1.3 / 1.3 | assumption (pictures) |
| capillary-free zone | 38 um, log SD 0.20 | Balaratnasingam 2018, Tang 2021 |
| capillary lumen, spread, widening | 6.0 um, 0.14, 0.30 / 0.36 | adaptive optics; Murray |
| NFL threshold, sheets, rise | 17.9, 62, 125, 24 um | Jia 2017; sheets assumed |
| feeding places, straight to ICP, down | 32 per mm2, 0.21, 0.9 | An 2020; 32 and 0.9 assumed |
| draining patterns, distance from feeding | see 2; 0.108 mm | An 2020, Cabral 2022; fitted |
| total flow, pressures | 44 uL/min, 62 and 18 mmHg | 12 flow studies; assumed |
| tile, halo, rounds, unperfused | 0.5, 0.4 mm, 3, 0.5 pL/s | assumption |
| zone ratio, lobes, edge thickness | 0.683, 0.36, 67 um | Linderman 2018, Chui 2014 |
| depth of wide / thin vessels, artery on top | see 3 | An 2020, Feist 1992 |

**Determinism.** Same seed, field and parameters give the same tables; unknown parameter names are to be refused as in the engine.

**Cost** (one process, machine shared): growing an eye 7 to 12 s, 235 MB (existing). Fields: 3 mm at the fovea 12 s and 336 MB (eye 2001), 17 s and 372 MB (eye 57); 6 mm 24 s CPU (36 s wall) and 511 MB; 4.5 mm on the disc 23 s CPU and 479 MB; 3 mm at 6 mm eccentricity 8 s and 246 MB. Three quarters is remodelling (255 to 480 tiles); a 3 mm field holds 74,000 segments (5 MB).

**Invariants for tests.** No vessel of a bed ends blind; every segment of the field has a flow; depth is positive; the DCP is fed by terminal arterioles only; no capillary wider than 17 um; two overlapping fields agree (above); the zone of an ungrown eye is that of the grown eye (area ratio 0.996 +- 0.012).

**Disease later.** Loss of capillaries: empty cells in a region, or a higher threshold of flow, and remodel. A larger or ragged zone: zone ratio and lobes. Vein occlusion: venous pressures of a subtree. Arteriolar narrowing: inflow of a pathway. Microaneurysms and dilation: lumens by role. All act on tissue-fixed identities: a diseased eye is its healthy eye, changed.

## 8. Measured, assumed, and how to judge the assumptions

Measured: lengths per area, loop areas, the fall with eccentricity, the end of the ICP, layer thicknesses, the zone and its edge thickness, the free zone, lumens by order, pathway counts and patterns, the share on top at crossings, total flow. Assumed, with the test that would judge each:

1. *The bed is a honeycomb with a little remodelling.* Judge: loop areas (fit) and the pictures beside real slabs. It fails on capillary length between junctions (56 um against 230) and so on flow (below).
2. *Feeding places at 22 per mm2 and 90 % going on down.* Judge: flow per capillary and its spread.
3. *Draining patterns are drawn, not grown.* Judge: only by counts, which they reproduce by construction.
4. *Depth of each bed inside its layer; three NFL sheets.* Judge: flow peaks of rendered volumes against Lavia 2020.
5. *The NFL formula* outside the measured sectors. Judge: NFL slabs on the disc field.
6. *Radial loops round the fovea, the vortex as a star.* Judge: slabs beside real ones; graders telling veins by vortices (Xu 2019).
7. *Pressures 62 and 18 mmHg, in vivo viscosity.* Judge: none in man; kept out of every decision but remodelling.

## Prototype against the targets

Eight grown eyes (2001, 57, 1 to 6) for graph measures, 220 ungrown eyes for the layer model and the zone. Full table with definitions: `measured.json`.

| Quantity | Target | Prototype | |
|---|---|---|---|
| Length per area 2 mm nasal, NFL / SVP / ICP / DCP | 21.0 / 26.9 / 23.6 / 21.7 mm/mm2 (Chan) | 24.0 / 26.7 / 24.0 / 21.4 | near |
| Lumen share of area, same | 17.4 / 22.3 / 19.6 / 18.0 % | 12.7 / 14.4 / 13.6 / 12.3 % (lumens 6.3, not 8.3 um) | misses |
| Loop area, same | 4,940 / 3,954 / 5,424 / 6,867 um2 | 4,116 / 3,429 / 6,313 / 7,505 | meets |
| Capillary lumen | 4.3 to 7.3 um in vivo | 6.5 +- 0.4; SD in an eye 0.75 | meets |
| a1 / a2 / v1-v2 / collecting | 8.4 / 10.9 / 9.8-12.1 / 18.8 um | 8.4 / 10.8 / 9.8-10.4 / 14.9 | meets |
| Capillary between junctions; length over chord | 230 um; 1.31 | 56 um; 1.03 | misses |
| Arteriolar pathways per mm2 | 11; 9 +- 3 | 8.0 branches under 15 um (trees); 22 openings | meets |
| Draining pathways per mm2 | 11; 10 +- 3 | 11.1 +- 0.9 | meets |
| Straight to the ICP; patterns of drainage | 21 %; An, Cabral | 23 %; as drawn | meets |
| Collecting venules per mm2 | 3.5 to 4.3 | 3.8 +- 0.6; 92 % nearer a vein | meets |
| Depth at 1 mm temporal | 67 / 115 / 157 um | 60 / 107 / 145 | near |
| Separations, 1 to 8 mm | 48, 36; 42, 30, 24, 18; 90-100, 70, 50-55 | 46, 34; 39, 30, 26, 19; 85, 64, 53 | near |
| ICP ends (T / N / S / I), 5 % and 2 % | 5.6 / 8.9 / 6.5 / 5.5; 7.9 / 10 / 8.5 / 7 mm | 5.8 / 7.9 / 6.7 / 5.2; 7.8 / 9.9 / 8.4 / 6.9 | near |
| Radial capillaries: nearest to fovea; reach | 0.9 +- 0.1; 7.6 +- 0.7 mm | 0.91 +- 0.09; 8.1 +- 0.3 | meets |
| Their spacing near the disc | 30 to 42 um | 34 (26 to 40) | meets |
| Length round the fovea: edge band; 0.3 to 0.8 mm | 30 to 34; 42 +- 4 mm/mm2 | 37.5; 45 without, 63 with the DCP | near |
| Zone area | 0.278 +- 0.101 mm2 | 0.277 +- 0.094 | meets |
| Acircularity; axis ratio; axis IQR | 1.13 to 1.19; 1.15 to 1.19; 48 deg | 1.13; 1.17; 39 deg | near |
| Largest circle by bed | ICP +7, DCP +225 um | +122, +225 | misses |
| Inner thickness at the edge | 68 +- 9 / 66 +- 9 um | 66 +- 10 / 66 +- 10 | meets |
| Zone against central thickness; pit depth, width | r -0.76; 116-122 um; 1.85-1.97 mm | r -0.63; 109; 2.21 | misses |
| Free zone beside arteries; veins | 30 to 59 um; none | 47 (SD of eyes 8); none | meets |
| Capillary flow; speed over the lumen | 19.9 pL/s; 0.70 mm/s | 9.0 pL/s; 0.28 mm/s | misses |
| Spread of speed; without flow | CV 0.50; at least 2 % | 1.01; 5.8 % | misses |
| Speed DCP over SVP+ICP | 0.7 | 0.81 +- 0.06 | near |
| Path of the blood in capillaries | about 0.45 mm | 0.18 of 0.45 mm in all | misses |
| Bed below its arteriole in pressure | everywhere | not at 6 % of feeding places | near |
| Artery on top | 70 % (74 / 60) | 70 % (74 / 59), as drawn | meets |
| Two fields, one tissue | identical | 42,589 of 42,589 | meets |

**Where it misses, plainly.** Blood is two to three times too slow in capillaries and twice too uneven. A honeycomb has four times as many junctions as the capillaries that adaptive optics follows, so flow spreads as in a mesh, and more than half of its way lies in vessels of 8 um and more. A bed of two sparser sheets that cross in projection would keep the loop areas and lengthen the capillaries; it was not tried. The lumen share misses because lumens are those of the living eye. The intermediate label has a wider zone than Bonnin's because the one ring is labelled superficial. The pit is 0.25 mm too wide. Beside real slabs the model is too regular: no capillary ends, closed rings, vortices drawn as stars, radial capillaries too straight.
