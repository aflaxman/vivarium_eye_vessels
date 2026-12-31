"""pairs_close.py PATTERN EYES : of the lines of the deep bed: share of the length that has another line of the bed beside it (within 35 degrees of its course, more than 0.06 mm away along the bed itself is not asked) at 6-15, 15-25, 25-35, 35-50 um."""
import pickle, sys, numpy as np
from scipy.spatial import cKDTree
for e in sys.argv[2].split(","):
    nd, sg, meta, grid = pickle.load(open(sys.argv[1].replace("*", e), "rb")); q = (sg["bed"].to_numpy() == 3); x, y = nd["x"].to_numpy(float) * 1000, nd["y"].to_numpy(float) * 1000; a, b = sg["a"].to_numpy()[q], sg["b"].to_numpy()[q]; mx, my = (x[a] + x[b]) / 2, (y[a] + y[b]) / 2; L = np.hypot(x[a] - x[b], y[a] - y[b]); t = np.arctan2(y[b] - y[a], x[b] - x[a]); c = meta["field"]["centre"]; far = np.hypot(mx - c[0] * 1000, my - c[1] * 1000) < 1450; T = cKDTree(np.c_[mx, my]); out = []
    pairs = T.query_pairs(50, output_type="ndarray"); i, j = pairs.T; dx, dy = mx[j] - mx[i], my[j] - my[i]; near = np.abs(np.cos(t[i] - t[j])) > np.cos(np.radians(35)); side_i = np.abs(-np.sin(t[i]) * dx + np.cos(t[i]) * dy); along_i = np.abs(np.cos(t[i]) * dx + np.sin(t[i]) * dy); ok = near & (along_i < 8)
    best = np.full(len(mx), np.inf); np.minimum.at(best, i[ok], side_i[ok]); np.minimum.at(best, j[ok], side_i[ok]); W = L * far
    print(e, "mm", round(W.sum() / 1000, 1), "beside at <6, 6-15, 15-25, 25-35, 35-50 um:", [round(float(W[(best >= lo) & (best < hi)].sum() / W.sum()), 3) for lo, hi in ((0, 6), (6, 15), (15, 25), (25, 35), (35, 50))])
