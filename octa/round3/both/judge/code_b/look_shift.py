"""Which pieces of the beds proper differ between two networks of one eye? Lists them by bed and role.
python look_shift.py PREFIX_A PREFIX_B [field|saved]"""
import sys
import numpy as np
from scipy.spatial import cKDTree
import same_tissue as st

a, meta_a = st.pieces(sys.argv[1])
b, meta_b = st.pieces(sys.argv[2])
region = sys.argv[3] if len(sys.argv) > 3 else "field"
def box_of(meta):
    (cx, cy), side = meta["field"]["centre"], meta["field"]["side"]
    half = side / 2 + (float(meta["field"].get("margin", 0.0)) if region == "saved" else 0.0)
    return (cx - half, cy - half, cx + half, cy + half)
ba, bb = box_of(meta_a), box_of(meta_b)
box = (max(ba[0], bb[0]), max(ba[1], bb[1]), min(ba[2], bb[2]), min(ba[3], bb[3]))
keys = ["x0", "y0", "z0", "x1", "y1", "z1"]
roles = meta_a.get("roles")
for name, s, o in (("A not in B", a, b), ("B not in A", b, a)):
    inside = ((s["mx"] >= box[0]) & (s["mx"] <= box[2]) & (s["my"] >= box[1]) & (s["my"] <= box[3])).to_numpy()
    s = s[inside].reset_index(drop=True)
    dist, _ = cKDTree(o[keys].to_numpy()).query(s[keys].to_numpy(), distance_upper_bound=1e-3)
    lost = s[(dist > st.TOLERANCE) & (s["bed"] != 0)]
    print(name, "pieces of beds other than the nerve fibre bed:", len(lost))
    if len(lost):
        lost = lost.assign(um=1e3 * np.hypot(lost["x1"] - lost["x0"], lost["y1"] - lost["y0"]))
        for (bed, role, kind), g in lost.groupby(["bed", "role", "kind"]):
            print(f"   bed {bed} role {role} ({roles[role] if roles else ''}) kind {kind}: {len(g)} pieces, {g['um'].sum():.0f} um en face, lumen {2000 * g['radius'].mean():.1f} um, about ({g['mx'].mean():.3f}, {g['my'].mean():.3f}), x {g['mx'].min():.3f} to {g['mx'].max():.3f}, y {g['my'].min():.3f} to {g['my'].max():.3f}, depth {1e3 * g['z0'].min():.0f} to {1e3 * g['z1'].max():.0f} um")
