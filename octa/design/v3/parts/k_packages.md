
## 9. Work packages: the port

### 9.0 How the port is cut

The prototype is 4,300 lines in ten files (`hashing.py`, `tissue.py`, `layers.py`, `plan.py`,
`beds.py`, `sprout.py`, `bedgrow.py`, `wire.py`, `field.py`, `assemble.py`), written to be
measured. The port puts its rules into the modules of 1.1, typed, checked and tested, on top
of the base (branch `wip/capillaries-base`, commit 6acab4b). `v3/port_map.md` lists every
function of the ten files with the function of the package that holds it, or the reason why
it is not ported.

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

**Waves.** A package is one branch on top of the base. Packages of one wave are built side
by side and merged together; a wave is merged when its own tests pass and the suite of the
base still does. Four builders can work in the first wave, three in the second, two in the
third and in the fourth.

| Wave | Packages | Merged when |
|---|---|---|
| 1 | A (the base amended), B (the grower), C (the reference harness), D (the plan of an eye) | tests 1 to 20, 24, 28 to 30, 62, 63; the substitution runs of B and D (below) |
| 2 | E (one bed from fields), F (what the beds read of an eye), G (the nerve fibre bed that is carried); C goes on | tests 21 to 23, 25, 26, 35 to 40; the substitution run of E |
| 3 | H1 (the wiring of a field), H2 (one field) | **the reference test R1 to R6 on three eyes**; tests 27, 31 to 34, 41 to 46 and 48 to 61 |
| 4 | K (the solve), I (calibration check and report) | test 47; the report runs and its tables are read by the owner |
| 5 | J (into the simulation, documentation) | tests 64, 65; the documents |

Three functions of A are used by everyone (`hash_u64` with a name as key, `rehash`,
`cell_names`, and the stream table). The builder of A commits `tissue.py` first. Until then
the others import the prototype's `hashing.py` through one line of their module, which
returns the same numbers for the same stream numbers (checked, `v3/checks/c04_layers.py`).

**Substitution: an early judge for the packages of the first two waves.** The prototype calls
most of its functions through their modules, so a test can put a function of the package into
the prototype's place and run the prototype: with `sprout.matern_seeds`, `lattice_sites`,
`grow`, `resolve_crossings`, `split_junctions`, `chains`, `faces` and `regress` replaced by
adapters round the functions of `beds` (B), with `field.grow_bed` replaced by an adapter
round `beds.grow_bed` (E), with `field.eye_plan` replaced by the plan of the package with the
reference draws (D), with `wire._no_blood` replaced by `wiring.dead_branches` (H1) and with
every function of `hashing` replaced by `tissue`'s (A), the prototype must still save the
reference network of the eye (R2 to R5 of 8.1). An adapter translates arguments and results
and holds no rule. The functions inside `field.build` (the fields of F, the places of H1) are
closures and cannot be replaced; they are held by the stage records, and at the latest by the
reference test of wave 3.

### 9.1 What replaces the prototype's `hashing.py`, `tissue.py` and `layers.py`

These three files are what the base built anew before the pattern stood. Where the package
returns something else than the prototype did, the port has to know it.

| Prototype | Package | Where they differ in what they return |
|---|---|---|
| `hashing.mix`, `as_u64`, `u01`, `normal` | private parts of `tissue.hash_u64`, `hash01`, `hash_normal`; `tissue.rehash` is `mix` on names | nothing |
| `hashing.seed_key(seed)` | `tissue.seed_key(seed)` | the same number; the package refuses a seed that is no whole number from 0 up |
| `hashing.hash_u64(key, stream, *names)`, `hash01`, `hash_normal` | `tissue.hash_u64(key, stream, *keys, any_stream=False)`, `hash01`, `hash_normal` | the same numbers for the same stream number (checked). The package refuses a stream number that `STREAMS` does not hold unless `any_stream` is set, refuses a key that is no whole number, and today refuses an array as `key` (amended by A) |
| `hashing.cell_names(x, y, pitch)` | `tissue.cell_names(x, y, pitch=0.001)` (new) | nothing: floor(x / pitch) as int64 |
| `hashing.Noise(key, stream, wavelengths, waves, components)`, called with (x, y, component) | `tissue.waves(key, stream, lengths, count, component=c)` once per component, and `tissue.noise(xy, field)` | the same waves by the same hashes ((c, n, 0) wavelength, (c, n, 1) direction, (c, n, 2) phase); the wave vector by another formula (6.1), equal to about 1e-16 of its size; `noise` takes an (n, 2) array of places and returns one number per row |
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
| `field.outline(eye, seed, extra_um, spacing, wobble)` | `Layers.inner_edge(extra_um, spacing)` (new, A) | the same polygon for the same traits and the same ring noise (to be shown by test 5 and by the stage records); the phase of its points is the trait `ring_phase` |
| `layers.pit_metrics(eye)` | not ported | the pattern does not use it; the measurements of the pit are `capillary_anatomy`'s |
| the depth of a drawn vessel, written out in `field.build` | `Layers.vessel_depth(x, y, radius, vtype)` | equal off the nerve head but within 0.3 mm outside its rim, where the package lets a thin vessel sink over `large_from_disc` = 0.3 mm and the prototype in one step (about 200 rows of an eye, up to 0.28 mm; none in the box of a 3 mm field at the fovea). The package refuses a radius above 0.2 mm |
| `beds.icp_density`, `beds._piecewise`, the falls and the fill-in in `field.build` (`rise`, `far_from_fovea`) | `Layers.bed_length(bed, x, y)` (amended by A: the power of the fill-in) | to be shown equal for equal traits by test 6 and the stage records |
| `beds.fibre_direction(x, y, eye)` | private in `nerve_fibre` (3.6, item 3) | nothing. It is not `Layers.fibre_axis`, which is another rule (version 2's) and returns an angle in [0, pi) |

### 9.2 The packages

Sizes are lines of package code without tests, estimated from the prototype's lines for the
same rules and from what typing, checks of arguments and docstrings added to the modules of
the base (about a half). "Days" are days of one builder who has this text and the prototype
open, tests included.

**A. The base amended** (wave 1)

- *Files*: `retina/tissue.py`, `retina/layers.py`, `retina/interchange.py`,
  `vnv/capillary_anatomy.py`, their four test files, `docs/model.md` (section 12 where it
  names streams, roles and the defaults that change).
- *Sections*: 1.1 (what the port changes in the built modules), 1.3 (roles, `pathway`), 2.2,
  2.4 item 3, 6.1, 7 (the rows and their words).
- *Ported from the prototype*: `hashing.py` whole (table above); `field.outline`; the power
  of the fill-in and the two blends from `field.build` (`rise`, `depth_one`, the weights in
  `depth_svp` and `icp_node_depth`).
- *Public functions*: `tissue.hash_u64/hash01/hash_normal(key: np.uint64 | np.ndarray, stream:
  int, *keys, any_stream: bool = False) -> np.ndarray`; `tissue.rehash(names: np.ndarray) ->
  np.ndarray`; `tissue.cell_names(x, y, pitch: float = 0.001) -> tuple[np.ndarray,
  np.ndarray]`; `tissue.waves(key, stream, lengths, count=24, component: int | None = None)`;
  `tissue.STREAMS`; `Layers.inner_edge(extra_um: float = 0.0, spacing: float = 0.032) ->
  np.ndarray` ((n, 2)); `Layers.ring_noise(x, y)`, `Layers.depth_noise(bed, x, y)`,
  `Layers.single_sheet(x, y)`, `Layers.blend(bed, x, y)`, all `-> np.ndarray`;
  `Layers.bed_length` with `rise_power`; `interchange.ROLES`, `ROLE_KINDS`, `ROLE_BEDS`,
  `TREE_ROLES`, `PATHWAY_ROLES`, `RING_ROLE` by the table of 1.3; `capillary_anatomy.TARGETS`.
- *Tests*: 1 to 12, 62, 63; the substitution of `hashing` by `tissue` in the prototype.
- *Needs*: nothing.
- *Size*: about 250 lines changed or added in the four modules and as many in their tests.
  The roles are read by name in most of the measuring functions of `capillary_anatomy.py`
  (3,453 lines), and tests of the base pin the old streams and roles: mechanical, and the
  larger half of the work. 2 days.

**B. The grower** (wave 1)

- *Files*: `retina/beds.py` (new), `tests/test_retina_beds.py` (new).
- *Sections*: 3.1, steps 2 to 8 and 9a to 9d; 6.3.
- *Ported from the prototype*: `sprout.py`: `GROW` (as the rule names of the appendix),
  `Occupancy` (`index`, `write`), `matern_seeds`, `lattice_sites`, `_rotate`, `_signed_angle`,
  `grow` with its inner functions (`blank`, `life_of`, `new_branch_time`, `wobble_turn`,
  `ensure`, `ensure_sprouts`, `candidates`, `fuse`, `second_wave`), `unique_edges`,
  `resolve_crossings`, `split_junctions`, `chains`, `faces`, `regress` (`blind_ends`). Not
  ported, because the values in force never open them: the turn towards a found vessel
  (`seek_cap_deg`, `link`), the branch along an inner edge (`rim_arrive_sin`, `rim_far`, the
  case `rim_ends` false), the turn back at a seam (`stop_turn_deg`, `stop_turn_share`),
  `start_spread`, `second_turn_deg`, `branch_room`, the mark `capture` of a fixed node and
  the mark `stays` of a tip (no caller sets either otherwise than by default), and the
  argument `hold_blind` of `regress` (no caller gives it).
- *Public functions*:
  `seeds(key: np.uint64, stream: int, box: Box, pitch: float, per_area: Field, hard: float,
  jitter: float = 0.45) -> dict[str, np.ndarray]` (x, y, i, j, rank);
  `lattice_places(key, stream, box, pitch, jitter=0.45) -> dict[str, np.ndarray]`;
  `grow(key: np.uint64, box: Box, fixed: dict[str, np.ndarray], tips: dict[str, np.ndarray],
  axis: Axis, barrier: Barrier, rules: dict[str, Any], second: dict[str, np.ndarray] | None =
  None, side_room: Field | None = None, can_dive: Mask | None = None, rim: Barrier | None =
  None, rise: Mask | None = None, stop: Mask | None = None) -> dict[str, np.ndarray]`: `fixed`
  has x, y, rank, port and the fixed vessels a, b; `tips` has node, name (uint64), hx, hy,
  across, free, arm, place; `second` has x, y, rank, name, hx, hy, far. The result has, per
  node: x, y, tip (the tip that made it, -1 for a fixed node), step (the step of that tip),
  made (the round); per piece, in the order of creation: a, b, tip, arm (it is an arm step);
  per tip: name, parent (the tip that it left as a branch, -1), born (the round), rank and
  how it ended (alive, fused, ended, left the plane, joined the bed above, unfused); the
  ends of the tips that left the plane (node, hx, hy) and of those that joined the bed above
  (node); the number of far places that the second wave made;
  `resolve_crossings(x, y, a, b, longest: float = 0.02, passes: int = 3) -> tuple[x, y, a, b,
  origin, count]` (origin: the piece that each piece of the result is a part of; count: the
  nodes made); `split_junctions(x, y, a, b, exempt: np.ndarray | None = None, passes: int =
  3)` with the same kind of result; `chains(n: int, a, b, hold: np.ndarray | None = None) ->
  tuple[strand of each piece, number of strands, degree of each node, end_a, end_b]` (the
  ends -1 for a ring without a junction); `faces(x, y, a, b) -> tuple[face on the left of
  each piece from a to b, face on its left from b to a, signed area of each face]` (positive:
  an enclosed mesh; negative: the outside of a connected part); `regress(x, y, a, b, held,
  fixed, rank, tiny: float = 6.0e-4, passes: int = 2) -> np.ndarray` (which pieces stay);
  `GROW_NAMES`, `BY_BED`, `rules(params: dict[str, Any], bed: int) -> dict[str, Any]`.
- *Tests*: 13 to 20, 24; the substitution of the eight functions of `sprout.py`.
- *Needs*: of A the three hash functions (a commit of its first day).
- *Size*: `sprout.py` has 922 lines, `grow` alone 530 in one function with nine inner ones.
  The port cuts `grow` into the steps of 3.1, each a private function on one state object:
  about 1,100 lines. The longest single piece of the port. 5 days.

**C. The reference harness** (waves 1 and 2)

- *Files*: `tests/reference/` (`sources.py`, `compare.py`, `record_stages.py`,
  `checksums.json`, `params.json`, `prototype/` with the copied files of 8.1),
  `tests/test_reference_prototype.py`; in the data directory, `capillary_reference/`.
- *Sections*: 8.1; 6.1 (what the prototype drew otherwise).
- *Ported*: nothing into the package. It wraps `layers.eye_traits`, `tissue.Noise`, the draws
  of `plan.eye_plan`, `beds._hash01` and `field._radial_capillaries` as the sources that are
  fed in, and it makes the stage records with a copy of `field.py`, `bedgrow.py`, `sprout.py`
  and `assemble.py` to which calls of `record(stage, ...)` are added at the borders of the
  stages and nothing else is changed (the copy is checked: its final tables are the saved
  networks, byte for byte).
- *What it provides* (test code): `reference_layers(seed: int, state: dict[str, Any]) ->
  Layers`; `ReferencePlan` (a subclass of `EyePlan`); `reference_nerve_fibre_bed(request:
  NerveFibreRequest) -> NerveFibreBed`; `compare(nodes, segments, meta, layer_grid, prefix:
  Path) -> Report` (R2 to R6; the first piece that differs); `stage_difference(record: Path,
  stage: str, **arrays: np.ndarray) -> str | None`; `substituted(seed: int, **functions:
  Callable) -> tuple[pd.DataFrame, pd.DataFrame]` (the prototype's run with functions
  replaced); `params.json`, the parameter values of the appendix as of this version, so that
  a default that is calibrated later does not break the reference.
- *Tests*: `compare` on the reference network against itself (equal), against a network of
  the prototype built again (equal) and against one with a piece moved by 1e-6 mm, a lumen
  changed by 1e-9 mm and a role changed (each found and named); `reference_layers` against
  the prototype's layers (`v3/checks/c04_layers.py` as a test); then R1 to R6.
- *Needs*: nothing for the records, `compare` and the substitution runner; A for
  `reference_layers`; D and G for the other two sources (wave 2).
- *Size*: about 700 lines of test code. The records are the fiddly part: `field.build` is
  one function of 950 lines whose stages are not functions. 4 days, over two waves.

**D. The plan of an eye** (wave 1)

- *Files*: `retina/wiring.py` (new: `EyePlan`, `eye_plan`, `DrawnRule`),
  `tests/test_retina_wiring.py` (new).
- *Sections*: 4 (the interface and the rule that is carried), 1.3 (the names of pathways),
  3.4 rule 3 and 3.2 step 13 for the three draws.
- *Ported from the prototype*: `plan.py`: `_depths`, `eye_plan` with its inner `covered`
  (the table, the children, the hand-over of flow to the terminals, twigs, kinds, the rule of
  cover, the beginnings of the collecting venules); `beds._hash01` and the two noises of
  `beds.STREAMS["warp"]`, as hashes. Not ported: the cache of plans (`lru_cache`; the caller
  keeps the plan), `vortex_weight` (read by nothing), `grow.grown` (the eye is given).
- *Public functions*: `class EyePlan` with `seed: int`, `layers: Layers`, `anat: dict[str,
  Any]`, `table: pd.DataFrame`, `pathways: pd.DataFrame`, `twig(terminal: int) -> np.ndarray`,
  `artery_on_top(x: np.ndarray, y: np.ndarray) -> np.ndarray` (bool), `warp(x, y) ->
  tuple[np.ndarray, np.ndarray]`, `course_draws(x, y) -> np.ndarray` ((n, 4));
  `DrawnRule = Callable[[pd.DataFrame, Layers], pd.DataFrame]`;
  `eye_plan(state: dict[str, Any], nodes: pd.DataFrame, params: dict[str, Any] | None = None,
  layers: Layers | None = None, drawn_rule: DrawnRule | None = None) -> EyePlan`, which is
  `EyePlan.of_eye` with the same arguments. The draws of the kinds and of the beginnings are
  taken through two methods of the plan (`_kind_draw`, `_begin_draws`), which the subclass of
  the reference test overrides.
- *Tests*: 28 to 30, the plan part of 34; the substitution of `field.eye_plan`.
- *Needs*: A (`tissue`, `Layers`). It reads eight entries of `fields.PARAMS`
  (`artery_fed_straight`, `venous_kinds`, `deep_cover`, `collecting_apart`,
  `collecting_from_terminal`, `artery_on_top`, `warp_lengths`, `crossing_cell`); until F
  lands it carries them in a dictionary of its own.
- *Size*: `plan.py` has 186 lines; about 350 with the class, the checks and the names. 2
  days.

**E. One bed from fields** (wave 2)

- *Files*: `retina/beds.py` (adds `Places`, `Bed`, `grow_bed`), tests in
  `tests/test_retina_beds.py`.
- *Sections*: 3.1, steps 1, 3 to 6 and 9e to 9j.
- *Ported from the prototype*: `bedgrow.py`: `LatticeField` (the reading on the lattice of 20
  um), `_ways`, `_gathered`, `grow_bed` with its inner `drive`. (`blend_axes` goes to F.)
- *Public functions*: `@dataclass Places`, `@dataclass(frozen=True) Bed` (1.1);
  `grow_bed(key: np.uint64, bed: int, box: Box, length: Field, depth: Field, barrier:
  Barrier, axis: Axis, places: Places, params: dict[str, Any], lumen: float, plateau: float,
  centre: tuple[float, float] | None = None, inner_limit: Callable[[np.ndarray], np.ndarray] |
  None = None, can_dive: Mask | None = None, rim: Barrier | None = None, rise: Mask | None =
  None, stop: Mask | None = None, warp: Field | None = None, node_depth: Callable | None =
  None) -> Bed`. `centre` and `inner_limit` (the radius of the inner edge in a direction)
  are given where the innermost vessels are to be marked (3.1, step 9h); `node_depth` is the
  rule of 3.2, step 8, for the intermediate bed and takes (x, y, a, b, strand, strand name,
  end_a, end_b, held).
- *Tests*: 21 to 23; the substitution of `field.grow_bed` where its adapter (between the
  prototype's `Net` and `Bed`) stays small; else the stage records.
- *Needs*: B, A.
- *Size*: `bedgrow.py` has 361 lines; about 500. 3 days.

**F. What the beds read of an eye** (wave 2)

- *Files*: `retina/fields.py` (new), `tests/test_retina_fields.py` (new).
- *Sections*: 3.2 steps 1 to 9, 3.3, 3.4, the second table of the appendix.
- *Ported from the prototype*: `beds.PARAMS` (as `fields.PARAMS`, flat), `beds._smoothstep`;
  `bedgrow.blend_axes`; `field.merged` (as `parameters`), `_inside`, `_crossings`; of
  `field.build` the inner functions `in_box`, `push` (the lowering at crossings),
  `depth_svp`, `depth_svp_clear`, `icp_node_depth`, `depth_dcp`, `polar`, `edge_barrier`,
  `disc_barrier`, `deepest`, `noise_axis`, `edge_axes`, `patch`, `svp_density`, `on_lattice`,
  `dip`, `sleeve_barrier`, `svp_stop`, `svp_barrier`, `svp_warp`, `av_axis`, `svp_axis_raw`,
  `exists`, `has_icp`, `inner_rim`, `inner_barrier`, `icp_axis_raw`, `dcp_axis_raw`,
  `below_exists`, and its lines on the pieces of the drawn vessels, their depth and their
  sleeves. Not ported: `depth_icp` (replaced by `icp_node_depth` in the prototype itself),
  `edge_sites` and `svp_rim` (called by nothing), `drawn_pieces` (the hook that section 4
  replaces by the plan).
- *Public functions*: `PARAMS`, `parameters(params: dict[str, Any] | None = None) ->
  dict[str, Any]`; `@dataclass(frozen=True) Drawn` with the arrays `x`, `y`, `depth`,
  `radius`, `vtype`, `row` (per node), `a`, `b`, `segment` (per piece), `sleeve` (per node, mm;
  0 without one), `on_twig` (per node), `crossings` (a table: x, y, artery_on_top);
  `drawn(plan: EyePlan, box: Box, params: dict[str, Any]) -> Drawn`; `class BedFields` with
  the methods of 1.1.
- *Tests*: 35 to 40.
- *Needs*: A, D.
- *Size*: about 550 lines of `field.py` become about 800. 4 days.

**G. The bed of the nerve fibre layer, the rule that is carried** (wave 2)

- *Files*: `retina/nerve_fibre.py` (new), `tests/test_retina_nerve_fibre.py` (new).
- *Sections*: 3.6 (the interface, the six requirements, the rule that is carried).
- *Ported from the prototype*: `field._radial_capillaries` with its inner `march`,
  `field.ndtri_clip`, `beds.fibre_direction`, `tissue.candidates` and `tissue.thin` (as
  hashes: 9.1), the three uses of `beds._hash01` (as hashes of the stream `nfl_capillary`).
- *Public functions*: `@dataclass(frozen=True) NerveFibreRequest`, `@dataclass(frozen=True)
  NerveFibreBed` (3.6); `radial_capillaries(request: NerveFibreRequest) -> NerveFibreBed`.
- *Tests*: 25, 26 (27 with H2).
- *Needs*: A; of D and F only the types `EyePlan` and `Drawn`, whose columns 3.6 names, so
  it can be built beside them.
- *Size*: about 150 lines of the prototype become about 300. 2 days. It is written to be
  thrown away when the text of 3.6 follows.

**H1. The wiring of a field** (wave 3)

- *Files*: `retina/wiring.py` (adds the functions below), tests in
  `tests/test_retina_wiring.py`.
- *Sections*: 5.1, 5.2 item 4, 3.2 steps 4 and 11.
- *Ported from the prototype*: of `field.build`: the class `Specials` (`add`, `link`,
  `sprout`, `arms`: as a private builder of `beds.Places`), `twig_places`, `spread` (rows
  kept apart), `place_sprouts`, `off` (the point beside a terminal), the chain of the ring
  and its leaving tips, `take_dives` (arrivals), the block of the collecting venules and of
  the landings; `wire.py`: `_no_blood` (as `dead_branches`, with a function of its own for
  the blocks in place of `networkx`), `prune_dead` (its record; the call is H2's),
  `tie_bare_tips`.
- *Public functions*:
  `superficial_places(plan: EyePlan, drawn: Drawn, fields: BedFields, params: dict[str, Any])
  -> tuple[Places, dict[str, Any]]`;
  `intermediate_places(plan, drawn, fields, arrivals: pd.DataFrame, params) -> tuple[Places,
  dict[str, Any]]`;
  `deep_places(plan, drawn, fields, arrivals: pd.DataFrame, pathways: dict[str, Any], params)
  -> tuple[Places, dict[str, Any]]`: the second result names, per pathway of the box, the
  places that are its own (its place of the intermediate bed, its hub, its landings, the
  beginning and the foot of its collecting venule), which the next call and 5.2 read;
  `dead_branches(n: int, a: np.ndarray, b: np.ndarray, may_go: np.ndarray, stays: np.ndarray,
  drawn_node: np.ndarray, vtype: np.ndarray, x: np.ndarray, y: np.ndarray, reach: float) ->
  tuple[np.ndarray, dict[str, Any]]` (the pieces that go; the record of 3.2, step 11);
  `bare_terminal_ties(terminals: pd.DataFrame, beds: dict[int, pd.DataFrame], lumen: float,
  params: dict[str, Any]) -> pd.DataFrame` (terminal, node, bed, role, radius; a terminal
  without a node in reach has node -1).
- *Tests*: 31 to 33; the substitution of `wire._no_blood`.
- *Needs*: D, E, F.
- *Size*: about 400 lines of the prototype become about 650. 4 days.

**H2. One field** (wave 3)

- *Files*: `retina/capillaries.py` (new), `tests/test_retina_capillaries.py`,
  `tests/test_retina_capillaries_rules.py`, the fixtures in `tests/conftest.py`.
- *Sections*: 3.0, 3.2 steps 10 and 12 to 14, 5.2 items 1 to 3, 5.3 (the lumens between
  beds), 1.1 (`check_field`, the layer model of an eye), 1.3 (tables, names, description,
  layer file), 6.2 (the refusal of a field that the halo cannot hold).
- *Ported from the prototype*: `field.build` as the order of a field, with its inner
  `lumen_at`, `above`, `tie_rises`, `tie_dives`, `chosen_nodes`, `bridges` and the vessels of
  a pathway; `assemble.py`: `courses` (with `displaced`), `tables`, `unsolved` (as a part of
  the description), `make` (as `network`), `save_layers` (as the layer grid). Not ported:
  `assemble.solve` with `without_blind_ends`, `pressures`, `regress` (the prototype's own
  solve, 5.4), `relative_viscosity` and `red_cell_speed` (built in `hemo` and in the
  format), the block of capillaries under an artery (off).
- *Public functions*: `PARAMS`, `parameters`; `eye_layers(state: dict[str, Any],
  layer_params: dict[str, Any] | None = None) -> Layers`; `check_field(state: dict[str, Any],
  centre: tuple[float, float], side: float, params: dict[str, Any]) -> float`;
  `network(state: dict[str, Any], nodes: pd.DataFrame, centre: tuple[float, float], side:
  float, params: dict[str, Any] | None = None, layers: Layers | None = None, plan: EyePlan |
  None = None, flow: bool = False, nerve_fibre_bed: Callable[[NerveFibreRequest],
  NerveFibreBed] | None = None) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any],
  dict[str, np.ndarray]]`. `network` is a sequence of private functions, one per step of 3.0,
  that take and return one build object, so that the reference test can stop after each
  (8.1). Until K lands, `flow=True` raises `NotImplementedError`.
- *Tests*: 27, 34, 41 to 46, 48, 49, 56 to 61; 50 to 55; the reference test R1 to R6.
- *Needs*: everything before it.
- *Size*: about 700 lines of the prototype become about 900, and the tests are the largest
  of the port. 6 days; the two halves of H can be taken by two builders once the signatures
  above stand.

**K. The solve** (wave 4)

- *Files*: `retina/capillaries.py` (the private function behind `flow=True`), tests in
  `tests/test_retina_capillaries.py`.
- *Sections*: 5.4 (the solve that the port carries).
- *Ported from*: the measurers' `round3/judging/anatomy_b/code/flow_solve.py`
  (`tree_pressures`, `pressure_at`, `demand_field`, the body of `main` for the roots, the
  inflows and the solve), on `hemo.conductance`, `hemo.path_sum` and `hemo.solve`. The
  prototype's own solve is not ported.
- *Public*: `network(..., flow=True)`; `meta["flow"]` as 5.4 lists it.
- *Tests*: 47; and, with the reference files present, the solve run on the prototype's
  saved networks of the three reference eyes (roles mapped by 1.3) gives, for every piece
  that is not drawn, the flow that the second measurement saved for that eye
  (`round3/judging/anatomy_b/work/flow/combined_600X_fovea3_flow.npz`: `segment`, `flow`,
  `pressure`; its record beside it as `.json`), to 1e-6 of the largest flow: the solve of
  the package is the solve that was measured. Work package C copies the three files into
  the reference directory.
- *Needs*: H2 for `network`; the function itself works on saved tables and can be written
  beside H.
- *Size*: about 300 lines. 2 days.

**I. Calibration check and report** (wave 4)

- *Files*: `vnv/capillary_report.py` (the command `vnv_capillary_report`), `setup.py`
  (`CONSOLE_SCRIPTS`), a section of `docs/validation.md`, `tests/test_vnv_capillary_report.py`.
- *Sections*: 7; 6.2 (the reach); 2.3.
- *What it does*, in this order, and says in its output: (1) the measuring functions of the
  package on the prototype's networks of eyes 6001 to 6008 beside the numbers of the second
  measurement, row by row; a difference is explained by the definitions or mended before
  anything else is read; (2) eight eyes of the package: the tables of section 7, with the
  reading of each row and no sum; (3) on each of them the reach (a halo of 0.6 mm against
  the default) and the cost on an idle machine; (4) the fields that nobody has built: the
  disc field, the temporal field, 6 mm, each with the rows that can be measured there (C3,
  C6, C7, H2, H5, K1); (5) pictures of a superficial slab and of a deep bed alone for the
  next panel. It changes no default. If (2) shows the eyes of the package off where the
  prototype's were on, it says which parameter the builders had set on which row (appendix),
  and the owner decides.
- *Tests*: the command starts (`tests/test_packaging.py`) and runs on a field of 1.2 mm
  with two eyes; no target is a threshold.
- *Needs*: H2; K for the rows F.
- *Size*: about 500 lines; the eight eyes take about 10 minutes of one core. 3 days.

**J. Into the simulation, documentation** (wave 5)

- *Files*: `components/` (an option of the observer that writes the networks of listed
  fields), `model_spec.yaml`, `setup.py`, `MANIFEST.in`, `docs/model.md`, `CLAUDE.md`,
  `README.rst`.
- *What it does*: configuration defaults generated from `layers.LAYER_PARAMS` and
  `fields.PARAMS`; the counts of tests and parameters in the documents; the known
  differences from real eyes (the rows of section 7 that are outside) in `docs/model.md`.
- *Tests*: 64, 65.
- *Needs*: everything.
- *Size*: about 200 lines of code and the documents. 2 days.

### 9.3 Sizes, cost, and what is not in the port

Package code in all: about 5,900 lines for the 4,300 of the prototype (which checks no
argument and has no report), about 700 lines of reference harness, and about as many lines
of tests as of code; 39 days of one builder by the sum of the packages, or about 20 working
days with the waves above (5, 4, 6, 3 and 2 days, by the longest package of each wave),
merging not counted.

Cost of a field (N1): 10 to 11 s and under 0.5 GB for 3 mm, 25 s and 0.7 GB for 6 mm, on four
cores at moderate load; the growth of the eye (about 22 s) and its plan come before, once per
eye. A field of 12 mm has a built box of 14.8 mm, 2.8 times the area of the 6 mm box: about
70 s and 2 GB if the cost goes with the area, which nobody has measured.

Not in the port, each with the place where it plugs in:

- **The text of 3.6** (the nerve fibre bed in sheets): a generator behind `NerveFibreRequest`
  that replaces `nerve_fibre.radial_capillaries` (G), with its own tests and test 50.
- **The decision of section 4** (the trees near the macula): a `DrawnRule`, or another
  function that returns an `EyePlan` (D); test 34 exercises the interface; a row that a rule
  makes needs a role (1.3).
- **A flow that is even** (5.4): open; whoever specifies it starts from the places of 5.1
  and from section 4.
- **The instrument model**: it reads the four files of 1.3 and is specified elsewhere.
