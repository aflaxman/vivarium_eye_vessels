"""field_with_0.py EYE X Y SIDE: one field with side trees on the layers of side trees with icp_blend (0, 30), with the numbers of the three rules at 0 where the
tree has them, as the digests of its files: the same on the code of before the rules (tree 'before') and on the tree that is worked on (wt)."""
import hashlib
import os
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
from common import eye

from vivarium_eye_vessels.retina import bed_params, capillaries, interchange, wiring
from vivarium_eye_vessels.retina.layers import SIDE_TREE_LAYERS

seed, x, y, side = int(sys.argv[1]), *map(float, sys.argv[2:5])
state, table = eye(seed)
off = ("side_tree_eddy", "side_tree_bend_within", "line_edge_calm", "deep_line_edge_calm")
params = {"side_trees": 1, **{name: 0.0 for name in off if name in bed_params.PARAMS}}
of_eye = capillaries.eye_layers(state, {**SIDE_TREE_LAYERS, "icp_blend": (0.0, 30.0)})
begin = time.time()
np.seterr(all="raise")
plan = wiring.eye_plan(state, table, params, of_eye)
made = capillaries.network(state, table, (x, y), side, params, plan=plan)
np.seterr(all="warn")
with tempfile.TemporaryDirectory(dir="/dev/shm/larger_f/tmp") as folder:
    interchange.save(Path(folder) / "field", *made)
    held = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in sorted(Path(folder).iterdir()) if path.suffix != ".json"}
meta = {key: value for key, value in made[2].items() if key not in ("parameters", "provenance")}
meta["drawn"] = {k: ({a: b for a, b in v.items() if a != "eddies"} if k == "meander" else v) for k, v in meta["drawn"].items()}
said = hashlib.sha256(repr(sorted((k, repr(v)) for k, v in meta.items())).encode()).hexdigest()
print(os.environ["LARGER_TREE"], seed, (x, y), side, f"{len(made[0])} nodes, {len(made[1])} pieces, {time.time() - begin:.0f} s")
for name, digest in {**held, "description but for parameters and provenance": said}.items():
    print("  ", name, digest)
