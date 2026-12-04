"""A sheet of the trees of one eye near the macula, one panel per variant: every row of the node table within
a field of SIDE mm at the fovea, arteries red and veins blue, line width in proportion to the lumen (true to
scale at the size of the sheet), rows under 15 um pale. Circles of 0.6 and 1.2 mm radius in grey.

    py.sh code/draw.py SEED OUT.png VARIANT [VARIANT ...] [--side 3.2]

The eyes are grown here with the copy of the engine (not kept). A drawing of the node table, not a picture of
an instrument.
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection

from vivarium_eye_vessels.retina import network, plexus

HERE = Path(__file__).resolve().parent.parent
seed, out = int(sys.argv[1]), sys.argv[2]
side = float(sys.argv[sys.argv.index("--side") + 1]) if "--side" in sys.argv else 3.2
names = [a for a in sys.argv[3:] if not a.startswith("--") and a != str(side)]
px_per_mm = 300.0
fig, axes = plt.subplots(1, len(names), figsize=(side * px_per_mm / 100 * len(names), side * px_per_mm / 100 + 0.3), dpi=100)
for ax, name in zip(np.atleast_1d(axes), names):
    variant = json.loads((HERE / "variants" / f"{name}.json").read_text())
    state = plexus.run(seed, variant.get("plexus") or None)
    nodes = network.vessel_network(state, seed, variant.get("geometry") or None)
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    par = nodes["parent"].to_numpy().astype(int)
    lum = 2000.0 * nodes["radius"].to_numpy(float)
    vt = nodes["vtype"].to_numpy().astype(int)
    idx = np.nonzero((par >= 0) & (np.abs(x) < side / 2 + 0.2) & (np.abs(y) < side / 2 + 0.2))[0]
    for kind, strong, pale in ((2, "#1f3fbf", "#9fb0e8"), (1, "#c81e1e", "#eda3a3")):
        for thin in (True, False):
            sel = idx[(vt[idx] == kind) & ((lum[idx] < 15.0) == thin)]
            segs = np.stack([np.c_[x[par[sel]], y[par[sel]]], np.c_[x[sel], y[sel]]], axis=1)
            widths = lum[sel] / 1000.0 * px_per_mm * 72.0 / 100.0
            ax.add_collection(LineCollection(segs, linewidths=np.maximum(widths, 0.5), colors=pale if thin else strong, capstyle="round"))
    for r in (0.6, 1.2):
        ax.add_patch(plt.Circle((0, 0), r, fill=False, color="0.6", lw=0.6, ls=":"))
    ax.set_xlim(-side / 2, side / 2)
    ax.set_ylim(-side / 2, side / 2)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(f"{name}, eye {seed}", fontsize=9)
fig.tight_layout()
fig.savefig(out)
print(out)
