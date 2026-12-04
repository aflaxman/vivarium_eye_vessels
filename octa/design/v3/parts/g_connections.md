
## 5. Connections and flow

**What is not carried from version 2, and why.** Version 2's 5.1 and 5.2 specified a lattice of
feeding and draining places over the fine retina, the move of a place out of a sleeve, ties
by nearest pairs with the terminals first, take-overs by bare terminals, trunks of collecting
venules chosen by a hard core, and terminal arterioles and converging venules marked along
the deep mesh. None of it was built: it was written for the honeycomb and was to be proven by
the wiring experiment of its work package 7, and the packages which that experiment needs
(the generators and the fields, 5 and 6) were not built before the honeycomb was replaced.
The grown pattern meets the trees at their terminals, as its starting design
did, and its wiring is whole by a rule on the graph (3.2, step 11). What version 2's plan was
for, an even flow, is what the pattern does not have (5.4). The struck rules stay readable in
version 2 (its 5.1 and 5.2); a repair of the flow may take them up again.

### 5.1 Where a pathway meets the beds (from the prototype; `places`)

The pathways of a field are those of the plan whose terminal lies in the built box, in the
order of the rows of their terminals. Of the twig of each, the rows that are nodes of the box
(3.4, rule 1) are known with their distance along the twig from the terminal. A pathway whose
terminal lies within 1.02 disc radii of the centre of the disc is *on the nerve head* and has
the kind "S" in this field, whatever the plan drew; every other is *off the nerve head*. The
terminals, the twigs and the rows are those of the drawn table (4): with stems the places
below stand on the nodes of stems, and on kept rows where a twig runs on into them. E is the
key of the eye; "the cell" of a place is its 1 um cell; a place "in a sleeve" is as in 3.3.
"point(s)" of a pathway is the point 14 um from its terminal in the direction 2 pi hash(E,
place, cell of the terminal, 30 + s). The three functions are given the plan, the drawn
vessels of the box and the fields of the box (`fields.Drawn`, `fields.BedFields`), and each
returns the places of its bed with, for every pathway of the field, where its places stand
among them (`PathwayPlaces`, 1.1).

**An arm** of a pathway at a place is a tip whose first steps are a vessel of the pathway
(with a radius, a kind and a role) and which then goes on as a capillary. n arms of the length
l at a place, with the number s: the first has the direction 2 pi hash(E, place, cell, s), or,
where a point to turn away from is named, the direction from that point to the place; arm k
(0 to n - 1) has that direction + 2 pi k / n + 0.5 (hash(E, place, cell, s, k + 1) - 0.5)
radians, no free step, and max(1, round(l / 0.010)) arm steps (halves to the even number: 8
for 0.085 mm).

**The superficial bed** (`superficial_places`). In this order, which is also the order of the
places:

1. *On twigs.* For a pathway whose kind holds S: the rows of its twig within `twig_reach` = 0.3
   mm along the twig from the terminal.
2. *Kept apart.* A feeding row of item 1 that lies within `apart` = 0.10 mm of a draining row
   of item 1 (of any pathway) goes; a pathway that would lose all its rows keeps the one
   farthest from its terminal. Then the same for the draining rows against the feeding rows
   that are left.
3. *Not closer than the bed is dense.* gap = 0.8 / sqrt(max(240 x *density* x *density_bed_1* x
   fall_1^2 x g_1, 1)) mm, read at the terminal (`points`: 240 per mm2; fall_1 and g_1 of 2.2,
   `Layers.fall(1)` and `Layers.filled(1)`): 52 um on the plateau. From the terminal upward a
   row stays when it lies at least gap, in a straight line, from the last row that stayed;
   the first row of the list always stays.
4. *Places.* Every row that is left and is not in a sleeve is a place on its drawn node: the
   draining ones in the order of the rows, then the feeding ones. Each sends two tips. With
   beta the direction of the vessel at the node towards its root (the direction of the sum
   of the unit vectors of all drawn pieces that end at the node, each from the side of its
   row to the side of the parent: two of them inside a vessel, three at a fork, one at a
   terminal), tip k (0 or 1) leaves at beta + 180 + s (25 + 30 u) degrees at a terminal and
   at beta + s (75 + 30 u) degrees elsewhere, u = hash(E, place, cell, 20 + k), s = +1 when (k
   is even) = (hash(E, place, cell, 19) < 0.5) and -1 otherwise: to the two sides of a twig,
   and forward at its end. Its free steps are ceil((the sleeve number of the node + 0.012) /
   0.010) + 2, with the sleeve number of 3.3, which at a place is at most r + 2 um and is
   read all the same (0 on a vein): 4 steps, and 5 where the number passes 8 um.
5. *Veins that take capillaries directly.* A node of a drawn vein (a row or a point between)
   of `vein_strip_from_um` = 15 um and more whose lower wall lies less than 5 um above the
   sheet (`bed_depth(1)` - depth - radius < 5 um) and is not in a sleeve is a draining place
   with one tip (tip 0 of item 4) when hash(E, place, cell, 15) < 0.12 x sqrt(fall_1^2 x g_1)
   (`spare_drains`); in the order of the numbers of the nodes.
6. *Thin twigs take capillaries anywhere.* For a pathway whose kind holds S and whose twig has
   two rows or more among the nodes of the box: every node on its twig (3.3) within 0.3 mm of
   the terminal in a straight line, with a lumen under `twig_ports_under_um` = 15 um, not in a
   sleeve and not yet a place, is a place without a tip, feeding on an arterial and draining
   on a venous twig: a tip that arrives fuses. Pathway by pathway in the order of their
   terminals, the nodes of each in the order of their numbers.
7. *Twigs at the ring* (when the rules of the fovea apply): every node on the twig of a
   pathway of the field, of whatever kind, that lies less than 39 um outside the declared
   outline (`ring_twig_reach` 0.035 + `ring_band`), not in a sleeve and not yet a place,
   likewise, in the order of the numbers of the nodes.
8. *The chain of the ring* and the tips that leave it (3.2, step 4).

Every place of items 4 to 8 is a port (3.1, 7.1). No place of the intermediate or of the deep
bed is one.

**The intermediate bed** (`intermediate_places`).

1. *Arrivals.* Every end of a tip that left the superficial bed is a passing place that sends
   one tip, along the heading that the tip had.
2. *Where the bed is.* The intermediate bed "is at q" when q lies farther than 1.03 disc radii
   from the centre of the disc, not inside R_2 + 0.02 mm (when the rules of the fovea apply),
   and fall_2^2 > 0.04 there (`Layers.fall(2)`).
3. *Beyond the end of the bed.* A venous pathway whose kind holds I, whose terminal lies off
   the nerve head and farther than `foveal_reach[1]` = 1.5 mm from the fovea, and at whose
   point(1) the bed is not, drains the deep bed instead: its kind becomes "D", or "SD" if it
   held S. The beginning of its collecting venule is its terminal (4), unless the plan had
   drawn it one.
4. *Venules.* A venous pathway whose kind holds I and at whose point(1) the bed is has a
   draining place there, with two arms of 0.085 mm (`arms_icp_drain`; number 41): venules of
   the bed (role 3, radius 0.5 x lumen x `v1`).
5. *Hubs.* An arterial pathway off the nerve head, of either kind, has its hub at point(6);
   but when a draining place of item 4 lies within 0.15 mm of its terminal, at the distance
   d, the hub lies (0.10 - 0.5 d) mm from the terminal on the side away from that place. If
   the bed is at the hub, the hub is a feeding place with three arms of 0.085 mm
   (`arms_icp_feed`; number 42; the first away from that draining place where there is one):
   arterioles of the bed (role 2, radius 0.5 x lumen x `a1`).

**The deep bed** (`deep_places`). "The deep bed is at q, with the margin m" when q lies
farther than 1.03 disc radii from the centre of the disc and not inside R_3 + m.

1. *Arrivals.* Every end of a tip that left the intermediate bed is a feeding place that sends
   one tip along the heading that the tip had. Nothing else of the upper beds feeds the deep
   bed but the capillaries of 5.2.
2. *Collecting venules.* A venous pathway whose kind holds D, and at whose beginning of the
   plan (4) the deep bed is with the margin 0.03 mm, has a collecting venule in the plane of
   the bed. Its foot is point(2) where the bed is (margin 0), and else the beginning itself.
   With c the vector from the beginning to the foot and l its length, the venule is the chain
   of draining places at beginning + s c + 0.12 l (2 hash(E, collecting, cell of the
   beginning, 4) - 1) sin(pi s) n for s = k / count, k = 0 to count, count = ceil(l / 0.010)
   (one place when l is nothing), n being c turned by 90 degrees and normalised. Between
   neighbours runs a fixed vessel of role 6, towards the foot, whose radius rises in equal
   steps from r_0 = `collecting_begins` (0.8) x 0.5 x lumen x `v3` at the beginning to r_1 =
   0.5 x lumen x `v3` at the foot: piece m of the count pieces (m from 0) has r_0 + (r_1 -
   r_0) m / (count - 1), and a venule of one piece has r_0. Three arms of 0.085 mm leave the
   beginning (`arms_dcp_drain`; number 43; the first away from the foot) and, when l is not
   nothing, three the foot (`arms_dcp_foot`; number 45; away from the beginning): venules of
   the bed (role 3, `v1`). The swirl of the venule (3.2, step 6) is `swirl_deg` (30) x (2
   hash(E, swirl, cell of the beginning) - 1) degrees. Set on: the three venules at the foot
   on the count of vessels at a foot in another design of round 2 (3.0 vessels at a foot) and
   on eye 6001.
3. *Landings.* An arterial pathway off the nerve head (in a built box that holds a draining
   place of the deep bed; a box without one has no landing) reaches the deep bed at one or
   two places: want = clip(1 + floor(its flow / 600 pL/s), 1, 2) (`landings`,
   `flow_per_landing`). Candidates are the sixteen points 0.06 and 0.11 mm from its hub (the
   place of item 5 above; or point(6) where the hub is no place, because the intermediate bed
   is not there), in the directions 0, 45, ... 315 degrees, at which the deep bed is with the
   margin 0.02 mm. They are gone through in the order of falling (distance to the nearest
   draining place of the bed + 0.02 hash(E, place, cell, 8)), of equal ones the first in the
   order of the sixteen (the eight directions at 0.06 mm, then those at 0.11 mm); one is
   taken when it lies farther than 0.10 mm from every draining place and farther than 0.08
   mm from those taken, until want are taken. Each is a feeding place with two arms of 0.085
   mm (`arms_dcp_feed`; number 44; the first away from the nearest draining place):
   arterioles of the bed (role 2, `a1`).

Measured: collecting venules 4.33 +- 0.69 per mm2 of the ring 0.5 to 1.4 mm, lumen 19.2 +- 1.1
um (3 to 5; 15 to 21 asked); 3.75 vessels of the deep bed at a foot; draining places of the
intermediate bed per collecting venule 1.56 (published 1.53), and 0.87 of the collecting
venules have one within 60 um (0.85 to 0.97 published); inlets of the deep bed 44.1 per mm2,
of which 43.9 from the intermediate bed, 0.19 by an arteriole between beds and 0.19 from the
superficial bed (target E3 asks at most 1 % otherwise: met by count; by the solve of eye 6001,
0.31 of the inflow of the deep bed comes through capillaries between beds and 0.69 through
arterioles between beds). These numbers are by the measurers' reading of a network, from
labels and geometry and not from the roles of this text, and work package L ports that
reading (7.2): a *collecting venule* is a vessel of the bed label 4 labelled vein, with a
lumen of 10 um or more, that touches a node on which a piece of the deep bed stands, its foot
being that node, and feet nearer than 40 um to each other are one venule; its lumen is the
mean by length over the first 30 um from the foot; an *inlet of the deep bed* is a vessel of
the bed label 4 that touches such a node and is no collecting venule, sorted by what stands
at its other end; a *draining place of the intermediate bed* is a node on which a piece of
the intermediate bed stands and that a vessel of the bed label 4 labelled vein, or a drawn
vein, touches.

### 5.2 Vessels between beds, and ties (from the prototype; `capillaries`, and `places` for item 4)

"A node of a bed" in this section is a node of 3.0: one on which a piece of the bed stands
when the bed is handed on and that is no place. A node of a drawn vessel, a node of the chain
of the ring, a hub, a venous place, a node of a collecting venule, a landing and an arrival
are places: none is chosen in item 3, none is the far end of a vessel of item 2, 3 or 4, and
none counts as a bed above in reach (3.0, c). A node that a crossing or the splitting of a
junction made on a fixed vessel is a node of the bed (in eye 6003 a capillary between beds
stands on such a node of the ring).

1. **The vessels of a pathway** (made when all three beds stand). "Has a vessel" says of a
   place that a piece came to it in growth.
   - Venous: if its place of the intermediate bed has a vessel, a venule between beds (role 5,
     radius 0.5 x lumen x `v2`) runs from that place to the terminal. If the foot of its
     collecting venule has a vessel, a venule between beds (0.5 x lumen x `v3`) runs from the
     foot to that place of the intermediate bed, or to the terminal where there is none: no
     such place, or one to which no vessel came.
   - Arterial: if its hub has a vessel, an arteriole between beds (role 4, radius 0.5 x lumen x
     `a3`) runs from the terminal to the hub. From the hub, or from the terminal where the
     hub is no place or no vessel came to it, an arteriole between beds (0.5 x lumen x `a2`)
     runs to every landing that has a vessel.
   Every one of them has the pathway of its terminal, and runs as it is written here: an
   arteriole from the terminal downward, a venule towards the terminal.
2. **Where a tip changed beds** (role 11). From the end of every tip that left a bed for the
   bed below, a capillary to the node that its arrival place became there, if a vessel came to
   it. To the end of every tip of the intermediate or the deep bed that joined the bed above,
   a capillary from the nearest node of the bed above within `rise_reach` = 0.05 mm in the
   plane (for the deep bed: the nearest among the nodes of the intermediate and of the
   superficial bed together). Their radius is r(p, 11) and r(p, 12) at the end p of the tip,
   with r(p, k) = 0.5 x lumen x clip(exp(0.10 x normal(E, lumen, cell of p, k)), 0.62, 1.45).
3. **At hashed nodes** (role 11). With asked_b of 3.2, step 5, at the node:
   - a node of the intermediate bed is chosen when hash(E, bridge, cell, 11) < 9.0 x 0.010 /
     max(asked_2, 1) (`bridges`: 9 per mm2), or, on the edge of the bed (3.1, step 9h), when
     hash(E, bridge, cell, 12) < 0.085 (`bridges_edge`: 8.5 per mm of edge); a chosen node gets
     a capillary from the nearest node of the superficial bed within 0.045 mm in the plane, of
     the radius r(node, 11);
   - a node of the deep bed likewise with 1.7 per mm2 and the numbers 13 and 14, from the
     nearest node of the intermediate bed, radius r(node, 13);
   - *inlets of the deep bed*: a node of the deep bed whose way to a draining place is longer
     than 0.09 mm, or none, is chosen when hash(E, bridge, cell, 15) < 25 x 0.010 /
     max(asked_3, 1) (`deep_inlets`); it gets a capillary from that node of the intermediate
     bed within 0.06 mm which has the largest lean (of equal ones the first in the order of
     creation), radius r(node, 16).
   Each runs from the node of the upper bed to the node of the lower. A vessel between beds
   runs straight in space between its two nodes, with the bow and the swing of 3.2, step 13.
4. **Bare terminals** (`places.bare_terminal_ties`; after the removal of 3.2, step 11). A
   terminal of the box at whose node no piece that is not drawn stands is tied to the nearest
   node of a bed on which such a piece stands after the removal: of the superficial bed
   within `tip_tie_reach` = 0.08 mm in the plane; where there is none, of the intermediate
   bed within the same reach; then of the deep bed (of nodes at one distance, rounded to 1e-9
   mm, the one of the smaller x, then y). Which terminals are bare and on which nodes a
   piece stands is read once, before the first tie is made: a tie does not make a node
   eligible for the next. To the superficial bed the tie is an arteriole or a venule of the
   bed (role 2 or 3, bed 1), to a deeper bed one between beds (role 4 or 5); radius 0.5 x
   lumen x `a1` or `v1`; no pathway; on an artery it runs from the terminal to the node, on a
   vein from the node to the terminal. A terminal with no node in reach stays bare and is
   counted in the description (`removed.bare_terminals`, 1.3). Such a tie lies on a way
   because its far end does.

Measured (field proper of sixteen eyes): no terminal with nothing at it, no drawn vessel
beyond its last junction. The builders' own record of the built boxes has 0 to 2 terminals
left bare in the eight fields of 3 mm and 23 in the field of 6 mm of eye 6001, none of them in
what was measured; where they lie was not looked at (the built box of that field reaches the
nerve head, where no bed of the pattern stands).

Known faults of these vessels: a capillary of a bed and a vessel between beds pass through
each other's lumens 16.8 / 33.2 / 24.9 times per 3 mm field (superficial / intermediate /
deep), as in the designs of round 2; near the fovea, where the two sheets lie within a lumen
of each other, lumens of the superficial and of the intermediate bed pass through each other
8.9 times per field (2 to 16; all within 0.5 mm of the centre), more than in any design
before. The builders tried the intermediate bed beginning 7 um beyond the critical thickness
instead of 2: half of these overlaps for 35 to 50 um more of intermediate zone (two eyes,
unverified).

### 5.3 Lumens (from the prototype)

All in units of the lumen of the eye (the trait *lumen*, 6.5 um in the mean eye).

| Vessel | Lumen | From |
|---|---|---|
| a piece of a grown bed | 0.95 x a number of its strand (log SD 0.14 superficial, 0.10 deeper; held in 0.62 to 1.45) x a ripple along it (log SD 0.11, held in +-2 SD) x a factor of 1 to 1.75 (draining side) or 1 to 1.3 (feeding side) for what it gathers (3.1, steps 9e, 9f) | round 2; 0.14 set on pictures |
| the ring | 0.95 x a number of every six nodes (log SD 0.10) | the prototype |
| an arm of a pathway, a tie of a bare terminal | `a1` 1.22 (arterial), `v1` 1.42 (venous), at least; an arm keeps the larger of this and its lumen as a grown piece | An 2020: 8.4 and 9.8 um on a capillary of 6.9 um |
| arteriole from a terminal to its hub | `a3` 2.2 | units |
| arteriole from a hub to a landing | `a2` 1.58 | An 2020: 10.9 um |
| venule from the intermediate bed to its terminal | `v2` 1.75 | An 2020: 12.1 um |
| collecting venule, and its ascent | `v3` 2.9 at the foot and in the ascent, 0.8 of that where it begins | 18.8 um on a capillary of 6.5 um (An 2020; target E4) |
| capillary between beds | a number of its place (log SD 0.10; 0.62 to 1.45) | units |
| drawn vessel | the node table's | - |

No lumen is a function of solved flow (D13, D24). Measured: capillaries 6.48 +- 0.30 / 6.68 +-
0.31 / 6.72 +- 0.27 um in the three beds, SD within the ring 1.1 / 1.1 / 1.2 (6.5 +- 0.4 and
0.9 +- 0.3 asked: the SD of the deep bed at the upper edge), on eyes whose lumen trait had
6.6 um for its median (2.3).

### 5.4 Flow: owed

**What stands.** The law, the solver and the units (built: `hemo`): Poiseuille in every piece
with the in vivo viscosity of Pries and Secomb, plasma 1.2 cP, discharge haematocrit 0.42 in
the vessels of the node table and 0.36 in every other vessel, length in space. Nothing of the
geometry, of the lumens or of the labels follows from a solve (1.2, rule 5).

**The solve that the port carries** (`capillaries.network(flow=True)`) is the one that was
measured: version 2's conditions, with one reading added where version 2 used its plan of
places. It was run by both measurers with their own code on the saved networks; the
prototype's own solve (a given inflow at the base of every arterial twig and one pressure at
the base of every venous twig, the twigs being part of the solve) was measured by nobody and
is not carried.

1. *The trees of the solve are the kept segments* (role 0; with every row drawn: every drawn
   piece). The flow of a kept row is the flow of the plan (section 4, "What the plan makes of
   the drawn table", item 3), in mm3/s: the `flow` of its row of the node table times
   *blood_flow* over the sum of that flow at the arterial roots, which is how the measurers
   computed it (a kept segment keeps the flow of the node table, and a stem leaves it with
   the whole flow of the row with which it begins; the sum of the demands of all sites is
   the flow of the node table at the arterial roots: 570.1635 for both in eye 6001). The
   pressure of the arterial tree falls from `artery_pressure` = 62 mmHg at its root, that of
   the venous tree rises from `vein_pressure` = 18 mmHg at its root, kept row by kept row by
   flow over conductance (`hemo.conductance` of the radius of the row, the length of its
   segment in the plane and not less than 1e-5 mm, and the haematocrit 0.42, times
   `hemo.MMHG`; summed towards the root with `hemo.path_sum`). Along a segment the pressure
   goes by the share of the length.
   *The stems* (role 1) *are solved with the beds.* The blood that the rule of section 4 lets
   a stem keep along its course decides its lumen and the flow of its pathways and is not
   written as its flow. This is how the drawn table was measured (7.3), on the snapshot of
   the generator; with every row drawn there is no stem, and the solve is the one that both
   measurers ran on the pattern.
2. *Roots.* A node of a kept segment on which a piece that is no kept segment stands (the foot
   of a stem, or a vessel that is not drawn) is a root: venous when it is a node of a kept
   vein, arterial when it is a node of a kept artery and of no kept vein. (On the snapshot,
   with the drawn table: 5.1 arterial roots per mm2 of what is saved, where every row drawn
   gives 34.7.)
3. *Demand.* The demands of the tissue sites (`plexus.site_demand` at `state["pts"]`) are
   spread with a quartic kernel of `demand_kernel` = 0.35 mm (weight (1 - (d / 0.35)^2)^2,
   normalised to 1 over the plane: times 3 / (pi 0.35^2)) and scaled so that their sum over
   the eye is *blood_flow*. **The reading added:** every arterial root receives the demand
   of the tissue that is nearer to it, in the plane, than to any other arterial root, summed
   over the points of a grid of 20 um over what is saved: the centres of cells of 20 um
   counted from the corner of the least x and y of what is saved, each with the demand per
   area at its centre times 0.0004 mm2.
4. *The solve.* The graph is every piece of what is saved that is no kept segment: the stems
   and every vessel that is not drawn; a vessel that leaves what is saved ends there. One
   unknown pressure per node; the inflow of item 3 at every arterial root; the pressure of
   the venous tree at every venous root; conductance `hemo.conductance(radius, length, 0.36)`
   x `hemo.MMHG` per piece (mm3/s per mmHg; the length in space and not less than 1e-6 mm;
   the haematocrit of the beds also in a stem, as it was measured); one call of
   `hemo.solve`. A part that touches no venous root is not solved and is listed.
5. *What is written.* `flow` and `speed` of every piece, `pressure` of every node. A kept
   piece has the flow of its row, with the sign of the format (positive on an artery, whose
   blood runs from a to b; negative on a vein, whose blood runs from b to a), and its nodes
   the pressure of the tree; a piece of a stem and every vessel that is not drawn have what
   the solve gives. `meta["flow"]` (its keys: 1.3): the blood flow of the eye, the
   haematocrits, the rule for red cells (1.3), for every root its inflow and both pressures
   (the tree's and the solve's), the share of arterial roots whose tree pressure lies below
   the solved one, the share of venous roots that give blood, the largest imbalance (the
   largest, over the nodes of the solve that are no venous roots and carry blood, of |what
   leaves the node less what enters it less its inflow| over the sum of the |flows| of its
   pieces), and what was not solved. Because of item 4 the flow of a piece near the edge of
   what is saved depends on the cut; flows are to be read in the field proper, as both
   measurers did (within 0.75 mm of the fovea and in the ring of 0.5 to 1.4 mm of a 3 mm
   field). How far in from the edge the cut is felt has not been measured.

In the rows below a *capillary* is a strand of pieces of the solve whose two ends are
junctions (a node at which three or more pieces meet, or a node of a drawn vessel), whose
lumen, averaged over its length, is under 10 um, and that is solved over its whole length:
this is the measurers' reading, by lumen, and it is what the numbers of this table were
measured by. In the package a capillary of the targets F3 to F6 is a piece of a capillary
role (roles 7 to 11; section 7), which is not the same set: an arm of a pathway (7.9 or 9.2
um in the mean eye) and a grown piece that was widened count by lumen and not by role, and
so does the thin end of a stem (on the snapshot, with the drawn table, the reading by lumen
gives 1.74 for the unevenness of the superficial bed where the capillaries by role have
1.35). The report of work package I prints both. The speed of red cells is that of 1.3,
|flow| over pi (radius - 0.9 um)^2 (the measurers' code holds the column at not less than a
quarter of the radius, which no lumen of the pattern reaches), as a mean over the length of
the strand.

**What the solve gives** (eight eyes; in brackets four eyes that no builder tuned on):

| | Target (7) | Measured | |
|---|---|---|---|
| F3 speed of red cells within 0.75 mm of the fovea, mean per strand | 1.0 to 1.6 mm/s | 0.93 +- 0.24 (0.59 to 1.36) [0.81 +- 0.17] | near: under the range in the mean |
| F3 flow per capillary there | 19.9 pL/s +- 25 % | 17.3 +- 4.1 (12.1 to 22.4) [15.6 +- 3.3] | inside in the mean; three of eight eyes under |
| F4 SD over mean of speed per strand, by bed | at most 0.90 / 0.90 / 0.95 | 1.41 / 1.10 / 1.04 [1.49 / 1.16 / 1.05] | outside |
| F5 share of the length of a bed below a tenth of its mean speed | at most 6 % | 13.0 / 9.6 / 9.6 % | outside |
| F6 speed in the deep bed over that in the two above | 0.7 +- 0.15 | 0.64 +- 0.07 | inside |
| F7 pressure that the solve needs at the arterial roots, weighted by inflow, beside that of the tree | reported | 67.8 +- 16 (39.2 to 94.6) beside 46.8 +- 2.9; the highest single root 142 to 893 mmHg [58.3 beside 47.2] | the solve needs 21 mmHg more than the tree has |
| F8 venous roots that give blood | at most 1 % | 4.5 +- 1.7 % | outside |

With every lumen that is not drawn set to 6.5 um the spread stays (SD over mean 1.35 over
the three beds), so it is the pattern's and the places', not the lumens'. With the roots of
one thin arterial part sharing one pressure it is 1.16, and the pressure needed 48.1 mmHg.
Conservation holds: the largest imbalance at a node is 1.5e-9 of its throughput.

**The open point is the rule of places and pathways** (5.1; section 4). A bed is fed and
drained where growth meets a twig, and the solve hands every arterial root the demand of the
tissue nearest to it. The builders' reading of the solve, which no measurer repeated: of the
pressure between the arterial roots and the veins, 32.9 of about 39 mmHg are spent in the
capillaries of the three beds, 1.9 in the vessels between beds and 4.2 in the bed of the nerve
fibre layer; the 8 % of roots that need more than 100 mmHg are single capillaries of the
superficial bed that are asked to carry the demand of a wide territory (122 pL/s where a
root has 48). Version 2's plan of places by demand was written against exactly this and has
never been built on this pattern. **No repair is specified here.** Whoever specifies one has
to settle, in this order: which vessels of the trees feed and drain the beds near the macula
(section 4: the drawn table is decided for now, and by how many vessels a stem enters the
deeper beds is to be set again with it), how the demand of the tissue is handed to them, and
only then lumens or places. All numbers of this section are of trees with every row drawn;
with the drawn table of section 4 on the snapshot of the generator the solve needs 35.4 and
18.0 mmHg more than the tree has in two eyes (17.9 and 6.4 with every row drawn), and the
table above has to be measured again when work package M is merged. Until a repair
`flow=True` writes a flow that is conserved, solved with a stated rule, and uneven; the
description says so in `meta["flow"]["note"]`, and question 2 of section 10 asks what the
flow is to be used for.
