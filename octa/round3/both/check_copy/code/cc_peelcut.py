"""check_copy: is the cut to what is saved made AFTER the last peel (as the text says)? In a saved network: the nodes that are not drawn and carry
exactly one piece, and how far they lie from the cut of the save box. If the peel came after the cut there would be none."""
import json, sys
import numpy as np
import pandas as pd

prefix = sys.argv[1]
meta = json.load(open(prefix + ".json"))
cx, cy = meta["field"]["centre"]; h = meta["field"]["side"] / 2 + meta["field"]["margin"]
n = pd.read_parquet(prefix + "_nodes.parquet"); s = pd.read_parquet(prefix + "_segments.parquet")
x, y = n["x"].to_numpy(), n["y"].to_numpy(); a, b, role = s["a"].to_numpy(), s["b"].to_numpy(), s["role"].to_numpy()
drawn = np.zeros(len(n), bool); drawn[a[role == 0]] = True; drawn[b[role == 0]] = True
deg = np.bincount(np.r_[a, b], minlength=len(n))
blind = (deg == 1) & ~drawn
dist = np.minimum.reduce([x - (cx - h), (cx + h) - x, y - (cy - h), (cy + h) - y])
# the piece of every blind node: would its other end's neighbour have had its middle outside the save box? (the length of the piece bounds it)
print(json.dumps(dict(prefix=prefix.rsplit("/", 1)[-1], nodes_not_drawn_with_one_piece=int(blind.sum()), farthest_of_them_from_the_cut_mm=round(float(dist[blind].max()), 4) if blind.any() else None,
                      within_0p02_mm_of_the_cut=int((blind & (dist < 0.02)).sum()), within_0p06=int((blind & (dist < 0.06)).sum()),
                      unused_nodes=int((deg == 0).sum()))))
