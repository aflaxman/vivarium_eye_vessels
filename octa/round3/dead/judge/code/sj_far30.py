"""A check of the second judge on the first judge's deficits (jd_holes.py), by a raster of my own and nothing of that
script: the share of a 6 x 6 mm field at the fovea that lies farther than 30 um from the nearest centre line.

    python sj_far30.py PREFIX OUT.json

Views: "bed1" (the pieces of bed 1 that are not drawn, and the drawn vessels) and "slab" (every piece whose middle lies
above the boundary of the inner plexiform and the inner nuclear layer of the layer file, and the drawn vessels). Centre
lines are sampled every 1 um into pixels of 4 um; the distance is the Euclidean distance transform; the lumens of drawn
vessels of 25 um and more are left out of the area (pixels within the radius of such a piece); the avascular zone is IN.
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import ndimage
from scipy.interpolate import RegularGridInterpolator

prefix, out = sys.argv[1], sys.argv[2]
H = 0.004
nodes = pd.read_parquet(f"{prefix}_nodes.parquet"); seg = pd.read_parquet(f"{prefix}_segments.parquet")
idx = pd.Index(nodes.index); a = idx.get_indexer(seg["a"].to_numpy()); b = idx.get_indexer(seg["b"].to_numpy())
x, y, d = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float), nodes["depth"].to_numpy(float)
role, bed, radius = seg["role"].to_numpy(), seg["bed"].to_numpy(), seg["radius"].to_numpy(float)
lay = np.load(f"{prefix}_layers.npz")
f = RegularGridInterpolator((lay["y"].astype(float), lay["x"].astype(float)), lay["z_ipl_inl"].astype(float), bounds_error=False, fill_value=None)
mx, my, md = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b]), 0.5 * (d[a] + d[b])
above = md <= f(np.column_stack([my, mx]))
n = int(round(6.0 / H))
def raster(sel):
    img = np.zeros((n, n), bool)
    for i in np.flatnonzero(sel):
        L = np.hypot(x[b[i]] - x[a[i]], y[b[i]] - y[a[i]])
        t = np.linspace(0, 1, max(2, int(L / 0.001) + 2))
        px = np.floor((x[a[i]] + t * (x[b[i]] - x[a[i]]) + 3.0) / H).astype(int); py = np.floor((y[a[i]] + t * (y[b[i]] - y[a[i]]) + 3.0) / H).astype(int)
        ok = (px >= 0) & (px < n) & (py >= 0) & (py < n)
        img[py[ok], px[ok]] = True
    return img
near = (np.abs(mx) < 3.1) & (np.abs(my) < 3.1)
drawn = role == 0
wide = raster(near & drawn & (2 * radius >= 0.025))
gy, gx = np.mgrid[0:n, 0:n]
# pixels inside the lumen of a wide drawn vessel: within its radius of its centre line (the largest radius of the wide pieces is used per pixel by a distance transform with the radius carried)
dist_wide, ind = ndimage.distance_transform_edt(~wide, sampling=H, return_indices=True)
rad_img = np.zeros((n, n))
for i in np.flatnonzero(near & drawn & (2 * radius >= 0.025)):
    px = int(np.floor((mx[i] + 3.0) / H)); py = int(np.floor((my[i] + 3.0) / H))
    if 0 <= px < n and 0 <= py < n:
        rad_img[py, px] = max(rad_img[py, px], radius[i])
rad_img = ndimage.maximum_filter(rad_img, size=5)  # (a piece is longer than a pixel: its radius at the pixels of its line nearby)
lumen = dist_wide <= rad_img[ind[0], ind[1]]
res = {"prefix": prefix, "pixel_um": 1000 * H}
for view, sel in (("bed1", near & (drawn | (bed == 1))), ("slab", near & (drawn | above))):
    lines = raster(sel)
    dist = ndimage.distance_transform_edt(~lines, sampling=H)
    area = ~lumen
    far = (dist > 0.030) & area
    res[view] = {"share_beyond_30um_percent": round(100 * far.sum() / area.sum(), 3), "share_beyond_50um_percent": round(100 * ((dist > 0.050) & area).sum() / area.sum(), 3),
                 "largest_distance_um": round(1000 * float(dist[area].max()), 1), "pieces": int(sel.sum())}
Path(out).parent.mkdir(parents=True, exist_ok=True)
Path(out).write_text(json.dumps(res, indent=1) + "\n")
print(json.dumps(res))
