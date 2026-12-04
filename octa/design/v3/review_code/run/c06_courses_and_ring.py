"""Checks C6 and C7, one default build of a 3 mm field per eye, read from inside.
C6: on which vessels do the points between two nodes, the swing and the direction of a vessel act (3.2, step 13; 0.2, item 5)?
C7: which pieces carry the role of the ring (3.1, step 9h)?"""
import os
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

import grow

grow.CACHE = Path(os.environ["REVIEW"]) / "work" / "cache"
import assemble as A
import beds as B

for seed in [int(s) for s in sys.argv[1:]]:
    res = A.make(seed, (0.0, 0.0), 3.0, 0.4)
    out, geo = res["out"], res["geometry"]
    net, p = out["net"], out["params"]
    links = net.links
    a, b, bed, role = links["a"], links["b"], links["bed"], links["role"]
    pieces = np.bincount(geo["link"], minlength=len(a))
    flat = np.hypot(net.x[a] - net.x[b], net.y[a] - net.y[b])
    steep = np.abs(net.z[a] - net.z[b])
    x0, y0, x1, y1 = out["save_box"]
    mx, my = 0.5 * (net.x[a] + net.x[b]), 0.5 * (net.y[a] + net.y[b])
    saved = (mx >= x0) & (mx <= x1) & (my >= y0) & (my <= y1)
    names = B.ROLE_NAMES
    print(f"== eye {seed}: {len(a)} vessels between two nodes of the graph ({int(saved.sum())} with the middle in what is saved)")
    print("   C6. vessels of the grown beds (bed 1 to 3) that are written in more than one piece, in what is saved:")
    grown = np.isin(bed, (1, 2, 3)) & (role != B.TREE)
    for r in np.unique(role[grown]):
        for k in (1, 2, 3):
            sel = grown & (role == r) & (bed == k) & saved
            cut = sel & (pieces > 1)
            if cut.any():
                step_like = cut & (np.abs(flat - 0.010) < 1e-9)
                print(f"      bed {k} {names[r]:24s}: {int(cut.sum()):5d} of {int(sel.sum()):6d}; of them a step of 10 um that is steep: {int(step_like.sum())}; "
                      f"longer than 12.5 um in the plane: {int((cut & (flat > 0.0125)).sum())}; longest in the plane {1e3 * flat[cut].max():.1f} um")
    # what the swing does: the courses again with sinuous = 0, and again with the two ends of the grown vessels exchanged
    base_x, base_y = geo["x"].copy(), geo["y"].copy()
    out["params"] = dict(p, sinuous=0.0)
    g0 = A.courses(out)
    moved = np.hypot(g0["x"] - base_x, g0["y"] - base_y)
    piece_bed = bed[geo["link"]]
    node_bed = np.full(len(base_x), -1)
    node_bed[geo["a"]] = piece_bed
    node_bed[geo["b"]] = piece_bed  # (a point between two nodes belongs to one vessel)
    between = np.arange(len(base_x)) >= net.count
    print("   points between two nodes that the swing moves by more than 1 nm, by the bed label of their vessel (0 nerve fibre, 4 between beds):")
    for k in range(5):
        sel = between & (node_bed == k)
        print(f"      bed {k}: {int((sel & (moved > 1e-6)).sum()):6d} of {int(sel.sum()):6d} points; largest move {1e3 * moved[sel].max() if sel.any() else 0:.2f} um")
    out["params"] = p
    swap = grown & (pieces > 1)
    la, lb = links["a"].copy(), links["b"].copy()
    links["a"], links["b"] = np.where(swap, lb, la), np.where(swap, la, lb)
    g1 = A.courses(out)
    links["a"], links["b"] = la, lb
    # the same vessel has its points in the reverse order: compare as sets of places
    pts0 = np.column_stack([base_x[between], base_y[between]])
    pts1 = np.column_stack([g1["x"][between], g1["y"][between]])
    d, _ = cKDTree(pts1).query(pts0)
    sel = node_bed[between]
    print(f"   with the two ends of these {int(swap.sum())} vessels exchanged: points of beds 1 to 3 that have no point within 1 nm in the other course: "
          f"{int(((d > 1e-6) & np.isin(sel, (1, 2, 3))).sum())} of {int(np.isin(sel, (1, 2, 3)).sum())}; largest distance {1e3 * d[np.isin(sel, (1, 2, 3))].max():.2f} um")
    # C7. the chain of the ring as field.py lays it, and the vessels with the role of the ring
    ring = np.asarray(out["ring"])
    ang = np.arctan2(ring[:, 1], ring[:, 0])
    order = np.argsort(ang)
    la_, lr_ = ang[order], np.hypot(*ring[order].T)
    line = (np.r_[la_[-1] - 2 * np.pi, la_, la_[0] + 2 * np.pi], np.r_[lr_[-1], lr_, lr_[0]])
    step = 0.010
    chord = np.hypot(*(ring - np.roll(ring, 1, axis=0)).T).sum()
    n_ring = max(24, int(round(chord / step)))
    k_ring = np.arange(n_ring)
    ang_ring = -np.pi + 2 * np.pi * (k_ring + 0.5) / n_ring
    r_ring = np.interp(ang_ring, line[0], line[1]) + p["ring_offset"]
    chain_xy = np.column_stack([r_ring * np.cos(ang_ring), r_ring * np.sin(ang_ring)])
    d, _ = cKDTree(chain_xy).query(np.column_stack([net.x, net.y]))
    on_chain = d < 1e-12
    is_ring = role == B.RING
    chain_link = is_ring & on_chain[a] & on_chain[b]
    other = is_ring & ~chain_link
    outside = np.hypot(mx, my) - np.interp(np.arctan2(my, mx), line[0], line[1])
    # bins of 0.5 degrees without a sample of the chain (five samples per vessel of the chain)
    ts = np.array([0.0, 0.25, 0.5, 0.75, 1.0])
    ca, cb = a[chain_link], b[chain_link]
    sx = (net.x[ca][:, None] * (1 - ts) + net.x[cb][:, None] * ts).ravel()
    sy = (net.y[ca][:, None] * (1 - ts) + net.y[cb][:, None] * ts).ravel()
    which = np.floor((np.arctan2(sy, sx) + np.pi) / (2 * np.pi) * 720).astype(int) % 720
    empty = 720 - len(np.unique(which))
    print(f"   C7. the chain: {n_ring} nodes ({int(on_chain.sum())} found in the graph), {int(chain_link.sum())} vessels of the role of the ring between two of them; "
          f"bins of 0.5 degrees without a sample of the chain: {empty} of 720")
    print(f"       vessels with the role of the ring that are NOT of the chain: {int(other.sum())} ({int((other & saved).sum())} in what is saved)"
          + (f"; their middles lie {1e3 * outside[other].min():.1f} to {1e3 * outside[other].max():.1f} um outside the declared outline" if other.any() else ""))
    kept_mesh = (role == B.MESH) & (bed == 1)
    print(f"       capillaries of bed 1 whose middle lies inside the radius of the chain (less than 1.5 um outside the outline): {int((kept_mesh & (outside < 0.0015)).sum())}")
