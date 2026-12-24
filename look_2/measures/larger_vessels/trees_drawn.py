"""The vessels of nets without the camera: arteries red, veins blue, wide as their lumen: python trees_drawn.py OUT SIDE NET.pkl ..."""
import sys, pickle
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import os
sys.path.insert(0, os.environ.get("LOOK2_SRC", "/dev/shm/look2/src_f"))
out, side = sys.argv[1], float(sys.argv[2]); files = sys.argv[3:]
fig, axes = plt.subplots(1, len(files), figsize=(9 * len(files), 9), dpi=100)
for ax, f in zip(np.atleast_1d(axes), files):
    n, s, about, grid = pickle.load(open(f, "rb"))
    a, b = s["a"].to_numpy() if "a" in s else s.iloc[:, 0].to_numpy(), s["b"].to_numpy() if "b" in s else s.iloc[:, 1].to_numpy()
    if f == files[0]: print(list(n.columns), list(s.columns), len(n), len(s))
    x, y = n["x"].to_numpy(), n["y"].to_numpy(); r = s["radius"].to_numpy() if "radius" in s else s["r"].to_numpy(); k = s["kind"].to_numpy(); role = s["role"].to_numpy()
    px = 72 * 9 * .78 / side  # points a mm, about
    for kind, colour in ((3, "0.75"), (2, "tab:blue"), (1, "tab:red")):
        w = (k == kind) & (np.hypot(x[a], y[a]) < 1.2 * side)
        if kind == 3: w &= role == 8
        lines = np.stack([np.stack([x[a[w]], y[a[w]]], 1), np.stack([x[b[w]], y[b[w]]], 1)], 1)
        ax.add_collection(LineCollection(lines, colors=colour, linewidths=2 * r[w] * px))
    ax.set_xlim(-side / 2, side / 2); ax.set_ylim(-side / 2, side / 2); ax.set_aspect("equal"); ax.set_title(f.split("/")[-1])
fig.tight_layout(); fig.savefig(out)
