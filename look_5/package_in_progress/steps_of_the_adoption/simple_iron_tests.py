import pathlib
p = pathlib.Path("/dev/shm/next/tests/test_retina_drawn_table.py"); t = p.read_text()
def swap(old, new, count=1):
    global t; assert t.count(old) == count, (old[:80], t.count(old)); t = t.replace(old, new)
swap("""    length of 0.12 mm: 0.6 % of it over 0.21 mm, 29 % over 0.6 mm, 87 % over 1.2 mm. One that is
    wider than the lumen up to which courses are ironed keeps its places, and so does every
    vessel with a bending length of 0. A straight vessel stays straight.\"\"\"
""", """    length of 0.12 mm: 0.6 % of it over 0.21 mm, 29 % over 0.6 mm, 87 % over 1.2 mm. One that is
    wider than the lumen up to which courses are ironed all along keeps its places, since it
    turns by a few degrees nowhere sharply, and so does every vessel with a bending length of 0.
    A straight vessel stays straight.\"\"\"
""")
swap("""def test_a_course_is_ironed_on_the_main_way_and_a_side_branch_hangs_on_it_by_a_hinge() -> (
""", """def test_a_wide_vessel_is_ironed_where_it_turns_sharply_and_there_alone() -> None:
    \"\"\"What counts is by how many degrees it turns at a row, at the one before it and at the one
    beyond, added. A wide vessel that goes up a stair of steps of 40 um becomes nearly straight
    there: over 60 um before and after a place it turns by less than 30 degrees, where the stair
    turned by a right angle. Where it bends by 55 degrees on three rows it keeps its places, and
    so it does some way off the stair. On one that turns by 85 degrees the bending length is
    half of that of a thin vessel, by the text of the rule, and beyond 110 the whole.\"\"\"
    stair = [(-1.0, 0.0), (0.0, 0.0)]
    for step in range(1, 5):
        stair += [(0.04 * (step - 1), 0.04 * step), (0.04 * step, 0.04 * step)]
    vessel = Vessels()
    rows = vessel.add(*stair, (1.4, 0.16), lumen=48.0)
    place = vessel.ironed()
    at_the_stair = (vessel.place[rows, 0] > -0.001) & (vessel.place[rows, 0] < 0.161)

    def turn(places: np.ndarray, row: int, by: int = 6) -> float:
        one, other = places[row] - places[row - by], places[row + by] - places[row]
        return abs(math.degrees(np.angle(complex(*other) * np.conj(complex(*one)))))

    inner = np.flatnonzero(at_the_stair)[4:-4]
    assert max(turn(vessel.place, row, 3) for row in inner) == pytest.approx(90.0, abs=1.0)
    assert max(turn(place, row) for row in inner) < 30.0
    off = np.hypot(*(place - vessel.place).T)
    assert off[at_the_stair].max() > 0.01
    far = np.abs(vessel.place[rows, 0] - 0.08) > 0.6
    assert far.sum() > 50 and off[far].max() < 1e-3

    def bent(degrees: float, lumen: float) -> np.ndarray:
        \"\"\"How far the rows of a vessel move that turns by so much at one row.\"\"\"
        turning, angle = Vessels(), math.radians(degrees)
        turning.add((-1.0, 0.0), (0.0, 0.0), (math.cos(angle), math.sin(angle)), lumen=lumen)
        return np.hypot(*(turning.ironed() - turning.place).T)

    assert not bent(55.0, 48.0).any() and bent(55.0, 20.0).max() > 0.01
    assert 0.0 < bent(85.0, 48.0).max() < 0.8 * bent(85.0, 20.0).max()
    assert bent(112.0, 48.0).max() > 0.8 * bent(112.0, 20.0).max()


def test_a_course_is_ironed_on_the_main_way_and_a_side_branch_hangs_on_it_by_a_hinge() -> (
""")
swap("""    \"\"\"The places of the rows of a node table with the courses of its thinner vessels ironed,
""", """    \"\"\"The places of the rows of a node table with the courses of its vessels ironed,
""")
swap("""            holds[above] += long[row] / 2.0
    for row, above in enumerate(up):
        if above < 0 or row not in children:
            continue
        way = (at[row] - at[above]) / long[row]

        def width_and_straightness(child: int) -> tuple[float, float]:
            on_from_here = (at[child] - at[row]) / long[child]
            return radius[child], (on_from_here * way.conjugate()).real

        main = max(children[row], key=width_and_straightness)
        if 2000.0 * max(radius[row], radius[main]) <= widest:
            a, b = 1.0 / long[row], 1.0 / long[main]
            mean = (long[row] + long[main]) / 2.0
            term([above, row, main], [a, -a - b, b], bend**4 / mean)
""", """            holds[above] += long[row] / 2.0
    main_of, turns = {}, [0.0] * count
    for row, above in enumerate(up):
        if above < 0 or row not in children:
            continue
        way = (at[row] - at[above]) / long[row]

        def width_and_straightness(child: int) -> tuple[float, float]:
            on_from_here = (at[child] - at[row]) / long[child]
            return radius[child], (on_from_here * way.conjugate()).real

        main_of[row] = main = max(children[row], key=width_and_straightness)
        straight = width_and_straightness(main)[1]
        turns[row] = math.degrees(math.acos(max(-1.0, min(1.0, straight))))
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
""")
swap("""    has it: where the map of the tissue brings them, and of there with the courses ironed of
    the vessels that have a lumen of at most ``side_tree_course_um`` by the law of the lumens.
    The roots and what lies on the nerve head stay.\"\"\"
""", """    has it: where the map of the tissue brings them, and of there with the courses ironed,
    those of vessels with a lumen of more than ``side_tree_course_um`` by the law of the lumens
    where they turn sharply. The roots and what lies on the nerve head stay.\"\"\"
""")
swap("    itself; the other 413 parameters of the beds, all changed together, change nothing,\n", "    itself; the other 415 parameters of the beds, all changed together, change nothing,\n")
swap("    assert len(others) == 413 and {\"stems\", \"side_trees\"} < set(others)\n", "    assert len(others) == 415 and {\"stems\", \"side_trees\"} < set(others)\n")
p.write_text(t)
q = pathlib.Path("/dev/shm/next/tests/test_retina_places.py"); u = q.read_text()
for old, new in (("the other 388 parameters of the beds", "the other 390 parameters of the beds"), ("== len(P) - 31 == 388\n", "== len(P) - 31 == 390\n")): assert u.count(old) == 1, old; u = u.replace(old, new)
q.write_text(u)
import json
r = pathlib.Path("/dev/shm/next/tests/reference/params.json"); v = r.read_text(); d = json.loads(v); print(len(d), [k for k in d if "arch" in k])
