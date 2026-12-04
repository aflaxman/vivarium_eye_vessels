"""baretips.py PREFIX [...]: tips of drawn vessels with nothing at the tip, in the field proper and in what is saved (my own look; the judge's count is in wiring)"""
import sys, json
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
for pre in sys.argv[1:]:
    n = pd.read_parquet(pre + "_nodes.parquet"); s = pd.read_parquet(pre + "_segments.parquet"); meta = json.load(open(pre + ".json"))
    half = meta["field"]["side"] / 2; cx, cy = meta["field"]["centre"]
    x, y = n["x"].to_numpy(), n["y"].to_numpy()
    a, b, role, kind, rad, bed = (s[k].to_numpy() for k in ("a", "b", "role", "kind", "radius", "bed"))
    tree = role == 0
    deg_tree = np.bincount(np.r_[a[tree], b[tree]], minlength=len(n)); deg_other = np.bincount(np.r_[a[~tree], b[~tree]], minlength=len(n))
    tips = np.flatnonzero((deg_tree == 1) & (deg_other == 0))
    inside = (np.abs(x[tips] - cx) <= half) & (np.abs(y[tips] - cy) <= half)
    saved_edge = half + meta["field"]["margin"]
    not_cut = (np.abs(x[tips] - cx) <= saved_edge - 0.02) & (np.abs(y[tips] - cy) <= saved_edge - 0.02)
    disc = np.array(meta["anat"]["disc"]); dr = meta["anat"]["disc_radius"]
    other_nodes = np.flatnonzero(deg_other > 0)
    kd = cKDTree(np.column_stack([x[other_nodes], y[other_nodes]]))
    art = tree & (kind == 1) & (rad >= 0.010)
    ka = cKDTree(np.column_stack([np.r_[x[a[art]], x[b[art]]], np.r_[y[a[art]], y[b[art]]]])) if art.any() else None
    print(pre.split("/")[-1], "bare tips: field proper", int(inside.sum()), "| saved, not at the cut", int(not_cut.sum()))
    seg_of = {int(t): i for i, t in zip(np.r_[np.flatnonzero(tree), np.flatnonzero(tree)], np.r_[a[tree], b[tree]])}
    for t in tips[not_cut][:14]:
        i = seg_of[int(t)]
        d_bed = kd.query([x[t], y[t]])[0]
        d_art = ka.query([x[t], y[t]])[0] if ka is not None else np.nan
        print(f"   ({x[t]:.3f}, {y[t]:.3f}) kind {kind[i]} lumen {2e3 * rad[i]:.1f} um, nearest vessel not drawn {1e3 * d_bed:.0f} um, nearest artery of 20 um or more {1e3 * d_art:.0f} um, from the disc centre {np.hypot(x[t] - disc[0], y[t] - disc[1]) / dr:.2f} radii, r {np.hypot(x[t], y[t]):.2f}")
