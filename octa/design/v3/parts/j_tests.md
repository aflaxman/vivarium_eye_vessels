
## 8. Tests

Three kinds of test hold the port. **The reference test** (8.1) holds the pattern of the
package against the prototype's networks, piece for piece. **The rules as tests** (8.2) hold
the three requirements of section 6 and the cost on eyes of the package. **The tests of the
modules** (8.3) hold each function against what its rule says. No target of section 7 is a
threshold of a test; where a test has a bound taken from a target (45, 53), the bound is wider
than the target and the test says what it is there to catch.

The numbers are version 3's own. 50 to 55 are the tests of 8.2; the others run through 8.3 in
the order of the modules. What became of each test of version 2 is listed at the end.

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
are held to the invariants only (test 60).

### 8.1 The reference test: the port against the prototype's networks

**What is compared.** For the eyes 6001, 6002 and 6003, the field of 3 x 3 mm at (0, 0) with
the margin 0.4 mm and the halo 1.0 mm, built by the package, against the network that the
prototype saved for that eye and field. The three reference networks have 155,275 / 143,623 /
138,471 pieces and 147,930 / 137,179 / 132,259 nodes.

**Where the reference files are.** Today in the working directory of the design, which a
restart of the machine can clear:
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/networks/`
holds, per eye, `eye600X_3mm_fovea_nodes.parquet` (x, y, depth, pressure),
`eye600X_3mm_fovea_segments.parquet` (a, b, radius, kind, bed, flow, speed, role, unit,
link), `eye600X_3mm_fovea.json` and `eye600X_3mm_fovea_layers.npz`, about 9 MB per eye;
`.../octa/round3/combined/cache/eye600X.pkl` holds the growth state and the node table of the
eye (11 MB each); `.../octa/round3/combined/proto/` is the code that made them. Work package C
copies the three networks, the three cached eyes and the ten core files of `proto/` into
`capillary_reference/` of the data directory of the package (`~/.cache/vivarium_eye_vessels`,
or `VEV_DATA_DIR`), with a file of their checksums that is kept in the repository
(`tests/reference/checksums.json`), and adds the stage records described below. The test is
skipped, with a message that names what is missing, where the directory is absent, and it
fails where a file is there with another checksum. Where the files are to live for good is a
question for the owner (10, question 6). Nothing that opens a dataset under a data-use
restriction travels with them: the ten core files open none.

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
   in the same file replaces what the prototype draws otherwise: the kind of a pathway and
   the two numbers of the beginning of a collecting venule (one number per tissue site from
   `default_rng([seed, 41011])` for arterial and `41012` for venous kinds; from `41013` first
   the directions of all sites, uniform in 0 to 2 pi, then their shares, uniform in 0.25 to
   1; a terminal without a site by its row number modulo the number of sites), `artery_on_top`, `course_draws` (the sine of the
   place, `beds._hash01`, with the salts 3 and 31 to 34) and `warp` (`tissue.Noise(seed,
   41120)`, two components). `eye_plan` is `EyePlan.of_eye`, which takes these draws from
   methods of the plan object (`_kind_draw`, `_begin_draws`); the test calls `of_eye` of the
   subclass, so that it replaces numbers and no rule.
3. *The bed of the nerve fibre layer*: the prototype's `_radial_capillaries`, wrapped as a
   `Callable[[NerveFibreRequest], NerveFibreBed]` and given to `network` as
   `nerve_fibre_bed`. The rule of `nerve_fibre.radial_capillaries` itself is therefore not
   under this test; tests 25 to 27 and 50 hold it.

4. *The parameters*: those of the appendix as of this version, pinned in a file of the test
   (`tests/reference/params.json`), so that a default that is calibrated later does not
   break the reference.

The prototype's code for these three is test code (`tests/reference/prototype/`, a copy of
its `tissue.py`, `layers.py`, `plan.py` and the two functions of `beds.py` and `field.py`
named above). It makes generators; the rule against generators is a rule for the modules of
the package (test 57).

**What must be equal, and to what tolerance.**

- R1. *The eye.* The node table that the package makes for the seed is the node table of the
  cached eye in all ten columns, bit for bit, and `state["pts"]` is equal (checked for eye
  6001 on the base, `v3/checks/c01_engine.py`). If this fails nothing after it can hold, and
  the cause is a change of the engine, not of the port.
- R2. *The same nodes.* The two networks have the same number of nodes, and every node of one
  has exactly one node of the other within 1e-9 mm in (x, y, depth). (Matching is by nearest
  neighbour, not by rounding, so that a last digit cannot break it.)
- R3. *The same pieces.* The two have the same number of pieces; every piece of one joins the
  matches of the two ends of a piece of the other (ends in either order), and no two pieces
  have one match.
- R4. *The same lumens.* Radius within 1e-12 mm for every matched piece.
- R5. *The same labels.* `kind` and `bed` equal; `role` equal after the mapping of 1.3
  (prototype 0 to 0 or 1, 1 to 2, 2 to 3, 3 to 7, 4 to 8, 5 to 6, 6 to 4, 7 to 5, 8 to 11, 9
  to 10, 10 to 9), where a drawn piece has role 1 exactly when its row lies on a twig other
  than its topmost row; the prototype's `unit` and the package's `pathway` cut the pieces that
  are not drawn into the same groups (two pieces share a `unit` of 0 or more exactly when
  they share a `pathway` of 0 or more).
- R6. *The same surfaces and the same description of the zone.* On the grid points that the
  two layer files share, the five boundaries from `z_nfl_gcl` to `z_opl_onl` agree, and the
  prototype's `z_rpe` is the package's `z_bm`, to the precision in which the reference file
  holds them; `avascular_zone.outline_mm` is the prototype's `avascular_zone_outline_mm` to
  1e-9 mm; the crossings are the same places with the same vessel on top.

Not compared, because the two differ by design: `flow`, `speed` and `pressure` (the
prototype's own solve is not carried, 5.4); `strand` (the prototype's `link` names a strand of
growth, the format a strand of the finished network, 1.3); `tree_node` and `tree_segment`
(the prototype's files have none; test 42); the order of the rows; the six surfaces that only
the package writes. One difference is allowed for and counted: the format saves a piece by
its middle rounded to 1 nm and the prototype by its middle as it is, so a piece whose middle
lies within 1 nm of the border of the saved square may be in one network alone (none is
expected; more than three in an eye fails).

**How exact the port can be.** Everything in the pattern is the same arithmetic on the same
numbers, with one known exception: `tissue.waves` computes a wave vector by another formula
and with the functions of the C library where the prototype used numpy's (6.1), which can
differ in the last digits. Such a difference moves a noise by about 1e-13 at 3 mm from the
fovea and a node by less than 1e-12 mm; it could change a choice only where a hash lies
within that of its threshold. So the networks
are expected equal to within the tolerances above, and equal to the last bit in most
columns. A difference larger than the tolerance is a difference of rules.

**How a builder finds the first piece that differs.** Two aids, both part of work package C.

1. *Stage records.* A script (`tests/reference/record_stages.py`) runs the prototype once per
   eye and stores, after each stage of 3.0, what the stage made, in a form that does not
   depend on any order: counts, and the rows sorted by their places. The stages: the drawn
   pieces with their depth; the sleeves (per drawn node); the pathways of the box with kind
   and beginnings; per bed (1, 2, 3): the places and their tips; the seeds; the places of the
   second wave that became far; the nodes made in each of the 24 rounds (place, and the name
   of the tip); the pieces after growth; after equal nodes and crossings; after regression;
   after the junctions of four; the lumen, the kind and the role of every piece; the depth of
   every node; the ends handed on; then the vessels between beds; the bed of the nerve fibre
   layer; the pieces taken out by the removal; the ties of bare terminals; the nodes after
   courses and waviness; the saved tables. `capillaries.network` is a sequence of private
   functions, one per step of 3.0, that take and return one build object (work package H2), so
   that the test can stop after each and hold it against its record; `beds.grow` returns, for
   every node, the round in which it was made and the name of its tip. The test reports the
   **first stage** whose record differs, and within it the first row in the order of (x, y)
   that has no partner within 1e-9 mm, with the bed, the round and the name of the tip.
   Because a round reads only what earlier rounds made (6.3), the first round that differs
   holds the cause.
2. *The final comparison says where.* On a failure of R2 to R5 the test prints the unmatched
   pieces by bed and role, the nearest unmatched piece to the fovea, and for lumens and
   labels the first ten pieces that differ with both values.

The stage records cannot be made without the prototype's code; they are made once, checked
by building the final network from the same run and comparing it with the saved one, and
stored with the reference files.

**What the reference test does not hold.** The package's own draws for traits, kinds,
crossings, courses, waviness and the candidates of the nerve fibre bed (they are new; test 58
pins them and work package I measures eight eyes with them); fields other than 3 mm at the
fovea; the flow.

### 8.2 The rules as tests (`tests/test_retina_capillaries_rules.py`)

50. **The same tissue in every field** (R1). On the eye of the fixtures: the small fixture in
    the fovea fixture (an odd centre); a field of 1.2 mm at (0, 0) in the fovea fixture
    (the same centre); and two fields of 1.5 mm at (-0.5, 0.2) and (0.6137, -0.4051), neither
    of which holds the other. Every piece of one field whose middle lies in what the other
    saves is a piece of the other: both ends equal to the last bit, the radius equal to the
    last bit, the same role, kind, bed, pathway, strand, `tree_node` and `tree_segment`. The
    bed of the nerve fibre layer is part of it; the layer grids are equal on the points they
    share; `outline_mm` is equal; flow is not compared. A failure names the first piece that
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
54. **The removal is bounded.** In every fixture, `meta["removed"]` says that the rule run on
    the graph of a box 0.3 mm smaller decides no piece of what is saved otherwise, and what
    is left standing on no way in what is saved is nothing or is listed with its place and
    its width (above 0.5 mm).
55. **A field that the halo cannot hold is refused.** With `halo` = 0.05, a field of 1 mm at
    (0.98, 0) raises `ValueError` (its saved square comes within 0.08 mm of the fovea and its
    built box does not hold the fovea; 6.2); with the default halo it is built.

### 8.3 The tests of the modules

**tissue** (`tests/test_retina_tissue.py`; built, changed by work package A)

1. `hash_u64`, `hash01`, `hash_normal` with the key of an eye and with an array of names as
   key: pinned numbers. For the stream numbers of 6.1 they are the numbers of the
   prototype's hashes (twenty values pinned in the test, taken with
   `v3/checks/c04_layers.py`).
2. `rehash` is the finaliser of 6.1 (pinned); `cell_names` floors (a place at -0.0004 lies
   in the cell -1), returns int64 and names a place alike wherever it stands in an array.
3. `waves` with a component: wavelengths between the two lengths; the first three waves of
   (key of seed 6001, stream `axis`, component 0) are the prototype's (`hashing.Noise`) to
   1e-12 of their size, and `noise` at five places within 3 mm of the fovea is the
   prototype's to 1e-10.
4. `STREAMS` holds the names and numbers of 6.1, each number once, and none of the 42 names
   that are struck; the module makes no generator (built).

**layers** (`tests/test_retina_layers.py`; built, changed by A)

5. `inner_edge`: the number of its points is the rule's (2.4, item 3b); at every point the
   inner retina has the local thickness of item 3c to 1e-6 mm wherever the cap does not act;
   read as lines, `inner_edge(32, 0.042)` lies outside `inner_edge(2, 0.040)` and that
   outside `inner_edge(0, 0.032)` in 720 directions of 20 eyes.
6. `bed_length` with `rise_power`: at a place where the share g is 0.5 and F is 0 the length
   is the plateau times 0.5 to the power of the bed; it is the plateau where F is 1.
   `bed_depth(1)` is (1 - `blend(1)`) x `single_sheet` + `blend(1)` x its sheet to 1e-15.
7. `ring_noise` and `depth_noise` are what the model reads: a subclass whose `ring_noise` is
   0 has `zone_outline` equal to `zone_radius`; one whose `depth_noise(3)` is 0 has
   `bed_depth(3)` = `z_inl_opl` - 1 um.
8. `TRAITS` has no `lattice_angle`; `ring_phase` lies in [0, 1) and turns the points of
   `inner_edge` round the outline.
9. The thicknesses and boundaries of seed 11 at 1,000 pinned places are the same to the last
   bit before and after the amendments (they change no thickness); the built tests of the
   layer model pass with the new defaults, the pinned numbers of `bed_length` measured again.

**interchange** (`tests/test_retina_interchange.py`; built, changed by A)

10. `ROLES`, `ROLE_KINDS`, `ROLE_BEDS`, `TREE_ROLES` are the table of 1.3; `validate` refuses
    a piece whose kind or bed is not its role's, by the name of the rule and the first row.
11. `pathway`: -1 or a number from 0 up on the roles 1 to 6; -1 on the roles 0 and 7 to 11; a
    table that breaks it is refused.
12. A hand-made network with a piece of every role comes back from `save` and `load` bit for
    bit; a network with a piece of the ring and no `outline_mm` is refused (built).

**beds** (`tests/test_retina_beds.py`; new, work packages B and E)

13. `seeds` and `lattice_places` of a box are those of a larger box that fall into it, with
    the same cells, places and ranks, for a density that falls from 180 to 5 per mm2 across
    the box, as far as they lie farther from the border of the smaller box than the largest
    gap. On a uniform density of 180 per mm2 no two seeds are nearer than `hard` /
    sqrt(180) mm.
14. `grow` on a square without places, barrier or axis, with a uniform length asked: the
    nodes and pieces of a box are those of a box 1 mm larger on every side, in the part of
    the smaller box that lies more than 0.9 mm inside it, to the last bit, and any two of
    them were made in the same order in both.
15. `grow` with a barrier: no node lies where the barrier is 1 or more, but for nodes within
    the free steps of a tip and the fixed nodes. With a seam through the square: no piece
    crosses the seam, and every tip that ended at it is recorded as ended or fused.
16. A tip that reaches its life where the bed below stands ends as "left the plane" and its
    end is among `dives`; where the bed below does not stand it goes on; a bed whose rules
    have no `dive` has no such end.
17. `resolve_crossings`: two pieces that cross get one node at the crossing (to 1e-12 mm)
    and are four pieces; ten chains across ten chains, each of pieces of 10 um and 25 um
    apart, get their 100 nodes, and no two pieces of the result cross; a piece that three
    others cross has its three nodes after two passes (a piece is cut once in a pass); the
    count returned is the number of nodes made.
18. `split_junctions`: a star of five pieces becomes junctions of three; an exempt node keeps
    its pieces; the result is the same set of places and pieces when the nodes are given in
    another order.
19. `chains` on a ladder, on a ring without a junction (one strand) and with held nodes
    (which cut strands); `faces` on a grid of 3 x 3 squares: nine faces of the known area and
    the outer one.
20. `regress`: a blind end goes back to its junction; a held end stays; a face of 500 um2
    loses its longest strand that is no bridge and whose two junctions keep three strands,
    and a face of 700 um2 keeps all; of two strands of one length the one with the least hash
    goes (pinned); a fixed vessel stays.
21. `grow_bed` on a square of 1.2 mm with one feeding and one draining place: every node with
    one piece is held; no junction of four or more off the places; the factor of a lumen is 1
    farther than 0.30 mm along the bed from every place, and along a way to the draining
    place no piece is narrower in its factor than the pieces that drain into it.
22. The length per area that `grow_bed` leaves on a uniform square for 26.9, 23.6 and 21.7
    mm/mm2 asked with the rules of the three beds: three numbers that are measured once on
    the code that passed the reference test and pinned with +-3 %. The test catches a change
    of the grower; the numbers are no targets (the drives were set with places and sleeves
    present).
23. Names: the name of a piece is the hash of the 1 um cell of its middle as grown; the name
    of a strand the least of its pieces; two beds of one eye give different names for one
    place.
24. `beds` imports no module of the retina but `tissue`; a rule name that `GROW_NAMES` does
    not have raises `ValueError`.

**nerve_fibre** (`tests/test_retina_nerve_fibre.py`; new, work package G)

25. `radial_capillaries` returns a `NerveFibreBed` whose pieces join its own nodes only,
    whose joins name nodes of the request or a piece of it with a share in (0, 1), with roles
    of (10, 11, 2, 3), and whose `reach` is at most the halo less 0.15 mm.
26. The candidates of a tile are the same in every box (pinned for one tile); no capillary
    where the layer has 17.9 um or less, none within 0.5 disc radii of the centre of the
    disc; of two candidates that stay, neither lies inside the ellipse of the other with a
    lower mark; a capillary has at least 8 points and both ends joined or tied.
27. A generator that returns an empty bed gives a valid network without a piece of bed 0:
    the bed can be exchanged behind its interface.

**wiring** (`tests/test_retina_wiring.py`; new, work packages D and H1)

28. `eye_plan` on a hand-made tree (a stem that forks twice): terminals, twigs and their
    topmost rows; on a grown eye: the flows of the arterial rows add up at every fork to
    1e-12 of the flow and to *blood_flow* at the roots; no flow of a pathway is negative; no
    two pathways have one name.
29. On three grown eyes together: the venous kinds drawn have their shares within 0.04 of
    the table of 4, item 5, before the rule of cover, and 0.21 +- 0.04 of the arterial
    pathways are "I"; after the rule of cover every venous terminal lies within `deep_cover`
    of the terminal of a pathway whose kind holds D; every beginning of a collecting venule
    lies within `collecting_from_terminal` of its terminal.
30. No field enters the plan: `plan.table` and `plan.pathways` are the same bytes before and
    after two calls of `network` with that plan, and two plans of one eye are equal.
31. `dead_branches` on hand-made graphs: a loop between a node of an artery and a node of a
    vein stays; a branch on one node goes; a part joined to arteries only goes; an island
    goes; a loop on one node goes; a branch wider than the reach stays and is in the record.
    Where the graph library `networkx` is installed (`pytest.importorskip`), on the graph of
    the fovea fixture before the removal: the strands of the live block are those of
    `networkx.biconnected_components`.
32. `bare_terminal_ties`: a bare terminal with a node of bed 1 at 0.05 mm and a node of bed 2
    at 0.02 mm is tied to bed 1; without a node of bed 1 within 0.08 mm, to bed 2; of two
    nodes at one distance to the one of the smaller x; a terminal with no node in reach is
    listed and stays bare.
33. The places of the fovea fixture: none in a sleeve; a feeding and a draining place on
    twigs are at least `apart` from each other unless one is the last of its pathway; every
    landing lies farther than 0.10 mm from every draining place of the deep bed; the nodes of
    a collecting venule are at most 10 um apart and its radius rises to 0.5 x lumen x `v3` at
    the foot; a pathway whose terminal lies within 1.02 disc radii has the kind "S".
34. The interface of section 4: a `drawn_rule` that leaves out every row under 8 um of lumen
    gives a plan whose table lacks those rows and whose terminals and twigs are those of the
    table that is left, and `network` builds a valid field from it.

**fields** (`tests/test_retina_fields.py`; new, work package F)

35. `parameters`: a name that the dictionary does not have, a word for a number and a list
    of another length raise `ValueError`; every default is a number or a flat tuple of
    numbers. The import order of 1.1 holds: `wiring` does not import `fields`, and neither
    imports `capillaries`.
36. `drawn`: pieces of at most 12 um on the segments of the drawn table (1e-12 mm), in the
    order of 3.4, rule 1; the depth before crossings is `Layers.vessel_depth`; at a crossing
    with the artery on top the vein lies lower by both radii and 2 um at the crossing point,
    and the reverse with the vein on top; `artery_on_top` reads the same number for a
    crossing in two boxes.
37. Sleeves on the fovea fixture: a node of an artery of 20 um and more whose lower wall is
    within 30 um of the sheet and that lies more than 150 um outside the declared outline has
    a sleeve of its radius plus the clearance of the eye times 0.4 to 1.6; none on an artery
    of 12 um and less, on a twig of 15 um and less, on a vein, within 50 um of the outline.
38. Barriers: that of bed 1 is 1 or more inside the declared outline and inside 0.98 disc
    radii; those of beds 2 and 3 are 1 or more inside the declared outline + 15 um whatever
    the ragged edge says; a barrier is 0 farther than its band outside every edge.
39. `length` and `axis` read on the lattice of 20 um at absolute coordinates: two places of
    one cell read the same numbers, and a place reads the same numbers in two boxes.
40. `intermediate_depth`: every node lies between the two limits of 3.2, step 8, where the
    blend is 1; the level along a strand is the same whichever end is called the first; a
    strand changes its level within 25 um of a junction and nowhere else.

**capillaries** (`tests/test_retina_capillaries.py`; new, work package H2)

41. `validate` passes on every fixture; roles, kinds and beds as in 1.3.
42. The pieces of the roles 0 and 1 lie on the segments of the node table (1e-9 mm) with its
    radii, carry `tree_node` and `tree_segment`, and cover all of the length of the drawn
    table in what is saved; role 1 exactly on twigs.
43. **Every vessel on a way.** In the fovea and the small fixture, with the network cut to
    the field proper: no blind end of a vessel that is not drawn, no part without a drawn
    vessel, no vessel on no way from a drawn artery to a drawn vein, no part joined to one
    side only, no terminal with nothing at it (H9 and E1 as counts that must be 0, by the
    measuring functions of `capillary_anatomy`); in what is saved, no node farther than 0.02
    mm inside the saved square has one piece, but for the terminals and the roots of the
    node table.
44. **The ring** (fovea fixture): the pieces of role 8 are one closed chain; every node of it
    lies within 4 um of the declared outline (1.5 um outside it, and the waviness); no node
    of a piece that is not drawn lies more than 3 um inside the declared outline.
45. **The sleeve holds** (fovea fixture): beside its drawn arteries of 20 um and more the
    capillary length of bed 1 within 20 um of the wall is below a fifth of the plateau (the
    target is a tenth; the test is there to catch a sleeve that leaks), and beside its drawn
    veins the bed reaches half of its plateau within 10 um of the wall.
46. **Depth**: every node of bed 2 lies inside the thickness of the bed where the blend is 1;
    a vessel between beds lies between the depths of its two ends; no node lies above the
    inner surface less its radius; `z_ilm` is 0 at every grid point.
47. **Flow** (`flow=True` on the small fixture): the same nodes, pieces, lumens and labels as
    without it; every piece has a finite flow or belongs to a part that the description
    lists as not solved; at every node of a vessel that is not drawn, other than a root, the
    flows balance to 1e-9 of the throughput (F1); `speed` is the flow over the lumen;
    `meta["flow"]` has the entries of 5.4, the note among them.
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
    not require: the sources of `tissue`, `layers`, `beds`, `nerve_fibre`, `wiring`, `fields`
    and `capillaries` hold no `default_rng`, `RandomState`, `Generator` or `random` module,
    and no import of `networkx`.
58. **A pinned eye of the package.** For the small fixture: the hash of what is whole (the
    names of the strands, roles, beds, kinds, the pairs of nodes by their places rounded to 1
    nm) equals a pinned number, and places and lumens agree with a stored table to the
    tolerances of 1.2. It catches a change of the pattern in the draws that the reference
    test feeds in from outside (traits, kinds, crossings, courses, waviness, the candidates
    of the nerve fibre bed).
59. The layer grid holds the eleven surfaces in their order at every point, on whole
    multiples of 0.02 mm; the description has its fourteen keys, `removed`, `pathways`,
    `collecting_venules`, `crossings`; `outline_mm` is there exactly when a piece of the ring
    is saved.
60. **Fields that nobody has built.** `check_field` accepts the four standard fields of 1.1,
    a 6 mm field on the disc and a 12 mm field at the fovea, and raises `ValueError` for a
    field at (13, 3) and for a 12 mm field centred between fovea and disc. `network` of the
    disc-edge fixture and of the temporal fixture runs, passes `validate` and the tests 42
    and 46, writes `to_fine_edge`, has pieces of the beds 1 to 3, has no node of these beds
    more than 10 um inside 0.98 disc radii of the centre of the disc, has pieces of bed 0 in
    the disc-edge fixture, and its description lists the terminals that stayed bare. What these fields look like is for the report of
    work package I to measure; the test holds only that they can be built and are valid.
61. **A local change** (1.1, untested with the grown pattern): with a subclass of `Layers`
    whose `bed_length(3)` is 0 inside a disc of 0.3 mm, `network` runs, passes `validate`,
    and has no piece of bed 3 within 0.2 mm of the centre of that disc. If the pattern cannot
    meet this, the sentence of 1.1 that offers such a subclass is withdrawn with the test.

**targets** (`tests/test_vnv_capillary_anatomy.py`; built, changed by A)

62. Every measuring function reads the roles by their new numbers: on a synthetic network
    with one vessel of every role, capillaries are the roles 7 to 11, the ring is role 8, the
    drawn vessels are the roles 0 and 1.
63. `TARGETS` holds the rows of section 7 (H4 gone; A6, D6, E1, E3, F1, H1, H3, I3 in their
    new words; the rows of 7.2), each with its kind, and no target is marked as a condition
    of one design.

**the simulation and the package** (work package J)

64. `tests/test_packaging.py` as it is: every import of the new modules is a declared
    requirement, the report command starts; the configuration defaults of the component are
    generated from `layers.LAYER_PARAMS` and `fields.PARAMS`, and a name that neither has
    raises at setup.
65. A `simulate run` of a specification that asks for one field writes four files that
    `interchange.load` reads and `validate` passes.

**What became of the tests of version 2.** Built on the base and kept: 1 to 16 (tissue,
layers, hemo), 34 (as `interchange.validate` and here 41), 54 (the measuring functions on
synthetic networks). Kept under a new number: 35 (42), 36 and 37 (43), 39 (44), 44 (49), 45
(52), 46 and the first half of 38 (47), 41 (46), 47 (50), 48 (48), 50 (60), 51 (61), 52 (45),
53 (59 and K1 in the report), 30 (30), 28 (29), 29 (28), 26 (35); 11 and 5 are extended to
the new modules as 56 and 57. Struck with the rules they tested: 17 to 20
and 22 (the honeycomb and its sleeve of empty cells), 21 (sheets of the nerve fibre bed of
version 2's 3.6, which comes back with that text), 23 (the cut by flow), 24 (the outline that
vessels move), 25 (kinds of cells), 27, 32, 33 and 43 (the lattice of places and its ties),
31 (a node table in another order: the plan reads the order of its rows, 6.3), 38 in its
second half (the law in every piece is `hemo`'s own test), 40 (H1, H2 and G4 as counts that
must be 0: they are not 0 in this pattern, and the raised inner surface is not carried), 42
(junctions of the places), 49 (replaced by 58 and by the reference test), 55 (replaced by the
comparison in the report of work package I: the package's measuring functions on the
prototype's networks beside the measurers' numbers).
