"""Fraction of the image covered by the lumens of the vessels above a radius cut, for the public
synthetic graphs of the OCTA-seg repository (union of capsules, rasterised at SIZE x SIZE pixels).

Usage: python3 -I kreitner_label_at_cut.py GRAPH_DIR N SIZE CUT_UM [CUT_UM ...]
"""
import csv
import os
import re
import sys

import numpy as np

NUM = re.compile(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?")
FIELD_MM = 3.0


def read_graph(path: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    starts, ends, radii = [], [], []
    with open(path, newline="") as handle:
        reader = csv.reader(handle)
        next(reader)
        for row in reader:
            starts.append([float(v) for v in NUM.findall(row[0])][:2])
            ends.append([float(v) for v in NUM.findall(row[1])][:2])
            radii.append(float(row[2]))
    return np.array(starts), np.array(ends), np.array(radii)


def raster(p0: np.ndarray, p1: np.ndarray, rad: np.ndarray, size: int) -> np.ndarray:
    """Boolean mask of pixels whose centre lies within the radius of a segment (unit square)."""
    mask = np.zeros((size, size), dtype=bool)
    for a, b, r in zip(p0 * size, p1 * size, rad * size):
        lo = np.floor(np.minimum(a, b) - r - 1).astype(int)
        hi = np.ceil(np.maximum(a, b) + r + 1).astype(int)
        x0, y0 = max(lo[0], 0), max(lo[1], 0)
        x1, y1 = min(hi[0], size), min(hi[1], size)
        if x0 >= x1 or y0 >= y1:
            continue
        xs = np.arange(x0, x1) + 0.5
        ys = np.arange(y0, y1) + 0.5
        gx, gy = np.meshgrid(xs, ys, indexing="ij")
        d = b - a
        den = float(d @ d)
        if den == 0:
            t = np.zeros_like(gx)
        else:
            t = np.clip(((gx - a[0]) * d[0] + (gy - a[1]) * d[1]) / den, 0.0, 1.0)
        dist2 = (gx - a[0] - t * d[0]) ** 2 + (gy - a[1] - t * d[1]) ** 2
        mask[x0:x1, y0:y1] |= dist2 <= r * r
    return mask


def main() -> None:
    graph_dir, n, size = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    cuts = [float(v) for v in sys.argv[4:]]
    names = sorted(x for x in os.listdir(graph_dir) if x.endswith(".csv"))[:n]
    out: dict[float, list[float]] = {c: [] for c in cuts}
    for name in names:
        p0, p1, rad = read_graph(os.path.join(graph_dir, name))
        r_um = rad * FIELD_MM * 1000.0
        for cut in cuts:
            keep = r_um > cut
            out[cut].append(raster(p0[keep], p1[keep], rad[keep], size).mean())
    for cut in cuts:
        v = np.array(out[cut])
        print(
            f"radius > {cut:5.2f} um, {size} px: fraction mean {v.mean():.4f} sd {v.std(ddof=1):.4f} "
            f"min {v.min():.4f} max {v.max():.4f} (n={len(v)})"
        )


if __name__ == "__main__":
    main()
