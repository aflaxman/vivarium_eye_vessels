
## 3. The beds

### 3.0 The order of a field

The built box is field + margin (0.4 mm) + halo (1.0 mm). The beds are grown on the built box
widened by 0.08 mm on every side (**the padded box**). `capillaries.network` builds a field in
this order; each step names its section.

1. the plan of the eye, if none is given (4, 5.1);
2. the drawn vessels of the box in pieces, their depth and crossings (3.4) and their sleeves
   (3.3);
3. the pathways of the box (5.1) and the fields that the beds read (3.2, steps 1 to 6);
4. the superficial bed: its places and the chain of the ring (5.1; 3.2, step 4), then growth
   (3.1);
5. the intermediate bed: its places, among them the ends of the tips that left the superficial
   bed; growth; its depth on two levels (3.2, step 8); the capillaries to the superficial bed
   (5.2, item 2);
6. the deep bed: its places, the collecting venules and the ends of the tips that left the
   intermediate bed; growth; the capillaries to the beds above;
7. the vessels between a terminal and its places (5.2, item 1) and the capillaries between
   beds at hashed nodes (5.2, item 3);
8. the bed of the nerve fibre layer (3.6);
9. of two vessels between the same two nodes the one made first stays; a vessel from a node
   to itself goes;
10. the removal of dead branches (3.2, step 11), then the ties of bare terminals (5.2, item 4);
11. courses and the waviness of the tissue (3.2, step 13);
12. blind ends once more (3.2, step 14); the cut to what is saved; strands, the order of the
    rows, the layer grid and the description (1.3);
13. the solve, if it is asked for (5.4). Nothing before it depends on it.

**What a bed reads of the bed built before it.** Three things, and no other: (a) where its
tips may leave the plane: where the bed below is to stand (its barrier is 0 and its asked
length at least `least_length`); (b) the ends of the tips that left the bed above, which are
places of this bed (5.1); (c) for a tip that arrives at the inner edge of the intermediate or
the deep bed, whether a node of a bed above lies within `rise_reach` = 0.05 mm in the plane
(of the superficial bed for the intermediate bed; of the intermediate or the superficial bed
for the deep bed). The bed of the nerve fibre layer reads the nodes of the superficial bed.
Because of (b) and (c) the reaches of the three growths add (6.2).

### 3.1 The growth of one planar bed (`beds.grow_bed`)

`grow_bed` knows nothing of the retina. It is given, for the bed with the label b (1, 2, 3):
the key E of the eye; the padded box; the length of the bed on its plateau; functions of the
place: the length asked L(p) (mm/mm2),
an **axis** (a unit vector whose sign does not matter and its coherence, 0 none to 1), a
**barrier** (how deep p lies in the margin before what may not be entered: 0 outside, 1 and
more inside, with the unit vector o that points out of it), optionally the **seam** (true
where a tip ends, 3.3), the **rim** (the margin of the inner edge alone, as a barrier),
whether a bed above is in reach (`rise`) and whether the bed below stands (`can_dive`); the
**places** (5.1); the lumen of the eye; and the rules of a tip (appendix; the values of each
bed are given where they differ). L and the axis are read on a square lattice of `axis_pitch`
= 0.020 mm at absolute coordinates: the value at p is the value of the function at the centre
of the cell (floor(x / 0.02), floor(y / 0.02)), so that a place reads the same number in every
field.

B = `hash_u64(E, bed, b)` is the key of the bed. Streams are named as in 6.1; "hash(K, s, a,
...)" is `hash01` with the key K, the stream s and the whole numbers a, ..., and "normal(...)"
is `hash_normal`. An angle is turned counter-clockwise. A tip moves `step` = 0.010 mm per
round; its filopodia reach `reach` = 0.024 mm.

**Step 1. The drive.** Growth leaves less length where more is asked for, by a power below
one. So growth is driven for D(p) = `drive` x plateau x (max(L(p), 1e-6) / plateau)^(1 /
`response`), with plateau = the length of the bed on its plateau (`length_svp`, `length_icp`,
`length_dcp` of the layer model: 26.9, 23.6, 21.7; given to `grow_bed`), `response` = 0.55 (deep
bed 0.78) and `drive` = (1.30, 0.53, 0.40). Set on: the response measured on the three beds
of the design of round 2; the drives on the length per area at 2 mm nasal of eyes 6001 to
6008 (eye 6001 first), by the measurers' code.

**Step 2. Seeds** (`beds.seeds`). Candidates stand on a jittered square lattice of `lattice` =
0.020 mm. For every cell (i, j) with i from floor(x0 / 0.02) - 1 to floor(x1 / 0.02) + 1 and j
likewise over the padded box:

- its point: 0.02 x (i + 0.5 + 0.45 (2 u_0 - 1), j + 0.5 + 0.45 (2 u_1 - 1)), u_k = hash(B,
  seeds_b, i, j, k);
- the density asked: n = `seed_c` x D^2 at the point (`seed_c` = 0.15, 0.30, 0.30);
- it is a candidate when hash(B, seeds_b, i, j, 2) < n x boost x 0.02^2, with cover = pi x
  `hard`^2 and boost = -ln(1 - cover) / cover (`hard` = 0.45: 1.59), the candidates per seed
  that the next rule leaves;
- its rank is hash(B, seeds_b, i, j, 3) and its gap `hard` / sqrt(max(n, 1e-9)).

Two candidates clash when they are nearer than half the sum of their gaps. A candidate goes
when it clashes with one of higher rank, whether or not that one stays itself: one pass, so no
candidate reads beyond its own gap and that of a neighbour. Of what stays, a seed is one whose
barrier is below 0.3, whose asked length is at least `least_length` = 3 mm/mm2 and which lies
at least 16 um from every place. Seeds are held in the order of (i, j), i first.

**Step 3. The tips of a seed.** With (u, c) the axis and its coherence at the seed: the
heading h is u turned by `seed_dev_deg` x (1 - `seed_dev_tight` x c) x normal(B, seeds_b, i,
j, 5) (`seed_dev_deg` = 18, 45, 18; `seed_dev_tight` = 0.5). The seed sends two tips, one
along h (arm 0) and one along -h (arm 1). With hash(B, seeds_b, i, j, 6) < `third` (0.10,
0.40, 0.25) it sends a third (arm 2): along h turned by an angle between the two of
`third_angle_deg` ((70, 110), (60, 120), (60, 110)), at the share hash(B, seeds_b, i, j, 8),
to the left when hash(B, seeds_b, i, j, 7) < 0.5 and to the right otherwise; a third tip is
*born across the axis*. The name of a tip is `hash_u64(B, seeds_b, i, j, 10 + arm)`.

**Step 4. The tips of the places.** A place that sends tips gives each a direction, a number
of *free* steps for which it may run inside what is barred, and, for an arm of a pathway, the
number of first steps that are a vessel of that pathway (5.1). The tips of one place are
numbered from 0 in the order in which they are given; the name of a tip is `hash_u64(B,
place, c_i, c_j, number)` with (c_i, c_j) the 1 um cell of the place.

**Step 5. The places of the second wave** (`beds.lattice_places`). A second lattice of the
same pitch and jitter, of the stream `second_wave` (point by the draws 0 and 1, rank by the
draw 3). A place of it is kept when its barrier is 0 and its asked length at least
`least_length`. Its heading is the axis there turned by `second_dev_deg` = 25 degrees x
normal(B, second_wave, i, j, 5); its name is `hash_u64(B, second_wave, i, j, 9)`; its distance
is far = `far` / (L^(1 - `far_even`) x plateau^`far_even`) in mm, with (`far`, `far_even`) =
(1.15, 0), (1.05, 0.5), (1.00, 0.5): with `far_even` 0 the distance goes with one over the
length asked, with 0.5 with one over its root, so that sparse tissue is not left with holes as
much wider. Set on: eyes 6001 and 6006, the densest and the sparsest of the eight (the deep
bed of eye 6006 closed 0.70 of a window with a mean loop of 17,000 um2 before, 10,000 after).

**Step 6. What stands before the first round.** The fixed nodes are the places, in their
order, then the seeds. The tips are, in this order: arm 0 of every seed, arm 1 of every seed,
the third arms, then the tips of the places. Every tip has: its name K; the node at its end;
its heading; its age (steps taken, 0); whether it was born across the axis; its free steps and
its arm steps; the place of its birth; `since` (steps since its last branch, 0), the number
of its next branch (0) and the step count at which that branch is due,

  due(K, k) = `branch_least` + floor(-ln(1 - hash(K, branch, k, 0)) x max(`branch_mean` -
  `branch_least`, 0)), `branch_least` = 4, `branch_mean` = (14, 9, 9);

a gain 0.6 + 0.8 hash(K, wobble, 7) on its own turns; a rank hash(K, rank, 1); and, in a bed
whose tips may leave the plane (`dive`: beds 1 and 2, where `can_dive` is given), a life of
lo + floor(hash(K, branch, 77) x (hi - lo + 1)) steps with (lo, hi) = `life` = (12, 30), to
which a tip of a place adds its free and its arm steps.

The **occupancy** is a square lattice of `cell` = 0.012 mm at absolute coordinates that holds
at most one node per cell. Nodes are entered in batches: of the nodes of one batch that fall
into one cell the one of the highest rank stays, and a later batch replaces what an earlier
one left. The fixed nodes are the first batch, each with the rank hash(B, place, its 1 um
cell).

**Step 7. A round.** There are `rounds` = 24 rounds, t = 0 to 23. Before round 13 the second
wave is made (below). In a round every tip that is alive acts, all on the state that the
round began with; a node made in a round is seen from the next.

*7.1 What the filopodia find.* A tip of age 0 finds nothing. For a tip at p with the heading
h, a node c of the 5 x 5 occupancy cells about the cell of p **can be fused with** when all of
this holds:

- |c - p| <= `reach`, and c lies in the cone in front: (c - p) . h >= cos(`cone_deg`) |c - p|
  (`cone_deg` = 45, 75, 55);
- c was not made by the tip itself in its last `own_after` = 6 steps;
- c is at least `birth_clear` = 4 um from the place where the tip was born;
- c was not made by the tip that this tip left as a branch, while this tip is younger than 3
  steps; nor by a branch of this tip that is at most 3 steps old; nor, while this tip is at
  most 3 steps old, by a tip born at the same node;
- c is not one of the last three nodes of a tip that this tip must ignore (7.1, last
  paragraph);
- if c is the end of another tip that is alive and at least one step old: this tip has the
  lower rank of the two or the two headings are opposed (h . h' < -0.5), and c lies in the
  cone or within `tip_reach` = 11 um.

The nearest such node is the one found; of two at one distance the first in the order of the
cells, row by row (y, then x). If the middle between p and the node lies in what is barred
(barrier 1 or more), the node is not a port (a place on a vessel that tips may not approach
otherwise) and the tip has no free step left, the second nearest is tried by the same test,
and no third.

A tip that has found a node within `link` = 0.024 mm **fuses**: a piece is made from its end
to the node, and the tip ends ("fused"). When the node is the end of a live tip T that is not
opposed, T must from now on ignore the tip that joined it: of several that join T in one
round the one of the highest rank is remembered, and the one remembered before moves to a
second memory. (`link` equals `reach`, so every node found is fused with at once. The code
also turns a tip towards a found node that is farther than `link`, by at most `seek_cap_deg` =
50 degrees; with these values that never acts.)

*7.2 The end of life.* In a bed whose tips may leave the plane, a tip that has found nothing,
whose age has reached its life, and at whose end the bed below stands, ends there ("left the
plane"). Its course stays, and its end is handed to the bed below (5.1).

*7.3 The turn.* For every tip that is left: with u the axis at its end, pointed to the side
of h, and c its coherence,

  turn = a x c x angle(h -> u) + gain x own(K, age)

with a = `align` (0.35, 0.22, 0.35), or `align_cross` = 0.06 for a tip born across the axis.
own(K, n) is a smooth course through hashed normal numbers: with w = `wobble_steps` (6, 4, 6),
k = floor(n / w) and s = smoothstep((n mod w) / w), own = `wobble_deg` x ((1 - s) normal(K,
wobble, k) + s normal(K, wobble, k + 1)), `wobble_deg` = (4, 12, 12).

In the margin of a barrier (depth d > 0) a tip without free steps turns along the edge: with
t the tangent to the edge on the side that h points to (o turned by -90 degrees when h x o >=
0, by +90 otherwise) and g = t + clip(2d - 1, 0, 1.5) o,

  turn <- (1 - m) x turn + m x clip(angle(h -> g), +-`barrier_turn_deg`), m = min(1, 1.5 d),

`barrier_turn_deg` = 38. The turn is held within +-`turn_cap_deg` = 40 degrees, and the new
heading h_1 is h turned by it.

*7.4 The step.* The tip would step to q = p + `step` x h_1. If q is barred (barrier 1 or
more) and the tip has no free step:

- **at a seam** (q lies in a sleeve, 3.3): the tip does not turn along it. It looks for a node
  within `reach` in any direction, by the tests of 7.1 without the cone, and fuses with it; if
  there is none it ends where it stands ("ended"). This is what makes the border of a sleeve
  out of the ends of loops.
- **elsewhere**: it tries h_1 turned by s x (25, -25, 50, -50, 75, -75, 100, -100) degrees in
  this order, s = +1 when hash(K, wobble, age, 9) < 0.5 and -1 otherwise, and takes the first
  whose step is not barred. If none is free it fuses with a node within `reach` in any
  direction or, without one, ends; a tip that ends so at a place where the bed below stands,
  and that has taken a step, counts as one that left the plane.

Every tip that is left makes a node at q (it knows its tip, the number of its step and the
round) and a piece from the old end to it; its age and `since` grow by one, its arm steps and
its free steps fall by one (free steps are 0 at once when q is not barred). A tip that has
used its free steps and still stands in what is barred ends. The new nodes of the round are
one batch of the occupancy, each with the rank of its tip.

*7.5 The inner edge* (beds 2 and 3, where a rim is given). A tip without free steps whose new
end lies at a depth of `rim_split` = 0.3 or more in the margin of the inner edge has arrived
there. If a node of a bed above is in reach (3.0), it ends ("joined the bed above"): its
course stays and its end gets a capillary to that bed (5.2, item 2). Otherwise it ends
("ended"), and what it has laid regresses to its last junction (step 9c). So the inner edge
of a deeper bed is made of ends of loops and of vessels that go up, and no arcade runs along
it. Set on: pictures of deep slabs beside real scans (the arcade drew a sharp polygonal edge
round the hollow).

*7.6 Branches* (rounds 0 to 13: `branch_until` = 14). A tip that is alive, has no free step
and whose `since` has reached its due step count asks for a branch: to the left when hash(K,
branch, k, 1) < 0.5 and to the right otherwise (k the number of the branch), at an angle
between the two of `branch_angle_deg` ((50, 85), (50, 85), (40, 70)) at the share hash(K,
branch, k, 2), from its new heading. There is room for it when, at 0.4, 0.7 and 1.0 times the
distance clip(`room` / D, 0.02, 0.08) mm along that direction from the end of the tip (`room`
= 0.81: 30 um where 27 mm/mm2 are driven for), the 3 x 3 occupancy cells about the probe hold
no node but nodes of the tip's own course, and the barrier at the first probe is below 0.5.
Without room the tip asks again two steps later. With room a new tip leaves the end: name
`hash_u64(K, branch, k, 3)`, born across the axis, first acting in the next round, its first
branch due 2 steps later than due(name, 0); it does not fuse with the tip it left until it is
3 steps old. The tip that branched counts its branches up, sets `since` to 0 and draws its
next due step count.

*The second wave* (before round 13: `second_at` = 12). A cell of the occupancy is *supplied*
when it holds a node or lies in what is barred. Barred is asked on every second cell: for
every cell with even indices (i, j), at the corner (0.012 (i + 1), 0.012 (j + 1)) that it
shares with the cells (i + 1, j), (i, j + 1) and (i + 1, j + 1); if the barrier there is 1 or
more, the four are supplied. A place of step 5 is *far* when the distance from its cell to
the nearest supplied cell, in cell centres, is more than its distance `far`. Of two far
places nearer than half the sum of their distances the one of lower rank goes (one pass, as
for seeds). Every far place that stays becomes a fixed node, entered into the occupancy with
its rank, and sends two tips along its heading and against it, with the names `hash_u64(name
of the place, branch, 0, 5)` and `(..., 1, 5)`; they first act in round 13.

**Step 8. After the last round** every tip that is alive and at least one step old fuses with
the nearest node within min(`last_reach`, `reach`) = 0.024 mm in any direction (tests of 7.1
without the cone); one that finds none ends ("unfused"), or has left the plane where the bed
below stands.

**Step 9. What a bed loses, and what it gets** (in this order).

a. *Equal nodes.* Nodes whose coordinates agree when rounded to 1e-7 mm are one node, the
   first made. Of two pieces between the same two nodes the first made stays.
b. *Crossings* (`resolve_crossings`). Where two pieces that share no node cross (both
   parameters of the crossing strictly inside (1e-9, 1 - 1e-9)), a node is made at the
   crossing and both are cut there. Pairs are looked for among pieces whose middles are
   nearer than 0.02 mm; in a pass a piece is cut at most once: the pairs are gone through in
   the order of creation of their first, then of their second piece, for every piece only
   its first partner is tried, and a pair is taken when neither piece was cut in this pass;
   three passes. The point is computed on the piece made first.
c. *Regression* (`regress`). A piece that ends at a node with no other piece goes, again and
   again, unless that node is held (a place, the end of a tip that left the plane or joined
   the bed above) or the piece is a fixed vessel between places. Then, twice: the faces of
   the plane graph are found; a face is *tiny* when its area is below `tiny` = 600 um2; a
   strand (step e) may go when it borders a tiny face, is not a bridge of the graph (the faces
   on its two sides differ), holds no fixed vessel, and each of its two junctions is the end
   of three strands or more; at every junction the strand with the least value of -(its
   length rounded to 1e-9 mm) + 1e-6 x (the least hash(B, rank, 1 um cell of the middle) over
   its pieces) is its candidate, and a strand goes when it is the candidate at both of its
   junctions; blind ends go again.
d. *Junctions of four* (`split_junctions`). A node with four pieces or more that is not a
   place becomes junctions of three: of the two pieces that leave it side by side at the
   smallest angle, the one whose first piece is shorter is moved to the middle of the first
   piece of the other, which is cut there. Nodes are handled in the order of (x, y); a node
   one of whose pieces was touched in the pass waits for the next; three passes.
e. *Strands and ways.* A junction is a node with other than two pieces, or a held node; a
   strand is the chain of pieces between two junctions. From every node the shortest way
   along the bed to a draining place, and the shortest from a feeding place, are found, by
   the lengths of the pieces in the plane; a way longer than `gather_reach` = 0.30 mm is none.
   through(node) is the number of nodes whose way to a draining place passes through it,
   itself included. A piece on such a way is wider by the factor clip((through(of its end
   farther from the place) / 80)^0.4, 1, 1.75) (`gather` = 0.8 mm of vessel per capillary, in
   steps; `gather_power`; `widest_venous`); a piece on a way from a feeding place likewise,
   up to `widest_arterial` = 1.3; a piece on both takes the larger. Of two ways of one length
   the choice is not defined (6.3).
f. *Lumens.* The name of a piece is `hash_u64(B, lumen, 1 um cell of its middle)`; the name of
   a strand is the least name of its pieces. The radius of a piece is

     0.5 x lumen of the eye x `lumen_base` x clip(exp(`lumen_sd` x z), 0.62, 1.45) x exp(`ripple`
     x clip(n_r, -2, 2)) x (the factor of e)

   with z the normal number of `rehash`(name of the strand), n_r a noise of the bed at the
   middle of the piece (stream `ripple`, wavelengths `ripple_lengths` = 0.025 to 0.07 mm, key
   B), `lumen_base` = 0.95, `ripple` = 0.11 and `lumen_sd` = (0.14, 0.10, 0.10). Set on:
   `lumen_base` so that the mean of a bed with its wider vessels is the lumen of the eye
   (target A5); 0.14 on the spread of brightness between capillaries in sixteen real scans of
   one device (not a test part). A fixed vessel between places keeps the radius that the
   place gave it, and the first steps of an arm of a pathway are at least as wide as its arm
   (5.1).
g. *Kinds and roles.* A piece is a capillary of the bed (role 7). It is an arteriole of the
   bed (role 2) when its factor from the feeding side is at least 0.98 x `a1` = 1.196 and not
   below that from the draining side, a venule of the bed (role 3) when its factor from the
   draining side is at least 1.196 and it is no arteriole. Arm steps and fixed vessels have
   the kind, the role and the pathway that their place gives.
h. *The innermost vessels* (when the fovea lies in the built box and the bed has an inner
   edge). The directions about the fovea are cut into 720 bins. Every piece is sampled at
   five points (its ends, its quarters, its middle); of the samples of a bin that lie nearer
   to the fovea than the inner edge plus `ring_depth` = 0.08 mm the nearest marks its piece as
   innermost. An innermost capillary of the bed gets the role of the ring (8) in the
   superficial bed and role 9 in a deeper bed; the ends of innermost pieces are the nodes *on
   the edge*. In the superficial bed the innermost vessels are the laid chain (3.2, step 4).
i. *Depth and waviness.* A node that the bed made gets its depth from the field (3.2, steps
   2, 8 and 9) and the share of the waviness of the tissue that the field gives its place; in
   a deeper bed a node on the edge takes `ring_warp` = 0.15 of it and every other node all.
j. *What the bed hands on* (`Bed`): its nodes and pieces in the order of creation; for every
   place the node that it became, or -1 where no piece came to it; per node the way to a
   draining place and the *lean* (that way less the way from a feeding place; 0 where either
   is none); the ends of the tips that left the plane, with their headings, and of those that
   joined the bed above, as far as a piece still stands on them.

Reach, by rule: a round reads `reach` and moves `step`, so the 24 rounds of one bed read at
most 24 x 0.034 = 0.82 mm of tissue; a way reads 0.30 mm; the second wave reads `far`, 0.05
to 0.4 mm. Measured for the three beds one after the other: 6.2.
