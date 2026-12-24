"""off_the_plan.py: which nodes of the small field that stand at a row of the node table do not lie where the plan has that row, before the corners, and by how much
(tests/test_retina_capillaries_side_trees.py, test_a_field_with_side_trees_draws_its_vessels_where_its_plan_has_them, asks for the same place to the bit)."""

import dataclasses

import numpy as np
from common import built

from vivarium_eye_vessels.retina import capillaries

build = built(12, (0.6137, -0.4051), 1.5)
still = {**build.params, "side_tree_pull_um": 0.0}
before = capillaries._courses(dataclasses.replace(build, params=still)).courses
nodes = build.result[0]
at = np.column_stack([before.x[build.points], before.y[build.points]])
row = nodes["tree_node"].to_numpy()
stands = np.flatnonzero(row >= 0)
plan = build.plan
off = np.hypot(at[stands, 0] - plan.x[row[stands]], at[stands, 1] - plan.y[row[stands]])
some = np.flatnonzero(off > 0)
print(f"{len(stands)} nodes at rows, {len(some)} not at the place of the plan, by up to {1000 * off.max():.4f} um")
table = plan.table
for k in some[:12]:
    r = row[stands[k]]
    print("  row", int(r), "off", off[k], "at", at[stands[k]], "plan", plan.x[r], plan.y[r], "depth", float(nodes["depth"].iloc[stands[k]]), "radius of the plan", float(plan.radius[r]))
    where = np.flatnonzero(table["node"].to_numpy() == r)
    print("     rows of the drawn table of that node:", [(int(w), float(table["x"].iloc[w]), float(table["y"].iloc[w]), int(table["role"].iloc[w])) for w in where])
