"""Draw a network's bed of the nerve fibre layer en face: drawn vessels (grey, by lumen), the superficial bed (faint), the
bed (black), links (red). usage: plot_bed.py PREFIX OUT.png [x0 x1 y0 y1] [--no-svp]"""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import interchange as ix

prefix, out = sys.argv[1], sys.argv[2]
nodes, seg, meta = ix.load(prefix)
args = [a for a in sys.argv[3:] if not a.startswith("--")]
(cx, cy), side, margin = meta["field"]["centre"], meta["field"]["side"], meta["field"].get("margin", 0.0)
win = [float(a) for a in args[:4]] if len(args) >= 4 else [cx - side / 2 - margin, cx + side / 2 + margin, cy - side / 2 - margin, cy + side / 2 + margin]
x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
inwin = (mx >= win[0]) & (mx <= win[1]) & (my >= win[2]) & (my <= win[3])
role, bed, rad, kind = seg["role"].to_numpy(), seg["bed"].to_numpy(), seg["radius"].to_numpy(), seg["kind"].to_numpy()
span = max(win[1] - win[0], win[3] - win[2])
fig, ax = plt.subplots(figsize=(14, 14 * (win[3] - win[2]) / (win[1] - win[0])), dpi=110)
ppmm = 14 * 110 / (win[1] - win[0]) / 110 * 72  # points per mm

def lines(mask, color, lw, alpha=1.0, z=1):
    k = np.flatnonzero(mask & inwin)
    if len(k) == 0:
        return
    segs = np.stack([np.column_stack([x[a[k]], y[a[k]]]), np.column_stack([x[b[k]], y[b[k]]])], axis=1)
    ax.add_collection(LineCollection(segs, colors=color, linewidths=lw if np.isscalar(lw) else lw[k], alpha=alpha, zorder=z))

if "--no-svp" not in sys.argv:
    lines((bed == 1) & (role != 0), "#9ecae1", 0.5, 0.9, 1)
drawn = role == 0
lines(drawn & (kind == 1), "#e6550d", np.maximum(2 * rad * ppmm, 0.4), 0.55, 2)
lines(drawn & (kind == 2), "#3182bd", np.maximum(2 * rad * ppmm, 0.4), 0.55, 2)
lines((bed == 0) & ~drawn, "black", 0.8, 1.0, 4)
names = meta.get("roles", [])
link_roles = [i for i, n in enumerate(names) if "nerve fibre bed and the superficial" in n]
if link_roles:
    lines(np.isin(role, link_roles), "#d62728", 0.6, 0.9, 3)
lines((bed == 4) & np.isin(role, (1, 2)), "#2ca02c", 1.2, 0.9, 5)
ax.set_xlim(win[0], win[1]); ax.set_ylim(win[2], win[3]); ax.set_aspect("equal")
ax.set_title(f"{prefix.split('/')[-1]}: bed of the nerve fibre layer (black), its links (red), ties (green), superficial bed (pale blue), drawn arteries (orange) and veins (blue)", fontsize=9)
fig.tight_layout(); fig.savefig(out); print("wrote", out)
