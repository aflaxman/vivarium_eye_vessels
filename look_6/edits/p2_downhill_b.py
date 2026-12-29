E = [
('''    at_x: np.ndarray,
    at_y: np.ndarray,
    rule: Rule,
    around: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The direction, as a vector of length 1, in which each of the cells whose middles are
    ``at_x`` and ``at_y`` drains where a way round the origin counts ``around`` times, 0 and 0
    where it drains nowhere, and whether a branch lies within reach of it."""
    side = float(at_x[1, 0] - at_x[0, 0])
    places''', '''    at_x: np.ndarray,
    at_y: np.ndarray,
    side: float,
    rule: Rule,
    around: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The direction, as a vector of length 1, in which each cell of a lattice of ``side`` mm
    whose middles are ``at_x`` and ``at_y`` drains where a way round the origin counts
    ``around`` times, 0 and 0 where it drains nowhere, and whether a branch lies within reach
    of it."""
    places'''),
('''    way_x, way_y, near = _downhill(x, y, parent, at_x, at_y, rule, rule.around)
''', '''    bed = (x, y, parent, at_x, at_y, wide, rule)
    way_x, way_y, near = _downhill(*bed, rule.around)
'''),
('''            edge_x, edge_y, _ = _downhill(x, y, parent, at_x, at_y, rule, rule.around_edge)
''', '''            edge_x, edge_y, _ = _downhill(*bed, rule.around_edge)
'''),
]
