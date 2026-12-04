"""Judge B's slivers of the nerve fibre bed (r2fields.loops: centrelines of half width 0.375 um on a raster of 0.5 um; enclosed
patches under 100 um2 whose centroid lies in the window of 1 x 1 mm at (2, 0)), found again with judge B's raster, and for each
the pieces of the bed within 6 um of its centroid: their range of depth (one sheet or two) and how many junctions of the bed's
own graph stand there.      python jw_faces2.py DESIGN NAME PREFIX OUT.json"""
import json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage
import netlib as nl
import r2fields as rf

net = nl.load(sys.argv[1], sys.argv[2], sys.argv[3])
window = (1.5, -0.5, 2.5, 0.5)
x0, y0, x1, y1 = window
mx, my = (net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2
near = (mx > x0 - rf.PAD - 0.05) & (mx < x1 + rf.PAD + 0.05) & (my > y0 - rf.PAD - 0.05) & (my < y1 + rf.PAD + 0.05)
vessels = near & ~net.tree & (net.bed == 0)
px = rf.PX_LOOP
box = (x0 - rf.PAD, y0 - rf.PAD, x1 + rf.PAD, y1 + rf.PAD)
lines = nl.raster(net, vessels, box, px, half_width=0.75 * px)
labels, count = ndimage.label(~lines)
border = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
area_px = ndimage.sum_labels(np.ones(labels.shape, np.int32), labels, np.arange(1, count + 1))
com = ndimage.center_of_mass(np.ones(labels.shape, np.int8), labels, np.arange(1, count + 1))
closed = np.ones(count, bool); closed[border[border > 0] - 1] = False
idx = np.flatnonzero(vessels)
zmid = 0.5 * (net.z[net.a[idx]] + net.z[net.b[idx]]) if hasattr(net, "z") else None
deg = np.bincount(np.r_[net.a[idx], net.b[idx]], minlength=len(net.x))
out = []
for q in range(count):
    if not closed[q]:
        continue
    cy_, cx_ = com[q]
    cx, cy = box[0] + (cx_ + 0.5) * px, box[1] + (cy_ + 0.5) * px
    if not (x0 <= cx < x1 and y0 <= cy < y1):
        continue
    um2 = float(area_px[q]) * (px * 1e3) ** 2      # raster patch only (judge B adds the share of the line pixels)
    if um2 >= 100:
        continue
    d = np.hypot(mx[idx] - cx, my[idx] - cy)
    k = np.flatnonzero(d < 0.006)
    jn = np.unique(np.r_[net.a[idx[k]], net.b[idx[k]]])
    out.append(dict(x=round(float(cx), 4), y=round(float(cy), 4), patch_um2=round(um2, 2), pieces_within_6um=int(len(k)),
                    depth_range_um=None if zmid is None or not len(k) else round(float(1e3 * (zmid[k].max() - zmid[k].min())), 2),
                    junctions_of_the_bed_within_6um=int((deg[jn] >= 3).sum())))
two = [s for s in out if s["depth_range_um"] is not None and s["depth_range_um"] > 8]
one = [s for s in out if s["depth_range_um"] is not None and s["depth_range_um"] <= 8]
res = {"prefix": sys.argv[3], "enclosed patches under 100 um2 with the centroid in the window (judge B's raster; the patch alone)": len(out),
       "of these with pieces of the bed more than 8 um apart in depth within 6 um": len(two), "of these in one sheet": len(one),
       "of those in one sheet: with a junction of the bed within 6 um": int(sum(s["junctions_of_the_bed_within_6um"] > 0 for s in one)),
       "patch area (um2): quartiles": [float(np.quantile([s["patch_um2"] for s in out], p)) for p in (0.25, 0.5, 0.75)] if out else None,
       "examples, one sheet": sorted(one, key=lambda s: -s["patch_um2"])[:8], "examples, two sheets": sorted(two, key=lambda s: -s["patch_um2"])[:5]}
Path(sys.argv[4]).parent.mkdir(parents=True, exist_ok=True); Path(sys.argv[4]).write_text(json.dumps(res, indent=1) + "\n")
print(json.dumps(res)[:1800])
