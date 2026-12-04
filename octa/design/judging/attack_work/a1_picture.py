import pickle, sys, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
seed = int(sys.argv[1]); D = sys.argv[2]
m = pickle.load(open(f"a1_{seed}_text.pkl", "rb"))
fig, axes = plt.subplots(1, 3, figsize=(21, 7.2), dpi=110)
half = 0.75
def draw(ax, mesh, title, colour="k"):
    v, e = mesh["vertex"], mesh["edges"]
    seg = np.stack([v[e[:, 0]], v[e[:, 1]]], axis=1)
    ax.add_collection(LineCollection(seg[~mesh["ring"]], colors=colour, linewidths=0.9))
    ax.add_collection(LineCollection(seg[mesh["ring"]], colors="tab:red", linewidths=1.6))
    ax.set_xlim(-half, half); ax.set_ylim(-half, half); ax.set_aspect("equal"); ax.set_title(title, fontsize=11)
draw(axes[0], m[1], f"Specification as written, bed 1 (superficial), eye {seed}\nring in red; straight edges before courses; 1.5 x 1.5 mm")
draw(axes[1], m[2], "Specification as written, bed 2 (intermediate)\ninner edge where the inner retina is t_crit + 20 um")
# units' own network of the same eye (engineering judge's build), bed 1 capillaries
try:
    pre = f"{D}/judging/engineering/units/networks/{seed}_fovea3"
    nodes = pd.read_parquet(pre + "_nodes.parquet"); segs = pd.read_parquet(pre + "_segments.parquet")
    s = segs[(segs["bed"] == 1) & (segs["radius"] < 0.005)]
    a = nodes.loc[s["a"], ["x", "y"]].to_numpy(); b = nodes.loc[s["b"], ["x", "y"]].to_numpy()
    axes[2].add_collection(LineCollection(np.stack([a, b], axis=1), colors="k", linewidths=0.9))
    axes[2].set_title(f"units' prototype, same eye, bed 1 (what B2 = 0.85 was measured on)", fontsize=11)
except Exception as err:
    axes[2].set_title(f"units network not read: {err}")
axes[2].set_xlim(-half, half); axes[2].set_ylim(-half, half); axes[2].set_aspect("equal")
fig.tight_layout(); fig.savefig(f"a1_{seed}_fovea.png")
