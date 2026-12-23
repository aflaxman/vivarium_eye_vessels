"""Which properties of the ground part real prints from simulated pictures: many simple ones, ranked.

    python what_differs.py GROUP=PICTURE [GROUP=PICTURE ...]      several pictures may share a group

Every picture is brought to one distribution of greys; larger vessels and the dark middle are left
out as in texture.py. Every property is computed on the ground of a whole picture. For a group the
distance is (its mean - mean of the five prints) over the spread of the prints; the last columns
give that distance; properties are sorted by the mean distance over all groups.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from skimage.morphology import skeletonize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_tiles import grey
from greys2 import at_the_tissue as at_the_greys  # noqa: E402
from texture import PICTURES, REAL  # noqa: E402

SCALES = (0.9, 1.4, 2.2, 3.5)
TURNS = 12


def bank(shape: tuple[int, int]) -> dict[float, np.ndarray]:
    """Even filters for bright lines, elongated along the line, in the Fourier plane."""
    fy, fx = np.meshgrid(np.fft.fftfreq(shape[0]), np.fft.fftfreq(shape[1]), indexing="ij")
    out = {}
    for s in SCALES:
        rows = []
        for k in range(TURNS):
            t = np.pi * k / TURNS
            u = fx * np.cos(t) + fy * np.sin(t)  # along the line
            v = -fx * np.sin(t) + fy * np.cos(t)  # across
            g = np.exp(-2 * np.pi**2 * ((2.2 * s * u) ** 2 + (s * v) ** 2)) * (2 * np.pi * v * s) ** 2
            rows.append(g)
        out[s] = np.array(rows)
    return out


def ground_of(picture: np.ndarray, barred) -> tuple[np.ndarray, np.ndarray]:
    broad = ndimage.gaussian_filter(picture, 2.0)
    vessel = broad > np.quantile(broad, 0.90)
    size = ndimage.label(vessel)[0]
    counts = np.bincount(size.ravel())
    vessel = ndimage.binary_dilation(vessel & (counts[size] >= 80), iterations=1)
    dark = ndimage.gaussian_filter(picture, 5.0) < 0.085
    label, many = ndimage.label(dark)
    zone = np.zeros_like(dark)
    if many:
        area = np.bincount(label.ravel())
        area[0] = 0
        if area.max() > 350:
            zone = ndimage.binary_dilation(label == area.argmax(), iterations=14)
    out = vessel | zone
    if barred is not None:
        x0, y0, x1, y1 = barred
        out[y0:y1, x0:x1] = True
    look = ~out
    look[:6], look[-6:], look[:, :6], look[:, -6:] = False, False, False, False
    return look, vessel


def properties(path: str, reference: np.ndarray, barred) -> dict[str, float]:
    picture = at_the_greys(grey(path), reference).astype(float) / 255.0
    look, vessel = ground_of(picture, barred)
    f: dict[str, float] = {}
    spectrum = np.fft.fft2(picture)
    filters = bank(picture.shape)
    top, turn = {}, {}
    for s in SCALES:
        r = np.fft.ifft2(spectrum[None] * filters[s]).real
        best = r.argmax(axis=0)
        top[s] = r.max(axis=0)
        turn[s] = np.pi * best / TURNS
        e = top[s][look]
        f[f"line{s} mean"] = float(e.mean())
        f[f"line{s} cv"] = float(e.std() / e.mean())
        f[f"line{s} skew"] = float((((e - e.mean()) / e.std()) ** 3).mean())
        low = r.min(axis=0)[look]
        f[f"line{s} clear"] = float(1.0 - (np.sort(r, axis=0)[TURNS // 2][look] - low).mean() / (e - low).mean())
        soft = ndimage.gaussian_filter(np.where(look, top[s], 0.0), 4.0) / np.maximum(ndimage.gaussian_filter(look.astype(float), 4.0), 1e-3)
        f[f"line{s} patchy40"] = float(soft[look].std() / soft[look].mean())
        soft = ndimage.gaussian_filter(np.where(look, top[s], 0.0), 9.0) / np.maximum(ndimage.gaussian_filter(look.astype(float), 9.0), 1e-3)
        f[f"line{s} patchy90"] = float(soft[look].std() / soft[look].mean())
    for a, b in zip(SCALES[:-1], SCALES[1:]):
        f[f"line {a}~{b}"] = float(np.corrcoef(top[a][look], top[b][look])[0, 1])
        f[f"same way {a}~{b}"] = float(np.cos(2 * (turn[a] - turn[b]))[look].mean())
    # the lines of the ground as one pixel wide crests
    s = 1.4
    band = ndimage.gaussian_filter(picture, 0.8) - ndimage.gaussian_filter(picture, 2.6)
    lines = skeletonize((top[s] > 0.45 * np.median(top[s][look])) & (band > 0.0)) & look
    f["lines mm/mm2"] = float(lines.sum() * 0.011 / (look.sum() * 1e-4))
    rows, cols = np.nonzero(lines)
    t = turn[s][rows, cols]
    bright = ndimage.uniform_filter(picture, 3)[rows, cols]
    f["crest mean"], f["crest cv"] = float(bright.mean()), float(bright.std() / bright.mean())
    f["crest dim <0.35"] = float((bright < 0.35).mean())
    f["crest high >0.75"] = float((bright > 0.75).mean())
    # the next line across: distance, regularity, brightness of neighbours
    n = np.stack([np.cos(t), -np.sin(t)])  # across, as (row, column): the line runs along (cos t, sin t) in (x, y)
    number = -np.ones(picture.shape, dtype=int)
    number[rows, cols] = np.arange(len(rows))
    wide = ndimage.grey_dilation(number, size=(2, 2))
    for sign in (1, -1):
        gap = np.full(len(rows), np.nan)
        other = np.full(len(rows), -1)
        for d in np.arange(2.0, 14.1, 0.5):
            r_ = np.rint(rows + sign * d * n[0]).astype(int)
            c_ = np.rint(cols + sign * d * n[1]).astype(int)
            ok = (r_ >= 0) & (c_ >= 0) & (r_ < picture.shape[0]) & (c_ < picture.shape[1]) & np.isnan(gap)
            hit = np.full(len(rows), -1)
            hit[ok] = wide[r_[ok], c_[ok]]
            new = hit >= 0
            gap[new] = d
            other[new] = hit[new]
        if sign == 1:
            gap_1, other_1 = gap, other
    gap = np.concatenate([gap_1, gap])
    other = np.concatenate([other_1, other])
    me = np.concatenate([np.arange(len(rows))] * 2)
    have = ~np.isnan(gap)
    f["gap mean um"] = float(10 * gap[have].mean())
    f["gap cv"] = float(gap[have].std() / gap[have].mean())
    f["gap <25um"] = float((gap[have] < 2.5).mean())
    f["gap >60um"] = float((np.where(have, gap, 15.0) > 6.0).mean())
    # brightness of a line over 40 um along it, against its neighbour's
    weight = lines.astype(float)
    along = {}
    for um in (20, 40):
        m = ndimage.gaussian_filter(picture * weight, um / 20.0) / np.maximum(ndimage.gaussian_filter(weight, um / 20.0), 1e-6)
        along[um] = m[rows, cols]
        a, b = along[um][me[have]], along[um][other[have]]
        f[f"neighbours differ {um}"] = float(np.abs(a - b).mean() / (0.5 * (a + b)).mean())
    parallel = np.cos(2 * (t[me[have]] - t[other[have]]))
    f["neighbours parallel"] = float(parallel.mean())
    f["neighbours square"] = float((parallel < 0).mean())
    # how a line turns, and how brightness goes along it
    for um in (30, 60, 100, 160, 240):
        d = um / 10.0
        for name, ux, uy in (("along", np.cos(t), np.sin(t)), ("across", -np.sin(t), np.cos(t))):
            r_ = np.rint(rows + d * uy).astype(int)
            c_ = np.rint(cols + d * ux).astype(int)
            ok = (r_ >= 0) & (c_ >= 0) & (r_ < picture.shape[0]) & (c_ < picture.shape[1])
            ok[ok] = look[r_[ok], c_[ok]]
            w = top[s][r_[ok], c_[ok]]
            f[f"way kept {name} {um}"] = float((w * np.cos(2 * (turn[s][r_[ok], c_[ok]] - t[ok]))).sum() / w.sum())
    # pieces of line: free ends, joints, unbroken length
    near = ndimage.convolve(lines.astype(int), np.ones((3, 3), dtype=int), mode="constant") - 1
    f["ends /mm"] = float((lines & (near == 1)).sum() / (0.011 * lines.sum()))
    f["joints /mm"] = float((lines & (near >= 3)).sum() / (0.011 * lines.sum()))
    cut = skeletonize(picture > 0.45) & look
    label, many = ndimage.label(cut, structure=np.ones((3, 3)))
    length = np.bincount(label.ravel())[1:]
    f["bright pieces /mm2"] = float((length >= 2).sum() / (look.sum() * 1e-4))
    f["bright piece um (by length)"] = float(11 * (length.astype(float) ** 2).sum() / length.sum())
    f["bright pieces <60um"] = float(length[length < 6].sum() / length.sum())
    # dots: maxima that stand out on all sides
    soft = ndimage.gaussian_filter(picture, 0.8)
    peak = (soft == ndimage.maximum_filter(soft, 3)) & look
    f["maxima /mm2"] = float(peak.sum() / (look.sum() * 1e-4))
    ring = np.zeros((7, 7), dtype=bool)
    yy, xx = np.mgrid[-3:4, -3:4]
    ring[(np.hypot(yy, xx) >= 2.5)] = True
    ring &= np.hypot(yy, xx) <= 3.6
    around = ndimage.percentile_filter(soft, 75, footprint=ring)
    f["dots /mm2"] = float((peak & (soft - around > 0.18)).sum() / (look.sum() * 1e-4))
    # dark places
    hole = ndimage.distance_transform_edt(picture < 0.3)
    top_hole = (hole == ndimage.maximum_filter(hole, 9)) & look & (hole > 0)
    size = 20 * hole[top_hole]
    f["holes um mean"], f["holes um cv"] = float(size.mean()), float(size.std() / size.mean())
    f["holes >50um /mm2"] = float((size > 50).sum() / (look.sum() * 1e-4))
    # greys of the ground, and the finest grain
    v = picture[look]
    for low, high in ((0.0, 0.04), (0.04, 0.2), (0.2, 0.45), (0.45, 0.75), (0.75, 1.01)):
        f[f"greys {low:.2f}-{min(high, 1.0):.2f}"] = float(((v >= low) & (v < high)).mean())
    fine = picture - ndimage.gaussian_filter(picture, 0.7)
    f["finest grain"] = float(fine[look].std() / v.std())
    f["finest grain in dark"] = float(fine[look & (soft < 0.2)].std())
    lag = {name: float(np.corrcoef(picture[look & np.roll(look, sh, ax)], np.roll(picture, sh, ax)[look & np.roll(look, sh, ax)])[0, 1])
           for name, sh, ax in (("x", 1, 1), ("y", 1, 0), ("x2", 2, 1), ("y2", 2, 0))}
    f["next pixel same"] = 0.5 * (lag["x"] + lag["y"])
    f["second pixel same"] = 0.5 * (lag["x2"] + lag["y2"])
    f["one axis smoother"] = abs(lag["x"] - lag["y"]) + abs(lag["x2"] - lag["y2"])
    return f


def main() -> None:
    reference = grey(str(REAL / "terheyden.png"))
    real = {name: properties(str(path), reference, barred) for name, (path, barred) in PICTURES.items()}
    names = list(next(iter(real.values())))
    table = np.array([[real[p][n] for n in names] for p in PICTURES])
    mean, sd = table.mean(axis=0), table.std(axis=0, ddof=1)
    groups: dict[str, list[dict[str, float]]] = {}
    for given in sys.argv[1:]:
        name, path = given.split("=", 1)
        groups.setdefault(name, []).append(properties(path, reference, None))
    values = {g: np.array([[one[n] for n in names] for one in many]).mean(axis=0) for g, many in groups.items()}
    away = np.array([(values[g] - mean) / np.maximum(sd, 1e-9) for g in groups])
    order = np.argsort(-np.abs(away.mean(axis=0)))
    print(f"{'':30s}{'real':>9s}{'spread':>9s}" + "".join(f"{g[:9]:>9s}" for g in groups) + "".join(f"{'d ' + g[:7]:>9s}" for g in groups))
    for k in order:
        print(f"{names[k]:30s}{mean[k]:9.3f}{sd[k]:9.3f}" + "".join(f"{values[g][k]:9.3f}" for g in groups) + "".join(f"{away[i, k]:+9.1f}" for i in range(len(groups))))


if __name__ == "__main__":
    main()
