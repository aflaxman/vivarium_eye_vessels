"""bright_by_lumen.py FOLDER EYE[,EYE] : brightness (of the exported deep picture, over the brightness of all its deep pieces) of the pieces of the deep bed by their lumen."""
import pickle, sys
sys.path[:0] = ["SCRATCH/next/src"]
import numpy as np
from PIL import Image
from scipy import ndimage
folder, eyes = sys.argv[1], sys.argv[2].split(",")
lum, val, off = [], [], []
for e in eyes:
    nd, sg, meta, grid = pickle.load(open(f"{folder}/pk_{e}.pkl", "rb")); a = np.asarray(Image.open(f"{folder}/pk_{e}_deep.export.png").convert("L"), float); s = a.shape[0]
    cx, cy = meta["field"]["centre"]; x, y = nd.x.to_numpy(), nd.y.to_numpy(); q = sg[sg.bed == 3]
    mx, my = 0.5 * (x[q.a] + x[q.b]), 0.5 * (y[q.a] + y[q.b]); col = (mx - cx + 1.5) / 3 * s - 0.5; row = (cy + 1.5 - my) / 3 * s - 0.5
    ok = (col > 2) & (col < s - 3) & (row > 2) & (row < s - 3) & (np.hypot(mx, my) > 0.8)
    v = ndimage.map_coordinates(ndimage.maximum_filter(a, 3), [row[ok], col[ok]], order=1); lum.append(2000 * q.radius.to_numpy()[ok]); val.append(v / v.mean())
    n = np.random.default_rng(1).uniform(2, s - 3, (2, 40000)); off.append(ndimage.map_coordinates(ndimage.maximum_filter(a, 3), n, order=1).mean() / v.mean())
lum, val = np.concatenate(lum), np.concatenate(val)
print(folder, "pieces", len(lum), "lumen um: median %.1f, 5 to 95 %%: %.1f to %.1f" % (np.median(lum), *np.percentile(lum, (5, 95))), "| brightness of any place %.2f" % np.mean(off))
for lo, hi in ((1.5, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 10), (10, 13)):
    k = (lum >= lo) & (lum < hi)
    if k.sum() > 50: print(f"  {lo:4} to {hi:4} um: {k.mean():5.2f} of the pieces, brightness {val[k].mean():.2f}, spread {val[k].std():.2f}")
