E = [
('''what it costs to drain from a place (``cost_by_hand``), how a direction turns beside
the edge (``turned_by_hand``), to which cell a way goes on (``onward_by_hand``) and how many cells
drain through one (``walked``). Beside that stand the consequences that can be said by hand: the
angle at which ways meet a branch, where the tissue between two feet is divided, that ways which
meet stay together and end on a branch, and how far away what a cell reads can lie at the most.

The numbers of the rule stand here a second time as well (``THE_NUMBERS_OF_THE_TESTS``) and are
not the defaults of the module, and the side of a cell is another than in a field.
''', '''what it costs to drain from a place (``cost_by_hand``), how a direction leads round the origin
(``to_a_foot``) and turns beside the edge (``turned_by_hand``), to which cell a way goes on
(``onward_by_hand``) and how many cells drain through one (``walked``). Beside that stand the
consequences that can be said by hand: the angle at which ways meet a branch, where the tissue
between two feet is divided, that ways which meet stay together and end on a branch, and how far
away what a cell reads can lie at the most.

The numbers of the rule stand here a second time as well (``THE_NUMBERS_OF_THE_TESTS``) and are
not the defaults of the module, and the side of a cell is another than in a field. With them a way
round the origin counts as any other does, and a line needs no more at the inner edge than
elsewhere: the tests that hold these two rules turn them on.
'''),
('''    weak_mm=(0.15, 0.55),
    edge_mm=0.12,
)
''', '''    weak_mm=(0.15, 0.55),
    edge_mm=0.12,
    around=1.0,
    around_edge=1.0,
    around_edge_mm=0.2,
    from_edge=1.0,
    from_edge_mm=0.2,
)
'''),
('''def some_crowns(seed: int, count: int = 14, within: float = 0.9) -> Branches:
    """Crowns of one to five straight branches about feet that lie at random."""
''', '''def some_crowns(
    seed: int, count: int = 14, within: float = 0.9, step: float = 0.01
) -> Branches:
    """Crowns of one to five straight branches about feet that lie at random, with a node about
    every ``step`` mm."""
'''),
('''            arm = straight(foot, tip)[1:]
''', '''            arm = straight(foot, tip, step)[1:]
'''),
('''def cost_by_hand(
    given: Branches, place: tuple[float, float], rule: downhill.Rule
) -> tuple[float, bool]:
    """The rule a second time, for one place: of the branches within reach, or of the 96 nodes
    of them that lie the nearest, the node that costs the least."""
''', '''def as_far_as(one: tuple[float, float], other: tuple[float, float], around: float) -> float:
    """How far it is from one place to another where a mm round the origin counts ``around`` times
    one towards it: the side of a triangle that has the origin for its third corner and there
    ``around`` times the angle between the two, on the shorter way round."""
    r, s = math.hypot(*one), math.hypot(*other)
    turn = abs(math.atan2(one[1], one[0]) - math.atan2(other[1], other[0]))
    turn = around * min(turn, 2.0 * math.pi - turn)
    return math.sqrt(max(r**2 + s**2 - 2.0 * r * s * math.cos(turn), 0.0))


def cost_by_hand(
    given: Branches, place: tuple[float, float], rule: downhill.Rule, around: float = 1.0
) -> tuple[float, bool]:
    """The rule a second time, for one place: of the branches within reach, or of the 96 nodes
    of them that lie the nearest, the node that costs the least."""
'''),
('''    away = sorted((math.dist((x[n], y[n]), place), n) for n in range(len(x)))
''', '''    away = sorted((as_far_as((x[n], y[n]), place, around), n) for n in range(len(x)))
'''),
('''    cost, near = downhill._costs(*given, places, rule)
    by_hand = [cost_by_hand(given, tuple(place), rule) for place in places.tolist()]
''', '''    cost, near = downhill._costs(*given, places, rule, 1.0)
    by_hand = [cost_by_hand(given, tuple(place), rule) for place in places.tolist()]
'''),
('''        other, _ = downhill._costs(*given, places, numbers(**without))
        assert np.count_nonzero(np.abs(other - cost) > 1e-6) > 40, without
''', '''        other, _ = downhill._costs(*given, places, numbers(**without), 1.0)
        assert np.count_nonzero(np.abs(other - cost) > 1e-6) > 40, without


@pytest.mark.parametrize("around", (0.2, 0.45, 0.75, 0.99))
def test_a_way_round_the_origin_costs_less_than_one_towards_it(around: float) -> None:
    """A mm round the origin counts ``around`` times one towards it, for how far a node lies and
    for whether it lies within reach, and every node is found on the shorter way round, wherever
    about the origin the place and the node lie. The way along the branches and the strength of a
    crown count as they do without."""
    given = some_crowns(4, step=0.08)
    rule = numbers(reach=0.35)
    turn = np.linspace(-math.pi, math.pi, 49)
    far = np.resize([0.0, 0.002, 0.15, 0.4, 0.7, 1.1], len(turn))
    ring = np.column_stack([far * np.cos(turn), far * np.sin(turn)])
    on_the_axes = [(-0.4, 0.0), (-0.4, -0.0), (0.4, -0.0), (0.0, 0.4), (-0.0, -0.4)]
    some = np.random.default_rng(6).uniform(-1.3, 1.3, (400, 2))
    places = np.vstack([ring, on_the_axes, some])
    # so few lie within reach of a place that every one of them is asked
    for place in places.tolist():
        within = [as_far_as(at, tuple(place), around) for at in zip(given.x, given.y)]
        assert np.count_nonzero(np.array(within) < rule.reach) < 48
    cost, near = downhill._costs(*given, places, rule, around)
    by_hand = [cost_by_hand(given, tuple(place), rule, around) for place in places.tolist()]
    np.testing.assert_allclose(cost, [c for c, _ in by_hand], rtol=1e-9)
    np.testing.assert_array_equal(near, [n for _, n in by_hand])
    assert 40 < near.sum() < len(near) - 40, "places within reach and out of it"
    as_elsewhere, less = downhill._costs(*given, places, rule, 1.0)
    assert (cost <= as_elsewhere + 1e-12).all() and (near >= less).all()
    assert around > 0.9 or np.count_nonzero(cost < as_elsewhere - 0.01) > 40
'''),
('''    cost, near = downhill._costs(*given, places, rule)
    of_all, within_reach = downhill._costs(*given, np.tile(places, (100, 1)), rule)
    np.testing.assert_array_equal(of_all, np.tile(cost, 100))
    np.testing.assert_array_equal(within_reach, np.tile(near, 100))
    assert len(of_all) > 2 * downhill._AT_ONCE and 0 < near.sum() < len(near)
''', '''    for around in (1.0, 0.6):
        cost, near = downhill._costs(*given, places, rule, around)
        of_all, within_reach = downhill._costs(
            *given, np.tile(places, (100, 1)), rule, around
        )
        np.testing.assert_array_equal(of_all, np.tile(cost, 100))
        np.testing.assert_array_equal(within_reach, np.tile(near, 100))
        assert len(of_all) > 2 * downhill._AT_ONCE and 0 < near.sum() < len(near)
'''),
('''        cost, near = downhill._costs(*given, place, rule)
''', '''        cost, near = downhill._costs(*given, place, rule, 1.0)
'''),
('''def test_a_bed_without_a_foot_drains_nowhere() -> None:
    """Without a branch no cell has a direction and none lies within reach, and no line runs."""
    cells, rule = about(0.2), numbers()
    flow = flow_of(no_branches(), cells, rule)
    for what in (flow.runs, flow.drains, flow.ends):
        assert what.shape == cells.shape and not what.any()
    assert (flow.angle == 0.0).all()
''', '''def to_a_foot(
    x: np.ndarray, y: np.ndarray, foot: tuple[float, float], around: float
) -> np.ndarray:
    """The rule a second time: the direction (radians) in which a place drains to a foot alone
    where a mm round the origin counts ``around`` times one towards it. In the triangle with
    ``around`` times the angle at the origin the way is straight; what of it leads round the
    origin is longer by 1 / ``around`` in the plane."""
    r, at = np.hypot(x, y), np.arctan2(y, x)
    turn = (math.atan2(foot[1], foot[0]) - at + math.pi) % (2.0 * math.pi) - math.pi
    far = math.hypot(*foot)
    out, round_it = far * np.cos(around * turn) - r, far * np.sin(around * turn) / around
    return at + np.arctan2(round_it, out)


@pytest.mark.parametrize("around", (0.4, 0.75, 1.0))
@pytest.mark.parametrize("degrees", (10.0, 100.0, 180.0, 265.0))
def test_ways_lead_round_the_origin(around: float, degrees: float) -> None:
    """To a foot alone every place drains on the way that is the shortest where a mm round the
    origin counts less than one towards it: such ways bow out round the origin, the more the less
    it counts, on whichever side of the origin the foot lies; and where it counts the same they
    are straight."""
    foot = (
        0.5 * math.cos(math.radians(degrees)),
        0.5 * math.sin(math.radians(degrees)),
    )
    cells = about(0.7)
    flow = flow_of(branches([foot]), cells, numbers(reach=1.3, around=around))
    x, y = cells.middles()
    far, away = np.hypot(x, y), np.hypot(x - foot[0], y - foot[1])
    behind = np.hypot(x + foot[0], y + foot[1]) < 0.0
    # beside the line on which both ways round are alike, near the foot and near the origin the
    # smoothing turns the ways
    across = np.abs(x * foot[1] - y * foot[0]) / 0.5
    behind = (x * foot[0] + y * foot[1] < 0.0) & (across < 0.12)
    among = (far > 0.15) & (away > 0.15) & ~behind
    assert among.sum() > 20_000 and flow.runs[among].all()
    due = to_a_foot(x, y, foot, around)
    assert off_by(flow.angle, due)[among].max() < 2.0
    # how far the ways lead off the straight one, at the most
    straight_there = np.arctan2(foot[1] - y, foot[0] - x)
    bow = off_by(due, straight_there)[among].max()
    assert bow < 1e-6 if around == 1.0 else bow > 25.0


@pytest.mark.parametrize("held, share", ((-0.1, 1.0), (0.0, 1.0), (0.2, math.exp(-1.0)), (9.0, 0.0)))
def test_at_the_edge_ways_lead_round_the_origin_by_another_number(
    held: float, share: float
) -> None:
    """At the inner edge and inside it a mm round the origin counts ``around_edge`` times one
    towards it. Farther outside the direction goes over to that of ``around``: it is that of the
    two, each by its share, and the share of the edge fades as a bell of ``around_edge_mm``. How
    far a place lies outside is one number everywhere here, so that no way turns along the edge.
    """
    foot, cells = (0.4, 0.3), about(0.7)
    rule = numbers(reach=1.6, around=0.8, around_edge=0.35, around_edge_mm=0.2)
    flow = flow_of(branches([foot]), cells, rule, lambda x, y: np.full(x.shape, held))
    x, y = cells.middles()
    ways = [to_a_foot(x, y, foot, number) for number in (rule.around_edge, rule.around)]
    due = np.arctan2(*(share * of(ways[0]) + (1.0 - share) * of(ways[1]) for of in (np.sin, np.cos)))
    behind = (x * foot[0] + y * foot[1] < 0.0) & (np.abs(x * foot[1] - y * foot[0]) < 0.07)
    among = (np.hypot(x, y) > 0.15) & (np.hypot(x - foot[0], y - foot[1]) > 0.15) & ~behind
    assert off_by(flow.angle, due)[among].max() < 2.0 and among.sum() > 20_000
    # the two numbers lead to ways that differ by more than that
    assert off_by(*ways)[among].max() > 20.0
    # without an edge every place drains as one far outside it
    without = flow_of(branches([foot]), cells, rule)
    assert off_by(without.angle, ways[1])[among].max() < 2.0


def test_a_bed_without_a_foot_drains_nowhere() -> None:
    """Without a branch no cell has a direction and none lies within reach, and no line runs,
    whether a way round the origin counts as any other does or not."""
    cells, rule = about(0.2), numbers()
    for asked in (numbers(around=0.6, around_edge=0.4), rule):
        flow = flow_of(no_branches(), cells, asked, lambda x, y: x + 0.1)
        for what in (flow.runs, flow.drains, flow.ends):
            assert what.shape == cells.shape and not what.any()
        assert (flow.angle == 0.0).all()
'''),
('''def test_so_much_of_a_bed_is_a_whole_number_of_cells() -> None:
''', '''def needed(outside: float, rule: downhill.Rule) -> int:
    """The rule a second time: how many whole cells have to drain through one that lies so far
    (mm) outside the inner edge, for a line to begin there."""
    bell = math.exp(-((max(outside, 0.0) / rule.from_edge_mm) ** 2))
    return round(ENOUGH * (1.0 + (rule.from_edge - 1.0) * bell))


@pytest.mark.parametrize("from_edge", (1.0, 1.5, 2.6))
def test_at_the_edge_a_line_begins_where_more_has_come_together(from_edge: float) -> None:
    """At the inner edge and inside it a line begins only where ``from_edge`` times as much of
    the bed has come together, and the less the farther outside, as a bell of ``from_edge_mm``;
    far outside, and without an edge, where ``from_mm2`` has."""
    shape = (80, 9)
    allowed = np.zeros(shape, dtype=bool)
    allowed[:, 4] = True
    flow, height, rule = a_flow(np.zeros(shape)), np.zeros(shape), numbers(from_edge=from_edge)
    begins = []
    for outside in (-0.3, 0.0, 0.1, 0.2, 0.3, 5.0, 1e6, None):
        off = None if outside is None else np.full(shape, outside)
        line = downhill.streams(flow, flow.angle, height, allowed, SIDE, rule, off)
        begins.append(1 + int(np.flatnonzero(line[:, 4])[0]))
        assert line[begins[-1] - 1 :, 4].all()
        assert begins[-1] == (ENOUGH if outside is None else needed(outside, rule))
    assert begins[0] == begins[1] == round(from_edge * ENOUGH)
    assert begins[-3:] == [ENOUGH] * 3 and begins == sorted(begins, reverse=True)
    assert from_edge == 1.0 or begins[1] > begins[2] > begins[3] > begins[4]


def test_a_line_that_has_begun_goes_on_to_the_end_of_its_way() -> None:
    """A line that begins outside the edge, where less is needed, goes on to the edge and beyond
    it, though there no line would begin with as much; and one that meets a way on which no line
    has begun yet goes on along it."""
    shape, rule = (60, 9), numbers(from_edge=3.0, from_edge_mm=0.05)
    allowed = np.zeros(shape, dtype=bool)
    allowed[:, 4] = True
    flow = a_flow(np.zeros(shape))
    # from 0.12 mm outside the edge to 0.24 inside it
    outside = np.repeat(SIDE * (20.0 - np.arange(60.0))[:, None], 9, axis=1)
    line = downhill.streams(flow, flow.angle, np.zeros(shape), allowed, SIDE, rule, outside)
    first = next(k for k in range(60) if k + 1 >= needed(float(outside[k, 4]), rule))
    assert np.flatnonzero(line[:, 4]).tolist() == list(range(first, 60)) and first < 20
    assert needed(0.0, rule) == 3 * ENOUGH > 40
    # the same by a walk from every cell where one begins, on ways that run together
    rng = np.random.default_rng(17)
    shape = (70, 40)
    turn, height = rng.uniform(-0.19, 0.19, shape), rng.normal(0.0, 1.0, shape)
    onto = downhill._onto(np.cos(turn), np.sin(turn), height, np.ones(shape, dtype=bool))
    begun = rng.random(shape) > 0.98
    due = begun.copy()
    for cell in np.flatnonzero(begun).tolist():
        while cell >= 0:
            due.ravel()[cell] = True
            cell = int(onto.ravel()[cell])
    found = downhill._on_to_the_end(begun, onto)
    np.testing.assert_array_equal(found.reshape(shape), due)
    assert begun.sum() < 80 and due.sum() > 5 * begun.sum() and not due.all()


def test_so_much_of_a_bed_is_a_whole_number_of_cells() -> None:
'''),
('''def a_bed(cells: Cells, given: Branches, rule: downhill.Rule, **more: Any) -> Bed:
    """The streams of a bed that drains to branches, over a made-up noise."""
    flow, height = flow_of(given, cells, rule, **more), waves(cells)
    every = np.ones(cells.shape, dtype=bool)
    line = downhill.streams(flow, flow.angle, height, every, SIDE, rule)
    return Bed(given, cells, flow, height, line)
''', '''def a_bed(
    cells: Cells, given: Branches, rule: downhill.Rule, outside: Field | None = None
) -> Bed:
    """The streams of a bed that drains to branches, over a made-up noise."""
    flow, height = flow_of(given, cells, rule, outside), waves(cells)
    every = np.ones(cells.shape, dtype=bool)
    off = None if outside is None else outside(*cells.middles())
    line = downhill.streams(flow, flow.angle, height, every, SIDE, rule, off)
    return Bed(given, cells, flow, height, line)
'''),
('''@pytest.mark.parametrize("off", ((0, 0), (1, -3), (-2, 5)))
def test_a_box_holds_the_lines_of_a_wider_one(off: tuple[int, int]) -> None:
    """Whether a line runs in a cell follows from what lies within ``upstream`` of it and from the
    branches within ``reads``: a box that is as much wider than the place of the cell gives the
    same line there, bit for bit, whatever its first cell is, and the branches farther away can
    be left out. The directions follow from less."""
    given, rule = some_crowns(6, count=30, within=1.6), numbers()
    wide = Cells((-250, -250), (500, 500))
    narrow = Cells((-107 + off[0], -95 + off[1]), (211, 200))
    whole = a_bed(wide, given, rule)
''', '''ROUND_THE_ORIGIN = dict(
    reach=0.28, around=0.8, around_edge=0.5, from_edge=1.25, from_edge_mm=0.15
)


@pytest.mark.parametrize("off", ((0, 0), (1, -3), (-2, 5)))
@pytest.mark.parametrize("changed", ({}, ROUND_THE_ORIGIN), ids=("as elsewhere", "round"))
def test_a_box_holds_the_lines_of_a_wider_one(
    off: tuple[int, int], changed: dict[str, float]
) -> None:
    """Whether a line runs in a cell follows from what lies within ``upstream`` of it and from the
    branches within ``reads``: a box that is as much wider than the place of the cell gives the
    same line there, bit for bit, whatever its first cell is, and the branches farther away can
    be left out. The directions follow from less. So it is as well for ways that lead round the
    origin and for lines that begin later at an edge."""

    def outside(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.hypot(x, y) - 0.2

    edge = outside if changed else None
    given, rule = some_crowns(6, count=30, within=1.6), numbers(**changed)
    wide = Cells((-250, -250), (500, 500))
    narrow = Cells((-107 + off[0], -95 + off[1]), (211, 200))
    whole = a_bed(wide, given, rule, edge)
'''),
('''    told = np.isin(foot, foot[np.hypot(beside, above) <= rule.reach])
    assert told.sum() < len(told)
''', '''    farthest = rule.reads(SIDE) - rule.upstream(SIDE)
    told = np.isin(foot, foot[np.hypot(beside, above) <= farthest])
    assert told.sum() < len(told)
'''),
('''    part = a_bed(narrow, some, rule)
    turns = rule.upstream(SIDE) - math.sqrt(2.0) * SIDE * ENOUGH
''', '''    part = a_bed(narrow, some, rule, edge)
    turns = rule.upstream(SIDE) - math.sqrt(2.0) * SIDE * math.ceil(rule.from_edge * ENOUGH)
'''),
('''    assert part.line[inner].size > 1000 and 0.05 < part.line[inner].mean() < 0.6
    assert rule.reads(SIDE) == pytest.approx(rule.reach + rule.upstream(SIDE))
''', '''    assert part.line[inner].size > 1000 and 0.05 < part.line[inner].mean() < 0.6
    assert farthest == pytest.approx(rule.reach / (0.5 if changed else 1.0))
'''),
('''    farthest = math.hypot(ENOUGH - 1, ENOUGH - 1) * SIDE
    assert farthest < rule.upstream(SIDE) < farthest + 0.5
''', '''    farthest = math.hypot(ENOUGH - 1, ENOUGH - 1) * SIDE
    assert farthest < rule.upstream(SIDE) < farthest + 0.5
    # at the inner edge from as much farther as more has to come together there
    n = 2 * ENOUGH + 4
    rule, allowed = numbers(from_edge=2.0), np.eye(n, dtype=bool)
    flow, off = a_flow(np.full((n, n), math.pi / 4.0)), np.zeros((n, n))
    for there in (True, False):
        allowed[0, 0] = there
        line = downhill.streams(flow, flow.angle, np.zeros((n, n)), allowed, SIDE, rule, off)
        assert line[2 * ENOUGH - 1, 2 * ENOUGH - 1] == there
    farthest = math.hypot(2 * ENOUGH - 1, 2 * ENOUGH - 1) * SIDE
    assert farthest < rule.upstream(SIDE) < farthest + 0.5


def test_a_branch_can_be_read_from_as_far_as_is_said() -> None:
    """Round the origin a node lies within reach that is farther away in the plane, by as much as
    a way round it counts less: no smaller number than ``reads`` would hold that."""
    rule = numbers(around=0.9, around_edge=0.4, reach=0.3)
    # a place and a foot at one distance from the origin, far out, where the round is flat
    far, turn = 40.0, 0.3 / 0.4 / 40.0
    for more, within in ((0.999, True), (1.001, False)):
        foot = (far * math.cos(more * turn), far * math.sin(more * turn))
        _, near = downhill._costs(*branches([foot]), np.array([[far, 0.0]]), rule, 0.4)
        assert near[0] == within
        away = math.dist(foot, (far, 0.0))
        assert away == pytest.approx(rule.reads(SIDE) - rule.upstream(SIDE), rel=2e-3)
'''),
('''AT_MOST = dict(from_mm2=0.02, road=1.0, reach=3.0, weak=3.0, edge_mm=3.0)
''', '''AT_MOST = dict(from_mm2=0.02, road=1.0, reach=3.0, weak=3.0, edge_mm=3.0)
AT_MOST |= dict(around=1.0, around_edge=1.0, around_edge_mm=3.0)
AT_MOST |= dict(from_edge=20.0, from_edge_mm=3.0)
AT_LEAST = dict(edge_mm=0.001, around=0.2, around_edge=0.2, around_edge_mm=0.001)
AT_LEAST |= dict(from_edge=1.0, from_edge_mm=0.001)
'''),
('''    under every name; 0 where a number has to be above it; more than the greatest that a number
    may be, and a bell of less than 0.001 mm; and a pair that is none, falls or has a number above
    100."""
''', '''    under every name; 0 where a number has to be above it; more than the greatest that a number
    may be, and less than the least of those that have one: the width of a bell, the share that a
    way round the origin counts, and how much more a line needs at the edge; and a pair that is
    none, falls or has a number above 100."""
'''),
('''    refused(name, "above 0" if name in ("reach", "edge_mm") else "0 or more", **{name: -1e-9})
    if name in ("reach", "edge_mm"):
        refused(name, "above 0", **{name: 0.0})
    else:
        assert getattr(numbers(**{name: 0.0}), name) == 0.0
''', '''    a_length = name in ("reach", "edge_mm", "around_edge_mm", "from_edge_mm")
    refused(name, "above 0" if a_length else "0 or more", **{name: -1e-9})
    if a_length:
        refused(name, "above 0", **{name: 0.0})
    elif name not in AT_LEAST:
        assert getattr(numbers(**{name: 0.0}), name) == 0.0
'''),
('''    if name == "edge_mm":
        refused(name, "from 0.001 to 3 mm", edge_mm=0.00099)
        assert numbers(edge_mm=0.001).edge_mm == 0.001
''', '''    if name in AT_LEAST:
        least = AT_LEAST[name]
        refused(name, f"from {least:g} to {AT_MOST[name]:g}", **{name: 0.99 * least})
        assert getattr(numbers(**{name: least}), name) == least
'''),
('''        cost, _ = downhill._costs(*arm, np.array([[0.0, -0.1]]), rule)
''', '''        cost, _ = downhill._costs(*arm, np.array([[0.0, -0.1]]), rule, 1.0)
'''),
('''    held |= dict(from_mm2=np.float64(ENOUGH * SIDE**2), edge_mm=np.float64(0.125))
''', '''    held |= dict(from_mm2=np.float64(ENOUGH * SIDE**2), edge_mm=np.float64(0.125))
    held |= dict(around=np.float32(0.75), around_edge=np.float32(0.5), from_edge=np.int64(2))
'''),
('''    as_they_are |= dict(weak_mm=(0.2, 0.9), from_mm2=ENOUGH * SIDE**2, edge_mm=0.125)
''', '''    as_they_are |= dict(weak_mm=(0.2, 0.9), from_mm2=ENOUGH * SIDE**2, edge_mm=0.125)
    as_they_are |= dict(around=0.75, around_edge=0.5, from_edge=2.0)
'''),
('''        flow = flow_of(given, cells, rule, lambda x, y: x + 0.2)
        ways = downhill.streams(flow, flow.angle, height, allowed, SIDE, rule)
        return flow.angle, flow.runs, flow.drains, flow.ends, ways
''', '''        flow = flow_of(given, cells, rule, lambda x, y: x + 0.2)
        off = cells.middles()[0] + 0.2
        ways = downhill.streams(flow, flow.angle, height, allowed, SIDE, rule, off)
        return flow.angle, flow.runs, flow.drains, flow.ends, ways
'''),
('''    """With the defaults and cells of 0.005 mm a line follows from what lies within 0.753 mm of it
    and from the branches within 1.653 mm; with more that has to come together from farther.
    """
    rule = downhill.Rule()
    assert rule.upstream(0.005) == pytest.approx(64 * math.sqrt(2.0) * 0.005 + 0.24 + 0.06)
    assert rule.reads(0.005) == pytest.approx(rule.upstream(0.005) + 0.9)
    twice = dataclasses.replace(rule, from_mm2=2.0 * rule.from_mm2)
    assert twice.upstream(0.005) > rule.upstream(0.005) + 0.4
''', '''    """With the defaults and cells of 0.005 mm a line follows from what lies within 1.431 mm of it
    and from the branches within 3.431 mm; with more that has to come together from farther, with
    no more at the edge than elsewhere from within 0.753 mm, and from branches within 0.9 mm of
    that where a way round the origin counts as any other does."""
    rule = downhill.Rule()
    assert rule.upstream(0.005) == pytest.approx(160 * math.sqrt(2.0) * 0.005 + 0.24 + 0.06)
    assert rule.reads(0.005) == pytest.approx(rule.upstream(0.005) + 0.9 / 0.45)
    assert round(rule.upstream(0.005), 3) == 1.431 and round(rule.reads(0.005), 3) == 3.431
    twice = dataclasses.replace(rule, from_mm2=2.0 * rule.from_mm2)
    assert twice.upstream(0.005) > rule.upstream(0.005) + 0.4
    plain = dataclasses.replace(rule, from_edge=1.0, around=1.0, around_edge=1.0)
    assert plain.upstream(0.005) == pytest.approx(64 * math.sqrt(2.0) * 0.005 + 0.24 + 0.06)
    assert plain.reads(0.005) == pytest.approx(plain.upstream(0.005) + 0.9)
'''),
]
