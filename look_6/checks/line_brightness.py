"""line_brightness.py FOLDER EYE : the grey of the exported deep picture over the pieces of the deep bed, by their lumen"""
import pickle, sys
import numpy as np
from PIL import Image
folder, eye = sys.argv[1], int(sys.argv[2])
nd, sg, meta, grid = pickle.load(open(f"/dev/shm/d/out/{folder}/pk_{eye}.pkl", "rb"))
im = np.asarray(Image.open(f"/dev/shm/d/out/{folder}/pk_{eye}_deep.export.png"), dtype=float)
cx, cy = meta["field"]["centre"]
x, y = nd["x"].to_numpy(), nd["y"].to_numpy()
a, b = sg["a"].to_numpy(), sg["b"].to_numpy()
deep = sg["bed"].to_numpy() == 3
px = im.shape[0] / 3.0
mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
col, row = np.floor((mx - cx + 1.5) * px).astype(int), np.floor((cy + 1.5 - my) * px).astype(int)
ok = deep & (col >= 0) & (col < im.shape[1]) & (row >= 0) & (row < im.shape[0])
length = np.hypot(x[a] - x[b], y[a] - y[b])
lum = 2e3 * sg["radius"].to_numpy()
g = im[row[ok], col[ok]]; l = lum[ok]; w = length[ok]
print(folder, eye, "deep pieces", ok.sum(), "length", f"{w.sum():.0f} mm; lumen um p5 p25 p50 p75 p95:", np.round(np.percentile(l, (5, 25, 50, 75, 95)), 1), "picture", im.shape, "mean", round(im.mean(), 1))
for lo, hi in ((0, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 10), (10, 13), (13, 30)):
    k = (l >= lo) & (l < hi)
    if k.sum() > 30: print(f"  {lo:>2}-{hi:<2} um: {w[k].sum():6.1f} mm, grey mean {np.average(g[k], weights=w[k]):5.1f}, p25 {np.percentile(g[k], 25):5.1f}, p75 {np.percentile(g[k], 75):5.1f}")
