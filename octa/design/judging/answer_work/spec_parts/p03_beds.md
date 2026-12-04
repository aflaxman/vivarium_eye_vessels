## 3. The beds

The order in which `capillaries.network` builds a field, each step with its section. The
built region is field + margin (0.4 mm) + halo (1.1 mm).

1. the plan of the eye, if none is given (sections 4, 5.1, 5.2, 5.4 "per eye");
2. the drawn vessels in pieces, their depth and crossings (3.4);
3. beds 1, 2 and 3: cells and mesh (3.2, steps 1 to 5); blind ends and small parts out (3.2,
   step 6);
4. bed 0: capillaries and joins (3.6, items 1 to 6);
5. places put on junctions; in bed 3 the terminal arterioles and converging venules marked
   (5.1, item 5; 5.2, items 7 and 8);
6. cross vessels out, blind ends out again (3.2, step 7);
7. ties, vessels between beds, links of bed 0 (5.2; 3.6, item 7);
8. parts without a way; blind ends of bed 0 (3.2, step 8; 3.6, item 7);
9. courses, dips, lumens (3.2, steps 9 to 11; 5.3);
10. the solve (5.4 "per field");
11. the tables, cut to field and margin by the middles of the pieces, the layer grid and the
    description (1.3).

### 3.1 The generator of a planar bed (`beds.plexus_mesh`): pattern of growth, contract of mesh

Inputs are fields, functions of the place: cells per area n(p), an axis a(p) and a stretch
s(p) >= 1 along it, and the kind of the place k(p): 0 a cell of the bed may have its centre
here; 1 empty (a cell with its centre here holds no bed); 2 no centre here; 3 empty and never
thinned. The caller gives n(p) in empty places too, as the density of the bed beside them, and
n(p) = 0 where no candidate is to stand. Plus `always`: centres that stay whatever happens (the
two rows of a ring). Output: `BedMesh` (1.1). The generator knows nothing of the retina and
solves nothing.

1. **Candidates.** `tissue.lattice`: a triangular lattice of 23 um at absolute coordinates over
   the box and a pad of 0.75 mm. The point of cell (i, j) is 0.023 (i + (j mod 2) / 2,
   j sqrt(3) / 2), displaced by 0.45 x 0.023 x sqrt(u_1) in the direction 2 pi u_2 (u_1, u_2:
   hashes of the cell). With n' = max(n, (0.70 / 0.12)^2), a candidate of kind 0 or 1 with n > 0
   stays when a hash of its cell is below 8 n' / (lattice points per area); every candidate of
   kind 3 stays; none stays where k = 2 or n = 0.
2. **Hard core.** Every candidate has the gap g = 0.70 / sqrt(n'), which is at most 0.12 mm,
   and a priority (a hash of its cell). Two candidates clash when one lies inside the gap of
   the other: for the candidate at p with gap g, axis a and stretch s, the one at q is inside
   when hypot(along / s, across x s) < g, along and across being the parts of q - p along and
   across a. `always` centres and candidates of kind 3 are chosen, and every candidate that
   clashes with one of them is out. Then, in each of two passes, every candidate still open
   that clashes with no open candidate of higher priority is chosen, and every open candidate
   that clashes with a newly chosen one is out. What is still open after the second pass is
   out. Places are rounded to 1 nm before distances are compared.
3. **Thin beds.** Where n < n', a chosen candidate that is neither an `always` centre nor of
   kind 3 stays when a second hash of its cell is below n / n'.
4. **Foam.** Delaunay triangulation of the centres that stay. A junction is the circumcentre of
   a triangle. A triangle is sound when its circumradius is below 2.2 times the mean over its
   corners of sqrt(2 / (sqrt(3) n)), the spacing of a lattice of that density, and below 0.5 mm.
   Two junctions are joined by an edge when their triangles share a side and both are sound;
   the edge runs between the two cells of that side. A cell is empty when its centre has k = 1
   or 3 or is an empty `always` centre. Edges between two empty cells are dropped; an edge
   between an empty cell and a cell of the bed is a border edge, and the mesh gives the centre
   of its empty cell (`empty_xy`), so that the caller can tell the border of the zone from the
   border of a sleeve.
5. **Reach.** Whether a candidate stays is decided by the candidates within three to four gaps
   of it (a candidate is open or not by the neighbours of its neighbours; times the stretch),
   a junction by the centres within its circumradius: about 0.4 mm in the macula, at most 1 mm.
   The generator pads its box by 0.75 mm and returns what lies in the box. A box inside a
   larger box gives the same edges in what is saved, because the saved region lies a further
   1.1 mm inside the box (test 18). The limit of 0.5 mm on a sound triangle is what bounds the
   reach, and it is new: growth has none. It acts below about 4.5 mm/mm2 (rig, attack F1: at
   5 to 9 mm/mm2 the mesh is closed and 5 % longer than asked, at 3.7 it has lost half of its
   length); no bed is built that thin (2.2).

Cells of this kind make a honeycomb of 1.945 sqrt(n) of length per area (`foam_length`,
measured by the growth designer and again in the rig: made over asked 0.99 to 1.02 from 11 to
44 mm/mm2, 0.97 at 60; a regular honeycomb has 1.86, cells at random 2.0), which is how n
follows from a target length.

Parameters: `cell_lattice` 0.023, `cell_jitter` 0.45, `cell_candidates` 8, `cell_gap` 0.70,
`cell_gap_most` 0.12, `cell_passes` 2, `foam_length` 1.945, `foam_radius` 2.2 (all growth;
"assumption" by its designer, calibrated on Chan's loop areas), `foam_radius_most` 0.5 (new).

### 3.2 Superficial, intermediate and deep bed, step by step

Steps 1 to 3 are functions of `fields.BedFields` (the plan reads them too); the others are in
`capillaries`. For bed b in the built region:

1. **Cells per area.** With p* = p, but for a place inside the inner edge of the bed (bed 1:
   the outline of the ring; beds 2 and 3: their closed line of 2.2) the point `edge_probe` =
   0.06 mm outside the edge in the same direction from the fovea (growth):

   n(p) = (max(L_b(p*), `least_length`) excess_b patch(p) / 1.945)^2, and n(p) = 0 where
   L_b(p*) < `least_length` / 2.

   L_b is `bed_length` of 2.2 (it holds the fill-in as sqrt(g_b), so n carries g_b itself).
   excess = 1.07, 1.09, 1.10 (`primitive_excess`; the share that step 7 takes out again;
   growth). patch = exp(0.10 m - 0.005), m a noise of 0.25 to 0.7 mm (`density_noise`; mesh has
   0.16; assumed, to be judged on pictures: the raters ask for density that varies over the
   field). Every empty place thereby has a density: inside an inner edge that of the bed just
   outside; in the sleeve of a kept artery, on the nerve head and in a hole of a changed layer
   model what the formula gives at the place, as if the bed were there; beyond the end of the
   intermediate bed that of the end, out to where the formula has fallen to half the least
   length (about 1.3 mm beyond the end: three or four rows of empty cells). Version 1 gave an
   empty place a density at an inner edge and in a sleeve only, so that a bed had no border at
   the nerve head and at its end (attack, fault 6). From the rig (X5): the end of the
   intermediate bed is one part without a blind end, with 3.5 to 5 % of two-way junctions.
2. **Axis and stretch.** Within 0.7 mm outside the inner edge of a bed the axis is radial about
   the fovea, and s falls linearly from 1.5 (bed 1) or 1.3 (beds 2 and 3) at 0.05 mm from the
   edge to 1 at 0.7 mm (growth; `radial_stretch`, `radial_reach`; assumed). In bed 3, within
   0.2 mm of the foot of a collecting venule (the feet of the plan are passed in), the axis
   points to the foot and s falls linearly from 2.0 at the foot to 1 at 0.2 mm; this goes
   before the other (`vortex_stretch`; the idea is mesh's, which has 2.6; untested in this
   generator). Elsewhere s = 1.
3. **Kinds of places.**
   - Beds 2 and 3: empty (k = 1) where the bed is not present (inside its closed line, on the
     nerve head, in a hole) and where L_b < `least_length`; k = 0 elsewhere.
   - Bed 1: empty (k = 1) likewise (its inner edge is the outline of the ring), and in the
     sleeve of a kept artery; empty and never thinned (k = 3) on the axis of a kept artery; no
     centre (k = 2) in a band round the sleeve and in a band about the outline of the ring.
     In full, for the piece of a kept **artery** nearest to the place, at the distance d from
     its axis, with its radius R and its clearance c = *free_zone* times a share that is 0.25
     for a lumen up to 6 um and rises linearly to 1 at 22 um (`free_zone_taper`; units):
     f = f_depth f_ring;
     f_depth = 1 - smoothstep((depth of the sheet of bed 1 - depth of the lower wall of the
     artery - 30 um) / 40 um), the depth of the artery by rule 2 of 3.4 alone, before any
     crossing (so that the plan can compute it): 1 where the vessel lies in the bed, 0 where
     the bed passes 70 um or more below it;
     f_ring = smoothstep((distance of the piece outside the outline of the ring - 0.05) / 0.10)
     (`sleeve_from_ring`): no sleeve within 50 um of the ring, the whole sleeve from 150 um.
     k = 3 where d < 12 um and f > 0.5 (about one candidate per 20 um of vessel);
     else k = 1 where d < (R + c) f;
     else k = 2 where d < [2 (R + c (1 + 0.3 m')) + 12 um] f, m' a noise of 0.1 to 0.3 mm
     clipped to [-2, 2];
     else k = 2 where the place is within 1.9 `ring_offset` of the outline of the ring (the
     rows of the ring stand there);
     else as for beds 2 and 3.
   - Inside the outline of the ring no bed is built, whatever `Layers.bed_present` says there
     (where the outline was smoothed or moved by a vessel it can lie a little outside R_w):
     every place inside it is empty for beds 1, 2 and 3, and `target_length` is 0.
   - Bed 0 has no kinds: a place can hold it where `target_length(0, p)` > 0.

   Why three kinds. The border between an empty cell and a cell of the bed is a capillary, and
   it lies half way between the two centres. In growth an empty cell may have its centre
   anywhere in the sleeve of an artery and a cell of the bed just outside it, so the border
   runs through the sleeve: a third to two thirds of the plateau density within 20 um of the
   wall. Here the empty centres that border the bed lie within 12 um of the axis and the
   nearest centre of the bed 2 (R + c) or more away, so the border lies about R + c from the
   axis and never over the vessel; the clearance is wider and narrower along the vessel by 30 %
   (measured along real vessels: SD 25 um on a mean of 67 um, Arthur 2019). Where the zone is
   and how wide is units'; this way of making it is new. From the rig (attack B1, 8 eyes):
   beside kept arteries of 20 to 30 / 30 to 45 / 45 to 70 um the capillary length within 20 um
   of the wall is 0.04 / 0.01 / 0.03 of the plateau and the zone is 35 / 39 / 42 um wide;
   beside pathway vessels the density is that of the plateau.

   **Kept veins have no sleeve.** Version 1 gave them one with a clearance of 7 um, which in
   units keeps junctions off a vein and here became a wall: half of the plateau only 13 to 17 um
   from the wall, a capillary along both sides of every vein, the bed in 33 parts per 3 mm
   field, 9 % of it without a way to both trees (attack, fault 10). Beside a kept vein the bed
   is as anywhere, and step 10 keeps its capillaries out of the lumen. Beds 0, 2 and 3 have no
   capillary-free zone: histology finds the two deeper beds under arteries in all cases, and
   all three designs have them there. Pathway vessels (section 4) have none either.

   Why the sleeve ends before the ring. Where a kept artery comes near the outline (33 um in one
   eye of 8), the empty cells of its sleeve met the empty cells of the zone, and the ring was
   no longer a closed chain (X9b). A vessel so near the zone is a terminal arteriole, whatever
   its flow says.
4. **The terminal ring (bed 1 only)** (growth's two rows; laid by arc length in version 2).
   Let the outline of the ring (2.4, item 3) have the length U, and let Q(s) be its point at
   the arc length s from its first sample, counter-clockwise, with the outward unit normal
   N(s) (the tangent by central difference over 8 um, turned by -90 degrees). count =
   max(round(U / 0.058), 12) (`ring_pitch`); step = U / count. For k = 0 to count - 1, with
   four hashes h_0 to h_3 of k in [0, 1):
   - an outer centre, of the bed, at Q(s) + 0.024 (0.8 + 0.5 h_2) N(s), s = (k + *ring_phase* +
     0.5 + 0.3 (h_0 - 0.5)) step;
   - an inner centre, empty, at Q(s) - 0.024 (0.8 + 0.5 h_3) N(s), s = (k + *ring_phase* + 0.3
     (h_1 - 0.5)) step
   (`ring_offset` 0.024, `ring_jitter` 0.3). Both rows are `always` centres, with
   1 / (0.058 x 0.048) cells per area for the hard core. The rows stand half a step apart, so
   that every cell of one borders two of the other and no four centres lie on one circle.
   **The ring is the set of border edges whose empty cell has its centre inside the outline of
   the ring** (`empty_xy`); they get role 10. This is the border between the zone and the bed,
   a closed chain whichever centres take part in it. Version 1 had growth's rule: rows at equal
   steps of angle with a jitter of ± 0.25 step, and the ring "the edges between the two rows".
   On units' outline neighbours of a row were then 8 to 111 um apart, a centre that is not of
   the ring got between the rows, and the chain had a hole in 1 eye of 8 as soon as cells
   stood behind the ring (which the fill-in of version 1 prevented). From the rig (X9b, 8 eyes
   with their vessels): one closed chain in 8 of 8; its nodes stray from the outline by 8 um in
   the median, 13 to 16 um at the 95th percentile, 23 um at most.
   Beds 2 and 3 end at their inner edges with the border edges that their empty cells give.
5. **Mesh.** `plexus_mesh` with the fields of steps 1 to 3. Junctions get the depth of the bed
   (2.2).
6. **Blind ends and small parts go.** Vessels that end at a junction with one vessel are removed
   until none is left; inside field and margin this removes nothing from a sound mesh (test 17).
   Then every connected part of the mesh of one bed whose extent (the larger side of the box
   round its junctions) is below `part_extent` = 0.5 mm, and which lies wholly more than
   `part_rim` = 0.3 mm inside the built region, is removed, and its length is written to
   `meta["removed"]`. Such parts are pockets of one to four cells between the sleeves of two
   arteries. A part of that size that touches the saved region lies at least 0.6 mm inside the
   built region, so every field sees it whole and decides alike. From the rig (X5): 2 to 4 per
   3 mm field at the fovea, 0.4 to 1.9 % of bed 1, about 0.3 % of all capillary length; none
   in beds 2 and 3. They go before the places are put on junctions, so that no place lands on
   one.
7. **Cross vessels go, by a rule without flow.** Places and, in bed 3, the terminal arterioles
   and converging venules are marked first (5.1, item 5; 5.2). A *vessel* here is the chain of
   edges between two junctions with three or more vessels. For each junction phi = d_f / (d_f
   + d_d), d_f and d_d its distances in the plane to the nearest feeding and the nearest
   draining place of the bed (in bed 3: to the nearest feeding place or junction on a terminal
   arteriole, and to the nearest foot of a collecting venule or junction on a converging
   venule). For each vessel of length l between junctions A and B: score = abs(phi_A - phi_B)
   (d_f + d_d at its middle) / l, which is about 1 along the way of the blood and 0 across it.
   A vessel is a candidate when its score is below `cross_score` of its bed (start 0.25 for
   each), it is not of the ring, not a border edge, not a terminal arteriole or converging
   venule, neither of its two junctions is a place, and each of its two junctions has three
   vessels at the start of the round. In each of two rounds a candidate goes when no candidate
   that shares a junction with it has a lower score (scores rounded to 1e-9; of two equal ones
   the lower name), and when its two junctions stay joined by a way of at most six vessels in
   the mesh without any candidate of the round. Blind ends that this leaves go as in step 6.
   `cross_score` is one number per bed, each calibrated so that the share of length that goes
   is the excess of step 1 less one (7, 9 and 10 %).
   Untested in a prototype. E10c tested a sequential form on a synthetic bed: with alternating
   places a tenth of the length gone lowers SD over mean of speed from 0.77 to 0.68 and the
   share of length below a tenth of the mean speed from 6 to 4.5 %; more than a tenth raises
   the slow share again; with places at random it does nothing. What it does to the loop areas
   and to how closed the mesh is must be measured (growth's remodelling, which removed as
   much, left both on target).
8. **No part without a way.** After the ties of 5.2 and the links of 3.6 are made, look at
   every connected part of the vessels of roles 2 to 12 that lies wholly more than `part_rim`
   inside the built region:
   - it reaches no root on an artery: it carries no blood of the plan. It is removed with its
     ties, its length is written to `meta["removed"]`, and its places are listed as dropped;
   - it reaches roots on arteries and none on a vein: the flow that enters could not leave. A
     postcapillary venule (role 3) is made from the junction of the part that is nearest in the
     plane to a piece of a vein, to that piece, within `tie_reach`; listed in `meta["flow"]`
     (`repaired`). With no vein in reach the part stays, is not solved, and is listed
     (`unsolved`).
   A part that reaches the rim is left as it is; if it has no root on a vein inside the built
   region it is not solved in this field (`hemo.solve` says so) and is listed.
   From the rig (X5, 16 fields): after step 6 no part wholly inside was left without a feeding
   or without a draining place. The rule is there so that the case is defined, and target H3
   counts what it removes. An artery that crosses a whole field cuts the superficial bed of
   that field in two; that is geometry, not a fault (in the temporal and disc fields the
   largest part held 0.24 to 0.98 of the bed, at the fovea 0.98 to 0.996).
9. **Courses** (from units; the first sentence is growth's). Junctions with two vessels of the
   bed move 0.4 of the way to the middle of their neighbours, junctions with three (a place
   counts by its vessels of the bed) 0.15, twice. Each vessel between two junctions is a
   centripetal Catmull-Rom curve through its nodes (a vessel of one edge is its chord), swung
   to one hashed side by `swing` = 0.10 of its length times sin(pi t), then displaced by a
   two-component tissue-fixed noise of `warp` = 7 um (wavelengths 0.045 to 0.14 mm) that is
   taken off linearly at its two ends so that junctions stay in place, and cut into pieces of
   at most 10 um. Depth is interpolated along it. The ring and the border edges get half the
   swing and half the warp. Units has a swing of 0.05 and a warp of 4.5 um on vessels that
   pass through several mesh points; on this mesh, where a vessel is one edge of 48 um (60 um
   once cross vessels are out), those values give a length over chord of 1.05 and the values
   here 1.11 (rig, X7). Both are calibrated on target A7 in work package 11, and the result is
   to be looked at before a panel sees it (risk 4).
10. **Dips** (from units, in the form of its rule for crossing vessels). For every node of
    beds 1 to 3, of a tie or of a vessel between beds, and every piece of a kept or pathway
    vessel whose wall is nearer than 30 um in the plane: depth = max(depth, depth of the
    vessel + (R + r + 2 um) smoothstep(1 - clear / 0.03)), clear being the distance in the
    plane from the node to the wall (0 under the vessel) and r the radius of the capillary. By
    rule 5 of 3.4 that is no deeper than the deep bed. A tie is exempt from the vessel it
    enters. After this step no centreline of a capillary lies inside the lumen of a drawn
    vessel (all three prototypes have 29 to 56 mm of capillary inside drawn lumens in a 6 mm
    field; growth lowers whole beds under wide vessels instead, which puts 7 % of the capillary
    length of a disc field into near-vertical pieces).
11. **Lumens** (5.3).

### 3.3 The capillary-free zone, said once more as a requirement

Beside a kept artery of 20 um or more the superficial capillary length within 20 um of the wall
is at most a tenth of the plateau, and the width of the zone does not depend on the calibre
from 22 um upward. Beside pathway vessels (section 4) and beside veins of any calibre there is
none: the bed reaches half of its plateau within 5 um of the wall. Units meets the first two
with a rule of its own generator (no junction of the bed in the zone; a capillary crosses it
only below the vessel). Here they follow from step 3 of 3.2, which the rig has shown on eight
eyes and no prototype has; and no prototype has the third, because none demotes twigs.
One difference from units is meant: there a capillary of the superficial bed may pass under an
artery inside the zone; here the superficial bed is open along every kept artery that lies in
it, and blood passes from one side to the other round the tips, through the pathway vessels
and through the two deeper beds. The capillary that borders the zone runs beside the artery as
an unbroken line (18 % of the length of bed 1 in the rig), where a real zone is bordered by
the ends of loops. Taking a share of those border capillaries out does not make loops: the
margin of a closed mesh is a chain again, one cell further out, and the zone becomes 60 to 87
um wide (rig, X10). So the line stays, and the next panel is to see it (risk 16).

### 3.4 Depth of drawn vessels and their crossings (from units)

1. Every segment of the node table is cut into pieces of at most 12 um on its straight line
   (`tree_piece`; `fields.pieces`, about 320,000 in an eye). In a network the end nodes carry
   `tree_node`, the pieces `tree_segment`. Radius, type and place are the node table's. A
   piece that holds a root of the plan is cut at the root, so that the root is a node of the
   network (`tree_node` -1) and the flow can step there (5.4, rule 5).
2. Centre depth before crossings (`Layers.vessel_depth`), radius R, nfl thickness N at the
   place, d_c the distance from the disc centre in disc radii:
   boundary = z_nfl_gcl - 3 um (artery) or + 8 um (vein);
   riding = R + 6 um + 0.3 max(N - 2R - 6 um, 0);
   large = max(smoothstep((2R in um - 20) / 40), 1 - smoothstep((d_c - 1) x disc radius / 0.3));
   depth = max(R + 6 um, (1 - large) boundary + large riding).
   Thin vessels lie at the top of the ganglion cell layer, arterioles in front of venules
   (Nesper 2018); wide ones ride under the ILM in the nerve fibre layer (An 2020); on the nerve
   head all ride, and a thin vessel sinks to its border over the first 0.3 mm outside the disc
   (version 1 had "large = 1 on the disc", a step of 118 to 151 um between two neighbouring
   pieces at the edge of the disc: attack, fault 17).
3. Crossings: every proper intersection in the plane of an arterial and a venous piece (kept
   and pathway vessels alike). The artery is on top with probability 0.77 temporal of the disc
   centre and 0.62 nasal of it (it gives 0.73 and 0.64 on the graph; Feist 1992: 0.74 and 0.60),
   decided by the hash of the 20 um lattice cell that holds the crossing point rounded to 1 nm.
4. Lowering, two passes: a venous piece under or beside an arterial piece (distance of the
   axes less than both radii + 30 um) goes to at least artery depth + (both radii + 2 um)
   smoothstep(1 - clear / 0.03), clear = distance of the axes less both radii. Within 20 um +
   1.5 (both radii) of a crossing with the vein on top the roles are exchanged.
5. Limits, in this order (the third is untested; units has none and pushes 8 % of the lower
   vessels below the inner retina): the lumens of an artery and a vein never overlap; the lower
   wall of a drawn vessel stays 6 um above z_inl_opl, and what is missing is taken from the
   upper vessel, which rises; the cover of the upper vessel under the ILM may then fall below
   6 um, down to nothing, and below nothing: its `depth` less its radius is then negative.
   This is not rare where the retina is thin: single vessels by rule 2 already have their
   lower wall below the limit on 18 to 38 % of the kept length of the temporal field, where
   arcade vessels of 95 um run in an inner retina of 100 um (rig, attack G1).
6. **The inner surface** (`z_ilm` of the layer file; new, a minimal shape). At a grid point p,
   over the pieces of drawn vessels whose axis is nearer than R + 40 um in the plane, at the
   distance d: lift = max(0, R + 6 um - depth of the piece); z_ilm(p) = - max over those pieces
   of lift x (1 if d <= R, else smoothstep(1 - (d - R) / 40 um)). It is 0 wherever every
   vessel keeps its cover of 6 um. The instrument starts its slabs there (1.3).
7. `meta["crossings"]` lists place and order.

### 3.5 What is not modelled in depth

The shape of the bulge over wide vessels beyond rule 6, the narrowing of a vein at a crossing
(16 to 22 %, Tomita 2023), the depth of the nerve head (an artery and a vein in one plexus edge
of the nerve head, in a few eyes of a hundred, are taken apart by rule 4 like any pair).

### 3.6 The bed of the nerve fibre layer (`beds.radial_bed`; from growth)

For each sheet k of 2.2, with `length_per_area` the share of the sheet in L_0 and `present`
as below:

1. Starting places: triangular lattice of 35 um (`rpc_lattice`), jitter 0.5; a place stays with
   probability 3 (target of the sheet) / (mean length x lattice density).
2. Each has a length uniform in 0.25 to 0.70 mm (hash) and a gap across the fibres of
   clip(0.48 / target, 0.014, 0.15) mm.
3. No two side by side: two places up to 0.35 mm apart clash when, in the frame of the fibre
   axis at the one of higher priority, they are nearer across than the mean of their gaps and
   nearer along than a quarter of the sum of their lengths. Which stay is decided as in 3.1,
   step 2, with three passes.
4. Each capillary is traced from its place both ways along `fibre_axis` in steps of 20 um for
   half its length. It ends where `present` says no: where the sheet is not (2.2: the layer too
   thin for it, the zone, the cup inside 0.55 disc radii), and 4 um before the wall of a drawn
   vessel whose lumen holds the depth of the sheet at that place (new, untested). In the
   network every step of 20 um is two straight pieces of 10 um (role 11, bed 0).
5. Depth by 2.2 with its two limits (the limits are mesh's: its bed has 0.4 % of its length
   below the layer, growth's 9.6 %). The levels of the sheets move over 10 um of thickness
   where a sheet is added (version 1 let them jump there: steps of 15, 14 and 29 um in one
   piece of 20 um; attack, fault 23).
6. Joins: along each capillary, every 0.14 mm (the first at a hashed offset), a capillary to
   the nearest point of another capillary of the same sheet within 0.07 mm, if there is one.
   Every capillary reaches out at each of these places. In growth only the one of two
   neighbours whose name comes first does, every 0.125 mm, and its bed is closed to 0.15 to
   0.21 only (anatomy judge). Two joins between the same two capillaries less than 40 um apart
   are one: the one that leaves the capillary whose name comes first. A join is a straight
   capillary of role 11 and bed 0, in pieces of at most 10 um, at the depths of its two ends.
   `rpc_join_every` 0.14 follows from Chan's loop area of 4,940 um2 at a spacing of 35 um.
   Untested.
7. **Where the bed meets the others** (version 1 gave no reach and nothing for the nerve head:
   attack, fault 7).
   - Off the nerve head the bed hangs on bed 1: at each end of a capillary and at every point
     of it whose step number is a multiple of 15 (0.30 mm; `rpc_link_every`), a *link* (role
     12, the lumen of a capillary) runs to the nearest point of an edge of bed 1 within
     `rpc_link_reach` = 0.12 mm in the plane, kept a fifth of the edge's length away from its
     two junctions; the edge is split there (a junction of three vessels). A second link that
     would land nearer than 10 um to one already on that edge is left out. Where no edge is in
     reach there is no link. The bed has no place of its own here: blood runs through it
     between the points where it hangs on bed 1.
   - On the nerve head (beds 1 to 3 are not there) the plan gives the bed places of its own
     (5.1, item 4) and ties to the drawn vessels (5.2, item 9): a place is put on the nearest
     point of a capillary of any sheet within `place_reach`.
   - A connected part of the bed (capillaries with their joins) that has neither a link nor a
     place falls under step 8 of 3.2 and is removed.
   - What is left of a capillary beyond its last join, link or place is a blind end and goes,
     as in step 6 of 3.2 (version 1 said this for every vessel in its step 8). Its length is
     not counted in `meta["removed"]`; `length_nfl` is calibrated on what stays (A1).
   Untested in a prototype and in the rig; how much of the bed the last rule takes on the
   nerve head, where no link holds an end, is not known (risk 5).

