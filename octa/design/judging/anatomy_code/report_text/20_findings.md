## What each design gets wrong that its designer did not say

Faults that the designers name themselves (uneven flow, short capillaries between junctions,
lumen share below Chan's, the counts inherited from the node table, and others) are in the table
and are not repeated here. "8 eyes" are eyes 2001, 57 and 1 to 6.

### mesh

1. **A third of the blood of its beds appears at nodes that no vessel feeds.** 35 ± 3 % of the
   blood that enters the beds (8 eyes) comes out of 18 ± 3 nodes per mm2 that lie off the drawn
   vessels, on vessels of role 'a1' inside the superficial, intermediate and deep meshes; a
   quarter of the blood of the deep bed appears in the deep bed itself. In the 3 mm field of eye
   2001: 144 such nodes, 8,016 pL/s, none with a net inflow (found by the judge's code and again
   by a second reading of the designer's files with pandas). Cause, read in `build.py`: every
   node along a feeding vessel is taken as a "port", and the demand of a tissue site whose own
   arteriole has no port is injected at the nearest of them in projection, in whatever bed it
   lies. Consequences: the drawn arteries give the beds 0.105 uL/min per mm2 and the veins take
   0.162; every feeding vessel carries too little; "the deep bed is fed from the intermediate
   bed" holds for three quarters of its blood. The network's description reports a "largest
   residual over inflow" of 1.9e-13 and the design lists "inflow equals outflow" as an
   invariant: both are true of the sum, not of the nodes.
2. **Blood runs away from the disc on 11 to 16 % of the length of the drawn veins** (3 mm
   fields), and with the flows of the drawn vessels each 3 mm field has two closed circuits of
   flow (1.06 mm of vessel, up to 640 pL/s).
3. **Drawn arteries and veins run through each other** at 26 of 76 crossing pairs in the 3 mm
   field of eye 2001, 104 of 228 in the 6 mm field, 13 of 27 in the temporal-superior field and
   36 of 125 in the disc field (lumens overlapping by up to 26 to 110 um). The designer names
   "crossing order per 0.2 mm cell" as a weakness, not that a third to a half of the crossings
   are not resolved in depth.
4. **Capillaries inside wide vessels.** 34 mm of capillary of all four beds lie inside the
   lumens of drawn vessels in the 6 mm field (0.67 mm per mm of drawn vessel of 40 um or more,
   up to 53 um inside), 15 mm in the temporal-superior field, 35 mm in the disc field. The
   designer says the bulge of the inner limiting membrane is not modelled, not that the beds
   pass through the large vessels.
5. **Venous end twigs that collect nothing**: 20 % and 38 % of them in the two 3 mm fields, 15 %
   in the 6 mm field (arterial: 7 to 9 %); a quarter of the thin venous parts of the trees
   have nothing attached (5.4 of 7.2 per mm2 are attached; feeding 5.8 of 6.6). The designer
   gives pathways "with at least one port", which says the same of pathways only.
6. **The superficial bed is too sparse far out**: 0.31 to 0.47 of its plateau from 5.5 to 7.5 mm
   and 0.18 at 7.5 to 8 mm on the temporal-superior diagonal, where the device ratio is 0.49 to
   0.54 at 8 mm. The designer mentions a slip in this decline that was corrected.
7. **The outline it declares is not the zone of its graph**: the vessel-free face is 7 ± 6 %
   larger, and vessels lie up to 37 ± 13 um inside the declared outline.

### units

1. **Half of the junctions of its beds join four or more vessels** (52 %; 'mesh' 7 %, 'growth'
   19 %): two families of trees are laid over the same points. The design says how a bed is
   made, not that most of its junctions are crossings with a node in them. Real capillary
   junctions are three-way.
2. **Labels and depth disagree for the bed of the nerve fibre layer.** 14 ± 2 % of the capillary
   length in the slab of the ganglion cell layer at 2 mm nasal is labelled nerve fibre layer,
   and 5 % of that bed lies below its layer in the disc field. By label the superficial bed
   therefore has 21.6 mm/mm2 (target 26.9), by depth 25.3. A slab cut by label and a slab cut by
   depth are different pictures.
3. **Pressure is given at a sixth of the capillary nodes only** (15 to 19 %; the others are empty),
   and is relative to its drains (blood joins the veins at 2 to 7 mmHg), so "arterial side" cannot be
   read from the network as its design says.
4. **Blood runs the wrong way at a few per cent of its connections**: 4.4 ± 1.5 % of the
   connections on drawn arteries take blood out of the beds, 3.8 ± 1.3 % of those on drawn
   veins give blood to them.
5. **It adds the most vessels to counts that are already too high**: with its own arterioles
   and venules a 3 mm field has 85 and 76 crossings of an artery and a vein between vessels of
   12 um or more (node table 56 and 30) and 59 and 52 vessels of 10 um or more across the
   1.2 mm circle (node table 41 and 43). The designer names the engine's 25 and 20 as the first
   thing that gives the slabs away, not that the design adds a third to them.
6. **Far out, drawn vessels leave the inner retina of its layer model**: 18 % of the drawn length
   in the temporal-superior field has its wall below the outer plexiform layer (up to 121 um
   below), and 25 mm of capillary lie inside drawn lumens there (1.9 mm per mm of wide vessel,
   the most of the three). The designer reports "8 % of crossings".
7. **Capillaries of the nerve fibre layer are spaced 39 to 48 um** across the fibres within 1 mm
   of the disc edge by the judge's count (measured 30 to 42), not 30.5 to 38.1.
8. The node table of a network holds 390 to 960 nodes that no vessel uses.

### growth

1. **Drawn arteries and veins run through each other** at 16 of 76 crossing pairs in the 3 mm
   field of eye 2001, 33 of 228 in the 6 mm field and 45 of 125 in the disc field (by up to 26
   to 128 um); none of 27 in the temporal-superior field. The design says the lower vessel dips
   under the upper one over three vessel widths; the delivered vessels are straight between
   the nodes of the node table and the dip is not in them.
2. **Capillaries do not pass under wide vessels, they pass through them.** 56 mm of capillary
   lie inside drawn lumens in the 6 mm field (1.07 mm per mm of drawn vessel of 40 um or more,
   up to 79 um inside), 46 mm in the disc field: mostly the bed of the nerve fibre layer
   (27 and 29 mm) and the superficial bed (24 and 15 mm), which the lowering under wide vessels
   does not move.
3. **Its capillary-free zone is not free.** Beside arteries of 20 um and more the superficial
   capillary length within 20 um of the wall is 32 to 63 % of the plateau (5 eyes), the zone is 5
   to 14 um wide by what is missing (measured 36 to 39), and the density reaches half of the
   plateau 5 to 21 um from the wall. The mean distance to the nearest capillary, the number the
   designer gives, is 48 to 51 um and does agree.
4. **A third of the venous end twigs collect nothing** (29, 40 and 29 % in the three macular
   fields of the two delivered eyes); 38 % of the thin venous parts of the trees have nothing
   attached (4.5 of 7.2 per mm2). All of these twigs carry the flow of the node table.
5. **No rise of density at the foveal edge.** The first 200 um outside the ring hold 0.99 of the
   plateau of the superficial and intermediate beds (measured 0.78); from the edge to 500 um
   the three beds hold 61 mm/mm2 (38 measured at one focus; 'mesh' 38, 'units' 55).
6. **Its own further eyes break its invariants**: eye 3 has a blind end in the superficial bed,
   eye 5 an island of 0.69 mm of vessel joined to neither an artery nor a vein; the 3 mm field
   of eye 2001 has 11 pieces with a flow of exactly zero.
7. **It doubles the bifurcations a grader could see**: nodes where three vessels labelled artery
   or vein of 10 um or more meet, the widest of 20 um or more: 186 and 138 in the two 3 mm
   fields (node table 98 and 63; 80.5 ± 18.5 are marked on real images).
8. **Blood enters beds from veins**: 1.6 ± 1.7 % of the connections on drawn veins give blood
   to the beds, and 1.8 % of the inflow of the deep bed arrives through vessels labelled venule.
9. **Part of the bed of the nerve fibre layer lies below that layer**: 10 % of its length in the
   disc field (relative depth up to 1.24 of the layer).
10. Speed in the deep bed is the same as in the two beds above (0.96 to 1.03 by four ways of
   counting), not 0.81.

### All three

- **The bed of the nerve fibre layer is not a mesh.** A seventh of a 1 mm window at 2 mm nasal
  lies inside enclosed loops of that bed (13 to 16 %), against 61 to 76 % for the other beds.
  'units' says so; 'growth' reports a loop area that meets the target, which is true of the
  few loops it has (31 per mm2).
- **Speed in drawn arterioles** of 20 to 40 um is 1.3 to 2.9 mm/s against 8.9 mm/s measured in
  one arteriole of 28 um. Only 'mesh' says so.
- **Capillaries inside drawn lumens**, as above; and far out (temporal-superior field) 6 %
  ('mesh'), 18 % ('units') and 9 % ('growth') of the drawn vessel length reaches below the inner
  retina of the design's own layer model.
- **The labels of kind follow the role of a vessel, not its calibre**: vessels labelled artery or
  vein under 8 um and vessels labelled capillary of 10 to 14 um occur in all three.
