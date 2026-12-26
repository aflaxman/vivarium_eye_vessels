"""The courses of the vessels: a wide vessel is ironed where it turns sharply (in /dev/shm/next, from GitHub's wiring.py)."""
import pathlib
p = pathlib.Path("/dev/shm/next/src/vivarium_eye_vessels/retina/wiring.py"); t = p.read_text()
def swap(old, new, count=1):
    global t; assert t.count(old) == count, (old[:70], t.count(old)); t = t.replace(old, new)
swap("""_LONGEST_BEND = 1.0
_SHORTEST_PIECE = 1e-6
_ROUNDS_BACK = 40
""", """_LONGEST_BEND = 1.0
_SHORTEST_PIECE = 1e-6
_ROUNDS_BACK = 40
# Degrees by which a wide vessel turns at a row, the one before it and the one beyond it, added:
# from the first on it is ironed there, and from the second on as a thin one is.
_SHARP_FROM, _SHARP_WHOLE = 60.0, 110.0
""")
swap("""    \"\"\"The places (mm) of the rows of a node table when the courses of its thinner vessels are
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
""", """    \"\"\"The places (mm) of the rows of a node table when the courses of its vessels are ironed:
    where the balance of an elastic rod and of the tissue that holds it brings them.

    A vessel of the growth engine turns from edge to edge of a mesh of tissue sites, and a thin
    one keeps these corners. Here every vessel is a rod, which the tissue holds at the places
    ``x``, ``y``, as firmly for every mm of it. At a row where its lumen is at most ``widest``
    (um) its bending length L is ``bend`` (mm). A wider vessel, whose course the growth engine
    has pulled straighter already, bends freely, L being 0, but where it goes to and fro as on
    a stair or turns round a corner: with s the degrees by which it turns at a row, at the row
    before it and at the one beyond it, added, L is there the share of ``bend`` that s has gone
    from 60 to 110 degrees. With h the half of the length of the segments that meet at a row, t
    the direction of the segment to a row from the row before it (its difference over its
    length) and l the mean length of the two segments at a row, the places make the least of

        sum over rows of h |place - (x, y)|^2 + sum over rows of L^4 |t beyond - t|^2 / l

    where the segment beyond a row is that to its *main child*, the widest of its children, and
    of those alike in width the one that goes on the straightest; the lumen at a row is that of
    the wider of the two. So a course is smooth on the main way through a fork, a side branch
    hangs on it by a hinge and turns freely where it leaves, and a zigzag of the wavelength w
    keeps the share 1 / (1 + (2 pi L / w)^4) of its height.
""")
swap("""    at = np.flatnonzero((parent >= 0) & (main >= 0))
    at = at[2e3 * np.maximum(radius[at], radius[main[at]]) <= widest]
""", """    at = np.flatnonzero((parent >= 0) & (main >= 0))
    thin = 2e3 * np.maximum(radius[at], radius[main[at]]) <= widest
    turns = np.zeros(n)
    straight = (along[at] * along[main[at]]).sum(axis=1)
    turns[at] = np.degrees(np.arccos(np.clip(straight, -1.0, 1.0)))
    of_three = turns[at] + turns[main[at]]
    of_three += np.where(main[parent[at]] == at, turns[parent[at]], 0.0)
    sharp = np.clip((of_three - _SHARP_FROM) / (_SHARP_WHOLE - _SHARP_FROM), 0.0, 1.0)
    share = np.where(thin, 1.0, sharp)
    at, share = at[share > 0.0], share[share > 0.0]
""")
swap("    stiff = bend**4 * 2.0 / (length[at] + length[main[at]])\n", "    stiff = (bend * share) ** 4 * 2.0 / (length[at] + length[main[at]])\n")
swap("""    moves them, and from there where the thinner vessels lie when they are ironed. The roots
""", """    moves them, and from there where the vessels lie when they are ironed. The roots
""")
swap("""    3. **Courses** (:func:`ironed`). The vessels with a lumen of at most
       ``side_tree_course_um`` are ironed: each is an elastic rod of the bending length
       ``side_tree_course_mm``, which the tissue holds at these places. The roots and what lies
""", """    3. **Courses** (:func:`ironed`). The vessels are ironed: each is an elastic rod, which the
       tissue holds at these places, of the bending length ``side_tree_course_mm`` up to a
       lumen of ``side_tree_course_um``, and beyond it where it turns sharply. The roots and what lies
""")
p.write_text(t)
