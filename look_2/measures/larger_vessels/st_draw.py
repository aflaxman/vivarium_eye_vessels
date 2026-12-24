"""Fields of structure.py drawn white on black as wide as their lumen, blurred a little (left kinds, or grey): python st_draw.py OUT.png COLUMNS FILE.npz ..."""
import sys, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
out, cols = sys.argv[1], int(sys.argv[2]); files = sys.argv[3:]; rows = (len(files) + cols - 1) // cols
fig, axes = plt.subplots(rows, cols, figsize=(6 * cols, 6.25 * rows), dpi=100, squeeze=False)
for ax in axes.ravel(): ax.axis("off")
for ax, f in zip(axes.ravel(), files):
    q = np.load(f); x, y, a, b, lum, kind = (q[n] for n in ("x", "y", "a", "b", "lum", "kind")); px = 72 * 6 * .97 / 3.0
    for k, colour in ((2, "tab:blue"), (1, "tab:red")):
        w = (kind == k) & (lum > 8) & (np.abs(x[a]) < 1.6) & (np.abs(y[a]) < 1.6); ax.add_collection(LineCollection(np.stack([np.stack([x[a[w]], y[a[w]]], 1), np.stack([x[b[w]], y[b[w]]], 1)], 1), colors=colour, linewidths=lum[w] / 1000 * px, capstyle="round"))
    o = q["outline"]; ax.plot(np.r_[o[:, 0], o[0, 0]], np.r_[o[:, 1], o[0, 1]], color="0.6", lw=0.8); ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.5, 1.5); ax.set_aspect("equal"); ax.set_title(os.path.basename(f)[:-4], fontsize=9)
fig.subplots_adjust(0.005, 0.005, 0.995, 0.97, 0.02, 0.05); fig.savefig(out)
