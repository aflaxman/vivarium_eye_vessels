"""places_of_a_description.py BUILD ...: whether the crossings that a description lists lie where the drawn vessels cross (within the 2 um in which
octa.truth looks), how the label of the zone moves by the corners, how many feet are held down, and how much deeper or higher the bed would lie at a
place that moved."""
import dataclasses
import pickle
import sys

import numpy as np
from common import plan_of
from scipy.spatial import cKDTree

from vivarium_eye_vessels.octa import truth
from vivarium_eye_vessels.retina import ARTERY, VEIN, capillaries, interchange

for name in sys.argv[1:]:
    with open(f"/dev/shm/pull_g/builds/{name}.pkl", "rb") as file:
        build = pickle.load(file)
    build.plan = plan_of(*build.of)
    build.params = {**build.params, "side_tree_pull_um": 16.0, "side_tree_pull_mm": 0.11}
    g = build.graph
    without = dataclasses.replace(build, params={**build.params, "side_tree_pull_um": 0.0})
    plain = capillaries._courses(without).courses
    build = capillaries._courses(build)
    course = build.courses
    pieces = np.flatnonzero(np.isin(g.role[course.vessel], interchange.TREE_ROLES))
    ends = np.stack([np.column_stack([course.x[of[pieces]], course.y[of[pieces]], course.depth[of[pieces]]]) for of in (course.a, course.b)], axis=1)
    kind = g.kind[course.vessel[pieces]]
    drawn = {k: np.flatnonzero(kind == k) for k in (ARTERY, VEIN)}
    at = [of.to_numpy(dtype=float) for of in (build.drawn.crossings["x"], build.drawn.crossings["y"])]
    moved = capillaries._with_corners(build, *at)
    for title, places in (("as laid", np.column_stack(at)), ("with the corners", np.column_stack(moved))):
        found = [truth._crossing_pair(tuple(p), drawn, ends) for p in places]
        off = [f[0] for f in found if f is not None]
        print(f"{name}: crossings {title}: {len(places)}, found within 2 um {len(off)}, farthest {max(off, default=0):.3f} um")
    by = 1000 * np.hypot(moved[0] - at[0], moved[1] - at[1])
    print("   the crossings were moved by um: median", round(float(np.median(by)), 1), "most", round(float(by.max()), 1))
    ends_of_ways = build.plan.pathways[["x", "y"]].to_numpy()
    inside = (np.abs(ends_of_ways - np.array(build.centre)) < build.side / 2 + 0.4).all(axis=1)
    to = np.column_stack(capillaries._with_corners(build, *ends_of_ways[inside].T))
    by = 1000 * np.hypot(*(to - ends_of_ways[inside]).T)
    print("   the ends of the pathways: median", round(float(np.median(by)), 1), "most", round(float(by.max()), 1), "of", len(by))
    # the label
    stay = np.zeros(len(course.a), bool)
    of_tree = np.isin(g.role[course.vessel], interchange.TREE_ROLES)
    free, _, _ = capillaries._strands_that_stay(len(course.x), course.a, course.b, of_tree, g.bed[course.vessel] == 0)
    stay[free] = True
    stay |= of_tree
    one, other = capillaries._outline_of_the_zone(build, stay), capillaries._outline_of_the_zone(dataclasses.replace(build, courses=plain), stay)
    area = lambda q: 0.5 * abs(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - q[:, 1] * np.roll(q[:, 0], -1)))
    print(f"   label: {len(one)} points, {len(other)} without corners; area {1e6 * area(one):.0f} and {1e6 * area(other):.0f} um2; points that moved {(cKDTree(other).query(one)[0] > 1e-9).sum()}, by at the most {1000 * max(cKDTree(other).query(one)[0].max(), cKDTree(one).query(other)[0].max()):.2f} um")
    # how many are held down
    feet = build.feet
    strength = np.hypot(*feet[:, 2:].T)
    keep = capillaries._MOST_PULL
    capillaries._MOST_PULL = 1e9
    free_feet = capillaries._feet_of_the_box(build, plain.x[: len(g.x)], plain.y[: len(g.x)])
    capillaries._MOST_PULL = keep
    whole = np.hypot(*free_feet[:, 2:].T)
    print(f"   feet {len(feet)}, held down {(strength < 0.999 * whole).sum()}, at the most to {(strength / whole).min():.2f}")
    # the depth
    layers = build.layers
    bed_nodes = np.flatnonzero(np.hypot(course.x - plain.x, course.y - plain.y) > 0)
    d = np.abs(layers.bed_depth(1, course.x[bed_nodes], course.y[bed_nodes]) - layers.bed_depth(1, plain.x[bed_nodes], plain.y[bed_nodes]))
    print(f"   the superficial sheet at a place that moved lies deeper or higher by {1000 * np.median(d):.2f} um in the median, {1000 * d.max():.2f} at the most")
