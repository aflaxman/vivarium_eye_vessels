from pathlib import Path

WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
path = WT / "tests/test_retina_drawn_table.py"
text = path.read_text(encoding="utf-8")


def put(old, new):
    global text
    assert text.count(old) == 1, (text.count(old), old[:100])
    text = text.replace(old, new)


put(
    """    wider than the lumen up to which courses are ironed all along keeps its places, since it
    turns by a few degrees nowhere sharply, and so does every vessel with a bending length of 0.
    A straight vessel stays straight.\"\"\"
""",
    """    wider than the lumen up to which courses are ironed keeps its places, and so does every
    vessel with a bending length of 0. A straight vessel stays straight.\"\"\"
""",
)
a = text.index("def test_a_wide_vessel_is_ironed_where_it_turns_sharply_and_there_alone() -> None:\n")
b = text.index("def test_a_course_is_ironed_on_the_main_way_and_a_side_branch_hangs_on_it_by_a_hinge() -> (\n")
text = (
    text[:a]
    + '''def test_a_wide_vessel_keeps_its_course_whatever_hangs_on_it() -> None:
    """Thin branches leave a wide vessel at a right angle and turn after 40 um, one to each
    side, and beyond them the vessel goes on as a thin one that turns there. All three are
    ironed, and hang on the rows of the wide one, which stay to the last bit: also where that
    goes up a stair. Were a row of it free, a branch would draw it aside, by 20 um here."""
    for bent in (False, True):
        way = [(-1.0, 0.0), (0.0, 0.0), (0.0, 0.1), (0.1, 0.1)] if bent else [(-1.0, 0.0)]
        vessel = Vessels()
        wide = vessel.add(*way, (1.0, way[-1][1]), lumen=48.0)
        branches = []
        for x, side in ((-0.5, 1.0), (0.5, -1.0)):
            foot = int(wide[np.argmin(np.abs(vessel.place[wide, 0] - x))])
            from_x, from_y = vessel.place[foot]
            corner = (from_x, from_y + 0.04 * side)
            branches.append(
                vessel.add((from_x, from_y), corner, (from_x + 0.6, corner[1]), lumen=20.0, on=foot)
            )
        end = vessel.place[wide[-1]]
        beyond = [(end[0], end[1]), (end[0] + 0.05, end[1] + 0.05), (end[0] + 0.05, end[1] + 0.6)]
        branches.append(vessel.add(*beyond, lumen=31.0, on=int(wide[-1])))

        place = vessel.ironed()

        assert np.array_equal(place[wide], vessel.place[wide])
        for rows in branches:
            assert np.hypot(*(place[rows] - vessel.place[rows]).T).max() > 0.005
        # the same vessels with no lumen up to which they stay: the wide one is drawn aside
        free = vessel.ironed(widest=100.0)
        assert np.hypot(*(free[wide] - vessel.place[wide]).T).max() > 0.005


'''
    + text[b:]
)
put(
    """    as the text of ``wiring.ironed`` has it, one row at a time: the equations by which the
    places make the sum the least, solved with the rows that stay moved to the other side; and
    the rows that fall back, looked for among all pairs of segments of one type.\"\"\"
""",
    """    as the text of ``wiring.ironed`` has it, one row at a time: the equations by which the
    places make the sum the least, solved with the rows that stay, those at the ends of wide
    segments among them, moved to the other side; and the rows that fall back, looked for
    among all pairs of segments of one type.\"\"\"
""",
)
put("    main_of, turns = {}, [0.0] * count\n", "    main_of = {}\n")
put(
    """        main_of[row] = main = max(children[row], key=width_and_straightness)
        turned = (at[main] - at[row]) / long[main] * way.conjugate()
        turns[row] = abs(math.degrees(math.atan2(turned.imag, turned.real)))
    for row, main in main_of.items():
        above, share = up[row], 1.0
        if 2000.0 * max(radius[row], radius[main]) > widest:
            before = turns[above] if main_of.get(above) == row else 0.0
            share = (before + turns[row] + turns[main] - 60.0) / 50.0
        if share > 0.0:
            a, b = 1.0 / long[row], 1.0 / long[main]
            mean = (long[row] + long[main]) / 2.0
            much_of_it = (min(share, 1.0) * bend) ** 4 / mean
            term([above, row, main], [a, -a - b, b], much_of_it)
""",
    """        main_of[row] = max(children[row], key=width_and_straightness)
    stays = stays.copy()
    for row, above in enumerate(up):
        if above >= 0 and 2000.0 * radius[row] > widest:
            stays[[row, above]] = True
    for row, main in main_of.items():
        if 2000.0 * max(radius[row], radius[main]) <= widest:
            a, b = 1.0 / long[row], 1.0 / long[main]
            mean = (long[row] + long[main]) / 2.0
            term([up[row], row, main], [a, -a - b, b], bend**4 / mean)
""",
)
put(
    """    has it: where the map of the tissue brings them, and of there with the courses ironed,
    those of vessels with a lumen of more than ``side_tree_course_um`` by the law of the lumens
    where they turn sharply. The roots and what lies on the nerve head stay.\"\"\"
""",
    """    has it: where the map of the tissue brings them, and of there with the courses ironed of
    the vessels with a lumen of at most ``side_tree_course_um`` by the law of the lumens. The
    roots, what lies on the nerve head and the wider vessels stay.\"\"\"
""",
)
path.write_text(text, encoding="utf-8")
