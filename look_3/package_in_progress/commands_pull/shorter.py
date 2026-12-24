"""shorter.py BUILD ...: by how much the corners shorten a piece of the courses at the most, and which pieces have (nearly) no length in the plane."""
import pickle
import sys

import numpy as np
from common import plan_of

from vivarium_eye_vessels.retina import capillaries

for name in sys.argv[1:]:
    with open(f"/dev/shm/pull_g/builds/{name}.pkl", "rb") as file:
        build = pickle.load(file)
    build.plan = plan_of(*build.of)
    p = {**build.params, "side_tree_pull_um": 16.0, "side_tree_pull_mm": 0.11}
    build.params = {**p, "side_tree_pull_um": 0.0}
    was = capillaries._courses(build).courses
    build.params = p
    now = capillaries._courses(build).courses
    long = [np.hypot(of.x[of.a] - of.x[of.b], of.y[of.a] - of.y[of.b]) for of in (was, now)]
    share = long[1] / np.maximum(long[0], 1e-300)
    some = long[0] > 1e-9
    print(name, "pieces", len(share), "without a length", int((~some).sum()), "their longest after", long[1][~some].max(initial=0.0), "least share of the others", share[some].min(), "greatest", share[some].max(), "feet", len(build.feet))
    below = np.flatnonzero(long[1] < 0.249 * long[0])
    print("   below 0.249 of it:", len(below), "their lengths before", np.sort(long[0][below])[-3:])
