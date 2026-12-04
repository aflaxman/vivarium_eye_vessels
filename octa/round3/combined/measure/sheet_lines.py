"""Each bed of a network as lines beside two of Giarratano's tracings (regions 1 and 2 of the development part).

    python sheet_lines.py PREFIX OUT.png

Top row: tracing of region 1 (it holds the zone), the superficial slab of the network at the fovea drawn like a tracing
(measure/ringdir.draw: 9.9 um per pixel, strokes of 16 um), the same 1 mm temporal. Second row: tracing of region 2, and
the intermediate and the deep bed alone as lines (0.9 mm about (1.0, 0.3)). Third row: the three beds at 3 mm.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ringdir as RD

prefix, out = sys.argv[1], sys.argv[2]
nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
seg = pd.read_parquet(f"{prefix}_segments.parquet")
x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
a, b, bed, role, rad = (seg[k].to_numpy() for k in ("a", "b", "bed", "role", "radius"))


def lines(ax, mask, box, colour="k", lw=0.5):
    m = mask & (np.abs(x[a] - (box[0] + box[1]) / 2) < (box[1] - box[0]) / 2 + 0.05) & (np.abs(y[a] - (box[2] + box[3]) / 2) < (box[3] - box[2]) / 2 + 0.05)
    pts = np.stack([np.column_stack([x[a[m]], y[a[m]]]), np.column_stack([x[b[m]], y[b[m]]])], axis=1)
    ax.add_collection(LineCollection(pts, colors=colour, linewidths=np.clip(2e3 * rad[m] / 6.5, 0.5, 6) * lw))
    ax.set_xlim(box[0], box[1]); ax.set_ylim(box[2], box[3]); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])


fig, axes = plt.subplots(3, 3, figsize=(15, 15))
for ax, number in ((axes[0, 0], 1), (axes[1, 0], 2)):  # regions of the development part, named
    ax.imshow(np.array(Image.open(RD.DATA / f"{number}.png")) > 0, cmap="gray_r"); ax.set_title(f"Giarratano tracing, region {number} (0.9 mm)"); ax.set_xticks([]); ax.set_yticks([])
full = RD.draw(prefix)
n = full.shape[0]; c = n // 2; h = 45
axes[0, 1].imshow(full[c - h : c + h + 1, c - h : c + h + 1], cmap="gray_r"); axes[0, 1].set_title("network, superficial slab drawn like a tracing, fovea")
off = int(round(0.85e3 / RD.UM))
axes[0, 2].imshow(full[c - h : c + h + 1, c - off - h : c - off + h + 1], cmap="gray_r"); axes[0, 2].set_title("the same, 0.85 mm temporal")
for ax in (axes[0, 1], axes[0, 2]): ax.set_xticks([]); ax.set_yticks([])
box = (0.55, 1.45, -0.15, 0.75)
lines(axes[1, 1], (bed == 2), box, lw=1.2); axes[1, 1].set_title("intermediate bed alone (two planes), 0.9 mm")
lines(axes[1, 2], (bed == 3), box, lw=1.2); axes[1, 2].set_title("deep bed alone, 0.9 mm")
big = (-1.5, 1.5, -1.5, 1.5)
lines(axes[2, 0], np.isin(bed, (0, 1)), big, lw=0.35); axes[2, 0].set_title("superficial slab (beds 0, 1, drawn vessels), 3 mm")
lines(axes[2, 1], (bed == 2), big, lw=0.35); axes[2, 1].set_title("intermediate bed, 3 mm")
lines(axes[2, 2], (bed == 3), big, lw=0.35); axes[2, 2].set_title("deep bed, 3 mm")
fig.tight_layout(); fig.savefig(out, dpi=70); print("wrote", out)
