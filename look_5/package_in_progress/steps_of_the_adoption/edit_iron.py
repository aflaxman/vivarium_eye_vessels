"""The bending length of a wide vessel: code, docstrings and tests (run once, from the tree)."""
def edit(path, pairs):
    s = open(path).read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, s.count(a), a[:90])
        s = s.replace(a, b)
    open(path, "w").write(s)

edit("src/vivarium_eye_vessels/retina/wiring.py", [
('''    """The places (mm) of the rows of a node table when the courses of its thinner vessels are
    ironed: where the balance of an elastic rod and of the tissue that holds it brings them.

    A vessel of the growth engine turns from edge to edge of a mesh of tissue sites, and a thin
    one keeps these corners. Here every vessel with a lumen of at most ``widest`` (um) is a rod
    of the bending length ``bend`` (mm), which the tissue holds at the places ``x``, ``y``, as
    firmly for every mm of it. With h the half of the length of the segments that meet at a
    row, t the direction of the segment to a row from the row before it (its difference over
    its length) and l the mean length of the two segments at a row, the places make the least of

        sum over rows of h |place - (x, y)|^2 + bend^4 sum over rows of |t beyond - t|^2 / l

    where the segment beyond a row is that to its *main child*, the widest of its children, and
    of those alike in width the one that goes on the straightest. So a course is smooth on the
    main way through a fork, a side branch hangs on it by a hinge and turns freely where it
    leaves, and a zigzag of the wavelength w keeps the share 1 / (1 + (2 pi bend / w)^4) of its
    height. The second sum has the rows alone at which both segments are of such vessels.
''',
'''    """The places (mm) of the rows of a node table when the courses of its vessels are ironed:
    where the balance of an elastic rod and of the tissue that holds it brings them.

    A vessel of the growth engine turns from edge to edge of a mesh of tissue sites, and keeps
    these corners. Here every vessel is a rod, which the tissue holds at the places ``x``,
    ``y``, as firmly for every mm of it. The bending length L of one with a lumen of at most
    ``widest`` (um) is ``bend`` (mm). A wider one, whose course the growth engine has pulled
    straighter already, has a shorter one, ``bend`` times the square of ``widest`` over its
    lumen, so that it loses sharp corners and keeps its longer waves. With h the half of the
    length of the segments that meet at a row, t the direction of the segment to a row from the
    row before it (its difference over its length) and l the mean length of the two segments at
    a row, the places make the least of

        sum over rows of h |place - (x, y)|^2 + sum over rows of L^4 |t beyond - t|^2 / l

    where the segment beyond a row is that to its *main child*, the widest of its children, and
    of those alike in width the one that goes on the straightest, and L is that of the wider of
    the two. So a course is smooth on the main way through a fork, a side branch hangs on it by
    a hinge and turns freely where it leaves, and a zigzag of the wavelength w keeps the share
    1 / (1 + (2 pi L / w)^4) of its height.
'''),
('''    at = at[2e3 * np.maximum(radius[at], radius[main[at]]) <= widest]
''',
'''    lumen = 2e3 * np.maximum(radius[at], radius[main[at]])
    share = np.divide(widest, lumen, out=np.ones(len(at)), where=lumen > widest)
'''),
('''    stiff = bend**4 * 2.0 / (length[at] + length[main[at]])
''',
'''    stiff = (bend * share**2) ** 4 * 2.0 / (length[at] + length[main[at]])
'''),
('''    # a row at which no such segment begins or ends keeps its place to the last bit
''',
'''    # a row on no way through another keeps its place to the last bit
'''),
('''    moves them, and from there where the thinner vessels lie when they are ironed. The roots
''',
'''    moves them, and from there where the vessels lie when they are ironed. The roots
'''),
('''    3. **Courses** (:func:`ironed`). The vessels with a lumen of at most
       ``side_tree_course_um`` are ironed: each is an elastic rod of the bending length
       ``side_tree_course_mm``, which the tissue holds at these places. The roots and what lies
''',
'''    3. **Courses** (:func:`ironed`). The vessels are ironed: each is an elastic rod, which the
       tissue holds at these places, of the bending length ``side_tree_course_mm`` up to a
       lumen of ``side_tree_course_um`` and of a shorter one beyond. The roots and what lies
'''),
])

edit("src/vivarium_eye_vessels/retina/bed_params.py", [
('''    # mm: and where all that brings them the courses of the thinner drawn vessels are ironed:
    # each is an elastic rod of this bending length, which the tissue holds, so that a zigzag
    # of the wavelength w keeps the share 1 / (1 + (2 pi x this / w)^4) of its height; 0: they
    # keep the corners that the edges of the tissue mesh give them
''',
'''    # mm: and where all that brings them the courses of the drawn vessels are ironed: each is
    # an elastic rod of this bending length, which the tissue holds, so that a zigzag of the
    # wavelength w keeps the share 1 / (1 + (2 pi x this / w)^4) of its height; 0: they keep
    # the corners that the edges of the tissue mesh give them
'''),
('''    # um of lumen: the widest vessels that are ironed. Both were set on pictures: between two
    # branches a larger vessel turns by more than 80 degrees within 0.12 mm as seldom as in
    # published pictures of 3 mm, where without this it did so two to three times as often; and
    # with wider ones ironed as well the widest of a picture turn less than those do
''',
'''    # um of lumen: up to so wide a vessel has that length whole; a wider one has it times the
    # square of this over its lumen, so that it loses sharp corners and keeps its longer
    # waves. Set on pictures: how often, between two branches, a larger vessel turns by more
    # than 60 degrees within 0.12 mm, and how much it turns over that way in the mean
'''),
])

edit("tests/test_retina_drawn_table.py", [
('''    length of 0.12 mm: 0.6 % of it over 0.21 mm, 29 % over 0.6 mm, 87 % over 1.2 mm. One that is
    wider than the lumen up to which courses are ironed keeps its places, and so does every
    vessel with a bending length of 0. A straight vessel stays straight."""
''',
'''    length of 0.12 mm: 0.6 % of it over 0.21 mm, 29 % over 0.6 mm, 87 % over 1.2 mm. One of 48
    um, 1.5 times the lumen up to which the length is whole, has one of 0.12 / 1.5^2 = 0.053
    mm: it keeps 13 %, 91 % and 99 %. With a bending length of 0 every vessel keeps its places,
    and so it does where the length is whole for no lumen. A straight vessel stays straight."""
'''),
('''    def ironed(y: np.ndarray, lumen: float, bend: float) -> np.ndarray:
        """The heights of a vessel along x with these heights, when it is ironed."""
        full = np.full(1001, lumen / 2000.0)
        to = wiring.ironed(
            x, y, parent, full, np.full(1001, VEIN), parent < 0, bend, 32.0, np.hypot
        )
''',
'''    def ironed(
        y: np.ndarray, lumen: float, bend: float, widest: float = 32.0
    ) -> np.ndarray:
        """The heights of a vessel along x with these heights, when it is ironed."""
        full = np.full(1001, lumen / 2000.0)
        to = wiring.ironed(
            x, y, parent, full, np.full(1001, VEIN), parent < 0, bend, widest, np.hypot
        )
'''),
('''        y = 1e-3 * np.sin(2.0 * np.pi * x / wave)
        keeps = 1.0 / (1.0 + (2.0 * np.pi * 0.12 / wave) ** 4)
        assert np.ptp(ironed(y, 20.0, 0.12)[middle]) == pytest.approx(
            keeps * np.ptp(y[middle]), rel=0.02
        )
        assert np.array_equal(ironed(y, 33.0, 0.12), y)
        assert np.array_equal(ironed(y, 20.0, 0.0), y)
''',
'''        y = 1e-3 * np.sin(2.0 * np.pi * x / wave)
        for lumen, length in ((20.0, 0.12), (32.0, 0.12), (48.0, 0.12 / 2.25)):
            keeps = 1.0 / (1.0 + (2.0 * np.pi * length / wave) ** 4)
            assert np.ptp(ironed(y, lumen, 0.12)[middle]) == pytest.approx(
                keeps * np.ptp(y[middle]), rel=0.02
            )
        assert np.array_equal(ironed(y, 20.0, 0.0), y)
        assert np.abs(ironed(y, 20.0, 0.12, widest=0.0) - y).max() < 1e-12
'''),
('''    """The places of the rows of a node table with the courses of its thinner vessels ironed,
''',
'''    """The places of the rows of a node table with the courses of its vessels ironed,
'''),
('''        if 2000.0 * max(radius[row], radius[main]) <= widest:
            a, b = 1.0 / long[row], 1.0 / long[main]
            mean = (long[row] + long[main]) / 2.0
            term([above, row, main], [a, -a - b, b], bend**4 / mean)
''',
'''        lumen = 2000.0 * max(radius[row], radius[main])
        length = bend if lumen <= widest else bend * (widest / lumen) ** 2
        a, b = 1.0 / long[row], 1.0 / long[main]
        mean = (long[row] + long[main]) / 2.0
        term([above, row, main], [a, -a - b, b], length**4 / mean)
'''),
('''    has it: where the map of the tissue brings them, and of there with the courses ironed of
    the vessels that have a lumen of at most ``side_tree_course_um`` by the law of the lumens.
    The roots and what lies on the nerve head stay."""
''',
'''    has it: where the map of the tissue brings them, and from there with their courses ironed,
    those of the vessels above ``side_tree_course_um`` of lumen by the law of the lumens the
    less, the wider they are. The roots and what lies on the nerve head stay."""
'''),
])
