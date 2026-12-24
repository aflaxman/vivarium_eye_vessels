"""The rim of the dark middle: the picture, and the vessels of the net by role: python rim_view.py OUT.png HALF_MM NET.pkl PICTURE.png ..."""
import sys, pickle
sys.path.insert(0, "/dev/shm/look2/src_p")
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from PIL import Image
out, h = sys.argv[1], float(sys.argv[2]); a = sys.argv[3:]; k = len(a) // 2
fig, ax = plt.subplots(k, 2, figsize=(18, 9 * k), dpi=100, squeeze=False)
for i, (net, pic) in enumerate(zip(a[::2], a[1::2])):
    n, s, about, grid = pickle.load(open(net, "rb")); im = np.asarray(Image.open(pic).convert("L")); c = 150; w = int(h * 100); ax[i, 0].imshow(im[c - w : c + w, c - w : c + w], cmap="gray", extent=(-h, h, -h, h), interpolation="bicubic"); x, y, z = n["x"].to_numpy(), n["y"].to_numpy(), n["depth"].to_numpy(); p, q = s["a"].to_numpy(), s["b"].to_numpy(); role, bed, lum = s["role"].to_numpy(), s["bed"].to_numpy(), 2000 * s["radius"].to_numpy(); near = (np.abs(x[p]) < h * 1.1) & (np.abs(y[p]) < h * 1.1)
    for roles, beds, colour, on in (((7,), (2, 3), "0.8", 1), ((7,), (1,), "0.25", 2), ((11, 4, 5), None, "tab:orange", 3), ((0, 1), None, "purple", 4), ((2,), None, "tab:red", 5), ((3,), None, "tab:blue", 5), ((8,), None, "limegreen", 6), ((9,), None, "gold", 6)):
        m = near & np.isin(role, roles) & (np.isin(bed, beds) if beds else True); ax[i, 1].add_collection(LineCollection(np.stack([np.stack([x[p[m]], y[p[m]]], 1), np.stack([x[q[m]], y[q[m]]], 1)], 1), colors=colour, linewidths=np.maximum(lum[m] / 1000 * 72 * 9 * .95 / (2 * h), .4), zorder=on))
    ax[i, 1].set_xlim(-h, h); ax[i, 1].set_ylim(-h, h); ax[i, 1].set_aspect("equal"); ax[i, 0].set_title(pic.split("/")[-1])
fig.tight_layout(); fig.savefig(out)
