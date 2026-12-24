"""How often two stems that hang at one node are as wide but for a last digit, in the drawn tables of the eleven eyes."""
import numpy as np
from common import EYES, eye

from vivarium_eye_vessels.retina import wiring

for seed in EYES:
    state, nodes = eye(seed)
    plan = wiring.eye_plan(state, nodes, {"side_trees": 1, "side_tree_stem_taper_um": 1e6})
    table = plan.table
    up, role, radius = (table[c].to_numpy() for c in ("parent", "role", "radius"))
    stems = np.flatnonzero(role == 1)
    by = stems[np.argsort(up[stems], kind="stable")]
    same = np.flatnonzero(np.diff(up[by]) == 0)
    one, two = radius[by[same]], radius[by[same + 1]]
    print(seed, "pairs at one node", len(same), "to the bit as wide", int((one == two).sum()), "but for a last digit", int(((one != two) & (np.abs(one - two) < 1e-12)).sum()), flush=True)
