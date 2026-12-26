"""The edges of the deeper beds never lie within the avascular zone, however oval the pit is; and the words."""
from pathlib import Path

WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")


def put(name, pairs):
    path = WT / name
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (name, text.count(old), old[:100])
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


put(
    "src/vivarium_eye_vessels/retina/layers.py",
    [
        (
            """wide and as oval as the zone that the vessels of the eye keep free, and wider than high by
``pit_oval`` beside that, which the avascular zone below does not follow. The nerve fibre layer
""",
            """wide and as oval as the zone that the vessels of the eye keep free, and beside that longer
along the horizontal through the fovea than along the vertical by ``pit_oval``, which the
avascular zone below does not follow. The nerve fibre layer
""",
        ),
        (
            """    # by how much the pit is wider than high beyond the zone that the engine keeps free: its
    # radial scale in the direction t from the fovea, 0 being the horizontal, is multiplied by
    # 1 + this times cos 2t; 0: by nothing. The avascular zone is that of the pit without this
""",
            """    # by how much the pit is longer along the horizontal through the fovea than along the
    # vertical, beyond the zone that the engine keeps free: its radial scale in the direction t
    # from the fovea, 0 being the horizontal, is multiplied by 1 + this times cos 2t; 0: by
    # nothing. The avascular zone is that of the pit without this
""",
        ),
        (
            """# threads. And the pit is wider than high, but not the avascular zone: the dark middle of four
# published pictures of the deep slab is 1.31 times as wide as high (from its second moments)
""",
            """# threads. And the pit is longer along the horizontal, but not the avascular zone: the dark
# middle of four published pictures of the deep slab is 1.31 times as wide as high (from its
# second moments)
""",
        ),
        (
            """    mean: the distances of ``svp_fall`` and ``dcp_fall`` ascend, ``zone_cap`` is above 0,
""",
            """    mean: the distances of ``svp_fall`` and ``dcp_fall`` ascend, ``zone_cap`` is above 0,
""",
        ),
        (
            """        rim that factor is 1. With ``oval`` the pit is wider than high by ``pit_oval`` at
        every distance.\"\"\"
""",
            """        rim that factor is 1. With ``oval`` the pit is longer along the horizontal by
        ``pit_oval`` at every distance.\"\"\"
""",
        ),
        (
            """        ``thickness_um`` in the directions ``theta``; with ``capped`` never beyond the
        share ``zone_cap`` of the zone that the vessels of the engine keep free, and with a
        pit that ``pit_oval`` has not made oval.\"\"\"
""",
            """        ``thickness_um`` in the directions ``theta``; with ``capped`` never beyond the
        share ``zone_cap`` of the zone that the vessels of the engine keep free, and with a
        pit that ``pit_oval`` has not made oval. That draws a line that is not capped inwards
        on two sides, but never into the avascular zone.\"\"\"
""",
        ),
        (
            """        radius = 0.5 * (nearer + farther)
        if not capped:
            return radius
        planned = plexus.avascular_zone_radius(self.anat, theta)
""",
            """        radius = 0.5 * (nearer + farther)
        if not capped and not self.params["pit_oval"]:
            return radius
        if not capped:
            of_the_zone = np.minimum(thickness_um, self.traits["t_crit"])
            return np.maximum(radius, self._contour(theta, of_the_zone, capped=True))
        planned = plexus.avascular_zone_radius(self.anat, theta)
""",
        ),
        (
            """        inner retina of the same eye with a ``pit_oval`` of 0 has that thickness; the lines
        outside it, at which the intermediate and the deep bed begin, are not held and take
        the retina as it is.
""",
            """        inner retina of the same eye with a ``pit_oval`` of 0 has that thickness; the lines
        outside it, at which the intermediate and the deep bed begin, are not held within that
        share and take the retina as it is, but never lie within the contour of the zone.
""",
        ),
    ],
)
