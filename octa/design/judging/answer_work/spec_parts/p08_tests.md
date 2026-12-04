## 8. Tests

Each is a function of a test file. Version 1 ran nearly all of them on one field of 1.2 mm at
the fovea, which holds no bed of the nerve fibre layer, no disc, no thin bed, no vessel near
the limits in depth and in most eyes hardly a kept artery, so that many passed empty (attack,
fault 24). There are now three fixtures of one grown eye, built once per test session:

- **fovea**: 1.2 x 1.2 mm at (0, 0);
- **disc edge**: 1.5 x 1.5 mm centred on the temporal edge of the disc (disc centre less one
  disc radius in x);
- **periphery**: 1.5 x 1.5 mm at (-4.24, 4.24).

The eye is chosen and pinned in work package 9 so that the fovea fixture holds at least 1 mm
of kept artery of 20 um or more, the disc-edge fixture all three sheets of bed 0 and a vessel
thinner than 60 um across the disc edge, and the periphery fixture a kept vessel whose wall
by rule 2 of 3.4 lies below z_inl_opl - 6 um. A test that needs something a fixture lacks
fails; it does not pass empty. "network" is `capillaries.network` on a fixture; "all three"
means the test runs on each.

**tissue** (`tests/test_retina_tissue.py`)
1. `hash_u64` of fixed keys equals pinned numbers (catches any change of the hash).
2. `seed_key` differs for seeds 1, 2^63 + 1, 2^64 + 1 and 10^30.
3. `lattice` and `square_lattice` of a box are the points of a larger box that fall in it,
   exactly.
4. `noise` of a point is the same number wherever the point stands in the array.
5. The module holds no call that makes a generator (`default_rng`, `RandomState`, `Generator`).
6. The names of `STREAMS` are those of 6.1 in their order, each number once.

**layers** (`tests/test_retina_layers.py`)
7. Boundaries are in order at 10,000 random places of 20 eyes, the outer ones included; all
   thicknesses positive.
8. The inner retina on `zone_radius` is *t_crit* to 1e-6 mm wherever the cap does not act, and
   `zone_radius` <= 0.93 `avascular_zone_radius` everywhere; `zone_radius(theta, 20)` and
   `(theta, 32)` are closed lines outside it.
9. Sector means of 40 eyes are within 4 um of Najeeb's table in every ring sector of every
   layer (pinned from E7: largest today 3.8), and the distance from `z_elm` to `z_bm` is
   within 3 um of 89, 81 and 79 um in the centre, the inner and the outer ring.
10. Traits of a seed are the same with the grown state and with `plexus.eye_anatomy(seed)`;
    and an eye grown with `faz_radius` 0.5 has the pit of that parameter (its `sigma` at the
    fovea is *pit_width* R_e / 0.5), which a copied constant would miss.
11. `plexus.run(seed)` and the node table are bit for bit the same before and after a
    `Layers` and a `network` of that seed; the state of the engine's generator is unchanged.
12. An unknown parameter name, a string for a number and a list of another length raise
    `ValueError`.
13. `bed_present` of beds 2 and 3 is true at (-6, 0) and of bed 3 at (-8, 0) in a model with
    *t_crit* at 85 um and `layer_scale` at exp(-0.1) (the retina is thinner there than
    *t_crit* + 32 um); the levels of the sheets of bed 0 are continuous in the thickness of
    the layer (no step above 2 um per um of thickness); `vessel_depth` of a vessel of 12 um
    along a straight line through the edge of the disc changes by less than 20 um between
    places 12 um apart (version 1 stepped by 118 to 151 um there: attack, fault 17).

**hemo** (`tests/test_retina_hemo.py`)
14. A ladder of known conductances gives the pressures of the closed form.
15. Relative viscosity at 6 um and haematocrit 0.45 is 10.0 within 0.1 (Secomb and Pries).
16. A component without a fixed node is returned as not solved, not as a wrong number.

**beds** (`tests/test_retina_beds.py`)
17. `plexus_mesh` on a uniform density: length per area is 1.945 sqrt(n) within 3 % from 11 to
    44 mm/mm2 and within 6 % at 5 mm/mm2; every junction has three edges away from the border
    of the box.
18. With a density that falls from 30 to 5 mm/mm2 across the box: the mesh of a box agrees
    with the mesh of a box 1 mm larger, in the part of the smaller box more than 0.6 mm inside
    it: same edges by their pair of cells, same junction places to 1e-9 mm. (Version 1 tested
    a uniform density, where the reach is smallest.)
19. No edge runs between two empty cells; every edge between an empty cell and a cell of the
    bed is flagged as a border edge with the centre of its empty cell, and the border edges
    about an empty region are closed chains.
20. With two rows of `always` points by the rule of 3.2, step 4, on a circle and on an outline
    with bends of 0.1 mm radius, and cells of the bed behind them: the border edges whose
    empty cell lies inside are one closed chain within 30 um of the outline.
21. `radial_bed`: no two capillaries of a sheet nearer than their gap side by side; none
    present where `present` is false.
22. The sleeve of 3.2, step 3, on a straight line through a uniform bed, with R + c = 40 um
    (kind 1 within 40 um of the line, kind 3 within 12 um, kind 2 within 92 um): no point of an
    edge lies nearer than 30 um to the line.

**fields** (`tests/test_retina_fields.py`)
23. Every segment of the node table is either kept or pathway by its flow; the cut does not
    depend on the calibre trait: a seed grown with `eye_caliber_sd` 0 and with 0.2 has the
    same flag for every row that has a site, compared by (site, type) (the two node tables
    have another number of rows: attack, fault 26).
24. The outline of the ring is a closed polygon that does not cross itself and whose area is
    within 3 % of that of R_w in an eye whose vessels do not move it; no piece of a drawn
    vessel has its wall nearer to it than 30 um; for a seed that has a twig inside
    R_w (seed 3003 of the rig is one) the outline differs from the one made without the node
    table, by the share and the distance that `meta["avascular_zone"]["moved_by_vessels"]`
    reports.
25. `kind` of bed 1 on the fovea fixture: 0 at every place within 60 um of a kept vein that
    lies farther than 0.3 mm from every kept artery and from the outline of the ring; 0 at
    every place within 60 um of a piece of a kept artery that lies within 50 um of the
    outline, as far as the place is farther than 46 um from the outline itself; where
    `target_length` is 0 the kind is 1, or 2 in the band about the outline; where it is
    positive the kind is 1 or 3 only within R + c of the axis of a kept artery.
26. `fields` does not import `wiring` or `capillaries` (the import graph of 1.1).

**wiring** (`tests/test_retina_wiring.py`)
27. Feeding and draining cells alternate; every place of the plan can hold a place by 5.1,
    item 2; every place has a tie or is listed as dropped; no tie is longer than its reach;
    no tie passes inside the outline of the ring.
28. Over 20 eyes the venous kinds drawn have their shares within 0.03 of the table. (The
    share of arterial pathways that dive straight is target E2, not a test: it is no longer
    drawn.)
29. Arterial tree flow: at every arterial node of the node table, and at every root, flow in
    equals the flows of the children plus the demands that enter there, to 1e-12; the root of
    the tree carries *blood_flow*.
30. The plan of an eye is the same object whatever field is asked for afterwards.
31. A node table with its rows in another order gives the same plan (pathway names, kinds,
    places, roots), and a network of the fovea fixture from it has the same crossings with the
    same vessel on top.
32. The order of 5.2 needs nothing from a later step: the plan made with the collecting
    venules, then the feeding ties, then the draining ties is the same when the feeding and
    the draining ties are made in the other order.
33. A plan made with a subclass of `Layers` that takes bed 3 away from a disc of 0.3 mm has no
    place and no foot there and the same places of beds 1 and 2 as the plan without it.

**capillaries** (`tests/test_retina_capillaries.py`)
34. `validate` passes on all three: ids valid, no piece of no length, no piece twice, no node
    unused, dtypes and roles as in 1.3, `kind` and `bed` as their definitions.
35. Pieces of roles 0 and 1 lie on the segments of the node table (within 1e-9 mm) with its
    radii, and cover all of their length inside field and margin (all three).
36. No node with one vessel inside field and margin, but for the tips of the node table and
    the two nodes of the node table that have no parent; no tip without a root within 30 um
    (E1) (all three).
37. Every piece that is not of the node table is joined to a drawn artery and to a drawn
    vein (all three).
38. F1 on all three; every piece has a finite flow; in every piece of roles 2 to 12 the flow
    is what the law of 5.4 gives for the pressures of the table (to 1e-9 of the flow), but
    for the pieces of an arterial tie between its root and its first junction.
39. No piece of any role but 0 and 1 inside the ring polygon, and no piece of roles 0 and 1
    with its wall inside it (D3); the ring is one closed chain (D6) (fovea).
40. H1, H2 and G4 on all three, as counts that must be 0; on the periphery fixture at least
    one kept vessel has a negative depth less radius, and `z_ilm` is negative there.
41. Every node of bed b lies between the boundaries that 2.2 names for it (all three; on the
    disc-edge fixture bed 0 has nodes of three sheets).
42. No junction of roles 2 to 12 has more than three vessels, but for the places, which have
    four, and the feet of collecting venules.
43. Every place of the plan inside field and margin is a junction of its bed with its tie;
    `places_far`, `repaired` and `unsolved` of `meta["flow"]` are empty on all three (H4).
44. A network made with a plan and a `layers` argument of another model raises `ValueError`.
45. Twice in one process and in two processes with different hash seeds: identical bytes.
46. `flow=False` gives the same geometry and lumens as `flow=True`.
47. On each of the three fixtures, the field against a field twice as wide about the same
    centre: J1. (Version 1 compared two fields at the fovea, where the reach of every rule is
    smallest.)
48. With `NPY_DISABLE_CPU_FEATURES` set to drop AVX-512 where the processor has it: the same
    rows, values within the tolerances of 1.2 (the test that units fails). Where the processor
    has no such feature the test is skipped, not passed.
49. A pinned network of the fovea fixture: the hash of what is whole (the names of the
    strands, roles, beds, kinds, the pairs of nodes of the graph by their names) equals a
    pinned number, and places, lumens and flows agree with a stored table to the tolerances
    of 1.2 (to catch a change of scipy's triangulation or solver; a hash of rounded numbers
    would differ between code paths of numpy though nothing is wrong: attack, fault 25).
50. `check_field` accepts the four standard fields of 1.1, a 6 mm field on the disc and a 12
    mm field at the fovea, and raises `ValueError` for a field at (13, 3) and for a 12 mm field centred
    between fovea and disc; `network` of the temporal field runs and reports `to_fine_edge`.
51. With a subclass of `Layers` that takes bed 3 away from a disc of 0.3 mm (and the plan made
    from it): the capillaries of beds 1 and 2 are the same piece for piece in place and lumen;
    bed 3 is the same from 0.7 mm outside the hole; `network` does not raise.
52. I1 on the fovea fixture as a bound: beside its kept arteries of 20 um or more the
    capillary length of bed 1 within 20 um of the wall is below a fifth of the plateau (the
    target is a tenth; the test is there to catch a sleeve that leaks, as growth's does); and
    I4: beside its kept veins the bed reaches half of its plateau within 10 um of the wall.
53. The layer grid holds the eleven arrays of 1.3 in order of depth at every grid point; by
    each of the three slab rules of section 7 at least 95 % of the length of the deep bed of
    the periphery fixture lies in the deep slab (K1 itself is measured between 1 and 3 mm, in
    the report).

**targets** (`tests/test_vnv_capillary_anatomy.py`)
54. Each measuring function of section 7 on a synthetic network with a known answer (a
    honeycomb of known length per area and loop area; a ladder of known speeds).
55. The functions reproduce the anatomy judge's numbers on one network of each prototype kept
    as test data (outside the package if it is large).

