import sys, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
prefix, out = sys.argv[1], sys.argv[2]
box = [float(v) for v in sys.argv[3:7]]
nodes = pd.read_parquet(prefix + "_nodes.parquet"); seg = pd.read_parquet(prefix + "_segments.parquet")
x, y, z = nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["depth"].to_numpy()
a, b, bed, role, kind, rad = (seg[k].to_numpy() for k in ("a", "b", "bed", "role", "kind", "radius"))
m = (x[a] > box[0]) & (x[a] < box[1]) & (y[a] > box[2]) & (y[a] < box[3])
fig, ax = plt.subplots(1, 1, figsize=(11, 11))
def add(mask, colour, lw):
    mm = m & mask
    ax.add_collection(LineCollection(np.stack([np.column_stack([x[a[mm]], y[a[mm]]]), np.column_stack([x[b[mm]], y[b[mm]]])], axis=1), colors=colour, linewidths=lw))
add((bed == 1) & (role != 0), "k", 0.8)
add((bed == 0), "0.7", 0.6)
add((role == 0) & (kind == 1), "r", np.clip(2e3 * rad[m & (role == 0) & (kind == 1)] / 6.0, 0.8, 8))
add((role == 0) & (kind == 2), "b", np.clip(2e3 * rad[m & (role == 0) & (kind == 2)] / 6.0, 0.8, 8))
ax.set_xlim(box[0], box[1]); ax.set_ylim(box[2], box[3]); ax.set_aspect("equal")
ax.set_title("superficial bed (black), nerve fibre bed (grey), drawn arteries (red) and veins (blue), widths by lumen")
fig.tight_layout(); fig.savefig(out, dpi=60)
mm = m & (role == 0)
print("drawn lumens in the box um:", np.round(np.percentile(2e3 * rad[mm], [5, 50, 95, 100]), 1))
