E = [
(
'''def test_a_way_ends_within_two_cells_of_a_node() -> None:
    """The cells in which a way ends are those of the nodes and those that two steps to a side
    reach from them; a node beside the lattice ends none in it."""
''',
'''def test_a_way_ends_within_one_cell_of_a_node() -> None:
    """The cells in which a way ends are those of the nodes and the four beside each of them; a
    node beside the lattice ends none in it. Were they more, a line would come to its end before
    it is near enough to a fine branch to stand on it (``test_retina_lines.py``)."""
'''),
(
'''                due[k, m] |= abs(k - i) + abs(m - j) <= 2 and i < cells.shape[0]
    np.testing.assert_array_equal(flow.ends, due)
    assert 13 < due.sum() < 26, "the second node lies at a corner of the lattice"
''',
'''                due[k, m] |= abs(k - i) + abs(m - j) <= 1 and i < cells.shape[0]
    np.testing.assert_array_equal(flow.ends, due)
    assert 5 < due.sum() < 10, "the second node lies at a corner of the lattice"
'''),
]
