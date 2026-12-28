E = [
("""AT_MOST = dict(from_mm2=0.02, road=1.0, reach=3.0, weak=3.0)
""",
"""AT_MOST = dict(from_mm2=0.02, road=1.0, reach=3.0, weak=3.0, edge_mm=3.0)
"""),
("""    \"\"\"Text, nothing, a truth value, what is no finite number and a number below 0 are refused
    under every name; 0 where a number has to be above it; more than the greatest that a number
    may be; and a pair that is none or falls.\"\"\"
""",
"""    \"\"\"Text, nothing, a truth value, what is no finite number and a number below 0 are refused
    under every name; 0 where a number has to be above it; more than the greatest that a number
    may be, and a bell of less than 0.001 mm; and a pair that is none, falls or has a number above
    100.\"\"\"
"""),
("""            refused(name, words, weak_mm=value)
        assert numbers(weak_mm=(0.3, 0.3)).weak_mm == (0.3, 0.3)
        return
""",
"""            refused(name, words, weak_mm=value)
        for value in ((0.3, 100.1), (1e300, 1e300)):
            refused(name, "two lengths of at most 100 mm", weak_mm=value)
        for value in ((0.3, 0.3), (0.3, 100.0)):
            assert numbers(weak_mm=value).weak_mm == value
        return
"""),
("""        refused(name, f"(at most|to) {most:g}", **{name: most + 1e-9})
        assert getattr(numbers(**{name: most}), name) == most


""",
"""        refused(name, f"(at most|to) {most:g}", **{name: most + 1e-9})
        assert getattr(numbers(**{name: most}), name) == most
    if name == "edge_mm":
        refused(name, "from 0.001 to 3 mm", edge_mm=0.00099)
        assert numbers(edge_mm=0.001).edge_mm == 0.001


@pytest.mark.parametrize("side", (0.005, SIDE, 0.01))
def test_so_little_of_a_bed_that_every_cell_would_be_a_line_is_refused(side: float) -> None:
    \"\"\"Where a line begins with what drains from fewer than eight cells, it is refused for the
    lattice on which it is so little, by the name of the number and with the least that it can be
    there; 0, with which no way is a line, is taken. With one cell every cell of a bed that drains
    is a line, with sixteen most are none.\"\"\"
    words = f"0, or at least 8 cells of the lattice of the lines, {8 * side**2:.4g} mm"
    told = rf"^Number 'from_mm2' of the rule of the ways of the deep bed is {words}\\^2; got "
    for cells in (1e-6, 1.0, 4.0, 7.9):
        with pytest.raises(ValueError, match=told):
            numbers(from_mm2=cells * side**2).check_cells(side)
    for cells in (0.0, 8.0, 64.0):
        assert numbers(from_mm2=cells * side**2).check_cells(side) is None
    shape = (40, 40)
    flow, height = a_flow(np.zeros(shape)), np.random.default_rng(2).normal(size=shape)
    every = np.ones(shape, dtype=bool)
    for cells, least, most in ((0, 0.0, 0.0), (1, 1.0, 1.0), (16, 0.05, 0.6)):
        rule = numbers(from_mm2=cells * side**2)
        line = downhill.streams(flow, flow.angle, height, every, side, rule)
        assert least <= line.mean() <= most


"""),
("""##############################################
# The ways from cell to cell                 #
##############################################
""",
"""@pytest.mark.parametrize("held", (0.0, 0.05, 5.0))
def test_an_edge_that_does_not_say_its_side_turns_no_way(held: float) -> None:
    \"\"\"How far a place lies outside the inner edge can be one number everywhere, or be held at one
    far from it. Such a number does not say on which side the edge lies: a bed told it drains as
    one without an edge, and one whose distance is held a little way out turns its ways beside the
    edge alone.\"\"\"
    given, cells, rule = some_crowns(5), about(0.5), numbers()
    without = flow_of(given, cells, rule)
    flat = flow_of(given, cells, rule, lambda x, y: np.full(x.shape, held))
    assert without.runs.any()
    np.testing.assert_array_equal(flat.runs, without.runs)
    assert off_by(flat.angle, without.angle)[flat.runs].max() < 1e-6
    held_far_out = flow_of(given, cells, rule, lambda x, y: np.minimum(x + 0.5, 0.45 + held))
    x, _ = cells.middles()
    beyond = without.runs & (x > held + 0.3)
    assert off_by(held_far_out.angle, without.angle)[beyond].max(initial=0.0) < 8.0
    assert held_far_out.runs[beyond].all()


##############################################
# The ways from cell to cell                 #
##############################################
"""),
]
