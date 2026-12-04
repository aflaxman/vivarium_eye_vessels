# Where a builder would have to guess: the list of the first pass

Written between 22:14 and 22:16 UTC on 3 December (clock readings 22:14:41 and 22:16:23), after one reading of
`capillaries_spec_v3.md` (md5 700ee0730affff89d3b136c343b90dda), of `port_map.md` and of the
package code on the base (commit 6acab4b), and BEFORE the prototype's code was opened. Each
entry: where, what has to be guessed, and the readings. The resolution by the code is in
`review.md`, under the same number.

## A. The base amended

- A1 `tissue._stream` on the base refuses a number above `len(STREAMS) - 1` (a range, not
  membership). With the numbers of 6.1 (0, 1, 8, 14, 20, 777, 51001 ...) the check has to
  become "is a value of `STREAMS`". The text says only that the numbers are "no longer
  consecutive". The base's tests pin `list(STREAMS.values()) == list(range(47))` and the
  words "0 to 46".
- A2 `hash_u64` with an array as key: which arrays (dtype uint64 only? a signed array?), and
  how key and keys broadcast. Not said.
- A3 "z the normal number of `rehash`(name of the strand)" (3.1, 9f): no public function of
  `tissue` turns a 64-bit number into a number in [0, 1) or into a normal number
  (`hash01` and `hash_normal` take key, stream, keys). `beds` would have to copy the private
  conversion ((h >> 11) / 2^53, clip, ndtri). Readings: that conversion; or `hash_normal`
  with the name as key and some stream.
- A4 `Layers.inner_edge`: "72 directions 5 degrees apart" (from which direction, computed
  how), "round" (halves); both act on the count of points only through a last digit.
  `Layers.blend(0, ...)` and `depth_noise(0, ...)`: not defined (refuse? 1 and 0?).
- A5 The table of traits in 2.3 still holds row 17 (`lattice_angle`), which 1.1 strikes.
- A6 `interchange.PATHWAY_ROLES`: A's list of public names has it, 1.3 does not say what it
  becomes (roles 1 to 6: "may have a pathway").
- A7 `vnv/capillary_anatomy.py`, "the roles by their new names; mechanical":
  (a) `first_beds` (E2) follows "feeding" and "diving arterioles" (roles of the first design)
  from a drawn artery to a bed; `deep_bed_inflow` (E3) counts what "diving arterioles" bring;
  `collecting_venules` counts under `labelled` the nodes at which a vessel of the role
  "collecting venule" meets a vessel of the deep bed. None of the three roles exists in the
  table of 1.3, and in the pattern a capillary of a bed leaves a drawn node with no tie at
  all. What each function measures with twelve roles is not said (E3 is "changed", with no
  definition of an inlet).
  (b) Test 63 wants the 18 rows of 7.2 in `TARGETS`. A `Target` names the functions that
  measure it (`measured_by`), and the base's test demands that each exists in the module.
  The base has no function for B4, E8, H6 to H9, L1 to L3, M1 to M3, A10 (they were measured
  by the measurers' own code). No work package writes them; A's size (250 lines) cannot hold
  them; test 43 and work package I need them.
  (c) `removed_share` (H3) sums EVERY number of `meta["removed"]`. With the record of 3.2,
  step 11 (the reach, counts, lengths by bed, a share) that sum is nonsense. The keys of
  `meta["removed"]` are named nowhere.
  (d) `bare_tips(net, reach=0.030)` (E1) counts a terminal as bare when no root lies within
  30 um; the reworded E1 says "with no vessel at them".
  (e) J1: "no longer targets" in 7.1, and test 63 keeps every row but H4. In or out?
  (f) The kind of each new target (measured, unsourced, required) is not given per row.
- A8 The description: `meta["flow"]` and `meta["removed"]` are described in words; no key
  but `note` has a name, a type or a unit. The base reads `meta["flow"]["cell_free_layer_um"]`,
  `["roots_below"]`, `["places_far"]`. Tests 47 and 54 cannot be written without the keys.
  `meta["parameters"]` ("both dictionaries in force and `Layers.describe()`"): under which
  keys?
- A9 Test 5: "read as lines, `inner_edge(32, 0.042)` lies outside `inner_edge(2, 0.040)` and
  that outside `inner_edge(0, 0.032)` in 720 directions of 20 eyes". The lines for 0 and for
  2 um lie a few um apart and are polygons of about 60 and 50 points with other directions,
  read by linear interpolation: is this true? (To be computed with the base's `Layers`.)

## B. The grower

- B1 `seeds(...)`: (a) the last filter of step 2 (barrier below 0.3, asked length, 16 um from
  every place) needs barrier and places, which `seeds` does not get: whose is it? Step 2 is
  in B's sections and not in E's. (b) Are candidates of the ring of cells outside the box
  returned? (c) The 16 um have no name.
- B2 `lattice_places`: which cells (as the seeds, one beyond the box?), in which order.
- B3 `grow`: `side_room: Field | None` is in the signature twice and explained nowhere. What
  does it return (D? the distance `room / D`?), and what holds with None? How is "a uniform
  length asked" (test 14) given to `grow`, which has no length?
- B4 `grow`: the keys of its result are not named (per node, per piece and per tip each
  have a `tip`; "how it ended" has no codes; "the number of far places" is no array in a
  `dict[str, np.ndarray]`). E, C (stage records) and the adapters of the substitution read it.
- B5 `tips["place"]` beside `tips["node"]`: the node of birth, or the index of the place (-1
  for a seed)?
- B6 What a tip does at the border of the padded box, and how far the occupancy reaches
  beyond it (A.3: "a pad of the occupancy ... `room_most`"), is not said. The reference
  compares what is saved, and the reach of growth is 0.87 mm of 1.0: a border rule that
  differs can show.
- B7 7.1, the list of tests: (a) "not made by the tip itself in its last 6 steps": which
  steps exactly (age - step < 6 or <= 6); (b) "younger than 3 steps" and twice "at most 3
  steps old" in one sentence: three thresholds or one; (c) the last bullet: "c lies in the
  cone or within `tip_reach`" while the first bullet already demands the cone of every node:
  is the cone waived for the end of a live tip within 11 um, or is "or within 11 um" empty;
  (d) the end of a live tip of age 0; (e) "the tests of 7.1 without the cone" (7.4, step 8):
  with the second try behind a barred middle or without.
- B8 7.4: (a) "a tip that ends so at a place where the bed below stands ... counts as one
  that left the plane" stands in the bullet "elsewhere": also at a seam? (b) "A tip that has
  used its free steps and still stands in what is barred ends": with which record ("ended"),
  and does it leave the plane where the bed below stands? (c) Does a tip with arm steps
  fuse, turn and branch like any other?
- B9 The second wave: "before round 13: `second_at` = 12" with rounds t = 0 to 23, and
  branches in "rounds 0 to 13: `branch_until` = 14". Made before the round t = 12 or t = 13?
  "even indices (i, j)" of occupancy cells: absolute cell numbers or numbers from the corner
  of the occupancy (the second depends on the box)?
- B10 7.6: "Without room the tip asks again two steps later": how it is counted (`since`,
  the due count). "nodes of the tip's own course": with the node at which it was born?
- B11 `resolve_crossings`: "for every piece only its first partner is tried": the first
  near piece or the first that crosses; the order of the pieces of the result (where the
  second half of a cut piece stands) is not said and is "the order of creation" for all that
  follows. Likewise `split_junctions`.
- B12 `regress`: "at every junction the strand with the least value ... is its candidate":
  among all strands at the junction or among those that may go.
- B13 The defaults of the rules: `beds` imports only `tissue`, the dictionary is
  `fields.PARAMS` (wave 2). Where does B take its defaults from for its tests, and what does
  test 24 ("a rule name that `GROW_NAMES` does not have raises") call?
- B14 Test 17: "a piece that three others cross has its three nodes after two passes" holds
  only if the first cut parts the other two crossings.

## C. The reference harness

- C1 R1 regrows the eye and compares it with the cached one; on another processor the node
  table differs in its last digits by the package's own account. Are R2 to R6 built from the
  cached eye (state and node table of the pickle) or from the regrown one?
- C2 The signatures of `EyePlan._kind_draw` and `_begin_draws` are not given. The reference
  needs the row of the terminal and the number of sites ("by its row number modulo the
  number of sites"), and it draws a share in 0.25 to 1 and a direction in 0 to 2 pi, where
  the rule of the package has 0.25 + 0.75 h_1 and 2 pi h_2: fed as h_1, h_2 the numbers do not
  come back to the bit.
- C3 What (x, y) the three draws are called with (the crossing point rounded to 1 nm or not;
  the middle of which line, before or after the waviness): the reference replaces them by a
  sine of exactly that floating-point place, so the caller's arithmetic is part of the
  interface.
- C4 "The ten core files" are copied to make stage records and substitution runs. Do the
  ten run alone (the cache of grown eyes `grow.py`, the kit, the pinned engine, networkx)?
- C5 `compare` "on the reference network against itself", the solve of K "on the
  prototype's saved networks (roles mapped)" and step (1) of the report need the prototype's
  files as a network of format version 1 (`tree_node`, `tree_segment`, `strand`, `pathway`,
  fourteen keys, eleven surfaces on the absolute grid). No package owns that converter.
- C6 The stage records are held against "one build object" of H2 whose attributes are
  private and unnamed; C is written in waves 1 and 2, H2 in wave 3.
- C7 R6: "On the grid points that the two layer files share": does the prototype's grid
  share points with x = 0.02 k (its step, its corner)?

## D. The plan of an eye

- D1 The twig. Head: "from a terminal upward as long as the parent has one child and is not
  a root". Section 4, item 2: "the terminal and, upward, every row whose parent has one
  child and is no root". On a chain fork F, c1, c2, terminal c3 the first gives {c3, c2, c1}
  (topmost c1), the second {c3, c2} (topmost c2). One row per twig; it decides role 1, the
  sleeve of 15 um, the places on twigs.
- D2 Item 4: "the terminal that is nearest to it downstream along the tree": by length in
  mm or by the number of rows; the way of a row to the terminal of a child.
- D3 Item 6: "every two such points nearer than 0.40 mm move apart ... by 0.25 x (0.40 -
  their distance) each": all pairs at once on the places the round began with, or one after
  the other. Two points at one place.
- D4 `DrawnRule = Callable[[pd.DataFrame, Layers], pd.DataFrame]`: which columns it gets
  and returns, how parents are numbered when rows are left out, what `flow` it carries.
- D5 `table.children` (a count?), `table.twig` for the topmost row, `pathways.begin_x` of a
  pathway without D (NaN?), the order of `pathways`.
- D6 `eye_plan(..., params=None)`: `wiring` may not import `fields` (1.1; test 35), where
  the dictionary is. With None, where do the eight defaults come from once D's "dictionary
  of its own" is gone?
- D7 A terminal without a site takes the site of the first row with one above it; two such
  terminals under one row would have one name, and `eye_plan` raises. Can it happen in a
  grown eye? (To be counted on a cached eye.)
- D8 Test 30 needs `network` (wave 3) and is a merge condition of wave 1.

## E. One bed from fields

- E1 `grow_bed(..., lumen: float, ...)`: mm or um. (The trait is um, the request of 3.6
  says mm.)
- E2 The rank of a fixed node in the occupancy: "each with the rank hash(B, place, its 1 um
  cell)": also a seed, which has a rank of its own (draw 3)?
- E3 9h in the superficial bed: "An innermost capillary of the bed gets the role of the ring
  (8) in the superficial bed" and "In the superficial bed the innermost vessels are the laid
  chain". Is 9h run for bed 1 (the table of 3.2, step 7, gives it R_1)? With 720 bins and
  five samples per piece of 10 um a bin can lack a sample of the chain (a bin is 1.7 um wide
  at 0.2 mm): does a grown capillary then become role 8?
- E4 9a: a piece from a node to itself after equal nodes are joined. 9f: "the 1 um cell of
  its middle" for a piece that 9b or 9d cut: of the piece as it stands, or as grown.
  `ripple`: with component 0 or without a component.
- E5 `Bed.place_node` (-1 "where no vessel came to it"): are nodes without a piece dropped
  from `Bed`? `Bed.innermost` ("the first vessel along rays from the fovea"): what it holds
  and who reads it.
- E6 Test 21 holds "the factor of a lumen", which is no output of `grow_bed`. Test 22 pins
  numbers "measured once on the code that passed the reference test" (wave 3) and is a merge
  condition of wave 2.
- E7 Which places of the intermediate and of the deep bed are ports (5.1 says it of the
  superficial bed only)?

## F. What the beds read of an eye

- F1 fall_b and g_b of the layer model are needed alone (5.1: gap = 0.8 / sqrt(240 x ... x
  fall_1^2 x g_1); 0.12 x sqrt(fall_1^2 x g_1); fall_2^2 > 0.04; `rise_power`), and `Layers`
  gives only their product in `bed_length`. No public method; 1.1 says the pattern reads no
  private member.
- F2 The box that `drawn(plan, box, params)` and `BedFields(plan, drawn, box, params)` are
  given: the built box or the padded one. `near_fovea` is a rule on the built box.
- F3 `Drawn.row` for a point between two rows (-1, or the row of its segment);
  `BedFields.outside` and the barriers where the rules of the fovea do not apply;
  `set_collecting(points, feet, swirl)`: shapes, and the unit of the swirl.
- F4 3.4, rule 4: (a) "the nodes of veins and of arteries within 0.020 mm + 1.5 x (both
  radii) of the crossing point": nodes of the two vessels that cross, or of any vessel;
  (b) "each of the three nodes of Y nearest to it within 0.3 mm ... where both nodes are of
  the same kind of place": the three nearest and then the test, or the three nearest that
  pass it; (c) within a pass, the depths as the pass found them or as it leaves them.
- F5 3.2, step 3: the direction "out" of the inner edge of a deeper bed and of its barrier of
  the zone is not said (the nerve head, the zone of bed 1 and the sleeve have theirs).
- F6 "A polygon is read as a line ... the radius of the line in any direction is linear
  between the two neighbouring points": linear in the direction (an interpolation of radii)
  or along the chord.
- F7 The port has another rule than the prototype for where the rules of the fovea act (rho
  by the eye in place of 1.3 mm), against rule 1 of 9.0 ("ported as it runs").

## G. The bed of the nerve fibre layer that is carried

- G1 The name of a piece of a radial capillary, and of its join, is "the name that its
  generator gives (3.6)", and the rule that is carried gives none. `strand` and tests 50, 58
  need it.
- G2 `request.draining`: "likewise the draining places of the superficial bed on twigs":
  the first six rows of every venous twig, or the places that 5.1 left.
- G3 Item 5: the sideways move of a step (added to the place from which the march goes on,
  or to the point that is kept only), on which side for the two ways, the noise read where;
  `nfl_wave` with a component or without. Item 3: "d x 15 degrees".
- G4 Item 6: when one end is joined to the bed and the other is not, to which of feeding and
  draining is the other tied? The rule of "the two ends" reads as written for a capillary
  with no end joined.
- G5 Which candidates beyond the box are made (tiles, margin), so that the thinning is the
  same in every box.
- G6 The text of version 2 that follows has version 2's role numbers (11 the radial
  capillary, 12 the capillary between beds); the head of that text names sections, risks and
  questions only.

## H1. The wiring of a field

- H1 The second result of `superficial_places`, `intermediate_places`, `deep_places`
  (`dict[str, Any]`, "per pathway of the box, the places that are its own") has no
  structure. H1 and H2 are to be built side by side "once the signatures stand".
- H2 5.1, superficial, item 3: "a row stays when it lies at least gap from the last row
  that stayed": along the twig or straight. Item 6: "within 0.3 mm of the terminal":
  likewise.
- H3 Item 4: "beta the direction of the vessel at the node towards its root (the mean of
  its pieces there)": which vectors. "Its free steps are ceil((sleeve of the node + 0.012) /
  0.010) + 2": a place is not in a sleeve, so is "the sleeve of the node" 0, or the number
  below the threshold of 3.3?
- H4 Intermediate, item 3: a venous pathway whose kind becomes "D" or "SD" in a field has
  no beginning of a collecting venule in the plan. Where does its venule begin? "off the
  nerve head": beyond 1.0, 1.02 or 1.03 disc radii.
- H5 Deep, item 2: "whose radius rises in equal steps": the radii of the pieces. Item 3:
  "the place of item 5 above, or point(6) where there is none": none = no place, or no
  shifted hub. "(in a box that holds a collecting venule)": a rule per box.
- H6 `dead_branches(n, a, b, may_go, stays, ...)`: two arrays for what may go and what
  stays. Which part of the record is its own and which is H2's (the check on a smaller box
  needs the boxes, which it is not given).
- H7 `bare_terminal_ties`: may the nearest node be a node of a drawn vessel (a place on a
  vein)? Then an arterial terminal is tied straight to a vein.
- H8 Tests 31 (second half), 33 and 34 need the fixtures and `network` of H2, in the same
  wave; test 34 stands in H1's test file and in H2's list.

## H2. One field

- H9 3.2, step 13: (a) the length in space of a vessel "l": before or after the waviness;
  (b) the first node (the side of the swing, the run of t) of a grown piece that is steep
  and of a fixed vessel is not in the list; (c) "Bow (only vessels of bed labels 0 and 4)"
  and "A radial capillary ... takes swing and waviness, no bow".
- H10 5.2, item 1: "to that place of the intermediate bed, or to the terminal where there is
  none"; "from the hub, or from the terminal where the hub is none": none = no such place, or
  a place to which no vessel came.
- H11 1.3: the name of a vessel between beds by "the 1 um cells of its two ends in the order
  of the format": the cells before or after the waviness.
- H12 `check_field` "returns the least distance from the saved square to the edge of the
  fine part": to the ellipse of `fine_axes` or to the inset one; the distance of a point to
  an ellipse has no closed form.
- H13 `meta["pathways"][i]["kind"]`: as the plan drew it or as the field changed it.
  `meta["flow"]` of a network without flow.
- H14 Nodes that agree in (x, y, depth) to 1 nm: their order is not defined by the format;
  the same bytes are asked for.
- H15 `strand` "is the same in every field because the finished network is": a strand that
  leaves the saved square is named by its pieces in the halo too, where two fields may
  differ.
- H16 The time of the suite: four fixtures, tests 50 to 53 with seven more builds, a second
  eye, fresh processes.

## K. The solve

- K1 The grid of 20 um "over what is saved" (which points), the length of a segment of a
  tree (plane), the sign of the flow of a drawn piece of a vein, the factor `hemo.MMHG`.
- K2 Test 47 asks a balance to 1e-9 of the throughput; the measured largest imbalance is
  1.5e-9, and `hemo.solve` documents 4e-10 to 1e-7.

## I. The report, J. The simulation

- I1 Step (1) needs the networks of eyes 6004 to 6008 (C copies three eyes) and the
  converter of C5; step (5), "pictures of a superficial slab and of a deep bed", has no rule
  for how a picture is drawn; the seeds and the fields of step (2) are not named.
- J1 The option of the observer: its name, its form (a list of fields is no flat tuple of
  numbers), the names of the files, which component takes the two dictionaries, and that the
  shipped specification asks for no field (else its run and its outputs change).

## The plan

- P1 One place for the parameters: B13, D6.
- P2 Files per wave: H8. Dependencies inside a wave: G on F (the type `Drawn`), I on K, the
  substitution runs of wave 1 on C's runner and (for D) on a source that C writes in wave 2.
- P3 The sizes: the base's own modules are 3.8 to 4.4 times the prototype's lines for the
  same rules (`layers.py` 1,149 for 259; `tissue.py` 366 for 96) and their tests 1 to 2.5
  times the module; the plan counts 1.4 times and "as many lines of tests as of code".
- P4 The labels R1 to R6 of 8.1 and R1 to R3 of section 6 are two different things.
