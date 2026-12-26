def edit(path, pairs):
    s=open(path).read()
    for a,b in pairs:
        assert s.count(a)==1,(path,s.count(a),a[:90]); s=s.replace(a,b)
    open(path,"w").write(s)
edit("src/vivarium_eye_vessels/retina/layers.py",[
("""# The line about the fovea on which the inner retina has a given thickness is looked for
""","""# An oval pit is no wider than three times its height, and no higher than that times its width.
_MOST_OVAL = 0.5
# The line about the fovea on which the inner retina has a given thickness is looked for
"""),
("""    # how much wider than high the pit is: its radial scale in the direction t from the fovea is
    # multiplied by 1 + this times cos 2t, 0 being the horizontal; 0: it is not
    pit_oval=0.0,
""","""    # by how much the pit is wider than high beyond the zone that the engine keeps free: its
    # radial scale in the direction t from the fovea, 0 being the horizontal, is multiplied by
    # 1 + this times cos 2t; 0: by nothing
    pit_oval=0.0,
"""),
("""        distance ``r`` from the fovea: at the centre the pit is as wide and as oval as
        the zone that the vessels keep free, times the trait of the eye; beyond the
        rim the factor is 1.\"\"\"
""","""        distance ``r`` from the fovea: at the centre the pit is as wide and as oval as
        the zone that the vessels keep free, times the trait of the eye; beyond the
        rim that factor is 1. ``pit_oval`` makes the pit wider than high at every
        distance.\"\"\"
"""),
("""# trees. With them the superficial bed stays in the ganglion cell layer to the edge of the
# avascular zone, and the two deeper beds begin farther out, the intermediate one at its own
# depth and not on the sheet of the superficial one; and the outline of the zone is half as
# ragged: along it the vessels of published pictures of the superficial slab run in long
# threads.
""","""# trees. With them the superficial bed stays in the ganglion cell layer to the edge of the
# avascular zone, and the two deeper beds begin farther out, the intermediate one at its own
# depth and not on the sheet of the superficial one; and the outline of the zone is half as
# ragged: along it the vessels of published pictures of the superficial slab run in long
# threads. And the pit is wider than high: the dark middle of four published pictures of the
# deep slab is 1.31 times as wide as high (from its second moments), that of nine pictures of
# the model 1.25 times with it and 1.09 times without.
"""),
])
edit("tests/test_retina_layers.py",[
("""    \"\"\"``SIDE_TREE_LAYERS`` are six parameters that belong to fields with side trees. The
    model never takes them by itself: an eye that is given nothing has the defaults. With
    them the outline of the avascular zone strays half as far from its smooth contour, which
    is that of the defaults. The superficial bed keeps its own depth in the ganglion cell
""","""    \"\"\"``SIDE_TREE_LAYERS`` are seven parameters that belong to fields with side trees. The
    model never takes them by itself: an eye that is given nothing has the defaults. One of
    them makes the pit oval, and with it the surfaces of the retina and the smooth contour of
    the avascular zone, which else are those of the defaults. The outline of the zone strays
    half as far from that contour. The superficial bed keeps its own depth in the ganglion cell
"""),
("""    nothing and by default have to a quarter, and are asked more nowhere. The surfaces of the
    retina and, beyond the foveal slope, the length of every bed are those of the defaults,
    and the avascular zone and where the superficial bed is those of the defaults with that
    outline.\"\"\"
""","""    nothing and by default have to a quarter, and are asked more nowhere. Beyond the foveal
    slope the length of every bed is that of the defaults with that pit, and the avascular
    zone and where the superficial bed is those of the defaults with that pit and that
    outline.\"\"\"
"""),
("""    assert len(of_side_trees) == 6 and set(of_side_trees) < set(layers.LAYER_PARAMS)
    outline = {"ring_wobble": of_side_trees["ring_wobble"]}
    for seed in (SEED, 3, 2**63):
        ragged = layers_of(seed)
        assert ragged.params == layers.parameters()
        plain, model = layers_of(seed, outline), layers_of(seed, of_side_trees)
        assert model.params == {**ragged.params, **of_side_trees}
""","""    assert len(of_side_trees) == 7 and set(of_side_trees) < set(layers.LAYER_PARAMS)
    pit = {"pit_oval": of_side_trees["pit_oval"]}
    outline = {**pit, "ring_wobble": of_side_trees["ring_wobble"]}
    for seed in (SEED, 3, 2**63):
        assert layers_of(seed).params == layers.parameters()
        ragged = layers_of(seed, pit)
        plain, model = layers_of(seed, outline), layers_of(seed, of_side_trees)
        assert model.params == {**ragged.params, **of_side_trees}
"""),
("""def test_the_sheets_of_the_nerve_fibre_layer_keep_their_order_and_their_distances(
""","""def test_an_oval_pit_is_as_much_wider_than_high_as_its_number_says() -> None:
    \"\"\"With ``pit_oval`` q every layer has in the direction t at the distance r (1 + q cos 2t)
    what it has at r without it, as far as the layer follows the pit alone: so has the bump of
    the inner nuclear layer on the rim, whose place this test looks for, and the avascular
    zone with its smooth contour. Along the two diagonals nothing is moved. A number of more
    than 0.5 to either side is refused.\"\"\"
    quarter = np.pi / 2
    for oval in (0.09, -0.2):
        round_, model = layers_of(SEED), layers_of(SEED, {"pit_oval": oval})
        for theta, factor in ((0.0, 1 + oval), (quarter, 1 - oval), (-np.pi, 1 + oval)):
            zones = [float(one.zone_radius(np.array(theta))) for one in (round_, model)]
            assert zones[1] / zones[0] == pytest.approx(factor, rel=0.02)
            way = np.linspace(0.3, 1.8, 3001)
            bumps = []
            for one in (round_, model):
                surfaces = one.boundaries(way * np.cos(theta), way * np.sin(theta))
                bumps.append(way[np.argmax(surfaces["z_inl_opl"] - surfaces["z_ipl_inl"])])
            assert bumps[1] / bumps[0] == pytest.approx(factor, rel=0.03)
        way = np.linspace(0.0, 3.0, 301)
        for theta in (quarter / 2, -3 * quarter / 2):
            at = way * np.cos(theta), way * np.sin(theta)
            for name, depth in round_.boundaries(*at).items():
                np.testing.assert_allclose(model.boundaries(*at)[name], depth, atol=1e-12)
    for most in (0.5, -0.5):
        assert layers.parameters({"pit_oval": most})["pit_oval"] == most
        with pytest.raises(ValueError, match="'pit_oval' of the layer model is a number from"):
            layers.parameters({"pit_oval": 1.01 * most})


def test_the_sheets_of_the_nerve_fibre_layer_keep_their_order_and_their_distances(
"""),
])
edit("tests/test_retina_capillaries_side_trees.py",[
("""THE_LAYERS: dict[str, Any] = {
    "ring_wobble": (0.045, 0.10, 0.40),
""","""THE_LAYERS: dict[str, Any] = {
    "pit_oval": 0.09,
    "ring_wobble": (0.045, 0.10, 0.40),
"""),
("""    of a field with side trees. They are six, each another than the default. A field with
""","""    of a field with side trees. They are seven, each another than the default. A field with
"""),
("""    assert sum(in_force[name] != defaults[name] for name in defaults) == 6
""","""    assert sum(in_force[name] != defaults[name] for name in defaults) == 7
"""),
])
