"""A written network against the node table of its eye: every piece of role "drawn vessel" lies on a row of the node
table of 0.485 mm2 of flow and more (a lumen of 23.5 um and more in an eye of average calibre) and has its radius; and
every such row that lies in what is saved is covered by pieces over its whole length.

    python check_network.py PREFIX [PREFIX ...]
"""
import json, os, pickle, sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

EYES = Path(os.environ["BRANCHES_EYES"])
for prefix in sys.argv[1:]:
    meta = json.loads(Path(f"{prefix}.json").read_text())
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet"); seg = pd.read_parquet(f"{prefix}_segments.parquet")
    seed = meta["seed"]
    state, table = pickle.load(open(EYES / f"eye{seed}.pkl", "rb"))
    x, y, par, rad, flow = (table[c].to_numpy() for c in ("x", "y", "parent", "radius", "flow"))
    par = par.astype(int)
    rows = np.flatnonzero((par >= 0) & (flow >= 0.485))
    a = np.column_stack([x[par[rows]], y[par[rows]]]); b = np.column_stack([x[rows], y[rows]])
    length = np.hypot(*(b - a).T)
    n = np.maximum(1, np.ceil(length / 0.002).astype(int)); rep = np.repeat(np.arange(len(rows)), n)
    i = np.arange(len(rep)) - (np.cumsum(n) - n)[rep]
    pts = a[rep] + ((i + 0.5) / n[rep])[:, None] * (b - a)[rep]
    tree = cKDTree(pts)
    roles = meta["roles"]
    r0 = seg["role"].to_numpy() == roles.index("drawn vessel")
    rb = seg["role"].to_numpy() == roles.index("branch arteriole or venule")
    xy = nodes[["x", "y"]].to_numpy()
    pa, pb = xy[seg["a"].to_numpy()[r0]], xy[seg["b"].to_numpy()[r0]]
    mid = 0.5 * (pa + pb)
    d, j = tree.query(mid)
    row = rep[j]
    def off(p, k):  # distance of points from the straight line of row k, and their place along it
        dd = b[k] - a[k]
        t = ((p - a[k]) * dd).sum(1) / (dd * dd).sum(1)
        return np.hypot(*(a[k] + t[:, None] * dd - p).T), t
    da, ta = off(pa, row); db, tb = off(pb, row)
    same_radius = seg["radius"].to_numpy()[r0] == rad[rows][row]
    # coverage of the kept rows that lie wholly inside what is saved
    c, side, margin = meta["field"]["centre"], meta["field"]["side"], meta["field"]["margin"]
    half = side / 2 + margin - 0.02
    inside = (np.abs(a - c) < half).all(1) & (np.abs(b - c) < half).all(1)
    covered = np.bincount(row, np.hypot(*(pb - pa).T), len(rows))
    cs = seg["kind"].to_numpy()
    out = {
        "network": str(prefix), "eye": seed,
        "pieces of role 'drawn vessel'": int(r0.sum()), "pieces of role 'branch arteriole or venule'": int(rb.sum()),
        "largest distance of an end of a drawn piece from the row of the node table it lies on (mm)": float(max(da.max(), db.max())),
        "drawn pieces whose ends lie outside the two nodes of that row by more than 1e-9": int(((np.minimum(ta, tb) < -1e-9) | (np.maximum(ta, tb) > 1 + 1e-9)).sum()),
        "drawn pieces with another radius than that row": int((~same_radius).sum()),
        "thinnest drawn piece (um, lumen of the eye)": float(2000 * seg["radius"].to_numpy()[r0].min()),
        "rows of 0.485 mm2 and more wholly inside what is saved": int(inside.sum()),
        "of them not covered over their whole length (to 1e-9 mm)": int((np.abs(covered[inside] - length[inside]) > 1e-9).sum()),
        "branch pieces: lumen of the eye, thinnest and widest (um)": [float(2000 * seg["radius"].to_numpy()[rb].min()), float(2000 * seg["radius"].to_numpy()[rb].max())],
        "branch pieces of kind 1 / 2": [int((rb & (cs == 1)).sum()), int((rb & (cs == 2)).sum())],
    }
    print(json.dumps(out, indent=1))
