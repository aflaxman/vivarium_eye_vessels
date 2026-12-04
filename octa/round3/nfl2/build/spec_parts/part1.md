# Rule 3.6 as it is built: the bed of the nerve fibre layer (bed 0), amended text for specification v3

Written from the code as it stands at the end of the fourth stage of round 3
(`octa/round3/nfl2/build/proto/nfl.py`, md5 51768745edba98b0826355ce0c8f4fae; its numbers in `proto/beds.py`,
`PARAMS["nfl"]`, md5 2780a2dfac3528955b3aa0bd3026df52; its streams in `proto/hashing.py`; the one call in
`proto/field.py`). Where this text and the code differ the code is what was measured. Every number below is the value in
force; `design.md` of the stage says on which eyes each number of this stage was set. Names in `code type` are entries of
`PARAMS["nfl"]` unless said otherwise. E is the key of the eye; hash(E, stream, names...) is the uniform number in [0, 1) of
6.1; a name is a whole number.

Sections: 1 the rule (3.6), item by item; 2 the amount (for 2.2); 3 the reach (for 6.2); 4 the interface; 5 the targets
of bed 0; 6 the tests; 7 what became of the first rebuild's fourteen departures.

## 1. The rule

### 1.0 What the generator is given, and the order in which it works

The generator runs once per field, after the three grown beds and the vessels between them stand, after the removal of
dead branches of those beds and after the ties of their bare terminals (in the prototype: after `wire.prune_dead` and
`wire.tie_bare_tips`). It adds nodes and pieces of its own and ties them to nodes that exist. It removes nothing, moves
nothing and cuts no piece of another bed; the other beds are piece for piece what they are without it.

It works in this order, and no later step changes an earlier one except where the text says "is not made":

1. starting places, lengths, gaps, priorities (1.2) and the rule that no two stand side by side (1.3), on the built box
   padded by 2.1 mm;
2. tracing, with the wander (1.4);
3. what interrupts a capillary: a drawn wall, a vessel of another bed, a capillary of higher priority; short parts (1.5);
4. the points, the parts, the ends; where links and joins are asked (1.6);
5. the joins (1.7);
6. on the nerve head: the places and their ties (1.8); a join in the way of a tie is not made;
7. off the nerve head: the links (1.9);
8. the ears: which pieces are made (1.10);
9. the tips of drawn vessels at which nothing stands (1.11);
10. lumens, roles, how the pieces are written (1.12); the record and the check (1.13).

Whatever is decided between two things is decided by their names (sheet, lattice cell, number of the point), never by the
order of an array; every draw is a hash of E, a stream and names of the tissue; no generator with a state is made.

### 1.1 Sheets, the amount asked, the depth (2.1, 2.2; unchanged)

- N(x, y) is the thickness of the nerve fibre layer in um (the layer model of the eye). The bed is ALLOWED at a place
  farther than `disc_inner` = 0.55 disc radii from the centre of the nerve head (outside the cup) and outside the smooth
  contour of the avascular zone (the contour is laid down in 2,880 directions and read between them).
- Sheet s (0, 1, 2) is PRESENT where the bed is allowed and N >= `sheets_um`[s] = 17.9, 62, 125 um.
- The length asked for all sheets together is `length` x *density* x *density_bed_0* x (1 - exp(-(N - 17.9) / `rise_um`))
  mm/mm2 where N >= 17.9, else 0; `length` = 30, `rise_um` = 24. Each sheet present is asked for an equal share of it.
- Depth of sheet s under the inner limiting membrane: level x N, clipped to [10 um, max(N - 4 um, 10 um)]
  (`limits_um`), with level = 0.62 - 0.24 s1 - 0.11 s2 for sheet 0, 0.78 - 0.23 s2 for sheet 1, 0.83 for sheet 2
  (`levels`), s1 = smoothstep((N - 57) / 10), s2 = smoothstep((N - 120) / 10) (`sheet_blend_um` = 10).
- The fibre axis u(x, y) is that of 2.1 (`fibre_raphe` = (-8, 0), `fibre_fovea` = 0.08, `fibre_nasal` = (2, 3)).
- THE NERVE HEAD is the disc of `disc_edge` = 1.0 disc radii about its centre.

### 1.2 Starting places (items 1 and 2 of 3.6; unchanged)

A triangular lattice at absolute coordinates with the pitch p = `lattice` = 0.035 mm and rows p x sqrt(3) / 2 apart; the
cell (i, j) has its centre at (p (i + (j mod 2) / 2), p sqrt(3) / 2 j). For each sheet s and cell (i, j):

- d = hash(E, `rpc_keep` 51041, s, i, j);
- the place is the centre moved by `jitter` x p x sqrt(hash(E, `rpc_cells` 51040, s, i, j, 0)) = up to 0.5 p in the
  direction 2 pi hash(E, `rpc_cells`, s, i, j, 1), rounded to 1 nm;
- with T the length asked of sheet s at the place (mm/mm2), the cell is a CANDIDATE when T > 0 and
  d < `candidates` x T / (mean length x cells per mm2) = 3 T / (0.475 x 942.6);
- its length is 0.25 + 0.45 hash(E, `rpc_length` 51043, s, i, j) mm (`length_range` = (0.25, 0.70));
- its gap across the fibres is clip(`gap` / T, 0.014, 0.15) mm with `gap` = 0.48 (`gap_limits`);
- its priority is the 64-bit number hash_u64(E, `rpc_priority` 51042, s, i, j).

The NAME of a capillary is (s, i, j). The candidates of a field are those of the built box padded by 2.1 mm (1.3).

### 1.3 No two side by side (item 3; unchanged; computed on a padded box)

Per sheet. Two candidates at most `clash` = 0.35 mm apart (distance to 1 nm) CLASH when, in the frame of the fibre axis at
the one of higher priority, they are nearer across the fibres than the mean of their two gaps and nearer along them than a
quarter of the sum of their two lengths. In each of `passes` = 3 passes, every open candidate that clashes with no open
candidate of higher priority is chosen, and every open candidate that clashes with one newly chosen is out. What is still
open after the third pass is out.

The state of a candidate after three passes reads candidates up to (2 x 3 - 1) x 0.35 = 1.75 mm away, and a capillary
whose starting place lies up to 0.35 mm (half the longest length) outside a box can reach into it. So the rule is worked
on the built box padded by 1.75 + 0.35 = 2.1 mm on every side, and the capillaries traced are the chosen ones whose
starting place lies within 0.35 mm of the built box, in the order of their names. This needs nothing but the layer model
and costs nothing of the halo.

### 1.4 Tracing (item 4), and the wander (new)

From its starting place a capillary is traced both ways along the fibre axis in steps of `step` = 0.020 mm, floor(half
its length / 0.020) steps each way; every step is two straight pieces of 0.010 mm (the middle point lies half a step
along the axis at the beginning of the step). The points of a capillary are numbered h = ..., -2, -1, 0, 1, 2, ... in
half steps from the starting place (h = 0). The NAME of a point is (s, i, j, h).

**The wander.** Every traced point is then moved to the left of the fibre axis at that point by
`wander_um` x w(x, y) = 12 um x w, where w is a noise of the tissue with unit variance: sqrt(2 / 24) times the sum of 24
plane waves whose wavelength (log-uniform between `wander_lengths` = 0.15 and 0.5 mm), direction and phase are
hash(E, `rpc_wander` 51047, 0, k, 0), (..., k, 1) and (..., k, 2) for the wave k. Neighbouring capillaries move together,
because w is a function of the place. Everything below (thickness, depth, walls, gaps, joins, links, ties) is asked at
the moved points. With 0 the course is the fibre line itself (the first rebuild).

A point is IN ITS SHEET when the sheet is present there (1.1, at the moved point). A capillary reaches from its starting
place, each way, as far as every point on the way is in its sheet; it has the depth of its sheet at every point.

### 1.5 What interrupts a capillary

A piece (10 um) of a capillary is not made, and the capillary goes on beyond it, where one of these holds, asked in this
order:

a. **A drawn wall, in the plane and in space.** r is the lumen radius of a drawn piece, c = `wall_um` = 4 um, w the
   radius of the widest capillary of the eye (1.45 x half its capillary lumen), g = `depth_gap_um` = 1 um. The piece is at
   a wall when (i) in the plane its axis comes nearer than r + c to the axis of the drawn piece and, at the two nearest
   points in the plane, the two axes differ in depth by less than r + w + g; or (ii) IN SPACE its axis comes nearer than
   r + c to the axis of the drawn piece (`wall_in_space`; new: (i) alone takes the depth of the drawn piece at the point
   nearest in the plane and lets a capillary pass a drawn piece that is steep in depth, at the margin of the nerve head).
   Every drawn piece of the box is a wall (arteries and veins alike).
b. **A vessel of another bed, in space** (`clear_of_beds`; new). The piece is not made when its axis comes nearer in space
   than (the radius of that piece + w + g) to the axis of a piece of the superficial bed or of a vessel between beds, as
   those are written (with their waviness; a piece of the pattern that is written with a swing counts 0.16 of its length
   wider). It is counted as an end at a wall.
c. **A capillary of higher priority within the least gap** (the first rebuild's departure 2). A piece that clears (a) and
   (b) is not made when it comes nearer than `gap_limits`[0] = 0.014 mm in the plane to a piece, itself clear of (a) and
   (b), of another capillary of its sheet whose priority is higher. (Item 3 lets two capillaries stand on one fibre line.)
d. **A short part.** A PART is a run of pieces of one capillary without a gap. A part of fewer than
   `least_part` / 0.010 = 4 pieces (shorter than 0.04 mm) is not made.

An END of a part is a WALL END when the piece beyond it was taken by (a) or (b), a GAP END when it was taken by (c) and
not by (a) or (b); every other end is where the capillary or its sheet ends.

### 1.6 Points, link points, the places of joins

The points of the capillaries are numbered in the order of their names (capillary, then h).

- A LINK POINT is: every end of a part, except a gap end (`gap_end` = "join": new; the first rebuild gave it a link);
  and every point whose h is a multiple of `link_every` / 0.010 = 30 (the starting place and every 0.30 mm from it,
  a gap end among them).
- A JOIN STEP is a point with even h for which (h / 2 - o) is a multiple of `join_every` / `step` = 7, with
  o = floor(7 x hash(E, `rpc_join` 51044, s, i, j)): one every 0.14 mm from a hashed first (`join_spacing` = "even").
- The ORIGIN OF A JOIN is: a join step that is an end of a part or no link point; for a join step that is a link point
  and no end, the next point (h + 1) instead; and every gap end (`gap_end` = "join").
- No join lands on a point that is the origin of a join or a link point (such a point is RESERVED).

### 1.7 Joins (item 6)

For every origin, in the order of the names, per sheet:

1. *The nearest point of another capillary* of its sheet within `join_reach` = 0.07 mm in the plane (among the 40 nearest
   points of the sheet; distance to 1 nm; of two equally near the point that comes first by name). None: no join.
2. *The landing is moved along the capillary it lands on* (`join_shift` = (0, 0.04) mm; new): by
   floor(5 x hash(E, `rpc_join`, s, i, j, h, 1)) points (0 to 4, that is 0 to 40 um) towards larger h when
   hash(E, `rpc_join`, s, i, j, h, 2) < 0.5 and towards smaller h otherwise, (s, i, j, h) being the name of the origin; it
   stops at the end of the part it landed on.
3. *A reserved landing* gives way to the neighbouring point of that capillary (h - 1 or h + 1) that is not reserved,
   the one nearer to the origin (distance to 1 nm; h - 1 when they are equal); both reserved: no join.
4. The join is the straight line between the two points, in pieces of at most 10 um. It is not made when a piece of it is
   at a drawn wall (1.5a, both tests), nor when it passes a vessel of another bed (1.5b), nor when it passes a capillary
   of the bed: axes nearer in space than 2 w + g, not counting the pieces of capillary at its own two end points, and
   those at the points next to them only when the join crosses them en face with less than 2 w between the centres in
   depth.
5. Two joins between the same two capillaries whose points lie fewer than `join_same` / 0.010 = 4 half steps apart on
   either capillary are one: taken in the order (the capillary whose name comes first, the other capillary, the joins
   that leave the first capillary before those that leave the other, the origin), a join stays unless one that stays
   already is that near.
6. Of two joins that land on one point the one whose origin comes first by name stays.
7. Of two joins of one sheet that cross each other en face (they lie at one depth) the one whose origin comes later by
   name is not made (new; ONE STEP: every pair is held at once). With moved landings two joins between the same two
   capillaries can stand as an X, which item 5 does not see when their ends lie 40 um apart on both.

### 1.8 On the nerve head: places and ties (item 7; rewritten)

On the head there is no other bed; the bed hangs on the drawn vessels by TIES. What is read of the drawn vessels: the
ends of their straight pieces (place, depth, the node of the graph, the radius of the lumen, artery or vein, and whether
the vessel ends there and nothing that is not drawn stands at it), no pathway, no kind of a pathway, no flow.

1. *Places.* For every part of a capillary with a point on the head: its STRETCH is from its first to its last point on
   the head (in the order of h), and the two ends of the stretch are the PLACES of the part (one place when the stretch
   is one point). A place is an end of the part or the last point before the part leaves the head.
2. *Pairs, and what a place wants.* The two places of a stretch are a PAIR when they lie at most `tie_pair` = 0.50 mm
   apart in the plane. In a pair the place nearer to the centre of the disc is the INNER one. A place without a pair is
   inner when its part runs from it away from the centre of the disc (the next point of the part is no nearer to the
   centre), and the place of a stretch of one point is inner. An inner place WANTS an artery, the other a vein.
3. *The root a place finds, per kind.* The ends of drawn pieces of that kind that lie on the head or at most
   `tie_root_beyond` = 0.18 mm outside it, within `tie_reach` = 0.18 mm of the place in the plane, the `tie_tries` = 48
   nearest, in the order of distance (to 1 nm), then x, then y: the first to which the straight way in space is CLEAR.
   Clear: the way (pieces of at most 10 um) passes no other drawn lumen (axes nearer than r + w + g in space; the
   drawn pieces of the root's own kind whose middle lies within 1.5 r_root + 20 um of the root do not count: the tie
   leaves from the axis of its own vessel), no capillary of the bed (as in 1.7, item 4, at its place) and no vessel of
   the superficial bed or between beds (axes nearer than the radius + 1.35 w + g). A search reads no join and no other
   tie.
4. *Which root is taken.* A pair takes one artery and one vein: each place the kind it wants, or each the other kind if
   that makes the two ties shorter together, or is the only way of the two that can be made (the wanted kinds when the
   two sums are equal). Where neither way can be made, each place of the pair takes the nearer of the two roots it found
   (the wanted kind when they are equally far). A place of a stretch whose other place lies beyond `tie_pair` takes the
   kind it wants where it found one, else the other. The place of a stretch of one point takes the nearer root.
5. A join that a tie would pass (as in 1.7, item 4, with the lumen of the tie taken as 1.35 w) is not made: the tie is
   what the part hangs on.

A tie is laid from the node of the drawn vessel to the point of the bed, in pieces of at most 10 um, the depth changing
last. Nothing on the head reads a pressure, a flow or another bed.

### 1.9 Off the nerve head: links (item 7)

What is read of the superficial bed: its nodes that lie on a capillary (two pieces of a plain capillary of that bed meet
there and nothing else), each with its place as written (with the waviness), its depth, and whether its vessel lies on a
way from an artery to a vein after the removal of that bed (a vessel that the removal left standing on no way is read
too, 1.10); the lumens of the pieces of the superficial bed and of the vessels between beds as written. A node MAY TAKE A
LINK when it lies at least `link_keep` = 0.015 mm along its vessel from both junctions of the vessel (new: the first
rebuild asked a fifth of the vessel's length, which reads the whole vessel).

For every link point that is not on the head, in the order of the names:

1. *The landing.* Of the `link_tries` = 12 nearest nodes that may take a link, within `link_reach` = 0.12 mm in the plane
   (distance to 1 nm; then x, then y), the first to which the straight way in space is clear: it passes no drawn lumen
   (r + w + g), no lumen of the superficial bed or of a vessel between beds (not counting the pieces at the landing node,
   and those at the nodes next to it only when crossed en face at one depth), no capillary of the bed (not counting the
   pieces at its own point, as in 1.7) and no tie. This search reads no join and no other link.
2. *Two links that touch* (axes nearer in space than 2 w + g; a shared landing among them): the one whose point comes
   later by name is not made. ONE STEP: all links of item 1 are held against each other at once, and a link that is not
   made brings no other back.
3. A link that would pass the lumen of a join is not made (`link_reads_joins`).

A link lands on the node; no piece of the superficial bed is cut.

### 1.10 The ears: which pieces are made (new; in the place of the removal and of the peel)

Nothing of the bed is removed after it is made. A piece of a capillary, a join, a link or a tie is MADE only if it lies
on an ear.

**The graph.** Nodes: the points of the bed and the nodes of the graph of the field that a link, a tie or a standing
piece touches. Pieces: the pieces of the capillaries, joins, links and ties laid so far, and (`revive`) the pieces of
other beds that their removal LEFT STANDING ON NO WAY. The length of a piece of a capillary, a join or a link is its
length in the plane; a piece of a tie or a standing piece counts a ten-thousandth of (its length in the plane + 1 um). Every piece is taken longer by 1e-9 x hash(E, `rpc_ear` 51050, cx, cy, 7) mm, (cx, cy) being the cell of
0.1 um that holds its middle, so that no two ways have one length.

**The feet**: the nodes where the bed hangs on what stands. (a) The landing of a link on a node of the superficial bed
whose vessel lies on a way: kind 0, "hangs on another bed". (b) The root of a tie: artery or vein. (c) A node of a
standing piece that is a node of a drawn vessel (artery or vein), or at which a vessel that lies on a way stands
(kind 0). The landing of a link on a vessel that was left standing on no way is no foot. A foot f is given the number
1e-9 x (0.1 + hash(E, `rpc_ear`, cx, cy, cz)) mm, (cx, cy) the cell of 1 um of the foot and cz its depth in 0.1 um, which
is added to every way from it, so that no node is equally far from two feet.

**The rule**, with the bound B = `ear` = 0.45 mm:

1. Every node within B of a foot along the pieces belongs to the foot it is nearest to and has one way back to it, the
   shortest. A foot STANDS; it has the witness length 0 and the debt 0.
2. A piece whose two ends belong to two different feet is the MIDDLE OF AN EAR when, with x and y the first nodes that
   stand on the ways back from its two ends:
   a. x and y are not two arteries and not two veins;
   b. the length of the way from x through the piece to y (ties counting next to nothing) plus the larger of the witness
      lengths of x and y is at most B: that sum is the witness length of the nodes of the ear;
   c. if x or y hangs on another bed: the same way with its ties at their full length in the plane, plus the larger debt
      of those of x and y that hang on another bed, is at most B: that sum is the debt of the nodes of the ear, and they
      hang on another bed.
   The ear is that way: all its pieces are on an ear, and all its nodes stand from now on.
3. Item 2 is said again, with the nodes that stand now, until no piece is added. A node on several new ears of one
   saying takes its numbers from one: an ear that hangs on no other bed first, then the least debt, then the least
   witness length.

*Why what is made lies on a way from an artery to a vein.* The two ways back from the ends of a middle share no node,
so an ear is a way without a repeated node between two different nodes that lie on such a way (or are an artery and a
vein, or one of the two and a node on a way): every piece of it lies on such a way. No blind end and no island can be
made, in any field, on the nerve head or off it, and nothing has to be taken out afterwards.

*Why it has a reach.* Everything that makes a node stand lies within its witness length along the bed, and every link
that makes it stand within its debt in the plane; neither passes B. A part that stands by ties alone reads no other bed.

*Standing pieces.* A piece of another bed that was left standing on no way and lies on an ear now lies on a way; it is
not changed, and a standing piece on no ear stays what the other beds made it. The bed never takes a piece of another
bed out.

What is on no ear is not made: a capillary piece, a join, a link or a tie.

### 1.11 Tips of drawn vessels at which nothing stands (rewritten)

After the ears. A TIP is the end of a drawn vessel; it is BARE when no vessel that is not drawn stands at it and no tie
that was made has its root there. A FREE POINT is a point of the bed that stands and is neither a link point, nor the
origin or landing of a join, nor the place of a tie that was made. The bare tips of the built box (`tip_ties` = "all"), in
the order of x then y (to 1 nm): each takes the nearest free point within `tie_reach` = 0.18 mm in the plane, the
`tip_tries` = 16 nearest in the order of distance, the first whose straight way is clear: no drawn lumen (as in 1.8), no
capillary of the bed, no vessel of the superficial bed or between beds, no link that was made, no tie of a place; a point
that hangs on another bed only if the distance and its debt are together at most B. A tie that would pass a join is
not laid. Of two tips that take one point the one that comes first keeps it. The tie has the kind of the tip. It lies on
a way (from the tip through a point that stands), and nothing depends on it.

### 1.12 Lumens, roles, how the pieces are written

- A VESSEL of the bed is a run of pieces between two junctions (nodes with other than two pieces, or nodes of the graph
  of the field). The NAME OF A PIECE is hash_u64(E, `rpc_lumen` 51045, s, i, j, h, what, n): (s, i, j, h) the name of the
  point it starts from (a capillary piece), leaves (a join, a link) or ends on (a tie), what = 0 capillary, 1 join,
  2 link, 3 tie of a place, 4 tie of a tip, n its number along the join, link or tie. A vessel has one number z: the
  normal quantile of the mixed least name of its pieces.
- Capillaries, joins and links: lumen = the capillary lumen of the eye x clip(exp(`lumen_sd` x z), 0.62, 1.45),
  `lumen_sd` = 0.13 (5.3).
- Ties: the capillary lumen of the eye x a1 (1.22) for an arterial tie, x v1 (1.42) for a venous one, x exp(0.10 z)
  (5.3: an arm of a pathway; the first rebuild took a2 for the arterial ones).
- Capillaries and joins: bed 0, the role of a radial capillary. Links: bed 4 (between beds), the role of a capillary
  between the nerve fibre bed and the superficial bed, kind capillary. Ties: bed 4, the roles of a precapillary
  arteriole and a postcapillary venule, kind artery or vein.
- A point of the bed is written where it stands: it takes none of the waviness, and its pieces are not cut again.

### 1.13 The record and the check

The record of a build holds, step by step, the length in what is saved (asked by rule 2.2; traced; clear of walls; clear
of a capillary of higher priority; without short parts; on ears), the counts of every reason a join, a link or a tie is
not made, the ears (feet, sayings, the longest witness length and the largest debt), the head (places, pairs, ties, the
bed on the head over what is asked) and the tips. With `check_ways` it also holds a check that takes nothing out: by the
block rule of the prototype's removal with no bound, is every piece that was made on a way from a drawn artery to a drawn
vein. It has found 0 pieces off a way in every build of the stage.

### 1.14 Switches that were measured and are off

`wall_end` ("none": no link at a wall end; "shift": a capillary stops a hashed 0 to 60 um before a wall, by
hash(E, `rpc_link` 51048, s, i, j, h, 0); "spare": a wall end keeps its link only where its part lies on no ear without it,
the ears said twice), `wall_join` (a join at every wall end), `join_spacing` = "hashed" (every step a join with the
probability 1/7, hash(E, `rpc_join`, s, i, j, h / 2, 3)), `link_sides` (the link points of a part want in turn the clear node
with the largest and the least lean, the first by hash(E, `rpc_side` 51049, s, i, j)), `link_ground`, `need_bed1`,
`walls_from_um` (a PROBE: thin drawn vessels are no walls). `design.md`, section 4, has what each did.
