## 7. Targets

Definitions are those of the anatomy judge (`judging/anatomy_code/`), to be ported as
`vnv/capillary_anatomy.py`. "Capillary": a piece of roles 9 to 12; "vessel of bed b": a piece
with that bed label (1.3). "8 eyes": eight grown eyes of average calibre, 4 x 4 mm at (0.5, 0)
unless said. "3 mm at the fovea" and "the temporal field" are the standard fields: 3 x 3 mm at
(0, 0) and at (-4.24, 4.24). The last column says which prototype met the target by the
judge's numbers, and what the rig gave for the rules that no prototype has; "none" marks what
the implementation has to do that nobody has shown. These are diagnostics, each with its
definition; there is no sum of them and none is to be made. No tolerance was widened in
version 2; where the chosen algorithm cannot meet a target the row says "declared miss".

| # | Quantity, and how it is measured on the graph | Target | Tolerance for the mean of 8 eyes | Met by |
|---|---|---|---|---|
| A1 | Length of the vessels of each bed per area, by bed label, in a 1 x 1 mm window at (2, 0): projected centreline length over area | 21.0 / 26.9 / 23.6 / 21.7 mm/mm2 (Chan 2012) | ± 12 % each | growth (22.9 / 25.8 / 24.3 / 21.0) |
| A2 | The same by depth, in the layers of the layer file | same | ± 12 % each | units, growth |
| A3 | Mean area of enclosed loops from wall to wall, per bed, same window | 4,940 / 3,954 / 5,424 / 6,867 um2 (Chan 2012) | ± 25 % each | units; growth in three beds |
| A4 | How closed a mesh is: share of the window inside enclosed loops over what a closed mesh of that loop size gives | 1 | beds 1 to 3: at least 0.85; bed 0: at least 0.60 | beds 1 to 3: growth; bed 0: none (0.15 to 0.21) |
| A5 | Capillary lumen, length-weighted mean and SD within the window | 6.5; 0.9 um | ± 0.4; ± 0.3 | set by parameter |
| A6 | Share of junctions with four or more vessels; capillary length between junctions | three-way junctions; between 40 um (every projected loop closed) and 230 um (tracked segments) | at most 0.10; reported | mesh (0.07); units 0.52, growth 0.19. Here the places have four by rule: 3 to 4 % of the junctions of a bed |
| A7 | Capillary length over chord between junctions, mean per vessel | 1.31 ± 0.40 on chosen segments | at least 1.10 | units (1.12). Rig: 1.05 with units' swing and warp on this mesh, 1.11 with the start values of 3.2, step 9 |
| B1 | Superficial capillary length per area in a 45 um band outside the outline of the ring | 30.3 to 34.0 (Tam 2010) | 28 to 37 | all three (about 35). Rig: 30.5 ± 0.8 |
| B2 | Beds 1 and 2 together: first 200 um outside the outline over the plateau at 400 to 1000 um | 0.78 (Rosen 2019) | ± 0.08 | units (0.85). Rig: 0.67 as version 1 wrote the fill-in, 0.79 ± 0.09 with the start values of 2.2 |
| B3 | Beds 1 and 2 together in the rings 300 to 400 and 400 to 800 um from the centre | 35; 46 (Pinhas 2014, one focus) | ± 20 % | units for the second (28.6; 45.5). Rig: 28 ± 20; 53 ± 5 |
| C1 | Depths at 1 mm temporal: the three highest maxima of the depth profile of all vessels not of the node table, blurred to 6.3 um | 67 / 115 / 157 um (Lavia 2020) | ± 12 um | units (67.6 / 113 / 149) |
| C2 | Separations there by label | 48 / 42 um | ± 8 um | mesh, units |
| C3 | Intermediate bed below 26 % and below 10 % of its plateau on the temporal-superior diagonal | about 6.0 and 8.2 mm | ± 0.8 mm | units, growth. **Declared miss for the second number**: the bed ends at its least length, about 7.0 mm (2.2); the first is expected at 6.4 mm |
| C4 | Bed 0: spacing across the fibres on circles 0.25 to 1.0 mm beyond the disc edge | 30 to 42 um (Yu 2015) | inside | growth (31 to 33) |
| C5 | Bed 0: share of its length below the NFL/GCL border | 0 | at most 1 % | mesh (0.4 %) |
| C6 | Capillaries on the nerve head | present | more than 5 mm/mm2 | units |
| C7 | New. Share of the temporal field on which the deep bed is built, and the intermediate bed at 6 mm temporal, in the eyes with the largest *t_crit* of the eight and in one made with *t_crit* at + 2 SD | 1; present (Lavia 2020: the deep bed at 0.83 of its plateau at 8 mm) | at least 0.99; present | rig: 1.00 in four eyes, among them one with 84.5 um (version 1 as written: 0.04 to 0.83) |
| D1 | Zone area over at least 200 eyes that are not grown (outline R_w of 2.4, item 2) | 0.278 ± 0.101 mm2 (Linderman 2018) | mean ± 0.025; SD 0.08 to 0.12 | all three. Rig: 0.265 ± 0.104 |
| D2 | Acircularity of the polygon through the innermost capillaries at 10 um; axis ratio; interquartile range of the long axis | 1.13 to 1.19; 1.19 ± 0.12; 47.6 degrees | 1.10 to 1.22; 1.12 to 1.24; 40 to 56 | units, growth |
| D3 | Deepest point of any vessel, drawn or made, inside the declared outline | 0 | at most 3 um | none (20 to 37 um). Rig: no drawn wall nearer than 30 um to a node of the ring in 8 eyes |
| D4 | Inner retina at the innermost capillary, over eyes | 68 and 66 ± 9 um (Chui 2014) | mean 62 to 72 | by construction |
| D5 | Largest circle that fits the zone of each bed label | 515 / 522 / 740 um (Bonnin 2024, 10 eyes) | ± 120 um; weigh lightly | units (519 / 623 / 695) |
| D6 | New. The terminal ring is one closed chain of capillaries of role 10 | yes | every eye | rig: 8 of 8 (version 1's rule with cells behind the ring: 7 of 8) |
| E1 | Tips of kept and pathway vessels in the field with no root within 30 um | 0 | 0 | none exactly (units 0 to 2 %). Rig (plan of 4 eyes): no arterial tip, 0 to 1 % of venous tips before kind "D" without a foot became "S" |
| E2 | Arterial pathways with a tie, by the first bed that their blood meets, superficial : intermediate : deep | 79 : 21 : 0 (An 2020) | ± 7 points | units, growth (by hash). Rig: 81 to 84 : 16 to 19 : 0 |
| E3 | Share of the inflow of bed 3 that does not come through a diving arteriole | 0 where bed 2 exists | at most 1 % | units, growth |
| E4 | Collecting venules per mm2 of the ring 0.5 to 1.4 mm; their lumen | 3.5 to 4.3; 18.8 ± 4.0 um | 3 to 5; 15 to 21 | all three; mesh and growth. Rig: 3.4 at a least distance of 0.25 mm, 4.3 at 0.15 mm |
| E5 | Venous pathways that carry blood of bed 3 | 35 to 39 % | 28 to 46 % | mesh (36 %). Rig: 44 to 52 % of the pathways of the node table with a tie, 25 to 28 % if every tie on a kept vein counts as a pathway; the judge's definition lies between; knobs: `venous_kinds`, `collecting_cover`, `collecting_apart` |
| E6 | Pathways per mm2: parts thinner than 20 um that leave a vessel of 20 um or more, with something attached; feeding, draining | 9 to 11.6; 10 to 11 | 7 to 13 | none (4.5 to 7.2). Rig: 7.6 and 8.5 on average of 4 eyes (6.0 to 9.3; 7.1 to 10.1) |
| F1 | Nodes not on a venous vessel of the node table out of balance by more than 1e-9 of their throughput | 0 | 0 | none (arterial tree nodes are out of balance in all) |
| F2 | Blood delivered to the veins over nominal, per tile of 1 mm2 | 1 | 0.9 to 1.1 | new |
| F3 | Flow per capillary within 0.75 mm of the fovea (mean per vessel between junctions); speed of red cells there | 19.9 pL/s; 1.18 to 1.49 mm/s | ± 25 %; 1.0 to 1.6 | flow: mesh, units; speed: none (0.54 to 0.99) |
| F4 | SD over mean of capillary speed per vessel between junctions, per bed | 0.50 ± 0.056 (Bedggood and Metha 2012) | at most 0.90 (beds 1, 2), 0.95 (bed 3) | none (0.87 to 1.16; 1.2 to 1.4 under one physics). Rig, single beds with ideal ties, cross vessels not yet out: bed 1 of four eyes 0.86 to 0.92; bed 3 on a synthetic mesh 0.90 |
| F5 | Share of the capillary length of a bed below a tenth of its mean speed | about 2 % of capillaries without red cells | at most 6 % | none (8 to 13 % under one physics). Rig as F4: bed 1 of four eyes 5.7 to 6.4 % (mean 6.0 %); bed 3 on a synthetic mesh 7.2 % |
| F6 | Speed in bed 3 over that in beds 1 and 2 | 0.7 (Hwang 2023) | ± 0.15 | units (0.79) |
| F7 | Pressure from the arterial roots to the venous roots, flow-weighted; share of arterial roots whose tree pressure lies below the solved one | order of 5 to 15 mmHg; no measurement in man | reported, with the highest node pressure | none (20 to 27) |
| F8 | Ties on veins that give blood to the beds | 0 | at most 1 % | mesh; growth 1.6 %, units 3.8 % |
| F9 | New. Mean speed in the terminal ring over that of bed 1 at 400 to 1000 um outside it | about 1 (no measurement; the ring is not dimmer than the bed in images) | at least 0.6 | rig, four eyes: 0.72, 1.12, 0.71, 0.83 (version 1 as written: 0.37 to 0.66) |
| G1 | 3 mm at the fovea: artery-vein crossings among kept vessels | 17.2 ± 8.4 marked on 39 images (ROSE-O: Ma 2021, Hao 2022, doi:10.5281/zenodo.12775880) | 10 to 28 | none (80; every design adds its own) |
| G2 | Same field: crossings between any two vessels of kinds 1 and 2 with lumens of 15 um or more | same | 10 to 28 | none |
| G3 | Kept arterioles and venules across the 1.2 mm circle | 9 pairs; 7 on OCTA | reported; expected 14 pairs: a declared miss | none |
| G4 | Pairs of an artery and a vein of the node table whose lumens overlap in space | 0 | 0 | none exactly (units 0 to 2 per field) |
| H1 | Capillary length inside the lumen of a kept or pathway vessel | 0 | 0 | none (29 to 56 mm in a 6 mm field) |
| H2 | Length of kept and pathway vessels whose wall is below z_inl_opl | 0 | 0 | none (6 to 18 % in a peripheral field) |
| H3 | Length taken out as small parts and as parts without a way (3.2, steps 6 and 8), over the capillary length of the field | 0 | at most 0.5 % | new. Rig: about 0.3 % (small parts of bed 1); version 1 as written: about 3 % |
| H4 | New. Places of the plan in field and margin that found no junction within `place_reach` | 0 | 0 | rig: none of about 11,000 in 16 fields (two beyond 0.30 mm) |
| H5 | New. 3 mm at the fovea: share of the length of bed 1 in its largest connected part | near 1 | at least 0.95 | rig: 0.98 to 0.996 (version 1 as written: 0.57 ± 0.13). Other fields: reported; an artery across a field cuts the bed |
| I1 | Beside kept arteries of 20 to 70 um: superficial capillary length within 20 um of the wall over the plateau | near 0 | at most 0.10 | units (0.02 to 0.04). Rig: 0.04 / 0.01 / 0.03 |
| I2 | The same arteries: width of the zone by the length that is missing; spread of it between the classes 20 to 30, 30 to 45, 45 to 70 um | 36 to 39 um a side (Tang 2021); none | 25 to 45; at most 8 um | units (25 to 30; flat). Rig: 35 / 39 / 42 |
| I3 | Beside pathway vessels: distance from the wall at which the density reaches half of its plateau | 0 | at most 5 um | none (no design has them). Rig: 0 |
| I4 | New. Beside kept veins under 45 um: the same distance | 0 (research table: no zone beside veins) | at most 5 um | rig: 0 (version 1 as written: 13 to 17 um) |
| J1 | Two fields of one eye: pieces of the smaller without the same piece in the larger; with another lumen; pieces of the smaller field proper with a flow more than 2 % off | 0; 0; at most 0.1 % | as stated | growth (0; 4 pieces of 42,589; 0.08 %) |
| K1 | New. Between 1 and 3 mm from the fovea: share of the deep bed that lies in the slab a device calls deep, by the rule of each preset and the layer file. Reported beside it: the slab of the intermediate bed | 1 | at least 0.95 for each rule | rig: 0.999 (Zeiss, with `z_rpe`), 1 (Topcon), 1 (Optovue); with Bruch's membrane in the place of `z_rpe` 0.40 for Zeiss. Intermediate bed: superficial slab of Zeiss and Topcon, deep complex of Optovue |

The slab rules for K1, as the instrument prototype has them from the sources of the research
notes (depths in the names of the layer file; an offset is added downward):

| Preset | Superficial slab | Deep slab |
|---|---|---|
| Optovue (AngioVue) | `z_ilm` to `z_ipl_inl` - 9 um | to `z_opl_onl` + 9 um |
| Topcon (Triton) | `z_ilm` + 2.6 um to `z_ipl_inl` + 15.6 um | to `z_ipl_inl` + 70.2 um |
| Zeiss | `z_ilm` to 0.7 (`z_rpe` - 110 um) | to `z_rpe` - 110 um |

