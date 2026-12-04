## 5. Connections and flow

### 5.1 Places (new; E10 on a synthetic bed; in the rig on real eyes, bed by bed)

Decided once per eye in `wiring.eye_plan`, over the whole finely meshed part of the retina
(the ellipse `fine_axes` of the engine about the fovea), so that nothing depends on a field.
The plan reads the fields of 3.2, steps 1 to 3 (`fields.BedFields`) and never builds a bed.

1. **The lattice.** A square lattice of pitch `place_pitch` = 0.25 mm at absolute coordinates,
   turned by *lattice_angle* (`tissue.square_lattice`). Cell (i, j) is a feeding cell when
   i + j is even, else a draining cell. Its point c is the cell centre displaced uniformly in
   a disc of `place_jitter` = 0.2 pitches (hash of the cell). A cell belongs to the plan when
   c lies in the ellipse.
   A lattice with so little jitter repeats (attack, fault 20), and more jitter costs the
   evenness that the lattice is there for. Rig, SD over mean of capillary speed in the
   superficial bed of four real eyes (X4, places on junctions) / on the synthetic bed of E10
   (X3) / first peak of the lattice in the feeding places as they end up, after the move of
   item 2 and on their junctions (X3b; 1 is a perfect lattice): jitter 0.2: 0.86 to 0.92 /
   0.87 / 0.45 to 0.59; jitter 0.3: 0.92 to 0.93 / 0.90 / 0.29 to 0.47; jitter 0.4: 0.94 to
   0.97 / 0.95 / not measured. So 0.2 stays, and the period that is left in the ends of the
   ties is risk 20. Work package 7 measures 0.2 and 0.3 with cross vessels out and takes 0.3
   only if F4 and F5 hold with it in every bed (the order of the two aims is question 13).
2. **Where a place exists is decided by the fields, and by nothing a field of view builds.**
   A point q *can hold a place of bed b* when `fields.target_length(b, q)` > 0 (the bed is
   present there with at least the least length) and `fields.kind(b, q)` = 0 (for bed 1 that
   excludes the sleeves of kept arteries, the bands round them and the band of the ring). The
   *move*: if a point cannot hold a place, the points q + 0.02 k (cos(a + 2 pi m / 8), sin(a +
   2 pi m / 8)) mm are tried ring by ring, k = 1 to 6, and within a ring m = 0 to 7 (a = 2 pi
   times a hash of the cell), and the first that can is taken; if none can, there is no place
   (`place_move`).
   - Place of bed 1, p1: c, moved if need be.
   - Place of bed 2, p2: the point 20 um (`place_pair`) from p1 in a hashed direction (from c
     if there is no p1), moved if need be.
   - Place of bed 3, p3, in a feeding cell only: the point 20 um from p2 in another hashed
     direction (from p1, or from c, if there is no p2), moved if need be; and none within
     `deep_from_venule` = 0.14 mm of the foot of a collecting venule (5.2, item 2).
   - Place of bed 0, p0: where none of the three exists, c lies on the nerve head (within 1.0
     disc radius of its centre) and `fields.target_length(0, c)` > 0 (bed 0 has no kinds): c
     itself, not moved.
   A draining cell has no place in bed 3: that bed drains through its collecting venules.
   Version 1 let a place exist "where g_b >= 0.5 and the place is of kind 0 or 2" and made
   `network` raise when a place found no capillary within 0.12 mm, which happened in the
   temporal field, on the disc and in 1 macular field of 8 (attack, fault 2). From the rig (X5:
   16 fields, about 11,000 places): 31 to 44 % of the cells of bed 1 have their point where no
   centre may stand and are moved by 40 to 120 um; after the move 0 to 3 % of the cells of a
   field have no place of bed 1 (5 % in one disc field).
3. **A cell without any place** (in the zone, in the cup of the nerve head) hands its demand
   on (5.4).
4. **The nerve head.** Beds 1 to 3 are not there and bed 0 is; a cell has one place, p0, tied
   like any other (5.2, item 9). The demand of the nerve head, which the engine sets three
   times as high per area as that of the retina, enters there (version 1 had no way in for it).
5. **In a field, a place is put on a junction.** For beds 1 to 3: the junction of three
   vessels of its bed, not of the ring, that is nearest in the plane, within `place_reach` =
   0.40 mm. Places are served in the order of their distance (rounded to 1 nm, then by the
   name of the cell), and a junction that a place has taken is passed over by the next. With
   its tie the junction has four vessels. The foot of a collecting venule is put on a junction
   of bed 3 in the same way, in the same queue. For bed 0: the nearest point of a capillary of
   the bed (of any sheet), which becomes a junction.
   - Why a junction. Version 1 put a place "to the middle of the nearest capillary; the
     junction made there has three vessels", so that blood leaves a place through two half
     capillaries; E10, on which the lattice rests, put it on a junction, where it leaves
     through three. Same beds, same places, four eyes (rig, X4): SD over mean of speed 1.01 to
     1.03 in the middle of a capillary, 0.86 to 0.92 on a junction. Junctions of four vessels
     are then 3 to 4 % of the junctions of a bed, inside target A6.
   - How far. Rig (X5): the nearest junction of three vessels lies 24 to 40 um away in the
     median in a full bed, 64 to 81 um in the thin part of the intermediate bed; farther than
     0.30 mm twice in 11,000 (0.32 and 0.34 mm, where the bed has 5.0 and 5.1 mm/mm2); never
     farther than 0.40 mm.
   - If none is in reach. `network` does not raise. The place is put on the nearest junction
     of three vessels of its bed in the built region, however far, and is listed with its
     distance in `meta["flow"]["places_far"]`; target H4 wants that list empty. (Such a place
     may differ between two fields; nothing else is affected, and every flow stays balanced.)
     If the built region holds no junction of the bed at all although the plan has a place
     there, plan and field were made from different layer models, and `network` raises
     `ValueError` with that message.

Why a lattice. E4 put the delivered beds of the three designs under one physics: SD over mean
of capillary speed 1.2 to 1.4 with 8 to 13 % of the capillary length below a tenth of the mean,
whatever the pattern. E10 on a synthetic honeycomb of 26 mm/mm2: places at random (16 + 11 per
mm2, as the prototypes have) 1.06; places that alternate on a jittered lattice 0.87 (8 + 8 per
mm2), 0.77 (15 + 15), 0.67 (32 + 32); one pressure gradient over the whole mesh, which is the
best an isotropic mesh can do, 0.53 with 6 % slow. Measured in people: 0.50 ± 0.056. The rig
repeated E10 on the generator of 3.1: 0.87, as on E10's own mesh, with or without the density
noise (attack A3).
Why this pitch. The flow of one capillary is (flow per area) x (way of the blood in
capillaries) / (capillary length per area). The measured 19.9 pL/s needs a way of about 0.43 mm
at 46 uL/min; growth has 0.28 mm and 11 pL/s, units 0.36 mm and 19 pL/s. Fewer places make the
way longer and the flow less even (E10d: 0.68 at 0.18 mm, 0.81 at 0.25 mm, 0.90 at 0.30 mm, all
with 5 % slow once cross vessels are out). 0.25 mm is expected to give about 0.35 mm, 16 pL/s
and 0.8 to 0.9. It is the first thing work package 7 calibrates.

### 5.2 Pathways, ties and vessels between beds

**Pathways.** A pathway is (a) a maximal subtree of pathway vessels of the node table, or (b)
a tie that hangs on a kept vessel; names in 1.3. The *tip of a pathway* of kind (a) is the tip
at the end of its main course.

**Kinds.**
- A venous pathway of the node table draws its kind once, by a hash of its name, by the beds
  it drains: S 0.33, SI 0.25, SID 0.155, ID 0.18, I 0.05, D 0.025, SD 0.01 (between An 2020 and
  Cabral 2022; the table of units). A letter of a bed that is not built at the tip of the
  pathway (`fields.target_length` is 0 there) is struck (beyond the end of the intermediate
  bed "ID" is "D"); if no letter is left, the kind is "S". On the nerve head every kind is
  "S", and S there means bed 0. Every tip of a pathway has the kind of its pathway. The tip of
  a kept vein belongs to no pathway of the node table: in items 5 and 6 it takes part as a tip
  of kind "SI", and it gets no collecting venule.
- An arterial pathway draws nothing. It is "I" (dives straight to the intermediate bed) when
  every tie on it is a diving arteriole that took over a place (item 4), else "SI". An 2020
  counts 31 of 150 arterioles that dive straight (Cabral 2022: 22 %); here their share is an
  outcome: 16 to 19 % of the arterial pathways with a tie in the rig (W1, 4 eyes), by ties
  18.5 to 20 %; `tip_reach` moves it (0.25 mm: 12 to 17 %). Version 1 drew "I" by hash for 21 %
  and took the place of bed 1 away from every feeding cell on such a pathway, which put the
  superficial bed back to where places at random leave it (SD over mean 0.98, 10 % slow:
  attack, fault 12).
- A tie on a kept vessel is a pathway of its own and has the kind that the tie gives it; it
  never gets a collecting venule.

**Three rules for every tie.** (1) It runs from a root to a place, or from a point on another
tie to a place. (2) It is not made when its straight line in the plane passes inside the
outline of the ring (`fields.enters_zone`); the candidate is skipped. (3) "Nearest pairs
first" means: all candidate pairs within the reach are sorted by their distance in the plane
(rounded to 1 nm), then by the tissue site of the tip, then by the name of the place; they are
gone through once, and a pair is taken when neither of the two is taken yet. "The nearest
piece" of a set is the piece of 12 um whose middle is nearest in the plane, within `tie_reach`
= 0.30 mm of true distance; a piece of a pathway vessel is preferred to a piece of a kept
vessel when it is no more than 1.5 times as far (`tie_prefer_pathway`).

**The order.** Version 1's order could not be carried out (draining ties needed trunks that
needed pathways that draining ties made: attack, fault 3); this one has no step that needs a
later one. The places of 5.1 are made between items 2 and 3 (a place of bed 3 keeps away from
the feet of item 2). Lumens are for an eye with *lumen* 6.5 um.

1. *Kinds of the venous pathways of the node table.*
2. *Collecting venules* (role 7, 18.8 um), on venous pathways of the node table alone. Every
   such pathway whose kind holds D, and every one whose tip is farther than `collecting_cover`
   = 0.45 mm from the tip of any pathway whose kind holds D (units' rule of cover), is a
   candidate. Its foot is the point at the distance 0.26 sqrt(h_1) mm (`collecting_from_tip`)
   from its tip in the direction 2 pi h_2 (two hashes of its name), if bed 3 is built there
   (`fields.target_length(3, foot)` > 0); else it is no candidate. Feet nearer to each other
   than `collecting_apart` = 0.20 mm clash; which stay is decided as in 3.1, step 2, with
   three passes (`collecting_passes`) and a hashed priority. The trunk rises from the foot, a
   junction of bed 3 when a field is built (5.1, item 5), to the tip of its pathway, which is
   thereby tied. Afterwards the kinds are set right, each change recorded as widened: a
   pathway that keeps a foot and had no D gets it; a pathway that has no foot loses its D, and
   if no letter is left it becomes "S".
   The trunk is wider than the twig it enters (10 to 17 um): the calibres of the node table
   follow flow, and the venules of this order are wider in histology than their flow asks
   (18.8 ± 4.0 um, An 2020; 20.5 ± 2.5 on OCT, Cabral 2022). The measured lumen is kept; the
   designs measure 14.3 (units), 16.1 (growth) and 16.4 um (mesh).
   From the rig (W1, 4 eyes, feet per mm2 in the ring 0.5 to 1.4 mm; measured 3.5 to 4.3):
   3.4 on average with a least distance of 0.25 mm (version 1), 4.3 with 0.15 mm, 4.5 with
   0.10 mm. `collecting_apart` and `collecting_cover` are calibrated on E4.
3. *Feeding cells.* The anchor of a feeding cell is its first place in the order p1, p2, p3,
   p0. (a) Tips first: cells and free arterial tips within `tip_reach` = 0.20 mm of the anchor,
   nearest pairs first; the root of the cell is the tip. (b) Every other cell: the nearest
   arterial piece; the root is its middle. (c) A cell with no arterial piece in reach has no
   tie and is listed as dropped. From the root:
   - with p1: a *feeding arteriole* (role 2, 10.9 um) from the root to p1; with p0 instead, to
     p0;
   - with p2: a *diving arteriole* (role 4, 10.9 um) to p2. It leaves the feeding arteriole
     `dive_before_end` = 15 um before its end (at its start if it is shorter), or the root
     itself if the cell has no p1;
   - with p3: a second leg of the diving arteriole (role 4, 8.4 um) to p3. It leaves the first
     leg 15 um before its end; without a p2 it leaves the feeding arteriole or the root in the
     same way. Nothing else feeds the deep bed (An 2020, Cabral 2022, Bonnin 2024; units and
     growth have it, mesh in 75 % of the blood).
   The feeding arteriole carries the blood of all three beds of its cell, about 330 pL/s in
   the macula: at 10.9 um that costs 3.5 mmHg per 0.1 mm at 3.6 mm/s, at 8.4 um it would cost
   13 mmHg per 0.1 mm at 6 mm/s (E11). The second leg carries the deep share alone, about 110
   pL/s over 40 um of depth.
4. *Arterial tips that are still bare take over.* A tip is bare when no root lies within
   `tip_tie` = 30 um of it. Bare arterial tips and the places p2 of feeding cells that have a
   root and a p1, within `tie_reach`, nearest pairs first: the diving arteriole of that cell
   then runs from the tip to p2 (its second leg to p3 as before) and no longer leaves the
   feeding arteriole. The tip is a root, and its pathway dives straight to the intermediate
   bed.
5. *Draining cells.*
   - p1 (or p0): a *postcapillary venule* (role 3, 9.8 um). (a) Tips first: places and free
     venous tips whose kind holds S, within `tip_reach`, nearest pairs first (a tip takes one
     place of bed 1). (b) Else the nearest piece among the pathway vessels whose kind holds S
     and the kept veins. (c) Else the nearest venous piece of any kind; its pathway's kind
     gets the S and is recorded as widened. (d) Else no tie; the place is listed as dropped.
   - p2: a *venule of the intermediate bed* (role 6, 12.1 um). (a) Tips first, among the venous
     tips whose kind holds I and which have no place of bed 2 yet (a tip may carry one place
     of bed 1, one of bed 2 and a trunk). (b) Else the trunk of a collecting venule whose
     pathway's kind holds I and whose straight course in the plane, from its foot to its tip,
     passes within `venule_to_trunk` = 0.12 mm of p2: the venule enters the trunk at the point
     whose depth is nearest to that of p2, and has no root of its own. (c) Else the nearest
     piece among the pathway vessels whose kind holds I and the kept veins. (d) Else the
     nearest venous piece of any kind; its pathway's kind gets the I and is recorded as
     widened. (e) Else no tie; the place is listed as dropped.
6. *Tips that are bare even now.* An arterial one: a feeding arteriole to the nearest place p1
   (on the nerve head p0) of a feeding cell with a root, within `tie_reach`; that place then
   has two ties. A venous one: a venule (role 3 or 6) to the nearest draining place, within
   `tie_reach`, of a bed that its kind holds. A tip with no place in reach stays bare and is
   listed (target E1). From the rig (W1): 0 to 0.1 such arterial ties and 0.6 to 1.0
   such venous ties per mm2; no arterial tip and at most 1 % of the venous tips stayed bare.
7. *Terminal arterioles of the deep bed* (role 5, 8.4 um, bed 3), made when a field is built:
   the ways of the deep mesh out of a feeding place. Every junction of the deep mesh belongs
   to the nearest, along the mesh, of the feeding places p3 and the feet of collecting venules
   (lengths rounded to 1 nm, of two equal ones the lower name). From every junction that
   belongs to a feeding place and lies within `diverge_reach` = 0.15 mm of it along the mesh,
   take the shortest way to it; these ways form a tree. A vessel of that tree beyond which,
   seen from the place, at least `diverge_count` = 4 of its junctions lie is a terminal
   arteriole.
8. *Converging venules* (role 8, bed 3), likewise: from every junction that belongs to a foot
   and lies within `converge_reach` = 0.18 mm of it along the mesh, the shortest way to the
   foot; a vessel on such ways through which at least 12 junctions drain has 12.1 um, one
   with at least 4 has 9.8 um (`converge_counts`); the others stay capillaries of role 9.
   No straight spoke is drawn on either side (the raters named the stars of growth with their
   straight spokes): arterioles and venules inside the deep bed are the curved ways of the
   mesh and taper by what they carry. Version 1 had this for the venules only and fed the deep
   bed at 25 places per mm2 through straight terminal arterioles, 3.1 from each diving
   arteriole, 139 um long, 3.4 mm/mm2 (attack, fault 19). From the rig (X2, the setting of
   E10b, SD over mean of capillary speed / share below a tenth of the mean): version 1: 0.91 /
   7.6 %; one place per feeding cell and nothing widened: 0.99 / 7.7 %; with terminal
   arterioles as here and converging venules within 0.18 mm: 0.90 / 7.2 %, with 1.0 mm/mm2 of
   arteriole and 0.85 mm/mm2 of venule along the mesh. Untested in a prototype and through the
   instrument.
9. *On the nerve head* the same items 3, 5 and 6 act on the places p0; nothing dives.
10. No capillary links are made between the superficial and the intermediate bed and none
    between the intermediate and the deep bed: the sources give no count, the three designs
    differ by a factor of ten, and the simpler option is taken. (Role 12 is used by the links
    of bed 0 alone.)

What this order does on real trees (rig W1, 4 eyes, within 3 mm of the fovea), against the
order of version 1 (attack C3): feeding cells on a tip 58 to 66 % (0), on a kept artery 14 to
17 % (27 to 36 %); feeding tie 109 to 126 um in the median (73 to 79 um, but those were side
branches, these are the twigs going on); arterial tips bare after the lattice 27 to 29 % (59 to
63 %); extra arterial vessels 1.8 to 2.1 per mm2, 0.33 to 0.38 mm/mm2, all but a few of them
diving arterioles that carry a share of their own (4.5 per mm2, 0.73 mm/mm2 of ties that share
a place); venous tips bare after the lattice 9 to 14 % (49 to 61 %); arterial and venous
pathways of the node table with something attached 98 to 99.5 % and 99 % (68 %); pathways per
mm2 by the definition of E6 6.0 to 9.3 feeding and 7.1 to 10.1 draining (5.8 and 7.6 in the
one eye counted before). New and untested in a prototype; no flow was solved on it.

**The course of a tie.** A tie or a vessel between beds runs straight in the plane, with the
warp of 3.2, step 9 (taken off at its two ends), in pieces of at most 10 um. Its depth stays
at z_0, the depth where it starts, and goes to z_1, the depth of its place, over its last
part: z_0 + (z_1 - z_0) smoothstep((s - (l - d)) / d), s the distance along it, l its length
and d = min(l, max(20 um, 2 abs(z_1 - z_0))). So a tie that continues a twig runs at the
level of the twig and dives at its end, as an arteriole does, and shows in the slab of the
twig. (Version 1 let it dive first and run level in the plane of its bed.) The trunk of a
collecting venule rises over its whole length: z_0 + (z_1 - z_0) smoothstep(s / l) from the
depth of its foot to that of its tip. Step 10 of 3.2 applies.

Lumens above are for an eye with *lumen* 6.5 um; they scale with the trait.

### 5.3 Lumens

- Capillaries (roles 9 to 12): *lumen* x clip(exp(0.13 z), 0.62, 1.45), z a normal number
  hashed from the `strand` (An 2020: SD 0.9 um). One lumen per vessel between two junctions.
- Vessels of roles 2 to 8: the values of 5.2, times *lumen* / 6.5 and a spread of exp(0.10 z)
  per vessel, z hashed from the `strand` (An 2020: SD 0.8 to 1.6 um for these orders).
- Kept and pathway vessels: the node table's.
- No lumen is a function of solved flow. E4 on the delivered networks: lumens set from the flow
  of one solve and not solved again (units) make speed look even in any of the three (SD over
  mean 0.68 to 0.93); the same lumens solved again give 1.4 to 1.5 in units; the rule solved
  until lumen and flow agree gives 1.5 to 2.1 and does not settle in 40 rounds; a rule that
  makes the cross-section follow the flow gives 2.5 to 3.8. E9: a lumen that works against
  uneven flow gives 1.3 to 1.4 and pressures of hundreds of mmHg.
- Why 6.5 um: with a cell-free layer of 0.9 um the measured 19.9 pL/s then runs at 1.15 mm/s
  of the red cells (measured 1.18 to 1.49). With 6.9 um it runs at 0.97, with 6.0 um at 1.44.

### 5.4 Flow

**Law.** Poiseuille in every piece with the in vivo viscosity of Pries and Secomb (plasma 1.2
cP; discharge haematocrit 0.42 in the vessels of the node table, 0.36 in every other vessel),
true three-dimensional length (`hemo`, from growth).

**Per eye, in the plan.**
1. Demand per area rho(p): the demands of the tissue sites (`plexus.site_demand`, at the
   places `state["pts"]`) spread with a quartic kernel of 0.35 mm (weight (1 - (d / 0.35)^2)^2,
   normalised to 1 over the plane).
2. Each feeding cell of the plan asks for rho(c) x 2 pitch^2. A cell without a place, or whose
   tie failed, hands its demand to the nearest feeding cell with a root within two pitches;
   with none there it is lost before the scaling of 4. Outside the planned part of the retina
   a node of the node table keeps the demand that the node table gives it: its `flow` less
   that of its children.
3. The demand of a cell is divided among its places by the target lengths at c: with L_1' =
   L_1 + L_0 (the bed of the nerve fibre layer hangs on bed 1) the share of p1 is L_1' over the
   sum of L_1', L_2 and L_3 as far as the cell has a place in that bed, likewise p2 and p3; a
   p0 has it all. Every arterial tie hangs, directly or through other ties, on one root. The
   demand enters at the roots: at a root, the shares of
   the places that its ties reach; a place with two ties (5.2, item 6) counts half for each.
   So a cell with one root brings all of its demand there, and a cell whose p2 was taken over
   brings the share of p1 to its own root and the shares of p2 and p3 to the tip that took
   over.
4. All demands are scaled so that their sum over the eye is *blood_flow*.
5. The flow of every arterial segment of the node table, where it leaves its parent node
   (`tree_flow`), is the sum of the demands that enter at its roots and downstream of it.
   Along a segment the flow steps down at each of its roots: the flow of the piece at the
   position t is `tree_flow` less the demands of the roots of the row with a position below t
   (`plan.roots` holds them in order; version 1 had one number per row, which cannot balance
   a segment that a tie leaves in its middle: attack, fault 29). These flows replace the scaled
   `flow` of the node table in the network (the node table is not changed).
6. On the venous side every draining place stands for the share of the demand about it that
   its bed carries: a place p1, p2 or p0 for rho x 2 pitch^2 x its share as in 3, at its point;
   the foot of a collecting venule for rho x L_3 / (L_1' + L_2 + L_3) at the foot x the area
   that is nearer to it than to any other foot and within `collecting_territory` = 0.5 mm
   (counted on the points of a square grid of 0.05 mm at absolute coordinates). A place with
   two ties counts half at each root. Scaled so that their sum is *blood_flow* and summed
   downstream with their steps as in 5, these give the nominal flow of every venous piece, and
   with it the pressure along the venous tree by Poiseuille from 18 mmHg at the disc. The
   arterial tree from 62 mmHg is computed the same way from the flows of 5 and reported, not
   imposed.

**Per field.** A tie is built when its place lies in the built region, with its root, also
when the root lies outside. Unknown: the pressure at every *junction* that a vessel of roles 2
to 12 touches: every node where three or more such vessels meet, every place, every point
where a tie or a link hangs, every arterial root. Given: the demand of rule 3 above as an
inflow at every arterial root (the shares of the places that the ties built in this field
reach from it; for a root within field and margin that is all of them, because a place lies
within 0.6 mm of its root, a tie of at most 0.30 mm and two more places at most 0.14 mm each,
and the halo is 1.1 mm); the pressure of the venous tree at every venous root. The pieces of a
vessel between two junctions are in series: one conductance, the reciprocal of the sum of the
reciprocals. One sparse direct solve. Junctions are put in the order of their places rounded
to 1 nm before the matrix is made. The pressure of a node inside a vessel follows from the two
ends by its share of the resistance; the flow is the same in all pieces of a vessel. Nothing
is removed for lack of flow. (Version 1 made every node of every piece an unknown: 716,000
where 87,000 do for a 6 mm field, 660 MB where 383 MB do; attack, fault 28.)

In the table a node of the trees (of a piece of role 0 or 1) has the pressure of its tree from
the plan: at a node of the node table `tree_pressure`, and along a segment the pressure of its
parent node less (on a vein: plus) the sum over the pieces between of flow over conductance,
with the stepped flows of rule 5. Every other node has the solved pressure. The pressure that
the solve needs at an arterial root is not the pressure that the arterial tree has there,
because flows are given and not pressures. `meta["flow"]` holds, beside the total and the
haematocrits: for every root both pressures (`roots`); the share of arterial roots whose tree
pressure lies below the solved one (`roots_below`); delivered over nominal flow per tile of 1
mm2 on the veins (`delivered`); the lists `places_far`, `repaired` and `unsolved` of 5.1 and
of 3.2, step 8. The pieces of an arterial tie next to its root are where the pressures of the
table do not follow from the flows. In the rig the trees left 14 to 29 mmHg (median of four
eyes) between neighbouring roots, where one bed takes about 12 mmHg and its two ties 5; in one
eye less than 15 mmHg were left at 55 % of the places and less than nothing at 7 % (attack,
fault 30). Nothing in this specification cures that; it is reported (risk 19, question 11).

**Why these conditions** (growth): every boundary condition is local, so the flow of a place
does not depend on the field (99.9 % of segments within 2 %; with the pressure held only where
the box cuts a vein, as in mesh, 45 %, and blood runs away from the disc on 11 to 16 % of the
drawn vein length). The rig put the spread of venous pressure that real trees have between
neighbouring roots (3.4 to 7.5 mmHg) on the draining places of a synthetic bed: SD over mean
0.87 without it, 0.89 with it, no draining place gave blood (attack A4).

**What is conserved.**
- At every node that is not on a venous vessel of the node table: inflow equals outflow to
  1e-9 of the throughput. That includes every arterial node and every arterial root of the
  node table, by rule 5 (no prototype has this: 6 to 50 % of the nodes where beds meet trees
  are out of balance).
- At a venous root the bed delivers what the solve gives, and the tree is labelled with the
  nominal flow. The two agree in sum, not tie by tie. Exact balance on the veins would need
  the flow of the whole eye in one solve, which costs the independence of the field; the
  simpler option is taken.
- Over the eye: the arterial root carries *blood_flow*.

**The two known faults.**
- *Low speed* has three causes, and each is met separately. (1) The unit: networks give the
  mean over the lumen, measurements and the instrument's reference are of red cells: the format
  now names the conversion (factor 1.9 at 6.5 um). (2) The way of the blood in capillaries: set
  by the pitch of the places (5.1), target 19.9 pL/s per capillary within 25 %; the demand of
  a feeding cell is 330 to 500 pL/s in the macula on real trees (attack C3), as assumed. (3)
  The lumen (5.3).
- *Uneven flow* is cured as far as E10 shows it can be, by the layout of the places, by
  putting them on junctions and by taking out cross vessels, and bounded by targets F4 and F5
  of section 7: SD over mean of capillary speed at most 0.90 in beds 1 and 2 and 0.95 in bed
  3, and at most 6 % of the capillary length of a bed below a tenth of its mean speed (the
  prototypes under one physics: 1.2 to 1.4 and 8 to 13 %; measured in people 0.50 and about 2
  % of capillaries without red cells; an isotropic mesh cannot go below 0.53 and 6 %). In the
  rig the superficial bed of four real eyes, alone, with ideal ties and before cross vessels
  are out, has 0.86 to 0.92 and 5.7 to 6.4 % slow; the deep bed on a synthetic mesh 0.90 and
  7.2 %. So in the rig F4 is met without room to spare (0.92, 0.86, 0.89 and 0.91 in the four
  eyes: a mean of 0.895 against a bound of 0.90 on the mean), and F5 is at its bound in the
  superficial bed (5.9, 5.7, 6.4 and 6.1 %: a mean of 6.0 %) and above it in the deep bed. F5
  leans on step 7 of 3.2, which took the slow share of a synthetic bed from 6 to 4.5 % (E10c)
  and has not been run on these beds. Three beds with real ties have not been solved by
  anyone; work package 7 is the test, and its fallback is named there.

