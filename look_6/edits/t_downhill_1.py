E = [
    ('''def test_how_far_a_line_reads_with_the_numbers_of_a_field() -> None:
''', '''def test_the_numbers_of_a_rule_are_computed_with_as_numbers_of_python() -> None:
    """A rule whose numbers are those of numpy, or a list, as a file gives them, lays the ways of
    the rule with the same numbers of Python, bit for bit; without a rule those of the defaults
    are laid. What is no rule is refused at both doors, with its type."""
    given, cells = some_crowns(3), about(0.3)
    held = dict(road=np.float32(0.7), reach=np.float32(0.6), weak_mm=[0.2, 0.9])
    held |= dict(from_mm2=np.float64(ENOUGH * SIDE**2), edge_mm=np.array(0.125))
    as_they_are = dict(held, road=float(np.float32(0.7)), reach=float(np.float32(0.6)))
    as_they_are |= dict(weak_mm=(0.2, 0.9), from_mm2=ENOUGH * SIDE**2, edge_mm=0.125)
    height = np.random.default_rng(5).normal(size=cells.shape)
    allowed = np.ones(cells.shape, dtype=bool)

    def laid(rule: downhill.Rule | None) -> tuple[np.ndarray, ...]:
        flow = flow_of(given, cells, rule, lambda x, y: x + 0.2)
        ways = downhill.streams(flow, flow.angle, height, allowed, SIDE, rule)
        return flow.angle, flow.runs, flow.drains, flow.ends, ways

    for one, other in ((numbers(**held), numbers(**as_they_are)), (None, downhill.Rule())):
        found, due = laid(one), laid(other)
        assert all(np.array_equal(value, then) for value, then in zip(found, due))
    flow = flow_of(given, cells, numbers())
    words = "^The numbers of the ways of the deep bed are a downhill.Rule, or None for the "
    for none in ({}, 0.0016, THE_NUMBERS_OF_THE_TESTS):
        for asked in (
            lambda rule: flow_of(given, cells, rule),
            lambda rule: downhill.streams(flow, flow.angle, height, allowed, SIDE, rule),
        ):
            with pytest.raises(ValueError, match=f"{words}defaults; got {type(none).__name__}"):
                asked(none)


def test_how_far_a_line_reads_with_the_numbers_of_a_field() -> None:
'''),
]
