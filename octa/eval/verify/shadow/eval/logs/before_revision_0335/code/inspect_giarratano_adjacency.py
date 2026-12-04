"""Are Giarratano regions of one scan adjacent tiles? Correlate edge strips of every pair of files.

Run with python -I. For every ordered pair (a, b) and each of the four sides, the Pearson correlation
of the outermost row/column of a with the opposite outermost row/column of b, with lateral shifts of
up to 12 px. Adjacent tiles of one scan would give a high value (vessels continue); others about 0.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

G = Path(
    "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa"
    "/data/giarratano_edinburgh/unpacked"
)
imgs = {i: np.asarray(Image.open(G / "original_images" / f"{i}.tif")).astype(float) for i in range(1, 56)}


def corr(u: np.ndarray, v: np.ndarray) -> float:
    u = u - u.mean()
    v = v - v.mean()
    d = np.sqrt((u * u).sum() * (v * v).sum())
    return float((u * v).sum() / d) if d > 0 else 0.0


def best(u: np.ndarray, v: np.ndarray, max_shift: int = 12) -> tuple[float, int]:
    out = (-1.0, 0)
    for s in range(-max_shift, max_shift + 1):
        if s >= 0:
            c = corr(u[s:], v[: len(v) - s])
        else:
            c = corr(u[:s], v[-s:])
        if c > out[0]:
            out = (c, s)
    return out


sides = {
    "a_bottom|b_top": lambda a, b: (a[-1, :], b[0, :]),
    "a_right|b_left": lambda a, b: (a[:, -1], b[:, 0]),
}
res = []
for a in imgs:
    for b in imgs:
        if a == b:
            continue
        for name, f in sides.items():
            u, v = f(imgs[a], imgs[b])
            c, s = best(u, v)
            res.append((c, a, b, name, s))
res.sort(reverse=True)
vals = np.array([r[0] for r in res])
print("pairs x sides:", len(res), "median", np.median(vals).round(3), "p99", np.quantile(vals, 0.99).round(3))
for r in res[:40]:
    print(f"{r[0]:.3f}  a={r[1]:2d} b={r[2]:2d} {r[3]} shift={r[4]}")
# identical/overlapping content: correlate whole images under shifts via FFT phase correlation
from numpy.fft import fft2, ifft2

print("\nwhole-image cross-correlation peaks (normalised), top 25")
out = []
keys = sorted(imgs)
F = {k: fft2((imgs[k] - imgs[k].mean()) / (imgs[k].std() * imgs[k].size ** 0.5), s=(182, 182)) for k in keys}
for i, a in enumerate(keys):
    for b in keys[i + 1 :]:
        cc = np.real(ifft2(F[a] * np.conj(F[b])))
        j = np.unravel_index(np.argmax(cc), cc.shape)
        out.append((float(cc.max()), a, b, j))
out.sort(reverse=True)
allv = np.array([o[0] for o in out])
print("median", np.median(allv).round(3), "p99", np.quantile(allv, 0.99).round(3))
for o in out[:25]:
    dy, dx = o[3]
    dy = dy - 182 if dy > 91 else dy
    dx = dx - 182 if dx > 91 else dx
    print(f"{o[0]:.3f} a={o[1]:2d} b={o[2]:2d} shift=({dy},{dx})")
