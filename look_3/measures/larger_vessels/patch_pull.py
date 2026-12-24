"""The rule "a vessel is drawn towards the branches that leave it" put into a copy of the package: python patch_pull.py ROOT_OF_THE_PACKAGE_FOLDER"""
import sys
from pathlib import Path
R = Path(sys.argv[1]) / "retina"; c = R / "capillaries.py"; b = R / "bed_params.py"; t = c.read_text(); q = b.read_text()
assert "_pulls(build)" not in t
# constants
a = "# mm along a side tree from its port: over this much the depth of the port gives way to\n"; assert t.count(a) == 1
t = t.replace(a, '''# A branch draws the vessel that it leaves towards itself (``side_tree_pull_um``). Lumens of the
# vessel from which on a branch does so whole; mm of lumen below which none does; mm along a
# branch that give its direction; and mm a mm, by which the displacement changes at the most.
_PULLS_WHOLE, _PULLS_FROM, _PULLS_ALONG, _MOST_PULL = 0.6, 0.009, 0.05, 0.75
''' + a)
# the step
a = "def _courses(build: _Build) -> _Build:\n"; assert t.count(a) == 1
t = t.replace(a, '''def _feet_of_branches(build: _Build) -> np.ndarray:
    """Where a branch leaves a vessel that goes on, among the drawn vessels and the side trees
    of the built box: a node at which three of their pieces meet and of which the thinnest is
    thinner than the two others. One row each (k, 5), in the order of their places: x and y
    (mm), the direction of the branch over its first 0.05 mm, two parts of a vector of length
    1, and the lumen of the branch over that of the thinner of the two others. A branch
    thinner than 9 um is left out."""
    graph = build.graph
    of_trees = np.isin(graph.role, (*interchange.TREE_ROLES, *_ROLES_OF_SIDE_TREES))
    wide = np.flatnonzero(of_trees & (2.0 * graph.radius >= _PULLS_FROM))
    ends = np.r_[graph.a[wide], graph.b[wide]]
    order = np.argsort(ends, kind="stable")
    at, piece = ends[order], np.r_[wide, wide][order]
    begin = np.searchsorted(at, np.arange(len(graph.x) + 1))
    feet = []
    for node in np.flatnonzero(np.diff(begin) == 3):
        meet = piece[begin[node] : begin[node + 1]]
        meet = meet[np.lexsort((np.r_[graph.a, 0][meet], graph.radius[meet]))]
        thin, next_wide = graph.radius[meet[0]], graph.radius[meet[1]]
        if thin >= next_wide:
            continue
        here, one, way = node, meet[0], 0.0
        while True:
            beyond = graph.b[one] if graph.a[one] == here else graph.a[one]
            way += float(np.hypot(graph.x[beyond] - graph.x[here], graph.y[beyond] - graph.y[here]))
            here = beyond
            on = piece[begin[here] : begin[here + 1]]
            if way >= _PULLS_ALONG or len(on) != 2:
                break
            one = on[0] if on[1] == one else on[1]
        dx, dy = graph.x[here] - graph.x[node], graph.y[here] - graph.y[node]
        length = float(np.hypot(dx, dy))
        if length > 0.0:
            feet.append(
                (graph.x[node], graph.y[node], dx / length, dy / length, thin / next_wide)
            )
    found = np.array(feet, dtype=float).reshape(-1, 5)
    return found[np.lexsort((found[:, 1], found[:, 0]))]


def _drawn_to_branches(
    build: _Build, x: np.ndarray, y: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Where places (mm) come to lie by the pull of the branches: a vessel does not run
    straight on where a branch leaves it, but makes a small corner there, whose tip is on the
    side of the branch.

    About the foot of every branch (:func:`_feet_of_branches`) the plane is moved in the
    direction of the branch: by ``side_tree_pull_um`` at the foot, less with the distance from
    it in a straight line, and not at all from ``side_tree_pull_mm`` on. A branch that has
    less than 0.6 of the lumen of its vessel pulls by the less. Everything moves alike,
    vessels and capillaries, and what several feet do is added. Where feet stand so close that
    the displacement could change by more than 0.75 mm a mm all of them pull less, so no two
    places come to lie at one and nothing comes to cross. With ``side_tree_pull_um`` 0 nothing
    moves, and nothing does in a field without side trees."""
    pull, reach = _UM * build.params["side_tree_pull_um"], build.params["side_tree_pull_mm"]
    if not build.params["side_trees"] or not pull:
        return x, y
    feet = _feet_of_branches(build)
    if not len(feet):
        return x, y
    strength = pull * np.minimum(feet[:, 4] / _PULLS_WHOLE, 1.0)
    places = cKDTree(feet[:, :2])
    near = places.query_ball_point(feet[:, :2], 2.0 * reach, return_sorted=True)
    change = np.array([strength[those].sum() for those in near]) / reach
    strength = strength * np.minimum(1.0, _MOST_PULL / np.maximum(change, _MOST_PULL))
    moved_x, moved_y = x.copy(), y.copy()
    points = cKDTree(np.column_stack([x, y]))
    for foot, those in enumerate(points.query_ball_point(feet[:, :2], reach)):
        those = np.asarray(those, dtype=np.int64)
        off = np.hypot(x[those] - feet[foot, 0], y[those] - feet[foot, 1])
        by = strength[foot] * np.maximum(1.0 - off / reach, 0.0)
        moved_x[those] += by * feet[foot, 2]
        moved_y[those] += by * feet[foot, 3]
    return moved_x, moved_y


''' + a)
a = '''    build.courses = _Courses(
        x=np.r_[node_x, at_x],
        y=np.r_[node_y, at_y],
'''; assert t.count(a) == 1
t = t.replace(a, '''    all_x, all_y = _drawn_to_branches(build, np.r_[node_x, at_x], np.r_[node_y, at_y])
    build.courses = _Courses(
        x=all_x,
        y=all_y,
''')
a = "    point is displaced by the two noises of the plan times ``warp_um`` and its share\n    of the waviness, which between two nodes lies between theirs.\n"; assert t.count(a) == 1
t = t.replace(a, a.rstrip("\n") + " Last, in a field with side trees,\n    every point is moved towards the branches near it (:func:`_drawn_to_branches`).\n")
a = '_VENULE_OF_A_BED = interchange.ROLES.index("venule of a bed")\n'; assert t.count(a) == 1
t = t.replace(a, a + "_ROLES_OF_SIDE_TREES = (_ARTERIOLE_OF_A_BED, _VENULE_OF_A_BED)\n")
c.write_text(t)
a = "    # --- side trees: the avascular zone "; assert q.count(a) == 1
q = q.replace(a, '''    # um: where a branch leaves it a vessel makes a corner towards the branch: by so much the
    # place moves, and what lies about it by the less the farther off it is; 0: none does
    side_tree_pull_um=0.0,
    # mm: from so far on nothing moves
    side_tree_pull_mm=0.11,
''' + a)
b.write_text(q); print("written")
