
## 8. Tests

Three kinds of test hold the port. **The reference test** (8.1) holds the pattern of the
package against the prototype's networks, piece for piece. **The rules as tests** (8.2) hold
the three requirements of section 6 and the cost on eyes of the package. **The tests of the
modules** (8.3) hold each function against what its rule says. No target of section 7 is a
threshold of a test; where a test has a bound taken from a target (45, 53), the bound is wider
than the target and the test says what it is there to catch.

The numbers are version 3's own. 50 to 55 are the tests of 8.2; the others run through 8.3 in
the order of the modules; 66 to 75 were added last (a simulation's numpy, the drawn table of
section 4, the measuring functions of the pattern) and stand with their modules. The six
equalities of the reference test are Q1 to Q6, so that they are not taken for the three
requirements R1 to R3 of section 6. What became of each test of version 2 is listed at the
end.

**Fixtures of the package's own eyes**, built once per test session from one grown eye (the
seed is chosen and pinned by work package H2 so that the fovea fixture holds at least 1 mm of
drawn artery of 20 um or more and a twig that ends within 0.3 mm of the declared outline). A
test that needs something a fixture lacks fails; it does not pass empty.

- **fovea**: 3 x 3 mm at (0, 0), the field that was measured;
- **small**: 1.5 x 1.5 mm at (0.6137, -0.4051), an odd centre inside the fovea fixture;
- **disc edge**: 1.5 x 1.5 mm centred on the temporal edge of the disc (centre of the disc
  less one disc radius in x);
- **temporal**: 1.5 x 1.5 mm at (-4.24, 4.24).

The last two are fields that the pattern has rules for and that nobody has built (1.1); they
are held to the invariants only (test 60). The fixtures are built with the parameters in
force: with every row drawn until work package M is merged, with the drawn table of section
4 after it (M pins test 58 again and says so). The four fixtures with the tests 50 to 53 and
60 are about twenty builds of a field and two grown eyes: five to six minutes of one core on
an idle machine, which the documentation of the suite has to state (CLAUDE.md, "Testing").

### 8.1 The reference test: the port against the prototype's networks

**What is compared.** For the eyes 6001, 6002 and 6003, the field of 3 x 3 mm at (0, 0) with
the margin 0.4 mm and the halo 1.0 mm, built by the package, against the network that the
prototype saved for that eye and field. The three reference networks have 155,275 / 143,623 /
138,471 pieces and 147,930 / 137,179 / 132,259 nodes. They were made with every row of the
node table drawn: the reference test runs with `stems` = 0 (`wiring.every_row`), whatever
the default is.

**Where the reference files are.** Today in the working directory of the design, which a
restart of the machine can clear:
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/networks/`
holds, per eye, `eye600X_3mm_fovea_nodes.parquet` (x, y, depth, pressure),
`eye600X_3mm_fovea_segments.parquet` (a, b, radius, kind, bed, flow, speed, role, unit,
link), `eye600X_3mm_fovea.json` and `eye600X_3mm_fovea_layers.npz`, about 9 MB per eye;
`.../octa/round3/combined/cache/eye600X.pkl` holds the growth state and the node table of the
eye (11 MB each); `.../octa/round3/combined/proto/` is the code that made them. Work package C
copies into `capillary_reference/` of the data directory of the package
(`~/.cache/vivarium_eye_vessels`, or `VEV_DATA_DIR`): the networks of the eyes 6001 to 6008
and the 6 mm field of eye 6001 (the three reference networks among them; the others are read
by the report of work package I); the cached eyes 6001 to 6003; the ten core files of
`proto/`, with `grow.py` (which `plan.py` imports for its cache of eyes) and the
`interchange.py` of the design kit (`.../octa/design/kit/`, which `assemble.py` imports);
the three flow files of the second measurement and its `report.json` (work package K, 9.2);
and `.../octa/macula/dissolve/proto/dissolve.py` (test 74). With them goes a file of their
checksums that is kept in the repository (`tests/reference/checksums.json`), and the stage
records described below. The test is skipped, with a message that names what is missing,
where the directory is absent, and it fails where a file is there with another checksum.
Where the files are to live for good is a question for the owner (10, question 6). Nothing
that opens a dataset under a data-use restriction travels with them: none of the copied
files opens one.

**What is fed in.** The pattern of the package is the prototype's hash for hash, but three
things around it draw their numbers otherwise in the prototype (6.1). The reference test
gives the package those numbers through the three objects that the port has anyway, so that
the code under test is the code of the package and not a copy of it, and it fixes the
parameters:

1. *The layer model*: `tests/reference/sources.py` has a subclass of `Layers` that takes the
   traits of the eye from the prototype's `layers.eye_traits(seed, anat)` (its `outline_phase`
   as `ring_phase`) and overrides `ring_noise` and `depth_noise` with the prototype's noises
   (`tissue.Noise(seed, 41122)`; `tissue.Noise(seed, 41121)`, three components). Checked on
   the base: with those traits every thickness, the five boundaries of the inner retina and
   the lines of the zone are the prototype's to the last bit, and `vessel_depth` is the
   prototype's rule at every row inside the box of these fields (`v3/checks/c04_layers.py`).
   The layer parameters are the defaults of this version; the three fields hold no row at
   which `large_from_disc` acts.
2. *The plan*: `wiring.eye_plan` is run with the package's rule, and a subclass of `EyePlan`
   in the same file replaces what the prototype draws otherwise. `eye_plan` is
   `EyePlan.of_eye`, which takes the draws of the kinds and of the beginnings from two
   methods of the plan object, and the test calls `of_eye` of the subclass, so that it
   replaces numbers and no rule:
   - `_kind_draw(self, vtype: np.ndarray, site: np.ndarray, row: np.ndarray) -> np.ndarray`:
     one number in [0, 1) per terminal (the package: hash(E, pathway_kind, the name of the
     terminal); the reference: one number per tissue site from `default_rng([seed, 41011])`
     for arterial and `41012` for venous kinds, and a terminal without a site by its row
     number modulo the number of sites);
   - `_begin_draws(self, vtype, site, row) -> tuple[np.ndarray, np.ndarray]`: per terminal
     the share in [0.25, 1) and the direction in radians, so that the beginning lies 0.7 x
     `collecting_from_terminal` x share from the terminal (the package: 0.25 + 0.75 hash(E,
     collecting_begin, name, 1) and 2 pi hash(..., 2); the reference: from
     `default_rng([seed, 41013])` first the directions of all sites, uniform in 0 to 2 pi,
     then their shares, uniform in 0.25 to 1; the share is handed over as it is drawn,
     because fed back through 0.25 + 0.75 h it would not return to the bit). `row` is given
     so that a reference can read by row.

   The subclass also replaces `artery_on_top` and `course_draws` (the sine of the place,
   `beds._hash01`, with the salts 3 and 31 to 34) and `warp` (`tissue.Noise(seed, 41120)`,
   two components). Because a sine of a place is a function of its last digit, the places
   at which the three are called are part of the interface: `artery_on_top(x, y)` is called
   with the crossing point of 3.4, rule 3, as it is computed, not rounded;
   `course_draws(x, y)` with the middle of the two ends of the vessel as grown, 0.5 x (x_a +
   x_b) and 0.5 x (y_a + y_b), before the waviness; `warp(x, y)` with the place to which the
   waviness is added (a node as grown; a point between two nodes after bow and swing). The
   package rounds these places to cells inside its three methods, not before the call.
3. *The bed of the nerve fibre layer*: the prototype's `_radial_capillaries`, wrapped as a
   `Callable[[NerveFibreRequest], NerveFibreBed]` and given to `network` as
   `nerve_fibre_bed`. The rule of `nerve_fibre.radial_capillaries` itself is therefore not
   under this test; tests 25 to 27 and 50 hold it.
4. *The parameters*: those of the appendix as of this version, with `stems` = 0, pinned in a
   file of the test (`tests/reference/params.json`), so that a default that is calibrated
   later does not break the reference.
5. *The eye*: Q2 to Q6 are built from the cached eye, its growth state and its node table as
   the file holds them, so that they hold on a processor whose node table differs in its
   last digits (CLAUDE.md of the package); Q1 is reported beside them.

The prototype's code for these sources is test code (`tests/reference/prototype/`, a copy of
its `tissue.py`, `layers.py`, `plan.py` with `grow.py`, and the two functions of `beds.py` and
`field.py` named above). It makes generators; the rule against generators is a rule for the
modules of the package (test 57).

**What must be equal, and to what tolerance.**

- Q1. *The eye.* The node table that the package makes for the seed is the node table of the
  cached eye in all ten columns, bit for bit, and `state["pts"]` is equal (checked for eye
  6001 on the base, `v3/checks/c01_engine.py`). If this fails on the machine on which the
  eyes were cached, the cause is a change of the engine, not of the port; on another
  processor it can fail in last digits by itself, and Q2 to Q6 do not depend on it.
- Q2. *The same nodes.* The two networks have the same number of nodes, and every node of one
  has exactly one node of the other within 1e-9 mm in (x, y, depth). (Matching is by nearest
  neighbour, not by rounding, so that a last digit cannot break it.)
- Q3. *The same pieces.* The two have the same number of pieces; every piece of one joins the
  matches of the two ends of a piece of the other (ends in either order: the format writes
  a piece that is not drawn with a < b, 1.3), and no two pieces have one match.
- Q4. *The same lumens.* Radius within 1e-12 mm for every matched piece.
- Q5. *The same labels.* `kind` and `bed` equal; `role` equal after the mapping of 1.3
  (prototype 0 to 0, 1 to 2, 2 to 3, 3 to 7, 4 to 8, 5 to 6, 6 to 4, 7 to 5, 8 to 11, 9 to
  10, 10 to 9; with every row drawn no piece of the package has role 1); the prototype's
  `unit` and the package's `pathway` cut the pieces that are not drawn into the same groups
  (two pieces share a `unit` of 0 or more exactly when they share a `pathway` of 0 or more).
- Q6. *The same surfaces, the same declared outline, the same crossings.* Every point of the
  package's layer grid has a point of the reference file within 1e-9 mm (the prototype's
  grid starts at the corner of its built box and is not on whole multiples of 0.02 mm to
  the last bit: of the 191 x of the format's grid over what is saved none is equal to the
  last bit to an x of the reference file, and all have one within 6e-15 mm); on these points
  the five boundaries from `z_nfl_gcl` to `z_opl_onl` agree, and the prototype's `z_rpe` is
  the package's `z_bm`, to the precision in which the reference file holds them (32-bit
  numbers). The declared outline (`BedFields.outline`, which is `Layers.inner_edge(0.0,
  0.032)` of the reference layers) is the prototype's `avascular_zone_outline_mm`, point for
  point to 1e-9 mm (59, 72 and 68 points in the three eyes). The package's
  `avascular_zone.outline_mm` (the nodes of the chain where the waviness puts them: 211, 261
  and 234) has no counterpart in the prototype's description: it is held by Q2, Q3 and Q5
  on the pieces of role 8, and the test checks that every point of it is a node of such a
  piece. The crossings are the same places with the same vessel on top.

Not compared, because the two differ by design: `flow`, `speed` and `pressure` (the
prototype's own solve is not carried, 5.4); `strand` (the prototype's `link` names a strand of
growth, the format a strand of the finished network, 1.3); `tree_node` and `tree_segment`
(the prototype's files have none; test 42); the order of the rows and of the two ends of a
piece; the six surfaces that only the package writes. One difference is allowed for and
counted: the format saves a piece by its middle rounded to 1 nm and the prototype by its
middle as it is, so a piece whose middle lies within 1 nm of the border of the saved square
may be in one network alone (none is expected; more than three in an eye fails).

**How exact the port can be.** Everything in the pattern is the same arithmetic on the same
numbers, with two known exceptions. `tissue.waves` computes a wave vector by another formula
and with the functions of the C library where the prototype used numpy's (6.1), which can
differ in the last digits; such a difference moves a noise by about 1e-13 at 3 mm from the
fovea and a node by less than 1e-12 mm. And the length asked: `Layers.bed_length` multiplies
traits, plateau, fall and fill-in in another order than the prototype, and has the fall of
the intermediate bed as exp(-x) where the prototype has the root of exp(-2x). A length
decides thresholds only (candidates, gaps, the distance of the second wave, the drive), so
either difference could change a choice only where a hash or a distance lies within a last
digit of its threshold. So the networks are expected equal to within the tolerances above,
and equal to the last bit in most columns. A difference larger than the tolerance is a
difference of rules. (Q2 to Q5, written as this section says and run on a fresh build of the
prototype against its delivered network, hold with no difference: the delivered files are
what the code makes.)

**How a builder finds the first piece that differs.** Two aids, both part of work package C.

1. *Stage records.* A script (`tests/reference/record_stages.py`) runs the prototype once per
   eye and stores, after each stage of 3.0, what the stage made, in a form that does not
   depend on any order: counts, and the rows sorted by their places. The stages: the drawn
   pieces with their depth; the sleeve numbers (per drawn node, also where they count as no
   sleeve: 3.3); the pathways of the box with kind and beginnings; per bed (1, 2, 3): the
   places and their tips; the seeds; the places of the second wave that became far; the
   nodes made in each of the 24 rounds (place, and the name of the tip); the pieces after
   growth; after equal nodes and crossings; after regression; after the junctions of four;
   the lumen, the factor, the kind and the role of every piece and its first node; the depth
   of every node; the ends handed on; then the vessels between beds; the bed of the nerve
   fibre layer; the pieces taken out by the removal; the ties of bare terminals; the nodes
   after courses and waviness; the saved tables. The records hold the whole built box, the
   halo with what the border of the padded box does to it (3.1: a node beyond the padded
   box is entered into the border cell of the occupancy, a place beyond it reads the border
   cell of its lattice): a port that treats the border otherwise fails a record there while
   it saves the right network. `capillaries.network` is a sequence of private functions,
   one per step of 3.0, that take and return one build object (work package H2) with one
   attribute per stage (`drawn`, `plan`, `fields`, `beds[1..3]`, `between`, `nerve_fibre`,
   `removed`, `ties`, `courses`; each None until its step has run), so that the test can
   stop after each and hold it against its record; `beds.grow` returns, for every node, the
   round in which it was made and the name of its tip (9.2, B). The test reports the
   **first stage** whose record differs, and within it the first row in the order of (x, y)
   that has no partner within 1e-9 mm, with the bed, the round and the name of the tip.
   Because the steps of a round read only what earlier rounds made, and its branches the
   nodes of the round itself (6.3), the first round that differs holds the cause.
2. *The final comparison says where.* On a failure of Q2 to Q5 the test prints the unmatched
   pieces by bed and role, the nearest unmatched piece to the fovea, and for lumens and
   labels the first ten pieces that differ with both values.

The stage records cannot be made without the prototype's code; they are made once, on a
machine that has the graph library `networkx` (the prototype's `wire.py` imports it; the
package does not require it), checked by building the final network from the same run and
comparing it with the saved one, and stored with the reference files.

**The prototype's files as tables of the format.** `compare`, the test of the solve (work
package K) and step (1) of the report (work package I) read the prototype's networks, which
are not files of the format: `interchange.load` refuses them at the description, and their
tables lack four columns and stand in another order. Work package C provides the converter
`as_format(prefix: Path, state, nodes) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]`:
a delivered network as nodes, segments and description of format version 1, with the roles
by the mapping of Q5, `tree_node` and `tree_segment` found again from the cached node table
by place, radius and type, `link` as `strand`, `unit` as `pathway`, the order of the format,
and no layer grid. It holds no rule of the pattern. (A converter of this kind, in 120 lines,
turned the network of eye 6001 into tables that `interchange.validate` accepts with the
twelve roles of 1.3: 147,930 nodes, 155,275 pieces, all 10,966 drawn pieces found again; the
thirteen roles of the base cannot hold it. Passed on from a review of this text and not run
again: unverified; its script is `v3/review_builder/checks/r04_validate.py`.)

**What the reference test does not hold.** The package's own draws for traits, kinds,
crossings, courses, waviness and the candidates of the nerve fibre bed (they are new; test 58
pins them and work package I measures eight eyes with them); fields other than 3 mm at the
fovea; the flow; and the drawn table of section 4, for which no reference network of this
pattern exists (test 74 holds the table itself against the prototype of its design; what the
pattern makes of it is measured by work package I).

### 8.2 The rules as tests (`tests/test_retina_capillaries_rules.py`)

50. **The same tissue in every field** (R1). On the eye of the fixtures: the small fixture in
    the fovea fixture (an odd centre); a field of 1.2 mm at (0, 0) in the fovea fixture
    (the same centre); and two fields of 1.5 mm at (-0.5, 0.2) and (0.6137, -0.4051), neither
    of which holds the other. Every piece of one field whose middle lies in what the other
    saves is a piece of the other: both ends equal to the last bit, the radius equal to the
    last bit, the same role, kind, bed, pathway, `tree_node` and `tree_segment`. `strand` is
    the same for every strand that lies wholly in what both fields save; a strand that
    leaves what one of them saves is named by pieces of the halo too (1.3), and the test
    counts those apart and reports them (a radial capillary, one strand of up to 0.7 mm, and
    the pieces within a strand's length of the border of what is saved). The bed of the
    nerve fibre layer is part of it; the layer grids are equal on the points they share;
    `outline_mm` is equal; flow is not compared. A failure names the first piece that
    differs in the order of (x, y, depth), with its bed and role.
51. **The reach** (R3). The fovea fixture, the 3 mm field at the fovea of a second eye and
    the temporal fixture, each built with a halo of 1.5 mm, save the network of the default
    halo to the last bit. The test fails as soon as a rule reads beyond 1.0 mm in one of
    them. (Measured for the prototype on two eyes at the fovea; the temporal field has not
    been built, and the seed rule may reach farther there: 6.2. A failure there is a finding
    to report, not a number to tune.)
52. **The same bytes** (R2). The four files of the small fixture are byte for byte the same
    from two fresh processes started with `PYTHONHASHSEED` 0 and 4242, and from a second
    call in one process.
53. **Cost.** The fovea fixture is built in a fresh process in under 60 s and under 1.5 GB at
    its peak (`resource.getrusage`). The requirement is 20 s and 1 GB on an idle machine (7,
    N1); the bound of the test is three times the time so that a busy machine does not fail
    it, and it is there to catch a port that is several times slower than the prototype (10.4
    to 11.1 s, 0.37 to 0.46 GB).
54. **The removal is bounded.** In every fixture, `meta["removed"]["smaller_box"]` says that
    the rule run on the graph of a box 0.3 mm smaller decides no piece of what is saved
    otherwise (`pieces` 0), and what is left standing on no way in what is saved
    (`left_saved`) is nothing or is listed with its place and its width (above 0.5 mm).
55. **A field that the halo cannot hold is refused.** With `halo` = 0.05, a field of 1 mm at
    (0.98, 0) raises `ValueError` (its saved square comes within 0.08 mm of the fovea and its
    built box does not hold the fovea; 6.2); with the default halo it is built.

### 8.3 The tests of the modules

**tissue** (`tests/test_retina_tissue.py`; built, changed by work package A)

1. `hash_u64`, `hash01`, `hash_normal` with the key of an eye and with an array of names as
   key: pinned numbers. For the stream numbers of 6.1 they are the numbers of the
   prototype's hashes (twenty values pinned in the test, taken with
   `v3/checks/c04_layers.py`). An array of uint64 as key is broadcast with the whole
   numbers; an array of another type, and a floating-point number, raise `TypeError`.
2. `rehash` is the finaliser of 6.1 (pinned); `normal_of(names)` is `hash_normal`'s
   conversion of a hash (for ten pinned names, the number that the prototype's
   `hashing.normal(hashing.mix(name))` gives); `cell_names` floors (a place at -0.0004 lies
   in the cell -1), returns int64 and names a place alike wherever it stands in an array.
3. `waves` with a component: wavelengths between the two lengths; the first three waves of
   (key of seed 6001, stream `axis`, component 0) are the prototype's (`hashing.Noise`) to
   1e-12 of their size, and `noise` at five places within 3 mm of the fovea is the
   prototype's to 1e-10. `waves` without a component gives what it gives on the base
   (pinned there).
4. `STREAMS` holds the names and numbers of 6.1, each number once, and none of the 42 names
   that are struck; `hash_u64` refuses a stream number that is no value of `STREAMS` unless
   `any_stream` is set; the module makes no generator (built).

**layers** (`tests/test_retina_layers.py`; built, changed by A)

5. `inner_edge`: the number of its points is the rule's (2.4, item 3b); at every point the
   inner retina has the local thickness of item 3c to 1e-6 mm wherever the cap does not act;
   the smooth lines are nested, `zone_radius(theta, 0) <= zone_radius(theta, 2) <=
   zone_radius(theta, 32)`, in 720 directions of 20 eyes wherever none is NaN. The three
   polygons themselves are not nested (2.4) and no test asks it.
6. `bed_length` with `rise_power`: at a place where the share g is 0.5 and F is 0 the length
   is the plateau times 0.5 to the power of the bed; it is the plateau where F is 1.
   `fall(b, x, y)` and `filled(b, x, y)` are fall_b and g_b of 2.2, and `bed_length` is
   their product with the plateau, the traits and the power, to 1e-12 of it, at 1,000 places
   of three eyes. `bed_depth(1)` is (1 - `blend(1)`) x `single_sheet` + `blend(1)` x its
   sheet to 1e-15. `blend`, `depth_noise`, `fall` and `filled` raise `ValueError` for bed 0.
7. `ring_noise` and `depth_noise` are what the model reads: a subclass whose `ring_noise` is
   0 has `zone_outline` equal to `zone_radius`; one whose `depth_noise(3)` is 0 has
   `bed_depth(3)` = `z_inl_opl` - 1 um.
8. `TRAITS` has no `lattice_angle`, and nothing is read at index 17; `ring_phase` lies in
   [0, 1) and turns the points of `inner_edge` round the outline.
9. The thicknesses and boundaries of seed 11 at 1,000 pinned places are the same to the last
   bit before and after the amendments (they change no thickness); the built tests of the
   layer model pass with the new defaults, the pinned numbers of `bed_length` measured again.

**interchange** (`tests/test_retina_interchange.py`; built, changed by A)

10. `ROLES`, `ROLE_KINDS`, `ROLE_BEDS`, `TREE_ROLES`, `PATHWAY_ROLES` and `RING_ROLE` are the
    table of 1.3; `validate` refuses a piece whose kind or bed is not its role's, by the
    name of the rule and the first row.
11. `pathway`: -1 or a number from 0 up on the roles 1 to 6; -1 on the roles 0 and 7 to 11; a
    table that breaks it is refused. A stem (role 1) written in three pieces on one segment
    of the node table, its inner nodes with `tree_node` -1, passes; two pieces of one
    `tree_segment` with two roles are refused.
12. A hand-made network with a piece of every role comes back from `save` and `load` bit for
    bit; a network with a piece of the ring and no `outline_mm` is refused (built); a
    description with the key `drawn` beside the fourteen passes.

**beds** (`tests/test_retina_beds.py`; new, work packages B and E)

13. `seeds` and `lattice_places` of a box are those of a larger box that fall into it, with
    the same cells, places and ranks, for a density that falls from 180 to 5 per mm2 across
    the box, as far as they lie farther from the border of the smaller box than the largest
    gap (`seeds` also returns the candidates of the cells one beyond its box; those are not
    compared). On a uniform density of 180 per mm2 no two seeds are nearer than `hard` /
    sqrt(180) mm. A box is `tissue.Box`, (x0, x1, y0, y1): the boxes of this test are not
    square about the origin (x from -1.0 to 0.6, y from 0.2 to 1.4), so that a function that
    reads a box in the prototype's order (x0, y0, x1, y1) fails it.
14. `grow` on a square without places, barrier or axis, with the rules of the superficial
    bed, tips made by the test (two per seed of `seeds` for a uniform 180 per mm2, along and
    against a heading drawn by a hash of its cell), places of the second wave made by the
    test (`lattice_places`, each with the distance 0.043 mm and a heading drawn likewise)
    and a constant room of 0.02 mm (`side_room`, which is required): the nodes and pieces of
    a box of 3.2 mm, not square about the origin, are those of a
    box 1.5 mm larger on every side, in the part of the smaller box that lies more than 1.4
    mm inside it, to the last bit, and any two of them were made in the same order in both.
    (By rule the 24 rounds read at most 14 x 0.064 + 10 x 0.034 = 1.24 mm with this room,
    the second wave and a seed 0.08 mm more: 3.1. The 0.9 mm of version 2's wording was the
    measured reach, not the rule's.) Reported beside it, and not asserted: how far inside
    the smaller box the first difference lies.
15. `grow` with a barrier: no node lies where the barrier is 1 or more, but for nodes within
    the free steps of a tip and the fixed nodes. With a seam that is a band wider than
    `reach` through the square: no piece crosses it, and every tip that ended at it is
    recorded as ended or fused. (A fusion is held against what is barred at its middle
    alone, 3.1, 7.1, so a seam that is a line can be crossed, and no test asks otherwise.)
16. A tip that reaches its life where the bed below stands ends as "left the plane" and its
    end is among `dive_node`; where the bed below does not stand it goes on; a bed whose
    rules have no `dive` has no such end.
17. `resolve_crossings`: two pieces that cross get one node at the crossing (to 1e-12 mm)
    and are four pieces; ten chains across ten chains, each of pieces of 10 um and 25 um
    apart, get their 100 nodes, and no two pieces of the result cross; a piece that three
    others cross has its three nodes after two passes when the partner made first crosses
    between the other two, and after three otherwise (a piece is cut once in a pass, and
    only its first partner is tried); a piece that four others cross can keep a crossing
    without a node; a piece that is cut keeps its first node and its place in the list; the
    count returned is the number of nodes made.
18. `split_junctions`: a star of five pieces with unequal angles becomes junctions of three;
    an exempt node keeps its pieces; the result is the same set of places and pieces when
    the nodes are given in another order. (Of two equal smallest angles the pair that stands
    first in the order of the pieces at the node is taken, so a symmetric star is not
    independent of the order, and none is tested.)
19. `chains` on a ladder, on a ring without a junction (one strand) and with held nodes
    (which cut strands); `faces` on a grid of 3 x 3 squares: nine faces of the known area and
    the outer one.
20. `regress`: a blind end goes back to its junction; a held end stays; a face of 500 um2
    loses its longest strand that is no bridge and whose two junctions keep three strands,
    and a face of 700 um2 keeps all; of two strands of one length the one with the least hash
    goes (pinned); a fixed vessel stays.
21. `grow_bed` on a square of 1.2 mm with one feeding and one draining place: every node with
    one piece is held; no junction of four or more off the places; `Bed.factor` is 1
    farther than 0.30 mm along the bed from every place, and along a way to the draining
    place no piece has a smaller factor than the pieces that drain into it; a piece on such
    a way runs towards the draining place (`Bed.a` is its end farther from it); no node of
    the bed (`Bed.of_place` false) is a place, and every place to which a piece came has its
    node in `Bed.place_node`.
22. The length per area that `grow_bed` leaves on a uniform square for 26.9, 23.6 and 21.7
    mm/mm2 asked with the rules of the three beds: three numbers that are measured once on
    the code that passed the reference test and pinned with +-3 %. The test catches a change
    of the grower; the numbers are no targets (the drives were set with places and sleeves
    present). It is written in wave 3, when the reference test has passed.
23. Names: the name of a piece is the hash of the 1 um cell of its middle as it stands after
    the crossings are cut and the junctions of four split (3.1, steps 9b and 9d); the name
    of a strand the least of its pieces; two beds of one eye give different names for one
    place.
24. `beds` imports no module of the retina but `tissue`; a rule name that `GROW_NAMES` does
    not have raises `ValueError`; every name of `GROW_NAMES` is a name of
    `bed_params.PARAMS` (the test imports both; `beds` does not).

**nerve_fibre** (`tests/test_retina_nerve_fibre.py`; new, work package G)

25. `radial_capillaries` returns a `NerveFibreBed` whose pieces join its own nodes only,
    whose joins name nodes of the request or a piece of it with a share in (0, 1), with roles
    of (10, 11, 2, 3), each with its first end and a name, and whose `reach` is at most the
    halo less 0.15 mm; a venule that ties an end to a draining node has the pathway -1, an
    arteriole the pathway of its feeding node.
26. The candidates of a tile are the same in every box (pinned for one tile); no capillary
    where the layer has 17.9 um or less, none within 0.5 disc radii of the centre of the
    disc; of two candidates that stay, neither lies inside the ellipse of the other with a
    lower mark; a capillary has at least 8 points and both ends joined or tied; no end joins
    a node that the request does not list (no place); the names of pieces and joins are
    those of 3.6, item 4, and no two of a bed are equal.
27. A generator that returns an empty bed gives a valid network without a piece of bed 0:
    the bed can be exchanged behind its interface (written by H2, wave 3).

**wiring** (`tests/test_retina_wiring.py`; new, work package D; the halves of 30 and 34 that
call `network` stand in `tests/test_retina_capillaries.py` and are H2's)

28. `eye_plan` on a hand-made tree (a trunk that forks twice): terminals, twigs and their
    topmost rows by the definition of the head (the twig of a terminal under a fork with a
    chain of three rows is the three rows, and the fork is not part of it); on a grown eye:
    the flows of the arterial rows add up at every fork to 1e-12 of the flow and to
    *blood_flow* at the roots; no flow of a pathway is negative; no two pathways have one
    name; `pathways` stands in the order of the rows of its terminals; the beginning of a
    pathway whose kind holds no D is its terminal.
29. On three grown eyes together: the venous kinds drawn have their shares within 0.04 of
    the table of section 4 (the plan, item 4) before the rule of cover, and 0.21 +- 0.04 of
    the arterial pathways are "I"; after the rule of cover every venous terminal lies within
    `deep_cover` of the terminal of a pathway whose kind holds D; every beginning of a
    collecting venule lies within `collecting_from_terminal` of its terminal.
30. No field enters the plan: two plans of one eye are equal (D); `plan.table` and
    `plan.pathways` are the same bytes before and after two calls of `network` with that
    plan (H2, wave 3).
34. The interface of section 4: a `drawn_rule` that leaves out every row under 8 um of lumen
    and returns the columns of 1.1 gives a plan whose table lacks those rows and whose
    terminals and twigs are those of the table that is left (D); `network` builds a valid
    field from it (H2, wave 3). A rule that returns a row before its parent, or a row wider
    than the row of its `segment`, raises `ValueError`.

**the drawn table** (`tests/test_retina_drawn_table.py`; new, work package M; the six tests
that the comparison of section 4 names, 67 to 72, then 73 and 74)

67. **Kept segments are complete** (the drawn table, `stems` = 1; fovea and small fixture).
    Every row of the node table whose average lumen (section 4, the rule, step 1) is
    `keep_um[1]` = 23.5 um or more (0.485 mm2 of flow and more) and whose segment lies
    inside field and margin is in the network over its whole length: the pieces whose
    `tree_segment` is that row lie on its segment (1e-9 mm), sum to its length (1e-9 mm),
    and have its radius and its type exactly.
68. No piece of a stem (role 1) has 23.5 um of average lumen or more: 2000 x radius over the
    calibre factor of its type is below `keep_um[1]` for every one.
69. No piece of a stem is wider than the row of the node table on whose segment it lies
    (`tree_segment`), nor than the drawn piece on which it hangs.
70. No drawn piece crosses a drawn piece of its kind in the plane without a node (arteries
    among themselves, veins among themselves), in what is saved.
71. Two fields of an eye hold the same pieces with the drawn table: test 50, on the fields
    that the comparison of section 4 used (3 mm at the fovea; 4 mm about (0.5, 0); 3 mm
    about (0.137, -0.291); 3 mm at the fovea in 6 mm at the fovea), with `stems` = 1 whatever
    the default.
72. The same bytes with the drawn table: test 52 with `stems` = 1 whatever the default.
73. **The key of a stem's tip.** With a `drawn_rule` that returns the rows of `drawn_table`
    with its stems written in the reverse order (every row still after its parent): the
    pathways, matched by the places of their terminals, have the same names, kinds and
    beginnings. (The prototype of the design keys the kind of such a tip by its row number
    and fails this: section 4.)
74. With the reference files present: `wiring.drawn_table` on the cached eyes 6001 to 6003,
    with the reference layers of 8.1, is the table that the prototype of the design makes
    (`dissolve.apply`, at its defaults), row for row: place within 1e-12 mm, radius within
    1e-15 mm, flow within 1e-12 of it, parent, type and site equal; `role` is 1 exactly
    where its `stem` is true, `segment` is its `origin`, `along` its `along`, and `node` is
    the row of the node table exactly where the row stands at the node of that row. And
    with `stems` = 0 the drawn table is the node table, column for column and bit for bit.

**places** (`tests/test_retina_places.py`; new, work package H1)

31. `dead_branches` on hand-made graphs: a loop between a node of an artery and a node of a
    vein stays; a branch on one node goes; a part joined to arteries only goes; an island
    goes; a loop on one node goes; a branch wider than the reach stays and is in the record;
    a piece of `stays` (the bed of the nerve fibre layer) never goes and is part of the
    graph. Where the graph library `networkx` is installed (`pytest.importorskip`), on the
    graph of the fovea fixture before the removal: the strands of the live block are those
    of `networkx.biconnected_components` (written by H2, wave 3: it needs the fixture).
32. `bare_terminal_ties`: a bare terminal with a node of bed 1 at 0.05 mm and a node of bed 2
    at 0.02 mm is tied to bed 1; without a node of bed 1 within 0.08 mm, to bed 2; of two
    nodes at one distance to the one of the smaller x; a node on which no piece stands is
    no end of a tie; a terminal with no node in reach is listed and stays bare; a tie runs
    from the terminal on an artery and to it on a vein.
33. The places of a field (on hand-made plans and fields in wave 3; on the fovea fixture when
    H2 has it): none in a sleeve; a feeding and a draining place on twigs are at least
    `apart` from each other unless one is the last of its pathway; every landing lies
    farther than 0.10 mm from every draining place of the deep bed; the nodes of a collecting
    venule are at most 10 um apart, and its radius rises from 0.8 x 0.5 x lumen x `v3` at
    its beginning to 0.5 x lumen x `v3` at the foot in a venule of two pieces or more (one
    of a single piece has the first); a pathway whose terminal lies within 1.02 disc radii
    has the kind "S"; a place on a twig has 4 free steps, and 5 where the sleeve number of
    its node passes 8 um; no place of the intermediate or of the deep bed is a port.

**fields** (`tests/test_retina_fields.py`; new, work package F; 35 is A's, in
`tests/test_retina_bed_params.py`)

35. `bed_params.parameters`: a name that the dictionary does not have, a word for a number
    and a list of another length raise `ValueError`; every default is a number or a flat
    tuple of numbers; `fields.PARAMS` and `capillaries.PARAMS` are the same object (waves 2
    and 3). The import order of 1.1 holds, read from the syntax trees of the modules: no
    module imports one below it in the table, `beds` imports nothing of the package but
    `tissue`, `wiring` does not import `fields`, and `bed_params` imports nothing of the
    package (the part for each module is added with the module).
36. `drawn`: pieces of at most 12 um on the segments of the drawn table (1e-12 mm), the
    nodes of the box in the order of 3.4, rule 1 (the rows that are an end of a segment both
    of whose rows lie in the widened box, in the order of their numbers; then the points
    between, segment after segment, on a segment from its row towards the parent); the depth
    before crossings is `Layers.vessel_depth`; at a crossing with the artery on top the vein
    lies lower by both radii and 2 um at the crossing point, and the reverse with the vein
    on top; `artery_on_top` reads the same number for a crossing in two boxes.
37. Sleeves on the fovea fixture (on a hand-made plan in wave 2): a node of an artery of 20
    um and more whose lower wall is within 30 um of the sheet and that lies more than 150 um
    outside the declared outline has a sleeve of its radius plus the clearance of the eye
    times 0.4 to 1.6; none on an artery of 12 um and less, on a twig of 15 um and less, on a
    vein, within 50 um of the outline. `Drawn.sleeve` is the sleeve number of 3.3 on an
    artery whether or not it counts, and 0 on a vein; `Drawn.has_sleeve` is true exactly
    where the number exceeds the radius by more than 2 um.
38. Barriers: that of bed 1 is 1 or more inside the declared outline and inside 0.98 disc
    radii; those of beds 2 and 3 are 1 or more inside the declared outline + 15 um whatever
    the ragged edge says; a barrier is 0 farther than its band outside every edge; the
    direction out of an inner edge points away from the fovea.
39. `length` and `axis` read on the lattice of 20 um at absolute coordinates: two places of
    one cell read the same numbers, a place reads the same numbers in two boxes, and a
    place beyond the padded box reads the border cell.
40. `intermediate_depth`: every node lies between the two limits of 3.2, step 8, where the
    blend is 1; the level along a strand is the same whichever end is called the first; a
    strand changes its level within 25 um of a junction and nowhere else.

**capillaries** (`tests/test_retina_capillaries.py`; new, work package H2)

41. `validate` passes on every fixture; roles, kinds and beds as in 1.3.
42. The pieces of the roles 0 and 1 lie on the segments of the node table (1e-9 mm) with the
    radii of the drawn table, carry `tree_node` and `tree_segment`, and cover all of the
    length of the drawn table in what is saved; role 1 exactly on the rows of stems, and
    none with every row drawn.
43. **Every vessel on a way.** In the fovea and the small fixture, with the network cut to
    the field proper: no blind end of a vessel that is not drawn, no part without a drawn
    vessel, no vessel on no way from a drawn artery to a drawn vein, no part joined to one
    side only (H9 as counts that must be 0, by the measuring functions that work package L
    adds to `capillary_anatomy`); the terminals with nothing at them (E1) are exactly those
    that `meta["removed"]["bare_terminals"]["left"]` lists; in what is saved, no node
    farther than 0.02 mm inside the saved square has one piece, but for the terminals and
    the roots of the drawn table.
44. **The ring** (fovea fixture, and a 1.5 mm field at the fovea of an eye whose chain has
    fewer than 180 nodes: about one seed in three has one, and the second eye of test 51 is
    chosen so): the fixed capillaries of the
    chain, with the parts into which courses and crossings cut them, are one closed chain;
    every node of the chain lies within 6 um of the declared outline, measured along the
    direction from the fovea (2.4, item 3: the chain is laid 1.5 um outside it and the
    waviness adds the rest; 4.11 um in eye 6002 of the prototype); a piece of role 8 that
    is not of the chain lies within `ring_depth` of the outline; no node of a piece that is
    not drawn lies more than 3 um inside the declared outline.
45. **The sleeve holds** (fovea fixture): beside its drawn arteries of 20 um and more the
    capillary length of bed 1 within 20 um of the wall is below a fifth of the plateau (the
    target is a tenth; the test is there to catch a sleeve that leaks), and beside its drawn
    veins the bed reaches half of its plateau within 10 um of the wall.
46. **Depth**: every node of bed 2 lies inside the thickness of the bed where the blend is 1;
    a vessel between beds lies between the depths of its two ends; no node lies above the
    inner surface less its radius; `z_ilm` is 0 at every grid point.
47. **Flow** (`flow=True` on the small fixture; work package K, in
    `tests/test_retina_capillaries_flow.py`): the same nodes, pieces,
    lumens and labels as without it; every piece has a finite flow or belongs to a part that
    the description lists as not solved; at every node of the solve other than a root the
    flows balance to 1e-7 of the throughput, and the largest imbalance is
    `meta["flow"]["largest_imbalance"]` (F1; 1.5e-9 was measured, and `hemo.solve` documents
    4e-10 to 1e-7 by the conductances it is given); `speed` is the flow over the lumen;
    `meta["flow"]` has the keys of 1.3, the note among them.
48. **Another numerical environment** (version 2's test 48): with `NPY_DISABLE_CPU_FEATURES`
    set to drop AVX-512 where the processor has it, the small fixture has the same rows,
    places within 1e-9 mm and lumens within 1e-12 mm. Skipped, not passed, where the
    processor has no such feature. It has never been run on this pattern (1.2, rule 3).
49. A plan and a `layers` argument of another model raise `ValueError`; a parameter name
    that `PARAMS` does not have raises; `eye_layers(state)` describes itself as
    `Layers.of_state(state)` does.
56. `network` reads and advances no generator: the growth state, the node table and the
    state of numpy's global generator are the same before and after a call.
57. No module of this work makes a generator or leans on a library that the package does
    not require: the sources of `tissue`, `layers`, `bed_params`, `beds`, `wiring`, `fields`,
    `nerve_fibre`, `places` and `capillaries` hold no `default_rng`, `RandomState`,
    `Generator` or `random` module, and no import of `networkx`.
58. **A pinned eye of the package.** For the small fixture: the hash of what is whole (the
    names of the strands, roles, beds, kinds, the pairs of nodes by their places rounded to 1
    nm) equals a pinned number, and places and lumens agree with a stored table to the
    tolerances of 1.2. It catches a change of the pattern in the draws that the reference
    test feeds in from outside (traits, kinds, crossings, courses, waviness, the candidates
    of the nerve fibre bed). It is pinned once more, and said to be, when work package M
    changes the default of `stems`.
59. The layer grid holds the eleven surfaces in their order at every point, on whole
    multiples of 0.02 mm; the description has its fourteen keys and `drawn`; `removed`,
    `flow`, `parameters` and `provenance` have the keys of 1.3, and the description comes
    back from a JSON file as it is (no tuple, no numpy number); `pathways`,
    `collecting_venules`, `crossings`; `outline_mm` is there exactly when a piece of the
    ring is saved.
60. **Fields that nobody has built.** `check_field` accepts the four standard fields of 1.1,
    a 6 mm field on the disc and a 12 mm field at the fovea, and raises `ValueError` for a
    field at (13, 3) and for a 12 mm field centred between fovea and disc. `network` of the
    disc-edge fixture and of the temporal fixture runs, passes `validate` and the tests 42
    and 46, writes `to_fine_edge`, has pieces of the beds 1 to 3, has no node of these beds
    more than 10 um inside 0.98 disc radii of the centre of the disc, has pieces of bed 0 in
    the disc-edge fixture, and its description lists the terminals that stayed bare. What
    these fields look like is for the report of work package I to measure; the test holds
    only that they can be built and are valid.
61. **A local change** (1.1, untested with the grown pattern): with a subclass of `Layers`
    whose `bed_length(3)` is 0 inside a disc of 0.3 mm, `network` runs, passes `validate`,
    and has no piece of bed 3 within 0.2 mm of the centre of that disc. If the pattern cannot
    meet this, the sentence of 1.1 that offers such a subclass is withdrawn with the test.
66. **A simulation's numpy.** Vivarium sets numpy to raise on floating-point events for the
    whole process. The small fixture built under `numpy.errstate(all="raise")` is the small
    fixture, byte for byte. (One small field of the prototype builds the same tables with
    numpy raising: passed on from a review of this text and not run again, unverified;
    `v3/review_builder/checks/r08`.)

**targets** (`tests/test_vnv_capillary_anatomy.py`; built, changed by A and by L)

62. Every measuring function reads the roles by their new numbers: on a synthetic network
    with one vessel of every role, capillaries are the roles 7 to 11, the ring is role 8, the
    drawn vessels are the roles 0 and 1 (A). `removed_share` returns
    `meta["removed"]["saved_share"]` and None where the description has none.
63. `TARGETS` holds the rows of section 7 (H4 and J1 gone; A6, D6, E1, E3, F1, G1, G3, G4,
    H1, H3, I3 in their new words; the rows of 7.2 but N1; G5 to G8 of 7.3), each with its
    kind and with measuring functions that exist, and no target is marked as a condition of
    one design (the rows of 7.1: A, wave 1; the others: L, wave 2).
75. Every measuring function that work package L adds or defines anew (9.2), on a synthetic
    network drawn by hand whose answer is known, as the base holds its functions; a place
    that the network does not hold is refused with a `ValueError` that names place and
    field.

**the simulation and the package** (work package J)

64. `tests/test_packaging.py` as it is: every import of the new modules is a declared
    requirement, the report command starts; the configuration defaults of the component are
    generated from `layers.LAYER_PARAMS` and `bed_params.PARAMS`, and a name that neither
    has raises at setup.
65. A `simulate run` of a specification that asks for one field writes four files that
    `interchange.load` reads and `validate` passes; a run of the shipped specification,
    which asks for no field, writes the files that it writes today and no other.

**What became of the tests of version 2.** Built on the base and kept: 1 to 16 (tissue,
layers, hemo), 34 (as `interchange.validate` and here 41), 54 (the measuring functions on
synthetic networks). Kept under a new number: 35 (42), 36 and 37 (43), 39 (44), 44 (49), 45
(52), 46 and the first half of 38 (47), 41 (46), 47 (50), 48 (48), 50 (60), 51 (61), 52 (45),
53 (59 and K1 in the report), 30 (30), 28 (29), 29 (28), 26 (35); 11 and 5 are extended to
the new modules as 56 and 57. Struck with the rules they tested: 17 to 20
and 22 (the honeycomb and its sleeve of empty cells), 21 (sheets of the nerve fibre bed of
version 2's 3.6, which comes back with that text), 23 (the cut by flow: the cut of section 4
is held by the tests 67 to 69), 24 (the outline that vessels move), 25 (kinds of cells), 27,
32, 33 and 43 (the lattice of places and its ties), 31 (a node table in another order: the
plan reads the order of its rows, 6.3; what must not hang on a row number is held by test
73), 38 in its second half (the law in every piece is `hemo`'s own test), 40 (H1, H2 and G4
as counts that must be 0: they are not 0 in this pattern, and the raised inner surface is not
carried), 42 (junctions of the places), 49 (replaced by 58 and by the reference test), 55
(replaced by the comparison in the report of work package I: the package's measuring
functions on the prototype's networks beside the measurers' numbers).
