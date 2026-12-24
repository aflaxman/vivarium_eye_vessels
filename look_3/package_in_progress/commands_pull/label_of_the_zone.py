"""label_of_the_zone.py BUILD ...: what lies inside the label of the avascular zone of a build besides the free place that holds the fovea."""
import pickle
import sys

import numpy as np
from scipy import ndimage

for name in sys.argv[1:]:
    with open(f"/dev/shm/pull_g/builds/{name}.pkl", "rb") as file:
        build = pickle.load(file)
    nodes, segments, meta, _ = build.result
    label = np.array(meta["avascular_zone"]["outline_mm"])
    at = nodes[["x", "y"]].to_numpy()
    a, b, role, bed = (segments[k].to_numpy() for k in ("a", "b", "role", "bed"))
    size = 1 + int(np.abs(label).max() / 1e-3 + 20)
    first, last = at[a], at[b]
    near = (np.maximum(np.abs(first), np.abs(last)) < size * 1e-3).all(axis=1) & (first != last).any(axis=1)

    def picture(p, along):
        steps = p[:, None] + np.linspace(0.0, 1.0, 81)[:, None] * along[:, None]
        column, row = (np.floor(steps / 1e-3).astype(int) + size).reshape(-1, 2).T
        seen = np.zeros((2 * size, 2 * size), dtype=bool)
        seen[row, column] = True
        return seen

    vessels = picture(first[near], (last - first)[near])
    line = picture(label, np.roll(label, -1, axis=0) - label)
    parts, count = ndimage.label(~vessels)
    free, inside = parts == parts[size, size], ndimage.binary_fill_holes(line)
    besides = inside & ~free
    away = ndimage.distance_transform_edt(~line)
    print(f"{name}: label {len(label)} points, inside {inside.sum()} um2, besides {besides.sum()}, of it no vessel {(besides & ~vessels).sum()} ({(besides & ~vessels).sum() / inside.sum():.2e}); farthest from the line {away[besides].max():.1f} um")
    pockets, n = ndimage.label(besides & ~vessels)
    for k in range(1, n + 1):
        row, column = np.nonzero(pockets == k)
        if len(row) < 40:
            continue
        x0, y0 = (column.mean() - size) * 1e-3, (row.mean() - size) * 1e-3
        print(f"  pocket {k}: {len(row)} um2 about ({x0:.4f}, {y0:.4f}), {np.ptp(column) + 1} by {np.ptp(row) + 1} um")
        middle = 0.5 * (first + last)
        # the pieces that touch the pocket
        around = ndimage.binary_dilation(pockets == k, iterations=2)
        steps = first[:, None] + np.linspace(0.0, 1.0, 21)[:, None] * (last - first)[:, None]
        ij = np.floor(steps / 1e-3).astype(int) + size
        ok = near.copy()
        touch = np.zeros(len(a), bool)
        idx = np.flatnonzero(ok)
        touch[idx] = around[ij[idx, :, 1], ij[idx, :, 0]].any(axis=1)
        for strand in np.unique(segments["strand"].to_numpy()[touch]):
            own = np.flatnonzero(touch & (segments["strand"].to_numpy() == strand))
            on_label = [(np.hypot(*(label[:, None] - at[np.r_[a[own], b[own]]]).T).min(axis=1) < 1e-9).sum()]
            print(f"      strand {strand}: {len(own)} pieces, roles {np.unique(role[own]).tolist()}, beds {np.unique(bed[own]).tolist()}, from ({at[a[own]].min(axis=0).round(4).tolist()}) to ({at[b[own]].max(axis=0).round(4).tolist()}); ends of its pieces on the label {on_label[0]} of {2 * len(own)}")
