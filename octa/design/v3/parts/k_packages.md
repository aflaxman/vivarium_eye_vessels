
## 9. Work packages: the port

### 9.0 How the port is cut

The prototype is 4,303 lines in ten files (`hashing.py`, `tissue.py`, `layers.py`, `plan.py`,
`beds.py`, `sprout.py`, `bedgrow.py`, `wire.py`, `field.py`, `assemble.py`), written to be
measured. The port puts its rules into the modules of 1.1, typed, checked and tested, on top
of the base (branch `wip/capillaries-base`, commit 6acab4b). `v3/port_map.md` lists every
function of the ten files with the function of the package that holds it, or the reason why
it is not ported. Two things are ported from other code: the measuring functions of the
pattern and the solve from the code of the second measurement
(`round3/judging/anatomy_b/code`; work packages L and K), and the drawn table of section 4
from the prototype of its design (`macula/dissolve/proto/dissolve.py`; work package M).

A package is briefed with its entry in 9.2, the sections that the entry names, the rows of
`port_map.md` for the files it ports, and the public names of 1.1; the entry says what else
it needs.

**Three rules of the port.**

1. *The pattern is ported as it runs.* No rule is improved on the way. A builder who finds a
   rule of the prototype wrong, or finds that this text and the code differ, ports the code,
   reports the difference, and leaves the decision to the owner: the reference test (8.1) is
   the judge of the port, and it can only judge a port that changes nothing.
2. *What nothing reads is not ported.* The appendix lists the names of the prototype's
   parameters that are read by nothing, and the code that only they open (0.2, items 2 to 4);
   `port_map.md` lists the functions that nothing calls.
3. *A generator of random numbers and a sine of a place are not ported.* Each becomes a hash
   of 6.1. The numbers of the prototype are kept as test code and fed in by the reference
   test (8.1).

**Where this text departs from the code all the same**, each a decision of this text and each
without effect on the three networks of the reference test:

- the distance rho of the rules of the fovea is a number of the eye where the code has the
  constant 1.3 mm (3.2, step 1);
- a thin drawn vessel at the rim of the disc sinks over `large_from_disc` = 0.3 mm where the
  code has a step (`Layers.vessel_depth`, built; 9.1);
- names are hashes where the code counts: the strand of a vessel between beds, a pathway,
  the pieces and joins of a radial capillary (1.3, 3.6);
- a terminal without a tissue site is named by the node of the segment on which it lies,
  never by a row number (1.3; section 4);
- `side_room` of `beds.grow` is required: the code's two fixed distances for a caller that
  gives none (`branch_room`) are not carried (A.3);
- the layer grid lies on whole multiples of 0.02 mm, and the files are those of the format
  (1.3);
- the solve of flow is the measurers', not the prototype's own (5.4).

The role of the ring is no such place: step 9h of 3.1 is ported as it runs, with the grown
capillaries that it marks where a chain is short, and a question for the owner (10).

**Waves.** A package is one branch on top of the base. Packages of one wave are built side
by side and merged together; a wave is merged when its own tests pass and the suite of the
base still does. No two packages of a wave write one file. From wave to wave a file changes
hands: `vnv/capillary_anatomy.py` with its tests goes from A to L, `beds.py` with its tests
from B to E, `wiring.py` from D to M, `capillaries.py` from H2 to K; and the parts of H1's
tests that read the fovea fixture are written when H2 has the fixture. Four builders can
work in the first wave, four in the second (and the builder of C goes on), two in the
third, three in the fourth.

| Wave | Packages | Merged when |
|---|---|---|
| 1 | A (the base amended, the parameters), B (the grower), C (the reference harness, first part), D (the plan of an eye) | tests 1 to 20, 24, 28, 29, the plan halves of 30 and 34, 35 (the dictionary), 62; the substitution run of B |
| 2 | E (one bed from fields), F (what the beds read of an eye), G (the nerve fibre bed that is carried), L (the measuring functions of the pattern); C goes on | tests 21, 23, 25, 26, 36 to 40, 63, 75; the substitution runs of D and E |
| 3 | H1 (the places of a field), H2 (one field) | **the reference test Q1 to Q6 on three eyes**; tests 22, 27, 30 to 34, 35 (the import order), 41 to 46, 48 to 61, 66; the substitution of `wire._no_blood` |
| 4 | K (the solve), M (the drawn table of section 4), I (calibration check and report) | tests 47, 67 to 74; the report runs and its tables are read by the owner |
| 5 | J (into the simulation, documentation) | tests 64, 65; the documents |

**The first commit of wave 1** is the builder of A's: `bed_params.py` with the whole second
table of the appendix, and in `tissue.py` the hash functions with a name as key, `rehash`,
`normal_of`, `cell_names` and the stream table. Everyone else builds on it, so that no
package carries a dictionary or a hash of its own. Until it is there (a day) the others
import the prototype's `hashing.py` through one line of their module, which returns the same
numbers for the same stream numbers (checked, `v3/checks/c04_layers.py`).

**Substitution: an early judge for the packages of the first two waves.** The prototype calls
most of its functions through their modules, so a test can put a function of the package into
the prototype's place and run the prototype: with `sprout.matern_seeds`, `lattice_sites`,
`grow`, `resolve_crossings`, `split_junctions`, `chains`, `faces` and `regress` replaced by
adapters round the functions of `beds` (B, wave 1), with `field.grow_bed` replaced by an
adapter round `beds.grow_bed` (E, wave 2), with `field.eye_plan` replaced by the plan of the
package with the reference draws (D; in wave 2, when C has `ReferencePlan`), with
`wire._no_blood` replaced by `places.dead_branches` (H1, wave 3) and with every function of
`hashing` replaced by `tissue`'s (A), the prototype must still save the reference network of
the eye (Q2 to Q5 of 8.1). An adapter translates arguments and results and holds no rule;
every adapter of a function that takes a box turns the box (9.1). The functions inside
`field.build` (the fields of F, the places of H1) are closures and cannot be replaced; they
are held by the stage records, and at the latest by the reference test of wave 3.

### 9.1 What replaces the prototype's `hashing.py`, `tissue.py` and `layers.py`

These three files are what the base built anew before the pattern stood. Where the package
returns something else than the prototype did, the port has to know it.

| Prototype | Package | Where they differ in what they return |
|---|---|---|
| a box, in every function that takes one (`Occupancy`, `matern_seeds`, `lattice_sites`, `LatticeField`, `candidates`, `field.build`, `prune_dead`, `save_layers`): (x0, y0, x1, y1) | `tissue.Box`: (x0, x1, y0, y1) | **another order.** A line ported as it stands (`box[2] / pitch`) reads y0 for x1, and no check catches it: a box about the origin read in the other order is a valid, empty box |
| `hashing.mix`, `as_u64`, `u01` | private parts of `tissue.hash_u64`, `hash01`, `hash_normal`; `tissue.rehash` is `mix` on names | nothing |
| `hashing.normal` | inside `tissue.hash_normal`; public as `tissue.normal_of` for names (new, A) | nothing: the normal quantile of (name >> 11) / 2^53 held within [2^-53, 1 - 2^-53]. The pattern calls it once outside a hash: the number of a strand is `normal(mix(name))` (3.1, step 9f) |
| `hashing.seed_key(seed)` | `tissue.seed_key(seed)` | the same number; the package refuses a seed that is no whole number from 0 up |
| `hashing.hash_u64(key, stream, *names)`, `hash01`, `hash_normal` | `tissue.hash_u64(key, stream, *keys, any_stream=False)`, `hash01`, `hash_normal` | the same numbers for the same stream number (checked). The package refuses a stream number that is no value of `STREAMS` unless `any_stream` is set, refuses a key that is no whole number, and today refuses an array as `key` (amended by A: an array of uint64 is taken and broadcast) |
| `hashing.cell_names(x, y, pitch)` | `tissue.cell_names(x, y, pitch=0.001)` (new) | nothing: floor(x / pitch) as int64 |
| `hashing.Noise(key, stream, wavelengths, waves, components)`, called with (x, y, component) | `tissue.waves(key, stream, lengths, count, component=c)` once per component, and `tissue.noise(xy, field)` | the same waves by the same hashes ((c, n, 0) wavelength, (c, n, 1) direction, (c, n, 2) phase); a `Noise` made without components has one, component 0; the wave vector by another formula (6.1), equal to about 1e-16 of its size; `noise` takes an (n, 2) array of places and returns one number per row |
| `hashing.STREAMS` | `tissue.STREAMS` | the numbers are kept, ten names change (6.1: `seeds_svp`, `seeds_icp`, `seeds_dcp` to `seeds_1`, `seeds_2`, `seeds_3`; `prune` to `rank`; `lumen_noise` to `ripple`; `density_noise` to `patch`; `vortex` to `collecting`; `wave2` to `second_wave`; `ring_lumen` to `ring`; `planes` to `levels`); `inlet` and `tie` are gone |
| `tissue.Noise(seed, stream, wavelengths, waves, components)` (a generator seeded with [seed, stream]) | `tissue.waves` and `tissue.noise` with a stream of 6.1 | **other numbers**: every noise that the prototype made with it (ring, depth, waviness, the sideways wave of a radial capillary) is another noise in the package, of the same wavelengths and variance. The reference test feeds the prototype's in |
| `tissue.candidates(seed, stream, box, per_mm2)` (Poisson points, a generator per tile of 0.25 mm) | private in `nerve_fibre`: hashed points per tile (3.6, item 1) | **other points**, the same density and the same marks in [0, 1); returns places, marks and the names (i, j, k) where the prototype returned places and marks |
| `tissue.thin(points, marks, ...)` (the one-pass rule of the ellipse) | private in `nerve_fibre` | nothing but the order of its result, which is the order of the names |
| `tissue.settle`, `tissue.edge_mark` | not ported | nothing calls the first; the second only the mesh of the first round, which nothing calls |
| `layers.eye_traits(seed, anat)` (a generator seeded with [seed, 41001]; a dict with `t_crit`, `pit_width`, `density`, `density_bed` (four), `lumen_um`, `free_zone_um`, `blood_flow_ul_min`, `outline_phase`, `hump_shift` (two), `vortex_bias` ...) | `Layers.traits` (hashes of the stream `traits`; the names of `layers.TRAITS`) | **other numbers** and three other definitions (2.3): density exp(0.10 z) for exp(0.08 z), the scale of the nerve fibre layer exp(0.07 z) for exp(0.10 z), lumen 6.5 exp(0.06 z) for 6.6 exp(0.06 z). The names differ: `lumen` for `lumen_um`, `free_zone` for `free_zone_um`, `blood_flow` for `blood_flow_ul_min`, `density_bed_0` to `density_bed_3` for the list, `hump_shift_superior` and `hump_shift_inferior` for the pair, `ring_phase` for `outline_phase`. `vortex_bias` has no trait: nothing read it |
| `layers.layers(x, y, eye)` (a dict of thicknesses and of the boundaries `z_nfl_gcl` to `z_opl_onl` and `z_rpe`) | `Layers.thickness(x, y)` and `Layers.boundaries(x, y)` | the six thicknesses and the five inner boundaries are equal to the last bit for equal traits (checked). The prototype's `z_rpe` is Bruch's membrane, the package's `z_bm`; the package's `z_rpe` lies 0.25 of the distance from the external limiting membrane above it (22.7 um in the check), and the package has five boundaries more |
| `layers.inner_thickness(x, y, eye)` | `Layers.inner(x, y)` | nothing |
| `layers.nfl_thickness`, `macular_layers`, `outer_thickness`, `pit_scale`, `_decline`, `_engine_outline` | private parts of `Layers` (built) | nothing in the inner retina; `_engine_outline` is `plexus.avascular_zone_radius` (equal, checked). `layers._variates` (the normal numbers of the generator) has no counterpart: a trait is a hash |
| `layers.zone_radius(theta, eye, t_crit_um=None, capped=True)` | `Layers.zone_radius(theta, extra_um=0.0)` | equal in 720 directions for an extra of 0, 2 and 32 um (checked). The package takes the extra thickness in um where the prototype took the whole thickness; it caps only for an extra of 0 or less, as the pattern called the prototype; it returns NaN in a direction in which the retina has no such thickness, where the prototype returned the end of its search |
| `field.outline(eye, seed, extra_um, spacing, wobble)` | `Layers.inner_edge(extra_um, spacing)` (new, A) | the same polygon for the same traits and the same ring noise (to be shown by the stage records and by Q6: the declared outline of the three reference eyes has 59, 72 and 68 points); the phase of its points is the trait `ring_phase` |
| `layers.pit_metrics(eye)` | not ported | the pattern does not use it; the measurements of the pit are `capillary_anatomy`'s |
| the depth of a drawn vessel, written out in `field.build` | `Layers.vessel_depth(x, y, radius, vtype)` | equal off the nerve head but within 0.3 mm outside its rim, where the package lets a thin vessel sink over `large_from_disc` = 0.3 mm and the prototype in one step (about 200 rows of an eye, up to 0.28 mm; none in the box of a 3 mm field at the fovea). The package refuses a radius above 0.2 mm |
| `beds.icp_density`, `beds._piecewise`, the falls and the fill-in in `field.build` (`rise`, `far_from_fovea`) | `Layers.bed_length(bed, x, y)` (amended by A: the power of the fill-in) | to be shown equal for equal traits by test 6 and the stage records. The package multiplies in another order and has the fall of the intermediate bed as exp(-x) where the prototype has the root of exp(-2x): equal but for last digits (8.1) |
| `field.build.svp_density`, `beds.icp_density` where the places of 5.1 read the fall and the fill-in of a bed alone | `Layers.fall(bed, x, y)`, `Layers.filled(bed, x, y)` (new, A) | fall_b and g_b of 2.2, the second before the power: the same numbers as the prototype computed from its own parameters |
| `beds.fibre_direction(x, y, eye)` | private in `nerve_fibre` (3.6, item 3) | nothing. It is not `Layers.fibre_axis`, which is another rule (version 2's) and returns an angle in [0, pi) |

### 9.2 The packages

Sizes are lines of package code without tests, estimated from the prototype's lines for the
same rules and from what typing, checks of arguments and docstrings added to the modules of
the base; they are lower ends (9.3). "Days" are days of one builder who has this text and the
prototype open, tests included.

**A. The base amended, and the parameters** (wave 1)

- *Files*: `retina/bed_params.py` (new), `retina/tissue.py`, `retina/layers.py`,
  `retina/interchange.py`, `vnv/capillary_anatomy.py` (the roles, the words of the rows of
  7.1 and `removed_share` only; L takes the file over in wave 2),
  `tests/test_retina_bed_params.py`
  (new) and the four built test files, `docs/model.md` (section 12 where it names streams,
  roles and the defaults that change).
- *Sections*: 1.1 (what the port changes in the built modules; the parameters), 1.3 (roles,
  `pathway`, the drawn pieces), 2.2, 2.4 item 3, 6.1, 7.1 (the rows and their words), the
  second table of the appendix.
- *Ported from the prototype*: `hashing.py` whole (table above); `beds.PARAMS` and
  `sprout.GROW` as the flat dictionary `bed_params.PARAMS` (appendix A.2 has every name with
  its default; A.3 the names that are not carried); `field.merged` as
  `bed_params.parameters`; `field.outline` as `Layers.inner_edge`; the power of the fill-in
  and the two blends from `field.build` (`rise`, `depth_one`, the weights in `depth_svp` and
  `icp_node_depth`).
- *Public functions*: `bed_params.PARAMS: dict[str, Any]` (numbers and flat tuples of
  numbers; a rule that differs between the beds is a tuple in the order superficial,
  intermediate, deep; a switch is 0 or 1; the entries of the drawn table are there from the
  start, with `stems` = 0 until M) and `bed_params.parameters(params: dict[str, Any] | None =
  None) -> dict[str, Any]` (a name that the defaults do not have, a value of another kind
  and a list of another length raise `ValueError`); `tissue.hash_u64/hash01/hash_normal(key:
  np.uint64 | np.ndarray, stream: int, *keys, any_stream: bool = False) -> np.ndarray` (an
  array of uint64 as key is broadcast with the keys; any other array raises `TypeError`; a
  stream that is no value of `STREAMS` is refused unless `any_stream`); `tissue.rehash(names:
  np.ndarray) -> np.ndarray`; `tissue.normal_of(names: np.ndarray) -> np.ndarray`;
  `tissue.cell_names(x, y, pitch: float = 0.001) -> tuple[np.ndarray, np.ndarray]`;
  `tissue.waves(key, stream, lengths, count=24, component: int | None = None)`;
  `tissue.STREAMS` by the table of 6.1; `Layers.inner_edge(extra_um: float = 0.0, spacing:
  float = 0.032) -> np.ndarray` ((n, 2)); `Layers.ring_noise(x, y)`, `Layers.depth_noise(bed,
  x, y)`, `Layers.single_sheet(x, y)`, `Layers.blend(bed, x, y)`, `Layers.fall(bed, x, y)`,
  `Layers.filled(bed, x, y)`, all `-> np.ndarray`, the four that take a bed raising
  `ValueError` for bed 0; `Layers.bed_length` with `rise_power`; `TRAITS` without
  `lattice_angle`; `interchange.ROLES`, `ROLE_KINDS`, `ROLE_BEDS` by the table of 1.3,
  `TREE_ROLES` = (0, 1), `PATHWAY_ROLES` = (1, 2, 3, 4, 5, 6), `RING_ROLE` = 8, and the check
  of `pathway` (-1 or a number from 0 up on the roles of `PATHWAY_ROLES`, -1 on the others);
  in `capillary_anatomy`: the roles by their new numbers, the rows A4, A6, D6, E1, E3, F1,
  G1, G3, G4, H1, H3 and I3 of `TARGETS` in the words of 7.1, H4 and J1 out of it, no row
  marked as a condition of one design, and `removed_share(net) -> float | None`, which
  returns `meta["removed"]["saved_share"]`.
- *Tests*: 1 to 12, 35 (the dictionary), 62; the substitution of `hashing` by `tissue` in
  the prototype.
- *Needs*: nothing.
- *Size*: about 400 lines changed or added in the four modules, 200 of `bed_params.py`, and
  as many in the tests. The roles are read by name in most of the measuring functions of
  `capillary_anatomy.py` (3,453 lines), and tests of the base pin the old streams and roles:
  mechanical, and the larger half of the work. 3 days.

**B. The grower** (wave 1)

- *Files*: `retina/beds.py` (new), `tests/test_retina_beds.py` (new).
- *Sections*: 3.1: step 2 (`seeds`), step 5 (`lattice_places`), step 6 as far as it is the
  state of a tip and the occupancy, steps 7 and 8, steps 9a to 9d; 6.3. (Which seeds become
  seeds of a bed, the tips of seeds and of places, the headings and distances of the second
  wave, and steps 9e to 9j are `grow_bed`'s: E.)
- *Ported from the prototype*: `sprout.py`: `GROW` (as the rule names of the appendix),
  `Occupancy` (`index`, `write`), `matern_seeds`, `lattice_sites`, `_rotate`, `_signed_angle`,
  `grow` with its inner functions (`blank`, `life_of`, `new_branch_time`, `wobble_turn`,
  `ensure`, `ensure_sprouts` with its `ext`, `candidates`, `fuse`, `second_wave`),
  `unique_edges`, `resolve_crossings`, `split_junctions`, `chains`, `faces`, `regress`
  (`blind_ends`). Every box is turned (9.1). Not ported, because the values in force never
  open them: the turn towards a found vessel (`seek_cap_deg`, `link`), the branch along an
  inner edge (`rim_arrive_sin`, `rim_far`, the case `rim_ends` false), the turn back at a
  seam (`stop_turn_deg`, `stop_turn_share`), `start_spread`, `second_turn_deg`, the two
  fixed distances of `branch_room` for a caller without `side_room`, the mark `capture` of a
  fixed node and the mark `stays` of a tip (no caller sets either otherwise than by
  default), and the argument `hold_blind` of `regress` (no caller gives it).
- *Public functions*:
  `seeds(key: np.uint64, stream: int, box: Box, pitch: float, per_area: Field, hard: float,
  jitter: float = 0.45) -> dict[str, np.ndarray]` (x, y, i, j, rank: every candidate that
  the clash leaves, those of the cells one beyond the box among them, in the order of (i,
  j));
  `lattice_places(key, stream, box, pitch, jitter=0.45) -> dict[str, np.ndarray]` (x, y, i,
  j, rank);
  `grow(key: np.uint64, box: Box, fixed: dict[str, np.ndarray], tips: dict[str, np.ndarray],
  axis: Axis, barrier: Barrier, rules: dict[str, Any], side_room: Field, second: dict[str,
  np.ndarray] | None = None, can_dive: Mask | None = None, rim: Barrier | None = None, rise:
  Mask | None = None, stop: Mask | None = None) -> dict[str, Any]`. `key` is the key of the
  bed. `fixed` has x, y, port and the fixed vessels a, b; `grow` gives a fixed node its rank
  itself (hash(key, place, its 1 um cell): 3.1, step 6). `tips` has node (the fixed node it
  leaves; the place of its birth is the place of that node), name (uint64), hx, hy, across
  (born across the axis), free, arm (steps). `second` has x, y, rank, name, hx, hy, far.
  `side_room(x, y)` is the distance in mm over which the side of a tip has to be free for a
  branch, `room` / D(p) of 7.6, before `grow` holds it to `room_least` and `room_most`;
  `grow` has no other knowledge of the length asked for. The result: per node `x`, `y`,
  `node_tip` (the tip that made it, -1 for a fixed node), `node_step` (the step of that
  tip), `node_round`; per piece, in the order of creation, `a`, `b`, `piece_tip` (-1 for a
  fixed vessel), `piece_arm` (it is an arm step); per tip `tip_name`, `tip_parent` (the tip
  that it left as a branch, -1), `tip_born` (the node), `tip_rank`, `tip_end` (0 alive, 1
  fused, 2 ended, 3 unfused, 4 left the plane, 5 joined the bed above); `dive_node`,
  `dive_hx`, `dive_hy` (the ends of the tips that left the plane, with their headings);
  `rise_node` (those that joined the bed above); `far_places` (the number that the second
  wave made, an int);
  `resolve_crossings(x, y, a, b, longest: float = 0.02, passes: int = 3) -> tuple[x, y, a, b,
  origin, count]` (origin: the piece that each piece of the result is a part of; count: the
  nodes made); `split_junctions(x, y, a, b, exempt: np.ndarray | None = None, passes: int =
  3)` with the same kind of result; `chains(n: int, a, b, hold: np.ndarray | None = None) ->
  tuple[strand of each piece, number of strands, degree of each node, end_a, end_b]` (the
  ends -1 for a ring without a junction); `faces(x, y, a, b) -> tuple[face on the left of
  each piece from a to b, face on its left from b to a, signed area of each face]` (positive:
  an enclosed mesh; negative: the outside of a connected part); `regress(x, y, a, b, held,
  fixed, rank, tiny: float = 6.0e-4, passes: int = 2) -> np.ndarray` (which pieces stay);
  `GROW_NAMES`, `BY_BED`, `rules(params: dict[str, Any], bed: int) -> dict[str, Any]` (the
  rules of one bed out of the flat dictionary; `beds` is given the dictionary and does not
  import `bed_params`).
- *Tests*: 13 to 20, 24; the substitution of the eight functions of `sprout.py`.
- *Needs*: the first commit of A.
- *Size*: `sprout.py` has 922 lines, `grow` alone 530 in one function with nine inner ones.
  The port cuts `grow` into the steps of 3.1, each a private function on one state object:
  about 1,100 lines. The longest single piece of the port. 5 days.

**C. The reference harness** (waves 1 and 2)

- *Files*: `tests/reference/` (`sources.py`, `compare.py`, `convert.py`, `record_stages.py`,
  `checksums.json`, `params.json`, `prototype/` with the copied files of 8.1),
  `tests/test_reference_prototype.py`; in the data directory, `capillary_reference/`.
- *Sections*: 8.1; 6.1 (what the prototype drew otherwise); 1.3 (the tables of the format,
  for the converter).
- *Ported*: nothing into the package. It copies the ten core files, `grow.py` and the
  `interchange.py` of the design kit; it wraps `layers.eye_traits`, `tissue.Noise`, the draws
  of `plan.eye_plan`, `beds._hash01` and `field._radial_capillaries` as the sources that are
  fed in; and it makes the stage records with a copy of `field.py`, `bedgrow.py`, `sprout.py`
  and `assemble.py` to which calls of `record(stage, ...)` are added at the borders of the
  stages and nothing else is changed (the copy is checked: its final tables are the saved
  networks, byte for byte). The records are made where `networkx` is installed. It copies
  the networks of the eyes 6001 to 6008 and the 6 mm field, the cached eyes 6001 to 6003,
  the three flow files and `report.json` of the second measurement, and `dissolve.py`, and
  writes their checksums.
- *What it provides* (test code): `reference_layers(seed: int, state: dict[str, Any]) ->
  Layers`; `ReferencePlan` (a subclass of `EyePlan` that overrides `_kind_draw`,
  `_begin_draws`, `artery_on_top`, `course_draws` and `warp`; 8.1);
  `reference_nerve_fibre_bed(request: NerveFibreRequest) -> NerveFibreBed`; `as_format(prefix:
  Path, state: dict[str, Any], nodes: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame,
  dict[str, Any]]` (a delivered network as tables of the format: 8.1); `compare(nodes,
  segments, meta, layer_grid, prefix: Path) -> Report` (Q2 to Q6; the first piece that
  differs); `stage_difference(record: Path, stage: str, **arrays: np.ndarray) -> str | None`;
  `substituted(seed: int, **functions: Callable) -> tuple[pd.DataFrame, pd.DataFrame]` (the
  prototype's run with functions replaced); `params.json`, the parameter values of the
  appendix as of this version with `stems` = 0, so that a default that is calibrated later
  does not break the reference.
- *Tests*: `as_format` of the three reference networks passes `interchange.validate` (with
  the roles of A) and finds every drawn piece again in the cached node table; `compare` on
  the reference network against itself (equal), against a network of the prototype built
  again (equal) and against one with a piece moved by 1e-6 mm, a lumen changed by 1e-9 mm
  and a role changed (each found and named); `reference_layers` against the prototype's
  layers (`v3/checks/c04_layers.py` as a test); then Q1 to Q6.
- *Needs*: nothing for the records, `compare`, the converter and the substitution runner but
  the roles of A; A for `reference_layers`; D and G for the other two sources (wave 2).
- *Size*: about 900 lines of test code. The records are the fiddly part: `field.build` is
  one function of 950 lines whose stages are not functions. 5 days, over two waves.

**D. The plan of an eye** (wave 1)

- *Files*: `retina/wiring.py` (new: `EyePlan`, `eye_plan`, `DrawnRule`, `every_row`),
  `tests/test_retina_wiring.py` (new).
- *Sections*: 4 (the interface; "What the plan makes of the drawn table"; the rule that
  draws every row), 1.3 (the names of terminals and pathways), 3.4 rule 3 and 3.2 step 13
  for the three draws.
- *Ported from the prototype*: `plan.py`: `_depths`, `eye_plan` with its inner `covered`
  (the table, the children, the hand-over of flow to the terminals, twigs, kinds, the rule of
  cover, the beginnings of the collecting venules); `beds._hash01` and the two noises of
  `beds.STREAMS["warp"]`, as hashes. Not ported: the cache of plans (`lru_cache`; the caller
  keeps the plan), `vortex_weight` (read by nothing), `grow.grown` (the eye is given). The
  plan reads the drawn table where the prototype reads the node table; with `every_row` the
  two are one.
- *Public functions*: `class EyePlan` with `seed: int`, `layers: Layers`, `anat: dict[str,
  Any]`, `table: pd.DataFrame` (x, y, parent, radius, vtype, site, node, segment, role,
  along, children, twig, flow in mm3/s), `pathways: pd.DataFrame` (terminal, vessel, kind,
  widened, flow, x, y, begin_x, begin_y, name; in the order of the rows of the terminals),
  `drawn_record: dict[str, Any]`, `twig(terminal: int) -> np.ndarray`, `artery_on_top(x:
  np.ndarray, y: np.ndarray) -> np.ndarray` (bool; called with the crossing point as it is
  computed), `warp(x, y) -> tuple[np.ndarray, np.ndarray]` (called with the place to which
  the waviness is added), `course_draws(x, y) -> np.ndarray` ((n, 4); called with the middle
  of the two ends as grown); the package rounds these places to cells inside the three
  methods. `DrawnRule = Callable[[pd.DataFrame, Layers, dict[str, Any]], pd.DataFrame]` with
  the contract of section 4 (it returns x, y, parent, radius, vtype, site, node, segment,
  role, along, flow, every row after its parent, and its record in `attrs["drawn"]`;
  `eye_plan` refuses a table that breaks it); `every_row(nodes, layers, params) ->
  pd.DataFrame`; `eye_plan(state: dict[str, Any], nodes: pd.DataFrame, params: dict[str,
  Any] | None = None, layers: Layers | None = None, drawn_rule: DrawnRule | None = None) ->
  EyePlan`, which is `EyePlan.of_eye` with the same arguments; with no rule given it takes
  `every_row` when the parameter `stems` is 0 and `drawn_table` (M) when it is 1, and until
  M is merged `stems` = 1 raises `NotImplementedError`. The draws of the kinds and of the
  beginnings are taken through two methods of the plan, which the subclass of the reference
  test overrides: `_kind_draw(self, vtype: np.ndarray, site: np.ndarray, row: np.ndarray) ->
  np.ndarray` (one number in [0, 1) per terminal) and `_begin_draws(self, vtype, site, row)
  -> tuple[np.ndarray, np.ndarray]` (per terminal the share in [0.25, 1) and the direction
  in radians); both read the name of the terminal (1.3), for which `eye_plan` has the
  private function that names a terminal by (vessel type, site) or by (vessel type, the 1 um
  cell of the node of its segment). `eye_plan` raises `ValueError` if two pathways of an eye
  come to one name.
- *Tests*: 28, 29, the plan halves of 30 and 34; the substitution of `field.eye_plan` (wave
  2, with `ReferencePlan`).
- *Needs*: the first commit of A (`tissue`, `bed_params`: it reads `stems`,
  `artery_fed_straight`, `venous_kinds`, `deep_cover`, `collecting_apart`,
  `collecting_from_terminal`, `artery_on_top`, `warp_lengths`, `crossing_cell`); `Layers`.
- *Size*: `plan.py` has 186 lines; about 400 with the class, the contract of a rule, the
  checks and the names. 2 days.

**E. One bed from fields** (wave 2)

- *Files*: `retina/beds.py` (adds `Places`, `Bed`, `grow_bed`), tests in
  `tests/test_retina_beds.py` (B's two files, taken over when wave 1 is merged).
- *Sections*: 3.1: step 1; of step 2 which candidates become seeds; steps 3 to 5 (the tips of
  seeds and of places, the places of the second wave with heading and distance); the order
  of step 6; steps 9e to 9j; 3.0 ("a node of a bed").
- *Ported from the prototype*: `bedgrow.py`: `_ways`, `_gathered`, `grow_bed` with its inner
  `drive`. (`LatticeField` and `blend_axes` go to F: `grow_bed` is given the length and the
  axis as they are read on the lattice.)
- *Public functions*: `@dataclass Places`, `@dataclass(frozen=True) Bed` (1.1; `Bed.a` and
  `Bed.b` as blood is meant to run, `Bed.factor`, `Bed.of_place`, `Bed.place_node`; lengths
  in mm); `grow_bed(key: np.uint64, bed: int, box: Box, length: Field, depth: Field, barrier:
  Barrier, axis: Axis, places: Places, params: dict[str, Any], lumen: float, plateau: float,
  centre: tuple[float, float] | None = None, inner_limit: Callable[[np.ndarray], np.ndarray] |
  None = None, can_dive: Mask | None = None, rim: Barrier | None = None, rise: Mask | None =
  None, stop: Mask | None = None, warp: Field | None = None, node_depth: Callable | None =
  None) -> Bed`. `key` is the key of the eye, `lumen` the capillary lumen of the eye in mm,
  `plateau` in mm/mm2. `centre` and `inner_limit` (the radius of the inner edge in a
  direction) are given where the innermost vessels are to be marked (3.1, step 9h, which is
  ported as it runs, for the superficial bed too); `node_depth` is the rule of 3.2, step 8,
  for the intermediate bed and takes (x, y, a, b, strand, strand name, end_a, end_b, held).
- *Tests*: 21, 23; the substitution of `field.grow_bed` where its adapter (between the
  prototype's `Net` and `Bed`) stays small; else the stage records. (22 is written in wave
  3.)
- *Needs*: B, A.
- *Size*: `bedgrow.py` has 361 lines; about 500. 3 days.

**F. What the beds read of an eye** (wave 2)

- *Files*: `retina/fields.py` (new), `tests/test_retina_fields.py` (new).
- *Sections*: 3.2 steps 1 to 9, 3.3, 3.4; 2.4 (a polygon read as a line).
- *Ported from the prototype*: `beds._smoothstep`; `bedgrow.LatticeField` and
  `field.build.on_lattice` (as the private `fields._Lattice`, through which
  `BedFields.length` and `BedFields.axis` read: the one owner of the reading on the lattice
  of 20 um), `bedgrow.blend_axes`; `field._inside`, `_crossings`; of `field.build` the inner
  functions `in_box`, `push` (the lowering at crossings), `depth_svp`, `depth_svp_clear`,
  `icp_node_depth`, `depth_dcp`, `polar`, `edge_barrier`, `disc_barrier`, `deepest`,
  `noise_axis`, `edge_axes`, `patch`, `svp_density`, `dip`, `sleeve_barrier`, `svp_stop`,
  `svp_barrier`, `svp_warp`, `av_axis`, `svp_axis_raw`, `exists`, `has_icp`, `inner_rim`,
  `inner_barrier`, `icp_axis_raw`, `dcp_axis_raw`, `below_exists`, and its lines on the
  pieces of the drawn vessels, their depth and their sleeves. Every box is turned. Not
  ported: `depth_icp` (replaced by `icp_node_depth` in the prototype itself), `edge_sites`
  and `svp_rim` (called by nothing), `drawn_pieces` (the hook that section 4 replaces by the
  plan), `beds.PARAMS` (A has it).
- *Public functions*: `PARAMS`, `parameters` (those of `bed_params`, given again);
  `@dataclass(frozen=True) Drawn` with the arrays, per node, `x`, `y`, `depth`, `radius`,
  `vtype`, `row` (its row of the drawn table; -1 for a point between two rows), `sleeve`
  (mm: the sleeve number (r + c) a b f of 3.3 on an artery, whether or not it counts as a
  sleeve, and 0 on a vein), `has_sleeve` (the number exceeds r + 2 um), `on_twig`; per
  piece `a`, `b`, `segment` (the row of the drawn table whose segment it is a part of); and
  `crossings` (a table: x, y, artery_on_top); the nodes in the order of 3.4, rule 1;
  `drawn(plan: EyePlan, box: Box, params: dict[str, Any]) -> Drawn` (`box`: the built box);
  `class BedFields(plan: EyePlan, drawn: Drawn, box: Box, params: dict[str, Any])` (`box`: the
  built box; it makes the padded box of it) with the methods of 1.1; `set_collecting(points:
  (k, 2), feet: (k, 2), swirl: (k,) in radians)`.
- *Tests*: 36 to 40 (37 on a hand-made plan until H2 has the fixture).
- *Needs*: A, D.
- *Size*: about 550 lines of `field.py` become about 800. 4 days.

**G. The bed of the nerve fibre layer, the rule that is carried** (wave 2)

- *Files*: `retina/nerve_fibre.py` (new), `tests/test_retina_nerve_fibre.py` (new).
- *Sections*: 3.6 (the interface, the six requirements, the rule that is carried); 3.0 ("a
  node of a bed": the request lists the nodes of the superficial bed without its places).
- *Ported from the prototype*: `field._radial_capillaries` with its inner `march`,
  `field.ndtri_clip`, `beds.fibre_direction`, `tissue.candidates` and `tissue.thin` (as
  hashes: 9.1), the three uses of `beds._hash01` (as hashes of the stream `nfl_capillary`).
  The names of pieces and joins are new (3.6, item 4).
- *Public functions*: `@dataclass(frozen=True) NerveFibreRequest`, `@dataclass(frozen=True)
  NerveFibreBed` (3.6); `radial_capillaries(request: NerveFibreRequest) -> NerveFibreBed`.
- *Tests*: 25, 26 (27 with H2).
- *Needs*: A; of D and F only the types `EyePlan` and `Drawn`, whose columns 3.6 and F name;
  it is merged with F.
- *Size*: about 150 lines of the prototype become about 300. 2 days. It is written to be
  thrown away when the text of 3.6 follows.

**L. The measuring functions of the pattern** (wave 2)

- *Files*: `vnv/capillary_anatomy.py`, `tests/test_vnv_capillary_anatomy.py` (A touches both
  in wave 1 and is merged before).
- *Sections*: 7 (all of it: the two readings, the rows of 7.2 and of 7.3), 5.1 (the
  measurers' words: collecting venule, inlet of the deep bed, draining place of the
  intermediate bed), 5.4 (a capillary by lumen and by role), 4 item 5 (the label cut).
- *Ported from*: the code of the second measurement, `round3/judging/anatomy_b/code`:
  `r2fields.py` (`loops`, `directions`, `local_order`), `r2graph.py` (`strand_table`,
  `junction_table`, `through_vessels`), `r2deep.py` (`collecting_venules`, `measure`),
  `r2wiring.py` (`ends_and_islands`, `both_sides`, `crossings_without_junction`),
  `r3third.py` (`crossings`, `part_crossings`, `part_between_beds`, `part_thickness`),
  `r3planes.py`, with what they share in `netlib.py`; `r3table.py` names, for every row of
  the measurers' table, the entry that it prints, and is where a builder confirms which
  function measures which row. That code reads the prototype's files; the functions of the
  package read a `Network` of the format.
- *Public functions*, each `(net: Network, ...) -> dict[str, Any]` or a table, as the
  functions of the base are, and each named in the `measured_by` of its row of `TARGETS`:
  one function for every row of 7.2 that is measured on a graph and that the base has none
  for: A10 (loops under 100 um2, which `loops` of the base leaves out), B4, E7, E8, H6, H7,
  H8, H9, L1, L2, L3, M1, M2, M3 (A8, A9 and D7 are read from `bed_lengths`,
  `lengths_by_eccentricity`, `avascular_zone` and `declared_zone` of the base, over eight
  eyes where the row asks it). Defined anew, because the roles that they read are gone:
  `collecting_venules`, `deep_bed_inflow` (E3, E4) and the function for E7 by the measurers'
  definitions of 5.1 (a collecting venule is a vessel of the bed label 4 labelled vein, of
  10 um and more, that touches a node of the deep bed; feet nearer than 40 um are one; an
  inlet is a vessel of the bed label 4 that touches such a node and is no collecting
  venule, sorted by what stands at its other end, by count and, where flow is solved, by
  flow); `first_beds` (E2), for which the measurers have no definition: an arterial pathway
  is superficial when a piece of bed 1 that is not drawn stands on its terminal or on a
  node of its twig, else intermediate when its arteriole between beds (role 4) ends on a
  node of bed 2, else deep when it ends on a node of bed 3 (**a proposal of this text: no
  network has been measured with it**). Changed: `bare_tips(net, reach: float = 0.0)`: a
  terminal is bare when no piece that is not drawn stands on its node; `terminal_ring`
  gives, beside what it gives today for the pieces of role 8, `chain_closed` (the pieces of
  role 8 hold a closed way of such pieces that winds once about the fovea) and `off_chain`
  (the pieces of role 8 that are not on it): D6; `capillary_flow` prints the capillaries by
  role and, beside them, by lumen (strands under 10 um between junctions). New for the rows
  of 7.3: `labelled(net) -> np.ndarray` (the drawn pieces of `label_um` and more by the cut
  of section 4, item 5, with the traits of `meta["anat"]["eye"]`), the function for G5
  (given the node table: the segments of 0.485 mm2 and more inside field and margin that
  are not in the network whole; the pieces of stems of 23.5 um and more), for G6 (pairs of
  drawn pieces of one kind that cross), for G7 (labelled length per area) and for G8
  (`circle_crossings` with a cut of lumen). `TARGETS` gets the rows of 7.2 but N1 and G5 to
  G8, each with its `kind`; the citation of ROSE-O stands in G1, G2 and G7.
- *Tests*: 63, 75; the three tests of the base that read cached networks of earlier
  generators stay as they are (they are skipped without their files).
- *Needs*: A (the roles). It needs no network of the package: every function is held to a
  network drawn by hand, and step (1) of the report of I holds them against the measurers'
  numbers on the prototype's networks.
- *Size*: about 900 lines and as many of tests. 5 days.

**H1. The places of a field** (wave 3)

- *Files*: `retina/places.py` (new), `tests/test_retina_places.py` (new). It does not touch
  `wiring.py`.
- *Sections*: 5.1, 5.2 item 4, 3.2 steps 4 and 11, 3.0 ("a node of a bed"), 1.3 (`removed`).
- *Ported from the prototype*: of `field.build`: the class `Specials` (`add`, `link`,
  `sprout`, `arms`: as a private builder of `beds.Places`), `twig_places`, `spread` (rows
  kept apart), `place_sprouts`, `off` (the point beside a terminal), the chain of the ring
  and its leaving tips, `take_dives` (arrivals), the blocks of the pathways of the box, of
  the venules and hubs of the intermediate bed, of the collecting venules and of the
  landings; `wire.py`: `_no_blood` (as `dead_branches`, with a function of its own for the
  blocks in place of `networkx`), `prune_dead` (its record; the call is H2's),
  `tie_bare_tips`.
- *Public functions*:
  `@dataclass(frozen=True) PathwayPlaces` (1.1): `terminal` (row of the drawn table),
  `vessel`, `kind` (as the field has it; it is what `meta["pathways"]` writes), `on_twig`
  (the rows that items 1 to 3 of 5.1 leave of its twig), and the indices into the places of
  a bed, -1 or () for none: `venule` and `hub` (intermediate), `begin`, `foot` and
  `landings` (deep);
  `superficial_places(plan: EyePlan, drawn: Drawn, fields: BedFields, params: dict[str, Any])
  -> tuple[Places, dict[int, PathwayPlaces]]` (the second result by the name of the
  pathway, for every pathway of the field);
  `intermediate_places(plan, drawn, fields, arrivals: pd.DataFrame, pathways: dict[int,
  PathwayPlaces], params) -> tuple[Places, dict[int, PathwayPlaces]]`;
  `deep_places(plan, drawn, fields, arrivals: pd.DataFrame, pathways: dict[int,
  PathwayPlaces], params) -> tuple[Places, dict[int, PathwayPlaces]]`; `arrivals` are the
  `dives` of the bed above (node, x, y, hx, hy); each call returns the dictionary with its
  own entries filled in, which the next call and 5.2 read; `deep_places` also calls
  `fields.set_collecting` with the draining places that it made (the nodes of the
  collecting venules, each with the foot and the swirl of its venule), so that the axis of
  the deep bed can be read (3.2, step 6);
  `dead_branches(n: int, a: np.ndarray, b: np.ndarray, may_go: np.ndarray, stays: np.ndarray,
  drawn_node: np.ndarray, vtype: np.ndarray, x: np.ndarray, y: np.ndarray, reach: float) ->
  tuple[np.ndarray, dict[str, Any]]`: `may_go` are the pieces that are not drawn and not of
  the bed of the nerve fibre layer, `stays` the pieces of that bed, and the graph is both;
  it returns the pieces that go and the record `strands`, `widest_branch_mm`, `left` (a
  mask over the pieces: left standing on no way because their branch is wider than the
  reach) and `left_length_mm`;
  `bare_terminal_ties(terminals: pd.DataFrame, beds: dict[int, pd.DataFrame], lumen: float,
  params: dict[str, Any]) -> pd.DataFrame`: `terminals` has node, x, y, vessel for the bare
  terminals of the box; `beds` has, per bed label 1 to 3, node, x, y of the nodes of the
  bed (no places) on which a piece that is not drawn stands after the removal; the result
  has terminal, node, bed, role, radius, a, b (as the tie runs), and node -1 for a terminal
  without a node in reach.
- *Tests*: 31 to 33 (their parts on the fovea fixture when H2 has it); the substitution of
  `wire._no_blood`.
- *Needs*: D, E, F.
- *Size*: about 400 lines of the prototype become about 650. 4 days.

**H2. One field** (wave 3)

- *Files*: `retina/capillaries.py` (new), `tests/test_retina_capillaries.py`,
  `tests/test_retina_capillaries_rules.py`, the fixtures in `tests/conftest.py`; the halves
  of the tests 30 and 34 that call `network`.
- *Sections*: 3.0, 3.2 steps 10 and 12 to 14, 5.2 items 1 to 3, 5.3 (the lumens between
  beds), 1.1 (`check_field`, the layer model of an eye), 1.3 (tables, drawn pieces, names,
  description, layer file), 6.2 (the refusal of a field that the halo cannot hold).
- *Ported from the prototype*: `field.build` as the order of a field, with its inner
  `lumen_at`, `above`, `tie_rises`, `tie_dives`, `chosen_nodes`, `bridges` and the vessels of
  a pathway; `beds.Net` (`__init__`, `add_nodes`, `add_links` as the private build object;
  `Net.finish` holds a rule, step 9 of 3.0: of two vessels between the same two nodes the
  one made first stays, a vessel from a node to itself goes); `assemble.py`: `courses` (with
  `displaced`; every vessel that is not drawn and is longer than 12.5 um in space is
  written in two pieces or more and takes the swing to the left of its first node: 3.2,
  step 13), `tables` with `unsolved` (a network without a solve has NaN in `flow`, `speed`
  and `pressure`), `make` (as `network`), `save_layers` (as the layer grid). Not ported:
  `assemble.solve` with `without_blind_ends`, `pressures` and `regress` (the prototype's own
  solve, 5.4), `relative_viscosity` and `red_cell_speed` (built in `hemo` and in the
  format), the block of capillaries under an artery (off), and the polygon of the innermost
  samples that the prototype wrote into its description (no reader).
- *Public functions*: `PARAMS`, `parameters` (those of `bed_params`, given again);
  `eye_layers(state: dict[str, Any], layer_params: dict[str, Any] | None = None) -> Layers`;
  `check_field(state: dict[str, Any], centre: tuple[float, float], side: float, params:
  dict[str, Any]) -> float` (1.1: `ValueError` for a field off the fine part; the room to
  its edge in mm); `network(state: dict[str, Any], nodes: pd.DataFrame, centre: tuple[float,
  float], side: float, params: dict[str, Any] | None = None, layers: Layers | None = None,
  plan: EyePlan | None = None, flow: bool = False, nerve_fibre_bed:
  Callable[[NerveFibreRequest], NerveFibreBed] | None = None) -> tuple[pd.DataFrame,
  pd.DataFrame, dict[str, Any], dict[str, np.ndarray]]`. `network` is a sequence of private
  functions, one per step of 3.0, that take and return one build object with one attribute
  per stage of 8.1 (`drawn`, `plan`, `fields`, `beds[1..3]`, `between`, `nerve_fibre`,
  `removed`, `ties`, `courses`), each None until its step has run; they are what the stage
  records are held against. It makes `meta["removed"]` of the record of `dead_branches`,
  with the check on the smaller box, for which it calls `dead_branches` again on the pieces
  that lie wholly in that box, and of the ties of bare terminals; `meta["drawn"]` of
  `plan.drawn_record`; `provenance` of `nodes.attrs["metadata"]` with tuples as lists and
  numpy numbers as numbers. Until K lands, `flow=True` raises `NotImplementedError`.
- *Tests*: 22, 27, the halves of 30 and 34, the fixture halves of 31, 33 and 37, 41 to 46,
  48, 49, 56 to 61, 66; 50 to 55; the reference test Q1 to Q6.
- *Needs*: everything before it; L for the counts of test 43.
- *Size*: about 700 lines of the prototype become about 900, and the tests are the largest
  of the port. 6 days; the two halves of H can be taken by two builders once the signatures
  above stand.

**K. The solve** (wave 4)

- *Files*: `retina/capillaries.py` (the private function behind `flow=True`),
  `tests/test_retina_capillaries_flow.py` (new).
- *Sections*: 5.4 (the solve that the port carries), 1.3 (`flow`, `speed`, `pressure`,
  `meta["flow"]`).
- *Ported from*: the measurers' `round3/judging/anatomy_b/code/flow_solve.py`
  (`tree_pressures`, `pressure_at`, `demand_field`, the body of `main` for the roots, the
  inflows, the solve and the largest imbalance), on `hemo.conductance`, `hemo.path_sum` and
  `hemo.solve`. What that code has and 5.4 says: the lengths of the segments of the trees
  are in the plane; a node on an artery and on a vein is a venous root; the grid is the
  centres of cells of 20 um counted from the corner of what is saved; the conductance is
  `hemo.conductance(...)` x `hemo.MMHG`. The trees of the solve are the kept segments, and
  the stems are solved with the beds (5.4): with every row drawn that is the measurers'
  solve as it is. The prototype's own solve is not ported.
- *Public*: `network(..., flow=True)`; `meta["flow"]` with the keys of 1.3; the flow of a
  kept piece of a vein is negative (it runs from b to a).
- *Tests*: 47; and, with the reference files present, the solve run on the prototype's
  saved networks of the three reference eyes as `as_format` (C) gives them gives, for every
  piece that is not drawn, the flow that the second measurement saved for that eye
  (`round3/judging/anatomy_b/work/flow/combined_600X_fovea3_flow.npz`: `segment`, `flow`,
  `pressure`; its record beside it as `.json`), to 1e-6 of the largest flow: the solve of
  the package is the solve that was measured. C copies the three files into the reference
  directory.
- *Needs*: H2 for `network`; C for the converter; the function itself works on saved tables
  and can be written beside H.
- *Size*: about 300 lines. 2 days.

**M. The drawn table** (wave 4)

- *Files*: `retina/wiring.py` (adds `drawn_table`), `retina/bed_params.py` (the default of
  `stems`), `tests/test_retina_drawn_table.py` (new), and the pinned table of test 58.
- *Sections*: 4 (all of it), 1.3 (roles 0 and 1, the drawn pieces, the name of a terminal,
  `drawn`), 3.3 and 3.4 as far as they name stems, 5.4 (the stems in the solve), 7.3.
- *Ported from*: `macula/dissolve/proto/dissolve.py`: `apply` (as `wiring.drawn_table`),
  `lumen_law`, `depths`. It returns the columns of the contract: `role` is 1 where the
  prototype's `stem` is true, `segment` its `origin`, `node` the row of the node table where
  a row stands at the node of that row and -1 elsewhere; the prototype's column `base` is
  not carried (nothing of the pattern reads it). Not ported: `_wave` and its three
  parameters (off in the design), `floor_lumens` (off), and `BED_PARAMS` (the design's
  numbers for landings, arms and the drive of the superficial bed: the need is carried in
  section 4, the numbers are not). The design ran on the snapshot of the bed generator;
  nothing else of its copy of the generator is ported, and the rule has not run on the
  pattern of this specification before this package.
- *Public functions*: `drawn_table(nodes: pd.DataFrame, layers: Layers, params: dict[str,
  Any]) -> pd.DataFrame` (the contract of `DrawnRule`; it reads `keep_um`, `keep_radii`,
  `stem_give`, `stem_tip_share`, `stem_piece`, `stem_least` of the parameters, the two
  calibre traits of `nodes.attrs["anat"]["eye"]` and the trait *lumen* of the layers, and
  writes its record to `attrs["drawn"]`: `rule`, `rows_of_the_node_table`, `rows_kept`,
  `stems`, `rows_of_stems`). `eye_plan` then takes it when `stems` is 1. Nothing else of the
  package changes for it: `fields.drawn` cuts every row of the drawn table, `places` reads
  its terminals and twigs, the format takes the role of a piece from its row, and the solve
  takes the kept segments for its trees.
- *What it does besides*: it runs the tests 41 to 46, 50 to 52 and 54 on the small fixture
  with `stems` 0 and 1; as its last commit it sets the default of `stems` to 1 and pins test
  58 again. Whether that commit waits until the drive of the superficial bed and the
  entries of a stem are set again (section 4) is a question for the owner (10); nothing
  else of the package waits for it. It sets no other number: the length of the superficial
  bed, the entries of a stem and the four start values of the rule are set on the tables
  that work package I prints with the drawn table, by the owner's decision.
- *Tests*: 67 to 74.
- *Needs*: D (the interface), H2 (`network`, the fixtures), C (`reference_layers`, the cached
  eyes and `dissolve.py` for test 74).
- *Size*: 238 lines of the design's prototype become about 300. 3 days.

**I. Calibration check and report** (wave 4)

- *Files*: `vnv/capillary_report.py` (the command `vnv_capillary_report`), `setup.py`
  (`CONSOLE_SCRIPTS`), a section of `docs/validation.md`, `tests/test_vnv_capillary_report.py`.
- *Sections*: 7; 6.2 (the reach); 2.3; 4 (what has to be set again with the drawn table).
- *What it does*, in this order, and says in its output: (1) the measuring functions of the
  package on the prototype's networks of eyes 6001 to 6008, as `as_format` (C) gives them,
  beside the numbers of the second measurement (`report.json`), row by row; a difference is
  explained by the definitions (role against lumen: 7) or mended before anything else is
  read; (2) eight eyes of the package, the seeds 2001 to 2008, each as 3 mm at the fovea and
  4 mm at (0.5, 0): the tables of section 7 with every row drawn, and again with the drawn
  table (the rows of 7.3), with the reading of each row and no sum; (3) on each of them the
  reach (a halo of 0.6 mm against the default) and the cost on an idle machine; (4) the
  fields that nobody has built: the disc field, the temporal field, 6 mm, each with the
  rows that can be measured there (C3, C6, C7, H2, H5, K1); (5) pictures of a superficial
  slab and of a deep bed alone for the next panel: projections of the pieces of one bed
  label as lines of their lumen, drawn by `dataset.rasterise`; they are no images of an
  instrument. It changes no default. If (2) shows the eyes of the package off where the
  prototype's were on, it says which parameter the builders had set on which row (appendix),
  and the owner decides.
- *Tests*: the command starts (`tests/test_packaging.py`) and runs on a field of 1.2 mm
  with two eyes; no target is a threshold.
- *Needs*: H2; L; C for step (1); K for the rows F; M for the tables with the drawn table.
- *Size*: about 500 lines; the eight eyes take about 20 minutes of one core with both
  tables. 3 days.

**J. Into the simulation, documentation** (wave 5)

- *Files*: `components/` (an option of the observer that writes the networks of listed
  fields), `model_spec.yaml`, `setup.py`, `MANIFEST.in`, `docs/model.md`, `CLAUDE.md`,
  `README.rst`.
- *What it does*: the observer takes `capillary_fields`, a flat tuple of numbers in threes
  (x and y of the centre, the side, mm), empty by default, and writes for the k-th field the
  four files `capillaries_seed<seed>_field<k>`; the two dictionaries are the sections
  `retinal_vasculature.layers` and `retinal_vasculature.capillaries`, with configuration
  defaults generated from `layers.LAYER_PARAMS` and `bed_params.PARAMS`. The shipped
  specification asks for no field, so its run and its files are what they are today. The
  counts of tests and parameters in the documents; the minutes of the suite; the known
  differences from real eyes (the rows of section 7 that are outside, and the declared
  misses of section 4) in `docs/model.md`.
- *Tests*: 64, 65.
- *Needs*: everything.
- *Size*: about 200 lines of code and the documents. 2 days.

### 9.3 Sizes, cost, and what is not in the port

Package code in all: about 7,400 lines as a lower end. Of them about 5,900 stand for the
4,303 lines of the prototype (3,389 of which are code; it checks no argument and has no
report), 900 are measuring functions, 300 the drawn table and 300 the solve. Why a lower
end: in the modules of the base a line of code comes with half a line of docstring, comment
and space (1.48 lines per line of code; 1.4 to 1.8 by module), their tests are 1.55 times as
long as the modules (1.0 to 3.2), and one line in five of `sprout.py`, `bedgrow.py`,
`field.py`, `wire.py` and `assemble.py` is longer than the 94 characters of the package. By
the first number alone the 3,389 lines of code come to 5,000 lines, before a line is
wrapped, typed or checked; and tests are to be reckoned at one to one and a half times the
code. The reference harness is about 900 lines of test code.

By the sum of the packages 49 days of one builder (A 3, B 5, C 5, D 2, E 3, F 4, G 2, L 5,
H1 4, H2 6, K 2, M 3, I 3, J 2), or about 21 working days with the waves above (5, 5, 6, 3
and 2 days, by the longest package of each wave), merging not counted.

Cost of a field (N1): 10 to 11 s and under 0.5 GB for 3 mm, 25 s and 0.7 GB for 6 mm, on four
cores at moderate load; the growth of the eye (about 22 s) and its plan come before, once per
eye, and the drawn table adds about a second per eye. A field of 12 mm has a built box of
14.8 mm, 2.8 times the area of the 6 mm box: about 70 s and 2 GB if the cost goes with the
area, which nobody has measured.

Not in the port, each with the place where it plugs in:

- **The text of 3.6** (the nerve fibre bed in sheets): a generator behind `NerveFibreRequest`
  that replaces `nerve_fibre.radial_capillaries` (G), with its own tests and test 50.
- **What has to be set again with the drawn table** (section 4): the drive of the
  superficial bed, the entries of a stem to the deeper beds, the four start values of the
  rule, and whether a stem with its branches is one pathway. Each is a parameter of
  `bed_params` or a line of `eye_plan`; M moves the rule and I prints the tables on which
  they are set.
- **Another rule for what is drawn**: a `DrawnRule`, or another function that returns an
  `EyePlan` (D); test 34 exercises the interface, and a row that a rule makes has a role
  and a segment (1.3).
- **A flow that is even** (5.4): open; whoever specifies it starts from the places of 5.1
  and from section 4.
- **The instrument model**: it reads the four files of 1.3 and is specified elsewhere.
