"""steep.py BUILD: where the superficial sheet of the layer model is steep, and what places of the superficial bed that moved are off their sheet."""
import dataclasses
import pickle
import sys

import numpy as np
from common import plan_of

from vivarium_eye_vessels.retina import capillaries

for name in sys.argv[1:]:
    with open(f"/dev/shm/pull_g/builds/{name}.pkl", "rb") as file:
        build = pickle.load(file)
    build.plan = plan_of(*build.of)
    build.params = {**build.params, "side_tree_pull_um": 16.0, "side_tree_pull_mm": 0.11}
    g = build.graph
    plain = capillaries._courses(dataclasses.replace(build, params={**build.params, "side_tree_pull_um": 0.0})).courses
    course = capillaries._courses(build).courses
    points = np.unique(np.r_[course.a, course.b][np.r_[g.bed[course.vessel], g.bed[course.vessel]] == 1])
    moved = points[np.hypot(course.x[points] - plain.x[points], course.y[points] - plain.y[points]) > 0]
    d = 1000 * (build.layers.bed_depth(1, course.x[moved], course.y[moved]) - build.layers.bed_depth(1, plain.x[moved], plain.y[moved]))
    order = np.argsort(-np.abs(d))
    print(name, len(moved), "nodes of the superficial bed and its vessels moved; off by more than 1, 2, 5, 10 um:", [(np.abs(d) > t).sum() for t in (1, 2, 5, 10)])
    for k in order[:4]:
        q = moved[k]
        b = build.layers.boundaries(np.array([plain.x[q], course.x[q]]), np.array([plain.y[q], course.y[q]]))
        print("   at", round(float(plain.x[q]), 3), round(float(plain.y[q]), 3), "from the fovea", round(float(np.hypot(plain.x[q], plain.y[q])), 3), "moved", np.round(1000 * np.array([course.x[q] - plain.x[q], course.y[q] - plain.y[q]]), 1).tolist(), "sheet", np.round(1000 * build.layers.bed_depth(1, np.array([plain.x[q], course.x[q]]), np.array([plain.y[q], course.y[q]])), 1).tolist(), "of the node", round(1000 * float(course.depth[q]), 1), {n: np.round(1000 * v, 1).tolist() for n, v in b.items() if n in ("z_nfl_gcl", "z_gcl_ipl")})
