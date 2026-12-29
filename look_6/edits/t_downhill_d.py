E = [
('''    """Round the origin a node lies within reach that is farther away in the plane, by as much as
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
''', '''    """Round the origin a node lies within reach that is farther away in the plane, by as much as
    a way round it counts less, at the edge or elsewhere: no smaller number than ``reads`` would
    hold that."""
    # a place and a foot at one distance from the origin, far out, where the round is flat
    far, turn = 40.0, 0.3 / 0.4 / 40.0
    for some in (dict(around=0.9, around_edge=0.4), dict(around=0.4, around_edge=0.9)):
        rule = numbers(reach=0.3, **some)
        for more, within in ((0.999, True), (1.001, False)):
            foot = (far * math.cos(more * turn), far * math.sin(more * turn))
            _, near = downhill._costs(*branches([foot]), np.array([[far, 0.0]]), rule, 0.4)
            assert near[0] == within
            away = math.dist(foot, (far, 0.0))
            assert away == pytest.approx(rule.reads(SIDE) - rule.upstream(SIDE), rel=2e-3)
'''),
]
