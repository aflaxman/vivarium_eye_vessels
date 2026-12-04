import numpy as np, sys
import rig2
from rig2 import sl, P
seed = int(sys.argv[1])
if len(sys.argv) > 2: rig2.OPT["ring_smooth"] = float(sys.argv[2])
eye = sl.Eye(seed)
box = (-1.5, 1.5, -1.5, 1.5)
n_fn, axis, stretch, kind, edge_distance, target = rig2.bed_fields(eye, 1, None)
ringc = rig2.ring_centres_arc(eye) if rig2.OPT["ring_by_arc"] else sl.ring_centres(eye)
mesh = sl.plexus_mesh(seed, sl.S_CELL + 10, box, n_fn, axis, stretch, kind, ringc)
v, e, ring = mesh["vertex"], mesh["edges"], mesh["ring"]
er = e[ring]
deg = np.bincount(er.ravel(), minlength=len(v))
bad = np.flatnonzero((deg > 0) & (deg != 2))
area = 0.5 * abs(float((ringc["polygon"][:, 0] * np.roll(ringc["polygon"][:, 1], -1) - np.roll(ringc["polygon"][:, 0], -1) * ringc["polygon"][:, 1]).sum())) if "polygon" in ringc else 0
print("smooth", rig2.OPT["ring_smooth"], "area", round(area, 4), "ring count", ringc["count"], "perimeter", ringc["perimeter"], "bad nodes", len(bad))
c = mesh["centres"]; alw = mesh["always"]; emp = mesh["empty"]
for b in bad:
    p = v[b]
    d = np.hypot(*(c - p).T); o = np.argsort(d)[:6]
    print("bad node at", np.round(p, 3), "r", round(float(np.hypot(*p)), 3), "theta deg", round(float(np.degrees(np.arctan2(p[1], p[0]))), 1), "deg", deg[b], "edge distance um", round(1e3 * float(edge_distance(p[None])[0])))
    for k in o:
        print("    centre", np.round(c[k], 3), "dist um", round(1e3 * d[k]), "always", bool(alw[k]), "empty", bool(emp[k]), "kind", int(mesh["kind"][k]), "n", round(float(mesh["n"][k])), "edge dist um", round(1e3 * float(edge_distance(c[k][None])[0])))
# spacing of ring centres along the outline
xy = ringc["xy"]; cnt = ringc["count"]
outer, inner = xy[:cnt], xy[cnt:]
so = np.hypot(*(outer - np.roll(outer, 1, axis=0)).T); si = np.hypot(*(inner - np.roll(inner, 1, axis=0)).T)
print("outer spacing um min/median/max", [round(1e3 * x) for x in (so.min(), np.median(so), so.max())], "inner", [round(1e3 * x) for x in (si.min(), np.median(si), si.max())])
kept_always = alw.sum(); print("always centres kept", int(kept_always), "of", 2 * cnt)
sys.stdout.flush()
# are all always centres present among the centres?
from scipy.spatial import cKDTree
dd = cKDTree(c[alw]).query(xy)[0]; print("ring centres missing from the mesh:", int((dd > 1e-9).sum()))
