# Port map: every function of the prototype's ten core files, and where it goes

Beside `capillaries_spec_v3.md` (sections and work packages are its). The prototype is
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/proto/`:
ten core files, 4,303 lines. The package modules are under
`src/vivarium_eye_vessels/retina/`. A name with a leading underscore is private to its
module; "built" means that the function is on the base (commit 6acab4b) today.

How to read the last column: **the same** means the same result for the same arguments;
**other numbers** means that the package draws from a hash what the prototype drew from a
generator or from a sine of the place, so that the reference test has to feed the
prototype's numbers in (specification, 8.1); a reason after "not ported" says why nothing is
lost.

The inventory was taken with `grep -n "^ *def \|^ *class "` over the ten files; the blocks
of `field.build` that are no functions are listed by their lines. Nothing of the list is
without a row.

## hashing.py (96 lines) -> `tissue.py`, work package A

| Prototype | Package | Note |
|---|---|---|
| `STREAMS` | `tissue.STREAMS` | numbers kept; names by section 6.1; `inlet` (51015) and `tie` (51033) not ported: read by nothing in the pattern |
| `mix` | `tissue._mix` (built); public as `tissue.rehash` for names | the same |
| `seed_key` | `tissue.seed_key` (built) | the same number; refuses a seed that is no whole number from 0 up |
| `as_u64` | inside `tissue.hash_u64` (built) | the same |
| `hash_u64` | `tissue.hash_u64` (built; A lets the key be an array of names) | the same for the same stream number; refuses a stream that `STREAMS` does not hold unless `any_stream` |
| `u01` | inside `tissue.hash01` (built) | the same |
| `hash01` | `tissue.hash01` | the same |
| `normal` | inside `tissue.hash_normal` (built) | the same |
| `hash_normal` | `tissue.hash_normal` | the same |
| `cell_names` | `tissue.cell_names` (new, A) | the same |
| `Noise.__init__` | `tissue.waves(key, stream, lengths, count, component=c)` (A adds `component`) | the same waves; the wave vector by another formula, equal to about 1e-16 of its size |
| `Noise.__call__` | `tissue.noise(xy, field)` (built) | the same sum; takes an (n, 2) array |

## tissue.py (125 lines; from the first round) -> `tissue.py`, `nerve_fibre.py`

| Prototype | Package | Note |
|---|---|---|
| `TILE`, `TILE_OFFSET`, `GOLD` | constants of `nerve_fibre` (tile 0.25 mm) | `TILE_OFFSET` and `GOLD` seed the prototype's generators: not ported |
| `Noise.__init__`, `Noise.__call__` (generator seeded with [seed, stream]) | `tissue.waves`, `tissue.noise` with the streams `ring_noise`, `depth_noise_1` to `_3`, `warp_x`, `warp_y`, `nfl_wave` | **other numbers**; kept as test code (`tests/reference/prototype/`) |
| `candidates` | `nerve_fibre._candidates` (G): hashed points per tile | **other numbers**; kept as test code |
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
| `FEED_DIRECT`, `VORTEX_REACH`, `VORTEX_APART`, `DEEP_COVER` and the shares of the venous kinds | `fields.PARAMS`: `artery_fed_straight`, `collecting_from_terminal`, `collecting_apart`, `deep_cover`, `venous_kinds` | the same values |
| `_depths` | `wiring._levels` | the same |
| `eye_plan` | `wiring.eye_plan` -> `EyePlan` | the rule is the same (specification 4, items 1 to 6). **Other numbers** for the kinds and the beginnings of the collecting venules (hashes of vessel type and tissue site for one number per site of a generator). Returns an object with two tables where the prototype returned a dict of arrays. Not ported: the cache (`lru_cache`), `vortex_weight` (read by nothing), the growth of the eye (`grow.grown`; the eye is given) |
| `eye_plan.covered` | inside `wiring.eye_plan` (the rule of cover) | the same |

## beds.py (575 lines; from the first round, with the pattern's parameters) -> `fields.py`, `wiring.py`, `nerve_fibre.py`

| Prototype | Package | Note |
|---|---|---|
| the role constants, `ROLE_NAMES` | `interchange.ROLES` (A) | eleven roles become twelve (specification 1.3) |
| `PARAMS` | `fields.PARAMS` (F) and `layers.LAYER_PARAMS` | flat; appendix A.2 and A.3 list every name |
| `STREAMS` (41101 to 41124) | `tissue.STREAMS`: `ring_noise`, `depth_noise_*`, `warp_x`, `warp_y`, `nfl_points`, `nfl_capillary`, `nfl_wave` | **other numbers** (they seeded generators: `ring`, `depth`, `warp`, `rpc` and `rpc` + 1). `svp`, `icp`, `dcp` (41101 to 41103), `lumen` (41123) and `turn` (41124) not ported: read by nothing but the mesh of the first round, which nothing calls |
| `Net.__init__`, `add_nodes`, `add_links`, `finish` | the build object of `capillaries` (H2), private | a growing list of nodes and pieces with labels; no rule in it |
| `_hash01` (a sine of the place) | `EyePlan.artery_on_top`, `EyePlan.course_draws`, hashes of the stream `nfl_capillary` | **other numbers**; kept as test code |
| `_smoothstep` | `fields._smoothstep` (and the one that `layers` has) | the same |
| `_piecewise`, `icp_density` | inside `Layers.bed_length` (built) | the same |
| `free_zone` | not ported | nothing calls it (the sleeve of 3.3 took its place) |
| `fibre_direction` | `nerve_fibre._fibre_direction` (G) | the same; it is not `Layers.fibre_axis` |
| `_ways`, `_subtree`, `forest` | not ported | the mesh of the first round; nothing calls it |

## sprout.py (922 lines) -> `beds.py`, work package B

| Prototype | Package | Note |
|---|---|---|
| `GROW` | entries of `fields.PARAMS` named in `beds.GROW_NAMES` | appendix A.2; ten names not carried (A.3) |
| `Occupancy.__init__`, `index`, `write` | `beds._Occupancy` | the same |
| `matern_seeds` | `beds.seeds` | the same |
| `lattice_sites` | `beds.lattice_places` | the same |
| `_rotate`, `_signed_angle` | `beds._rotate`, `beds._signed_angle` | the same |
| `grow` | `beds.grow` | the same pieces; the tips are given as `tips` (the prototype's `seeds`), the rules as `rules`. Not ported: the turn towards a found vessel, the branch along an inner edge, the turn back at a seam, `capture`, `stays`, `start` (specification 9.2, B) |
| `grow.blank`, `grow.ensure`, `grow.ensure_sprouts` | private helpers of the state object of `beds.grow` | storage only |
| `grow.life_of` | `beds._life` | 3.1, step 6 |
| `grow.new_branch_time` | `beds._branch_due` | 3.1, step 6 |
| `grow.wobble_turn` | `beds._own_turn` | 3.1, 7.3 |
| `grow.candidates` | `beds._found` | 3.1, 7.1 |
| `grow.fuse` | `beds._fuse` | 3.1, 7.1 |
| `grow.second_wave` | `beds._second_wave` | 3.1, the second wave |
| `unique_edges` | `beds._first_pieces` | 3.1, step 9a |
| `resolve_crossings` | `beds.resolve_crossings` | the same |
| `split_junctions` | `beds.split_junctions` | the same |
| `chains` | `beds.chains` | the same |
| `faces` | `beds.faces` | the same |
| `regress`, `regress.blind_ends` | `beds.regress` | the same; the argument `hold_blind` not ported: no caller gives it |

## bedgrow.py (361 lines) -> `beds.py` (E), `fields.py` (F)

| Prototype | Package | Note |
|---|---|---|
| `LatticeField.__init__`, `__call__` | `beds._on_lattice` | the reading on the lattice of 20 um (3.1) |
| `blend_axes` | `fields._mean_axis` (F) | 3.2, step 6 |
| `_ways` | `beds._ways` | with its limit `gather_reach` |
| `_gathered` | `beds._gathered` | 3.1, step 9e |
| `grow_bed` | `beds.grow_bed` -> `Bed` | the same bed; returns a `Bed` where the prototype wrote into its `Net` and returned the nodes of the places |
| `grow_bed.drive` | inside `beds.grow_bed` | 3.1, step 1 |

## wire.py (238 lines) -> `wiring.py`, work package H1

| Prototype | Package | Note |
|---|---|---|
| `tie_bare_tips` | `wiring.bare_terminal_ties` | the same ties; returns a table where the prototype wrote into its `Net` |
| `_no_blood` | `wiring.dead_branches` | the same pieces. The blocks of the graph by a function of the package's own (`wiring._blocks`) where the prototype called `networkx`, which the package does not require; test 31 holds the two together |
| `prune_dead` | the step of `capillaries` that calls `wiring.dead_branches` (H2), and the record of `meta["removed"]` | the same record, with the check against a smaller box |

## field.py (1,181 lines) -> `layers.py` (A), `fields.py` (F), `wiring.py` (H1), `capillaries.py` (H2), `nerve_fibre.py` (G)

Module level:

| Prototype | Package | Note |
|---|---|---|
| `outline` | `Layers.inner_edge` (A) | the same polygon for the same traits and ring noise |
| `merged` | `fields.parameters` | checks names, kinds and lengths, which the prototype did not |
| `_inside` | `fields._inside` | the same |
| `drawn_pieces` | not ported | an identity hook for a rule on drawn pieces; section 4 replaces it by the plan (`DrawnRule`, `EyePlan`), because neither design that is being judged could use it |
| `build` | `capillaries.network` and its private steps (H2); its inner functions as below | the order of 3.0 |
| `ndtri_clip` | `nerve_fibre._normal` | the same |
| `_crossings` | `fields._crossings`, inside `fields.drawn` | the same crossings; which vessel is on top is `EyePlan.artery_on_top` (**other numbers**) |
| `_radial_capillaries`, `_radial_capillaries.march` | `nerve_fibre.radial_capillaries`, `nerve_fibre._trace` (G) | the same rule behind the interface of 3.6; **other numbers** for candidates, length, level, lumen and wave |

Inner functions of `build`, in the order of the file:

| Prototype (`build.`) | Package | Note |
|---|---|---|
| `in_box` | `fields._in_box` | the same |
| `push` | `fields._lower` (inside `fields.drawn`) | 3.4, rule 4 |
| `far_from_fovea` | inside `Layers` (built): F(r) of 2.2 | the same |
| `rise` | `Layers.bed_length` (A: the power) | 2.2 |
| `depth_one` | `Layers.single_sheet` (A) | the same |
| `depth_svp` | `Layers.bed_depth(1, ...)` (built) | the same for equal traits and depth noise |
| `depth_icp` | not ported | replaced in the prototype itself by `icp_node_depth`; nothing calls it for nodes |
| `icp_node_depth` | `BedFields.intermediate_depth` | 3.2, step 8 |
| `depth_dcp` | `Layers.bed_depth(3, ...)` (built) | the same |
| `lumen_at` | `capillaries._lumen_at` | r(p, k) of 5.2 |
| `Specials.__init__`, `add`, `link`, `sprout`, `arms` | `wiring._PlaceList`, which makes a `beds.Places` | the arms of 5.1; the mark `stays` not ported |
| `polar` | `fields._as_line` | a polygon read as a line (2.4, item 3) |
| `edge_barrier`, `disc_barrier`, `deepest` | `fields._edge_barrier`, `_disc_barrier`, `_deepest`; public through `BedFields.barrier` | 3.2, step 3 |
| `noise_axis`, `edge_axes` | `fields._noise_axis`, `_edge_axes`; public through `BedFields.axis` | 3.2, step 6 |
| `patch` | inside `BedFields.length` | 3.2, step 5 |
| `edge_sites` | not ported | nothing calls it (places on an inner edge, with the branch along the edge) |
| `twig_places` | `wiring._twig_rows` | 5.1, item 1 |
| `svp_density` | inside `BedFields.length(1, ...)` | 3.2, step 5 |
| `on_lattice` | `beds._on_lattice` | 3.1 |
| `dip` | inside `BedFields.length` | 3.2, step 5 |
| `spread` | `wiring._kept_apart` | 5.1, item 2 |
| `sleeve_barrier`, `svp_stop` | `BedFields.in_sleeve` and the sleeve part of `BedFields.barrier(1, ...)` | 3.3 |
| `svp_barrier` | `BedFields.barrier(1, ...)` | 3.2, step 3 |
| `depth_svp_clear` | `BedFields.depth(1, ...)` | 3.2, step 2 |
| `svp_warp` | `BedFields.warp_share` | 3.2, step 13 |
| `av_axis`, `svp_axis_raw` | inside `BedFields.axis(1, ...)` | 3.2, step 6 |
| `place_sprouts` | `wiring._tips_of_a_place` | 5.1, item 4 |
| `svp_rim` | not ported | nothing calls it |
| `off` | `wiring._beside` | "point(s)" of 5.1 |
| `exists`, `has_icp` | `BedFields.exists` | 5.1 |
| `inner_rim`, `inner_rim.fn` | `BedFields.rim` | 3.2, step 3 |
| `inner_barrier`, `inner_barrier.fn` | `BedFields.barrier(2 or 3, ...)` | 3.2, step 3 |
| `icp_axis_raw`, `dcp_axis_raw` | inside `BedFields.axis` | 3.2, step 6; `BedFields.set_collecting` gives it the collecting venules |
| `below_exists` | `capillaries._stands` | "bed b stands" of 3.2, step 7 |
| `above` | `capillaries._nodes_above` | 3.0, (c) |
| `tie_rises`, `tie_dives` | `capillaries._capillaries_of_tips` | 5.2, item 2 |
| `take_dives` | inside `wiring.intermediate_places`, `wiring.deep_places` | 5.1, arrivals. Its argument `plane` (two planes of the intermediate bed, of the first version) not ported: no caller gives it |
| `chosen_nodes`, `bridges` | `capillaries._capillaries_at_nodes` | 5.2, item 3 |

Blocks of `build` that are no functions, by the lines of the file:

| Lines | What | Package |
|---|---|---|
| 88 to 107 | the eye, its traits, the boxes | `capillaries.network` (H2); the traits are `Layers.traits` |
| 108 to 183 | drawn vessels in pieces, their depth, crossings, lowering | `fields.drawn` (F) |
| 184 to 201 | the pathways of the box | `wiring._pathways_of_the_box` (H1) |
| 202 to 433 | noises and the helpers listed above | `fields.BedFields` (F) |
| 434 to 687 | the superficial bed: sleeves, places on twigs, veins and thin twigs, the chain of the ring and its tips | sleeves: `fields.drawn`; the rest `wiring.superficial_places` (H1) |
| 688 to 929 | growth of the superficial bed; the intermediate bed (arrivals, venules, hubs, growth, depth); the deep bed (arrivals, collecting venules, landings, growth) | `wiring.intermediate_places`, `wiring.deep_places` (H1); the calls of `beds.grow_bed` and the order in `capillaries` (H2) |
| 930 to 949 | the vessels of a pathway between a terminal and its places | `capillaries._vessels_of_pathways` (H2); 5.2, item 1 |
| 950 to 989 | capillaries between beds at hashed nodes; inlets of the deep bed | `capillaries._capillaries_at_nodes` (H2) |
| 990 to 1016 | capillaries under an artery | not ported: switched off in the pattern that was measured (`under_artery_every` 0) |
| 1017 to 1019 | the call of the nerve fibre bed | `capillaries`, through `nerve_fibre_bed` (H2) |
| 1020 to 1035 | the removal of dead branches, the ties of bare terminals, what is returned | `capillaries` (H2) with `wiring.dead_branches`, `wiring.bare_terminal_ties` |

## assemble.py (360 lines) -> `capillaries.py` (H2, K), `hemo.py`, `interchange.py`

| Prototype | Package | Note |
|---|---|---|
| `relative_viscosity` | `hemo.relative_viscosity` (built) | the same law |
| `courses`, `courses.displaced` | `capillaries._courses` (H2) | 3.2, step 13. **Other numbers** for bow and swing (`EyePlan.course_draws`) and for the waviness (`EyePlan.warp`) |
| `red_cell_speed` | the rule of 1.3 (`speed_of_red_cells`), computed by whoever reads `flow` and `radius` | no function of the package |
| `solve`, `solve.without_blind_ends`, `solve.pressures`, `solve.regress` | not ported | the prototype's own solve, which nobody measured. The solve that is carried is the measurers' (`round3/judging/anatomy_b/code/flow_solve.py`), as `capillaries._flow` (K) on `hemo.solve` (specification 5.4) |
| `tables` | `capillaries._tables` (H2) | the same pieces; the columns, the order of the rows and the names of the format (1.3), which differ from the prototype's files (`unit` and `link` become `pathway` and `strand`; `tree_node`, `tree_segment` are new) |
| `unsolved` | a part of `meta["flow"]` (K) | what touches no venous root |
| `make` | `capillaries.network` (H2) | returns the four parts of the format; writing is `interchange.save` |
| `save_layers` | `capillaries._layer_grid` (H2) | eleven surfaces over field and margin at whole multiples of 0.02 mm, where the prototype wrote six over the built box |

## Not core, not ported

`grow.py` (the cache of grown eyes), `make_networks.py`, `same_tissue.py`, `check_network.py`,
`compare.py`, `overlap.py`, `measure.py`, `write_measured.py`, `fit_layers.py`, `eyes.py`,
`draw.py`, `look.py`, `sheets.py`: scripts with which the prototype was built, looked at and
measured. What they measure is `vnv/capillary_anatomy.py`'s; the comparison of two fields is
test 50; the comparison with the prototype's networks is `tests/reference/compare.py` (work
package C).

## What the port adds that the prototype does not have

- `Layers.ring_noise`, `Layers.depth_noise`, `Layers.blend` as public methods (A), so that
  the pattern reads no private member and a subclass can replace a noise.
- `beds.rules`, `beds.GROW_NAMES`, `beds.BY_BED` (B): the rules of one bed out of the flat
  dictionary.
- `wiring.EyePlan` as a class with `twig`, `artery_on_top`, `warp`, `course_draws`, and the
  hook `DrawnRule` (D): the interface of section 4.
- `nerve_fibre.NerveFibreRequest`, `NerveFibreBed` (G): the interface of 3.6.
- `wiring._blocks` (H1): the blocks of a graph without a library.
- `capillaries.check_field`, `eye_layers`, the names `strand` and `pathway`, `tree_node` and
  `tree_segment`, the description of 1.3 (H2).
- `capillaries._flow` (K): the solve of 5.4.
- Checks of arguments everywhere, as the modules of the base have them.
