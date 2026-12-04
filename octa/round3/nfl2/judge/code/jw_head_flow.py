"""Blood on the nerve head by judge B's solve (flow_solve.py unchanged, case A: its saved flow per piece): the speed of red
cells (abs(flow) / (pi (radius - 0.9 um)^2), the rule of the exchange format, per piece, weighted by length) in the bed of the
nerve fibre layer on the head (0.55 to 1.0 disc radii), in the band of 0.75 mm beyond the margin, in its ties, and for
comparison in the superficial bed of that band.      python jw_head_flow.py PREFIX FLOW.npz OUT.json"""
import json, sys
from pathlib import Path
import numpy as np
import jm_bed as B

net = B.load(sys.argv[1]); meta = net["meta"]
x, y, a, b, role, bed, kind, radius = (net[k] for k in ("x", "y", "a", "b", "role", "bed", "kind", "radius"))
f = np.load(sys.argv[2])
q = np.full(len(a), np.nan); q[f["segment"]] = f["flow"]
disc = np.asarray(meta["anat"]["disc"], float); dr = float(meta["anat"]["disc_radius"])
cx, cy = meta["field"]["centre"]; half = meta["field"]["side"] / 2
mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
rr = np.hypot(mx - disc[0], my - disc[1])
proper = (np.abs(mx - cx) <= half) & (np.abs(my - cy) <= half)
length = np.hypot(x[a] - x[b], y[a] - y[b])
drawn = role == 0
speed = np.abs(q) / (np.pi * np.maximum(radius - 0.0009, 0.25 * radius) ** 2)
ok = np.isfinite(speed) & proper & ~drawn
groups = {
    "the bed on the head (0.55 to 1.0 disc radii)": ok & (bed == 0) & (rr >= 0.55 * dr) & (rr <= dr),
    "the bed in the band of 0.75 mm beyond the margin": ok & (bed == 0) & (rr > dr) & (rr <= dr + 0.75),
    "the ties (roles 1 and 2 with bed label 4)": ok & (bed == 4) & np.isin(role, (1, 2)),
    "arterial ties": ok & (bed == 4) & (role == 1), "venous ties": ok & (bed == 4) & (role == 2),
    "the superficial bed in that band (capillaries, role 3)": ok & (bed == 1) & (role == 3) & (rr > dr) & (rr <= dr + 0.75),
    "the bed's links in that band": ok & (role == 11) & (rr > dr) & (rr <= dr + 0.75),
}
res = {"prefix": sys.argv[1], "pieces not drawn in the field proper without a solved flow": int((~np.isfinite(speed) & proper & ~drawn).sum())}
for name, g in groups.items():
    if not g.any():
        res[name] = None; continue
    L, v = length[g], speed[g]
    w = np.maximum(L, 1e-9)
    mean = float((v * w).sum() / w.sum())
    order = np.argsort(v); cum = np.cumsum(w[order]) / w.sum()
    med = float(v[order][np.searchsorted(cum, 0.5)])
    res[name] = dict(pieces=int(g.sum()), mm=float(L.sum()), mean_speed_mm_s=mean, median_mm_s=med,
                     share_of_length_below_a_tenth_of_its_mean=float(w[v < 0.1 * mean].sum() / w.sum()), share_below_0_1_mm_s=float(w[v < 0.1].sum() / w.sum()),
                     share_above_3_mm_s=float(w[v > 3.0].sum() / w.sum()), share_above_10_mm_s=float(w[v > 10.0].sum() / w.sum()), fastest_mm_s=float(v.max()))
Path(sys.argv[3]).parent.mkdir(parents=True, exist_ok=True); Path(sys.argv[3]).write_text(json.dumps(res, indent=1) + "\n")
print(Path(sys.argv[1]).name, {k: ({kk: round(vv, 3) if isinstance(vv, float) else vv for kk, vv in v.items()} if isinstance(v, dict) else v) for k, v in res.items() if k != "prefix"})
