"""Calibrate an own rasteriser of the earlier simulator's graphs against its shipped labels.

Run with python -I. Draws every edge on a canvas 4 x finer than the 1216 px label, with the radius
changed by a small amount, and reports the pixel fraction and the Dice with the shipped label.
"""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

K = Path(
    "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa"
    "/data/kreitner_synthetic/raw/OCTA-seg/datasets"
)


def read_graph(path: Path):
    a, b, r = [], [], []
    with open(path, newline="") as fh:
        rd = csv.reader(fh)
        next(rd)
        for row in rd:
            a.append([float(v) for v in row[0].strip("[]").split()])
            b.append([float(v) for v in row[1].strip("[]").split()])
            r.append(float(row[2]))
    return np.array(a), np.array(b), np.array(r)


def coverage(a, b, r, size, ss, extra, offset=0.0):
    big = size * ss
    im = Image.new("L", (big, big), 0)
    d = ImageDraw.Draw(im)
    for p, q, rad in zip(a, b, r):
        x0, y0, x1, y1 = (p[1] * size + offset) * ss, (p[0] * size + offset) * ss, (q[1] * size + offset) * ss, (q[0] * size + offset) * ss
        rr = max((rad * size + extra) * ss, 0.5)
        d.line([(x0, y0), (x1, y1)], fill=255, width=max(1, int(round(2 * rr))))
        d.ellipse([x0 - rr, y0 - rr, x0 + rr, y0 + rr], fill=255)
        d.ellipse([x1 - rr, y1 - rr, x1 + rr, y1 + rr], fill=255)
    m = np.asarray(im) > 0
    return m.reshape(size, ss, size, ss).mean(axis=(1, 3))


def dice(u, v):
    return 2.0 * (u & v).sum() / (u.sum() + v.sum())


ids = sorted(p.stem for p in (K / "labels").iterdir())
for gid in (ids[0], ids[250]):
    a, b, r = read_graph(K / "vessel_graphs" / f"{gid}.csv")
    lab = np.asarray(Image.open(K / "labels" / f"{gid}.png")).astype(bool)
    print(gid, "shipped fraction %.4f" % lab.mean())
    for extra in (-0.3, -0.2, -0.125, 0.0):
        for offset in (-0.5, 0.0):
            cov = coverage(a, b, r, 1216, 4, extra, offset)
            for thr in (0.5,):
                m = cov >= thr
                print(f"  extra radius {extra:+.3f} px offset {offset:+.1f} coverage>={thr}: fraction {m.mean():.4f} dice {dice(m, lab):.4f}")
