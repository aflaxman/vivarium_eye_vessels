"""Brute force for the share of arterial length whose lumen overlaps a venous lumen in
projection, in the four fields of one eye: every arterial sample point against every venous
segment near the field. Also the variant that looks at the nearest venous centreline only."""
import sys, json
import numpy as np
import chk_lib as L
from vivarium_eye_vessels.retina import ARTERY, VEIN

seed = int(sys.argv[1])
state, nodes = L.grow(seed)
net = L.Net(nodes)
a = np.flatnonzero(net.seg_type == ARTERY)
v = np.flatnonzero(net.seg_type == VEIN)
spacing = 0.002
out = {}
for name, field in L.fields_of(state).items():
    cx, cy, half = field
    # arterial sample points inside the field
    near_a = a[(np.abs((net.p0[a] + net.p1[a])[:, 0] / 2 - cx) < half + 0.4) & (np.abs((net.p0[a] + net.p1[a])[:, 1] / 2 - cy) < half + 0.4)]
    pieces = np.maximum(np.ceil(net.seg_len[near_a] / spacing), 1).astype(np.int64)
    seg = np.repeat(np.arange(len(near_a)), pieces)
    first = np.cumsum(pieces) - pieces
    frac = (np.arange(len(seg)) - first[seg] + 0.5) / pieces[seg]
    pts = net.p0[near_a][seg] + frac[:, None] * (net.p1[near_a][seg] - net.p0[near_a][seg])
    w = (net.seg_len[near_a] / pieces)[seg]
    r_a = net.seg_diam[near_a][seg] / 2000.0
    keep = L.in_field(pts, field)
    pts, w, r_a = pts[keep], w[keep], r_a[keep]
    near_v = v[(np.abs((net.p0[v] + net.p1[v])[:, 0] / 2 - cx) < half + 0.8) & (np.abs((net.p0[v] + net.p1[v])[:, 1] / 2 - cy) < half + 0.8)]
    v0, v1, r_v = net.p0[near_v], net.p1[near_v], net.seg_diam[near_v] / 2000.0
    overlap = np.zeros(len(pts), bool)
    nearest_only = np.zeros(len(pts), bool)
    for start in range(0, len(pts), 2000):
        q = pts[start:start + 2000]
        ab = v1 - v0
        denom = (ab * ab).sum(axis=1)
        t = ((q[:, None, :] - v0[None]) * ab[None]).sum(axis=2) / np.where(denom > 0, denom, 1.0)[None]
        t = np.clip(t, 0, 1)
        d = np.hypot(q[:, None, 0] - (v0[None, :, 0] + t * ab[None, :, 0]), q[:, None, 1] - (v0[None, :, 1] + t * ab[None, :, 1]))
        overlap[start:start + 2000] = (d < r_a[start:start + 2000, None] + r_v[None, :]).any(axis=1)
        k = d.argmin(axis=1)
        nearest_only[start:start + 2000] = d[np.arange(len(q)), k] < r_a[start:start + 2000] + r_v[k]
    out[name] = {
        "arterial_length_mm": float(w.sum()),
        "overlap_share_any_vein": float(w[overlap].sum() / w.sum()),
        "overlap_share_nearest_centreline_only": float(w[nearest_only].sum() / w.sum()),
    }
print(seed, json.dumps(out, indent=1))
