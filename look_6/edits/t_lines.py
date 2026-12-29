E = [
('''    is nearer the finer the branch is. So hardly one line ends in the open within 0.03 mm of a
    branch, on crowns of branches 9 um wide and on the same of 6 um, and about as many lines
    stand on the one as on the other."""
    feet, stand = ((0.30, 0.30), (0.75, 0.50), (1.25, 0.30)), []
    turns = [(k, k + turn) for k in range(3) for turn in (0.5, 2.4, 4.6)]
    for radius in (0.0045, 0.0030):
        crowns = []
        for k, turn in turns:
            tip = feet[k][0] + 0.13 * math.cos(turn), feet[k][1] + 0.13 * math.sin(turn)
            crowns.append(Vessel(VEIN, radius, feet[k], tip))
        banks = banks_of(*crowns)
        rule = numbers(**AS_FOUND, wander_deg=0.0, wiggle_deg=0.0)
        bed = laid(banks, rule, box=(0.0, 1.6, 0.0, 0.8), ways=WAYS)
        at, a, b, stands = graph_of(bed)
        in_the_open = (np.bincount(np.r_[a, b], minlength=len(at)) == 1) & ~stands
        off = np.hypot(*(at[in_the_open][:, None] - np.column_stack([banks.x, banks.y])).T)
        assert (off.min(axis=0) < 0.03).sum() <= 2
        stand.append(int(stands.sum()))
    assert min(stand) > 30 and stand[1] > 0.9 * stand[0]
''', '''    is nearer the finer the branch is. So hardly one line ends in the open within 0.03 mm of a
    branch, on crowns of branches 9 um wide and on the same of 6 um, and about as many lines
    stand on the one as on the other, at two places of the tissue together."""
    feet, stand = ((0.30, 0.30), (0.75, 0.50), (1.25, 0.30)), []
    turns = [(k, k + turn) for k in range(3) for turn in (0.5, 2.4, 4.6)]
    rule = numbers(**AS_FOUND, wander_deg=0.0, wiggle_deg=0.0)
    for radius, of_x in itertools.product((0.0045, 0.0030), (0.0, 1.6)):
        crowns = []
        for k, turn in turns:
            foot = feet[k][0] + of_x, feet[k][1]
            tip = foot[0] + 0.13 * math.cos(turn), foot[1] + 0.13 * math.sin(turn)
            crowns.append(Vessel(VEIN, radius, foot, tip))
        banks = banks_of(*crowns)
        bed = laid(banks, rule, box=(of_x, of_x + 1.6, 0.0, 0.8), ways=WAYS)
        at, a, b, stands = graph_of(bed)
        in_the_open = (np.bincount(np.r_[a, b], minlength=len(at)) == 1) & ~stands
        off = np.hypot(*(at[in_the_open][:, None] - np.column_stack([banks.x, banks.y])).T)
        assert (off.min(axis=0) < 0.03).sum() <= 2
        stand.append(int(stands.sum()))
    assert min(stand) > 25 and sum(stand[2:]) > 0.8 * sum(stand[:2])
'''),
('''    Elsewhere both are those of a bed without ways. A way is asked for with that direction and
    that noise and may run where a line may stand outside the inner edge; and where a branch
    lies within reach the lines are cells of a way, and elsewhere of a ridge."""
''', '''    Elsewhere both are those of a bed without ways. A way is asked for with that direction and
    that noise, with how far every cell lies outside the inner edge, and may run where a line
    may stand outside it; and where a branch lies within reach the lines are cells of a way,
    and elsewhere of a ridge."""
'''),
('''    of_flow, of_angle, of_height, allowed, of_side, of_ways, way = asked["streams"]
    assert of_flow is flow and of_ways is WAYS and of_side == CELL
''', '''    of_flow, of_angle, of_height, allowed, of_side, of_ways, off, way = asked["streams"]
    assert of_flow is flow and of_ways is WAYS and of_side == CELL
    np.testing.assert_allclose(off, outside(grid_x, grid_y), rtol=0, atol=1e-12)
'''),
]
