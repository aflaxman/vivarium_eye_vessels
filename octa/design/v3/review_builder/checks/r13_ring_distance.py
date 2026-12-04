"""Test 44: "every node of it lies within 4 um of the declared outline". Two readings of the distance: along the
direction from the fovea (the text's own "x mm outside an edge", 2.4, item 3) and the shortest distance to the polygon.
The nodes of the pieces with the role of the ring in the delivered networks; in eyes 6006 and 6007 only those of the
largest part (the chain)."""
import json

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

NET = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/networks"


def to_polygon(px, py, polygon):
    """Shortest distance of points to a closed polygon whose corners stand in the order of their direction."""
    a, b = polygon, np.roll(polygon, -1, axis=0)
    ab = b - a
    t = ((px[:, None] - a[None, :, 0]) * ab[None, :, 0] + (py[:, None] - a[None, :, 1]) * ab[None, :, 1]) / (ab**2).sum(axis=1)[None, :]
    t = np.clip(t, 0.0, 1.0)
    return np.hypot(px[:, None] - (a[None, :, 0] + t * ab[None, :, 0]), py[:, None] - (a[None, :, 1] + t * ab[None, :, 1])).min(axis=1)


for seed in range(6001, 6009):
    prefix = f"{NET}/eye{seed}_3mm_fovea"
    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    seg = pd.read_parquet(prefix + "_segments.parquet", columns=["a", "b", "role"])
    meta = json.load(open(prefix + ".json"))
    a, b, role = seg["a"].to_numpy(), seg["b"].to_numpy(), seg["role"].to_numpy()
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    outline = np.array(meta["avascular_zone_outline_mm"])
    angle = np.arctan2(outline[:, 1], outline[:, 0])
    order = np.argsort(angle)
    outline, angle = outline[order], angle[order]
    ring = role == 4
    count, label = connected_components(coo_matrix((np.ones(ring.sum()), (a[ring], b[ring])), shape=(len(nodes), len(nodes))), directed=False)
    on_ring = np.unique(np.r_[a[ring], b[ring]])
    largest = np.bincount(label[on_ring]).argmax()
    chain = on_ring[label[on_ring] == largest]
    radial = 1e3 * (np.hypot(x[chain], y[chain]) - np.interp(np.arctan2(y[chain], x[chain]), angle, np.hypot(*outline.T), period=2 * np.pi))
    shortest = 1e3 * to_polygon(x[chain], y[chain], outline)
    print(f"eye {seed}: nodes of the chain {len(chain)}; outside the outline along the direction from the fovea, um: largest {radial.max():.2f} "
          f"(above 4 um: {int((radial > 4).sum())}); shortest distance to the polygon, um: largest {shortest.max():.2f} (above 4 um: {int((shortest > 4).sum())})")
