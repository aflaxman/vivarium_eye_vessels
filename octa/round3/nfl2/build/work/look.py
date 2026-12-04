"""A drawing of one part of a network, for looking: drawn vessels (grey, at their width), the superficial bed (pale), the bed
of the nerve fibre layer (black), its links to the superficial bed (blue), ties (red: arterial, dark red: venous).

    python look.py PREFIX OUT.png CX CY HALF [--no-bed1] [--title TEXT]"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

prefix, out, cx, cy, half = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
nodes, seg = pd.read_parquet(f"{prefix}_nodes.parquet"), pd.read_parquet(f"{prefix}_segments.parquet")
meta = json.loads(Path(f"{prefix}.json").read_text())
roles = meta["roles"]
x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
index = pd.Index(nodes.index)
a, b = index.get_indexer(seg["a"].to_numpy()), index.get_indexer(seg["b"].to_numpy())
mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
near = (np.abs(mx - cx) <= half * 1.05) & (np.abs(my - cy) <= half * 1.05)
role, bed, kind, radius = (seg[c].to_numpy() for c in ("role", "bed", "kind", "radius"))
tree = role == 0
link_role = roles.index("capillary between the nerve fibre bed and the superficial bed") if "capillary between the nerve fibre bed and the superficial bed" in roles else -1
fig, ax = plt.subplots(figsize=(11, 11), dpi=110)
scale = 11 * 110 / (2 * half) / 110 * 72  # points per mm


def draw(mask, colour, width=None, alpha=1.0, z=1):
    k = np.flatnonzero(mask & near)
    if len(k) == 0:
        return
    lines = np.stack([np.column_stack([x[a[k]], y[a[k]]]), np.column_stack([x[b[k]], y[b[k]]])], axis=1)
    widths = (2 * radius[k] * scale) if width is None else width
    ax.add_collection(LineCollection(lines, colors=colour, linewidths=widths, alpha=alpha, zorder=z, capstyle="round"))


draw(tree & (kind == 1), "#e8b0b0", z=1)
draw(tree & (kind == 2), "#b0b8e8", z=1)
if "--no-bed1" not in sys.argv:
    draw(~tree & (bed == 1), "#9ad0a0", z=2)
draw(~tree & (bed == 0), "black", z=4)
draw(~tree & (role == link_role), "#2060ff", z=3, alpha=0.8)
tie = ~tree & (bed == 4) & (role != link_role) & np.isin(kind, (1, 2))
t = meta.get("traits", {})
ax.set_xlim(cx - half, cx + half); ax.set_ylim(cy - half, cy + half); ax.set_aspect("equal")
# ties of the bed: vessels between beds (label 4) of artery or vein kind that touch a node of the bed
bed_node = np.zeros(len(x), bool); k0 = ~tree & (bed == 0); bed_node[a[k0]] = True; bed_node[b[k0]] = True
draw(tie & (kind == 1), "#ff2020", z=5, alpha=0.9)
draw(tie & (kind == 2), "#801010", z=5, alpha=0.9)
if "disc" in t and "disc_radius" in t:
    for share, style in ((0.55, ":"), (1.0, "--")):
        ax.add_patch(plt.Circle((t["disc"][0], t["disc"][1]), share * t["disc_radius"], fill=False, ls=style, lw=0.8, color="orange", zorder=6))
title = sys.argv[sys.argv.index("--title") + 1] if "--title" in sys.argv else Path(prefix).name
ax.set_title(f"{title}  ({2 * half:g} mm wide; simulated network, no real scan)", fontsize=10)
fig.tight_layout(); fig.savefig(out); print("wrote", out)
