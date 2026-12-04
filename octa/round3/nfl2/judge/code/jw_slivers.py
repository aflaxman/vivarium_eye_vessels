"""Where the small en-face loops ("slivers") of the bed of the nerve fibre layer come from: pairs of pieces of the bed that cross
in the plane without sharing a node, in the window of 1 x 1 mm at (2, 0): how many per mm2, the difference of depth at the
crossing (a crossing at one depth would be a fault of lumens; one at different depths is two sheets, one above the other), and
the angle between the two pieces (a shallow crossing makes a sliver en face).      python jw_slivers.py PREFIX OUT.json [X Y]"""
import json, sys
from pathlib import Path
import numpy as np
import interchange as ix

prefix = sys.argv[1]
cx, cy = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (2.0, 0.0)
nodes, seg, meta = ix.load(prefix)
x, y, z = (nodes[c].to_numpy() for c in ("x", "y", "depth"))
a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
pick = np.flatnonzero((seg["bed"].to_numpy() == 0) & (seg["role"].to_numpy() != 0))
mx, my = 0.5 * (x[a[pick]] + x[b[pick]]), 0.5 * (y[a[pick]] + y[b[pick]])
pick = pick[(np.abs(mx - cx) <= 0.5) & (np.abs(my - cy) <= 0.5)]
pa, pb = a[pick], b[pick]
ax_, ay_, bx_, by_ = x[pa], y[pa], x[pb], y[pb]
n = len(pick)
cross, dz, ang = 0, [], []
radius = seg["radius"].to_numpy()[pick]
for i0 in range(0, n, 400):
    i = np.arange(i0, min(n, i0 + 400))
    # piece i against every piece j > i
    d1x, d1y = (bx_ - ax_)[i, None], (by_ - ay_)[i, None]
    d2x, d2y = (bx_ - ax_)[None, :], (by_ - ay_)[None, :]
    ex, ey = ax_[None, :] - ax_[i, None], ay_[None, :] - ay_[i, None]
    den = d1x * d2y - d1y * d2x
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (ex * d2y - ey * d2x) / den
        u = (ex * d1y - ey * d1x) / den
    hit = (np.abs(den) > 1e-18) & (t > 1e-9) & (t < 1 - 1e-9) & (u > 1e-9) & (u < 1 - 1e-9)
    hit &= np.arange(n)[None, :] > i[:, None]
    shared = (pa[i, None] == pa[None, :]) | (pa[i, None] == pb[None, :]) | (pb[i, None] == pa[None, :]) | (pb[i, None] == pb[None, :])
    hit &= ~shared
    ii, jj = np.nonzero(hit)
    if len(ii):
        gi = i[ii]
        zi = z[pa[gi]] + t[ii, jj] * (z[pb[gi]] - z[pa[gi]])
        zj = z[pa[jj]] + u[ii, jj] * (z[pb[jj]] - z[pa[jj]])
        dz += list(1e3 * np.abs(zi - zj) - 1e3 * (radius[gi] + radius[jj]))
        c = np.abs(d1x[ii, 0] * d2x[0, jj] + d1y[ii, 0] * d2y[0, jj]) / (np.hypot(d1x[ii, 0], d1y[ii, 0]) * np.hypot(d2x[0, jj], d2y[0, jj]))
        ang += list(np.degrees(np.arccos(np.clip(c, 0, 1))))
        cross += len(ii)
dz, ang = np.array(dz), np.array(ang)
length = float(np.hypot(bx_ - ax_, by_ - ay_).sum())
res = {"prefix": prefix, "window": [cx, cy, 1.0], "pieces of the bed in the window": int(n), "length of the bed in the window (mm)": length,
       "pairs of pieces of the bed that cross in the plane without a shared node, per mm2": int(cross),
       "of these with the two lumens apart in depth (wall to wall above 0)": int((dz > 0).sum()) if cross else 0,
       "of these with the two lumens touching or through each other in depth": int((dz <= 0).sum()) if cross else 0,
       "gap in depth between the two walls at the crossing (um): median; least": [float(np.median(dz)), float(dz.min())] if cross else None,
       "angle between the two pieces (degrees): median; share under 15; share under 30": [float(np.median(ang)), float((ang < 15).mean()), float((ang < 30).mean())] if cross else None,
       "crossings per mm of the bed": cross / max(length, 1e-9)}
Path(sys.argv[2]).parent.mkdir(parents=True, exist_ok=True); Path(sys.argv[2]).write_text(json.dumps(res, indent=1) + "\n")
print(Path(prefix).name, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res.items() if k != "prefix"})
