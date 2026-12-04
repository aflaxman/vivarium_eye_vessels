import numpy as np, grow
state, nodes = grow.grown(6001)
print(nodes.columns.tolist(), len(nodes), type(nodes.index), nodes.attrs.keys() if hasattr(nodes, "attrs") else None)
par = nodes["parent"].to_numpy(); r = nodes["radius"].to_numpy(); n = len(nodes)
x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
seg = np.where(par >= 0, np.hypot(x - x[np.maximum(par, 0)], y - y[np.maximum(par, 0)]), 0.0)
print("diameter um: min", 2e3 * np.nanmin(r), "quantiles", np.round(2e3 * np.nanquantile(r, [0.01, 0.1, 0.25, 0.5, 0.75]), 2), "nan radius", int(np.isnan(r).sum()))
for d in (9.0, 10.0, 12.0, 15.0):
    alive = np.ones(n, bool)
    while True:
        kids = np.bincount(par[alive & (par >= 0)], minlength=n)
        leaf = alive & (kids == 0) & (par >= 0) & (2e3 * r < d)
        if not leaf.any(): break
        alive &= ~leaf
    near = (np.hypot(x, y) < 2.2)
    print("least", d, "um: nodes taken", int((~alive).sum()), "of", n, "| mm taken", round(float(seg[~alive].sum()), 1), "of", round(float(seg.sum()), 1), "| within 2.2 mm of the fovea: mm taken", round(float(seg[~alive & near].sum()), 1), "of", round(float(seg[near].sum()), 1))
