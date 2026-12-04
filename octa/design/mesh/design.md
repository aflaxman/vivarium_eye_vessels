# Design "mesh": capillary beds as planar meshes fixed in the tissue

The growth state knows, for every tissue site, the arteriole that feeds it and the venule that drains it. This design does not grow the capillaries between them. Each bed is a planar mesh, the dual of a point pattern that is a fixed function of the place in the tissue and of the eye; it is shaped per bed, laid at the depth that a layer model of the eye gives, tied to the trees where the channels of the growth state leave the drawn vessels, and perfused by a linear flow solve. The node table is not touched and nothing draws from the engine's generator.

Prototype in `proto/` (`build.py`, `layers.py`, `mesh.py`, `trees.py`, `measure.py`); networks in `networks/`, pictures in `sheets/`, numbers in `measured.json`. Positions are mm in the engine's frame; depth is below the inner limiting membrane (ILM).

## 1. Layers

`Layers(seed, anat)` needs the landmarks and the avascular zone of the engine, not a grown eye. `thickness(xy)` gives seven layers in um (NFL, GCL, IPL, INL, OPL, ONL, photoreceptors with pigment epithelium), `boundaries(xy)` their depths.

**Cellular layers** (GCL, IPL, INL, OPL): `t = T * rim * P * (1 - exp(-(e_pit/a)^1.7)) * (f + (1 - f) / (1 + (e_far/b)^p))`: a foveal pit (exponent of Scheibe 2014) times a decline outward. `e_far = e / s`, `s = (1 + 0.112 cos 2t)(1 + 0.034 max(cos t, 0)^2)`: longer horizontally and nasally. `e_pit = e / ((w z(t))^g s^(1-g))`, `g = exp(-(e/0.7)^2)`: within 0.7 mm the pit has the width factor `w` of the eye and the shape `z(t)` of the engine's avascular zone (its oval and lobes). The constants were fitted to the sector means of Najeeb 2022 (eyes under 30) and, beyond 3 mm, to the plexus separations of Lavia 2020. `rim` ends the layers over 0.35 mm at the disc margin. ONL: `44 + 22 exp(-(e_far/3.5)^2) + (60 + c) exp(-(e / (0.28 w^g))^1.5)`.

**Nerve fibre layer**: `N * ring(u) * 1.7 / max(r_disc, 1.45) * (1 - exp(-(e / (0.8 w^g))^1.7)) * raphe`. Fibres are straight lines to the disc in the plane `zeta = sqrt(x + iy)`, whose cut is the temporal raphe; `u` is the angle at which the fibre through the point enters the disc and `arg(zeta (zeta_disc - zeta))` its direction. `ring` has the quadrant means 72, 128, 79, 133 um at 1.7 mm (Gabriele 2007), with humps 75 degrees above and below temporal; `raphe` takes off 30 % at the raphe. The fall as 1/r keeps 56 um at 5 mm along the arcades (Jia 2017: above 48 um).

**Avascular zone and pit.** The capillaries end on `r(t) = R_engine * q * z(t)`, `q = min(0.69 exp(0.145 n), 0.90)`: the engine's zone, shrunk, of the same shape, always inside it. The pit follows: `w` is chosen so that the inner retina (ILM to the OPL/ONL border) is `t_crit` (67 +- 9 um, Chui 2014) on that outline, and the central bulge `c` falls by 70 um per unit of `ln w`.

**Depth of the beds**: superficial at NFL + f GCL, with f from 0.50 (GCL 12 um) to 0.92 (30 um or more), undulating by 0.12; intermediate 0.08 of the INL below the IPL/INL border, undulating by 0.10; deep 2 um below the INL/OPL border; radial peripapillary in ceil(NFL / 68 um), at most 3, sheets between 10 um below the ILM and 5 um above the GCL.

**Where a bed exists** (mm of capillary per mm^2, times the density traits):

- radial: `30 (1 - exp(-(NFL - 17.9) / 35))`, none below 17.9 um (Jia 2017);
- plateaus 26.9 (superficial), 23.6 (intermediate), 21.7 (deep) (Chan 2012);
- inside 0.8 mm the beds rise with their layers: superficial `smoothstep(GCL, 16..45 um)`, at least 0.45, and 1 on the outline (the terminal ring is of this bed); intermediate `smoothstep(INL, 20..36)`; deep `smoothstep(INL, 26..38)`;
- beyond 1.3 mm they decline: superficial `0.20 + 0.80 (GCL/36)^0.8`; deep `0.25 + 0.75 INL/31`; intermediate `1 / (1 + (e / (4.55 v(t)))^4.6)`, `v = 1.18 + 0.295 cos t + 0.09 sin t + 0.11 cos 2t`: an oval that reaches 1.6 times further nasally (Lavia 2020). In between the two are blended.

Hence four beds about the disc and along the arcades, three in the macula, two beyond the oval, and one ring at the fovea: only the superficial bed reaches the outline.

## 2. The beds

**One generator** (`mesh.build`) makes every bed:

1. Candidates: a lattice of 12 um cells over the retina (8 um for the radial bed), one point per cell, placed by a hash of (eye, bed, cell).
2. Thinning (Matern II): a candidate goes if one with a higher hashed mark lies in its exclusion ellipse. Seeds per area are `(density / c)^2`, the radius `1 / sqrt(pi n)`, at most 0.22 mm; the ellipse is `kappa` times longer along the direction of the bed.
3. Void seeds stand where the bed may not be: the avascular zone, the disc, the free zone beside an artery, 3 um beside veins of 40 um or more.
4. The dual of the Delaunay triangulation of the seeds is a mesh of degree 3.
5. Seeds merge into cells: a seed that is a local maximum of a hash takes up to three neighbours along the direction, others pair, in two or three rounds; all void seeds are one cell. Only edges between different cells stay. Nothing ends blind, loops are broad in size, and the border of the void cell is the terminal ring, or the edge of a free zone.
6. Strands between junctions are smoothed (the straightest pair runs through a junction), sampled every 7 um and displaced by a tissue-fixed wobble; a patchiness field (sd 0.16, 0.25 to 0.7 mm) modulates the density.

**Per bed.** Radial: the pattern is isotropic in a warped plane (`zeta`, then radius^(1/6) about the disc), so its cells are six times longer along the fibres; veins do not displace it. Superficial: `kappa` 1.5 along the local direction from artery to vein, tangential beside the outline; 1.2 times denser than the rule, to make up for the free zones. Intermediate: `kappa` 1.2 along a random direction field, larger cells. Deep: `kappa` rising to 2.6 within 0.2 mm of a collecting venule, towards it. Free zone beside an artery of lumen d: `44 um * trait * (1 - exp(-(d - 14) / 18))`, none within 0.12 mm of the outline. Lumens: `6.5 um * trait * exp(0.18 n)` per strand, within 4.2 to 9.5.

**From the growth state** (`trees.read`): the sites with their demand; the parent chains, which give every site the drawn arteriole and venule it hangs on; the channels below the drawn level. A channel is not drawn (as straight vessels they made the slab bushy): it gives a *port*, where the vessel is tied to the mesh a step of at most 65 um towards the site. Sites up to two channels from a drawn vessel have ports. A *pathway* is a subtree thinner than 20 um that leaves a vessel of 20 um or more (An 2020). The engine's pressures are in the units of its growth rules and are not used. Its template of directions is not used either: the fibre map above, which the NFL needs anyway, directs the radial bed; a test should compare the two.

**Ties** (bed 4): every arterial pathway is drawn as "intermediate only" (21 %) or "superficial and intermediate", every venous pathway as one of seven patterns with the mean shares of An 2020 and Cabral 2022. Arteriole to superficial mesh (7.5 um times the caliber trait); arteriole down to the intermediate mesh (8 um); intermediate mesh to venule (9 um); a collecting venule (16 um) from the deep mesh at the first site of each pathway that drains it, at least 0.2 mm apart; terminal arterioles from the intermediate to the deep mesh every 0.15 mm, 0.12 mm clear of a collecting venule (from the superficial mesh where the intermediate bed has ended); capillary links between superficial and intermediate meshes every 0.09 mm, between radial sheets, and from the superficial to the radial bed. A port goes if one with a higher mark is within 0.18 mm (other kind) or 0.035 mm (same kind).

**Remodelling by what flow would do**, by rules of bounded reach. Towards a draining port the strands widen by (mesh length drained / onset)^0.25: in the deep bed over 0.25 mm and up to 2.3 times, the spokes of a vortex. A strand along which the distance through the mesh, from the feeding ports and to the draining ports, changes by less than 0.4 of its length runs across the flow; it is removed (chance 0.75 to 0.9) if both its junctions give it up. 3 to 11 % of a mesh goes.

## 3. Depth of arterioles and venules

Axis at NFL + 0.30 GCL, arterioles 6 um above and venules 6 um below, never less than radius + 6 um under the ILM, so the large vessels lie in the NFL. Where an artery and a vein would overlap in projection and in depth one goes over: the artery with chance 0.74 temporal of the disc and 0.60 nasal (Feist 1992), hashed per 0.2 mm cell; the upper vessel rises to its cover, the lower dives by both radii and 4 um. Not modelled: the bulge of the ILM over large vessels and the narrowing of the vein at a crossing.

## 4. Flow

Poiseuille with the in vivo viscosity law of Pries and Secomb (discharge haematocrit 0.40, plasma 1.2 cP); mm^3/s and mmHg.

- Arterial side: perfusion is 44 uL/min over the summed demand of all sites. Each site in the output box sends its demand into the network at the node of its arteriole if that has ports, else at the nearest port within 0.4 mm. The drawn arterioles carry the flow of the growth state and are not solved.
- Venous side: where the output box cuts a venule the pressure is held at 17 mmHg plus the Poiseuille drop of the venous tree from there to the disc, computed on the whole node table.
- One sparse linear solve per connected piece gives node pressures, segment flows (signed from a to b) and bulk speeds. A capillary is on the arterial side if its pressure is above the midpoint of the port pressures.
- Removed as unperfused, before the solve: islands of mesh that are not connected to both an arteriole and a venule.

Pruning by the solved flow is left out on purpose: the solve depends on the field, and geometry must not. Phase separation (Ding 2025) and the pulse are not in the prototype.

## 5. Variation between eyes

Traits are normal numbers cut at two sd from a hash stream of the eye. The engine's traits and generator are untouched, so no existing eye changes; its caliber trait also scales the connecting vessels.

| Trait | Spread | Source |
|---|---|---|
| zone ratio `q` | 0.69 exp(0.145 n), at most 0.90 | area 0.28 +- 0.10 mm^2 (Linderman 2018) |
| `t_crit` | 67 + 9 n um | Chui 2014 |
| thickness `T`; NFL `N`; ONL | log sd 0.045; 0.10; 0.10 | Najeeb 2022; assumed |
| central bulge `c` | 13 n um, minus the pit's part | central thickness |
| density, all beds | log sd 0.10 | Pinhas 2014 |
| density per bed; lumen | 0.04, 0.06, 0.06; 0.06 | assumed |
| free zone | 0.20 | Arthur 2019, subject means |
| vortex spacing; reach of the intermediate bed | 0.10; 0.08 | assumed |

## 6. Randomness fixed in the tissue

Every random number is a hash (splitmix64) of the seed, a stream number and whole-number keys that belong to the tissue: the lattice cell of a candidate, the seeds about a junction, a strand, a tissue site, the root site of a pathway, a 0.2 mm cell for a crossing. Smooth fields are sums of plane waves with hashed directions and phases. Every rule has a bounded reach (exclusion 0.22 mm, shortest ways 0.45 mm, port thinning 0.18 mm), and a network is built on the field, a margin of 0.4 mm and a halo of 0.5 mm that is thrown away.

Measured on the 3 mm and the 6 mm network of seed 2001: all 77,506 segments inside the 3 mm field have the same course, lumen, kind and bed in both. In the margin 290 of 125,583 differ, all but one in the radial bed, whose long cells reach further than the halo; 78 widened strands differ in lumen. Flow depends on the field through its boundary: capillary speeds inside the field differ by 2 % in the median and by more than 30 % in a tenth of the capillaries.

## 7. Interface

```
capillaries.layers(seed, anat, params=None) -> Layers
    .thickness(xy) .boundaries(xy) .nfl(xy) .fibre_direction(xy) .faz_radius(theta)
    .bed_density(bed, xy) .bed_depth(bed, xy) .vessel_depth(xy, radius, artery)
capillaries.network(state, nodes, centre, side, margin=0.4, params=None, flow=True)
    -> nodes, segments, meta        # the interchange format
```

Both are pure functions of their arguments; unknown parameter names raise.

**Parameters** (`PARAMS` of `layers.py` and `build.py`):

| Name | Default | Source |
|---|---|---|
| `gcl, ipl, inl, opl` (P um, a mm, b mm, p, f) | (90, 0.82, 1.82, 2.11, 0.06), (44.1, 0.41, 1.72, 8, 0.63), (43.8, 0.39, 6.53, 1.26, 0), (38.9, 0.68, 1.86, 8, 0.60) | fit to Najeeb 2022, Lavia 2020 |
| `stretch_h, stretch_nasal, shape_fade` | 0.112, 0.034, 0.7 mm | same fit; assumed |
| `nfl_ring, nfl_hump_deg, nfl_peak_radius, nfl_onset, nfl_raphe` | (72, 128, 79, 133) um, (75, 24), 1.45 mm, (0.8 mm, 1.7), (0.30, 1 mm) | Gabriele 2007; Jia 2017; assumed |
| `faz_scale, faz_scale_sd, faz_scale_max` | 0.69, 0.145, 0.90 | Linderman 2018 |
| `t_crit, central_per_log_width` | (67, 9) um, 70 um | Chui 2014; Shiihara 2018 |
| `svp_fraction, icp_fraction, dcp_offset` | (0.50, 0.92, 12, 30), 0.08, 2 um | Lavia 2020 |
| `rpc_threshold, rpc_density, rpc_sheet_step, rpc_roof` | 17.9 um, (30, 35), 68 um, 10 um | Jia 2017; Yu 2015; Scoles 2009 |
| `density` | 26.9, 23.6, 21.7 | Chan 2012 |
| `svp_gcl, icp_inl, dcp_inl, svp_pit_floor, pit_reach` | (16, 45), (20, 36), (26, 38) um, 0.45, (0.8, 1.3) mm | Chui 2014; Pinhas 2014; assumed |
| `svp_far, dcp_far, icp_fall, icp_oval` | (0.20, 36, 0.8), (0.25, 31), (4.55 mm, 4.6), (1.18, 0.295, 0.09, 0.11) | Lavia 2020 |
| `vessel_fraction, av_offset, vessel_cover`; crossing shares | 0.30, 6 um, 6 um; 0.74, 0.60 | An 2020; Nesper 2018; Feist 1992 |
| `margin, halo, min_density, max_radius` | 0.4, 0.5 mm, 4 mm/mm^2, 0.22 mm | reach of the rules |
| `c`; `kappa` (superficial, intermediate, deep, radial) | 1.50, 1.37, 1.42, 1.62; 1.5, 1.2, 1.15 to 2.6, 6 | calibrated on Chan 2012; assumed |
| `capillary_um` | (6.5, 0.18, 4.2, 9.5) | An 2020; adaptive optics |
| `cfz_um, cfz_from_faz, big_vein_um` | (44, 14, 18), 0.12 mm, 40 um | Balaratnasingam 2018; Arthur 2019; Tang 2021 |
| `icp_only, venous_patterns` | 0.21; 0.33, 0.245, 0.155, 0.18, 0.05, 0.025, 0.015 | An 2020; Cabral 2022 |
| `connector_um` | 7.5, 8.5, 8, 9, 16, 7.5 | An 2020 |
| `vortex_min, feeder_radius, feeder_clear, link_radius` | 0.20, 0.15, 0.12, 0.09 mm | Cabral 2022; assumed |
| `port_separation, port_spacing, port_reach, port_levels, stub_longest` | 0.18, 0.035, 0.11 mm, 2, 0.065 mm | assumed |
| `stars, pair, rounds, wobble, density_noise, cross`, the three `*_tree` | see `build.py` | assumed, by looking |
| `total_flow_ul_min, haematocrit, plasma_cp, venous_mmhg` | 44, 0.40, 1.2, 17 | Srinivas 2015 and others; Secomb and Pries |

**Cost**: one process, from a grown eye, on a machine with a load of about 7 on four cores.

| Network | Segments | Seconds | Peak memory |
|---|---|---|---|
| 2001, 3 mm, fovea | 128,668 | 9.6 | 330 MB |
| 57, 3 mm, fovea | 141,265 | 8.7 | 346 MB |
| 2001, 6 mm, fovea | 438,528 | 32.8 | 698 MB |
| 57, 4.5 mm, disc | 258,129 | 17.1 | 483 MB |
| 2001, 3 mm at (-4.24, 4.24) | 66,527 | 6.1 | 257 MB |

Growing the eye adds 6 to 7 s (15 s under that load). Six sevenths or more of the time is the mesh generator; the solve takes 0.2 to 1 s.

**Invariants for tests**: the tree segments of a network are rows of the node table, unchanged; engine state and generator are the same before and after; two fields of one eye agree segment for segment where they overlap; the same arguments give the same tables; no mesh node of degree 1 away from the edge of the output box; inflow equals outflow; no capillary inside the outline or on the disc; the outline lies inside the engine's zone; every bed lies in its layer and every vessel at least its radius and the cover under the ILM; where the intermediate bed exists the deep bed is fed from it.

**Disease** enters through what the model has: dropout is a field of void seeds, as the avascular zone is one, and a new solve; a large or ragged zone is the zone ratio and void seeds on the ring; microaneurysms are lumens of strands; diabetes raises `icp_only` from 0.21 to 0.47 (An 2022); glaucoma thins the NFL by sector and the radial bed follows by its rule; an occlusion is a boundary condition of the solve.

## 8. Measurement or assumption

On measurement rest: the layer profiles, the NFL ring, the threshold of the radial bed, the plateau densities at one place, the oval of the intermediate bed, the distribution of the zone's area, `t_crit`, the shares of pathways and of crossings, the width of the free zone, the lumen, total flow.

| Assumption | Judged by |
|---|---|
| the topology of the meshes | loop areas and length per area; slabs beside real ones; a blind panel |
| the zone has the shape of the engine's zone, shrunk | acircularity, axis ratio and direction over eyes (section 9) |
| the place of each bed within its layer | depths of the flow peaks of rendered volumes (Lavia 2020) |
| radial sheets every 68 um | the NFL slab against NFL thickness by sector (Jia 2017) |
| collecting venules at the first site of a deep pathway; convergence; widening | deep slabs beside real ones; can graders mark veins from vortices (Xu 2019) |
| the rule for cross strands | the spread of capillary speeds; looks |
| taper of the free zone below 30 um, none at small veins | the measure of Arthur 2019 on rendered slabs, by calibre |
| spacing of ports and links | pressure drop, speed, flow per capillary |
| in vivo viscosity with a 6.5 um lumen | the same; it fails now |
| spreads of the density, lumen, vortex and reach traits | CV of device density over rendered eyes (Lavia 2019) |
| demand of the engine's sites as perfusion | flow per capillary and per area |
| crossing order per 0.2 mm cell | counts per crossing |

## 9. Measured on the graph

Each quantity by the definition of its source (`measure.py`, `measured.json`). At 2 mm nasal: windows of 0.64 mm in eight eyes (seeds 2001, 57, 2003, 11 to 15), vessels under 10 um that are not in the node table. Avascular zone: 208 eyes (seeds 1 to 208), each grown in full and its network built on 1.7 mm at the fovea; the designed outline alone was also evaluated for 4,000 seeds without growth (area 0.282 +- 0.100 mm^2). These eyes were run before a slip in the decline of the superficial bed beyond 2.5 mm was corrected (networks and pictures are from the corrected code); four of them measured again afterwards gave the same numbers. S, I, D: superficial, intermediate, deep.

| Quantity | Target | Prototype | |
|---|---|---|---|
| Length per area at 2 mm nasal, S, I, D (mm/mm^2) | 26.9, 23.6, 21.7 | 27.1, 21.9, 18.7 | meets, near, near |
| same, nerve fibre layer | 21.0 | 8.0 | misses |
| Lumen area there (%) | 22.3, 19.6, 18.0 | 16.9, 13.9, 11.8 (19.4, 16.3, 14.0 as tubes of 8.3 um) | misses: lumen 6.8, not 8.3 um |
| CV between eyes per bed; of the sum; near the fovea | 0.19 to 0.24; 0.16 (upper bounds); 0.10 | 0.25, 0.14, 0.19; 0.16; 0.16 | meets; meets; near |
| Loop area (um^2) | 3954, 5424, 6867 | 2700, 9300, 11500 | near, misses, misses |
| Lumen: capillary; a1, v1, collecting venule (um) | 6.9 +- 0.9; 8.4, 9.8, 18.8 | 6.6 +- 1.2; 8.6, 9.0, 17.9 | meets |
| Feeding; draining pathways per mm^2 | 9 to 11.6; 10 to 11 (+- 3) | 8 to 15; 8 to 13 (with a port: 5 to 11; 6 to 9) | meets |
| Arterial pathways, superficial first : intermediate directly | 79 : 21 | about 50 : 50 | misses |
| Venous pathways that drain the deep bed; through a superficial venule | 35 to 39 %; 73 to 75 % | 35 to 39 %; 59 to 69 % | meets; near |
| Venous patterns: all three beds; deep alone | 13 to 18 %; 1 to 4 % | 3 to 8 %; 12 to 19 % | misses |
| Deep bed fed from the intermediate bed | all | 97 to 100 % in the macula | meets |
| Collecting venules per mm^2 | 3 to 9 (3.5 in vivo) | 1.8 to 3.5 | near |
| Depth at 1 mm temporal (um) | 67, 115, 157 | 56 to 59, 104 to 116, 140 to 153 | near |
| Separations at 1 mm (um) | 48, 42, 90 to 100 | 48 to 57, 36 to 37, 84 to 94 | near |
| Separations at 7 mm; I to D at 6 and 8 mm | 36, 24; 30, 18 | 36, 23; 25, 21 (on the graph at 6 mm: 37, 24) | meets |
| Intermediate bed at 26 % of its plateau (mm; T, N, S, I) | 5.6, 8.9, 6.5, 5.5 | 5.9, 9.3, 6.8, 5.7 | meets |
| same at 10 % | 7.9, 10, 8.5, 7 | 7.4, 11.8, 8.6, 7.3; the prototype cuts the bed at 6.3, 10.0, 7.3, 6.2 | near |
| Radial bed, spacing across the fibres within 1 mm of the disc (um) | 30 to 42 | 39.5 (sectors 32 to 52) | near |
| its slope against NFL thickness | -0.065 | -0.13 | near |
| Radial bed where the NFL is 18 to 27; 27 to 40 um | present | absent; in half of the tissue | misses |
| Length per area in a 45 um band at the edge of the zone (mm/mm^2) | 30 to 34 | 32 (band centred on the ring), 42 (band outside it) | meets |
| same at 300 to 400 um; edge to 500 um | 35; 38 | 31; 44 | near |
| same at 400 to 800 um (source: one superficial focus) | 46 | 72, all beds | misses, or not comparable |
| Zone area (mm^2) | 0.278 +- 0.101, median 0.270, 0.07 to 0.66 | 0.288 +- 0.103, median 0.276, 0.10 to 0.62 | meets |
| Effective diameter (um) | 614 to 633 | 597 +- 106 | meets |
| Acircularity | 1.19 +- 0.10 manual; 1.13 to 1.14 device | 1.18 +- 0.09 (outline at 15 um); 1.14 +- 0.05 (polygon through the innermost capillaries); 1.27 on an outline at 3 um | meets |
| Axis ratio | 1.19 +- 0.12, median 1.17 | 1.20 +- 0.12, median 1.19 | meets |
| Direction of the long axis (deg) | median -6, SD 36.5, IQR 48; 61 % off both axes | median 1, SD 38, IQR 43; 58 % | meets |
| Inner retina at the edge (um); against area | 68 and 66 +- 9; none | 70 and 72 +- 11; r 0.01 | near |
| Area against central thickness | r -0.76; -0.0029 mm^2/um | r -0.77; -0.0043 | near |
| Zone by bed, largest circle (um) | 515, 522, 740 | 494, 677, 818 | near |
| Free zone, artery wall to nearest capillary (um) | 30 to 67 by method; SD 25 over points | 48 to 76 beside arteries of 20 um or more (macula), SD 20; 57 to 99 at 6 mm | meets |
| same beside veins | none prominent | 4 to 22 | meets |
| Artery on top at a crossing | 74 % temporal, 60 % nasal | 72 to 82 % in temporal fields, 74 % about the disc | meets |
| Capillary speed, red cells (mm/s) | 1.2 to 1.5 | 0.64 to 0.67 (bulk 0.48 to 0.50, median 0.31) | misses |
| SD over mean of speed | 0.50 | 1.1 | misses |
| Capillaries without flow | about 2 % | 5 % of length under 0.02 mm/s, 21 % under 0.1 | misses |
| Flow per capillary (pL/s); transit of a strand (ms) | 19.9; 148 | 17.5 mean, 10 median; 157 | meets |
| Speed, D over S and I | 0.7 | 0.69 to 0.87 | near |
| Pressure drop over the beds (mmHg) | 5 to 15 | 22 to 38 | misses |
| Strand length (um); length over chord | 230; 1.31 (chosen segments) | 43 to 79; 1.06 to 1.08 | misses |
| Way from the nearest arteriole over 8 um (um) | 447 (178 to 817) | 142 and 246 (medians; shortest way) | misses |
| Speed in drawn arterioles of 20 to 40 um (mm/s) | 8.9 (one vessel of 28 um) | 1.2 to 2.0 | misses; the calibers are the engine's |
| Flow into the tissue | no target | 0.17 uL/min per mm^2 in the 3 mm field, 0.075 at 6 mm | not measured |

## 10. Where the prototype misses

- **It does not yet look like a real slab.** The meshes are not chicken wire: loops are broad in size, strands curve, spokes converge. But through the crude instrument the superficial slab is far busier than real ones: every vessel of 10 to 40 um of the node table is drawn bright and has its own free zone. The deep slab is a clean, even net with cells of 60 to 100 um where real deep slabs show a finer and rougher texture, and its vortices are only hinted at.
- **Loops of the intermediate and deep beds are 1.7 times too large** at the right length per area. A closed planar mesh cannot have both of Chan's numbers: Chan's loop area times the square of Chan's length density is 3.0, a honeycomb has 3.5, these meshes 4 to 4.5. The real beds are not planar; this design is.
- **Flow.** Flow per capillary is right, and the speed is low mainly because the lumen (6.6 um) is wider than the red-cell column in which the sources measure it (4.6 um; the same flows would run there at 1.0 mm/s). But flow is twice as uneven as measured: it crowds into the strands at the ports and nearly stands still between ports of one kind, and the pressure drop over the beds is two to three times what is expected. No rule of bounded reach that was tried cured this; remodelling by the solved flow would, at the price of geometry that depends on the field.
- **Shares of pathways** by pattern are lost when ports are thinned: a pathway that loses its superficial ports counts as "intermediate only". The thinning should keep one port of each kind that a pathway was given.
- **The radial bed starts too late**: its rise over 35 um of NFL is that of a device curve; a rise over about 12 um would give Chan's 21 mm/mm^2 at 2 mm nasal. Beds under 4 mm/mm^2 (radial: 7) are not made, so the intermediate bed is cut at a fifth of its plateau.
- The radial bed is not independent of the field in the margin. The superficial bed is one undulating sheet and the intermediate bed is planar; there are no capillaries on the disc; crossing order is per cell, not per crossing.
- From 500 to 800 um from the foveal centre all three beds are already at their plateau, which adaptive optics does not confirm.
