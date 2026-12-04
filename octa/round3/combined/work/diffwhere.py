"""diffwhere.py A B [field|saved]: where the pieces lie that differ between two networks, in clusters; how far the nearest piece of the other is"""
import sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, "judge/code")
import same_tissue as st
a, ma = st.pieces(sys.argv[1]); b, mb = st.pieces(sys.argv[2])
region = sys.argv[3] if len(sys.argv) > 3 else "saved"
def box_of(meta):
    (cx, cy), side = meta["field"]["centre"], meta["field"]["side"]
    half = side / 2 + (float(meta["field"].get("margin", 0.0)) if region == "saved" else 0.0)
    return (cx - half, cy - half, cx + half, cy + half)
ba, bb = box_of(ma), box_of(mb)
box = (max(ba[0], bb[0]), max(ba[1], bb[1]), min(ba[2], bb[2]), min(ba[3], bb[3]))
keys = ["x0", "y0", "z0", "x1", "y1", "z1"]
for name, s, o in (("A not in B", a, b), ("B not in A", b, a)):
    inside = ((s["mx"] >= box[0]) & (s["mx"] <= box[2]) & (s["my"] >= box[1]) & (s["my"] <= box[3])).to_numpy()
    s = s[inside].reset_index(drop=True)
    dist, _ = cKDTree(o[keys].to_numpy()).query(s[keys].to_numpy(), distance_upper_bound=1e-3)
    lost = s[(dist > st.TOLERANCE)]
    if not len(lost):
        print(name, 0); continue
    mid = lost[["mx", "my"]].to_numpy()
    om = cKDTree(o[["mx", "my"]].to_numpy())
    dn, _ = om.query(mid)
    # clusters: pieces within 30 um
    pairs = cKDTree(mid).query_pairs(0.03, output_type="ndarray")
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n = len(mid)
    _, lab = connected_components(coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(n, n)), directed=False)
    print(name, n, "pieces in", lab.max() + 1, "clusters")
    for k in range(lab.max() + 1):
        m = lab == k
        g = lost[m]
        print(f"   ({mid[m, 0].mean():.3f}, {mid[m, 1].mean():.3f}) pieces {m.sum()} beds {sorted(set(g['bed']))} roles {sorted(set(g['role']))} nearest piece of the other net: {1e3 * dn[m].min():.2f} to {1e3 * dn[m].max():.2f} um; extent {1e3 * np.hypot(np.ptp(mid[m, 0]), np.ptp(mid[m, 1])):.0f} um")
