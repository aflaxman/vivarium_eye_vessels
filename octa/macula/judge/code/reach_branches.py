"""Reach of the plan of the design "branches": the plan of an eye made with ends within 7.5 mm of the fovea (the
prototype's domain) and with ends within 5.0 mm only. Rows of the two plans are compared by place and lumen
within 2, 3 and 4 mm of the fovea.

    protos/py_branches.sh code/reach_branches.py SEED DOMAIN OUT.npz     (one plan per process)
    protos/py_branches.sh code/reach_branches.py compare A.npz B.npz
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

J = Path(__file__).resolve().parents[1]
if sys.argv[1] == "compare":
    from scipy.spatial import cKDTree

    a, b = np.load(sys.argv[2]), np.load(sys.argv[3])
    out = {}
    for reach in (2.0, 3.0, 4.0):
        ia = np.hypot(a["x"], a["y"]) < reach
        ib = np.hypot(b["x"], b["y"]) < reach
        pa = np.column_stack([a["x"][ia], a["y"][ia], a["px"][ia], a["py"][ia]])
        pb = np.column_stack([b["x"][ib], b["y"][ib], b["px"][ib], b["py"][ib]])
        d, k = cKDTree(pb).query(pa)
        same = d < 1e-6
        lumen = same & (np.abs(a["radius"][ia] - b["radius"][ib][k]) > 1e-9)
        out[f"within {reach:g} mm"] = {"rows": int(ia.sum()), "without the same row in the other plan": int((~same).sum()), "with another lumen": int(lumen.sum()), "rows of the other plan": int(ib.sum())}
    print(json.dumps(out, indent=1))
else:
    seed, domain, out = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
    sys.path.insert(0, str(J / "protos" / "branches"))
    import grow

    grow.CACHE = J / "harness" / "work" / "eyes"
    import branches as BR

    BR.PARAMS["domain"] = domain
    p = BR.branch_plan(seed)
    parent = np.asarray(p["parent"])
    has = parent >= 0
    px, py = np.where(has, p["x"][np.maximum(parent, 0)], np.nan), np.where(has, p["y"][np.maximum(parent, 0)], np.nan)
    np.savez_compressed(out, x=p["x"][has], y=p["y"][has], px=px[has], py=py[has], radius=p["radius"][has])
    print("plan of eye", seed, "with ends within", domain, "mm:", int(has.sum()), "rows")
