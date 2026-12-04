# Note from the coordinator, 20:53 UTC, 3 December

The base changed under you: the fix of its two reviews was committed at 20:50 (commit 6acab4b on wip/capillaries-base;
1,362 tests pass; an independent check of the fix is running now, so one of these may still move). What follows is the
fixing colleague's own summary, not yet checked by anyone else. Read the files on disk again where your text names them.

What bears on version 3:
1. Defaults of the layer model that differ from the appendix of version 2 and have to be carried into version 3:
   `elm_to_bm` is (77.0, 14.0, 1.0), not (80, 9, 0.5) (the appendix formula gave 85.7 um in the central sector where
   test 9 asks for 89.2 within 3; fitted to the three rings: 89.4, 81.7, 77.2 against 89.2, 81.6, 77.4);
   `rpc_sheet_blend` is 20 um, not 10 (with 10 the second sheet of bed 0 moved 3.65 um per um of layer where test 13
   asks for at most 2; with 20 the steepest is 1.5). `LAYER_PARAMS['outer']` keeps two numbers where the appendix has
   three (the 222 lives in `outer_centre`).
2. `layers.Layers.fibre_axis(x, y)` returns radians in [0, pi) (it returned -pi to pi; section 1.1 of version 2 says
   [0, pi)). The prototype's own layers.py may differ: check before you say which package function replaces which
   prototype function.
3. New or changed signatures: `layers.Layers(seed, anat, engine_params, params=None, *, any_anatomy=False)` refuses an
   anatomy that is not that of the seed; `Layers.of_seed(seed, engine_overrides=None, params=None)` and
   `Layers.of_state(state, params=None)` are new; `Layers.zone_radius` gives NaN in a direction without such a line
   within 1.2 mm; `Layers.vessel_depth` refuses a radius outside 0 to 0.2 mm; `tissue.hash_u64 / hash01 / hash_normal(key,
   stream, *keys, any_stream=False)` refuse a stream that `tissue.STREAMS` does not have unless any_stream=True (the 42
   streams there are marked provisional: they are the honeycomb design's names; version 3 has to say which streams the
   pattern that stands uses, and the port adds them to STREAMS); `tissue.lattice / square_lattice / waves / noise` refuse
   a box that is inside out; `retina.whatever_numpy_reports` is the one decorator for computing the same however numpy
   reports floating-point events.
4. The exchange format: `interchange.validate`: the terminal ring (role 10) is of the superficial bed only (ROLE_BEDS);
   `interchange.load` names a missing or damaged file and unpickles nothing; a prefix that is a directory is refused.
   The fix asked that "the added rules of the format" (finding 15 of the reviews; see the commit message and
   tests/test_retina_interchange.py) be taken into section 1.3 of the specification: do that in version 3.
5. `vnv/capillary_anatomy.py`: `Network.nodes` and `.pieces` are now `.node_count` and `.piece_count`; `Network.margin`,
   `.held(with_margin=True)`, `.holds(box, with_margin=True)` are new; every measuring function refuses a window, ring
   or circle that the field (and margin) does not hold with a ValueError; `Target` has the new fields `kind` and
   `first_design` (constants MEASURED, UNSOURCED, REQUIRED, TARGET_KINDS), and the targets A4, A6, D6, H3, H4 are marked
   as belonging to the first design: section 7 of version 3 has to say what becomes of each.
6. What the fix marked "provisional because it belongs to one design": the 42 streams, the traits `ring_phase` and
   `lattice_angle`, the square root in `bed_length`, the plateaus, the roles and keys of the format. Version 3 decides
   each: kept, changed or struck, with the pattern that stands as the reason.
7. Nothing in the base holds a field against the edge of the retina (documented there as a limit; "the check belongs to
   a later work package"): give it to a work package of the port.
