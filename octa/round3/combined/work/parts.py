"""parts.py PREFIX [OUT.png]: the connected parts of the superficial bed's own vessels in the field proper (my own look; the judge's number is in wiring)"""
import sys, json
import numpy as np, pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
pre = sys.argv[1]
n = pd.read_parquet(pre + "_nodes.parquet"); s = pd.read_parquet(pre + "_segments.parquet"); meta = json.load(open(pre + ".json"))
half = meta["field"]["side"] / 2
x, y = n["x"].to_numpy(), n["y"].to_numpy()
a, b = s["a"].to_numpy(), s["b"].to_numpy()
mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
roles = meta["roles"]; tree = roles.index("drawn vessel") if "drawn vessel" in roles else 0
own = (s["bed"].to_numpy() == 1) & (s["role"].to_numpy() != tree) & (np.abs(mx) <= half) & (np.abs(my) <= half)
L = np.hypot(x[a] - x[b], y[a] - y[b])
ia, ib = a[own], b[own]
_, lab = connected_components(coo_matrix((np.ones(len(ia)), (ia, ib)), shape=(len(n), len(n))), directed=False)
part = lab[ia]
size = np.bincount(part, L[own])
order = np.argsort(-size)
print("roles", roles[:3], "superficial own length mm", round(L[own].sum(), 1), "largest share", round(size[order[0]] / L[own].sum(), 3))
for k in order[1:9]:
    m = part == k
    print(f"   part of {size[k]:.2f} mm ({size[k] / L[own].sum():.3f}) about ({mx[own][m].mean():.2f}, {my[own][m].mean():.2f}) x {mx[own][m].min():.2f}..{mx[own][m].max():.2f} y {my[own][m].min():.2f}..{my[own][m].max():.2f}")
if len(sys.argv) > 2:
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    fig, ax = plt.subplots(figsize=(9, 9))
    rank = np.empty(len(size), int); rank[order] = np.arange(len(size))
    cols = np.array(["0.75", "tab:red", "tab:blue", "tab:green", "tab:orange", "tab:purple", "tab:brown", "tab:pink", "tab:olive"] + ["k"] * 400)[np.minimum(rank[part], 400)]
    ax.add_collection(LineCollection(np.stack([np.column_stack([x[ia], y[ia]]), np.column_stack([x[ib], y[ib]])], axis=1), colors=cols, linewidths=0.6))
    dr = (s["role"].to_numpy() == tree)
    kind = s["kind"].to_numpy()
    for kd, col in ((1, "darkred"), (2, "navy")):
        m = dr & (kind == kd)
        ax.add_collection(LineCollection(np.stack([np.column_stack([x[a[m]], y[a[m]]]), np.column_stack([x[b[m]], y[b[m]]])], axis=1), colors=col, linewidths=np.clip(2e3 * s["radius"].to_numpy()[m] / 8, 0.4, 5), alpha=0.6))
    ax.set_xlim(-half, half); ax.set_ylim(-half, half); ax.set_aspect("equal"); ax.set_title("superficial bed: largest part grey, others coloured; arteries dark red, veins navy")
    fig.tight_layout(); fig.savefig(sys.argv[2], dpi=75)
