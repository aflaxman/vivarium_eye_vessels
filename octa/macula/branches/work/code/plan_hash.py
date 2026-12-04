"""A fingerprint of the branch plan of an eye (rows, lumens, tips, kinds of units): python plan_hash.py SEED"""
import hashlib, os, sys
from pathlib import Path
import numpy as np
import grow
grow.CACHE = Path(os.environ["BRANCHES_EYES"])
import branches as B
plan = B.branch_plan(int(sys.argv[1]))
h = hashlib.sha256()
for k in ("x", "y", "parent", "radius", "vtype", "children", "terminals", "unit_flow", "carried", "vortex", "vortex_weight"):
    h.update(np.ascontiguousarray(plan[k]).tobytes())
h.update("|".join(plan["pattern"].tolist()).encode())
print(sys.argv[1], h.hexdigest())
