"""Does a branch near the fovea hang on what is far from it? The plan of an eye is made twice: with ends laid
within 7.5 mm of the fovea (the prototype's domain) and within 5.0 mm only (beyond it the node table stays as
it is, so other vessels stand there and no ends). The rows of the two plans are compared within R mm of the
fovea: every row of the one must be in the other with the same place (to 1 nm), lumen (1e-9 mm) and kind.

    python reach_test.py SEED OUT.json
"""
import json, os, sys
from pathlib import Path
import numpy as np
import grow
grow.CACHE = Path(os.environ["BRANCHES_EYES"])
import branches as B

seed = int(sys.argv[1])
def rows(plan, radius):
    X, Y, P, R, K = plan["x"], plan["y"], plan["parent"], plan["radius"], plan["vtype"]
    s = np.flatnonzero((P >= 0) & (np.hypot(X, Y) < radius) & (np.hypot(X[np.maximum(P, 0)], Y[np.maximum(P, 0)]) < radius))
    key = np.column_stack([np.round(X[s] * 1e6), np.round(Y[s] * 1e6), np.round(X[P[s]] * 1e6), np.round(Y[P[s]] * 1e6), np.round(R[s] * 1e9), K[s]]).astype(np.int64)
    return {tuple(r) for r in key.tolist()}, int(plan["is_branch"][s].sum())
B.PARAMS["domain"] = 7.5
B.branch_plan.cache_clear(); wide = B.branch_plan(seed)
sets_wide = {r: rows(wide, r) for r in (2.0, 3.0, 4.0, 4.5)}
B.PARAMS["domain"] = 5.0
B.branch_plan.cache_clear(); narrow = B.branch_plan(seed)
out = {"seed": seed, "domains_mm": [7.5, 5.0], "within_mm": {}}
for r in (2.0, 3.0, 4.0, 4.5):
    a, na = sets_wide[r]; b, nb = rows(narrow, r)
    out["within_mm"][str(r)] = {"rows": len(a), "branch_rows": na, "rows_of_the_wide_plan_not_in_the_narrow": len(a - b), "rows_of_the_narrow_plan_not_in_the_wide": len(b - a)}
Path(sys.argv[2]).write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
