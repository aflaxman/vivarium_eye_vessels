E = [
('''    allowed: np.ndarray,
    outside: np.ndarray | None,
    side: float,
    rule: Rule,
) -> np.ndarray:
''', '''    allowed: np.ndarray,
    side: float,
    rule: Rule,
    outside: np.ndarray | None = None,
) -> np.ndarray:
'''),
('''    local spread, ``allowed`` where a line may run, ``outside`` how far (mm) each lies outside the
    inner edge of the bed, None for a bed without one, and ``side`` the side of a cell (mm). With
    a ``from_mm2`` of 0 there is none."""
''', '''    local spread, ``allowed`` where a line may run, ``side`` the side of a cell (mm), and
    ``outside`` how far (mm) each cell lies outside the inner edge of the bed, None for a bed
    without one. With a ``from_mm2`` of 0 there is none."""
'''),
('''    line = streams(flow, angle, height, allowed, outside, side, rule)
''', '''    line = streams(flow, angle, height, allowed, side, rule, outside)
'''),
]
