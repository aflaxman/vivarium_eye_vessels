"""dots_where.py NETS PICTURES EYES OFF : what lies under the bright dots (peaks over 1.7 and 2.1 times the grey of the lines, as
middle_grain.py finds them) of drawn deep pictures: shares of the dots with, within 15 um and in the deep slab, a vessel between the
beds or a collecting venule (roles 4, 5, 6), a venule or arteriole of the bed (2, 3), a junction of three pieces or more, only a run of
a line, or no vessel; beside it the same shares about places drawn by chance on the axes of the vessels in the slab."""
import pickle, sys, numpy as np
S = "SCRATCH"; sys.path[:0] = [S + "/mend/src", S + "/tools_real"]
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import shape
from vivarium_eye_vessels.octa import surfaces
nets, pics, eyes, off = sys.argv[1], sys.argv[2], sys.argv[3].split(","), float(sys.argv[4])
KIND = ["between beds, collecting", "small venule, arteriole", "junction", "line", "none"]; NEAR = .015
tot = {}
for e in eyes:
    small = np.asarray(Image.open(pics.replace("*", e)).convert("L"), float); a = nd.zoom(small, shape.UP, order=3, mode="nearest")
    k, t = shape.ridges(nd.gaussian_filter(a, 0.6)); dark = shape.middle_of(k); away = nd.distance_transform_edt(~dark) * shape.UM; edge = np.zeros_like(dark); edge[24:-24, 24:-24] = True
    sk, _ = shape.lines_of(k, t, ~dark & (away > 450) & edge); M = np.median(nd.gaussian_filter(a, 0.8)[sk & (away > 100) & edge]); z = (~dark & (away > 60) & edge)[:: shape.UP, :: shape.UP]
    nodes, sg, meta, grid = pickle.load(open(nets.replace("*", e), "rb")); s = surfaces.from_layer_grid(grid); cx, cy = (float(v) for v in meta["field"]["centre"])
    x, y, h = (nodes[c].to_numpy(float) for c in ("x", "y", "depth")); A, B = sg["a"].to_numpy(), sg["b"].to_numpy(); role = sg["role"].to_numpy(); lum = sg["radius"].to_numpy(float) * 2000
    inside = (abs((x[A] + x[B]) / 2 - cx) < 1.55) & (abs((y[A] + y[B]) / 2 - cy) < 1.55); A, B, role, lum = A[inside], B[inside], role[inside], lum[inside]
    f = np.linspace(0, 1, 5); px, py, ph = (np.outer(1 - f, v[A]) + np.outer(f, v[B]) for v in (x, y, h)); top = s.boundary("ZEISS_IPL", px, py) + off; deep = ph * 1000 >= top; who = np.broadcast_to(np.arange(len(A)), px.shape)
    P = np.c_[px[deep], py[deep]]; R = role[who[deep]]; W = lum[who[deep]]; tree = cKDTree(P)
    lowest = deep.any(axis=0); degree = np.bincount(np.r_[A[lowest], B[lowest]], minlength=len(x)); J = cKDTree(np.c_[x, y][degree >= 3])

    def kinds(q):
        out = np.full(len(q), 4); near = tree.query_ball_point(q, NEAR); junction = J.query(q)[0] < NEAR; wide = np.zeros(len(q))
        for i, n in enumerate(near):
            if n:
                r = R[n]; wide[i] = W[n].max(); out[i] = 0 if np.isin(r, (4, 5, 6)).any() else 1 if np.isin(r, (2, 3)).any() else 2 if junction[i] else 3
        return out, wide

    peak = (small == nd.maximum_filter(small, 3)) & z; mm2 = z.sum() * 1e-4
    for q in (1.7, 2.1):
        r, c = np.nonzero(peak & (small > q * M)); g, w = kinds(np.c_[cx - 1.5 + (c + .5) * .01, cy + 1.5 - (r + .5) * .01]); tot.setdefault(q, []).append((np.bincount(g, minlength=5) / mm2, w, small[r, c], len(r)))
    pc = np.floor((P[:, 0] - cx + 1.5) / .01).astype(int); pr = np.floor((cy + 1.5 - P[:, 1]) / .01).astype(int); ok = (pc >= 0) & (pc < 300) & (pr >= 0) & (pr < 300); ok[ok] = z[pr[ok], pc[ok]]
    pick = np.random.default_rng(0).choice(np.flatnonzero(ok), 1500, replace=False); g, w = kinds(P[pick]); tot.setdefault("by chance", []).append((np.bincount(g, minlength=5) / 1500, w, np.zeros(1), 1500))
print(f"{'':14s}" + "".join(f"{k:>27s}" for k in KIND) + "   dots a mm2, median lumen (um) under them")
for q, v in tot.items():
    m = np.mean([i[0] for i in v], axis=0); print(f"{str(q):14s}" + "".join(f"{i:27.3f}" for i in m / m.sum()) + f"   {m.sum():6.1f}  {np.median(np.concatenate([i[1] for i in v])):5.1f}")
