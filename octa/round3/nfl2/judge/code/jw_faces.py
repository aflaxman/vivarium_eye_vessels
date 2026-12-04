"""The small en-face loops of the bed of the nerve fibre layer in the window of 1 x 1 mm at (2, 0), found by a raster of my own
(1 um; centrelines; background joined by edges only): every enclosed patch under 100 um2, with the pieces that bound it:
do they lie in one sheet (depths within 8 um: a small loop of the graph) or in two (one capillary above another)?
      python jw_faces.py PREFIX OUT.json"""
import json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage
import interchange as ix

nodes, seg, meta = ix.load(sys.argv[1])
x, y, z = (nodes[c].to_numpy() for c in ("x", "y", "depth"))
a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
pick = np.flatnonzero((seg["bed"].to_numpy() == 0) & (seg["role"].to_numpy() != 0))
mx, my = 0.5 * (x[a[pick]] + x[b[pick]]), 0.5 * (y[a[pick]] + y[b[pick]])
pick = pick[(np.abs(mx - 2.0) <= 0.53) & (np.abs(my) <= 0.53)]
PX, X0, Y0, NPX = 0.001, 1.47, -0.53, 1060
owner = -np.ones((NPX, NPX), np.int64)
for k, s in enumerate(pick):
    t = np.linspace(0, 1, 60)
    px = ((x[a[s]] + t * (x[b[s]] - x[a[s]]) - X0) / PX).astype(int); py = ((y[a[s]] + t * (y[b[s]] - y[a[s]]) - Y0) / PX).astype(int)
    ok = (px >= 0) & (px < NPX) & (py >= 0) & (py < NPX)
    owner[py[ok], px[ok]] = k
lab, n = ndimage.label(owner < 0)          # 4-connected background
area = ndimage.sum_labels(np.ones_like(lab), lab, np.arange(1, n + 1))
obj = ndimage.find_objects(lab)
zmid = 0.5 * (z[a[pick]] + z[b[pick]])
small = []
for q in range(n):
    if area[q] >= 100:
        continue
    sl = obj[q]
    if sl[0].start < 30 or sl[1].start < 30 or sl[0].stop > NPX - 30 or sl[1].stop > NPX - 30:
        continue
    y0, y1, x0, x1 = max(sl[0].start - 1, 0), min(sl[0].stop + 1, NPX), max(sl[1].start - 1, 0), min(sl[1].stop + 1, NPX)
    ring = ndimage.binary_dilation(lab[y0:y1, x0:x1] == q + 1, structure=np.ones((3, 3), bool)) & (owner[y0:y1, x0:x1] >= 0)
    ks = np.unique(owner[y0:y1, x0:x1][ring])
    if len(ks) == 0:
        continue
    small.append(dict(area_um2=float(area[q]), pieces=int(len(ks)), depth_range_um=float(1e3 * (zmid[ks].max() - zmid[ks].min())),
                      x=float(X0 + PX * 0.5 * (sl[1].start + sl[1].stop)), y=float(Y0 + PX * 0.5 * (sl[0].start + sl[0].stop))))
one = [s for s in small if s["depth_range_um"] <= 8.0]; two = [s for s in small if s["depth_range_um"] > 8.0]
res = {"prefix": sys.argv[1], "enclosed patches under 100 um2 between centrelines, per mm2 (my raster of 1 um)": len(small),
       "of these bounded by pieces of ONE sheet (depths within 8 um): small loops of the graph": len(one),
       "of these bounded by pieces more than 8 um apart in depth: one capillary above another": len(two),
       "area of those of one sheet (um2): median": float(np.median([s["area_um2"] for s in one])) if one else None,
       "under 10 um2 among those of one sheet": int(sum(s["area_um2"] < 10 for s in one)),
       "examples of one sheet (x, y mm; area um2; depth range um)": [[round(s["x"], 4), round(s["y"], 4), s["area_um2"], round(s["depth_range_um"], 2)] for s in sorted(one, key=lambda s: -s["area_um2"])[:6]]}
Path(sys.argv[2]).parent.mkdir(parents=True, exist_ok=True); Path(sys.argv[2]).write_text(json.dumps(res, indent=1) + "\n")
print(Path(sys.argv[1]).name, {k: v for k, v in res.items() if k != "prefix"})
