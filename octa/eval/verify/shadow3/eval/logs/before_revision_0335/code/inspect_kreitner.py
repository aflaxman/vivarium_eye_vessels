"""How the graphs of the earlier simulator map onto its images and labels. Run with python -I.

Rasterises a few graphs with own code and compares with the shipped 1216 x 1216 label under the
eight orientations, then reports what different native-resolution label rules give.
"""
from __future__ import annotations

import csv
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from skimage.morphology import skeletonize

K = Path(
    "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa"
    "/data/kreitner_synthetic/raw/OCTA-seg/datasets"
)


def read_graph(path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    a, b, r = [], [], []
    with open(path, newline="") as fh:
        rd = csv.reader(fh)
        header = next(rd)
        assert header == ["node1", "node2", "radius"], header
        for row in rd:
            a.append([float(v) for v in row[0].strip("[]").split()])
            b.append([float(v) for v in row[1].strip("[]").split()])
            r.append(float(row[2]))
    return np.array(a), np.array(b), np.array(r)


def raster(a: np.ndarray, b: np.ndarray, r: np.ndarray, size: int, min_radius: float = 0.0, swap: bool = False) -> np.ndarray:
    im = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(im)
    keep = r > min_radius
    for p, q, rad in zip(a[keep], b[keep], r[keep]):
        if swap:
            x0, y0, x1, y1 = p[1] * size, p[0] * size, q[1] * size, q[0] * size
        else:
            x0, y0, x1, y1 = p[0] * size, p[1] * size, q[0] * size, q[1] * size
        w = max(1, int(round(2 * rad * size)))
        d.line([(x0, y0), (x1, y1)], fill=255, width=w)
        if w > 2:
            rr = rad * size
            d.ellipse([x0 - rr, y0 - rr, x0 + rr, y0 + rr], fill=255)
            d.ellipse([x1 - rr, y1 - rr, x1 + rr, y1 + rr], fill=255)
    return np.asarray(im) > 0


def dice(u: np.ndarray, v: np.ndarray) -> float:
    return 2.0 * (u & v).sum() / (u.sum() + v.sum())


ids = sorted(p.stem for p in (K / "labels").iterdir())
gid = ids[0]
t = time.time()
a, b, r = read_graph(K / "vessel_graphs" / f"{gid}.csv")
print("edges", len(r), "read in %.2f s" % (time.time() - t), "coordinate ranges",
      a.min(axis=0).round(3), a.max(axis=0).round(3), "radius min/median/max (um)", (r.min() * 3000).round(2),
      (np.median(r) * 3000).round(2), (r.max() * 3000).round(2))
lab = np.asarray(Image.open(K / "labels" / f"{gid}.png")).astype(bool)
t = time.time()
for swap in (False, True):
    m = raster(a, b, r, 1216, swap=swap)
    for name, f in (("id", lambda z: z), ("flipud", np.flipud), ("fliplr", np.fliplr), ("rot180", lambda z: z[::-1, ::-1])):
        print(f"swap={swap} {name}: dice with shipped label {dice(f(m), lab):.4f}")
print("raster time for 8 variants %.2f s" % (time.time() - t))


def raster2(a, b, r, size, min_radius=0.0, offset=0.0, extra=0.0, ss=1):
    """Supersampled raster: draw at ss * size, return the coverage of each pixel at `size`."""
    big = size * ss
    im = Image.new("L", (big, big), 0)
    d = ImageDraw.Draw(im)
    keep = r > min_radius
    for p, q, rad in zip(a[keep], b[keep], r[keep]):
        x0, y0, x1, y1 = (p[1] * size + offset) * ss, (p[0] * size + offset) * ss, (q[1] * size + offset) * ss, (q[0] * size + offset) * ss
        rr = (rad * size + extra) * ss
        w = max(1, int(round(2 * rr)))
        d.line([(x0, y0), (x1, y1)], fill=255, width=w)
        if w > 2:
            d.ellipse([x0 - rr, y0 - rr, x0 + rr, y0 + rr], fill=255)
            d.ellipse([x1 - rr, y1 - rr, x1 + rr, y1 + rr], fill=255)
    m = np.asarray(im) > 0
    return m.reshape(size, ss, size, ss).mean(axis=(1, 3))


print("shipped label fraction", lab.mean().round(4))
for offset in (-0.5, 0.0, 0.5):
    for extra in (0.0, 0.25, 0.5):
        cov = raster2(a, b, r, 1216, offset=offset, extra=extra, ss=2)
        for thr in (0.01, 0.5):
            m = cov >= thr
            print(f"offset {offset:+.1f} extra radius {extra:.2f} px coverage>={thr}: fraction {m.mean():.4f} dice {dice(m, lab):.4f}")
