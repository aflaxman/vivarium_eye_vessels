E = [
(
'''def test_a_crown_beyond_the_box_draws_lines_as_one_inside_it() -> None:
''',
'''def test_a_line_that_is_a_way_stands_on_the_branch_at_which_it_ends() -> None:
    """A way goes on until it is as near to a branch as a line has to be to stand on it, and that
    is nearer the finer the branch is. So hardly one line ends in the open within 0.03 mm of a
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


def test_a_crown_beyond_the_box_draws_lines_as_one_inside_it() -> None:
'''),
]
