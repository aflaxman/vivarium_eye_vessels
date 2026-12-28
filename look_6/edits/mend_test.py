E = [
(
"""    np.testing.assert_array_equal(flow.drains, without.drains)


##############################################
# The ways from cell to cell                 #
""",
"""    np.testing.assert_array_equal(flow.drains, without.drains)


def test_beside_an_edge_from_which_nothing_drains_no_direction_is_made() -> None:
    \"\"\"An edge turns the ways that there are and makes none. The bed lies outside a circle whose
    far side no branch reaches: there no cell has a direction, on the edge as little as beyond
    it, but for what the smoothing of the slope and of the ways carries from the cells that
    drain, 0.12 mm each and three cells of the wide lattice. On the side of the foot the ways
    beside the edge run along it.\"\"\"

    def outside(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.hypot(x, y) - 0.3

    given, cells, rule = branches([(0.6, 0.0)]), about(0.7), numbers()
    flow = flow_of(given, cells, rule, outside)
    x, y = cells.middles()
    away, off_the_edge = np.hypot(x - 0.6, y), np.abs(np.hypot(x, y) - 0.3)
    beyond_all = away > rule.reach + 2 * 0.12 + 3 * 4 * SIDE
    assert (beyond_all & (off_the_edge < 0.02)).sum() > 200
    assert not (flow.runs | flow.drains)[beyond_all].any()
    at_it = (off_the_edge < 0.02) & (away < 0.4)
    assert flow.runs[at_it].all()
    assert np.abs(np.cos(flow.angle - np.arctan2(y, x)))[at_it & (np.abs(y) > 0.1)].max() < 0.35


##############################################
# The ways from cell to cell                 #
""",
),
]
