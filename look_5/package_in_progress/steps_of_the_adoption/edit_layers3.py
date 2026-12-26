def edit(path, pairs):
    s=open(path).read()
    for a,b in pairs:
        assert s.count(a)==1,(path,s.count(a),a[:90]); s=s.replace(a,b)
    open(path,"w").write(s)
edit("src/vivarium_eye_vessels/retina/layers.py",[
("""    # by how much the pit is wider than high beyond the zone that the engine keeps free: its
    # radial scale in the direction t from the fovea, 0 being the horizontal, is multiplied by
    # 1 + this times cos 2t; 0: by nothing
    pit_oval=0.0,
""","""    # by how much the pit is wider than high beyond the zone that the engine keeps free: its
    # radial scale in the direction t from the fovea, 0 being the horizontal, is multiplied by
    # 1 + this times cos 2t; 0: by nothing. The avascular zone is that of the pit without this
    pit_oval=0.0,
"""),
("""    def _pit_scale(self, theta: np.ndarray, r: np.ndarray) -> np.ndarray:
""","""    def _pit_scale(self, theta: np.ndarray, r: np.ndarray, oval: bool) -> np.ndarray:
"""),
("""        rim that factor is 1. ``pit_oval`` makes the pit wider than high at every
        distance.\"\"\"
""","""        rim that factor is 1. With ``oval`` the pit is wider than high by ``pit_oval`` at
        every distance.\"\"\"
"""),
("""        return near * (1.0 + self.params["pit_oval"] * np.cos(2.0 * theta))
""","""        return near * (1.0 + self.params["pit_oval"] * np.cos(2.0 * theta)) if oval else near
"""),
("""    def _thickness(self, x: np.ndarray, y: np.ndarray) -> dict[str, np.ndarray]:
        \"\"\"Thickness of every layer at places, mm, by the names of ``LAYER_NAMES``.\"\"\"
""","""    def _thickness(
        self, x: np.ndarray, y: np.ndarray, oval: bool = True
    ) -> dict[str, np.ndarray]:
        \"\"\"Thickness of every layer at places, mm, by the names of ``LAYER_NAMES``; without
        ``oval`` that of the same retina with a ``pit_oval`` of 0.\"\"\"
"""),
("""        pit = self._pit_scale(theta, r)
""","""        pit = self._pit_scale(theta, r, oval)
"""),
("""        ``thickness_um`` in the directions ``theta``; with ``capped`` never beyond the
        share ``zone_cap`` of the zone that the vessels of the engine keep free.\"\"\"
""","""        ``thickness_um`` in the directions ``theta``; with ``capped`` never beyond the
        share ``zone_cap`` of the zone that the vessels of the engine keep free, and with a
        pit that ``pit_oval`` has not made oval.\"\"\"
"""),
("""            thinner = self._inner(middle * cosine, middle * sine) < target
""","""            thinner = self._inner(middle * cosine, middle * sine, oval=not capped) < target
"""),
("""        With ``extra_um`` 0 it is the smooth contour of the avascular zone of the
        capillaries. That contour, and any line inside it, never leaves the share
        ``zone_cap`` of the zone that the vessels of the engine keep free; the lines
        outside it, at which the intermediate and the deep bed begin, are not held.
""","""        With ``extra_um`` 0 it is the smooth contour of the avascular zone of the
        capillaries. That contour, and any line inside it, never leaves the share
        ``zone_cap`` of the zone that the vessels of the engine keep free, and lies where the
        inner retina of the same eye with a ``pit_oval`` of 0 has that thickness; the lines
        outside it, at which the intermediate and the deep bed begin, are not held and take
        the retina as it is.
"""),
])
s=open("src/vivarium_eye_vessels/retina/layers.py").read(); i=s.index("    def _inner(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:"); print(s[i:i+420])
