E = [
('''    np.testing.assert_allclose(cost, [c for c, _ in by_hand], rtol=1e-12)
''', '''    np.testing.assert_allclose(cost, [c for c, _ in by_hand], rtol=1e-9)
'''),
('''    given = some_crowns(4, step=0.08)
    rule = numbers(reach=0.35)
''', '''    given = some_crowns(4, step=0.12)
    rule = numbers(reach=0.35)
'''),
('''    foot = (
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
''', '''    foot = tuple(0.5 * of(math.radians(degrees)) for of in (math.cos, math.sin))
    cells = about(0.9)
    flow = flow_of(branches([foot]), cells, numbers(reach=2.0, around=around))
    x, y = cells.middles()
    among = where_nothing_is_smoothed(x, y, foot)
    assert among.sum() > 25_000 and flow.runs[among].all()
    due = to_a_foot(x, y, foot, around)
    assert off_by(flow.angle, due)[among].max() < 3.0
    # how far the ways lead off the straight one, at the most
    straight_there = np.arctan2(foot[1] - y, foot[0] - x)
    bow = off_by(due, straight_there)[among].max()
    assert bow < 1e-6 if around == 1.0 else bow > 15.0
'''),
('''@pytest.mark.parametrize("around", (0.4, 0.75, 1.0))
@pytest.mark.parametrize("degrees", (10.0, 100.0, 180.0, 265.0))
''', '''def where_nothing_is_smoothed(
    x: np.ndarray, y: np.ndarray, foot: tuple[float, float]
) -> np.ndarray:
    """The places of a lattice at which the bells that smooth the cost and the ways turn no way
    to a foot alone: well inside its border, not near the foot or the origin, and not beside the
    line behind the origin on which both ways round it are alike."""
    inside = (np.abs(x) < 0.6) & (np.abs(y) < 0.6)
    across = np.abs(x * foot[1] - y * foot[0]) / math.hypot(*foot)
    behind = (x * foot[0] + y * foot[1] < 0.0) & (across < 0.15)
    away = np.hypot(x - foot[0], y - foot[1])
    return inside & (np.hypot(x, y) > 0.15) & (away > 0.15) & ~behind


@pytest.mark.parametrize("around", (0.4, 0.75, 1.0))
@pytest.mark.parametrize("degrees", (10.0, 100.0, 180.0, 265.0))
'''),
('''    foot, cells = (0.4, 0.3), about(0.7)
    rule = numbers(reach=1.6, around=0.8, around_edge=0.35, around_edge_mm=0.2)
''', '''    foot, cells = (0.4, 0.3), about(0.9)
    rule = numbers(reach=2.0, around=0.8, around_edge=0.35, around_edge_mm=0.2)
'''),
('''    behind = (x * foot[0] + y * foot[1] < 0.0) & (np.abs(x * foot[1] - y * foot[0]) < 0.07)
    among = (np.hypot(x, y) > 0.15) & (np.hypot(x - foot[0], y - foot[1]) > 0.15) & ~behind
    assert off_by(flow.angle, due)[among].max() < 2.0 and among.sum() > 20_000
    # the two numbers lead to ways that differ by more than that
    assert off_by(*ways)[among].max() > 20.0
    # without an edge every place drains as one far outside it
    without = flow_of(branches([foot]), cells, rule)
    assert off_by(without.angle, ways[1])[among].max() < 2.0
''', '''    among = where_nothing_is_smoothed(x, y, foot)
    assert off_by(flow.angle, due)[among].max() < 3.0 and among.sum() > 25_000
    # the two numbers lead to ways that differ by more than that
    assert off_by(*ways)[among].max() > 20.0
    # without an edge every place drains as one far outside it
    without = flow_of(branches([foot]), cells, rule)
    assert off_by(without.angle, ways[1])[among].max() < 3.0
'''),
('''    shape, rule = (60, 9), numbers(from_edge=3.0, from_edge_mm=0.05)
''', '''    shape, rule = (76, 9), numbers(from_edge=5.0, from_edge_mm=0.05)
'''),
('''    # from 0.12 mm outside the edge to 0.24 inside it
    outside = np.repeat(SIDE * (20.0 - np.arange(60.0))[:, None], 9, axis=1)
    line = downhill.streams(flow, flow.angle, np.zeros(shape), allowed, SIDE, rule, outside)
    first = next(k for k in range(60) if k + 1 >= needed(float(outside[k, 4]), rule))
    assert np.flatnonzero(line[:, 4]).tolist() == list(range(first, 60)) and first < 20
    assert needed(0.0, rule) == 3 * ENOUGH > 40
''', '''    # from 0.24 mm outside the edge to 0.21 inside it, where 80 cells are needed
    outside = np.repeat(SIDE * (40.0 - np.arange(76.0))[:, None], 9, axis=1)
    line = downhill.streams(flow, flow.angle, np.zeros(shape), allowed, SIDE, rule, outside)
    begins = [k + 1 >= needed(float(outside[k, 4]), rule) for k in range(76)]
    assert np.flatnonzero(line[:, 4]).tolist() == list(range(ENOUGH - 1, 76))
    assert begins[ENOUGH - 1] and not any(begins[35:])
'''),
]
