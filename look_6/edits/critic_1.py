# The points R2, R3, R5 and R9 of the first critical reader, in downhill.py.
E = [
("""**The same tissue from every box.** The lattice lies at absolute coordinates, nothing is drawn
at random here, and whether a line runs in a cell follows from the nodes within
:meth:`Rule.reads` of it and from the noise within that of it, less ``reach``. Lengths are mm,
an angle is in radians from +x towards +y, and a node without a parent is a foot.
\"\"\"
""",
"""**The same tissue from every box.** The lattice lies at absolute coordinates, nothing is drawn
at random here, and whether a line runs in a cell follows from the crowns that have a node
within :meth:`Rule.reads` of it, each as a whole, and from the noise within
:meth:`Rule.upstream` of it, which is filtered elsewhere and reads what it reads there. Lengths
are mm, an angle is in radians from +x towards +y, and a node without a parent is a foot.
\"\"\"
"""),
("""# to its end before it is near enough to a fine branch to stand on it.
_ENDS_WITHIN = 1
""",
"""# to its end before it is near enough to a fine branch to stand on it.
_ENDS_WITHIN = 1
# So many cells have to drain through one at the least for a line to run there. With one or two
# every cell is a line, and a plane of lines has no middle: the bed would be left empty.
_FEWEST_CELLS = 8
"""),
("""    bound, is refused when the record is made, with a ``ValueError`` that names it: what is no
    finite number, a number below 0, one that is not above 0 where it has to be, a way along the
    branches that counts more than one beside them, a reach of more than 3 mm, a pair that is
    none or falls, and more of a bed than 0.02 mm^2 before a line begins.
    \"\"\"
""",
"""    bound, is refused when the record is made, with a ``ValueError`` that names it: what is no
    finite number, a number below 0, one that is not above 0 where it has to be, a way along the
    branches that counts more than one beside them, a ``reach``, a ``weak`` or an ``edge_mm`` of
    more than 3 mm, an ``edge_mm`` of less than 0.001 mm, a pair that is none, falls or has a
    number above 100 mm, and more of a bed than 0.02 mm^2 before a line begins. How little of a
    bed that can be hangs on the lattice of the lines (:meth:`check_cells`).
    \"\"\"
"""),
("""    def __post_init__(self) -> None:
        _DOOR.check(self)

    def upstream(self, side: float) -> float:
""",
"""    def __post_init__(self) -> None:
        _DOOR.check(self)

    def check_cells(self, side: float) -> None:
        \"\"\"Refuse, by its name, less of a bed before a line begins than eight cells of ``side`` mm,
        with which nearly every cell would be a line. 0, with which no way is one, is taken.\"\"\"
        least = _FEWEST_CELLS * side**2
        if 0.0 < self.from_mm2 < 0.999 * least:
            cells = f"{_FEWEST_CELLS} cells of the lattice of the lines, {least:.4g} mm^2"
            raise _DOOR.refused("from_mm2", f"0, or at least {cells}", self.from_mm2)

    def upstream(self, side: float) -> float:
"""),
("""    def reads(self, side: float) -> float:
        \"\"\"How far (mm) from a cell of ``side`` mm the node of a branch can lie at the most from
        which it follows whether a line runs through it.\"\"\"
""",
"""    def reads(self, side: float) -> float:
        \"\"\"How far (mm) from a cell of ``side`` mm the nearest node of a crown can lie at the most
        from which it follows whether a line runs through it. Such a crown counts as a whole: by
        the way from the node to its foot and by how long all its branches are, wherever they
        lie.\"\"\"
"""),
("""        "reach": (0.0, 3.0, "at most 3 mm"),
        "weak": (0.0, 3.0, "at most 3 mm"),
    },
)
""",
"""        "reach": (0.0, 3.0, "at most 3 mm"),
        "weak": (0.0, 3.0, "at most 3 mm"),
        "weak_mm": (0.0, 100.0, "two lengths of at most 100 mm"),
        "edge_mm": (0.001, 3.0, "from 0.001 to 3 mm"),
    },
)
"""),
("""    \"\"\"The directions of a lattice of ``side`` mm, turned along the inner edge of the bed near
    it; a cell without one is given none. ``outside`` is how far (mm) the cells lie outside
    that edge.\"\"\"
""",
"""    \"\"\"The directions of a lattice of ``side`` mm, turned along the inner edge of the bed near
    it; a cell without one is given none, and where ``outside``, how far (mm) the cells lie
    outside that edge, does not say on which side it lies, a direction stays what it was.\"\"\"
"""),
("""    turned = np.where(np.hypot(way_x, way_y) > 0.0, turned, 0.0)
    beside = about_it * turned + (1.0 - about_it) * beside
    return away * out_x - beside * out_y, away * out_y + beside * out_x
""",
"""    turned = np.where(np.hypot(way_x, way_y) > 0.0, turned, 0.0)
    beside = about_it * turned + (1.0 - about_it) * beside
    flat = (out_x == 0.0) & (out_y == 0.0)
    return (
        np.where(flat, way_x, away * out_x - beside * out_y),
        np.where(flat, way_y, away * out_y + beside * out_x),
    )
"""),
("""    ``flow`` is what :func:`towards_the_feet` gives for the cells, ``angle`` the direction in
    each, which strays from that of the flow, ``height`` the height of the filtered noise in its
    local spread, ``allowed`` where a line may run, and ``side`` the side of a cell (mm).\"\"\"
    enough = _enough(_DOOR.taken(rule, Rule), side)
""",
"""    ``flow`` is what :func:`towards_the_feet` gives for the cells, ``angle`` the direction in
    each, which strays from that of the flow, ``height`` the height of the filtered noise in its
    local spread, ``allowed`` where a line may run, and ``side`` the side of a cell (mm). With a
    ``from_mm2`` of 0 there is none.\"\"\"
    rule = _DOOR.taken(rule, Rule)
    if rule.from_mm2 == 0.0:
        return np.zeros(allowed.shape, dtype=bool)
    enough = _enough(rule, side)
"""),
]
