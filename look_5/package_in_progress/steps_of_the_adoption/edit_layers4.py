def edit(path, pairs):
    s=open(path).read()
    for a,b in pairs:
        assert s.count(a)==1,(path,s.count(a),a[:90]); s=s.replace(a,b)
    open(path,"w").write(s)
edit("src/vivarium_eye_vessels/retina/layers.py",[
("""    def _inner(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        \"\"\"Thickness of the inner retina at places, mm.\"\"\"
        layers = self._thickness(x, y)
""","""    def _inner(self, x: np.ndarray, y: np.ndarray, oval: bool = True) -> np.ndarray:
        \"\"\"Thickness of the inner retina at places, mm; without ``oval`` as
        :meth:`_thickness` has it.\"\"\"
        layers = self._thickness(x, y, oval)
"""),
("""# threads. And the pit is wider than high: the dark middle of four published pictures of the
# deep slab is 1.31 times as wide as high (from its second moments), that of nine pictures of
# the model 1.25 times with it and 1.09 times without.
""","""# threads. And the pit is wider than high, but not the avascular zone: the dark middle of four
# published pictures of the deep slab is 1.31 times as wide as high (from its second moments)
# and that of the superficial slab 1.05 times; of nine pictures of the model that of the deep
# slab is so OVAL_DEEP times, and 1.09 times without this, and that of the superficial slab
# OVAL_UPPER times.
"""),
])
edit("tests/test_retina_layers.py",[
("""    them makes the pit oval, and with it the surfaces of the retina and the smooth contour of
    the avascular zone, which else are those of the defaults. The outline of the zone strays
    half as far from that contour. The superficial bed keeps its own depth in the ganglion cell
""","""    them makes the pit oval, and with it the surfaces of the retina, which else are those of
    the defaults; the smooth contour of the avascular zone is that of the defaults in any case,
    and its outline strays half as far from it. The superficial bed keeps its own depth in the
    ganglion cell
"""),
("""    With ``pit_oval`` q every layer has in the direction t at the distance r (1 + q cos 2t)
""","""    With ``pit_oval`` q every layer has in the direction t at the distance r (1 + q cos 2t)
""") if False else
("""    what it has at r without it, as far as the layer follows the pit alone: so has the bump of
    the inner nuclear layer on the rim, whose place this test looks for, and the avascular
    zone with its smooth contour. Along the two diagonals nothing is moved. A number of more
    than 0.5 to either side is refused.\"\"\"
""","""    what it has at r without it, as far as the layer follows the pit alone: so has the bump of
    the inner nuclear layer on the rim, whose place this test looks for, and so have the lines
    outside the avascular zone at which the two deeper beds begin. The zone itself stays, its
    smooth contour and its outline to the last bit. Along the two diagonals nothing is moved.
    A number of more than 0.5 to either side is refused.\"\"\"
"""),
("""        for theta, factor in ((0.0, 1 + oval), (quarter, 1 - oval), (-np.pi, 1 + oval)):
            zones = [float(one.zone_radius(np.array(theta))) for one in (round_, model)]
            assert zones[1] / zones[0] == pytest.approx(factor, rel=0.02)
""","""        assert round_.zone_outline().tobytes() == model.zone_outline().tobytes()
        for theta, factor in ((0.0, 1 + oval), (quarter, 1 - oval), (-np.pi, 1 + oval)):
            for more, stretched in ((0.0, 1.0), (-10.0, 1.0), (32.0, factor), (40.0, factor)):
                line = [float(one.zone_radius(np.array(theta), more)) for one in (round_, model)]
                assert line[1] / line[0] == pytest.approx(stretched, rel=0.02)
                assert stretched != 1.0 or line[1] == line[0]
"""),
("""    pit = {"pit_oval": of_side_trees["pit_oval"]}
    outline = {**pit, "ring_wobble": of_side_trees["ring_wobble"]}
    for seed in (SEED, 3, 2**63):
        assert layers_of(seed).params == layers.parameters()
        ragged = layers_of(seed, pit)
""","""    pit = {"pit_oval": of_side_trees["pit_oval"]}
    outline = {**pit, "ring_wobble": of_side_trees["ring_wobble"]}
    for seed in (SEED, 3, 2**63):
        default = layers_of(seed)
        assert default.params == layers.parameters()
        ragged = layers_of(seed, pit)
        assert ragged.inner_edge().tobytes() == default.inner_edge().tobytes()
"""),
])
