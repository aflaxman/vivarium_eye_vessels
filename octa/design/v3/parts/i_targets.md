
## 7. Targets

**A target is a diagnostic, not a test threshold.** Each row is one quantity with its
definition, a value to aim at and the tolerance for the mean of eight eyes. There is no sum of
them, no count of how many are met, and none is to be made: a row is read by itself. Only
invariants are tests (section 8): what a network must have whatever the eye, such as a ring
that is closed or a piece that is the same in two fields. A row marked "outside" is a known
difference from real eyes that is written into the documentation, not a failing test.

Definitions are those of `vnv/capillary_anatomy.py` (built: 53 targets with their measuring
functions, on (nodes, segments, description, layer grid)). "Capillary": a piece of the roles 7
to 11; "vessel of bed b": a piece with that bed label; "drawn": roles 0 and 1 (1.3). "8 eyes":
eight grown eyes, 4 x 4 mm at (0.5, 0) unless said; "3 mm at the fovea" and "the temporal
field": 3 x 3 mm at (0, 0) and at (-4.24, 4.24).

**Measured** is the second independent measurement of the prototype (0.1; eyes 6001 to 6008,
whose traits are the prototype's and not the package's: 2.3), by a code that no builder of the
pattern wrote. **Reading** is that measurer's reading of the row against the target: *inside*,
*near* (outside the tolerance by less than the spread between eyes, or inside in the mean and
outside in single eyes), *outside*, or *not measured* for this pattern. A number that the
builders alone measured is marked so. The last column says what version 3 does with the row:
*stands*, *reworded* (the quantity is the same and the words fit the pattern), *changed* or
*struck*, each with the reason. Work package I measures every row again on eight eyes of the
package.

### 7.1 The targets of version 2

| # | Quantity, and how it is measured on the graph | Target; tolerance for the mean of 8 eyes | Measured | Reading | In version 3 |
|---|---|---|---|---|---|
| A1 | Length of the vessels of each bed per area, by bed label, in a 1 x 1 mm window at (2, 0): projected centreline length over area | 21.0 / 26.9 / 23.6 / 21.7 mm/mm2 (Chan 2012); ± 12 % each | 21.1 ± 6.1 / 27.5 ± 4.1 / 25.3 ± 1.7 / 23.8 ± 2.3 | inside (+2, +7, +10 % in beds 1 to 3) | stands. Bed 0 by the rule that is carried; it is measured again when 3.6 is exchanged |
| A2 | The same by depth, in the layers of the layer file | same; ± 12 % | - | not measured | stands. To expect: the intermediate bed lies on two levels, and 15 % of its length is above `z_ipl_inl` - 9 um (K1) |
| A3 | Mean area of enclosed loops from wall to wall, per bed, same window | 4,940 / 3,954 / 5,424 / 6,867 um2 (Chan 2012); ± 25 % | bed 1 with the drawn vessels 3,175 ± 544 (alone 4,015 ± 510); bed 2 7,469 ± 1,269; bed 3 8,275 ± 1,306 | bed 1 inside (20 % under), bed 3 inside (21 % over), **bed 2 outside (38 % over)**; bed 0 not measured | stands. The numbers are of a raster that reaches beyond the window, so that no loop is lost at its edge. By the rule on which the builders set their numbers (the window alone) they are 3,649 / 6,181 / 6,627. The report states its rule and prints both. Bed 0 has no loops by the rule that is carried (3.6) |
| A4 | How closed a mesh is: share of the window inside enclosed loops over what a closed mesh of that loop size gives | 1; at least 0.85 for beds 1 to 3, at least 0.60 for bed 0 | 0.72 ± 0.13 / 0.78 ± 0.04 / 0.76 ± 0.10; the share itself, uncorrected: 0.89 (bed 1 with the drawn vessels; 0.64 alone) / 0.96 / 0.91 | **outside** in all three beds, as in the design the pattern starts from; bed 0 not measured | stands, and is no longer a condition of one design. The superficial bed is open by rule where it ends at a sleeve (3.3). Both numbers are reported |
| A5 | Capillary lumen, length-weighted mean and SD within the window | 6.5; 0.9 um; ± 0.4; ± 0.3 | 6.48 ± 0.30 / 6.68 ± 0.31 / 6.72 ± 0.27; SD 1.1 / 1.1 / 1.2 | inside; the SD of the deep bed at the upper edge | stands. The eyes measured had a lumen trait of 6.6 um in the median, those of the package have 6.5 |
| A6 | Share of junctions with four or more vessels; capillary length between junctions | three-way junctions; 40 to 230 um; at most 0.10; the length is reported | 0.044 ± 0.005 (by bed 0 / 0 / 0.013; 0.28 where labels meet); 69 / 69 / 72 um | inside | reworded: the pattern has no places with four vessels by rule; a junction of four is split (3.1, step 9d) but at a place of a pathway |
| A7 | Capillary length over chord between junctions, mean per vessel | 1.31 ± 0.40 on chosen segments; at least 1.10 | 1.17 / 1.16 / 1.11 | inside | stands |
| B1 | Superficial capillary length per area in a 45 um band outside the outline of the ring | 30.3 to 34.0 (Tam 2010); 28 to 37 | 33.6 ± 2.5 | inside | stands |
| B2 | Beds 1 and 2 together: first 200 um outside the outline over the plateau at 400 to 1000 um | 0.78 (Rosen 2019); ± 0.08 | 0.89 ± 0.06 | **near**: the edge is too full by 0.03 beyond the tolerance | stands |
| B3 | Beds 1 and 2 together in the rings 300 to 400 and 400 to 800 um from the centre | 35; 46 (Pinhas 2014, one focus); ± 20 % | 34.6 ± 9.6; 51.4 ± 3.2 | inside; two eyes with large zones have 20 in the first ring | stands |
| C1 | Depths at 1 mm temporal: the three highest maxima of the depth profile of all vessels that are not drawn, blurred to 6.3 um | 67 / 115 / 157 um (Lavia 2020); ± 12 um | - | not measured | stands. Untested with two levels in the intermediate bed, which may split its maximum |
| C2 | Separations there by label | 48 / 42 um; ± 8 um | - | not measured | stands |
| C3 | Intermediate bed below 26 % and below 10 % of its plateau on the temporal-superior diagonal | about 6.0 and 8.2 mm; ± 0.8 mm | - | not measured: every field measured lies at the fovea | changed: version 2 declared a miss for the second number because its mesh ended at 5 mm/mm2. The grown bed has no such end by rule (no seed below 3 mm/mm2, tips still grow in); what it does there has not been built (10, risk 5) |
| C4 | Bed 0: spacing across the fibres on circles 0.25 to 1.0 mm beyond the disc edge | 30 to 42 um (Yu 2015); inside | - | not measured | stands; with 3.6 |
| C5 | Bed 0: share of its length below the NFL/GCL border | 0; at most 1 % | - | not measured | stands; with 3.6 |
| C6 | Capillaries on the nerve head | present; more than 5 mm/mm2 | - | not measured; no field on the disc was built | stands; test 60 builds the field |
| C7 | Share of the temporal field on which the deep bed is built, and the intermediate bed at 6 mm temporal, in the eyes with the largest *t_crit* | 1; present; at least 0.99 | - | not measured | stands. `bed_present` is built so (2.2); the grown bed there is not |
| D1 | Zone area over at least 200 eyes that are not grown (outline R_w) | 0.278 ± 0.101 mm2 (Linderman 2018); mean ± 0.025; SD 0.08 to 0.12 | as built, 300 seeds: 0.270 ± 0.102; the eight grown eyes, all vessels projected: 0.282 ± 0.086 | inside | stands |
| D2 | Acircularity of the polygon through the innermost capillaries at 10 um; axis ratio; interquartile range of the long axis | 1.13 to 1.19; 1.19 ± 0.12; 47.6 degrees; tolerance 1.10 to 1.22; 1.12 to 1.24; 40 to 56 | 1.097 ± 0.022; 1.19 ± 0.085; the third not measured on eight eyes | **near** for the first (the ring is the layer model's line, an even line); inside for the second | stands. As built on R_w of 300 seeds: 1.13 ± 0.04 and 1.16 ± 0.09 |
| D3 | Deepest point of any vessel, drawn or made, inside the declared outline | 0; at most 3 um | 0.96 ± 0.62 um; at most 2.2 um in eight more eyes | inside | stands. It also counts the case that the pattern has no rule for: a drawn vessel inside the outline (10, risk 7) |
| D4 | Inner retina at the innermost capillary, over eyes | 68 and 66 ± 9 um (Chui 2014); mean 62 to 72 | - | by construction (*t_crit* 67 ± 9); not measured | stands |
| D5 | Largest circle that fits the zone of each bed label | 515 / 522 / 740 um (Bonnin 2024, 10 eyes); ± 120 um; weighs lightly | 497 ± 81 / 590 ± 74 / 729 ± 100 | inside | stands |
| D6 | The terminal ring is one closed chain of capillaries of the role of the ring | yes; every eye | 16 of 16 eyes | inside | reworded (role 8). It is now also an invariant: the ring is laid as one chain (test 44) |
| E1 | Terminals of drawn vessels in the field with no vessel at them | 0; 0 | 0 in sixteen eyes (field proper); no drawn vessel beyond its last junction | inside | reworded: version 2 counted tips "with no root within 30 um" of its plan of places. By the builders' record 0 to 2 terminals stay bare in the built boxes of the 3 mm fields and 23 in that of one 6 mm field, outside what was measured (5.2); a bare terminal is listed in the description |
| E2 | Arterial pathways by the first bed that their blood meets, superficial : intermediate : deep | 79 : 21 : 0 (An 2020); ± 7 points | - | not measured | stands. By rule 21 % of the arterial pathways are drawn to feed the intermediate bed straight (4, item 5) |
| E3 | Inlets of the deep bed that do not come from the intermediate bed, as a share of its inlets | 0 where bed 2 exists (An 2020, Cabral 2022, Bonnin 2024); at most 1 % | 44.1 inlets per mm2: 43.9 from the intermediate bed, 0.19 by an arteriole straight from a drawn artery, 0.19 from the superficial bed (0.9 %) | inside by count. By the solve of one eye the deep bed takes 0.31 of its inflow through capillaries between beds and 0.69 through arterioles between beds | changed: version 2 asked that the inflow come "through a diving arteriole", which was its own design. The sources say that the deep bed is fed from the intermediate bed, and the measurers held the pattern against that |
| E4 | Collecting venules per mm2 of the ring 0.5 to 1.4 mm; their lumen | 3.5 to 4.3; 18.8 ± 4.0 um; tolerance 3 to 5; 15 to 21 | 4.33 ± 0.69; 19.2 ± 1.1 | inside | stands |
| E5 | Venous pathways that carry blood of bed 3 | 35 to 39 %; 28 to 46 % | - | not measured | stands. By rule 37 % are drawn so, and more after the rule of cover (4, item 5) |
| E6 | Pathways per mm2: parts thinner than 20 um that leave a vessel of 20 um or more, with something attached; feeding, draining | 9 to 11.6; 10 to 11; tolerance 7 to 13 | - | not measured | stands; it is a number of the trees and waits for section 4 |
| F1 | Nodes of vessels that are not drawn, other than roots, out of balance by more than 1e-9 of their throughput | 0; 0 | largest imbalance 1.5e-9 of the throughput (one eye, the measurer's solver) | at the bound | changed: version 2 counted the nodes of drawn arteries too. In the solve that is carried a drawn row has the flow of the node table and a root the demand of the tissue nearest to it (5.4), so a drawn artery is out of balance by rule. It is also a test (47) |
| F2 | Blood delivered to the veins over nominal, per tile of 1 mm2 | 1; 0.9 to 1.1 | - | not measured | stands |
| F3 | Flow per capillary within 0.75 mm of the fovea (mean per vessel between junctions); speed of red cells there | 19.9 pL/s; 1.18 to 1.49 mm/s; ± 25 %; 1.0 to 1.6 | 17.3 ± 4.1 pL/s (12.1 to 22.4); 0.93 ± 0.24 mm/s (0.59 to 1.36) | flow inside in the mean, three of eight eyes under; speed **near** (under the range in the mean) | stands |
| F4 | SD over mean of capillary speed per vessel between junctions, per bed | 0.50 ± 0.056 (Bedggood and Metha 2012); at most 0.90 / 0.90 / 0.95 | 1.41 ± 0.12 / 1.10 ± 0.05 / 1.04 ± 0.06 | **outside** | stands; owed (5.4) |
| F5 | Share of the capillary length of a bed below a tenth of its mean speed | about 2 % of capillaries without red cells; at most 6 % | 13.0 / 9.6 / 9.6 % | **outside** | stands; owed |
| F6 | Speed in bed 3 over that in beds 1 and 2 | 0.7 (Hwang 2023); ± 0.15 | 0.64 ± 0.07 (one eye at 0.52) | inside | stands |
| F7 | Pressure that the solve needs at the arterial roots, weighted by inflow, beside that of the tree; share of arterial roots whose tree pressure lies below the solved one | order of 5 to 15 mmHg from arteriole to venule, no measurement in man; reported | 67.8 ± 16 mmHg (39.2 to 94.6) beside 46.8 ± 2.9; the highest single root 142 to 893; 0.64 of the roots of one eye | no target: the solve needs 21 mmHg more than the tree has | stands as a report |
| F8 | Venous roots that give blood to the beds | 0; at most 1 % | 4.5 ± 1.7 % | **outside** | stands; owed |
| F9 | Mean speed in the terminal ring over that of bed 1 at 400 to 1000 um outside it | about 1; at least 0.6 | - | not measured | stands |
| G1 | 3 mm at the fovea: artery-vein crossings among drawn vessels | 17.2 ± 8.4 marked on 39 images (ROSE-O: Ma 2021, Hao 2022, doi:10.5281/zenodo.12775880); 10 to 28 | - | not measured for this pattern (about 80 in every design before it; the rule is unchanged) | stands; a number of the trees, waits for section 4 |
| G2 | Same field: crossings between any two vessels of kinds 1 and 2 with lumens of 15 um or more | same; 10 to 28 | - | not measured | stands; with section 4 |
| G3 | Drawn arterioles and venules across the 1.2 mm circle | 9 pairs; 7 on OCTA; reported | - | not measured; 23 drawn vessels of 20 um and more enter a 3 mm field (passed on by the builders, unverified) | stands; with section 4 |
| G4 | Pairs of an artery and a vein of the node table whose lumens overlap in space | 0; 0 | 6 of 623 crossings in eight eyes | **near** | stands |
| H1 | Vessels that are not drawn through the lumen of a drawn vessel: crossings at one depth per mm2; length inside such a lumen | 0; 0 | 14.2 ± 4.8 per mm2; 0.44 ± 0.15 mm/mm2 | **outside**, as in every design that carries the drawn vessels in this way | reworded (version 2 gave a length per field). Open (10, risk 9) |
| H2 | Length of drawn vessels whose wall is below z_inl_opl | 0; 0 | - | not measured (no peripheral field) | stands; the limits that version 2 wrote against it are not carried (3.4, rule 5) |
| H3 | Length taken out of what is saved by the removal of dead branches (3.2, step 11), over the length not drawn there; pieces left standing on no way in what is saved | 0; at most 0.5 %; 0 | 0.46 % (0.16 to 0.78 % by field, 50 fields); none left in 49 fields, 21 pieces (one vessel of 0.22 mm) in one | **near**: single fields over | reworded: version 2's small parts and repairs are gone; the removal is one rule |
| H4 | Places of the plan that found no junction within `place_reach` | 0 | - | - | **struck**: there is no lattice of places. What it guarded is counted by E1 and by `Bed.place_node` (a place to which no vessel came is listed in the description) |
| H5 | 3 mm at the fovea: share of the length of bed 1 in its largest connected part | near 1; at least 0.95 | 0.948 ± 0.022 (0.916 to 0.985); 0.938 on eight more eyes (0.902 to 0.976); beds 2 and 3: 1.00 | **near**: under 0.95 in ten of sixteen eyes | stands. The cost of the sleeve (D19) and of the dip (3.2, step 5) |
| I1 | Beside drawn arteries of 20 to 70 um: superficial capillary length within 20 um of the wall over the plateau | near 0; at most 0.10 | 0.047 / 0.057 for 20 to 30 / 30 to 45 um (eight 3 mm fields); 0.048 / 0.040 / 0.017 with 45 to 70 um (one 6 mm field) | inside | stands |
| I2 | The same arteries: width of the zone by the length that is missing; spread of it between the classes | 36 to 39 um a side (Tang 2021); tolerance 25 to 45; spread at most 8 um | 29.8 / 26.0 (3 mm fields); 28.8 / 31.7 / 33.3 (6 mm field) | inside the tolerance, under the published width | stands |
| I3 | Beside arterial twigs under 15 um: distance from the wall at which the density reaches half of its plateau | 0; at most 5 um | 0 um; 0.84 and 0.74 of the plateau within 20 um | inside | reworded: version 2 said "pathway vessels", which its cut by flow defined |
| I4 | Beside drawn veins under 45 um: the same distance | 0; at most 5 um | 0 um; 0.87 / 1.0 / 0.81 of the plateau within 20 um | inside | stands |
| J1 | Two fields of one eye: pieces of the smaller without the same piece in the larger; with another lumen | 0; 0 | 0 and 0 in 64 comparisons on twelve eyes | inside | changed: these two are requirements (6, R1) and tests (50), no longer targets. Version 2's third part (the flow of a piece within 2 %) is struck: the flow near the edge of what is saved depends on the cut (5.4), and nobody compared flows |
| K1 | Between 1 and 3 mm from the fovea: share of the deep bed that lies in the slab a device calls deep, by the rule of each preset and the layer file. Beside it: the slab of the intermediate bed | 1; at least 0.95 for each rule | deep bed not measured; intermediate bed: 0.149 of its length (0.093 to 0.207 by eye) above `z_ipl_inl` - 9 um, none below `z_ipl_inl` + 15.6 um | not measured | stands. New fact: a seventh of the intermediate bed falls into the superficial slab of the preset that cuts 9 um above the IPL/INL border (10, risk 6) |

The slab rules for K1 (from version 2; depths in the names of the layer file, an offset added
downward; `z_rpe` is the surface that a device fits, `rpe_share` = 0.25 of the distance from
the external limiting membrane to Bruch's membrane above Bruch's membrane, as built):

| Preset | Superficial slab | Deep slab |
|---|---|---|
| Optovue (AngioVue) | `z_ilm` to `z_ipl_inl` - 9 um | to `z_opl_onl` + 9 um |
| Topcon (Triton) | `z_ilm` + 2.6 um to `z_ipl_inl` + 15.6 um | to `z_ipl_inl` + 70.2 um |
| Zeiss | `z_ilm` to 0.7 (`z_rpe` - 110 um) | to `z_rpe` - 110 um |

### 7.2 Targets that the third round added

Each was a row of the measurers' table; where the sources give no number, the row is
reported and has no tolerance.

| # | Quantity, and how it is measured on the graph | Target; tolerance | Measured | Reading |
|---|---|---|---|---|
| A8 | Spread between eyes of the length per area of a bed (SD over mean), beds 1 to 3; their sum | 0.10 in vivo (Pinhas 2014, 16 eyes); no tolerance | 0.11 / 0.06 / 0.09; 0.08 | inside |
| A9 | Capillary length of the intermediate bed over that of the superficial bed, in the ring 0.5 to 1.4 mm | 0.88 (Chan 2012, at 2 mm); reported | 1.03 (26.3 against 25.6 mm/mm2) | no tolerance; the intermediate bed is longer than the superficial one in the ring |
| A10 | Enclosed loops under 100 um2 between centrelines, per mm2 (bed 1 with the drawn vessels / bed 2 / bed 3) | 0 | 71 ± 21 / 7.6 ± 4.5 / 10.1 ± 2.3 | **outside** for bed 1: the sheet passes under drawn vessels, whose centrelines close slivers with it in projection |
| B4 | Direction of the superficial capillaries to the radius from the foveal centre (cos^2; 0.5 without order): 30 to 300 um outside the edge of the zone; in bands 10 to 30 / 30 to 60 / 60 to 100 / 100 to 150 um behind the ring | below 0.5; about 0.4 in the bands. Both from hand tracings as two builders measured them, each with his own code (0.30, and 0.39 to 0.46, on regions 1 to 30 of Giarratano's set; 0.40 and 0.41 within 60 um of the border); not repeated by the measurers | 0.45 ± 0.03; 0.43 / 0.42 / 0.39 / 0.42 | inside: no spokes and no second ring |
| D7 | Area of the zone of the graph over that of the declared outline | 1 (the declared outline is the label of the zone); reported | 1.008 ± 0.002 | inside |
| E7 | Draining places of the intermediate bed per collecting venule of the deep bed; share of the collecting venules with one within 60 um | 1.53 (An 2020); 0.85 to 0.97 | 1.56 ± 0.23; 0.87 ± 0.11 | inside |
| E8 | Order of the deep bed: cos^2 of its capillaries to the direction of the nearest foot of a collecting venule, 15 to 50 / 50 to 100 / 100 to 150 / 150 to 250 um from it | above 0.5 (vortices: Xu 2019; no number) | 0.67 / 0.64 / 0.63 / 0.62 | inside |
| H6 | Two vessels of one bed that cross at one depth without a junction, per 3 mm field (the three beds together) | 0; at most 10 | 4.5 (0 to 10 by eye); 8, 12, 4, 8 in four more eyes | inside in the mean; one eye over |
| H7 | Capillaries of two different beds with lumens through each other, per 3 mm field: superficial with intermediate / intermediate with deep / superficial with deep | 0 | 8.9 (2 to 16) / 0 / 0; all within 0.5 mm of the centre | **outside** for the first (10, risk 8) |
| H8 | A capillary of a bed and a vessel between beds with lumens through each other, per 3 mm field, by bed | 0 | 16.8 / 33.2 / 24.9 | **outside**, as in every design before |
| H9 | In the field proper: blind ends of vessels that are not drawn; parts without a drawn vessel; vessels on no way from a drawn artery to a drawn vein; parts joined to arteries only or to veins only | 0 each | 0 each, in sixteen 3 mm fields and one 6 mm field | inside. Also an invariant (test 43) |
| L1 | Direction of the capillaries to the way from the nearest drawn artery to the nearest drawn vein (cos^2; pieces between such a pair, both within 0.3 mm), by bed | above 0.5 in the superficial bed (capillaries run from arteriole to venule: Balaratnasingam 2018, An 2020; no number) | 0.66 / 0.55 / 0.51 | inside |
| L2 | Rows: for neighbours side by side 20 to 60 um apart, the mean of cos 2(difference of their directions), by bed | positive in the superficial bed; no number | 0.087 / -0.018 / 0.066 | inside: weakly positive |
| L3 | Length of the vessel that runs straight on through junctions (150 degrees or more) on which a random place lies, by bed | no number; reported | 193 ± 15 / 215 ± 12 / 237 ± 12 um | no target |
| M1 | The intermediate bed inside the thickness that the layer model gives it (2.2), 1.5 mm and more from the centre: share of its length with the centre outside; with the lumen reaching outside | 0; 0 | 0; 0.003 (0 to 0.008) | inside |
| M2 | Inclination of the capillaries to the plane, mean, by bed, in the ring 0.5 to 1.4 mm | the intermediate bed the most three-dimensional (Chan 2012, An 2020; no number) | 22.1 / 17.1 / 4.2 degrees (at 2 mm nasal 16.0 / 13.7 / 3.6) | **near**: twice the inclination of the design before, and not the steepest of the three |
| M3 | Loops of the intermediate bed at 2 mm nasal: share of the window in closed loops for both levels projected; for either level alone | "few closed loops within the plane" (Chan 2012, An 2020; no number); reported | 0.96; 0.002 and 0.001 | no target: closed in projection, open level by level |
| N1 | Cost of one field on an idle machine: 3 mm; 6 mm | at most 20 s and 1 GB; at most 60 s and 2 GB | 10.4 to 11.1 s, 0.37 to 0.46 GB; 25.1 s, 0.68 GB (four cores at a load of 4.5); at a load of 7 to 9: 9.5 to 23.3 s and 21.6 to 59.5 s | inside at that load, with nothing to spare on a fuller machine. A bound of a test at three times the requirement (53) |

Three findings of the same measurement are **not** targets of the graph and are listed so that
nobody takes the table for the whole picture. They were made on rendered pictures of
superficial and deep slabs beside real scans of two devices (neither a test part), through an
instrument model that is not part of this specification: the rendered superficial slab of the
pattern is more closed than a real one (share of the slab inside closed loops 0.385 where
real scans of one device have 0.158), its deep slab is the least closed of the four designs
measured and still about three times as closed as real, and straight vessels to the fovea, an
even deep slab and crisp lines were found in every design alike, which points at the trees
and the renderer and not at the beds.

### 7.3 What was not measured for this pattern

A2, C1 to C7, D4, E2, E5, E6, F2, F9, G1 to G3, H2 and K1 (deep bed); every field that does
not lie at the fovea (the disc, the temporal field, a field of 12 mm); the third number of D2
(it needs many eyes). The eyes of the package have not been measured at all: what the table
holds was measured on the prototype's eyes, whose traits and whose draws for pathways,
crossings, courses, waviness and the bed of the nerve fibre layer are others (6.1). The
pattern is the same hash for hash; work package I measures the eyes of the package and puts
the two tables side by side.
