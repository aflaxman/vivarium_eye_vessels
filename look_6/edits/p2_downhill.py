E = [
# --- the docstring of the module
('''   edge and of twice that where it leads towards it. Where no branch lies within ``reach``
   nothing drains.
''', '''   edge and of twice that where it leads towards it. Where no branch lies within ``reach``
   nothing drains.

   Ways are drawn out round the origin of the frame, which is the fovea: one that leads round
   it counts ``around`` times what one straight towards it does, and near the inner edge
   ``around_edge`` times, going over from the one to the other as a bell of ``around_edge_mm``.
   The plane with such ways is a cone about the origin, on which the shortest way to a branch
   is a straight line where the cone is laid flat; ``reach`` is measured on it as well.
'''),
('''   and two that meet are one from there on. Nearly all end on a branch; one with nothing ahead
   of it ends where it is. A line runs where ``from_mm2`` of the bed or more drain through a
   cell; it begins where so much has come together.
''', '''   and two that meet are one from there on. Nearly all end on a branch; one with nothing ahead
   of it ends where it is. A line runs where ``from_mm2`` of the bed or more drain through a
   cell; it begins where so much has come together. At the inner edge a line begins only where
   ``from_edge`` times as much has, the less the farther outside it, as a bell of
   ``from_edge_mm``: so the vessels at the edge are fewer and lie farther apart. A line that has
   begun goes on to the end of its way.
'''),
# --- the record
('''    finite number, a number below 0, one that is not above 0 where it has to be, a way along the
    branches that counts more than one beside them, a ``reach``, a ``weak`` or an ``edge_mm`` of
    more than 3 mm, an ``edge_mm`` of less than 0.001 mm, a pair that is none, falls or has a
    number above 100 mm, and more of a bed than 0.02 mm^2 before a line begins. How little of a
    bed that can be hangs on the lattice of the lines (:meth:`check_cells`).
''', '''    finite number, a number below 0, one that is not above 0 where it has to be, a way along the
    branches that counts more than one beside them, a ``reach``, a ``weak`` or the width of a bell
    of more than 3 mm, such a width of less than 0.001 mm, a pair that is none, falls or has a
    number above 100 mm, more of a bed than 0.02 mm^2 before a line begins, less at the inner edge
    than elsewhere or more than 20 times as much, and a way round the origin that counts less than
    a fifth of one towards it, or more. How little of a bed a line can need hangs on the lattice
    of the lines (:meth:`check_cells`).
'''),
('''    edge_mm: float = 0.16  # the width of the bell in which ways turn along the inner edge

''', '''    edge_mm: float = 0.16  # the width of the bell in which ways turn along the inner edge
    around: float = 0.75  # a mm round the origin costs so much of one towards it
    around_edge: float = 0.45  # and so much at the inner edge
    around_edge_mm: float = 0.25  # the width of the bell in which it goes over to the other
    from_edge: float = 2.5  # so many times from_mm2 has to drain at the inner edge
    from_edge_mm: float = 0.30  # the width of the bell in which that fades

'''),
('''        """How far (mm) from a cell of ``side`` mm the ways can begin at the most, and what turns
        them lie, from which it follows whether a line runs through it: were one longer, it alone
        would bring enough."""
        smoothed = _BELLS * (_SMOOTH_COST + _SMOOTH_WAY) + 3.0 * _COARSER * side
        return math.sqrt(2.0) * side * _enough(self, side) + smoothed
''', '''        """How far (mm) from a cell of ``side`` mm the ways can begin at the most, and what turns
        them lie, from which it follows whether a line runs through it: were one longer, it alone
        would bring enough, at the inner edge as well."""
        smoothed = _BELLS * (_SMOOTH_COST + _SMOOTH_WAY) + 3.0 * _COARSER * side
        most = math.ceil(self.from_edge * _enough(self, side))
        return math.sqrt(2.0) * side * most + smoothed
'''),
('''        from which it follows whether a line runs through it. Such a crown counts as a whole: by
        the way from the node to its foot and by how long all its branches are, wherever they
        lie."""
        return self.reach + self.upstream(side)
''', '''        from which it follows whether a line runs through it. Such a crown counts as a whole: by
        the way from the node to its foot and by how long all its branches are, wherever they
        lie. ``reach`` is farther round the origin, where a way counts less."""
        return self.reach / min(self.around, self.around_edge) + self.upstream(side)
'''),
('''        "edge_mm": (0.001, 3.0, "from 0.001 to 3 mm"),
    },
''', '''        "edge_mm": (0.001, 3.0, "from 0.001 to 3 mm"),
        "around": (0.2, 1.0, "a share from 0.2 to 1"),
        "around_edge": (0.2, 1.0, "a share from 0.2 to 1"),
        "around_edge_mm": (0.001, 3.0, "from 0.001 to 3 mm"),
        "from_edge": (1.0, 20.0, "a number from 1 to 20"),
        "from_edge_mm": (0.001, 3.0, "from 0.001 to 3 mm"),
    },
'''),
('''    above_0=("reach", "edge_mm"),
''', '''    above_0=("reach", "edge_mm", "around_edge_mm", "from_edge_mm"),
'''),
# --- the cost
('''def _costs(
    x: np.ndarray, y: np.ndarray, parent: np.ndarray, places: np.ndarray, rule: Rule
) -> tuple[np.ndarray, np.ndarray]:
    """What it costs (mm) to drain from every one of some ``places``, (n, 2), and whether a
    branch lies within reach of it. No place costs more than one out of reach."""
    along, crown = _along_the_branches(x, y, parent)
''', '''def _laid_flat(x: np.ndarray, y: np.ndarray, around: float, turns: int = 0) -> np.ndarray:
    """Where places lie, (n, 2), once the plane is a cone about the origin, on which a way round
    it is ``around`` times as long, and that cone is cut open and laid flat: as far from the
    origin as before, at ``around`` times their angle, ``turns`` times round it added. A place
    that comes to lie more than half round has none and is NaN."""
    far, angle = np.hypot(x, y), around * (np.arctan2(y, x) + 2.0 * math.pi * turns)
    far = np.where(np.abs(angle) <= math.pi, far, np.nan)
    return np.column_stack([far * np.cos(angle), far * np.sin(angle)])


def _costs(
    x: np.ndarray,
    y: np.ndarray,
    parent: np.ndarray,
    places: np.ndarray,
    rule: Rule,
    around: float,
) -> tuple[np.ndarray, np.ndarray]:
    """What it costs (mm) to drain from every one of some ``places``, (n, 2), and whether a
    branch lies within reach of it, where a way round the origin counts ``around`` times. No
    place costs more than one out of reach."""
    along, crown = _along_the_branches(x, y, parent)
'''),
('''    most = 2.0 * rule.reach + rule.weak
    cost, near = np.full(len(places), most), np.zeros(len(places), dtype=bool)
    if len(x):
        tree = cKDTree(np.column_stack([x, y]))
        nearest = np.arange(1, min(_NEAREST, len(x)) + 1)
''', '''    most = 2.0 * rule.reach + rule.weak
    cost, near = np.full(len(places), most), np.zeros(len(places), dtype=bool)
    nodes = np.column_stack([x, y])
    if around < 1.0:
        # a node is there once for each way round the origin on which a place can come to it
        nodes = np.vstack([_laid_flat(x, y, around, turns) for turns in (0, -1, 1)])
        there = ~np.isnan(nodes[:, 0])
        nodes, of_node = nodes[there], np.r_[np.tile(of_node[:-1], 3)[there], 0.0]
        places = _laid_flat(*places.T, around)
    if len(nodes):
        tree = cKDTree(nodes)
        nearest = np.arange(1, min(_NEAREST, len(nodes)) + 1)
'''),
# --- downhill
('''def towards_the_feet(
    side: float,
''', '''def _downhill(
    x: np.ndarray,
    y: np.ndarray,
    parent: np.ndarray,
    at_x: np.ndarray,
    at_y: np.ndarray,
    rule: Rule,
    around: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The direction, as a vector of length 1, in which each of the cells whose middles are
    ``at_x`` and ``at_y`` drains where a way round the origin counts ``around`` times, 0 and 0
    where it drains nowhere, and whether a branch lies within reach of it."""
    side = float(at_x[1, 0] - at_x[0, 0])
    places = np.column_stack([at_x.ravel(), at_y.ravel()])
    cost, near = (v.reshape(at_x.shape) for v in _costs(x, y, parent, places, rule, around))
    smooth = ndimage.gaussian_filter(cost, _SMOOTH_COST / side, truncate=_BELLS)
    slope_x, slope_y = np.gradient(smooth, side)
    if around < 1.0:
        # the straight way down the cone, as a way in the plane: what of it leads round the
        # origin is steeper by 1 / around on the cone, and longer by as much in the plane
        far = np.maximum(np.hypot(at_x, at_y), 1e-6)
        out_x, out_y = at_x / far, at_y / far
        out = slope_x * out_x + slope_y * out_y
        round_it = (slope_y * out_x - slope_x * out_y) / around**2
        slope_x, slope_y = out * out_x - round_it * out_y, out * out_y + round_it * out_x
    return *_of_length_1(-slope_x, -slope_y), near


def towards_the_feet(
    side: float,
'''),
('''    its foot, -1 for a foot. ``outside(x, y)`` is how far (mm) a place lies outside the inner
    edge of the bed, None for a bed without one."""
''', '''    its foot, -1 for a foot. ``outside(x, y)`` is how far (mm) a place lies outside the inner
    edge of the bed, None for a bed without one, whose ways lead round the origin by ``around``
    alone."""
'''),
('''    at_x, at_y = np.meshgrid(*at, indexing="ij")
    places = np.column_stack([at_x.ravel(), at_y.ravel()])
    cost, near = (v.reshape(count) for v in _costs(x, y, parent, places, rule))
    smooth = ndimage.gaussian_filter(cost, _SMOOTH_COST / wide, truncate=_BELLS)
    way_x, way_y = _of_length_1(*(-slope for slope in np.gradient(smooth, wide)))
    if outside is not None:
        way_x, way_y = _of_length_1(
            *_along_the_edge(way_x, way_y, outside(at_x, at_y), wide, rule)
        )
''', '''    at_x, at_y = np.meshgrid(*at, indexing="ij")
    way_x, way_y, near = _downhill(x, y, parent, at_x, at_y, rule, rule.around)
    if outside is not None:
        off = outside(at_x, at_y)
        if rule.around_edge != rule.around:
            edge_x, edge_y, _ = _downhill(x, y, parent, at_x, at_y, rule, rule.around_edge)
            at_the_edge = _bell(off, rule.around_edge_mm)
            way_x, way_y = _of_length_1(
                way_x + at_the_edge * (edge_x - way_x), way_y + at_the_edge * (edge_y - way_y)
            )
        way_x, way_y = _of_length_1(*_along_the_edge(way_x, way_y, off, wide, rule))
'''),
('''def _along_the_edge(
    way_x: np.ndarray, way_y: np.ndarray, outside: np.ndarray, side: float, rule: Rule
''', '''def _bell(outside: np.ndarray, wide: float) -> np.ndarray:
    """What is 1 at the inner edge and inside it, and fades as a bell of ``wide`` mm with how far
    (mm) places lie outside it."""
    return np.exp(-(np.clip(outside / wide, 0.0, 16.0) ** 2))


def _along_the_edge(
    way_x: np.ndarray, way_y: np.ndarray, outside: np.ndarray, side: float, rule: Rule
'''),
('''    off = np.clip(outside / rule.edge_mm, 0.0, 16.0)
    at_the_edge, about_it = np.exp(-(off**2)), np.exp(-((0.5 * off) ** 2))
''', '''    at_the_edge, about_it = (_bell(outside, wide * rule.edge_mm) for wide in (1.0, 2.0))
'''),
# --- the streams
('''def streams(
    flow: Flow,
    angle: np.ndarray,
    height: np.ndarray,
    allowed: np.ndarray,
    side: float,
    rule: Rule,
) -> np.ndarray:
''', '''def _on_to_the_end(line: np.ndarray, onto: np.ndarray) -> np.ndarray:
    """The cells of ``line`` and all those to which a way leads on from one of them."""
    line, onto = line.ravel().copy(), onto.ravel()
    front = np.flatnonzero(line)
    while len(front):
        leads = np.unique(onto[front])
        leads = leads[leads >= 0]
        front = leads[~line[leads]]
        line[front] = True
    return line


def streams(
    flow: Flow,
    angle: np.ndarray,
    height: np.ndarray,
    allowed: np.ndarray,
    outside: np.ndarray | None,
    side: float,
    rule: Rule,
) -> np.ndarray:
'''),
('''    each, which strays from that of the flow, ``height`` the height of the filtered noise in its
    local spread, ``allowed`` where a line may run, and ``side`` the side of a cell (mm). With a
    ``from_mm2`` of 0 there is none."""
''', '''    each, which strays from that of the flow, ``height`` the height of the filtered noise in its
    local spread, ``allowed`` where a line may run, ``outside`` how far (mm) each lies outside the
    inner edge of the bed, None for a bed without one, and ``side`` the side of a cell (mm). With
    a ``from_mm2`` of 0 there is none."""
'''),
('''    onto[flow.ends] = -1
    line = _gathered(onto, allowed, enough) >= enough
''', '''    onto[flow.ends] = -1
    if outside is None or rule.from_edge == 1.0:
        line = _gathered(onto, allowed, enough) >= enough
    else:
        needs = enough * (1.0 + (rule.from_edge - 1.0) * _bell(outside, rule.from_edge_mm))
        begins = _gathered(onto, allowed, math.ceil(rule.from_edge * enough)) >= needs
        line = _on_to_the_end(begins, onto).reshape(allowed.shape)
'''),
('''    line = streams(flow, angle, height, allowed, side, rule)
''', '''    line = streams(flow, angle, height, allowed, outside, side, rule)
'''),
]
