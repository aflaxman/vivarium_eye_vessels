"""diffroles.py A B: the pieces of what both networks save that have no same piece in the other, by bed and role name."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "judge" / "code"))
import same_tissue as ST
a, ma = ST.pieces(sys.argv[1]); b, mb = ST.pieces(sys.argv[2])
keys = ["x0", "y0", "z0", "x1", "y1", "z1"]
def box(m):
    (cx, cy), h = m["field"]["centre"], m["field"]["side"] / 2 + m["field"].get("margin", 0.0)
    return cx - h, cy - h, cx + h, cy + h
ba, bb = box(ma), box(mb)
x0, y0, x1, y1 = max(ba[0], bb[0]), max(ba[1], bb[1]), min(ba[2], bb[2]), min(ba[3], bb[3])
for label, s, t, names in (("in A and not in B", a, b, ma["roles"]), ("in B and not in A", b, a, mb["roles"])):
    s = s[(s["mx"] >= x0) & (s["mx"] <= x1) & (s["my"] >= y0) & (s["my"] <= y1)].reset_index(drop=True)
    d, _ = cKDTree(t[keys].to_numpy()).query(s[keys].to_numpy(), distance_upper_bound=1e-3)
    lost = s[d > ST.TOLERANCE]
    print(label, {f"{ST.BEDS[int(k[0])]} / {names[int(k[1])]}": int(len(g)) for k, g in lost.groupby(["bed", "role"])})
