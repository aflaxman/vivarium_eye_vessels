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

## 2. The amount (for 2.2)

Rule 2.2 is unchanged: it says what is ASKED (1.1). What STANDS is less, and the text of 2.2 should say so with these
numbers (eyes 6001 to 6008; `design.md`, section 2.7, has the table by region):

- In what a 3 mm field at the fovea saves, capillaries and joins that are made over what the rule asks: 0.883, 0.905,
  1.005, 0.969, 0.833, 0.940, 0.877, 0.935; mean 0.918 +- 0.054. In the ring 0.5 to 1.4 mm about the fovea the bed has
  4.84 +- 1.63 mm/mm2 where the rule by itself gives 4.92 (by eye 0.80 to 1.08 of the rule); by side nasal 6.85 (rule
  6.87), temporal 1.61 (1.59), superior 5.33 (5.75), inferior 5.56 (5.43). In the window at 2 mm nasal 19.86 +- 4.38 mm/mm2 by
  label. On the nerve head (0.55 to 1.0 disc radii) 24.1 to 31.2 mm/mm2 where the rule asks 29.6 to 35.2: 0.81 to 0.89.
- What takes the rest, step by step (eye 6001, mm in what is saved): asked 184.9; traced where the sheet is 218.5 (three
  candidates per capillary that is needed and the rule of 1.3 leave more than is asked); clear of drawn walls and of
  the other beds 182.2 (the walls take 13.4 to 18.8 % of what is traced in the eight eyes); clear of a capillary of
  higher priority 162.1; without parts under 40 um 159.3; on ears 134.1; joins on ears 29.2.
- The amount hangs on the drawn table: when drawn vessels with a lumen below 12 um are no walls (a PROBE), made over asked
  rises by 0.9 to 2.2 points in three eyes; below 15 um by 3.5 to 4.0 points.
- With the package's layer model rule 2.2 asks less in the macula than with the prototype's: 3.77 +- 1.42 mm/mm2 in the
  ring (300 seeds) against 4.92 (eight eyes of the prototype); 18.69 +- 2.98 in the window at 2 mm nasal against 15.3 to
  26.1. The bed was built with the prototype's layer model only.
- Links are not part of the amount: they add 1.2 to 1.7 mm/mm2 in the ring (bed label 4).

## 3. The reach (for 6.2): a sum, term by term

Nothing is removed after it is made, so there is no peel and its bound is 0. What decides a piece of the bed, and how far
from the piece each thing is read in the plane:

**A. The tissue alone (no reach inside the halo).** The layer model and the fibre axis; the wander (a noise at absolute
places); starting places, lengths, gaps and priorities (hashes of lattice cells); the rule of 1.3, which reads 1.75 mm and is
worked on the built box padded by 2.1 mm; tracing, which reads the fibre axis along the capillary (at most 0.35 mm each
way). All of it is the same in every box, exactly.

**B. The other beds** (what the bed reads of them is exact only as far as they are; their reach is the pattern's, 6.2).

| term | what is read | mm |
|---|---|---|
| the ear (1.10) | everything that makes a piece stand lies within the witness length along the bed, and every link of it within the debt in the plane | 0.45 (`ear`) |
| a link of that ear: a second link that touches it | the point of a link whose axis comes nearer than 2 w + g (10.4 um for a capillary lumen of 6.5 um) to it: both links are at most 0.12 mm long in the plane | 0.12 + 0.0104 + 0.12 = 0.2504 |
| the landing of that second link | nodes of the superficial bed within `link_reach` of its point | 0.12 |
| lumens about its way | a lumen of the superficial bed or between beds whose axis lies within its radius + w + g of the way | about 0.018 |
| **sum** | | **0.84** |

Every other reading of another bed is shorter and lies inside this sum: a capillary piece or a join against a vessel of
another bed (1.5b: the radius + w + g, about 0.02 mm); the 15 um that a landing keeps from the junctions of its vessel.
0.84 mm is at most the halo less 0.15 mm (0.85), which the interface asks of a generator. What the bed reads there is the
superficial bed AFTER its removal of dead branches, whose own rule reads 0.5 mm (6.2, `prune_reach`); the pattern holds
its beds by a measurement and not by a sum (6.2), and so the bed is held the same way: below.

**C. The drawn vessels** (the pattern hands the drawn pieces within 0.25 mm of the built box, that is 1.25 mm beyond what
is saved; they are not grown and are the same in every box that holds them).

| term | what is read | mm |
|---|---|---|
| a wall (1.5a), a drawn lumen about a join or a link | drawn pieces whose axis lies within r + 4 um (r + w + g) of the piece | r + 0.005, at most about 0.1 |
| the ear, where it hangs on ties | as in B; a tie counts next to nothing in the length of an ear | 0.45 |
| the pair of a place (1.8, item 2) | the other place of the stretch | 0.50 (`tie_pair`) |
| the roots that the other place finds | ends of drawn pieces within `tie_reach` | 0.18 |
| lumens about the way of that tie | a drawn lumen within r + w + g of the way | about 0.07 |
| **sum for a piece of a capillary or a join on the head** | | **1.20** |
| a piece of a tie, or of the tie of a tip: its own length on top | | 0.18 |
| **sum for a piece of a tie** | | **1.38** |

1.20 mm is inside the 1.25 mm that the pattern hands. 1.38 mm is not: FOR THE PIECES OF TIES THE SUM HOLDS ONLY IF THE
DRAWN PIECES ARE HANDED 0.40 MM BEYOND THE BUILT BOX (section 4, item 5). The worst case needs an ear of full length, a
pair at full distance and three ties at full length in one line; it was not met in a build (below).

**D. What has no bound and is said instead.** The flag "left standing on no way" of a vessel of another bed is the other
beds' and is read as it is given. A dead branch of another bed that is wider than the bound of their removal and that the
bed does not reach stays what the pattern made it (section 6, test 1 counts them).

**Measured**, as the second judge measured the first rebuild (the same field built with another halo, what is saved held
piece by piece against the build with 1.0 mm; judge B's `same_tissue.py`): 12 of 25 builds save the same network as the build with 1.0 mm (3 mm at the fovea of eyes 6001, 6003, 6007 with 0.2, 0.4, 0.6, 0.8, 1.5 mm; the dense field about (1.45, 0.45) of eyes 6001 and 6002 with 0.4, 0.6, 0.8, 1.5 mm; the disc field of eye 6001 with 0.6 and 1.5 mm). What differs (pieces without the same piece or with another lumen, both ways, by bed): 6001_dense_h0.4: deep 66; 6001_dense_h0.6: deep 2; 6001_disc_h0.6: deep 4; 6001_fovea_h0.2: superficial 14, intermediate 58, deep 1652, connecting 92; 6001_fovea_h0.4: deep 356, connecting 24; 6001_fovea_h0.6: deep 25; 6002_dense_h0.4: deep 483, connecting 30; 6003_fovea_h0.2: nerve fibre layer 12, superficial 146, intermediate 91, deep 1518, connecting 96; 6003_fovea_h0.4: deep 209, connecting 2; 6003_fovea_h0.6: deep 177, connecting 2; 6007_fovea_h0.2: superficial 48, intermediate 102, deep 2608, connecting 142; 6007_fovea_h0.4: deep 726, connecting 25; 6007_fovea_h0.6: deep 260, connecting 9. The bed and its links apart from the other beds (the second judge's `jm_other.py`, exact pieces), for every build in which the bed or a vessel between beds differs: 6001_fovea_h0.2: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 92; 6001_fovea_h0.4: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 24; 6002_dense_h0.4: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 30; 6003_fovea_h0.2: the bed 6 pieces, its links 20, other vessels between beds (the ties of the bed among them) 76, the farthest 121 um inside the saved edge; 6003_fovea_h0.4: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 2; 6003_fovea_h0.6: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 2; 6007_fovea_h0.2: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 142; 6007_fovea_h0.4: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 25; 6007_fovea_h0.6: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 9. In words: THE BED AND ITS LINKS ARE THE SAME IN 24 OF THE 25 BUILDS, down to a halo of 0.4 mm in every field and to 0.2 mm in two eyes of three. With 0.2 mm in eye 6003, 6 pieces of the bed carry another lumen and 20 pieces of links differ, at most 121 um inside the saved edge, where the superficial bed they land on differs (146 pieces). With 0.8 and 1.5 mm nothing differs in any bed (12 of 12); what differs below that is the pattern's deep bed and, below 0.6 mm, its other beds.

The same tissue in two fields (section 6, tests 2 and 3): 38 of 40 comparisons hold the same pieces with the same lumens, both ways (4,847,717 pieces held against each other). The two that do not are of one small field, the 3 mm field on the head of eye 6003 against the disc field and against the 6 mm field beside the head, over what is saved: 2 pieces of the DEEP bed carry another lumen there; no piece is missing, and nothing of the bed of the nerve fibre layer or of its links and ties differs in any of the 40.

## 4. The interface: how the generator is called, what it reads, what it returns

In the prototype the bed is one call, `nfl.lay(net, seed, key, eye, p, box, save_box, tree_nodes, tip_node, bed1)`, which
reads the graph of the field through four small readers (`drawn_interface`, `standing_interface`, `left_standing`,
`Model`) and writes its pieces into the graph. Behind the interface of 3.6 (`Callable[[NerveFibreRequest],
NerveFibreBed]`) it is the same function with the readers fed from the request. What follows says, field by field, what
is read and returned, and what the interface of version 3 does not carry yet. THE MAPPING ONTO THE TWO CLASSES WAS NOT
BUILT IN THIS STAGE: the prototype writes into the graph of the field, and the two classes exist in the specification
only. What was built and measured is the rule and what it reads.

**When it is called.** After the three beds and the vessels between them stand, AFTER the removal of dead branches of
those beds and after the ties of their bare terminals (3.0 calls a generator at step 8, before the removal). The bed has
to know which vessels of the superficial bed lie on a way from an artery to a vein, because a landing on such a vessel
is what it stands on. Either the call moves behind the removal, or the request carries that knowledge (below). With the
call behind the removal, item 6 of the interface ("a blind end of the bed goes at step 14") has nothing to do: the bed
makes no blind end and no vessel on no way (1.10).

**What it reads of the request.**

| field of `NerveFibreRequest` | read? | what of it |
|---|---|---|
| `key` | yes | every hash (streams 51040 to 51045, 51047, 51050; 51048 and 51049 only with switches that are off) |
| `layers` | yes | thickness of the nerve fibre layer at a place; the contour of the avascular zone; centre and radius of the nerve head; the traits *density* and *density_bed_0*; the fibre axis of 2.1 |
| `plan` | no | no pathway, no kind or unit of a pathway, no flow, no pressure |
| `box` | yes | the built box (starting places are taken on it padded by 2.1 mm; the saved square is read for the record only) |
| `drawn` | yes | every straight piece of a drawn vessel of the box: its two ends (place, depth, node of the graph), the radius of its lumen, artery or vein. Used as walls (1.5a), as lumens that a join, a link or a tie may not pass, and its ends as roots of ties (1.8) |
| `nodes` | yes | the nodes of the superficial bed: node, x, y, depth. `lean` is read only with `link_sides` (off) |
| `pieces` | yes | the pieces of the superficial bed: a, b |
| `feeding`, `draining` | no | the root of a tie is the nearest end of any drawn piece of the kind on or near the head (1.8, item 3); no pathway vessel is preferred |
| `lumen` | yes | the capillary lumen of the eye (the widest capillary is 1.45 x half of it) |
| `params` | yes | `PARAMS["nfl"]`; the waviness (`warp_um`, `warp_lengths`) to know where a node of another bed is written; `a1`, `v1` for the lumen of a tie |

**What it needs and the request of version 3 does not carry** (each is read from the graph of the field in the
prototype):

1. *Which vessels of the superficial bed lie on a way*, after the removal: per piece of `pieces` one truth value
   (`on_a_way`), false for a piece that the removal left standing although it lies on no way (the pattern leaves a dead
   branch wider than its bound, 6.2). A landing on a false piece is no foot (1.10), and the bed may bring it onto a way.
2. *Where a node of another bed is written*: the places of `nodes` with the waviness applied, or per node its share of
   the waviness (the prototype's `net.warp`). The bed asks its lumen tests where the vessels are written.
3. *The lumens in the way*: for every piece of the superficial bed AND of the vessels between beds: its two nodes, its
   lumen radius, and whether it is a plain capillary of the bed (a link lands only on a node where two plain capillaries
   of the superficial bed meet and nothing else). `pieces` has the superficial bed only and no radius. (A port that has
   no lumens at that step can hand the widest capillary lumen for every such piece; that was not measured.)
4. *Tips*: per node of a drawn vessel whether the vessel ends there (it follows from the drawn table) and whether a
   vessel that is not drawn stands at it (after the ties of bare terminals).
5. *Drawn pieces 0.40 mm beyond the built box* where a field holds the nerve head; the pattern hands 0.25 mm (section 3).

**What it returns** (`NerveFibreBed`).

- `x`, `y`, `depth`: its own nodes: the points of the capillaries that lie on ears, and the inner points of joins, links
  and ties (pieces of at most 10 um).
- `a`, `b`, `radius`, `name`: its pieces between own nodes; `name` is the piece's name of 1.12 (uint64).
- `before`, `after`: -1 everywhere. A point of the bed is written where it stands and a piece is a straight line.
  THE BED TAKES NONE OF THE WAVINESS (item 5 of the interface gives a generator's nodes the share 0.35): its clearances
  (4 um to a drawn wall, 1 um between lumens) are asked where the points stand.
- `joins`: one row for the last piece of every link (own node, node of the superficial bed; role: capillary between beds,
  bed 4) and for the first piece of every tie (own node, node of a drawn vessel; the role of a tie to a drawn artery or
  vein). It never asks for a piece of the superficial bed to be cut (`piece` and `share` are not used).
- What the return of version 3 cannot say: the inner pieces of a link are capillaries between beds (bed 4) and the inner
  pieces of a tie belong to the tie, but the interface gives every piece of `a`, `b` the role of a radial capillary of
  bed 0 (item 4). The port needs one role (and bed, kind) per piece, or it has to lay a link and a tie itself as the
  straight line that the generator tested (a link: straight in space; a tie: the depth changing last).
- `reach`: 0.84 mm for what it reads of the other beds (section 3); it reads drawn vessels farther (1.38 mm).
- `record`: 1.13.

**What every generator has to keep (the six items of 3.6), held against this one.** (1) A function of the request,
every choice a hash of names of the tissue, no generator of random numbers: yes. (2) The same in every box that holds the
saved square with the reach to spare; the reach at most the halo less 0.15 mm: 0.84 mm for the other beds; measured in
section 3. (3) It adds and ties, removes nothing, moves nothing: yes; it cuts no piece. (4) Roles: as above. (5) The
waviness and the smooth course: not for this bed (above). (6) The removal: needs the order above.

**What the rule of sides would need** (item 5 of this stage; measured, not kept): `lean` of `nodes`, which the request
has.

## 5. The targets of bed 0

Measured on the delivered networks of the development eyes 6001 to 6008 with the judges' code (`measured.json`). A target
"holds" when the mean of the eight eyes lies in its tolerance.

| target | asks | the bed has | |
|---|---|---|---|
| A1 length in the window at 2 mm nasal | 21.0 +- 12 % mm/mm2 (Chan 2012) | 19.86 +- 4.38 | holds |
| A3 mean area of closed loops there | 4,940 +- 25 % um2 (Chan 2012) | wall to wall 4,685 +- 995; between centrelines 6,010 +- 1,203 | holds wall to wall; holds between centrelines too |
| A4 how closed (round 1's rule) | at least 0.60 | wall to wall 0.159 +- 0.092; between centrelines 0.203 +- 0.111 | PROPOSED AS A DECLARED MISS |
| A5 lumen: mean by length; SD | 6.5 +- 0.4; 0.9 +- 0.3 um | 6.77; 0.87 | holds |
| A6 junctions with four or more vessels | at most 0.10 | 0.021 +- 0.005 | holds |
| A7 length over chord of a vessel between junctions | at least 1.10 | 1.087 +- 0.024 (a whole capillary 1.013) | PROPOSED AS A DECLARED MISS for bed 0 |
| C4 spacing of the capillaries 0.25 to 1.0 mm beyond the disc margin | 30 to 42 um (Yu 2015) | 32.9 to 43.3 um in three eyes, 40.2 to 49.2 in eye 6004 | holds in three eyes of four |
| C5 share of the length below the border to the ganglion cell layer | 0, at most 1 % | 0 | holds |
| C6 bed on the nerve head | more than 5 mm/mm2 | 24.1 to 31.2 | holds |
| E1 tips of drawn vessels with nothing at them (disc field) | 0 | 12, 15, 17, 15 | MISS, as in every build so far (the delivered prototype 18 and 25; the first rebuild 28 to 30) |
| lumens through each other with the bed in the pair, at one depth | 0 | 0 in all fourteen fields | holds |
| blind ends, islands, vessels on no way | 0 | 0 in every field built | holds (rule A4) |
| F5 (asked of beds 1 to 3): share of the length below a tenth of the mean speed | at most 0.06 | 0.106 +- 0.027 | not asked of bed 0; the superficial bed has 0.129 |

**A3: which definition the target means.** The table of targets says "wall to wall", and the number of the rule
(`join_every` = 0.14 mm) was derived from 4,940 um2 at a spacing of 35 um between centrelines. According to PubMed, Chan
et al. 2012 (Invest Ophthalmol Vis Sci 53: 5502; https://doi.org/10.1167/iovs.12-10265) labelled the vessels by perfusion
with phalloidin and measured "capillary loop area" on confocal images; the abstract does not say how a loop was outlined,
and the full text was not read in this stage. A loop outlined on an image of labelled vessels is the area that the
vessels enclose, which is the wall-to-wall reading. PROPOSED: A3 means wall to wall; whoever has the full text confirms
it. The bed is given both ways above.

**A4, proposed as a declared miss.** No design of any round met 0.60 (round 1's bed 0.099, the first rebuild 0.145, this
bed 0.159 +- 0.092). Long capillaries along the fibres with a join every 0.14 mm leave most of the window in open lanes; a bed
that closed 60 % of it would need joins every 40 to 50 um, which is the ladder made worse. Either the target is not of
this bed (Chan's loops are of the networks of the layers together) or the miss is declared.

**A7, proposed as a declared miss for bed 0** (or bed 0 is exempt): its capillaries are long and nearly straight. With
the wander and the leaning joins a vessel between junctions has 1.087 +- 0.024; a wander that met 1.10 by itself would need waves
of 60 to 120 um.

## 6. Tests

Each was run in this stage on the fields named, with the judges' code where there is one (`jcode/`, unchanged). The port
should carry them as tests of the generator; the numbers of fields are what was built here.

1. **Nothing on no way in a field that holds the nerve head.** Judge B's rows (`jm_wiring3.py`) on the field proper of the
   4.5 mm fields about the nerve head of eyes 6001 to 6004: blind ends 0, islands 0, vessels on no way 0, one-sided parts
   0; and the same on every field built: the fourteen delivered fields, the six fields on and across the nerve head and the two dense fields of tests 3 and 5: all 0; the twelve 6 mm fields: eleven all 0, eye 6701 an island of the superficial bed (15 vessels, 1.535 mm, about 1.6 mm inferior of the fovea) that is there without the bed too (a PROBE without the bed holds the same island) and that the second judge found in the delivered prototype; of the bed 0 in every field. The generator's own check (1.13) finds 0 pieces off a way in
   every build.
2. **The same tissue in two fields.** Judge B's `same_tissue.py`, field proper and what is saved, both ways:
      the 3 mm field at the fovea in the 6 mm field (eyes 6001, 6005) and in the 4 mm field about (0.5, 0) (eyes 6001 to 6008); a 3 mm field about (0.137, -0.291) in the 6 mm field (eyes 6001, 6005): 24 of 24 comparisons the same.
3. **A field that cuts the nerve head.** Eyes 6001 and 6003: a 3 mm field moved on the head (centre of the disc + (0.5, -0.4)) in the 4.5 mm field about the head and in a 6 mm field beside it (centre of the disc - (1.0, 0)); two 3 mm fields whose edge cuts the head (centre of the disc + (-1.7, 0.3): the field's edge 0.2 mm inside the centre; and + (0.4, 1.2): the field's lower edge 0.3 mm below the centre) in that 6 mm field: 14 of 16 comparisons the same (field proper and what is saved).
4. **The same bytes** from two fresh processes with different PYTHONHASHSEED: 14 of 14 with the same bytes in all three files (the fourteen delivered fields; PYTHONHASHSEED the seed of the eye and 7 x seed + 13)
5. **The reach.** The field built with halos of 0.2, 0.4, 0.6, 0.8 and 1.5 mm against the default 1.0 mm, what is saved
   compared piece by piece: 12 of 25 builds save the same network as the build with 1.0 mm (3 mm at the fovea of eyes 6001, 6003, 6007 with 0.2, 0.4, 0.6, 0.8, 1.5 mm; the dense field about (1.45, 0.45) of eyes 6001 and 6002 with 0.4, 0.6, 0.8, 1.5 mm; the disc field of eye 6001 with 0.6 and 1.5 mm). What differs (pieces without the same piece or with another lumen, both ways, by bed): 6001_dense_h0.4: deep 66; 6001_dense_h0.6: deep 2; 6001_disc_h0.6: deep 4; 6001_fovea_h0.2: superficial 14, intermediate 58, deep 1652, connecting 92; 6001_fovea_h0.4: deep 356, connecting 24; 6001_fovea_h0.6: deep 25; 6002_dense_h0.4: deep 483, connecting 30; 6003_fovea_h0.2: nerve fibre layer 12, superficial 146, intermediate 91, deep 1518, connecting 96; 6003_fovea_h0.4: deep 209, connecting 2; 6003_fovea_h0.6: deep 177, connecting 2; 6007_fovea_h0.2: superficial 48, intermediate 102, deep 2608, connecting 142; 6007_fovea_h0.4: deep 726, connecting 25; 6007_fovea_h0.6: deep 260, connecting 9. The bed and its links apart from the other beds (the second judge's `jm_other.py`, exact pieces), for every build in which the bed or a vessel between beds differs: 6001_fovea_h0.2: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 92; 6001_fovea_h0.4: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 24; 6002_dense_h0.4: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 30; 6003_fovea_h0.2: the bed 6 pieces, its links 20, other vessels between beds (the ties of the bed among them) 76, the farthest 121 um inside the saved edge; 6003_fovea_h0.4: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 2; 6003_fovea_h0.6: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 2; 6007_fovea_h0.2: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 142; 6007_fovea_h0.4: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 25; 6007_fovea_h0.6: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 9. In words: THE BED AND ITS LINKS ARE THE SAME IN 24 OF THE 25 BUILDS, down to a halo of 0.4 mm in every field and to 0.2 mm in two eyes of three. With 0.2 mm in eye 6003, 6 pieces of the bed carry another lumen and 20 pieces of links differ, at most 121 um inside the saved edge, where the superficial bed they land on differs (146 pieces). With 0.8 and 1.5 mm nothing differs in any bed (12 of 12); what differs below that is the pattern's deep bed and, below 0.6 mm, its other beds.
6. **The other beds are what they are without the bed.** A build with the bed switched off (length asked 0; a PROBE)
   against the delivered network, the second judge's `jm_other.py`: 7 fields (3 mm of eyes 6001, 6003, 6005, 6007; the disc fields of eyes 6001 and 6003; 6 mm of eye 6005): of 1,203,250 pieces of the drawn vessels and of the superficial, the intermediate and the deep bed, 15 are not the same piece with the same lumen, kind, bed and role (eye6001_3mm_fovea 0; eye6001_4p5mm_disc 0; eye6003_3mm_fovea 0; eye6003_4p5mm_disc 0; eye6005_3mm_fovea 0; eye6005_6mm_fovea 15; eye6007_3mm_fovea 0); 108,067 carry another running number of their vessel (the labels `unit` and `link` of the table, no property of the tissue). Vessels between beds: 12,788 pieces are there only with the bed (its ties), 0 only without it, 0 with another lumen or label. THE 15 PIECES: in the 6 mm field of eye 6005, 153 um inside the saved edge, 0.15 mm of the superficial bed are there only WITH the bed: a twig that the pattern's own removal left standing on no way, on which a link of the bed lands and through which an ear runs (`revive`; the build's record: 0.152 mm brought onto a way in what is saved), and which a later step of the pattern takes out when nothing hangs on it. So the rule holds in six fields of seven, and in the seventh the bed keeps 15 pieces of another bed that would otherwise go; with `revive` off it would hold in all, and the patch of the superficial bed in the disc field of eye 6003 (2.01 mm) would stand dead again
7. **No piece of the bed inside a drawn lumen in space, none through a vessel of the superficial bed** (the second judge's
   `jm_through.py`): 0 and 0 in all fourteen delivered fields.
8. **No two pieces of the bed cross at one depth** (judge B's row): 0 in all fourteen delivered fields. (The first freeze of
   this stage failed it: two joins with moved landings crossed; 1.7, item 7.)
9. **No generator of random numbers, no pressure and no flow in the module**: read from the syntax tree and the code of
   `nfl.py`.
10. **Cost**: a 3 mm field in under 20 s and under 1 GB (here 10.1 to 12.4 s and at most 518 MB at loads of 4 to 5).

## 7. The fourteen departures of the first rebuild: now the rule, changed, or gone

| # | departure of the first rebuild | now |
|---|---|---|
| 1 | A capillary is interrupted at a drawn wall and goes on beyond | THE RULE (1.5a) |
| 2 | No piece within the least gap (14 um) of a capillary of the same sheet with higher priority | THE RULE (1.5c), in the words of the code: of a piece of the higher capillary that is itself clear of a wall. CHANGED at its end: a gap end reaches out with a join and has no link (1.6) |
| 3 | Off the nerve head a piece needs the superficial bed within the reach of a link | GONE (`need_bed1` off). A piece that cannot stand is on no ear and is not made (1.10) |
| 4 | "Whose lumen holds the depth of the sheet": the depths of the two axes at the nearest points in the plane | THE RULE, CHANGED: the wall is asked in space too (1.5a, ii). Its remainder (44, 47, 47, 30 pieces of the bed inside a drawn lumen in four disc fields) is closed |
| 5 | A link lands on a node of the superficial bed, no edge is split; a fifth of the edge's length from its junctions; the nearest clear of twelve; one link per node; of two links that touch the later is not made | THE RULE (1.9), CHANGED in four points: 15 um along the vessel from both junctions in the place of a fifth of its length; one landing and touching lumens are one step; the search reads no join, and a link through a join is not made; a link is not laid through a tie |
| 6 | Joins: the nearest node of another capillary; a taken landing moves; not through a drawn lumen nor a capillary of the bed; one join per landing | THE RULE (1.7), CHANGED: the landing is moved 0 to 40 um along; not through a vessel of another bed; of two joins that cross the later is not made; a join in the way of a tie is not made; a gap end is the origin of a join |
| 7 | A part shorter than 0.04 mm is not made | THE RULE (1.5d) |
| 8 | The removal is the prototype's block rule with its bound of 0.5 mm, then blind ends | GONE. Nothing is removed and nothing is peeled: a piece is made only on an ear (1.10) |
| 9 | The clash rule is evaluated on a padded box | THE RULE (1.3): 2.1 mm, exact |
| 10 | One lumen per vessel between junctions, named by the least hash of its pieces | THE RULE (1.12) |
| 11 | Roles and labels; a link piece is written as laid | THE RULE (1.12); CHANGED: an arterial tie has the lumen a1 (was a2) |
| 12 | Beds 1 to 3 are decided without bed 0 | THE RULE (1.0), and it holds more strictly: the bed changes no piece of another bed and takes none out (a vessel that their removal left standing on no way may come to lie on a way) |
| 13 | Nerve head: a lattice of places turned by a hash of the eye; a place is the nearest free point of a capillary; the root is the nearest end of a drawn piece of the kind, free tips first; no pathway vessel is preferred | GONE and written again (1.8, 1.11). No lattice of places (stream 51046 is read by nothing): the places are the ends of the stretch of every part on the head; pairs; a tip that is still bare takes a point after the ears. KEPT of it: the root is the nearest end of a drawn piece of the kind, and no pathway is read |
| 14 | The layer model and the traits are the prototype's; the fibre axis is that of 2.1 | UNCHANGED. Section 2 gives the amount with the package's layer model beside it |
