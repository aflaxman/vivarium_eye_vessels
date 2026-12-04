# Version 3 of the capillary specification, read by a builder

Review of `design/v3/capillaries_spec_v3.md` as it stood on 3 December 2026 from 21:56 to
22:34 UTC (3,779 lines, md5 700ee0730affff89d3b136c343b90dda; the coordinator's note of
22:04 on section 4 was not yet worked into it), with `design/v3/port_map.md`. Base: branch
`wip/capillaries-base` at commit 6acab4b, nothing uncommitted when read. Prototype:
`round3/combined/proto`.

## 0. In brief

**Can the port be built from this text?** With the prototype open, as rule 1 of 9.0
foresees: yes, package by package, after the places below are mended. From the text alone:
the layer model, the plan of an eye, the fields, the removal of dead branches and the solve
can be written and would be right; the grower, the courses and the reference test cannot.
The text is close to the code nearly everywhere I held it against it (section 4 of this
review lists what agrees), so the list below is short for 3,800 lines; but eight of its
entries would give another network than the one that was measured, and the reference test
would find them only in wave 3.

**Would build the wrong thing** (each confirmed in the code, three with data):

1. A box is (x0, x1, y0, y1) in the package and (x0, y0, x1, y1) in every function of the
   prototype. The text and the port map do not say so (B1).
2. A tip fuses with the end of a live tip within 11 um in ANY direction; the text demands
   the cone of every node (B2).
3. The probes of a branch see the nodes that the round has just made; the text says a round
   reads the state it began with (B3).
4. "A node of a bed" in the rules for a bed above in reach, capillaries between beds, ties
   of bare terminals and joins of the nerve fibre bed is a node that growth made: no place.
   The text does not say it (E2).
5. The free steps (and with them the life) of a tip that leaves a place read the sleeve
   number of its node also where that number is no sleeve; `Drawn.sleeve` is specified as 0
   there (F1).
6. The side to which a course swings needs the first node of every vessel that is cut. The
   list has none for a piece of a grown bed, and one grown vessel in six is cut in two
   (H2a).
7. The twig: the head of the text and section 4, item 2, define it differently by one row
   per twig (3,623 rows in eye 6001); the code has the head's (D1).
8. Step 9h gives grown capillaries of the superficial bed the role of the ring where the
   zone is small (a chain of fewer than 180 nodes, which one eye in three of the package
   has): 28 and 19 pieces in the delivered networks of eyes 6006 and 6007. Test 44 and the
   reworded target D6 ("the pieces of role 8 are one closed chain") fail there, and the
   base's own `terminal_ring` says "not closed" for two of the eight measured eyes (E1).

A ninth entry gives no other network but a wrong number of a measurement: the base's
`removed_share` adds up every number of the record of the removal, which now holds a
reach, counts and a share (A7c).

**Tests that cannot hold as stated**: 5 (the three inner edges are not nested: 19 of the
first 20 eyes fail it), 44 (chain nodes 4.07 to 4.11 um from the outline in three of eight
eyes, by one reading of the distance or the other, where 4 um is the bound),
47 (balance to 1e-9 where 1.5e-9 was measured), R6 of 8.1 (`outline_mm` is the chain, the
prototype's `avascular_zone_outline_mm` is the declared outline of 59 points), 21 (the
factor of a lumen is no output), 22 and 30 (they need a later wave than the one they gate).

**The plan as a plan.** Waves 1, 2, 4 and 5 have no file in two packages. Wave 3 has one
(`tests/test_retina_wiring.py`), and `wiring.py` is given functions whose arguments are
types of `fields.py`, which it may not import. The parameter dictionary has no one place
that every module can reach: it is to live in `fields.py`, and `beds.py` and `wiring.py`,
which may not import `fields.py`, need its defaults (`eye_plan(params=None)`). The merge
condition of wave 1 names a test and a substitution run that need waves 2 and 3. A
converter of the prototype's files into the format, which C, K and I all need, has no
owner; neither have the measuring functions for the 18 rows of 7.2.

**The exchange format.** `interchange.load` and `validate` of the base refuse the
delivered files at the description (no `format_version`, eight keys missing; the tables
lack four columns and stand in another order). Turned into the tables of the format by a
converter that holds no rule of the pattern, with the twelve roles of 1.3 in the place of
the base's thirteen, the network of eye 6001 is **accepted**: 147,930 nodes, 155,275
pieces, every rule kept (`checks/r04_validate.py`). The base's thirteen roles cannot hold
it (an arteriole or venule inside a bed has no role there), so the amendment of 1.3 is
needed and sufficient.

**Existing outputs.** Nothing in the plan touches the engine, the node table, `network`,
`dataset` or the validation of fundus drawings. Work package A changes what the base's
layer model returns for `bed_length`, `bed_present(2)`, `bed_depth(2)`, `traits` and
`describe()` (declared, and marked provisional on the base). Work package J edits the
shipped specification and does not say that it asks for no field: that has to be said.

## 1. How this was done

1. The text once, in full, without the prototype's code (21:56 to 22:14). `port_map.md` and
   the authors' log are text of the plan and were read with it.
2. Every name of the base that the text uses, against the base's code: `retina/tissue.py`,
   `hemo.py`, `layers.py`, `interchange.py`, `retina/__init__.py` in full; the named entries
   of `plexus.py`, `network.py`, `geometry.py`; of `vnv/capillary_anatomy.py` the names,
   `Target`, and every function that reads a role or the description.
3. The list of guesses, written down before the prototype was opened:
   `first_pass_guesses.md` (22:14 to 22:16).
4. The prototype (from 22:16): `sprout.py`, `bedgrow.py`, `field.py`, `plan.py`, `wire.py`,
   `hashing.py`, `tissue.py`, `grow.py` in full, of `assemble.py` and `beds.py` what the text
   describes; the measurers' `flow_solve.py`.
5. Sixteen checks (`checks/r01` to `r16`), each one process at nice 15 and under half a
   minute; two of them build one small field of the prototype (0.5 mm, 5 to 7 s) and one
   the field of 3 mm of four eyes, one after the other (about 15 s each).

Labels below are those of `first_pass_guesses.md`; "found with the code" marks what the
first pass could not see. For every entry: what the code has, and the text that should
stand. Severity in brackets: **wrong** (would build the wrong thing), **cannot** (cannot be
built as written), **ambiguous**, **missing**, **minor**.

## 2. Work package by work package

### A. The base amended

*Could I write it?* `tissue.py`, `layers.py`, `interchange.py`: yes; the amendments are
stated and the base's code is clear. `vnv/capillary_anatomy.py`: no. Every name of the base
that 1.1 lists exists with the signature given (section 4).

**A9 [cannot] Test 5 asks for a nesting that the rule does not give.** "read as lines,
`inner_edge(32, 0.042)` lies outside `inner_edge(2, 0.040)` and that outside `inner_edge(0,
0.032)` in 720 directions of 20 eyes". The rule of 2.4, item 3, written out on the base's
`Layers` (`checks/r05_inner_edge.py`, eyes that are not grown): in 19 of the first 20 eyes
the line of 2 um lies inside the declared outline in some direction (up to 17.7 um; 89 of
100 eyes), and in 1 of 20 the line of 32 um lies inside that of 2 um (13 of 100, up to 37
um). The wobble is read at the place of each line, the lines have 50 to 70 points with
other directions, and they are read by interpolation. The pattern knows it: the barrier
`zone_keep_deep` exists "after an eye in which a ragged edge lay 11 um inside the outline".
Text for test 5: *"`inner_edge`: the number of its points is the rule's (2.4, item 3b); at
every point the inner retina has the local thickness of item 3c to 1e-6 mm wherever the cap
does not act; the smooth lines are nested, `zone_radius(theta, 0) <= zone_radius(theta, 2)
<= zone_radius(theta, 32)`, in 720 directions of 20 eyes wherever none is NaN. The three
polygons themselves are not nested and no test asks it."* (That test holds on the base:
in the eyes of the seeds 0 to 99 the smooth line of 2 um lies at least 4.5 um outside the
smooth contour and that of 32 um at least 67 um outside that of 2 um, and none is NaN;
`checks/r16_smooth_lines.py`.) And in 2.4, item 3, after "Three
polygons are made per eye": *"They are not nested: each has its wobble read at its own
place and is sampled at its own directions, and read as lines the edge of the intermediate
bed lies inside the declared outline somewhere in nine eyes of ten, by up to 18 um. What
keeps the deeper beds out of the zone is their barrier of the zone (3.2, step 3), not the
order of the lines."*

**A7 [missing] The measuring functions.** (a) `first_beds` follows the roles "feeding
arteriole" and "diving arteriole", `deep_bed_inflow` counts what "diving arterioles" bring,
`collecting_venules` counts under `labelled` the nodes at which the role "collecting venule"
meets the deep bed. None of the three roles is in the table of 1.3; a collecting venule now
lies in the deep bed itself, so `labelled` would count every node of its chain. (b) Test 63
wants the 18 rows of 7.2 in `TARGETS`; a `Target` names its measuring functions and the
base's test demands that each exists (`tests/test_vnv_capillary_anatomy.py`, line 591). By
the names and docstrings of its public functions the base has none for A10 (it leaves
loops under 100 um2 out), B4, E7, E8, H6 to H9, L1 to L3 and M1 to M3; they were measured
by the measurers' own code. Test 43 ("by the measuring functions of `capillary_anatomy`")
and work package I need them. A's 250 lines cannot hold them. Text, as a package of its
own in wave 2: *"**A2. The measuring functions of the pattern.** Files:
`vnv/capillary_anatomy.py`, `tests/test_vnv_capillary_anatomy.py` (A touches both in wave
1 and is merged before). Ported from the code of the second measurement
(`round3/judging/anatomy_b/code`), each with a test on a synthetic network on which the
answer is known: one function per row of 7.2 that is measured on a graph (A8 to A10, B4,
D7, E7, E8, H6 to H9, L1 to L3, M1 to M3); N1 is no target of a network and is not in
`TARGETS`. Three functions of the base are defined anew, because the roles that
they read are gone: `first_beds` (E2): an arterial pathway is superficial when a piece of
bed 1 that is not drawn stands on its terminal or on a node of its twig, else intermediate
when its arteriole between beds (role 4) ends on a node of bed 2, else deep when it ends on
a node of bed 3; `deep_bed_inflow` (E3): an inlet of the deep bed is a piece of the bed
label 4 one of whose ends is a node of a piece of bed 3; it comes from the intermediate
bed when a piece of bed 2 stands on its other end; the shares by count and, where flow is
solved, by flow; `collecting_venules`: `labelled` is the number of nodes of the field at
which a piece of role 6 and a piece of role 5 meet. `bare_tips` (E1) takes a reach of 0:
a terminal is bare when no piece that is not drawn stands on its node. Size: about 900
lines and as many of tests; 5 days."* (The three definitions are my proposal from the roles
of 1.3; they have to be held against the measurers' code, which I did not read for them.)

**A7c, A8 [wrong] `removed_share` and the keys of the description.** The base's
`removed_share` (target H3) sums every number that `meta["removed"]` holds, "however it is
arranged". The record of 3.2, step 11, holds the reach, counts and a share: the sum is
nonsense. `meta["flow"]` and `meta["removed"]` are described in words; only `note` has a
name. The base already reads `meta["flow"]["cell_free_layer_um"]` and `["roots_below"]`.
Tests 47 and 54 cannot be written without names. Text for 1.3, under **Description**:

*"`removed` (3.2, step 11; lengths in the plane, at the places of growth):
`reach_mm`; `strands` (taken out) and `widest_branch_mm`; `length_mm` and `length_by_bed_mm`
(five numbers, bed labels 0 to 4), of the built box; `ring_pieces`; `left_built`: `strands`,
`length_mm`; `saved_length_mm` and `saved_share` (the length taken out of what is saved, and
that over the length not drawn there); `left_saved`: `pieces`, `length_mm`, `by_bed_mm`,
`places` (a list of [x, y, width of the branch in mm]); `smaller_box`: `shrink_mm`, `pieces`,
`length_mm` (what the rule decides otherwise on a box so much smaller); `bare_terminals`:
`terminals`, `tied`, `left` (a list of [x, y, vessel type]). `capillary_anatomy.removed_share`
returns `saved_share`, and target H3 reads `left_saved["pieces"]` beside it.*

*`flow` (5.4): `solved` (true or false) and `note`, always; with a solve also
`blood_flow_mm3_s`, `haematocrit` ([0.42, 0.36]), `artery_pressure_mmhg`,
`vein_pressure_mmhg`, `cell_free_layer_um`, `roots` (a list of dicts: `node`, `vessel`, `x`,
`y`, `inflow_mm3_s` (None on a vein), `tree_mmhg`, `solved_mmhg`), `roots_below` (the share
of arterial roots whose tree pressure lies below the solved one), `veins_giving` (the share
of venous roots that give blood), `largest_imbalance` (the largest sum of the flows at a
node that is no root, over the throughput; test 47) and `unsolved`: `parts`, `pieces`,
`length_mm`.*

*`parameters`: `layers` (`Layers.describe()`) and `fields` (the second dictionary in force,
tuples as lists)."*

**A3 [missing] A normal number of a name.** 3.1, 9f: "z the normal number of
`rehash`(name of the strand)". The code has `normal(mix(name))`, the conversion that
`hash_normal` applies to its hash (`bedgrow.py`, line 273). `tissue` offers no public
function for it. Text for 1.1 and 6.1: *"`def normal_of(names: np.ndarray) -> np.ndarray`
(new): the normal number of unsigned 64-bit names as `hash_normal` makes it of a hash, the
normal quantile of (name >> 11) / 2^53 held within [2^-53, 1 - 2^-53]. The number of a
strand in 3.1, step 9f, is `normal_of(rehash(name))`."*

**F1 [missing] fall and fill-in of a bed, alone.** 5.1 needs fall_1^2 x g_1 (the gap of
item 3, the veins of item 5) and fall_2^2 > 0.04, where g is the share before the power.
`Layers` gives only the product in `bed_length`; 1.1 says that the pattern reads no private
member. The prototype computed both from its own parameters (`svp_density`, `icp_density`).
Text for 1.1, among the new methods: *"`def fall(self, bed, x, y) -> np.ndarray` and `def
filled(self, bed, x, y) -> np.ndarray` (new, beds 1 to 3): fall_b and g_b of 2.2, the
second before the power; `bed_length` is their product with the plateau, the traits and
the power."* And "Seven small public methods" in the place of "Five".

**A1, A2, A4, A5, A6 [minor].** Text: (A1) in 1.1, `tissue.py` (2): *"`hash_u64` then
refuses a stream that is no value of `STREAMS` (today: a number above the last)."* (A2)
*"The key is an `np.uint64` or an array of the type uint64, which is broadcast with the
keys; any other array raises `TypeError`."* (A4) in 2.4, item 3a: *"in the 72 directions
`numpy.linspace(0, 2 pi, 73)[:-1]`; `round` is Python's (a half goes to the even number)"*;
in 1.1: *"`blend` and `depth_noise` take the beds 1 to 3 and raise `ValueError` for bed
0."* (A5) strike row 17 from the table of 2.3 and write under it "index 17 is free". (A6)
in 1.3: *"`PATHWAY_ROLES` = (1, 2, 3, 4, 5, 6): the roles whose pieces may have a pathway."*
(A7e) J1: *"J1 leaves `TARGETS`: it is test 50."* (A7f) a column "kind" (measured,
unsourced, required) in the table of 7.2.

### B. The grower

*Could I write it?* `seeds`, `lattice_places`, `resolve_crossings`, `split_junctions`,
`chains`, `faces`, `regress`: yes; the code has what the text says, to the order of the
passes. `grow`: a grower, yes; this grower, no. Three sentences are wrong against the code
(B1 to B3), two inputs and the output have no definition (B3a, B4, B6).

**B1 [wrong, found with the code] The box.** `tissue.Box` and 1.1: (x0, x1, y0, y1). The
prototype: (x0, y0, x1, y1) in `Occupancy`, `matern_seeds`, `lattice_sites`, `LatticeField`,
`candidates`, `field.build`, `prune_dead`, `save_layers` (`sprout.py`, lines 78 to 79 and
106 to 107; `field.py`, line 99). A line ported as it stands (`box[2] / pitch`) reads y0 for
x1, and every adapter of the substitution runs has to turn the box. Text for 9.1, a row of
the table: *"a box | `tissue.Box`: (x0, x1, y0, y1) | **another order**: the prototype has
(x0, y0, x1, y1) in every function that takes a box."*

**B2 [wrong] 7.1, the cone.** Code (`sprout.py`, line 333): for the end of a live tip that
is at least one step old the test is (lower rank or opposed) and (in the cone or within
`tip_reach`); for every other node it is the cone. So the cone is waived for a live end
within 11 um. Text for the first and the last bullet of 7.1: *"- |c - p| <= `reach`;"* ...
*"- if c is the end of another tip that is alive and at least one step old: this tip has
the lower rank of the two or the two headings are opposed (h . h' < -0.5), and c lies in
the cone in front, (c - p) . h >= cos(`cone_deg`) |c - p|, or within `tip_reach` = 11 um
in any direction; - if c is any other node: c lies in the cone in front."* ("Without the
cone", in 7.4 and step 8, then leaves rank and opposition as the only test of a live end.)

**B3 [wrong, found with the code] 7.6 reads the nodes of its own round.** The occupancy is
written at the end of the steps (`sprout.py`, line 575), before the inner edge and the
branches; the probes of a branch (line 632) read it. The head of step 7 ("a node made in a
round is seen from the next") and 6.3, item 1 ("a later part reads of an earlier one only
which tips have ended") say otherwise. Text for the head of step 7: *"What the filopodia
find, the turn and the step of every tip are functions of the state that the round began
with. The new nodes of the round are then entered into the occupancy as one batch, and the
inner edge (7.5) and the branches (7.6) follow: the probes of a branch see the nodes that
this round made, of every tip."* For 6.3, item 1: *"... and a later part reads of an
earlier one which tips have ended and, in 7.6, the nodes that the round made."* In 7.6:
*"nodes of the tip's own course are the nodes that the tip itself made; the node at which
it was born is not one of them."*

**B3a [missing] `side_room`.** In the signature of `grow` twice, explained nowhere. Code:
`side_room=lambda x, y: room / drive(x, y)` (`bedgrow.py`, line 204), held to `room_least`
and `room_most` inside `grow`; with None the prototype used two fixed distances
(`branch_room`), which A.3 does not carry. Text for 1.1 and 9.2, B: *"`side_room: Field`
(required): the distance in mm over which the side of a tip has to be free for a branch,
`room` / D(p) of 7.6, before it is held to `room_least` and `room_most`, which `grow` does.
`grow` has no other knowledge of the length asked for."* Test 14 then gives a constant.

**B6 [missing] The border.** Code: the occupancy covers the box and a pad of nine cells
(`room_most` + `cell`, in cells, plus one) in which nothing is ever written; the cell of a
node outside the box is the nearest cell of the border (`Occupancy.index` clips); a tip
that leaves the box goes on; the lattice of 20 um is laid over the padded box and one cell
more and a place beyond it reads the cell of the border; the second wave takes the pad for
empty. Text for 3.1, after the occupancy: *"The occupancy covers the padded box. A node
beyond it is entered in the nearest cell of its border, and a tip there goes on like any
other; L and the axis read beyond the lattice are those of its nearest cell. What this does
is inside the halo: it is no rule of the tissue, and the reference test does not see it."*

**B4 [missing] What `grow` returns.** A `dict[str, np.ndarray]` with three arrays called
"tip", a count that is no array, and "how it ended" without codes. Text for 9.2, B: *"The
result: per node `x`, `y`, `node_tip` (-1 for a fixed node), `node_step`, `node_round`;
per piece, in the order of creation, `a`, `b`, `piece_tip` (-1 for a fixed vessel),
`piece_arm`; per tip `tip_name`, `tip_parent`, `tip_born` (the node), `tip_rank`, `tip_end`
(0 alive, 1 fused, 2 ended, 3 unfused, 4 left the plane, 5 joined the bed above);
`dive_node`, `dive_hx`, `dive_hy`; `rise_node`; `far_places` (an array of one number)."*

**B5, B1a, E2a [ambiguous].** Text: (B5) strike `place` from `tips`: the place of birth of
a tip is the place of its `node`. (B1a) in 9.2, B and E: *"`seeds` returns every candidate
that the clash leaves, those of the cells one beyond the box among them; the last filter of
step 2 (barrier, length asked, 16 um from a place) is `grow_bed`'s."* (E2a) in step 6:
*"The fixed nodes are the first batch, each, a seed too, with the rank hash(B, place, its 1
um cell); the rank of a seed by its draw 3 decides the clash of step 2 only."* (`grow`
computes it itself in the prototype; `fixed["rank"]` as an input is fine.)

**B7 to B12 [minor]: the text holds; half a sentence each.** The code has: (B7a) own nodes
with a step number above age - 6; (B7b) exactly the three thresholds as written (younger
than 3; at most 3; at most 3); (B7d) the end of a live tip of age 0 is a node like any
other; (B7e) "without the cone" keeps the second try behind a barred middle; (B8a) at a
seam a tip never counts as having left the plane; (B8b) a tip that has used its free steps
in what is barred is "ended"; (B8c) a tip with arm steps acts like any other; (B9) the
second wave is made before the round t = 13 (counted from 0), and the even cells are even
in absolute cell numbers; (B10) "asks again two steps later": its due count is raised by
2; (B11) "its first partner" is the first piece that truly crosses it; the cut piece keeps
its first node and its place in the list, the second halves follow at the end, those of
the first pieces of all pairs and then those of the second; `split_junctions` likewise;
(B12) the candidate at a junction is the least among the strands that may go. Text: add
"(counted from 0)" to "before round 13" and to "rounds 0 to 13", and the sentence of B11 to
step 9b. (B13) see P1. (B14) test 17: *"a piece that three others cross has its three
nodes after two passes when the crossing that is made first lies between the other two,
and after three when it does not (a piece is cut once in a pass)."*

### C. The reference harness

*Could I write it?* The comparison R2 to R5: yes. R6: not as stated. The sources: not
before D's two methods have a signature. The stage records and the substitution runs: not
from "the ten core files".

**C-R6 [cannot, found with the code] `outline_mm` is not the prototype's outline.** 8.1, R6:
"`avascular_zone.outline_mm` is the prototype's `avascular_zone_outline_mm` to 1e-9 mm". By
1.3 `outline_mm` is the polygon through the nodes of the chain with their waviness (211
nodes by rule in eye 6001). The prototype's `avascular_zone_outline_mm` is the declared
outline: 59 points (`checks/r02_delivered.py`; `assemble.py`, `make`). Text: *"the points
of the declared outline (`BedFields.outline`) are the prototype's
`avascular_zone_outline_mm`, point for point, to 1e-9 mm; `outline_mm` has no counterpart
in the reference and is held by test 44."*

**C2 [missing] The two methods that the reference overrides.** Code (`plan.py`): one
number per tissue site from a generator for arterial and one for venous kinds; for the
beginning a direction in 0 to 2 pi and a share in 0.25 to 1 per site; a terminal without a
site reads at its row number modulo the number of sites. Fed back as h_1 and h_2 of "0.25 +
0.75 h_1" the share does not return to the bit. Text for 9.2, D: *"`_kind_draw(self,
vtype: np.ndarray, site: np.ndarray, row: np.ndarray) -> np.ndarray`: one number in [0, 1)
per terminal (the package: hash(E, pathway_kind, vessel type, site)). `_begin_draws(self,
vtype, site, row) -> tuple[np.ndarray, np.ndarray]`: per terminal the share of
`collecting_from_terminal` in [0.25, 1) and the direction in radians (the package: 0.25 +
0.75 hash(E, collecting_begin, vessel type, site, 1) and 2 pi hash(..., 2)); the beginning
lies `collecting_from_terminal` x share x 0.7 from the terminal. `row` is given so that a
reference can read by row."*

**C4, C5 [missing] What C has to copy, and the converter.** The ten core files do not run
alone: `plan.py` imports `grow.py` (the cache of eyes), `assemble.py` the kit's
`interchange.py`, `wire.py` `networkx` (installed here, no requirement of the package).
`compare` "on the reference network against itself", the solve of K "on the prototype's
saved networks" and step (1) of the report need the prototype's files as tables of the
format; `checks/r04_validate.py` is such a converter in 120 lines (rows and segments found
again from the cached node table by place, radius and type: 10,966 of 10,966 drawn pieces
of eye 6001). Text for 9.2, C: *"It copies the ten core files, `grow.py` and the kit's
`interchange.py`; the records are made where `networkx` is installed. It provides
`as_format(prefix: Path, state, nodes) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]`:
a delivered network as nodes, segments and description of format version 1 (roles by 1.3;
`tree_node` and `tree_segment` from the cached node table; `link` as `strand`, `unit` as
`pathway`; the order of the format; no layer grid), which `compare`, the test of K and the
report of I read. It copies the networks of eyes 6001 to 6008, the 6 mm field, the three
flow files and `report.json` of the second measurement."*

**C1 [ambiguous] Which eye R2 to R6 are built from.** Text: *"R2 to R6 are built from the
cached eye, its growth state and its node table as the file holds them, so that they hold
on a processor whose node table differs in its last digits; R1 is reported beside them."*

**C3 [ambiguous] The places at which the three draws are read.** The reference replaces
`artery_on_top` and `course_draws` by a sine of the place, so the floating-point place
that the caller hands over is part of the interface, and the text does not give it. The
code has: the vessel on top at the crossing point as it is computed, unrounded
(`field.py`, line 151); the four numbers of a course at the middle of the two ends as
grown, before the waviness, 0.5 x (x_a + x_b) and 0.5 x (y_a + y_b) (`assemble.py`,
`courses`). Text for 9.2, D: *"`artery_on_top(x, y)` is called with the crossing point of
3.4, rule 3, as it is computed, not rounded; `course_draws(x, y)` with the middle of the
two ends of the vessel as grown, 0.5 x (x_a + x_b) and 0.5 x (y_a + y_b), before the
waviness; `warp(x, y)` with the place to which the waviness is added (a node as grown; a
point between two nodes after bow and swing). The package rounds these places to cells
inside the three methods, not before the call."*

**C6 [minor].** Text for 9.2, H2: *"The build object has one attribute per stage of 8.1
(`drawn`, `plan`, `fields`, `beds[1..3]`, `between`, `nerve_fibre`, `removed`, `ties`,
`courses`), each None until its step has run; they are what the stage records are held
against."* C7: the grids share their points (the corner -2.9 is a whole multiple of 0.02 to
3e-13); say "to 1e-9 mm". "How exact the port can be" names `tissue.waves` as the one place
where the arithmetic differs. There is a second: the length asked. `Layers.bed_length`
multiplies traits, plateau, fall and fill-in in another order than the prototype, and has
the fall of the intermediate bed as exp(-x) where the prototype has the root of exp(-2x).
A length decides thresholds only (candidates, gaps, the distance of the second wave), so
the same sentence covers it; say so.

### D. The plan of an eye

*Could I write it?* Yes; the rule that is carried is complete, and the code has it (the
hand-over of flow, the kinds, the rule of cover, the twelve rounds), once D1 is mended.

**D1 [wrong] The twig.** Head: "from a terminal upward as long as the parent has one child
and is not a root". Section 4, item 2: "the terminal and, upward, every row whose parent
has one child and is no root". Under a fork F with the chain c1, c2, terminal c3 the first
gives {c3, c2, c1}, the second {c3, c2}. Code (`plan.py`): the first. Counted
(`checks/r01_plan_names.py`): 33,459 against 29,836 rows on twigs in eye 6001. Text for
item 2: *"its twig is the terminal and, upward, every row that has one child and is no
root, up to the first row that has two children or is a root, which is not part of it. The
topmost row of a twig is the last of these: the row just below the fork."*

**D2, D3, D5 [ambiguous]; the code has:** nearest by the length of the way in the plane, in
mm; all pairs at once on the places that the round began with; a beginning for every
terminal, the terminal itself where the kind holds no D. Text: item 4, *"nearest by the
length of the way along the tree in the plane"*; item 6, *"twelve times, all at once on
the places that the round began with: every two such points ... (two at one place count as
1e-6 mm apart)"*, and at its end: *"`begin_x`, `begin_y` of a pathway without D are its
terminal; a field that makes it drain the deep bed (5.1) begins its collecting venule
there."* `children` is the number of children; `pathways` stands in the order of the rows
of its terminals.

**D4 [missing] The interface of section 4 against the rule that is coming.** The note of
22:04 puts the drawn table of the design "dissolve" into section 4 (the judge's text:
`macula/judge/judge_answer.md`, section 11). Held against it, the interface as written
is too narrow in four places: (1) a stem ends inside a segment and thins along it, so its
rows are rows that the rule made, and the format, the kind and the name of a pathway need
the segment of the node table on which such a row lies: `table` has no column for it;
(2) role 1 is fixed in the text to the twig of the rule that is carried, and a stem is
role 1 by another rule: `table` has no column for the role; (3) "the flows of the arterial
rows add up at every fork" is false of a stem, which gives blood away along its course;
(4) test 42 asks the pieces of roles 0 and 1 to have "its radii" (the node table's). And
`DrawnRule` has no contract (D4 of the first pass). Text for item 1 of the interface: *"...
`node` (the row of the node table that the row is; -1 for a row that a rule made),
`segment` (the row of the node table on whose segment the row lies; `node` for a kept
row), `role` (0 or 1), ... A rule may leave rows out, add rows on segments of the node
table and give them a radius of its own, never wider than the row whose segment they lie
on. `tree_segment` of a piece is the `segment` of its row, `tree_node` its `node`."* For
"What a rule has to keep": *"the flow of a row is never above the sum of what its children
carry and what leaves the tree at it or along its segment; the arterial roots carry the
blood flow of the eye."* For `DrawnRule`: *"it is given the node table (all its columns)
and the layers and returns the columns x, y, parent (a row of what it returns), radius,
vtype, site, node, segment, role, flow (in the unit of the node table); `eye_plan` adds
children, twig and the flow in mm3/s."* Test 42: *"with the radii of the drawn table"*.

**D8 [cannot] Test 30 and the substitution run of D gate wave 1** and need `network` (wave
3) and `ReferencePlan` (C's part of wave 2: "D and G for the other two sources (wave 2)").
Text for the table of waves: wave 1 "tests 1 to 20, 24, 28, 29, 62, 63; the substitution
run of B"; wave 2 "tests 21, 23, 25, 26, 35 to 40; the substitution runs of D and E"; wave
3 "the reference test on three eyes; tests 22, 27, 30 to 34, 41 to 46 and 48 to 61" (22:
see E6).

D7 (a terminal without a site): none in eyes 6001 to 6003, no name shared; the rule is not
exercised there.

### E. One bed from fields

*Could I write it?* Yes, with B. The order of step 9 and every formula of 9e to 9g are the
code's.

**E1 [wrong] Step 9h in the superficial bed.** Text: "An innermost capillary of the bed
gets the role of the ring (8) in the superficial bed" and "In the superficial bed the
innermost vessels are the laid chain". Code: 9h runs for bed 1 with R_1 and gives the role
of the ring to a grown capillary that is the first vessel of a bin. The chain has n nodes
at equal angles and four samples per piece; with fewer than 180 nodes (a declared outline
of under 1.8 mm round) a bin of half a degree can lack a sample of the chain, and then a
grown capillary within 80 um is first. Counted (`checks/r03_ring.py`, `r06_ring_strays.py`):
in the delivered networks of eyes 6006 and 6007 (169 nodes each; declared outline 0.245
and 0.236 mm in the mean) 28 and 19 pieces of the role of the ring lie off the chain, up to
80 and 85 um outside the outline; the pieces of that role are 25 and 20 parts with 51 and
39 open ends. None in the six other eyes (196 to 261 nodes), none in the three reference
eyes. With the traits that the package gives an eye (the rule of 2.4, item 3, on the
base's `Layers`; `checks/r12_small_zones.py`) the chain has fewer than 180 nodes in 97 of
the eyes of the seeds 0 to 299: one eye in three, and fewer than 150 in 32. The second
measurement's "one closed chain in sixteen of sixteen" is by vessels that touch the zone,
not by role; the base's `terminal_ring` (D6) reads the role and says "not closed" for
these two. The prototype run with one line added to a copy of `bedgrow.py`
(`checks/r15_ring_relabel.py`) says what 9h does in bed 1: in eyes 6001, 6002 and 6003 it
marks 211, 261 and 234 pieces, all of them fixed capillaries of the chain, and gives no
grown piece the role; in eye 6006 it marks 196, of which 27 are grown capillaries (28 in
the file: one is cut by its course). What 9h leaves behind in bed 1 besides the role has
no reader: the flag of the nodes on the edge is read of the lower bed only (`field.py`,
`bridges`), the share of the waviness of bed 1 comes from the field, and the polygon of
the innermost samples goes into the prototype's description alone (`assemble.py`, line
320). The chain has more pieces in the files than nodes by rule (240 against 211 in eye
6001) because the courses cut its longer pieces and a crossing cuts one now and then
(`checks/r14_ring_extra_nodes.py`); in the three reference eyes every piece of the role is
a fixed capillary of the chain or a part of one, since the code gives the role in two
places only, the laid chain and 9h. Text, if
the pattern is to keep what D6 and test 44 say: *"9h is not run in the superficial bed.
Its innermost vessels are the fixed capillaries of the chain, which have role 8 from their
place, and no grown capillary takes that role; the nodes on its edge are the nodes of the
chain. (The prototype runs 9h there too. Where the chain has fewer than 180 nodes a bin
can lack a sample of it, and the first grown capillary within 80 um takes the role of the
ring: 28 and 19 pieces in two of the eight eyes that were measured. Only the label
changes: no place, no lumen, and no piece of the three reference eyes, in which 9h marks
the pieces of the chain and nothing else. It is one of the places where the port departs
from the code, 9.0.)"* If it is ported as it
runs instead, D6 and test 44 have to read "the fixed capillaries of the chain", not "the
pieces of role 8".

**E2 [wrong, found with the code] Which nodes are "nodes of a bed".** What a bed hands on
for the rules that look for "a node of the bed" is its grown nodes without its places
(`bedgrow.py`, lines 341 to 350: `mesh[:n_sp] = False`). So a bed above is "in reach" by a
grown node only; a capillary between beds, an inlet, the tie of a bare terminal and the
join of a radial capillary start or end on grown nodes only, never on a place: a node of a
drawn vessel, a laid node of the chain of the ring, a node of a collecting venule, a hub
or an arrival. (A node that a crossing made on a fixed vessel is a grown node: in the
delivered network of eye 6003 a capillary between beds stands on such a node of the ring.)
The text says "a node of a bed" everywhere. Text for 3.0, after (c): *"'A node of a bed',
in (c), in 5.2, items 2 to 4, and in 3.6, is a node on which a piece of the bed stands and
that is no place (`Bed.of_place` false): one that a tip, a crossing (3.1, step 9b) or the
splitting of a junction (9d) made, also where it lies on a fixed vessel. The way and the
lean of 3.1, step 9j, are handed on for these nodes."* And for `NerveFibreRequest.nodes`: *"the nodes of the
superficial bed that are no places"*.

**E1a, E4, E5, E7 [ambiguous or minor]; the code has:** `lumen` in mm; a piece from a node
to itself goes in 9a; the name of a piece is by its middle as it stands after step d; the
ripple has component 0; a node without a piece is not handed on; no place of the
intermediate or the deep bed is a port; `Bed.innermost` was written into the prototype's
description (`avascular_zone_innermost_mm`) and has no reader in the port. Text: *"`lumen:
float` (mm)"*; in 5.1 after "Every place of items 4 to 8 is a port": *"No place of the
intermediate or of the deep bed is one."*; strike `Bed.innermost`.

**E6 [cannot] Tests 21 and 22.** 21 holds "the factor of a lumen", which `Bed` does not
have: add `Bed.factor: np.ndarray  # (m,) what the piece gathers, 1 to 1.75` (the code has
it as `max(wide_v, wide_a)`). 22 pins numbers "measured once on the code that passed the
reference test" and gates wave 2: move it to wave 3.

### F. What the beds read of an eye

*Could I write it?* Yes. Sleeves, barriers, the lowered sheet, the axis with its five
parts, the two levels of the intermediate bed and the lowering at crossings are the code's,
formula for formula.

**F1b [wrong, found with the code] The sleeve number of a node that has no sleeve.** 5.1,
item 4: "Its free steps are ceil((sleeve of the node + 0.012) / 0.010) + 2". Code
(`field.py`, line 599): the number (r + c) a b f of 3.3 itself, also where it is at most r
+ 2 um and counts as no sleeve (0 on a vein). `Drawn.sleeve` is specified "0 without one".
With 0 a place has 4 free steps where the code gives 5 once that number passes 8 um, and
the life of a tip adds its free steps (step 6), so the tip leaves the plane a round
earlier. Text for 9.2, F: *"`sleeve` (per node, mm): the number (r + c) a b f of 3.3 on an
artery, whether or not it counts, 0 on a vein; `has_sleeve` (per node): it exceeds r + 2
um."* For 5.1, item 4: *"(the sleeve number of the node by 3.3, which at a place is at
most r + 2 um)"*.

**F2, F3, F4, F5, F6 [ambiguous]; the code has:** `drawn` and `BedFields` are given the
built box (the padded box is made of it); the code keeps the row of every piece and no row
for a point between (say: `row` is -1 for a point between, `segment` names the row of a
piece); near a crossing with the vein on top ALL nodes of veins and of arteries within the
distance change roles, not those of the two vessels alone; the three nearest nodes of Y are taken
first and the test of "the same kind of place" follows; the direction out of an inner edge
and of the zone for a deeper bed is away from the fovea; a polygon is read by
interpolating its radii over the direction. Found with the code: the nodes of the box are
the rows that are an end of a segment of the box, and the points between run from the row
towards its parent. Text for 3.4, rule 1: *"The nodes of the box are the rows that are an
end of such a segment, in the order of their numbers, then the points between, segment
after segment in the order of the rows and on a segment from its row towards the parent."*
Rule 4: *"every node of a vein or of an artery within ..."*, *"for a node of X and each of
the three nodes of Y nearest to it within 0.3 mm, as far as both are of the same kind of
place"*. 3.2, step 3, inner edge and zone for a deeper bed: *"out: away from the fovea"*.
2.4: *"linear in the direction between the two neighbouring points"*. 9.2, F: *"`box`: the
built box"*; `set_collecting(points (k, 2), feet (k, 2), swirl (k,) in radians)`.

### G. The bed of the nerve fibre layer that is carried

*Could I write it?* A bed with the same statistics, yes. The request has to be exact first.

**G1 [missing] Names.** "A piece of a radial capillary: the name that its generator gives
(3.6)"; the rule gives none, and `strand` (tests 50, 58) follows from names. Text for item
4 of the rule: *"The piece m of the capillary of the candidate (i, j, k), counted from its
end away from the disc, has the name `hash_u64`(E, nfl_capillary, i, j, k, 10 + m); the
join or tie at its end e (0: away from the disc; 1: towards it) the name (..., 4 + e)."*

**G2 to G5 [ambiguous]; the code has:** `draining` = the rows of venous twigs that items 1
to 3 of 5.1 leave, in a sleeve or not; `feeding` = the first six rows of each arterial
twig that lie in the box; the fibre direction points TOWARDS the disc; a step adds, to the
place from which the march goes on, 1.6 um x the noise at that place to the left of that
direction, the same side on both ways; the points run from the end away from the disc to
the end towards it (end 0, end 1); a side ends when its steps reach half the length (k x
0.012 > length / 2), not by distance; the feeding end is chosen by the rule of "the two
ends" whether or not an end is joined, and an end that is not joined is tied as what that
rule makes it; candidates are made in the padded box only. Text: these sentences, in items
3, 5 and 6 and in the request.

**G6 [minor].** Before the text of version 2: *"Its role numbers are version 2's: 11 the
radial capillary (10 here), 12 the capillary between beds (11 here)."*

### H1. The wiring of a field

*Could I write it?* The places: yes, the eight items of the superficial bed and the rules
of the two deeper beds are the code's, to the numbers of the hashes. `dead_branches`: yes;
the description of the blocks, the branches and the islands is exact, and the simple graph
of the library and a graph with doubled strands give the same answer. Where the functions
live, and what they hand to H2: no.

**H1a [cannot] `wiring.py` and `fields.py`.** 1.1: `wiring` imports `tissue`, `layers`,
`beds`; `fields` imports `wiring`; "no module imports from one below it"; test 35: "`wiring`
does not import `fields`". But `superficial_places(plan, drawn, fields, params)` and its two
siblings take a `Drawn` and a `BedFields`, types of `fields.py`. And tests 31 (second
half), 33 and 34 stand in `tests/test_retina_wiring.py`, need the fixtures and `network` of
H2, and 34 is in H2's list: two packages of wave 3 in one file. Text for 1.1: a row
*"`places.py` | in a field: the places of the pathways, the removal of dead branches, the
ties of bare terminals (5.1, 5.2, 3.2 step 11) | new | `tissue`, `layers`, `beds`,
`wiring`, `fields`"* below `fields.py`; `wiring.py` keeps "the plan of an eye". H1's files:
`retina/places.py`, `tests/test_retina_places.py` (tests 31 to 33); test 34 stays D's and
H2's in `tests/test_retina_wiring.py`, which H1 does not touch.

**H1b [missing] What the three functions hand on.** Text for 9.2, H1: *"The second result
is a `dict[int, PathwayPlaces]` by the name of the pathway: `@dataclass PathwayPlaces`:
`terminal` (row of the drawn table), `vessel`, `kind` (as the field has it), and the
indices into the places of the bed, -1 for none: `venule` (intermediate), `hub`
(intermediate), `begin` and `foot` (deep), `landings` (a tuple, deep)."*
`meta["pathways"][i]["kind"]` is this kind (H13).

**H2 to H5 [ambiguous]; the code has:** (H2) item 3, the gap, and item 6, the 0.3 mm, are
straight distances; (H3) beta is the direction of the sum of the unit vectors of all drawn
pieces that end at the node, each from the side of its row to the side of the parent (at a
fork three of them); (H4) "off the nerve head" is a terminal farther than 1.02 disc radii
from its centre, the same test as for the kind "S"; a pathway made to drain the deep bed in
a field begins at its terminal (D5); (H5) the radius of piece m of the count pieces of a
collecting venule is r_0 + (r_1 - r_0) m / (count - 1), `numpy.linspace`, and a venule of
one piece has r_0, so test 33 ("rises to 0.5 x lumen x `v3` at the foot") holds for a
venule of two pieces or more; "where there is none" is where the hub is no place, and the
point is then point(6); the three reaches of a tie of a bare terminal are the same 0.08
mm. Item 5 has no test "not yet a place", and needs none: a second place on a node gives
the same tips. Text: these sentences.

**H6, H7 [minor].** Text for 9.2: *"`may_go`: the pieces that are not drawn and not of the
bed of the nerve fibre layer; `stays`: the pieces of that bed; the graph is both. The
record that `dead_branches` returns is `strands`, `widest_branch_mm`, `left` (a mask) and
`left_length_mm`; H2 makes `meta["removed"]` of it, with the check on the smaller box, for
which it calls `dead_branches` again on the pieces that lie wholly in that box."*

### H2. One field

*Could I write it?* The order of 3.0: yes, it is the code's. The courses and the
description: not yet.

**H2a [wrong] The first node of a vessel that is cut.** 3.2, step 13: sideways is "to the
left of the vessel seen from its first node"; the list of first nodes has arterioles,
venules, capillaries between beds and joins. Code (`bedgrow.py`, lines 334 to 338;
`assemble.py`, `courses`): every piece of a grown bed has a direction too, and a piece
longer than 12.5 um in space is cut and its middle swung to the left of it. A fusion is a
piece of up to 24 um. Counted on one small field of eye 6001 (`checks/r11_cut_links.py`):
the courses cut 6,536 of 33,958 vessels of the superficial bed that are not drawn, 5,162
of 30,403 of the intermediate and 2,238 of 28,336 of the deep bed: one grown vessel in
six. With the other end as the first, the middle lies on the other side, up to 3.6 um
away (twice 0.05 x 1.5 x 24 um), where R2 asks 1e-9 mm. Text, added to the list: *"of a
piece of a grown bed (a step, a fusion, a fixed vessel, an arm step): when it lies on a way
to a draining place (3.1,
step 9e), the end from which that way goes on through the piece; else, when it lies on a
way from a feeding place, the end nearer to that place; else the node from which it was
made (the end of the tip before the step or the fusion; the first place of a fixed vessel;
the new node of the second half of a piece that step 9b or 9d cut). In every case the
vessel runs the way the blood is taken to run, by places and ways and by no solve."*

**H2b [cannot, found with the code] `provenance`.** 1.3: "`provenance` as
`network.provenance` gives it". That dict holds tuples
(`plexus_parameters['macula_dense_rho']`), which the description may not hold;
`interchange.validate` refuses it (`checks/r09_provenance.py`). It also needs the geometry
parameters, which `network(...)` is not given. Text: *"`provenance`: the provenance that
the node table carries (`nodes.attrs["metadata"]`), with tuples as lists and numpy numbers
as numbers."*

**H9, H10, H11, H12, H14 [ambiguous]; the code has:** (H9a) l is the length in space
between the places as grown, before the waviness; (H9c) the bow is for vessels of the bed
labels 0 and 4 that have no node before or after them on a smooth course: joins and ties,
not the pieces of a radial capillary; (H10) "where there is none" is: no such place, or a
place to which no vessel came. Text for H11: *"the 1 um cells of its two ends as grown,
before the waviness, the end first whose (x, y, depth) there is smaller"*. H12: *"It
returns 1 - max over the four corners of hypot(x / a, y / b), times the smaller of a and b:
a measure in mm of the room to the edge of the fine part (`fine_axes`, without the inset),
not a distance."* H14: *"Nodes that agree in (x, y, depth) to 1 nm stand in the order of
their places unrounded, then of creation."* (None in the network of eye 6001.)

**H2c [cannot] Test 44.** "every node of it lies within 4 um of the declared outline".
Measured as the text measures "outside an edge" (2.4, item 3: along the direction from the
fovea, against the line read between the points), the chain nodes of the delivered
networks lie up to 3.93, 4.11, 3.71, 3.79, 3.95, 3.86 um from it (`checks/r03`): eye 6002
fails. Measured as the shortest distance to the polygon with straight sides it is 4.07 um
in eyes 6001 and 6007 (`checks/r13_ring_distance.py`): two other eyes fail. The offset is
1.5 um and the waviness adds the rest. Text: *"every node of the chain lies within 6 um of
the declared outline, measured along the direction from the fovea (2.4, item 3)"*.

**H15, H16 [minor].** `strand` is the least name of the pieces of a strand of the built
network; a strand that leaves the saved square is named by pieces of the halo, where two
fields may differ within the reach of growth. Text for 1.3: *"It is the same in every
field as far as the strand lies within what both save and the room to spare beyond it; a
radial capillary (one strand of up to 0.7 mm) and the pieces within a strand's length of
the border of what is saved are where test 50 can find a difference, and it reports them
apart."* The suite: four fixtures and tests 50 to 53 are about 17 builds and two eyes;
say that they are marked slow or state the minutes.

**H2d [missing] A simulation makes numpy raise.** Vivarium sets numpy to raise on
floating-point events for the whole process; the base's modules compute the same there
(`retina.whatever_numpy_reports`). The text asks nothing of the new modules, and the first
test that would notice is 65, in wave 5. One small field of the prototype builds the same
tables with numpy raising (`checks/r08`), so nothing is known to break. Text, a test of
wave 3: *"66. The small fixture built under `numpy.errstate(all="raise")` is the small
fixture, byte for byte."*

### K. The solve

*Could I write it?* Yes, from 5.4 and the measurers' `flow_solve.py`, which has what the
text says. Checked: the sum of the demands of all sites is the flow of the node table at
the arterial roots (570.1635 for both in eye 6001), so the two ways of scaling are one.

**K2 [cannot] Test 47.** "the flows balance to 1e-9 of the throughput"; measured 1.5e-9
(7.1, F1: "at the bound"); `hemo.solve` documents 4e-10 to 1e-7. Text: *"to 1e-7 of the
throughput; the largest imbalance is written to `meta["flow"]["largest_imbalance"]`"*.

**K1 [minor]; the code has:** the grid is the centres of cells of 20 um counted from the
corner of the saved square; a node on an artery and on a vein is a venous root; the
conductance is `hemo.conductance(...)` x `hemo.MMHG`; lengths of tree segments are in the
plane. Text: these four half sentences, and *"the flow of a drawn piece of a vein is
negative (it runs from b to a)"*.

### I. The report, J. The simulation

**I1 [missing].** Text: *"(2) the seeds 2001 to 2008, each as 3 mm at the fovea and 4 mm
at (0.5, 0); (5) the pictures are projections of the pieces of one bed label as lines of
their lumen, drawn by `dataset.rasterise`; they are no images of an instrument."* Step
(1) reads what C copies (C5).

**J1 [missing].** Text: *"The observer takes `capillary_fields`, a flat tuple of numbers
in threes (x and y of the centre, the side, mm), empty by default, and writes for the k-th
field the four files `capillaries_seed<seed>_field<k>`; the two dictionaries are the
sections `retinal_vasculature.layers` and `retinal_vasculature.capillaries`. The shipped
specification asks for no field, so its run and its files are what they are today."*

## 3. The plan as a plan

**P1 [cannot] One place for the parameters.** `fields.PARAMS` (F, wave 2). `beds.py` and
`wiring.py` stand above `fields.py` in the table of 1.1 and may not import it (test 35); B
and D are built in wave 1 and need the defaults (`eye_plan(..., params=None)`; D "carries
them in a dictionary of its own", of B nothing is said); nobody is named to take those
copies out. Text for 1.1: a first row *"`bed_params.py` | the parameter dictionary of this
work: `PARAMS` (the second table of the appendix) and `parameters` | new | -"*, imported by
`beds`, `wiring`, `fields`, `nerve_fibre` and `capillaries`; `fields.PARAMS` and
`capillaries.PARAMS` give it again; a test holds that every name of `beds.GROW_NAMES` is in
it. It is the first commit of wave 1, with the three functions of `tissue`, so that B and
D carry no dictionary of their own.

**P2 Files and waves.** Wave 1: A, B, C, D share no file. Wave 2: E takes over B's two
files, F and G have their own; G imports `fields` for the type `Drawn` and is merged with
it. Wave 3: H1a. Wave 4: K and I share no file; I needs K for the rows F (said). The merge
conditions: D8, E6.

**P3 [minor] Sizes.** The prototype's 4,303 lines hold 3,389 lines of code; the base holds
1.48 lines per line of code (1.4 to 1.8 by module) and tests of 1.55 times its modules
(1.0 to 3.2) (`checks/r07`). One line in five of `sprout.py`, `bedgrow.py`, `field.py`,
`wire.py` and `assemble.py` is longer than the 94 characters of the package. So 5,900
lines of code is believable only as a lower end, "about as many lines of tests as of code"
is two thirds of what the base's own style made, and A's 250 lines do not hold A7.

**P4 [minor] Names and rules.** R1 to R6 of 8.1 and R1 to R3 of section 6 are two things
under one name: call the first E1 to E6. Rule 1 of 9.0 ("no rule is improved") has
exceptions that the text makes itself: the distance rho of the rules of the fovea in the
place of 1.3 mm, the depth of a thin vessel at the rim of the disc, names by hash, and, if
taken, E1. List them under the rule.

## 4. Checked and right

- Every name of the base in 1.1 exists as given: `tissue` (`Box`, `STREAMS` with the five
  layer streams at 0, 1, 8, 14, 20, `seed_key`, `hash_u64`, `hash01`, `hash_normal`,
  `trait`, `lattice`, `square_lattice`, `waves`, `noise`), `hemo` (`MMHG`, `PLASMA`, the
  four functions), `layers` (the four constants, `parameters`, `Layers` with every method,
  `zone_radius` NaN where there is no line, `vessel_depth` refusing above 0.2 mm),
  `interchange` (`save`, `load`, `validate`, the role constants), `plexus.eye_anatomy`,
  `site_demand`, `avascular_zone_radius`, `parameters`, `state["seed"]`,
  `network.provenance`, `capillary_anatomy` with 53 targets and `Target.kind`,
  `first_design`.
- 2.1, 2.2 and 3.4, rule 2, against `layers.py`: the nerve fibre layer, the fill-in, the
  three depths, the sheets of bed 0, the depth of a drawn vessel; `large_from_disc` = 0
  gives a step.
- `check_field`: the six fields named as accepted are (0.76 to 0.95 of the inset ellipse),
  the 12 mm field between fovea and disc is refused (1.11).
- The values by bed of appendix A.2 against the parameters in force.
- The table of roles of 1.3 against the delivered network: every pair of role and bed and
  of role and kind that the files hold is in it; pathways only on the roles 2 to 6.
- Against the code, formula for formula: seeds and their tips; the second wave; the turn,
  the turn at a barrier, the step, the seam, the eight tries, the branches, the last round;
  steps 9a to 9j and their order; `resolve_crossings`, `split_junctions`, `chains`,
  `faces`, `regress`; the removal of dead branches; the ties of bare terminals; sleeves;
  barriers; the lowered sheet; the axis; dip and patch; the chain of the ring and the
  vessels that leave it; the two levels; the places of all three beds; the vessels of a
  pathway; capillaries between beds; the radial capillaries; the plan; bow and swing.
- 0.085 / 0.010 is 8.5 exactly and rounds to 8 arm steps.
- The two reference grids share their points; the prototype saves field and margin.

## 5. Files

`review_builder/review.md` (this), `first_pass_guesses.md` (the list before the prototype),
`log.md`, `checks/r01_plan_names.py` to `r16_smooth_lines.py`. `review_builder/cache/`
holds four links to the prototype's cached eyes and nothing else.
