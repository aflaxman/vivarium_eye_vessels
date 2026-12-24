"""corners.py BUILD ...: what the corners do on a build, by the patch as it was and by the tree: the angles at the feet of the branches, how far places
move at the most, and how far the terminal ring and the label of the avascular zone."""
import importlib.util
import pickle
import sys

import numpy as np
from common import plan_of
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import capillaries, interchange

spec = importlib.util.spec_from_file_location("patched_capillaries", "/dev/shm/pull_g/patched/src/vivarium_eye_vessels/retina/capillaries.py")
old = importlib.util.module_from_spec(spec)
sys.modules["patched_capillaries"] = old
spec.loader.exec_module(old)


def arms(build, x, y, least=0.009, along=0.05):
    """At every node at which three pieces of vessels meet: how far the vessel turns away from the branch, the angle between the branch and the way on, and
    the lumens of the three."""
    g = build.graph
    of = np.flatnonzero((np.isin(g.role, interchange.TREE_ROLES) | capillaries._of_side_trees(build)) & (2 * g.radius >= least))
    drawn = np.isin(g.role[of], interchange.TREE_ROLES)
    near, far = np.where(drawn, g.b[of], g.a[of]), np.where(drawn, g.a[of], g.b[of])  # towards the root, away from it
    ends = np.r_[near, far]
    order = np.argsort(ends, kind="stable")
    at = np.r_[np.arange(len(of)), np.arange(len(of))][order]
    begin = np.searchsorted(ends[order], np.arange(len(x) + 1))
    found = []

    def way(node, k):
        here, long = node, 0.0
        while True:
            to = near[k] + far[k] - here
            long += np.hypot(x[to] - x[here], y[to] - y[here])
            here = to
            on = at[begin[here] : begin[here + 1]]
            if long >= along or len(on) != 2:
                return np.array([x[here] - x[node], y[here] - y[node]]), long
            k = on.sum() - k

    for node in np.flatnonzero(np.diff(begin) == 3):
        k = at[begin[node] : begin[node + 1]]
        lumen = 2000 * g.radius[of[k]]
        k = k[np.argsort(lumen, kind="stable")]
        lumen = np.sort(lumen)
        (b, lb), (one, l1), (two, l2) = (way(node, j) for j in k)
        if min(lb, l1, l2) < 0.03:
            continue
        on, back = (one, two) if near[k[1]] == node else (two, one)
        ang = lambda p, q: np.degrees(np.arctan2(p[0] * q[1] - p[1] * q[0], p @ q))
        turn = ang(-back, on)  # how far the way on turns from the way that came
        side = np.sign(ang(-back, b))
        found.append((-turn * side, abs(ang(b, on)), *lumen, node))
    return np.array(found)


for name in sys.argv[1:]:
    with open(f"/dev/shm/pull_g/builds/{name}.pkl", "rb") as file:
        build = pickle.load(file)
    build.plan = plan_of(*build.of)
    build.feet = None
    p = {**build.params, "side_tree_pull_um": 16.0, "side_tree_pull_mm": 0.11}
    build.params = {**p, "side_tree_pull_um": 0.0}
    plain = capillaries._courses(build).courses
    n = len(build.graph.x)
    x, y = plain.x, plain.y
    build.params = p
    with_patch = old._drawn_to_branches(build, x, y)
    feet = capillaries._feet_of_the_box(build, x[:n], y[:n])
    build.feet = feet
    new = capillaries._with_corners(build, x, y)
    was = old._feet_of_branches(build)
    print(f"{name}: {len(feet)} feet ({len(was)} by the patch), pulled whole {(np.hypot(*feet[:, 2:].T) > 0.0159).sum()}, held down by their neighbours: see below")
    for title, (px, py) in (("none", (x, y)), ("patch", with_patch), ("tree", new)):
        a = arms(build, px[:n], py[:n])
        larger = a[:, 4] >= 14
        branch = (a[:, 2] / a[:, 3] < 0.9)
        print(f"   {title:6s} turned away from the branch {np.median(a[:, 0]):.1f} deg (all, n {len(a)}), {np.median(a[larger, 0]):.1f} (vessels of 14 um, n {larger.sum()}), {np.median(a[larger & branch, 0]):.1f} (and a branch under 0.9 of it); branch to the way on {np.median(a[:, 1]):.1f}, {np.median(a[larger, 1]):.1f}, {np.median(a[larger & branch, 1]):.1f}")
    ring = np.unique(np.r_[build.graph.a[build.graph.role == interchange.RING_ROLE], build.graph.b[build.graph.role == interchange.RING_ROLE]])
    for title, (px, py) in (("patch", with_patch), ("tree", new)):
        by = 1000 * np.hypot(px - x, py - y)
        print(f"   {title:6s} moved um: all places median {np.median(by):.1f}, 99 % {np.quantile(by, 0.99):.1f}, most {by.max():.1f}; nodes of the terminal ring: moved at all {(by[ring] > 0).sum()} of {len(ring)}, most {by[ring].max() if len(ring) else 0:.2f}")
    # the bound, as a finite difference on a fine grid about the feet that are nearest to each other
    strength = np.hypot(*feet[:, 2:].T)
    near = cKDTree(feet[:, :2]).query_ball_point(feet[:, :2], 0.22)
    print("   feet within 0.22 mm of one, itself among them: median", int(np.median([len(k) for k in near])), "most", max(len(k) for k in near))
