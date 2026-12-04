# Port map: every function of the prototype's ten core files, and where it goes

Beside `capillaries_spec_v3.md` (sections and work packages are its). The prototype is
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/proto/`:
ten core files, 4,303 lines (3,389 of them code). The package modules are under
`src/vivarium_eye_vessels/retina/`. A name with a leading underscore is private to its
module; "built" means that the function is on the base (commit 6acab4b) today.

How to read the last column: **the same** means the same result for the same arguments;
**other numbers** means that the package draws from a hash what the prototype drew from a
generator or from a sine of the place, so that the reference test has to feed the
prototype's numbers in (specification, 8.1); a reason after "not ported" says why nothing is
lost.

**A box has another order in the package.** Every function of the prototype that takes a box
takes (x0, y0, x1, y1): `Occupancy`, `matern_seeds`, `lattice_sites`, `LatticeField`,
`tissue.candidates`, `field.build`, `wire.prune_dead`, `assemble.save_layers`. The package
has `tissue.Box` = (x0, x1, y0, y1). A line ported as it stands (`box[2] / pitch`) reads y0
for x1, and no check catches it. Every row below that names such a function is ported with
the box turned, and every adapter of a substitution run (specification, 9.0) turns it.

The inventory was taken with `grep -n "^ *def \|^ *class "` over the ten files (160 names);
the blocks of `field.build` that are no functions are listed by their lines. Nothing of the
list is without a row. Two sources beside the ten files have a section at the end: the
prototype of the drawn table (work package M) and the code of the second measurement (work
packages K and L).

## hashing.py (96 lines) -> `tissue.py`, work package A

| Prototype | Package | Note |
|---|---|---|
| `STREAMS` | `tissue.STREAMS` | numbers kept; names by section 6.1; `inlet` (51015) and `tie` (51033) not ported: read by nothing in the pattern |
| `mix` | `tissue._mix` (built); public as `tissue.rehash` for names | the same |
| `seed_key` | `tissue.seed_key` (built) | the same number; refuses a seed that is no whole number from 0 up |
| `as_u64` | inside `tissue.hash_u64` (built) | the same |
| `hash_u64` | `tissue.hash_u64` (built; A lets the key be an array of uint64 names, broadcast with the keys) | the same for the same stream number; refuses a stream that is no value of `STREAMS` unless `any_stream` |
| `u01` | inside `tissue.hash01` (built) | the same |
| `hash01` | `tissue.hash01` | the same |
| `normal` | inside `tissue.hash_normal` (built); public as `tissue.normal_of` for names (new, A) | the same. The pattern calls it once outside a hash: `normal(mix(name))` for the number of a strand (`bedgrow.py`, line 273; specification 3.1, step 9f) |
| `hash_normal` | `tissue.hash_normal` | the same |
| `cell_names` | `tissue.cell_names` (new, A) | the same |
| `Noise.__init__` | `tissue.waves(key, stream, lengths, count, component=c)` (A adds `component`) | the same waves; a `Noise` made without components has one, component 0 (the ripple of a lumen, the rim, the sleeve); the wave vector by another formula, equal to about 1e-16 of its size |
| `Noise.__call__` | `tissue.noise(xy, field)` (built) | the same sum; takes an (n, 2) array |

## tissue.py (125 lines; from the first round) -> `tissue.py`, `nerve_fibre.py`

| Prototype | Package | Note |
|---|---|---|
| `TILE`, `TILE_OFFSET`, `GOLD` | constants of `nerve_fibre` (tile 0.25 mm) | `TILE_OFFSET` and `GOLD` seed the prototype's generators: not ported |
| `Noise.__init__`, `Noise.__call__` (generator seeded with [seed, stream]) | `tissue.waves`, `tissue.noise` with the streams `ring_noise`, `depth_noise_1` to `_3`, `warp_x`, `warp_y`, `nfl_wave` | **other numbers**; kept as test code (`tests/reference/prototype/`) |
| `candidates` | `nerve_fibre._candidates` (G): hashed points per tile, in the padded box only | **other numbers**; kept as test code |
| `thin` | `nerve_fibre._thin` (G) | the same rule |
| `settle` | not ported | nothing calls it |
| `edge_mark` | not ported | called only by `beds.forest`, which nothing calls |

## layers.py (259 lines; from the first round) -> `layers.py` (built)

| Prototype | Package | Note |
|---|---|---|
| the constants of the layer tables | `layers.LAYER_PARAMS` (built) | the same values but `elm_to_bm` and those of appendix A.1 that are marked |
| `_variates` | not ported | the 24 normal numbers of a generator; the package hashes each trait (`tissue.trait`) |
| `eye_traits` | `Layers.traits` (built) | **other numbers**, three other definitions, other names (specification 9.1); kept as test code |
| `_engine_outline` | `plexus.avascular_zone_radius` | the same (checked) |
| `pit_scale`, `_decline`, `nfl_thickness`, `macular_layers`, `outer_thickness` | private parts of `Layers` (built) | the same for equal traits (checked to the last bit for the inner retina) |
| `layers` | `Layers.thickness`, `Layers.boundaries` (built) | the same inner retina; the prototype's `z_rpe` is the package's `z_bm` |
| `inner_thickness` | `Layers.inner` (built) | the same |
| `zone_radius` | `Layers.zone_radius(theta, extra_um)` (built) | the same in 720 directions (checked); NaN where the prototype returned the end of its search |
| `pit_metrics` | not ported | the pattern does not use it; the pit is measured by `vnv/capillary_anatomy.py` |

## plan.py (186 lines; from the first round) -> `wiring.py`, work package D

| Prototype | Package | Note |
|---|---|---|
| `ARTERY`, `VEIN` | `retina.ARTERY`, `retina.VEIN` (the engine's) | the same |
| `FEED_DIRECT`, `VORTEX_REACH`, `VORTEX_APART`, `DEEP_COVER` and the shares of the venous kinds | `bed_params.PARAMS`: `artery_fed_straight`, `collecting_from_terminal`, `collecting_apart`, `deep_cover`, `venous_kinds` | the same values |
| `_depths` | `wiring._levels` | the same |
| `eye_plan` | `wiring.eye_plan` -> `EyePlan` | the rule is the same (specification 4, "What the plan makes of the drawn table"), read on the drawn table, which with every row drawn is the node table. A twig is the terminal and every row above it with one child, up to the fork, which is not part of it. **Other numbers** for the kinds and the beginnings of the collecting venules (hashes of the name of the terminal for one number per site of a generator; a terminal without a site is named by the node of its segment where the prototype read by row number). Returns an object with two tables where the prototype returned a dict of arrays. Not ported: the cache (`lru_cache`), `vortex_weight` (read by nothing), the growth of the eye (`grow.grown`; the eye is given) |
| `eye_plan.covered` | inside `wiring.eye_plan` (the rule of cover) | the same |

## beds.py (575 lines; from the first round, with the pattern's parameters) -> `bed_params.py`, `fields.py`, `wiring.py`, `nerve_fibre.py`, `capillaries.py`

| Prototype | Package | Note |
|---|---|---|
| the role constants, `ROLE_NAMES` | `interchange.ROLES` (A) | eleven roles become twelve (specification 1.3) |
| `PARAMS` | `bed_params.PARAMS` (A; given again as `fields.PARAMS` and `capillaries.PARAMS`) and `layers.LAYER_PARAMS` | flat; appendix A.2 and A.3 list every name |
| `STREAMS` (41101 to 41124) | `tissue.STREAMS`: `ring_noise`, `depth_noise_*`, `warp_x`, `warp_y`, `nfl_points`, `nfl_capillary`, `nfl_wave` | **other numbers** (they seeded generators: `ring`, `depth`, `warp`, `rpc` and `rpc` + 1). `svp`, `icp`, `dcp` (41101 to 41103), `lumen` (41123) and `turn` (41124) not ported: read by nothing but the mesh of the first round, which nothing calls |
| `Net.__init__`, `add_nodes`, `add_links` | the build object of `capillaries` (H2), private | a growing list of nodes and pieces with labels |
| `Net.finish` | a step of `capillaries.network` (H2) | **a rule**: of two vessels between the same two nodes the one made first stays, and a vessel from a node to itself goes (specification 3.0, step 9; `beds.py`, lines 264 to 274) |
| `_hash01` (a sine of the place) | `EyePlan.artery_on_top`, `EyePlan.course_draws`, hashes of the stream `nfl_capillary` | **other numbers**; kept as test code. The place at which each is called is part of the interface (specification 8.1) |
| `_smoothstep` | `fields._smoothstep` (and the one that `layers` has) | the same |
| `_piecewise`, `icp_density` | inside `Layers.bed_length` (built); the fall of a bed alone is `Layers.fall` (new, A) | the same but for last digits (another order of multiplication; exp(-x) for the root of exp(-2x)) |
| `free_zone` | not ported | nothing calls it (the sleeve of 3.3 took its place) |
| `fibre_direction` | `nerve_fibre._fibre_direction` (G) | the same; it points towards the disc; it is not `Layers.fibre_axis` |
| `_ways`, `_subtree`, `forest` | not ported | the mesh of the first round; nothing calls it |

## sprout.py (922 lines) -> `beds.py`, work package B

| Prototype | Package | Note |
|---|---|---|
| `GROW` | entries of `bed_params.PARAMS` named in `beds.GROW_NAMES` | appendix A.2; ten names not carried (A.3) |
| `Occupancy.__init__`, `index`, `write` | `beds._Occupancy` | the same, with the border: `index` puts a node beyond the padded box into the nearest cell of its border (specification 3.1); the box turned |
| `matern_seeds` | `beds.seeds` | the same; it returns the candidates of the cells one beyond the box too; the box turned |
| `lattice_sites` | `beds.lattice_places` | the same; the box turned |
| `_rotate`, `_signed_angle` | `beds._rotate`, `beds._signed_angle` | the same |
| `grow` | `beds.grow` | the same pieces; the tips are given as `tips` (the prototype's `seeds`), the rules as `rules`; `side_room` is required; the result has the names of specification 9.2, B. Not ported: the turn towards a found vessel, the branch along an inner edge, the turn back at a seam, the two fixed distances of `branch_room`, `capture`, `stays`, `start` (specification 9.2, B) |
| `grow.blank`, `grow.ensure`, `grow.ensure_sprouts`, `grow.ensure_sprouts.ext` | private helpers of the state object of `beds.grow` | storage only |
| `grow.life_of` | `beds._life` | 3.1, step 6 |
| `grow.new_branch_time` | `beds._branch_due` | 3.1, step 6 |
| `grow.wobble_turn` | `beds._own_turn` | 3.1, 7.3 |
| `grow.candidates` | `beds._found` | 3.1, 7.1: for the end of a live tip (rank or opposition) and (the cone or within `tip_reach`); for every other node the cone |
| `grow.fuse` | `beds._fuse` | 3.1, 7.1; the memory of the tips that joined a tip moves once per call, and a round has up to three |
| `grow.second_wave` | `beds._second_wave` | 3.1, the second wave |
| the lines of `grow` that enter the new nodes of a round into the occupancy (575) before the inner edge and the branches (613 to 637) | the same order in `beds.grow` | the probes of a branch read the occupancy with the nodes of the round (3.1, step 7 and 7.6) |
| `unique_edges` | `beds._first_pieces` | 3.1, step 9a |
| `resolve_crossings` | `beds.resolve_crossings` | the same |
| `split_junctions` | `beds.split_junctions` | the same |
| `chains` | `beds.chains` | the same |
| `faces` | `beds.faces` | the same |
| `regress`, `regress.blind_ends` | `beds.regress` | the same; the argument `hold_blind` not ported: no caller gives it |

## bedgrow.py (361 lines) -> `beds.py` (E), `fields.py` (F)

| Prototype | Package | Note |
|---|---|---|
| `LatticeField.__init__`, `__call__` | `fields._Lattice` (F), through which `BedFields.length` and `BedFields.axis` read | the reading on the lattice of 20 um (3.1): one owner; the lattice reaches one cell beyond the padded box and a place farther out reads its border cell; the box turned. `beds.grow_bed` is given the two functions as they are read so |
| `blend_axes` | `fields._mean_axis` (F) | 3.2, step 6 |
| `_ways` | `beds._ways` | with its limit `gather_reach` |
| `_gathered` | `beds._gathered` | 3.1, step 9e |
| `grow_bed` | `beds.grow_bed` -> `Bed` | the same bed; returns a `Bed` where the prototype wrote into its `Net` and returned the nodes of the places. Three things of it that the text states and a reader of the code can miss: the nodes that it hands on for every later rule are those on which a piece stands and that are no places (lines 341 to 349); every piece is handed on with a first and a second node by the ways of step 9e (lines 334 to 338); step 9h runs for the superficial bed too (lines 306 to 323) |
| `grow_bed.drive` | inside `beds.grow_bed` | 3.1, step 1 |
| the polygon of the innermost samples that `grow_bed` returns (`inner_polygon`) | not ported | it goes into the prototype's description alone (`avascular_zone_innermost_mm`) and has no reader |

## wire.py (238 lines) -> `places.py`, work package H1

| Prototype | Package | Note |
|---|---|---|
| `tie_bare_tips` | `places.bare_terminal_ties` | the same ties; returns a table where the prototype wrote into its `Net` |
| `_no_blood` | `places.dead_branches` | the same pieces. The blocks of the graph by a function of the package's own (`places._blocks`) where the prototype called `networkx`, which the package does not require; test 31 holds the two together |
| `prune_dead` | the step of `capillaries` that calls `places.dead_branches` (H2), and the record of `meta["removed"]` | the same record under the keys of specification 1.3, with the check against a smaller box; the box turned |

## field.py (1,181 lines) -> `layers.py` (A), `bed_params.py` (A), `fields.py` (F), `places.py` (H1), `capillaries.py` (H2), `nerve_fibre.py` (G)

Module level:

| Prototype | Package | Note |
|---|---|---|
| `outline` | `Layers.inner_edge` (A) | the same polygon for the same traits and ring noise |
| `merged` | `bed_params.parameters` (A) | checks names, kinds and lengths, which the prototype did not |
| `_inside` | `fields._inside` | the same |
| `drawn_pieces` | not ported | an identity hook for a rule on drawn pieces; section 4 replaces it by the plan (`DrawnRule`, `EyePlan`), because neither design that was compared could use it |
| `build` | `capillaries.network` and its private steps (H2); its inner functions as below | the order of 3.0; the box turned |
| `ndtri_clip` | `nerve_fibre._normal` | the same |
| `_crossings` | `fields._crossings`, inside `fields.drawn` | the same crossings; which vessel is on top is `EyePlan.artery_on_top` (**other numbers**), called with the crossing point as it is computed |
| `_radial_capillaries`, `_radial_capillaries.march` | `nerve_fibre.radial_capillaries`, `nerve_fibre._trace` (G) | the same rule behind the interface of 3.6; **other numbers** for candidates, length, level, lumen and wave; names of pieces and joins are new (the prototype has none); the venule that ties an end has no pathway |

Inner functions of `build`, in the order of the file:

| Prototype (`build.`) | Package | Note |
|---|---|---|
| `in_box` | `fields._in_box` | the same |
| `push` | `fields._lower` (inside `fields.drawn`) | 3.4, rule 4 |
| `far_from_fovea` | inside `Layers` (built): F(r) of 2.2 | the same |
| `rise` | `Layers.filled` (A) and the power in `Layers.bed_length` (A) | 2.2 |
| `depth_one` | `Layers.single_sheet` (A) | the same |
| `depth_svp` | `Layers.bed_depth(1, ...)` (built) | the same for equal traits and depth noise |
| `depth_icp` | not ported | replaced in the prototype itself by `icp_node_depth`; nothing calls it for nodes |
| `icp_node_depth` | `BedFields.intermediate_depth` | 3.2, step 8 |
| `depth_dcp` | `Layers.bed_depth(3, ...)` (built) | the same |
| `lumen_at` | `capillaries._lumen_at` | r(p, k) of 5.2 |
| `Specials.__init__`, `add`, `link`, `sprout`, `arms` | `places._PlaceList`, which makes a `beds.Places` | the arms of 5.1; the mark `stays` not ported |
| `polar` | `fields._as_line` | a polygon read as a line (2.4, item 3): linear in the direction between two neighbouring points |
| `edge_barrier`, `disc_barrier`, `deepest` | `fields._edge_barrier`, `_disc_barrier`, `_deepest`; public through `BedFields.barrier` | 3.2, step 3 |
| `noise_axis`, `edge_axes` | `fields._noise_axis`, `_edge_axes`; public through `BedFields.axis` | 3.2, step 6 |
| `patch` | inside `BedFields.length` | 3.2, step 5 |
| `edge_sites` | not ported | nothing calls it (places on an inner edge, with the branch along the edge) |
| `twig_places` | `places._twig_rows` | 5.1, item 1 |
| `svp_density` | `Layers.fall(1, ...)` and `Layers.filled(1, ...)` (A), read inside `BedFields.length(1, ...)` and by the places of 5.1 | 3.2, step 5; 5.1, items 3 and 5 |
| `on_lattice` | `fields._Lattice`, inside `BedFields.length` | 3.1 |
| `dip` | inside `BedFields.length` | 3.2, step 5 |
| `spread` | `places._kept_apart` | 5.1, item 2 |
| `sleeve_barrier`, `svp_stop` | `BedFields.in_sleeve` and the sleeve part of `BedFields.barrier(1, ...)` | 3.3 |
| `svp_barrier` | `BedFields.barrier(1, ...)` | 3.2, step 3 |
| `depth_svp_clear` | `BedFields.depth(1, ...)` | 3.2, step 2 |
| `svp_warp` | `BedFields.warp_share` | 3.2, step 13 |
| `av_axis`, `svp_axis_raw` | inside `BedFields.axis(1, ...)` | 3.2, step 6 |
| `place_sprouts` | `places._tips_of_a_place` | 5.1, item 4; the free steps read the sleeve number of the node also where it counts as no sleeve (line 599) |
| `svp_rim` | not ported | nothing calls it |
| `off` | `places._beside` | "point(s)" of 5.1 |
| `exists`, `has_icp` | `BedFields.exists`; `has_icp` with `Layers.fall(2, ...)` | 5.1 |
| `inner_rim`, `inner_rim.fn` | `BedFields.rim` | 3.2, step 3 |
| `inner_barrier`, `inner_barrier.fn` | `BedFields.barrier(2 or 3, ...)` | 3.2, step 3 |
| `icp_axis_raw`, `dcp_axis_raw` | inside `BedFields.axis` | 3.2, step 6; `BedFields.set_collecting` gives it the collecting venules |
| `below_exists` | `capillaries._stands` | "bed b stands" of 3.2, step 7 |
| `above` | `capillaries._nodes_above` | 3.0, (c): the nodes of the beds above, no places |
| `tie_rises`, `tie_dives` | `capillaries._capillaries_of_tips` | 5.2, item 2 |
| `take_dives` | inside `places.intermediate_places`, `places.deep_places` | 5.1, arrivals. Its argument `plane` (two planes of the intermediate bed, of the first version) not ported: no caller gives it |
| `chosen_nodes`, `bridges` | `capillaries._capillaries_at_nodes` | 5.2, item 3 |

Blocks of `build` that are no functions, by the lines of the file:

| Lines | What | Package |
|---|---|---|
| 88 to 107 | the eye, its traits, the boxes | `capillaries.network` (H2); the traits are `Layers.traits` |
| 108 to 183 | drawn vessels in pieces, their depth, crossings, lowering | `fields.drawn` (F); the nodes of the box are the rows that are an end of a segment both of whose rows lie in the widened box (lines 111 to 113) |
| 184 to 201 | the pathways of the box | `places._pathways_of_the_box` (H1) |
| 202 to 433 | noises and the helpers listed above | `fields.BedFields` (F) |
| 434 to 687 | the superficial bed: sleeves, places on twigs, veins and thin twigs, the chain of the ring and its tips | sleeves: `fields.drawn`; the rest `places.superficial_places` (H1); the thin twigs and the twigs at the ring are those of the pathways of the field (lines 640 to 656) |
| 688 to 929 | growth of the superficial bed; the intermediate bed (arrivals, venules, hubs, growth, depth); the deep bed (arrivals, collecting venules, landings, growth) | `places.intermediate_places`, `places.deep_places` (H1); the calls of `beds.grow_bed` and the order in `capillaries` (H2) |
| 930 to 949 | the vessels of a pathway between a terminal and its places | `capillaries._vessels_of_pathways` (H2); 5.2, item 1 |
| 950 to 989 | capillaries between beds at hashed nodes; inlets of the deep bed | `capillaries._capillaries_at_nodes` (H2) |
| 990 to 1016 | capillaries under an artery | not ported: switched off in the pattern that was measured (`under_artery_every` 0) |
| 1017 to 1019 | the call of the nerve fibre bed | `capillaries`, through `nerve_fibre_bed` (H2) |
| 1020 to 1035 | the removal of dead branches, the ties of bare terminals, what is returned | `capillaries` (H2) with `places.dead_branches`, `places.bare_terminal_ties` |

## assemble.py (360 lines) -> `capillaries.py` (H2, K), `hemo.py`, `interchange.py`

| Prototype | Package | Note |
|---|---|---|
| `relative_viscosity` | `hemo.relative_viscosity` (built) | the same law |
| `courses`, `courses.displaced` | `capillaries._courses` (H2) | 3.2, step 13: every vessel that is no drawn piece and is longer than 12.5 um in space is written in two pieces or more (line 64), and every point between two nodes takes the swing, to the left of the vessel from its first node (lines 90 to 95). **Other numbers** for bow and swing (`EyePlan.course_draws`, called with the middle of the two ends as grown) and for the waviness (`EyePlan.warp`) |
| `red_cell_speed` | the rule of 1.3 (`speed_of_red_cells`), computed by whoever reads `flow` and `radius` | no function of the package |
| `solve`, `solve.without_blind_ends`, `solve.pressures`, `solve.regress` | not ported | the prototype's own solve, which nobody measured. The solve that is carried is the measurers' (below), as `capillaries._flow` (K) on `hemo.solve` (specification 5.4) |
| `tables` | `capillaries._tables` (H2) | the same pieces; the columns, the order of the rows and the names of the format (1.3), which differ from the prototype's files (`unit` and `link` become `pathway` and `strand`; `tree_node`, `tree_segment` are new; a piece that is not drawn has a < b) |
| `unsolved` | inside `capillaries._tables` (H2) | what the tables carry without a solve: NaN in `flow`, `speed` and `pressure` |
| `make` | `capillaries.network` (H2) | returns the four parts of the format; writing is `interchange.save`. The prototype's `avascular_zone_outline_mm` is the declared outline (lines 319 to 331); the format's `outline_mm` is the chain of the ring, which the prototype's description does not hold |
| `save_layers` | `capillaries._layer_grid` (H2) | eleven surfaces over field and margin at whole multiples of 0.02 mm, where the prototype wrote six over the built box from its corner (line 356) |

## Not core, not ported

`grow.py` (the cache of grown eyes; `plan.py` imports it, so the copy of the prototype that
the reference harness keeps holds it), `make_networks.py`, `same_tissue.py`,
`check_network.py`, `compare.py`, `overlap.py`, `measure.py`, `write_measured.py`,
`fit_layers.py`, `eyes.py`, `draw.py`, `look.py`, `sheets.py`: scripts with which the
prototype was built, looked at and measured. What they measure is
`vnv/capillary_anatomy.py`'s; the comparison of two fields is test 50; the comparison with
the prototype's networks is `tests/reference/compare.py` (work package C).

## The prototype of the drawn table -> `wiring.py`, work package M

`.../octa/macula/dissolve/proto/dissolve.py` (238 lines), a layer on a snapshot of the bed
generator. Only this file is ported; the rest of that folder is a copy of the generator as
it stood earlier, and nothing of it goes into the package.

| Prototype | Package | Note |
|---|---|---|
| `PARAMS`: `cut_um`, `cut_inner_um`, `cut_radii`, `give_per_mm`, `tip_share`, `step`, `least` | `bed_params.PARAMS`: `keep_um` (inner, outer), `keep_radii`, `stem_give`, `stem_tip_share`, `stem_piece`, `stem_least`; with `stems` and `label_um`, which are new | the same values; start values (appendix A.2) |
| `PARAMS`: `floor_lumens`, `wave_um`, `wave_lengths`, `wave_rise`; `STREAM_WAVE`; `_wave` | not ported | off in the design |
| `BED_PARAMS`, `bed_params` | not ported | the design's numbers for landings, arms and the drive of the superficial bed, set for the snapshot; the need is carried (specification 4, "What has to be set again") |
| `STEM_ROLE_NAME` | role 1 of `interchange.ROLES` | a stem is a drawn piece of role 1 in the format; in the design's files it is a role of its own after the generator's eleven |
| `depths` | `wiring._levels` (D has it) | the same |
| `lumen_law` | `wiring._lumen_law` | the same |
| `apply` | `wiring.drawn_table` | the same rows in the same order. `stem` becomes `role` (1), `origin` becomes `segment`, `node` is new (the row of the node table where a row stands at its node, -1 elsewhere), `along` stays, `base` is not carried (nothing of the pattern reads it). It is given the layers where the prototype was given the traits (`traits["lumen_um"]` is the trait *lumen*). Test 74 holds the two together |
| in the design's copy of `plan.py`: the kind of a terminal without a site by its row number | the name of the terminal by the node of its segment (specification 1.3) | **a fault of the prototype that is not ported** (test 73) |

## The code of the second measurement -> `capillaries.py` (K), `vnv/capillary_anatomy.py` (L)

`.../octa/round3/judging/anatomy_b/code/`. It reads the prototype's files; what is ported
reads the format.

| Source | Package | Note |
|---|---|---|
| `flow_solve.py`: `tree_pressures`, `pressure_at`, `demand_field`, the body of `main` (roots, inflows, the solve, the largest imbalance) | `capillaries._flow` (K) | specification 5.4. The lengths of tree segments in the plane; a node on an artery and on a vein is a venous root; the grid from the corner of what is saved; `hemo.conductance` x `hemo.MMHG`. Its cases B and C (roots of one thin part sharing a pressure; every lumen 6.5 um) are measurements, not ported |
| `r2deep.py`: `collecting_venules`, `measure` | `capillary_anatomy.collecting_venules`, `deep_bed_inflow` and the functions for E7 and E8 (L) | the measurers' definitions (specification 5.1) |
| `r2fields.py`: `loops`, `directions`, `local_order` | the functions for A10, B4, L1 and L2 (L) | |
| `r2graph.py`: `strand_table`, `junction_table`, `through_vessels` | the functions for L3 and M2, and the strands by lumen that `capillary_flow` prints beside those by role (L) | |
| `r2wiring.py`: `ends_and_islands`, `both_sides`, `crossings_without_junction` | the functions for H9 and H6 (L) | |
| `r3third.py`: `crossings`, `part_crossings`, `part_between_beds`, `part_thickness`; `r3planes.py` | the functions for H7, H8, M1 and M3 (L) | |
| `netlib.py` (what these share), `r3table.py` (which entry each row of the table prints) | read while porting; `capillary_anatomy.Network` has its own pieces and rasters | the builder of L confirms in `r3table.py` which function measures which row |

## What the port adds that the prototype does not have

- `bed_params.py` (A): the one dictionary and its checks, in a module that every other can
  import.
- `tissue.normal_of`, `tissue.rehash`, `tissue.cell_names` as public functions (A).
- `Layers.ring_noise`, `Layers.depth_noise`, `Layers.blend`, `Layers.fall`, `Layers.filled`
  as public methods (A), so that the pattern reads no private member and a subclass can
  replace a noise.
- `beds.rules`, `beds.GROW_NAMES`, `beds.BY_BED` (B): the rules of one bed out of the flat
  dictionary; `Bed.factor`, `Bed.of_place` (E).
- `wiring.EyePlan` as a class with `twig`, `artery_on_top`, `warp`, `course_draws`, the hook
  `DrawnRule` with its contract, `every_row` (D) and `drawn_table` (M): the interface and
  the rule of section 4; the name of a terminal.
- `nerve_fibre.NerveFibreRequest`, `NerveFibreBed` (G): the interface of 3.6; names of the
  pieces of a radial capillary.
- `places.PathwayPlaces`, `places._blocks` (H1): what a pathway has in the beds; the blocks
  of a graph without a library.
- `capillaries.check_field`, `eye_layers`, the names `strand` and `pathway`, `tree_node` and
  `tree_segment`, the description of 1.3 with its keys (H2).
- `capillaries._flow` (K): the solve of 5.4.
- In `vnv/capillary_anatomy.py` (L): the measuring functions of the pattern, the label cut,
  the two readings of a capillary.
- `tests/reference/` (C): the sources that feed the prototype's numbers in, the converter
  of the prototype's files into the format, the stage records.
- Checks of arguments everywhere, as the modules of the base have them.
